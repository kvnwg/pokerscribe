//! An outside bot at the arena's table.
//!
//! The bot runs as its own program on this machine, untouched, and answers over HTTP
//! (`POST /v1/act`, the format of Poker Sharingan's `sharingan-serve`). [`Outside`] is an
//! arena [`Player`] that asks it. The request is built from the arena's [`View`] alone, which
//! cannot reach another seat's cards: the seat's own two cards, the board so far, the blinds,
//! the stacks, the button and every action so far ([`request`]).
//!
//! Nothing is repaired quietly. Every answer is checked against our own rules
//! ([`read_answer`]): the bot's list of legal moves must be ours to the chip, and its move must
//! be legal. A refused request or a bad answer is counted, its first examples are kept, and the
//! arena is handed a move that is never legal, so its `illegal` count shows it too. If the
//! server can't be reached the match stops.
//!
//! `docs/research/runs/outside_bot/README.md` has the steps, the versions and the rule check.

pub mod http;
pub mod plcp;
pub mod strategy;
pub mod streets;

use std::cell::RefCell;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::net::SocketAddr;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use arena::{Agent, Player, View};
use blueprint::table_match::{OtherSeat, TableMatch};
use blueprint::TableSpec;
use nlhe::{card_string, Action, LegalActions, Street};
use serde_json::{json, Value};

/// How long one answer may take before the match stops. Far above the bot's own limits.
const TIMEOUT: Duration = Duration::from_secs(120);
/// Examples of each kind of trouble kept for the report.
const EXAMPLES: usize = 5;

/// The outside bot: where it listens and what is asked of it.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Settings {
    pub addr: SocketAddr,
    /// How many of its servers share the questions: on `addr`'s port and the ones after it.
    pub servers: u16,
    /// Whether it may search (`options.search`). Off: its blueprint alone.
    pub search: bool,
}

impl Settings {
    /// `127.0.0.1:PORT[-LAST_PORT][?search=on|off]`; search is off unless asked for.
    pub fn parse(text: &str) -> Result<Settings, String> {
        let (addr, options) = text.split_once('?').unwrap_or((text, "search=off"));
        let search = match options {
            "search=on" => true,
            "search=off" => false,
            o => return Err(format!("unknown option {o:?}: search=on or search=off")),
        };
        let (first, last) = addr.split_once('-').unwrap_or((addr, ""));
        let addr = http::local_address(first)?;
        let servers = match last {
            "" => 1,
            l => match l.parse::<u16>() {
                Ok(l) if l >= addr.port() && l - addr.port() < 1000 => l - addr.port() + 1,
                _ => return Err(format!("{text:?}: the last port comes after the first")),
            },
        };
        Ok(Settings {
            addr,
            servers,
            search,
        })
    }

    /// The same bot at its `n`th server.
    fn server(&self, n: usize) -> Settings {
        let mut one = self.clone();
        one.addr
            .set_port(self.addr.port() + (n % self.servers as usize) as u16);
        one.servers = 1;
        one
    }
}

/// How an answer is counted whose only listed move has chance 1 while its `source` says "blueprint". The bot
/// lists every move of its menu when it has a stored answer, those with chance 0 too. With none it
/// plays a rule on hand strength, lists that one move, and calls it "blueprint" all the same.
pub const NOT_STORED: &str = "blueprint: not stored";

/// What the bot did over a match, all seats and threads together.
#[derive(Default, Debug)]
pub struct Counts {
    pub decisions: u64,
    /// Decisions it was really asked for. The others had been asked before, word for word, in the
    /// same session (see [`seat`]).
    pub asked: u64,
    /// Requests it refused (any status but 200).
    pub refused: u64,
    /// Answers whose legal moves were not ours, or whose move or chances we can't use.
    pub bad_answers: u64,
    /// `source`, and `fallback_reason` where there is one (the part before a colon), or [`NOT_STORED`].
    pub sources: BTreeMap<String, u64>,
    /// Answers with a note (its own repairs of a history or a move).
    pub notes: u64,
    pub examples: Vec<String>,
    pub total_ms: f64,
    pub worst_ms: f64,
}

impl Counts {
    fn example(&mut self, text: String) {
        if self.examples.len() < EXAMPLES {
            self.examples.push(text);
        }
    }

    /// Reads one answer to `asked`, checks it ([`read_answer`]) and counts what it was: the answer
    /// and its source, or `None` if it can't be used.
    fn read(
        &mut self,
        legal: &LegalActions,
        status: u16,
        text: &str,
        asked: &str,
    ) -> Option<(Answer, String)> {
        let trouble = if status != 200 {
            self.refused += 1;
            format!("refused with {status}: {text}")
        } else {
            let read = serde_json::from_str::<Value>(text)
                .map_err(|e| format!("not JSON: {e}"))
                .and_then(|v| read_answer(&v, legal).map(|a| (v, a)));
            match read {
                Ok((v, a)) => {
                    let source = v["source"].as_str().unwrap_or("none");
                    let key = match v["fallback_reason"].as_str() {
                        Some(r) => format!("{source}: {}", r.split([':', '>']).next().unwrap_or(r)),
                        None if source == "blueprint" && a.chances.len() == 1 => NOT_STORED.into(),
                        None => source.to_string(),
                    };
                    *self.sources.entry(key.clone()).or_default() += 1;
                    if v["notes"].as_array().is_some_and(|n| !n.is_empty()) {
                        self.notes += 1;
                        self.example(format!("note {}", v["notes"]));
                    }
                    return Some((a, key));
                }
                Err(e) => {
                    self.bad_answers += 1;
                    e
                }
            }
        };
        self.example(format!("{trouble}; asked {asked}"));
        None
    }

    pub fn to_json(&self) -> Value {
        json!({
            "decisions": self.decisions,
            "asked": self.asked,
            "refused": self.refused,
            "bad_answers": self.bad_answers,
            "sources": self.sources,
            "notes": self.notes,
            "examples": self.examples,
            "mean_ms": self.total_ms / self.asked.max(1) as f64,
            "worst_ms": self.worst_ms,
        })
    }
}

fn street_name(s: Street) -> &'static str {
    ["preflop", "flop", "turn", "river"][s.index()]
}

/// The question for the seat `view.seat()`, in the bot's format: everything that seat sees and
/// nothing else. Seat numbers are the arena's (the button is seat 0 there), and every amount is
/// the street's total bet, in both programs.
pub fn request(view: &View<'_>, search: bool) -> Value {
    let cards = |c: &[nlhe::Card]| c.iter().map(|&c| card_string(c)).collect::<Vec<_>>();
    let mut history = vec![
        json!({"seat": view.small_blind_seat(), "type": "post_sb"}),
        json!({"seat": view.big_blind_seat(), "type": "post_bb"}),
    ];
    history.extend(view.history().iter().map(|m| {
        let (seat, street) = (m.seat, street_name(m.street));
        match m.action {
            Action::Fold => json!({"seat": seat, "street": street, "type": "fold"}),
            Action::Check => json!({"seat": seat, "street": street, "type": "check"}),
            Action::Call => json!({"seat": seat, "street": street, "type": "call"}),
            Action::RaiseTo(to) => {
                json!({"seat": seat, "street": street, "type": "raise", "to": to})
            }
        }
    }));
    let players: Vec<Value> = view
        .starting_stacks()
        .iter()
        .enumerate()
        .map(|(seat, stack)| json!({"seat": seat, "stack_start": stack}))
        .collect();
    json!({
        "small_blind": view.small_blind(),
        "big_blind": view.big_blind(),
        "button_seat": view.button(),
        "hero_seat": view.seat(),
        "hole_cards": cards(&view.hole()),
        "board": cards(view.board()),
        "players": players,
        "history": history,
        // The seat's own random number for this decision: the same deal and match seed give
        // the same question, so the same move.
        "options": {"seed": view.rng().next_u64(), "search": search, "sample": true},
    })
}

/// The move, and the chances it was drawn with.
#[derive(Clone, Debug, PartialEq)]
pub struct Answer {
    pub action: Action,
    pub chances: Vec<(Action, f64)>,
}

fn chips(v: &Value) -> Option<u32> {
    v.as_u64().and_then(|x| u32::try_from(x).ok())
}

fn read_action(v: &Value) -> Result<Action, String> {
    match v["type"].as_str() {
        Some("fold") => Ok(Action::Fold),
        Some("check") => Ok(Action::Check),
        Some("call") => Ok(Action::Call),
        Some("raise") => chips(&v["to"])
            .map(Action::RaiseTo)
            .ok_or_else(|| format!("a raise without an amount: {v}")),
        _ => Err(format!("an unknown move: {v}")),
    }
}

/// Reads an answer and checks it against our own legal moves, to the chip.
pub fn read_answer(v: &Value, legal: &LegalActions) -> Result<Answer, String> {
    let l = &v["legal"];
    let raise = legal
        .raise
        .map(|r| json!({"min_to": r.min_to, "max_to": r.max_to}));
    let same = l["fold"] == json!(legal.fold)
        && l["check"] == json!(legal.check)
        && l["call"].get("added").and_then(chips) == legal.call
        && l["raise"] == raise.unwrap_or(Value::Null);
    if !same {
        return Err(format!("its legal moves are {l}, ours are {legal:?}"));
    }
    let action = read_action(&v["action"])?;
    if !legal.allows(action) {
        return Err(format!("its move {action:?} is not legal: {legal:?}"));
    }
    let probs = v["probs"].as_array().ok_or("no chances")?;
    let mut chances = Vec::with_capacity(probs.len());
    for p in probs {
        let a = read_action(p)?;
        let x = p["p"].as_f64().ok_or("a chance that is not a number")?;
        if !legal.allows(a) || !(0.0..=1.0).contains(&x) {
            return Err(format!("a bad chance: {p}"));
        }
        chances.push((a, x));
    }
    let total: f64 = chances.iter().map(|c| c.1).sum();
    if (total - 1.0).abs() > 1e-3 {
        return Err(format!("its chances add up to {total}"));
    }
    if !chances.iter().any(|c| c.0 == action) {
        return Err(format!("its move {action:?} is not among its chances"));
    }
    Ok(Answer { action, chances })
}

/// The answers of one session, by the whole question: status and body.
type Kept = (u64, HashMap<String, (u16, String)>);

thread_local! {
    /// A session is played on one thread from its first arm to its last.
    static KEPT: RefCell<Kept> = RefCell::default();
    /// How the bot's seats at this thread's table answered in the hand being played.
    static ANSWERED: RefCell<BTreeSet<String>> = RefCell::default();
}

/// How the bot answered in the hand this thread has just played: the different `sources` (as in
/// [`Counts::sources`]) of its decisions there, `trouble` for an answer that can't be used. Empty if it
/// decided nothing. For a caller that is told of every hand (`exam play`).
pub fn answered() -> BTreeSet<String> {
    ANSWERED.with_borrow(BTreeSet::clone)
}

/// The bot in one seat, on one connection.
pub struct Outside {
    settings: Settings,
    /// Whether a question asked before in this session is answered from memory.
    keep: bool,
    client: http::Client,
    counts: Arc<Mutex<Counts>>,
    chances: Vec<(Action, f64)>,
}

impl Outside {
    pub fn new(settings: Settings, counts: Arc<Mutex<Counts>>) -> Result<Outside, String> {
        Ok(Outside {
            client: http::Client::new(settings.addr, TIMEOUT)?,
            settings,
            keep: false,
            counts,
            chances: Vec::new(),
        })
    }

    /// The bot's status and answer, and how long it took if it was asked.
    fn answer(&mut self, body: &str) -> (u16, String, Option<f64>) {
        if self.keep {
            if let Some((status, text)) = KEPT.with_borrow(|k| k.1.get(body).cloned()) {
                return (status, text, None);
            }
        }
        let t = Instant::now();
        let (status, text) = self
            .client
            .request("POST", "/v1/act", body)
            .unwrap_or_else(|e| panic!("the outside bot can't be reached: {e}"));
        let ms = t.elapsed().as_secs_f64() * 1e3;
        if self.keep {
            KEPT.with_borrow_mut(|k| k.1.insert(body.to_string(), (status, text.clone())));
        }
        (status, text, Some(ms))
    }
}

impl Player for Outside {
    fn begin_session(&mut self, session: u64) {
        KEPT.with_borrow_mut(|k| {
            if k.0 != session {
                *k = (session, HashMap::new());
            }
        });
    }

    fn begin_hand(&mut self, _view: &View<'_>) {
        ANSWERED.with_borrow_mut(BTreeSet::clear);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let body = request(view, self.settings.search).to_string();
        let (status, text, ms) = self.answer(&body);
        let mut c = self.counts.lock().expect("the counts");
        c.decisions += 1;
        if let Some(ms) = ms {
            c.asked += 1;
            c.total_ms += ms;
            c.worst_ms = c.worst_ms.max(ms);
        }
        self.chances.clear();
        let read = c.read(&view.legal(), status, &text, &body);
        drop(c);
        let source = read
            .as_ref()
            .map_or("trouble", |r| r.1.as_str())
            .to_string();
        ANSWERED.with_borrow_mut(|a| a.insert(source));
        match read {
            Some((answer, _)) => {
                self.chances = answer.chances;
                answer.action
            }
            // Never legal: the arena counts it and plays a check or a fold.
            None => Action::RaiseTo(0),
        }
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        (!self.chances.is_empty()).then_some(self.chances.as_slice())
    }
}

/// What the server says about itself (`GET /v1/info`): the model, its file, its menu.
pub fn info(addr: SocketAddr) -> Result<Value, String> {
    let (status, text) = http::Client::new(addr, TIMEOUT)?.request("GET", "/v1/info", "")?;
    if status != 200 {
        return Err(format!("GET /v1/info at {addr}: {status} {text}"));
    }
    serde_json::from_str(&text).map_err(|e| format!("GET /v1/info at {addr}: {e}"))
}

/// The table a seat without a strategy file sits at: six seats, 100 big blinds, no ante, no
/// rake. `table-match` checks it against the files' (only players and stack are read).
fn table() -> TableSpec {
    serde_json::from_value(json!({
        "players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": "",
        "training": {"seed": 1, "threads": 1, "compact_scale": 100.0, "regret_floor": -3100000.0},
    }))
    .expect("a valid spec")
}

/// `table-match`'s seats for the names this crate knows: `outside:127.0.0.1:PORT[?search=on]`
/// (the outside bot), `plcp:FILE?tables=DIR` (its file, read by us: [`plcp`]) and `bot:NAME` (the
/// arena's test bots, such as `bot:call`).
pub fn table_seat(name: &str, _: &TableMatch) -> Option<Result<OtherSeat, String>> {
    if let Some(bot) = name.strip_prefix("bot:") {
        let bot = bot.to_string();
        if arena::bots::builtin(&bot).is_none() {
            return Some(Err(format!("no test bot {bot:?}")));
        }
        return Some(Ok(OtherSeat {
            label: bot.clone(),
            // It keeps its own name in the report, without its place in the list.
            make: Box::new(move |_| arena::bots::builtin(&bot).expect("checked above")),
            spec: table(),
            report: Box::new(|| json!({})),
        }));
    }
    if let Some(seat) = plcp::check::table_seat(name).or_else(|| plcp::reader::table_seat(name)) {
        return Some(seat);
    }
    Some(seat(name.strip_prefix("outside:")?, false))
}

/// The outside bot at `rest` (`127.0.0.1:PORT[-LAST_PORT][?search=on]`), once its server has said
/// what it is.
///
/// `keep`: a question that was asked before in the same session, word for word, isn't asked again.
/// When several versions play the same cards against it (`exam play`), the first ones to act get
/// the same questions every time. A question holds the seat's own random number, so the bot gives
/// the same answer again. Only with its search off, whose answers may depend on the clock.
pub fn seat(rest: &str, keep: bool) -> Result<OtherSeat, String> {
    let settings = Settings::parse(rest)?;
    if keep && settings.search {
        return Err("answers are kept only with search off".into());
    }
    let about = info(settings.addr)?;
    let counts = Arc::new(Mutex::new(Counts::default()));
    let (shared, players) = (Arc::clone(&counts), Arc::new(AtomicUsize::new(0)));
    Ok(OtherSeat {
        label: format!(
            "outside?search={}",
            if settings.search { "on" } else { "off" }
        ),
        make: Box::new(move |n| {
            let (settings, counts) = (settings.clone(), Arc::clone(&shared));
            let players = Arc::clone(&players);
            Agent::new(n, move || {
                let one = settings.server(players.fetch_add(1, Ordering::Relaxed));
                let player = Outside::new(one, Arc::clone(&counts));
                Box::new(Outside {
                    keep,
                    ..player.expect("the address was checked")
                })
            })
        }),
        spec: table(),
        report: Box::new(move || {
            let mut r = counts.lock().expect("the counts").to_json();
            r["model"] = about["model_id"].clone();
            r["blueprint"] = about["blueprint"].clone();
            r["sizing"] = about["sizing"].clone();
            r["server_search"] = about["search"].clone();
            r
        }),
    })
}

/// `table-match` with this crate's seats, and `by_street` in its line (not with `--rows`).
pub fn command(flags: &[String]) -> Result<(), String> {
    let opts = blueprint::table_match::parse_flags(flags)?;
    if opts.contains_key("log") {
        return Err("--log is not here: the line goes to the output".into());
    }
    let m = blueprint::table_match::from_flags(&opts)?;
    let split = streets::ByStreet::default();
    let mut line = blueprint::table_match::run_scored(&m, &table_seat, Some(&split))?;
    if m.rows.is_none() {
        line["by_street"] = split.to_json();
    }
    println!("{line}");
    Ok(())
}

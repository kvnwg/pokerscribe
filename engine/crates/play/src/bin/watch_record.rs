//! Plays hands between bots and writes them down for the page on which a person watches them (`tools/watch`).
//!
//! ```text
//! watch-record --others NAME --hands 200 --seed N --out FILE
//!              --bot NAME                                         a bot that says its chances: `blueprint:FILE?tables=DIR&read=...`, `plcp:FILE?tables=DIR`
//!              --council NAME --plain NAME [--thinks NAME]        the council on its file, and a searcher under it
//! ```
//!
//! The names are the table's (`play::open`). `--others` may also be `folk:SEED/TABLE`, five players made of real people (tuning seeds only: the
//! others refuse). The bot sits at place 0, the others at the five other places. Everybody has 100 big blinds in every hand. All hands are one
//! session, so a council keeps its notes. They are written in the order they were dealt, one a line in a JSON list, and none is left out.
//!
//! At each of the bot's decisions stand the very chances its move was drawn with. With `--council` also where they come from: `book` (what the file
//! says), `noticed` (the council changed the file's answer, which stands beside it), or `thought` (a solve of `--thinks`, an `over:` name,
//! gave them, with the seconds that took). The searcher plays where the council would play as the file, as `both:` in `exam/examples/forks.rs`.

use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{Agent, Player, View};
use council::agent::{Adviser, Council};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::Action;
use play::{open, Seat, Settings, Table};
use search::agents::{council_named, over_reader, strategy, visible_state, Shared};
use search::over::Over;
use serde_json::{json, Value};

const PLACES: usize = 6;
type Chances = Vec<(Action, f64)>;
type Searcher = Arc<Over<dyn Strategy + Send + Sync>>;

/// One decision of the bot: how many moves came before it, what it did, the chances it drew that from, and where they came from.
struct Decision {
    after: usize,
    did: Action,
    chances: Option<Chances>,
    from: Option<&'static str>,
    /// What the file says, where the bot did not play by it.
    book: Option<Chances>,
    seconds: f64,
}

type Notes = Arc<Mutex<Vec<Decision>>>;

/// The bot itself, and somebody who writes down what it says.
struct Watched {
    player: Box<dyn Player>,
    notes: Notes,
}

impl Player for Watched {
    fn act(&mut self, view: &View<'_>) -> Action {
        let start = Instant::now();
        let did = self.player.act(view);
        let seconds = start.elapsed().as_secs_f64();
        let chances = self.player.probabilities().map(<[_]>::to_vec);
        self.notes.lock().expect("one thread").push(Decision { after: view.history().len(), did, chances, from: None, book: None, seconds });
        did
    }
    fn begin_session(&mut self, session: u64) {
        self.player.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.player.begin_hand(view);
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.player.end_hand(view);
    }
}

/// The council, its file, and a searcher where the council has nothing to add.
struct Best {
    council: Adviser,
    file: Shared,
    thinks: Option<Searcher>,
    notes: Notes,
}

/// The moves with a chance above 0, adding up to 1.
fn whole(chances: &[(Action, f64)]) -> Chances {
    let all: f64 = chances.iter().map(|x| x.1.max(0.0)).sum();
    chances.iter().filter(|x| x.1 > 0.0).map(|x| (x.0, x.1 / all)).collect()
}

fn same(a: &[(Action, f64)], b: &[(Action, f64)]) -> bool {
    let of = |x: &[(Action, f64)], action| x.iter().filter(|y| y.0 == action).map(|y| y.1).sum::<f64>();
    a.iter().chain(b).all(|x| (of(a, x.0) - of(b, x.0)).abs() < 1e-9)
}

impl Player for Best {
    fn act(&mut self, view: &View<'_>) -> Action {
        let start = Instant::now();
        let state = visible_state(view);
        let ask = |who: &(dyn Strategy + Send + Sync)| {
            let mut probs = ActionProbs::new();
            who.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
            whole(probs.as_slice())
        };
        // The council is asked at every decision, heard or not (`Adviser::chances`).
        let said = whole(&self.council.chances(view));
        let file = ask(&*self.file);
        let (mut from, mut chances) = if same(&said, &file) { ("book", file.clone()) } else { ("noticed", said) };
        if let (Some(thinks), "book") = (&self.thinks, from) {
            let before = thinks.counts().searched;
            let thought = ask(&**thinks);
            if thinks.counts().searched > before {
                (from, chances) = ("thought", thought);
            }
        }
        let did = chances[view.pick(&chances.iter().map(|x| x.1).collect::<Vec<_>>())].0;
        let seconds = start.elapsed().as_secs_f64();
        let book = (from != "book").then_some(file);
        self.notes.lock().expect("one thread").push(Decision { after: view.history().len(), did, chances: Some(chances), from: Some(from), book, seconds });
        did
    }
    fn begin_session(&mut self, session: u64) {
        self.council.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.council.begin_hand(view);
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.council.end_hand(view);
    }
}

/// `f`old, chec`x`, `c`all, `r`aise, and for a raise the street's total bet.
fn letter(action: Action) -> (&'static str, i64) {
    match action {
        Action::Fold => ("f", 0),
        Action::Check => ("x", 0),
        Action::Call => ("c", 0),
        Action::RaiseTo(to) => ("r", i64::from(to)),
    }
}

/// Chances as `[letter, to, chance]`, adding up to 1, from fold to the biggest raise.
fn list(given: &[(Action, f64)]) -> Vec<(&'static str, i64, f64)> {
    let mut moves: Vec<(&str, i64, f64)> = vec![];
    for (action, p) in whole(given) {
        let (name, to) = letter(action);
        match moves.iter_mut().find(|m| (m.0, m.1) == (name, to)) {
            Some(m) => m.2 += p,
            None => moves.push((name, to, p)),
        }
    }
    moves.sort_by_key(|m| ("fxcr".find(m.0), m.1));
    moves
}

fn plain(moves: &[(&str, i64, f64)]) -> Value {
    moves.iter().map(|m| json!([m.0, m.1, (m.2 * 1e4).round() / 1e4])).collect()
}

/// What stands beside a move of the bot: its chances, where they came from, the seconds, and the file's own chances if it left them.
fn beside(d: &Decision) -> Result<Vec<Value>, String> {
    let moves = list(d.chances.as_ref().ok_or("this bot can't say its chances")?);
    let did = letter(d.did);
    if !moves.iter().any(|m| (m.0, m.1) == did) {
        return Err(format!("it did {did:?}, which had no chance: {moves:?}"));
    }
    let mut out = vec![plain(&moves)];
    if let Some(from) = d.from {
        out.extend([json!(from), json!((d.seconds * 100.0).round() / 100.0)]);
        out.extend(d.book.as_ref().map(|b| plain(&list(b))));
    }
    Ok(out)
}

fn hand(table: &Table, notes: &[Decision]) -> Result<Value, String> {
    let seen = table.seen();
    let result = &seen["result"];
    if result["illegal"] != 0 {
        return Err("the engine refused a move".into());
    }
    let moves = seen["moves"].as_array().ok_or("no moves")?.iter().enumerate().map(|(i, m)| {
        let street = ["preflop", "flop", "turn", "river"].iter().position(|s| m["street"] == *s);
        let name = match m["action"].as_str() {
            Some("check") => "x",
            Some(a) => &a[..1],
            None => return Err("a move without a name".to_string()),
        };
        let mut line = json!([m["place"], street, name, m["added"], m["to"].as_i64().unwrap_or(0)]);
        if m["place"] == 0 {
            let note = notes.iter().find(|d| d.after == i).ok_or("a move nobody wrote down")?;
            line.as_array_mut().expect("a list").extend(beside(note)?);
        }
        Ok(line)
    });
    let moves = moves.collect::<Result<Vec<_>, String>>()?;
    if moves.iter().filter(|m| m[0] == 0).count() != notes.len() {
        return Err("a decision without a move".into());
    }
    Ok(json!({
        "n": seen["hand"], "button": seen["button"], "sb": seen["small_blind"], "bb": seen["big_blind"],
        "cards": table.all_cards()?.iter().map(|c| c.concat()).collect::<Vec<_>>(),
        "board": seen["board"], "moves": moves, "net": result["net"], "showdown": result["showdown"],
        "made": result["made"], "pots": result["pots"],
    }))
}

/// The five others: one name five times, or a table of the folk.
fn five(name: &str) -> Result<Vec<Seat>, String> {
    let Some(rest) = name.strip_prefix("folk:") else {
        return Ok(open(&vec![Some(name.to_string()); PLACES - 1], None)?.0);
    };
    let number = |x: &str| x.parse::<u64>().map_err(|_| format!("{name}: folk:SEED/TABLE"));
    let (seed, table) = rest.split_once('/').ok_or(format!("{name}: folk:SEED/TABLE"))?;
    Ok(folk::table(number(seed)?, number(table)?)?.into_iter().map(Seat::Bot).collect())
}

fn work() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let get = |name: &str| args.iter().position(|a| a == name).and_then(|i| args.get(i + 1)).cloned();
    let need = |name: &str| get(name).ok_or(format!("{name} is missing: the top of watch_record.rs has the options"));
    let (others, out) = (need("--others")?, need("--out")?);
    let number = |name: &str| need(name)?.parse::<u64>().map_err(|e| format!("{name}: {e}"));
    let (hands, seed) = (number("--hands")?, number("--seed")?);

    let notes: Notes = Arc::new(Mutex::new(vec![]));
    let keep = notes.clone();
    let bot = if let Some(name) = get("--bot") {
        let Some(Seat::Bot(agent)) = open(&[Some(name)], None)?.0.pop() else { unreachable!("a name is a bot") };
        Agent::new("watched", move || Box::new(Watched { player: agent.player(), notes: keep.clone() }) as Box<dyn Player>)
    } else {
        let council: Arc<Council> = council_named(&need("--council")?, 0).ok_or("--council council:FILE?...")??;
        let file = strategy(&need("--plain")?)?.strategy;
        let thinks: Option<Searcher> = match get("--thinks") {
            Some(name) => Some(over_reader(&name).ok_or("--thinks over:...")??.0),
            None => None,
        };
        let new = move || Best { council: Adviser::new(council.clone()), file: file.clone(), thinks: thinks.clone(), notes: keep.clone() };
        Agent::new("best", move || Box::new(new()) as Box<dyn Player>)
    };
    let mut seats = vec![Seat::Bot(bot)];
    seats.extend(five(&others)?);
    let mut table = Table::new(seats, None, Settings::new(seed))?;
    let mut lines = vec![];
    for n in 1..=hands {
        notes.lock().expect("one thread").clear();
        table.deal()?;
        while table.to_act().is_some() {
            table.bot_moves()?;
        }
        let line = hand(&table, &notes.lock().expect("one thread")).map_err(|e| format!("hand {n}: {e}"))?;
        lines.push(line.to_string());
    }
    std::fs::write(&out, format!("[\n{}\n]\n", lines.join(",\n"))).map_err(|e| format!("{out}: {e}"))?;
    println!("{hands} hands, seed {seed}: {out}");
    Ok(())
}

fn main() {
    if let Err(e) = work() {
        eprintln!("watch-record: {e}");
        std::process::exit(1);
    }
}

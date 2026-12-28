//! Councils against the plain file at the exam's weak tables (tuning seeds only), at five strangers,
//! or at players who change: the same cards and dice for everybody.
//!
//! ```text
//! lab --file 'FILE?tables=DIR&map=1' --arms 'notes=off&gate=off,salt=1&home=seat&notes=off&gate=off'
//!     --table formula|amateur|learned|folk|file:FILE?...|change:KIND --tables N --seed N [--first K]
//!     [--sessions N] [--hands 300] [--price 60] [--threads 4] [--out FILE]
//! ```
//!
//! `--arms`: options of the council's name, a comma between two, and the words of a trial (`agree=off`, `pool=on`, `margin=X`, `deals=N`:
//! `council::agent::Trial`, `docs/research/runs/council/room/`). The plain file always plays too.
//! `--tables` is the exam's seed for the weak players, `--seed` the council's own for the cards
//! (docs/research/runs/council/PLAN.md has both lists). With `--seed` the same as `--tables` the sessions are
//! those of the exam's free check (`exam/examples/free_check.rs`): the same players, cards and dice.
//! `folk`: invented people made of single real ones (`engine/crates/folk`), on their open seeds, as there.
//!
//! **Played** is the chips won. **Priced** is quieter and means the same in the long run: every time an
//! arm makes another move than the file, both moves are played out `--price` times against the
//! very players at the table, with their cards, new dice and a new board, we by the plain file. It is right
//! only where the others don't remember, as at all these tables.

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::agent::{agent, Council, Named, Options, Trial};
use council::cards::mask;
use council::dice::Dice;
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, EvalRanker, State};

#[path = "players/seeds.rs"]
mod seeds;
#[path = "../tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// A hand in which the players who change have changed.
const CHANGES: u64 = 150;

fn options(text: &str) -> Options {
    let name = format!("file?{text}");
    let named = Named::parse(&name).unwrap_or_else(|e| panic!("{text}: {e}"));
    assert!(named.second.is_none(), "{text}: a second file is priced by `room` only");
    named.options
}

/// The council of an arm: its options, and the words of a trial if there are any ([`Trial`]).
fn council(file: &Arc<dyn File>, words: &str) -> Council {
    let (trial, rest) = Trial::split(words).unwrap_or_else(|e| panic!("{e}"));
    Council::new(Arc::clone(file), options(&rest)).on_trial(trial)
}

/// A strategy file, or `toy`: the small one by formula that the tests use.
fn open(name: &str) -> Arc<dyn File> {
    if name == "toy" {
        return Arc::new(toy::Toy);
    }
    Named::parse(name).and_then(|named| named.open_file()).unwrap_or_else(|e| panic!("{name}: {e}"))
}

fn plain(file: &Arc<dyn File>, name: &str) -> Agent {
    agent(name, Arc::new(Council::new(Arc::clone(file), options("kinds=none&notes=off&gate=off"))))
}

/// Counts the time an arm thinks and its moves.
#[derive(Default)]
struct Clock {
    nanos: AtomicU64,
    moves: AtomicU64,
    /// Every decision: the cards on the board, and its milliseconds without the notes written after a hand.
    each: Mutex<Vec<(usize, f32)>>,
}

/// Decisions slower than this are counted, in milliseconds.
const GUARD: f32 = 250.0;

impl Clock {
    /// The middle decision, the slowest of the quickest 95% and 99%, and the slowest of all; how many took
    /// longer than [`GUARD`]; and what the notes took after a hand, on average for each decision.
    fn times(&self) -> ([f32; 4], usize, f32) {
        let each = self.sorted(None);
        let slow = each.iter().filter(|&&x| x > GUARD).count();
        let notes = self.nanos.load(Ordering::Relaxed) as f64 / 1e6 - each.iter().map(|&x| x as f64).sum::<f64>();
        (some(&each), slow, (notes / each.len() as f64) as f32)
    }

    /// The milliseconds of all decisions, or of those with so many cards on the board, from the quickest.
    fn sorted(&self, board: Option<usize>) -> Vec<f32> {
        let mut each: Vec<f32> = self.each.lock().expect("no thread has died").iter().filter(|x| board.is_none_or(|b| b == x.0)).map(|x| x.1).collect();
        each.sort_by(f32::total_cmp);
        each
    }
}

/// The middle one, the slowest of the quickest 95% and 99%, and the slowest of all.
fn some(each: &[f32]) -> [f32; 4] {
    [0.5, 0.95, 0.99, 1.0].map(|share| each.get(((share * each.len() as f64).ceil() as usize).max(1) - 1).copied().unwrap_or(f32::NAN))
}

struct Timed(Box<dyn Player>, Arc<Clock>);

impl Player for Timed {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let from = Instant::now();
        let action = self.0.act(view);
        let took = from.elapsed();
        self.1.each.lock().expect("no thread has died").push((view.board().len(), took.as_secs_f32() * 1e3));
        self.1.nanos.fetch_add(took.as_nanos() as u64, Ordering::Relaxed);
        self.1.moves.fetch_add(1, Ordering::Relaxed);
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        let from = Instant::now();
        self.0.end_hand(view);
        self.1.nanos.fetch_add(from.elapsed().as_nanos() as u64, Ordering::Relaxed);
    }
}

/// A player who becomes another one after [`CHANGES`] hands.
struct Changing([Box<dyn Player>; 2], u64);

impl Player for Changing {
    fn begin_session(&mut self, session: u64) {
        self.1 = 0;
        self.0.iter_mut().for_each(|p| p.begin_session(session));
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.1 += 1;
        self.0.iter_mut().for_each(|p| p.begin_hand(view));
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0[(self.1 > CHANGES) as usize].act(view)
    }
}

/// Who makes the weak players.
#[derive(Clone, Copy)]
enum Weak {
    Exam(exam::Kind),
    Folk,
}

impl Weak {
    fn named(name: &str) -> Self {
        if name == "folk" { Weak::Folk } else { Weak::Exam(exam::Kind::named(name).unwrap_or_else(|| panic!("--table: no kind {name}"))) }
    }

    /// Whether `seed` is one of its open seeds: nothing else is played here.
    fn open(self, seed: u64) -> bool {
        match self {
            Weak::Exam(_) => (1_316_601..=1_316_700).contains(&seed),
            Weak::Folk => matches!(folk::Range::of(seed), Ok(folk::Range::Tuning)),
        }
    }

    fn table(self, seed: u64, session: u64) -> Vec<Agent> {
        match self {
            Weak::Exam(kind) => exam::table(kind, seed, session).expect("a tuning seed"),
            Weak::Folk => folk::table(seed, session).expect("an open seed"),
        }
    }
}

/// The five others of a session: at first, and after the change if there is one.
struct Tables {
    kind: Option<Weak>,
    then: Option<Agent>,
    seed: u64,
}

impl Tables {
    fn at(&self, session: u64, changed: bool) -> Vec<Agent> {
        match (&self.kind, &self.then) {
            (Some(kind), None) => kind.table(self.seed, session),
            (Some(kind), Some(_)) if !changed => kind.table(self.seed, session),
            (_, Some(then)) => vec![then.clone(); 5],
            (None, None) => unreachable!("a table of somebody"),
        }
    }

    fn table(&self, session: u64) -> Vec<Agent> {
        if self.kind.is_none() || self.then.is_none() {
            return self.at(session, false);
        }
        let both = self.at(session, false).into_iter().zip(self.at(session, true));
        both.map(|(a, b)| Agent::new("changing", move || Box::new(Changing([a.player(), b.player()], 0)))).collect()
    }
}

/// What two moves of ours at `s` differ by, in chips, with everybody's own cards.
fn price(s: &State, moves: [Action; 2], seeds: u64, n: u64, file: &Council, others: &mut [Box<dyn Player>], ids: &[u32]) -> f64 {
    let us = s.current_player().expect("our turn");
    let mut sum = 0;
    let mut probs = ActionProbs::new();
    for k in 0..n {
        let seed = mix(seeds, k);
        let mut dice = Dice::new(seed);
        let mut deal = *s.deal();
        let mut used = deal.hole.iter().fold(mask(s.board()), |m, h| m | mask(h));
        deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let dealt = s.with_deal(deal).expect("different cards");
        for (action, sign) in moves.into_iter().zip([1, -1]) {
            let mut at = dealt.clone();
            at.apply(action).expect("a legal move");
            while let Some(p) = at.current_player() {
                let view = View::new(&at, p, mix(seed, 7 + p as u64));
                let action = if p == us {
                    file.home(&view, &at, &mut probs)
                } else {
                    others[ids[p] as usize - 1].act(&view)
                };
                at.apply(action).expect("a legal move");
            }
            sum += sign * at.payouts(&EvalRanker).expect("the hand is over")[us];
        }
    }
    sum as f64 / n as f64
}

#[derive(Clone, Copy, Default)]
struct Count {
    /// Chips, in the first [`CHANGES`] hands and after them.
    priced: [f64; 2],
    played: [f64; 2],
    moves: u64,
    changed: u64,
    /// Moves with a hand for which the file has no stored answer (`council::gaps`).
    unstored: u64,
}

fn main() {
    let mut args: HashMap<String, String> = HashMap::new();
    let mut words = std::env::args().skip(1);
    while let Some(key) = words.next() {
        let value = words.next().unwrap_or_else(|| panic!("{key} needs a value"));
        args.insert(key.trim_start_matches("--").into(), value);
    }
    let get = |key: &str, usual: &str| args.get(key).cloned().unwrap_or(usual.into());
    let number = |key: &str, usual: &str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let file = open(&get("file", ""));
    let names: Vec<String> = get("arms", "").split(',').filter(|x| !x.is_empty()).map(String::from).collect();
    let clocks: Vec<Arc<Clock>> = (0..=names.len()).map(|_| Arc::default()).collect();
    let councils: Vec<Arc<Council>> = names.iter().map(|x| Arc::new(council(&file, x))).collect();
    let arms: Vec<Agent> = std::iter::once(plain(&file, "plain"))
        .chain(names.iter().zip(&councils).map(|(x, council)| agent(x, Arc::clone(council))))
        .zip(&clocks)
        .map(|(a, clock)| {
            let clock = Arc::clone(clock);
            Agent::new(a.name().to_string(), move || Box::new(Timed(a.player(), Arc::clone(&clock))))
        })
        .collect();
    let table = get("table", "");
    let (seed, weak) = (number("seed", "0"), number("tables", "0"));
    let tables = match (table.strip_prefix("file:"), table.strip_prefix("change:")) {
        (Some(name), _) => Tables { kind: None, then: Some(plain(&open(name), "stranger")), seed: weak },
        (_, Some(name)) => Tables { kind: Some(Weak::named(name)), then: Some(plain(&file, "our own file")), seed: weak },
        _ => Tables { kind: Some(Weak::named(&table)), then: None, seed: weak },
    };
    assert!(tables.kind.is_none_or(|kind| kind.open(weak)), "--tables: a tuning seed");
    let same = seed == weak && ((1_316_601..=1_316_700).contains(&weak) || tables.kind.is_some_and(|kind| kind.open(weak)));
    assert!(seeds::ours(seed) || same, "--seed: one of the council's, or the same as --tables");
    let config = SessionConfig {
        first: number("first", "0"),
        hands: number("hands", "300") as u32,
        threads: number("threads", "4") as usize,
        ..SessionConfig::new(seed, number("sessions", "8"))
    };
    let pricing = number("price", "60");
    let judge = Council::new(Arc::clone(&file), options("kinds=none&notes=off&gate=off"));
    let counts: Mutex<HashMap<(u64, usize), Count>> = Mutex::default();
    let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).expect("a table");
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let part = (x.number >= CHANGES) as usize;
        let mut count = Count::default();
        count.played[part] = x.hand.payouts[us] as f64;
        let mut others: Vec<Box<dyn Player>> = vec![];
        let mut probs = ActionProbs::new();
        let mut at = State::new(&game, *x.hand.state.deal()).expect("the same cards");
        for (k, m) in x.hand.state.history().iter().enumerate() {
            if m.seat as usize == us {
                count.moves += 1;
                if file.has_gaps() {
                    let mut gap = [false];
                    file.unstored(&PublicState::new(&at), &[at.hole_cards(us)], &mut gap);
                    count.unstored += gap[0] as u64;
                }
                let home = judge.home(&View::new(&at, us, x.seeds[us]), &at, &mut probs);
                if home != m.action {
                    count.changed += 1;
                    if pricing > 0 && x.arm > 0 {
                        if others.is_empty() {
                            let changed = tables.kind.is_none() || part == 1;
                            others = tables.at(x.session, changed && tables.then.is_some()).iter().map(Agent::player).collect();
                        }
                        // The same dice for every arm that comes here.
                        let seed = mix(mix(x.seeds[us], 60), k as u64);
                        count.priced[part] += price(&at, [m.action, home], seed, pricing, &judge, &mut others, x.ids);
                    }
                }
            }
            at.apply(m.action).expect("a legal move");
        }
        let mut counts = counts.lock().expect("no thread has died");
        let all = counts.entry((x.session, x.arm)).or_default();
        for part in 0..2 {
            all.priced[part] += count.priced[part];
            all.played[part] += count.played[part];
        }
        all.moves += count.moves;
        all.changed += count.changed;
        all.unstored += count.unstored;
    };
    let from = Instant::now();
    let rows = play_sessions(&config, &arms, &|s| tables.table(s), &seen).expect("a table");
    let took = from.elapsed().as_secs_f64();
    let counts = counts.into_inner().expect("no thread has died");
    let mut text = String::from("table,tables,seed,session,hands,arm,played,played_early,played_late,priced,priced_early,priced_late,moves,changed,illegal\n");
    let scale = 100.0 / config.big_blind as f64 / config.hands as f64;
    for row in &rows {
        for (arm, name) in std::iter::once("plain").chain(names.iter().map(String::as_str)).enumerate() {
            let c = counts[&(row.session, arm)];
            text += &format!(
                "{table},{weak},{seed},{},{},{name},{:.4},{:.4},{:.4},{:.4},{:.4},{:.4},{},{},{}\n",
                row.session,
                config.hands,
                row.bb_per_100[arm],
                c.played[0] * scale,
                c.played[1] * scale,
                (c.priced[0] + c.priced[1]) * scale,
                c.priced[0] * scale,
                c.priced[1] * scale,
                c.moves,
                c.changed,
                row.illegal[arm]
            );
        }
    }
    if let Some(path) = args.get("out") {
        std::fs::write(path, &text).expect("the rows are written");
    }
    let hands = rows.len() as f64 * config.hands as f64;
    println!("{table}, tables {weak}, cards {seed}: {} sessions, {hands} hands an arm, {took:.0} s", rows.len());
    let stats = |x: Vec<f64>| {
        let n = x.len() as f64;
        let mean = x.iter().sum::<f64>() / n;
        (mean, (x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
    };
    for (arm, a) in arms.iter().enumerate() {
        let of = |f: &dyn Fn(&arena::SessionRow) -> f64| stats(rows.iter().map(f).collect());
        let played = of(&|r| r.bb_per_100[arm] - if arm > 0 { r.bb_per_100[0] } else { 0.0 });
        let priced = of(&|r| counts[&(r.session, arm)].priced.iter().sum::<f64>() * scale);
        let sum = |f: &dyn Fn(&Count) -> u64| rows.iter().map(|r| f(&counts[&(r.session, arm)])).sum::<u64>() as f64;
        let ms = clocks[arm].nanos.load(Ordering::Relaxed) as f64 / 1e6 / clocks[arm].moves.load(Ordering::Relaxed) as f64;
        println!(
            "{:60} played {:+7.2} ± {:5.2}  priced {:+7.2} ± {:5.2}  changed {:5.2}%  {ms:7.3} ms a move",
            a.name(), played.0, played.1, priced.0, priced.1, 100.0 * sum(&|c| c.changed) / sum(&|c| c.moves)
        );
        if file.has_gaps() {
            println!("{:60} {:.2}% of its moves without a stored answer", "", 100.0 * sum(&|c| c.unstored) / sum(&|c| c.moves));
        }
    }
    println!("one decision, in milliseconds: the middle one, 95%, 99%, the slowest; how many above {GUARD}; how often the time was up; the notes");
    for (arm, a) in arms.iter().enumerate() {
        let ([middle, most, nearly_all, slowest], slow, notes) = clocks[arm].times();
        let struck = if arm > 0 { councils[arm - 1].struck() } else { 0 };
        let moves = clocks[arm].moves.load(Ordering::Relaxed);
        println!("{:60} {middle:8.3} {most:8.2} {nearly_all:8.2} {slowest:8.2}  {slow} and {struck} of {moves}  {notes:.3}", a.name());
    }
    println!("the same by street, and how many decisions");
    for (a, clock) in arms.iter().zip(&clocks) {
        for (street, board) in [("preflop", 0), ("flop", 3), ("turn", 4), ("river", 5)] {
            let each = clock.sorted(Some(board));
            let [middle, most, nearly_all, slowest] = some(&each);
            println!("{:60} {street:7} {middle:8.3} {most:8.2} {nearly_all:8.2} {slowest:8.2}  {}", a.name(), each.len());
        }
    }
}

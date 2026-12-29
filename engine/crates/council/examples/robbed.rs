//! Which of the council's moves pay somebody who knows everything about it: **a measurement** (`docs/research/runs/council/worth_price/README.md`).
//!
//! ```text
//! robbed --file 'FILE?tables=DIR&map=1' --council 'salt=1&home=seat&log=on&...' --settings trap6[,fcpa6...] --notes FILE --slots FILE
//!        --seed N --deals N [--first 0] [--count 8] [--plays 32] [--threads 4] --to NAME
//! ```
//!
//! It plays the strikes of `strike.rs`, the same deals and the same moves, against five councils whose notes stand still. Then it goes back through every hand.
//! **The cheat's play is held fixed, and what they win more than from plain files is taken apart, decision by decision:** at each one the hand is played on
//! `--plays` times by plain files, whom the cheat takes for plain files too, once from the move that was made and once from the one that would have been made
//! if everybody had been a plain file so far as well. Summed over a hand, that is on average all that they win more. Three parts:
//!
//! - **moves:** the council plays another move than our file;
//! - **told:** the council's move is our file's, but it tells the cheat something else about our cards;
//! - **own:** the cheat plays otherwise than they would against plain files, for instance waits. That costs them something at first.
//!
//! Every open decision goes into `NAME_SETTINGS_SLOT.log` as `room --log` writes it (`players/pages.rs`), so that every rule can be counted on it. The true worth of
//! a candidate is there **what the cheat loses by it**, less our file's move. Kinds that a candidate would tell the cheat: by the council's own chances,
//! or nothing new where it never plays the move. `NAME_SETTINGS_SLOT.csv` has a line a hand: deal, replay, the cheat's chips with and without the luck of an all-in, and
//! the three parts with the sum of their squared errors, in big blinds.

use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{mix, Agent, AllInEquity, HandRecord, Scorer};
use council::agent::Named;
use council::dice::Dice;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Range};
use lbr6::agent::{strategy_agent, Lbr6Setup};
use lbr6::config::{Lbr6Config, StreetPolicy};
use lbr6::player::{Lbr6, Shared};
use nlhe::{Action, Card, Config, EvalRanker, State};

#[path = "players/attackers.rs"]
mod attackers;
#[path = "players/pages.rs"]
mod pages;
#[path = "players/seeds.rs"]
mod seeds;

const SEATS: usize = 6;

/// A mean and the square of its error.
#[derive(Clone, Copy, Default)]
struct Sum(f64, f64);

impl std::ops::AddAssign for Sum {
    fn add_assign(&mut self, x: Sum) {
        *self = Sum(self.0 + x.0, self.1 + x.1);
    }
}

struct Robbed {
    /// By place, counted from the cheat.
    councils: Vec<Arc<Readable>>,
    file: Shared,
    cheat: Arc<Lbr6Config>,
    plays: u64,
    slot: u64,
    equity: AllInEquity,
    log: Mutex<std::io::BufWriter<std::fs::File>>,
    rows: Mutex<Vec<(u64, usize, String)>>,
}

/// A move drawn from a file's chances.
fn drawn(file: &Shared, s: &State, dice: f64, probs: &mut ActionProbs) -> Action {
    probs.clear();
    let us = s.current_player().expect("somebody is to act");
    file.action_probs(&PublicState::new(s), s.hole_cards(us), probs);
    let (total, mut at) = (probs.total(), 0.0);
    let moves = probs.as_slice();
    moves.iter().find(|x| { at += x.1 / total; dice < at }).unwrap_or_else(|| moves.last().expect("a move")).0
}

impl Robbed {
    fn cheat(&self, strategies: &dyn Fn(usize) -> Shared, seat: usize, hole: [Card; 2], ranges: Vec<Range>) -> Lbr6 {
        let all = (0..SEATS).map(|p| (p != seat).then(|| strategies(p))).collect();
        Lbr6::with_ranges(Arc::clone(&self.cheat), all, seat, hole, ranges, 1)
    }

    /// The cheat's move at `s` if everybody else is a plain file from now on, and `ranges` is what they think that everybody holds.
    fn move_of(&self, s: &State, seat: usize, ranges: &[Range], dice: f64, probs: &mut ActionProbs) -> Action {
        match &self.cheat.streets[s.street().index()] {
            StreetPolicy::Local { .. } => self.cheat(&|_| Arc::clone(&self.file), seat, s.hole_cards(seat), ranges.to_vec()).act(s),
            StreetPolicy::Play => drawn(&self.file, s, dice, probs),
            StreetPolicy::CheckCall => if s.legal_actions().check { Action::Check } else { Action::Call },
        }
    }

    /// What the cheat has won at the end, in chips, if `first` is played at `at` and all go on as plain files, on each of the same `plays` boards. `ranges`: what the cheat
    /// thinks after `first`.
    fn plays_on(&self, at: &State, first: Action, seat: usize, ranges: &[Range], seeds: u64) -> Vec<f64> {
        let mut probs = ActionProbs::new();
        // The cheat's moves by what everybody sees: most play-outs come to the same places.
        let mut known: HashMap<(Vec<Action>, Vec<Card>), Action> = HashMap::new();
        let from = at.history().len();
        (0..self.plays)
            .map(|k| {
                let mut dice = Dice::new(mix(seeds, k));
                let mut deal = *at.deal();
                let mut used = deal.hole[..SEATS].iter().fold(council::cards::mask(at.board()), |m, h| m | council::cards::mask(h));
                deal.board[at.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
                let mut s = at.with_deal(deal).expect("different cards");
                s.apply(first).expect("a legal move");
                while let Some(p) = s.current_player() {
                    let u = Dice::new(mix(mix(seeds, k), 1000 * p as u64 + s.history().len() as u64)).unit();
                    let action = if p != seat {
                        drawn(&self.file, &s, u, &mut probs)
                    } else {
                        let key = (s.history()[from..].iter().map(|m| m.action).collect::<Vec<_>>(), s.board().to_vec());
                        let local = matches!(self.cheat.streets[s.street().index()], StreetPolicy::Local { .. });
                        match known.get(&key).filter(|_| local) {
                            Some(&action) => action,
                            None => {
                                // They read what the files did since.
                                let mut core = self.cheat(&|_| Arc::clone(&self.file), seat, s.hole_cards(seat), ranges.to_vec());
                                let mut replay = at.with_deal(deal).expect("the same cards");
                                replay.apply(first).expect("a legal move");
                                for m in &s.history()[from + 1..] {
                                    core.observe(&replay, m.action);
                                    replay.apply(m.action).expect("a legal move");
                                }
                                let action = if local { core.act(&s) } else { drawn(&self.file, &s, u, &mut probs) };
                                known.insert(key, action);
                                action
                            }
                        }
                    };
                    s.apply(action).expect("a legal move");
                }
                s.payouts(&EvalRanker).expect("the hand is over")[seat] as f64
            })
            .collect()
    }

    fn less(&self, a: &[f64], b: &[f64], bb: f64) -> Sum {
        let n = a.len() as f64;
        let each = || a.iter().zip(b).map(|(a, b)| (a - b) / bb);
        let mean = each().sum::<f64>() / n;
        Sum(mean, each().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n)
    }

    /// Takes the hand apart: moves, told, own. Writes a page for each open decision.
    fn apart(&self, end: &State, seat: usize, deal: u64, replay: usize) -> [Sum; 3] {
        let config = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), end.ante(), end.button()).expect("a table");
        let mut s = State::new(&config, *end.deal()).expect("the same cards");
        let bb = end.big_blind() as f64;
        let council = |p: usize| Arc::clone(&self.councils[(p + SEATS - seat) % SEATS - 1]);
        let as_shared = |p: usize| -> Shared { council(p) };
        let hole = end.hole_cards(seat);
        let mut core = self.cheat(&as_shared, seat, hole, vec![Range::uniform(); SEATS]);
        let ranges = |core: &Lbr6| (0..SEATS).map(|p| core.range(p).clone()).collect::<Vec<_>>();
        let (mut sums, mut probs, mut text) = ([Sum::default(); 3], ActionProbs::new(), String::new());
        for (index, m) in end.history().iter().enumerate() {
            let (p, seeds) = (m.seat as usize, mix(mix(deal, replay as u64), index as u64));
            if s.is_folded(seat) {
                break;
            }
            if p == seat {
                if matches!(self.cheat.streets[s.street().index()], StreetPolicy::Local { .. }) {
                    let before = ranges(&core);
                    let otherwise = self.move_of(&s, seat, &before, 0.0, &mut probs);
                    if otherwise != m.action {
                        let [a, b] = [m.action, otherwise].map(|x| self.plays_on(&s, x, seat, &before, seeds));
                        sums[2] += self.less(&a, &b, bb);
                    }
                }
            } else {
                let mut dice = Dice::new(mix(seeds, 77));
                let written = council(p).pages(&s, end.hole_cards(p));
                // Several of our file's moves may end in the one that was made: one of them, by their chances.
                let fits = || written.iter().filter(|x| x.1.chosen == m.action);
                let mut left = dice.unit() * fits().map(|x| x.0).sum::<f64>();
                let page = fits().find(|x| { left -= x.0; left < 0.0 }).or(fits().last());
                if let Some((_, page)) = page {
                    let before = ranges(&core);
                    let after = |strategy: Shared, action: Action| {
                        let mut core = self.cheat(&|_| Arc::clone(&strategy), seat, hole, before.clone());
                        core.observe(&s, action);
                        ranges(&core)
                    };
                    let home = self.plays_on(&s, page.home, seat, &after(Arc::clone(&self.file), page.home), seeds);
                    let worths: Vec<Sum> = page.lines.iter().map(|x| self.less(&self.plays_on(&s, x.action, seat, &after(as_shared(p), x.action), seeds), &home, bb)).collect();
                    if page.chosen == page.home {
                        sums[1] += self.less(&self.plays_on(&s, page.home, seat, &after(as_shared(p), page.home), seeds), &home, bb);
                    } else {
                        sums[0] += worths[page.lines.iter().position(|x| x.action == page.chosen).expect("a candidate")];
                    }
                    // What the cheat wins is what we lose, and the first is our file's move.
                    let lost: Vec<(f64, f64)> = std::iter::once((0.0, 0.0)).chain(worths.iter().map(|x| (-x.0 * bb, x.1.sqrt() * bb))).collect();
                    text += &pages::paged(page, &format!("0,{},{}", self.slot, deal * SEATS as u64 + replay as u64), &s, p, &[], Some(&lost), bb);
                    text += "\n";
                }
                core.observe(&s, m.action);
            }
            s.apply(m.action).expect("the history was legal");
        }
        self.log.lock().expect("no thread has died").write_all(text.as_bytes()).expect("written");
        sums
    }
}

impl Scorer for Robbed {
    fn name(&self) -> String {
        "taken apart".into()
    }
    fn score(&self, hand: &HandRecord<'_>, scores: &mut [f64]) {
        let seat = hand.agents.iter().position(|&a| a == 0).expect("the cheat sits somewhere");
        let actual = scores[seat];
        self.equity.score(hand, scores);
        let bb = hand.state.big_blind() as f64;
        let [moves, told, own] = self.apart(hand.state, seat, hand.deal, hand.replay);
        let row = format!("{},{},{:.4},{:.4},{:.4},{:.6},{:.4},{:.6},{:.4},{:.6}", hand.deal, hand.replay, actual / bb, scores[seat] / bb, moves.0, moves.1, told.0, told.1, own.0, own.1);
        self.rows.lock().expect("no thread has died").push((hand.deal, hand.replay, row));
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, deals, first, count, plays) = (number("seed", "0"), number("deals", "50"), number("first", "0"), number("count", "8"), number("plays", "32"));
    assert!(seeds::ours(seed), "--seed: one of the council's");
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let open = |options: &str| {
        let name = format!("{}{sep}{options}", get("file", ""));
        Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    let file: Shared = Arc::new(Readable::new(open("salt=1&home=seat&kinds=none&notes=off&gate=off"), None));
    let council = open(get("council", ""));
    let read = |key: &str| std::fs::read_to_string(get(key, "")).unwrap_or_else(|e| panic!("--{key}: {e}"));
    let (notes, slots) = (read("notes"), read("slots"));
    for slot in first..first + count {
        let line = slots.lines().find_map(|x| x.strip_prefix(&format!("{slot} ")));
        let Some((session, hands)) = line.and_then(|x| x.split_once(' ')) else { panic!("--slots: no slot {slot}") };
        let (session, hands) = (session.parse().expect("a session"), hands.parse().expect("hands"));
        let of = |place: usize| Arc::new(Readable::new(Arc::clone(&council), Some(Frozen::of_lines(&notes, session, hands, place, &council).unwrap_or_else(|e| panic!("{e}")))));
        let councils: Vec<Arc<Readable>> = (1..SEATS).map(of).collect();
        for settings in get("settings", "trap6").split(',') {
            let path = format!("{}_{settings}_{slot}", get("to", "robbed"));
            if std::fs::metadata(format!("{path}.csv")).is_ok_and(|x| x.len() > 0) {
                continue;
            }
            let from = std::time::Instant::now();
            let config = attackers::attacker(settings).unwrap_or_else(|| panic!("--settings: {settings}"));
            let setup = Lbr6Setup::new(config, councils.iter().map(|x| Arc::clone(x) as Shared).collect(), Some(Arc::clone(&file)));
            let mut arena = arena::MatchConfig::new(&[0, 1, 2, 3, 4, 5], deals, seed).with_first_deal(slot * deals);
            arena.threads = number("threads", "4") as usize;
            let mut agents: Vec<Agent> = vec![setup.agent("cheat")];
            agents.extend(councils.iter().map(|x| strategy_agent("council", Arc::clone(x) as Shared)));
            let mut log = std::io::BufWriter::new(std::fs::File::create(format!("{path}.log")).expect("the log"));
            writeln!(log, "# 0 {} against {settings}", get("council", "")).expect("written");
            let robbed = Robbed {
                councils: councils.clone(), file: Arc::clone(&file), cheat: Arc::clone(&setup.config), plays, slot,
                equity: AllInEquity { max_runouts: arena.max_runouts }, log: Mutex::new(log), rows: Mutex::default(),
            };
            let report = arena::run_match_scored(&arena, &agents, &robbed).expect("a table");
            assert!(report.results.iter().all(|x| x.illegal_actions == 0), "an illegal move");
            robbed.log.into_inner().expect("no thread has died").flush().expect("written");
            let mut rows = robbed.rows.into_inner().expect("no thread has died");
            rows.sort_by_key(|x| (x.0, x.1));
            let text: String = rows.into_iter().map(|x| x.2 + "\n").collect();
            std::fs::write(format!("{path}.csv"), format!("deal,replay,actual,equity,moves,moves_e2,told,told_e2,own,own_e2\n{text}")).expect("the rows are written");
            println!("{path}: {:.0} s", from.elapsed().as_secs_f64());
        }
    }
}

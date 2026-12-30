//! What every move with every starting hand would be booked as at the spots before the flop: the table g of
//! `docs/research/runs/council/unshown/README.md`, step 2.
//!
//! ```text
//! unshown_table --file 'FILE?tables=DIR&map=1' --spots SPOTS --out FILE [--seed N] [--threads 4] [--later no|yes]
//! ```
//!
//! `SPOTS` has a line for each spot: the player's place (0: the button), the moves before as `unshown` writes them, and the deals for each hand and move, by
//! semicolons. One line comes out for each spot and move: place, moves before, the move (`f`, `x`, `c` or `r` and tenths of a big blind), then for the 169
//! starting hands, best first, the strict gift less the gain in big blinds, by spaces; then the file's own chance of the move with each.
//!
//! Three ways to play on after the move are priced beside each other (`--later yes`): by our file, as the account believes, and by two plain ways
//! that look only at the made hand; the third column block is what the move is worth more than by the file if the best of them is taken, chosen on one half of the deals and read
//! on the other. It says how far the account can be believed for hands that our file never plays.

use std::collections::HashMap;
use std::io::Write;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};

use arena::mix;
use council::account::WOULD;
use council::agent::{Council, Named};
use council::cards::{Starts, STARTS};
use council::dice::Dice;
use council::playout::{against_copies, dealt, lost};
use council::reading::Reading;
use council::rule;
use council::spot::Facts;
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, Deal, EvalRanker, State};

const STACK: u32 = 10_000;
const BB: u32 = 100;

/// A deal in which `seat` holds `hand`, the rest being whatever is left.
fn deal(seat: usize, hand: [Card; 2]) -> Deal {
    let mut rest = (0..52u8).filter(|c| !hand.contains(c));
    let mut next = || rest.next().expect("a card");
    let hole = std::array::from_fn(|p| if p == seat { hand } else { [next(), next()] });
    Deal { hole, board: std::array::from_fn(|_| next()) }
}

/// The table at the spot, everybody's cards being `deal`.
fn at(before: &str, cards: Deal) -> Option<State> {
    let game = Config::new(&[STACK; 6], BB / 2, BB, 0, 0).expect("a table");
    let mut s = State::new(&game, cards).expect("different cards");
    for word in before.split('-').filter(|x| !x.is_empty()) {
        let action = match word.split_at(1) {
            ("f", _) => Action::Fold,
            ("x", _) => Action::Check,
            ("c", _) => Action::Call,
            (_, to) => {
                let r = s.legal_actions().raise?;
                Action::RaiseTo((to.parse::<u32>().ok()? * BB / 10).clamp(r.min_to, r.max_to))
            }
        };
        s.apply(action).ok()?;
    }
    Some(s)
}

/// A plain way to play on after the flop, by how good the made hand is: `bets` from that strength on (two thirds of the pot), `calls` from that one on at a cheap
/// price and later at a dear one.
struct Plain {
    bets: f64,
    calls: f64,
}
const PLAIN: [Plain; 2] = [Plain { bets: 0.65, calls: 0.55 }, Plain { bets: 0.85, calls: 0.40 }];

impl Plain {
    fn act(&self, s: &State, us: usize) -> Action {
        let cards = s.hole_cards(us).into_iter().chain(s.board().iter().copied());
        let hand = cards.fold(eval::Hand::new(), |h, c| h.add(eval::Card::from_index(c).expect("a card")));
        let good = ((hand.eval().value() as f64 - 1.0) / 7461.0).powf(2.2);
        let (f, legal) = (Facts::of(s), s.legal_actions());
        let raise = |to: f64| legal.raise.map(|r| Action::RaiseTo((to.round() as u32).clamp(r.min_to, r.max_to)));
        if f.free() {
            return raise(f.bet + 0.66 * f.pot).filter(|_| good >= self.bets).unwrap_or(Action::Check);
        }
        if good >= 0.85 {
            return raise(3.0 * f.bet).unwrap_or(Action::Call);
        }
        if good >= (self.calls * (0.6 + f.price())).max(f.price() + 0.1) { Action::Call } else { Action::Fold }
    }
}

/// Our result from `s` if we play on by a plan after the flop, and by our file before it, and the others by our file.
fn by_plan(mut s: State, us: usize, plan: &Plain, file: &dyn File, seed: u64, probs: &mut ActionProbs) -> f64 {
    let mut moves = 0u64;
    while let Some(p) = s.current_player() {
        moves += 1;
        let action = if p == us && s.street() != nlhe::Street::Preflop {
            plan.act(&s, us)
        } else {
            probs.clear();
            file.chances(&PublicState::new(&s), s.hole_cards(p), probs);
            probs.sample(Dice::new(mix(seed, moves << 8 | p as u64)).unit()).expect("the file has a move")
        };
        if p == us && action == Action::Fold {
            return lost(&s, us);
        }
        s.apply(action).expect("a legal move");
    }
    s.payouts(&EvalRanker).expect("the hand is over")[us] as f64
}

fn name(a: Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "x".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(to) => format!("r{}", to * 10 / BB),
    }
}

fn table(place: usize, before: &str, deals: u64, file: &dyn File, seed: u64, later: bool) -> Option<String> {
    let starts = Starts::get();
    let mut reading = Reading::default();
    let mut lines: Vec<(Action, Vec<[f64; 3]>)> = vec![];
    for k in 0..STARTS {
        let s = at(before, deal(place, starts.stands[k]))?;
        if s.current_player() != Some(place) || s.street() != nlhe::Street::Preflop {
            return None;
        }
        reading.follow(&s, place, file);
        let mut probs = ActionProbs::new();
        file.chances(&PublicState::new(&s), s.hole_cards(place), &mut probs);
        let all: f64 = probs.as_slice().iter().map(|x| x.1.max(0.0)).sum();
        let own: HashMap<Action, f64> = probs.as_slice().iter().map(|x| (x.0, x.1.max(0.0) / all)).collect();
        if k == 0 {
            let mut moves = rule::moves(&s);
            moves.extend(probs.as_slice().iter().map(|x| x.0).filter(|a| !moves.contains(a)).collect::<Vec<_>>());
            lines = moves.into_iter().map(|a| (a, vec![])).collect();
        }
        let copies = reading.table(&s, &[]).0;
        let mut sums = vec![0.0; lines.len()];
        let mut halves = vec![[[0.0; 3]; 2]; lines.len()];
        for hand in 0..deals {
            let cards = dealt(&s, place, &copies.live, &mut Dice::new(mix(seed, hand)), |k, _| &copies.copies[k]);
            for (a, (action, _)) in lines.iter().enumerate() {
                let worth = if *action == Action::Fold {
                    [lost(&s, place); 3]
                } else {
                    let mut after = cards.clone();
                    after.apply(*action).expect("a legal move");
                    let seed = mix(seed ^ 0xABCD, hand);
                    let by_file = against_copies(after.clone(), place, file, seed, &mut probs);
                    let mut plan = |plan: usize| if later { by_plan(after.clone(), place, &PLAIN[plan], file, seed, &mut probs) } else { by_file };
                    [by_file, plan(0), plan(1)]
                };
                sums[a] += worth[0];
                halves[a][(hand % 2) as usize].iter_mut().zip(worth).for_each(|(sum, x)| *sum += x);
            }
        }
        let worth: Vec<f64> = sums.iter().map(|x| x / deals as f64).collect();
        let chance = |a: Action| own.get(&a).copied().unwrap_or(0.0);
        let would = || lines.iter().zip(&worth).filter(|x| chance(x.0 .0) >= WOULD).map(|x| *x.1);
        let (worst, best) = (would().fold(f64::MAX, f64::min), would().fold(f64::MIN, f64::max));
        let more = |a: usize| {
            let one = |by: usize| {
                let pick = (0..3).max_by(|&x, &y| halves[a][by][x].total_cmp(&halves[a][by][y])).expect("three ways");
                (halves[a][1 - by][pick] - halves[a][1 - by][0]) / (deals as f64 / 2.0)
            };
            (one(0) + one(1)) / 2.0
        };
        for (a, w) in worth.iter().enumerate() {
            let net = (worst - w).max(0.0) - (w - best).max(0.0);
            let row = [net / BB as f64, chance(lines[a].0), more(a) / BB as f64];
            lines[a].1.push(row);
        }
    }
    let block = |x: &[[f64; 3]], i: usize| x.iter().map(|x| format!("{:.3}", x[i])).collect::<Vec<_>>().join(" ");
    let text = lines.iter().map(|(a, x)| format!("{place};{before};{};{};{};{}\n", name(*a), block(x, 0), block(x, 1), block(x, 2)));
    Some(text.collect())
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let name = format!("{}&kinds=none&notes=off&gate=off", args["file"]);
    let ours: Arc<Council> = Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")));
    let seed = args.get("seed").map_or(0, |x| x.parse().expect("--seed: a number"));
    let threads = args.get("threads").map_or(4, |x| x.parse().expect("--threads: a number"));
    let later = args.get("later") == Some(&"yes");
    let spots = std::fs::read_to_string(args["spots"]).expect("--spots: a file");
    let spots: Vec<&str> = spots.lines().collect();
    let out = Mutex::new(std::io::BufWriter::new(std::fs::File::create(args["out"]).expect("--out: a file")));
    let (next, left_out) = (AtomicUsize::new(0), AtomicUsize::new(0));
    std::thread::scope(|scope| {
        for _ in 0..threads {
            scope.spawn(|| while let Some(line) = spots.get(next.fetch_add(1, Ordering::Relaxed)) {
                let parts: Vec<&str> = line.split(';').collect();
                let (place, deals) = (parts[0].parse().expect("a place"), parts[2].parse().expect("deals"));
                match table(place, parts[1], deals, ours.file(), mix(seed, 1), later) {
                    Some(text) => out.lock().expect("no thread has died").write_all(text.as_bytes()).expect("written"),
                    None => { left_out.fetch_add(1, Ordering::Relaxed); }
                }
            });
        }
    });
    println!("{} spots, {} left out", spots.len(), left_out.load(Ordering::Relaxed));
}

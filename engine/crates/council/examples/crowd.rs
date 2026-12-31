//! Are the people drawn for the doubles (`doubles=large|small`) a crowd like the 283 recorded ones? Step 1 of `docs/research/runs/council/smooth_d/README.md`.
//!
//! ```text
//! crowd numbers [--crowds 2000] [--seed 1321585]       26 figures of a crowd: the rows', the drawn one's, and the middle 95% of so many crowds of the same shape
//! crowd habits --file 'FILE?tables=DIR&map=1' [--sessions 3000] [--hands 60] [--seed 1321586] [--threads 4]
//!                                                      how they play beside the plain file: the rows and the two drawn crowds, five of one crowd at a table
//! ```
//!
//! Only sums over people are printed, never the numbers of one.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::agent::{agent, Council, Named, Trial};
use council::doubles::{furthest, Doubles, Style};
use council::models::{OpenBook, Smooth, CROWD};
use council::practice::Practice;
use council::spot::{Did, Seen};
use nlhe::{Action, Config, State};

const ASKED: usize = 16;

/// The rows, the one who played most first.
fn rows() -> Doubles {
    Doubles::from_bytes(include_bytes!("../data/doubles.bin")).expect("the file in the repo is whole").unlike(CROWD)
}

fn far(a: &Style, b: &Style) -> f64 {
    (0..5).map(|k| (a[k] as f64 - b[k] as f64).powi(2)).sum::<f64>().sqrt()
}

/// How far apart the sixteen stand, and how the numbers lie, for them and for all.
fn figures(all: &[Style]) -> Vec<f64> {
    let some = furthest(all, ASKED);
    let near = |i: usize| (0..ASKED).filter(|j| *j != i).map(|j| far(&some[i], &some[j])).fold(f64::MAX, f64::min);
    let reach = all.iter().map(|x| some.iter().map(|y| far(x, y)).fold(f64::MAX, f64::min)).fold(0.0, f64::max);
    let mut out = vec![(0..ASKED).map(near).sum::<f64>() / ASKED as f64, reach];
    for who in [&some[..], all] {
        let mean: [f64; 6] = std::array::from_fn(|k| who.iter().map(|x| x[k] as f64).sum::<f64>() / who.len() as f64);
        out.extend((0..6).map(|k| (who.iter().map(|x| (x[k] as f64 - mean[k]).powi(2)).sum::<f64>() / who.len() as f64).sqrt()));
        out.extend(mean);
    }
    out
}

fn numbers(crowds: u64, seed: u64) {
    let mut names = vec!["nearest other of the 16".to_string(), "nobody farther from them than".to_string()];
    for who in ["the 16", "all"] {
        for what in ["spread", "middle"] {
            names.extend((1..=6).map(|k| format!("{who}: {what} of number {k}")));
        }
    }
    let was = figures(&rows().styles().copied().collect::<Vec<_>>());
    for (name, large) in [("large", true), ("small", false)] {
        let ours = Smooth { large, crowd: 0 };
        let (styles, is) = (ours.styles(), figures(&ours.people()));
        let drawn: Vec<Vec<f64>> = (0..crowds).map(|i| figures(&styles.crowd(CROWD, mix(seed, i)))).collect();
        println!("== {name}, {} figures, {crowds} crowds from seed {seed}", styles.figures());
        println!("{:32} {:>7} {:>7}   middle 95%", "", "rows", "drawn");
        let mut inside = [0; 2];
        for (k, what) in names.iter().enumerate() {
            let mut x: Vec<f64> = drawn.iter().map(|x| x[k]).collect();
            x.sort_by(f64::total_cmp);
            let (low, high) = (x[(0.025 * crowds as f64) as usize], x[(0.975 * crowds as f64) as usize]);
            let fits = [was[k], is[k]].map(|x| (low..=high).contains(&x));
            (0..2).for_each(|j| inside[j] += fits[j] as usize);
            println!("{what:32} {:7.2} {:7.2}   {low:.2} to {high:.2}{}{}", was[k], is[k], if fits[0] { "" } else { "   the rows are outside" }, if fits[1] { "" } else { "   THE DRAWN CROWD IS OUTSIDE" });
        }
        println!("inside: the rows {} of {}, the drawn crowd {} of {}\n", inside[0], names.len(), inside[1], names.len());
    }
}

/// Somebody of a crowd in a seat.
#[derive(Clone)]
struct Seat(Practice);

impl Player for Seat {
    fn act(&mut self, view: &View<'_>) -> Action {
        let s = blueprint::seat::visible_state(view);
        self.0.act(&s, mix(view.seed(), s.history().len() as u64))
    }
}

/// What is counted: how often it happened, of how many chances.
const HABITS: [&str; 10] = [
    "plays a hand", "raises before the flop", "folds to a raise before the flop", "bets the flop if it may", "bets the turn if it may", "bets the river if it may",
    "folds to a bet on the flop", "folds to a bet on the turn", "folds to a bet on the river", "raises a bet after the flop",
];
type Counts = [[f64; 2]; HABITS.len()];

/// One hand's part of the habits of each seat.
fn count(s: &State, seat: usize, counts: &mut Counts) {
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let (mut acted, mut played, mut raised) = (false, false, false);
    for m in s.history() {
        if m.seat as usize == seat {
            let (street, free) = (at.street().index(), at.max_bet() == at.bets()[seat]);
            let did = Seen::new(&at, m.action).did;
            let mut add = |k: usize, yes: bool| {
                counts[k][0] += yes as u8 as f64;
                counts[k][1] += 1.0;
            };
            if street == 0 {
                acted = true;
                played |= matches!(did, Did::Call | Did::Raise);
                raised |= did == Did::Raise;
                if at.max_bet() > at.big_blind() && !free {
                    add(2, did == Did::Fold);
                }
            } else if free {
                add(2 + street, did == Did::Raise);
            } else {
                add(5 + street, did == Did::Fold);
                add(9, did == Did::Raise);
            }
        }
        at.apply(m.action).expect("a legal move");
    }
    if acted {
        for (k, yes) in [(0, played), (1, raised)] {
            counts[k][0] += yes as u8 as f64;
            counts[k][1] += 1.0;
        }
    }
}

fn habits(name: &str, config: &SessionConfig) {
    let file = Named::parse(name).and_then(|x| x.open_file()).unwrap_or_else(|e| panic!("{name}: {e}"));
    let options = Named::parse("f?kinds=none&notes=off&gate=off").expect("the plain file").options;
    let plain = agent("plain", Arc::new(Council::new(file, options).on_trial(Trial::default())));
    let rows = rows();
    let drawn = |large| Arc::new(rows.peopled(Smooth { large, crowd: 0 }.people()));
    let crowds = [("rows", Arc::new(rows.clone())), ("large", drawn(true)), ("small", drawn(false))];
    // By crowd and person.
    let all: Vec<Vec<Counts>> = crowds
        .iter()
        .map(|(_, doubles)| {
            // Five of the crowd at a table, everybody equally often, and nobody always with the same four.
            let who = |session: u64, seat: u64| {
                let (round, at) = ((session * 5 + seat) / CROWD as u64, (session * 5 + seat) % CROWD as u64);
                let step = [1, 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31][(mix(config.seed, round) % 12) as usize]; // 283 is a prime
                ((at * step + mix(config.seed, 1_000 + round)) % CROWD as u64) as usize
            };
            let counted: Mutex<Vec<Counts>> = Mutex::new(vec![Counts::default(); CROWD]);
            let seen = |x: SessionSeen<'_>| {
                let mut all = counted.lock().expect("no thread has died");
                for (seat, &id) in x.ids.iter().enumerate().filter(|y| *y.1 > 0) {
                    count(&x.hand.state, seat, &mut all[who(x.session, id as u64 - 1)]);
                }
            };
            let five = |session: u64| (0..5).map(|seat| Agent::of("double", Seat(Practice::Double(Arc::clone(doubles), who(session, seat))))).collect();
            play_sessions(config, std::slice::from_ref(&plain), &five, &seen).expect("a table");
            counted.into_inner().expect("no thread has died")
        })
        .collect();
    println!("{} sessions of {} hands a crowd, five of it beside the plain file. Percent, over all chances, and in brackets how far people differ (the median one's chances and more).", config.sessions, config.hands);
    println!("{:34}{}   {:>7} {:>7}", "", crowds.iter().map(|x| format!("{:>15}", x.0)).collect::<String>(), "large -", "small -");
    for (k, what) in HABITS.iter().enumerate() {
        let of = |people: &Vec<Counts>| {
            let sum = |j: usize| people.iter().map(|x| x[k][j]).sum::<f64>();
            let mut chances: Vec<f64> = people.iter().map(|x| x[k][1]).collect();
            chances.sort_by(f64::total_cmp);
            let shares: Vec<f64> = people.iter().filter(|x| x[k][1] >= chances[CROWD / 2].max(1.0)).map(|x| 100.0 * x[k][0] / x[k][1]).collect();
            let mean = shares.iter().sum::<f64>() / shares.len() as f64;
            (100.0 * sum(0) / sum(1), (shares.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / shares.len() as f64).sqrt())
        };
        let x: Vec<(f64, f64)> = all.iter().map(of).collect();
        println!("{what:34}{}   {:+7.1} {:+7.1}", x.iter().map(|x| format!("{:8.1} ({:4.1})", x.0, x.1)).collect::<String>(), x[1].0 - x[0].0, x[2].0 - x[0].0);
    }
}

fn main() {
    let mut words = std::env::args().skip(1);
    let what = words.next().unwrap_or_default();
    let mut args: HashMap<String, String> = HashMap::new();
    while let Some(key) = words.next() {
        let value = words.next().unwrap_or_else(|| panic!("{key} needs a value"));
        args.insert(key.trim_start_matches("--").into(), value);
    }
    let number = |key: &str, usual: u64| args.get(key).map_or(usual, |x| x.parse().unwrap_or_else(|_| panic!("--{key}: a number")));
    match what.as_str() {
        "numbers" => numbers(number("crowds", 2_000), number("seed", 1_321_585)),
        "habits" => {
            let config = SessionConfig { hands: number("hands", 60) as u32, threads: number("threads", 4) as usize, ..SessionConfig::new(number("seed", 1_321_586), number("sessions", 3_000)) };
            habits(args.get("file").expect("--file"), &config);
        }
        _ => panic!("crowd numbers|habits"),
    }
}

//! What more bet sizes would be worth to the thinking bot, on paper (`docs/research/runs/exam/thinker/more_sizes/README.md`): real turns and rivers of two players,
//! solved with the sizes of today and again with more of them for the bot alone. The other one keeps his own bets and may answer everything.
//!
//! ```text
//! more_sizes --over over:OPTIONS@FILE --table NAME[,NAME] --hands N --turns N --rivers N --sets "b0.25;b0.33;b0.25+b2+r0.5" --seed N --threads N
//!            [--first N] [--done FILE] [--stop SHARE] [--iters N] [--menu lead|answer]
//! ```
//!
//! Every seat plays hands by its file (the bot's is seat 0's; the other five are one NAME each hand, in turn). Each time a turn or a river begins with two players, the bot
//! one of them, and chips behind both, that is a spot. Spots are drawn with chances in proportion to the pot, and each counts as many times as that makes it
//! stand for. Both ranges are those that the searcher starts its own solve from ([`search::over::Over::guess_at`]).
//!
//! A set is sizes joined by `+`: `bX` a bet of X pots where nobody has bet on the street, `rX` a raise by X pots after the call. A turn is solved to the end of the hand over all
//! rivers, whose bets are the usual ones for both.
//!
//! What the game is worth to the bot lies between what it wins for sure and what a perfect answer to the other one's play wins. The middle of the two is the value, and
//! `gap` how far they are apart, both in blinds. One line of JSON a spot; the first line says how many hands were played and how often there was a spot. `--done`: what an
//! earlier run with the same words wrote; its spots aren't solved again.

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering::Relaxed};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use abstract_game::{Offers, TableMenus};
use cfr::Rng;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Chips, Config, State, Street};
use search::agents::{self, Shared};
use search::cards::mix;
use search::solve::{solve_street_values_with, Inputs, Settings, StreetSolve};
use search::street::{player_of, pot_seats, tolerance};
use serde_json::json;

/// The bot's chair.
const ME: usize = 0;

#[derive(Clone, Debug, Default, PartialEq)]
struct Set {
    bets: Vec<f64>,
    raises: Vec<f64>,
}

impl Set {
    fn parse(text: &str) -> Result<Set, String> {
        let mut set = Set::default();
        for word in text.split('+').filter(|w| !w.is_empty()) {
            let size = word.get(1..).and_then(|x| x.parse::<f64>().ok()).filter(|x| *x > 0.0).ok_or(format!("{word}: bX or rX"))?;
            match &word[..1] {
                "b" => set.bets.push(size),
                "r" => set.raises.push(size),
                _ => return Err(format!("{word}: bX or rX")),
            }
        }
        Ok(set)
    }
}

/// The file's own bets, and the set's beside them for one seat on one street.
struct More<'a> {
    own: &'a TableMenus,
    seat: usize,
    set: &'a Set,
}

impl Offers for More<'_> {
    fn offer(&self, state: &State, out: &mut Vec<Action>) {
        self.own.offer(state, out);
        // Where the file has no raise left the bot has none either.
        let raises = |a: &Action| matches!(a, Action::RaiseTo(_));
        let (Some(legal), true) = (state.legal_actions().raise, state.current_player() == Some(self.seat) && out.iter().any(raises)) else { return };
        let (pot, most) = (state.pot() as f64, state.max_bet());
        let call = (most - state.bets()[self.seat]) as f64;
        for share in if most == 0 { &self.set.bets } else { &self.set.raises } {
            let to = most + (share * (pot + call)).round() as Chips;
            let near = |a: &Action| matches!(a, Action::RaiseTo(x) if x.abs_diff(to) <= tolerance(state));
            if to >= legal.min_to && to < legal.max_to && !out.iter().any(near) {
                out.push(Action::RaiseTo(to));
            }
        }
        out.sort_by_key(|a| if let Action::RaiseTo(x) = a { *x } else { 0 });
    }

    fn merges_limp_lines(&self) -> bool {
        self.own.merges_limp_lines()
    }
}

/// What the spot is worth to `me`, in chips, and how far the two bounds are apart.
fn worth(solve: &StreetSolve, weights: &[&[f64]; 2], me: usize, pot: f64) -> [f64; 2] {
    let (follow, best) = (solve.root_values.as_ref().expect("asked for"), solve.best_response.as_ref().expect("asked for"));
    // The solver scales each range to a largest weight of 1.
    let scaled = |p: usize| {
        let most = solve.combos[p].iter().map(|&c| weights[p][c]).fold(0.0, f64::max);
        solve.combos[p].iter().map(move |&c| weights[p][c] / most)
    };
    let follows = [0, 1].map(|p| scaled(p).zip(&follow[p]).map(|(w, v)| w * v).sum::<f64>());
    let replies = [0, 1].map(|p| scaled(p).zip(&solve.combos[p]).map(|(w, &c)| w * best[p][c]).sum::<f64>());
    // Together they win the pot, and nothing else.
    let unit = (follows[0] + follows[1]) / pot;
    let (most, least) = (replies[me] / unit, pot - replies[1 - me] / unit);
    [(most + least) / 2.0, most - least]
}

fn deal(seed: u64, n: u64) -> State {
    State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, n as usize % 6).expect("a table"), mix(mix(seed) ^ n))
}

/// Plays hand `n` by the files and gives every start of a turn or river of two with the bot in it and chips behind both.
fn spots(seed: u64, n: u64, own: &Shared, others: &[Shared]) -> Vec<State> {
    let (mut state, mut out, mut probs) = (deal(seed, n), vec![], ActionProbs::new());
    let (mut draws, mut last) = (Rng::new(mix(mix(seed) ^ n) ^ 0x6d6f_7265), Street::Preflop);
    let theirs = &others[(n / 6) as usize % others.len()];
    while let Some(seat) = state.current_player() {
        if state.is_folded(ME) {
            break;
        }
        if state.street() != last {
            last = state.street();
            let two = (0..6).filter(|&s| !state.is_folded(s)).count() == 2;
            if two && matches!(last, Street::Turn | Street::River) && (0..6).all(|s| state.is_folded(s) || state.stacks()[s] > 0) {
                out.push(state.clone());
            }
        }
        probs.clear();
        (if seat == ME { own } else { theirs }).action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
        let action = probs.sample(draws.next_f64()).expect("a move");
        state.apply(action).expect("a legal move");
    }
    out
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = args.chunks_exact(2).map(|x| (x[0].as_str(), x[1].as_str())).collect();
    let get = |key: &str| args.get(key).copied().ok_or(format!("{key} is needed"));
    let number = |key: &str, or: f64| args.get(key).map_or(Ok(or), |x| x.parse::<f64>().map_err(|_| format!("{key} {x}: a number")));
    let (hands, seed, threads) = (number("--hands", 100_000.0)? as u64, number("--seed", 0.0)? as u64, number("--threads", 4.0)? as usize);
    let want = [number("--turns", 100.0)?, number("--rivers", 200.0)?];
    let names: Vec<&str> = get("--sets")?.split(';').collect();
    let sets: Vec<Set> = names.iter().map(|x| Set::parse(x)).collect::<Result<_, _>>()?;
    let over = agents::over_reader(get("--over")?).ok_or("--over over:OPTIONS@FILE")??.0;
    let own: Shared = Arc::clone(over.base());
    let file = get("--over")?.split_once('@').expect("over:OPTIONS@FILE").1;
    let menus = agents::strategy(file)?.table.ok_or("the searcher's file: a plain one of ours")?.game().menus().clone();
    let others: Vec<Shared> = get("--table")?.split(',').map(|x| agents::strategy(x).map(|o| o.strategy)).collect::<Result<_, _>>()?;
    let (stop, iters) = (number("--stop", 0.0005)?, number("--iters", 4_000.0)? as u32);
    let base = over.settings();
    let settings = Settings { turn_target: stop, river_target: stop, turn_iterations: iters, river_iterations: iters, turn_threads: 1, play: subgame::Play::Average, ..base.clone() };

    // First the hands, to know how often there is a spot and how big its pot is.
    let (next, found) = (AtomicU64::new(0), Mutex::new(Vec::<(u64, usize, f64)>::new()));
    std::thread::scope(|s| {
        for _ in 0..threads {
            s.spawn(|| loop {
                let from = next.fetch_add(200, Relaxed);
                if from >= hands {
                    break;
                }
                let mut here = vec![];
                for n in from..(from + 200).min(hands) {
                    here.extend(spots(seed, n, &own, &others).iter().map(|x| (n, (x.street() == Street::River) as usize, x.pot() as f64 / 100.0)));
                }
                found.lock().unwrap().extend(here);
            });
        }
    });
    let mut found = found.into_inner().unwrap();
    found.sort_by_key(|x| (x.0, x.1));
    let pots = [0, 1].map(|k| found.iter().filter(|x| x.1 == k).map(|x| x.2).sum::<f64>());
    let count = [0, 1].map(|k| found.iter().filter(|x| x.1 == k).count());
    let mut chosen: Vec<(u64, usize, f64)> = vec![];
    for &(n, k, pot) in &found {
        let p = (want[k] * pot / pots[k]).min(1.0);
        if Rng::new(mix(seed ^ mix(2 * n + k as u64) ^ 0x7069_636b)).next_f64() < p {
            chosen.push((n, k, p));
        }
    }
    println!("{}", json!({"hands": hands, "turns": count[0], "rivers": count[1], "pots": pots, "chosen": chosen.len(), "sets": names}));

    let first = number("--first", 0.0)? as usize;
    let done: Vec<usize> = match args.get("--done") {
        Some(file) => {
            let text = std::fs::read_to_string(file).map_err(|e| format!("{file}: {e}"))?;
            text.lines().filter_map(|l| Some(serde_json::from_str::<serde_json::Value>(l).ok()?["spot"].as_u64()? as usize)).collect()
        }
        None => vec![],
    };
    let at = AtomicUsize::new(first);
    std::thread::scope(|s| {
        for _ in 0..threads {
            s.spawn(|| loop {
                let i = at.fetch_add(1, Relaxed);
                let Some(&(n, k, p)) = chosen.get(i) else { break };
                if done.contains(&i) {
                    continue;
                }
                let street = [Street::Turn, Street::River][k];
                let state = spots(seed, n, &own, &others).into_iter().find(|x| x.street() == street).expect("the same hand");
                let from = Instant::now();
                let ranges = over.guess_at(&PublicState::new(&state), street, ME);
                let (seats, me, pot) = (pot_seats(&state), player_of(&state, ME), state.pot() as f64);
                let ranged = from.elapsed().as_secs_f64();
                let weights = seats.map(|x| ranges.seat(x));
                let solve = |set: &Set| {
                    let menu = More { own: &menus, seat: ME, set };
                    let inputs = Inputs { start: &state, board: state.board(), weights, extras: vec![], frozen: vec![], searcher: me };
                    solve_street_values_with(&menu, &settings, &inputs, true).map(|x| {
                        let [value, gap] = worth(&x, &weights, me, pot);
                        json!([value / 100.0, gap / 100.0, x.tree.nodes.len(), x.iterations, (x.ms / 100.0).round() / 10.0])
                    })
                };
                let solved: Result<Vec<_>, _> = std::iter::once(&Set::default()).chain(&sets).map(solve).collect();
                match solved {
                    Ok(rows) => println!("{}", json!({
                        "spot": i, "hand": n, "street": k, "in_position": me == 1, "times": 1.0 / p, "pot": pot / 100.0, "behind": seats.map(|x| state.stacks()[x]).into_iter().min().unwrap() as f64 / 100.0,
                        "ranges": (ranged * 10.0).round() / 10.0, "today": rows[0], "more": &rows[1..],
                    })),
                    Err(e) => println!("{}", json!({"spot": i, "hand": n, "street": k, "times": 1.0 / p, "pot": pot / 100.0, "failed": e.0})),
                }
            });
        }
    });
    Ok(())
}

//! How fast do public moves tell strong players' families apart (`docs/research/runs/siblings/README.md`)?
//!
//! ```text
//! families --file NAME --others NAME --models 'NAME[;NAME...]' --seed N [--first 0] [--sessions 40] [--hands 300] [--threads 4]
//! ```
//!
//! The file sits in seat 0 with the button going round, `--others` in the five other seats, 100 big blinds. For every move of theirs each model says how likely it was,
//! over all hands that the player could hold by its own earlier moves of this hand as this very model reads them: we see our two cards, the board and the moves, nothing else.
//! A move counts as the council's notes count it, by its kind (fold, check, call, raise), never as less likely than 0.002; and beside it with its very size too.
//!
//! A JSON line for each hand: `s` the session, `h` its hand, `p` a list for each other seat that moved: the seat, whether its cards were shown, and for each street with a move of it
//! `[street, moves, then for each model: ln of the chance by kind, by kind and size, what the model would expect of the first, its variance, ln of the chance by kind with the cards
//! that it held]`. The last one is only for hands that were shown.

use std::collections::HashMap;
use std::sync::Arc;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Rng, State};
use rayon::prelude::*;
use search::cards::mix;
use serde_json::{json, Value};

const PLAYERS: usize = 6;
/// The least chance of a move for a hand that nobody saw, and for one that was shown (`council::reading`, `council::notes`).
const LEAST: f64 = 0.002;
const LEAST_SHOWN: f64 = 0.02;

type Shared = Arc<dyn Strategy + Send + Sync>;

/// What one model thinks that a player holds, by the kinds of its moves and by their sizes too.
#[derive(Clone)]
struct Guess {
    kind: Vec<f64>,
    size: Vec<f64>,
}

/// The chance of a move over a range, and the range after it.
fn weigh(range: &mut [f64], chance: impl Fn(usize) -> f64) -> f64 {
    let before: f64 = range.iter().sum();
    range.iter_mut().enumerate().for_each(|(i, w)| *w *= chance(i).max(LEAST));
    if before > 0.0 { range.iter().sum::<f64>() / before } else { 1.0 }
}

fn plays(who: &dyn Strategy, state: &State, seat: usize, rng: &mut Rng, probs: &mut ActionProbs) -> Action {
    probs.clear();
    who.action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
    let mut x = rng.below(1 << 53) as f64 / (1u64 << 53) as f64;
    for &(action, p) in probs.as_slice() {
        x -= p;
        if x < 0.0 {
            return action;
        }
    }
    probs.as_slice().iter().rev().find(|m| m.1 > 0.0).expect("a move").0
}

fn hand(file: &dyn Strategy, others: &dyn Strategy, models: &[Shared], config: &Config, seed: u64) -> Vec<Value> {
    let (mut state, mut rng, mut probs) = (State::from_seed(config, seed), Rng::new(mix(seed ^ 0x6661_6d69)), ActionProbs::new());
    let ours = state.hole_cards(0);
    let all: Vec<[Card; 2]> = (0..52u8).flat_map(|a| (0..a).map(move |b| [a, b])).filter(|h| h.iter().all(|c| !ours.contains(c))).collect();
    let mut guesses: Vec<Vec<Guess>> = vec![vec![Guess { kind: vec![1.0; all.len()], size: vec![1.0; all.len()] }; models.len()]; PLAYERS];
    // By seat and street: how many moves, and five numbers for each model.
    let mut sums = vec![[const { None::<(u32, Vec<[f64; 5]>)> }; 4]; PLAYERS];
    while let Some(seat) = state.current_player() {
        let action = plays(if seat == 0 { file } else { others }, &state, seat, &mut rng, &mut probs);
        if seat != 0 {
            let public = PublicState::new(&state);
            let free = state.max_bet() == state.bets()[seat];
            let held = state.hole_cards(seat);
            let mine = all.iter().position(|h| h.contains(&held[0]) && h.contains(&held[1])).expect("he can't hold ours");
            let to = &mut sums[seat][state.street().index()];
            let (moves, numbers) = to.get_or_insert_with(|| (0, vec![[0.0; 5]; models.len()]));
            *moves += 1;
            for ((model, guess), n) in models.iter().zip(&mut guesses[seat]).zip(numbers) {
                for range in [&mut guess.kind, &mut guess.size] {
                    range.iter_mut().zip(&all).filter(|(_, h)| h.iter().any(|c| state.board().contains(c))).for_each(|(w, _)| *w = 0.0);
                }
                let live: Vec<usize> = (0..all.len()).filter(|&i| guess.kind[i] > 0.0).collect();
                let hands: Vec<[Card; 2]> = live.iter().map(|&i| all[i]).collect();
                let ask = |action: Action| {
                    let (mut out, mut wide) = (vec![0.0; hands.len()], vec![0.0; all.len()]);
                    model.action_prob_for_range(&public, action, &hands, &mut out);
                    live.iter().zip(out).for_each(|(&i, p)| wide[i] = p);
                    wide
                };
                let (gives, calls) = if free { (ask(Action::Check), None) } else { (ask(Action::Fold), Some(ask(Action::Call))) };
                let calls = calls.as_ref();
                let raises = |i: usize| (1.0 - gives[i] - calls.map_or(0.0, |c| c[i])).max(0.0);
                let kind: Box<dyn Fn(usize) -> f64> = match action {
                    Action::Fold | Action::Check => Box::new(|i| gives[i]),
                    Action::Call => Box::new(|i| calls.expect("a bet")[i]),
                    Action::RaiseTo(_) => Box::new(raises),
                };
                // What the model itself expects here, before it sees the move.
                let share = |chance: &dyn Fn(usize) -> f64| -> f64 {
                    let all: f64 = guess.kind.iter().sum();
                    (guess.kind.iter().enumerate().map(|(i, w)| w * chance(i)).sum::<f64>() / all.max(1e-300)).clamp(0.0, 1.0)
                };
                let kinds = [share(&|i| gives[i]), calls.map_or(0.0, |c| share(&|i| c[i])), share(&raises)];
                let mean: f64 = kinds.iter().map(|&q| q * q.max(LEAST).ln()).sum();
                let square: f64 = kinds.iter().map(|&q| q * q.max(LEAST).ln().powi(2)).sum();
                let up = kind(mine).max(LEAST_SHOWN).ln();
                let exact = if let Action::RaiseTo(_) = action { Some(ask(action)) } else { None };
                n[0] += weigh(&mut guess.kind, &kind).ln();
                n[1] += weigh(&mut guess.size, |i| exact.as_ref().map_or_else(|| kind(i), |e| e[i])).ln();
                n[2] += mean;
                n[3] += (square - mean * mean).max(0.0);
                n[4] += up;
            }
        }
        state.apply(action).expect("a move");
    }
    let shown = state.active_mask().count_ones() >= 2;
    let round = |x: f64| (x * 1e4).round() / 1e4;
    (1..PLAYERS).filter_map(|seat| {
        let streets: Vec<Value> = sums[seat].iter().enumerate().filter_map(|(s, x)| x.as_ref().map(|(moves, n)| json!([s, moves, n.iter().map(|v| v.map(round)).collect::<Vec<_>>()]))).collect();
        (!streets.is_empty()).then(|| json!([seat, shown && !state.is_folded(seat), streets]))
    }).collect()
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = args.chunks_exact(2).map(|x| (x[0].as_str(), x[1].as_str())).collect();
    let need = |k: &str| args.get(k).copied().ok_or(format!("{k} is missing"));
    let number = |k: &str, d: u64| args.get(k).map_or(Ok(d), |v| v.parse::<u64>().map_err(|_| format!("{k} {v}: a number")));
    let open = |name: &str| search::agents::strategy(name).map(|x| x.strategy);
    let (file, others) = (open(need("--file")?)?, open(need("--others")?)?);
    let models = need("--models")?.split(';').map(open).collect::<Result<Vec<Shared>, String>>()?;
    let seed = need("--seed")?.parse::<u64>().map_err(|_| "--seed")?;
    let (first, sessions, hands) = (number("--first", 0)?, number("--sessions", 40)?, number("--hands", 300)?);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", 4)? as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (first * hands..(first + sessions) * hands).into_par_iter().for_each(|i| {
            let config = Config::new(&[10_000; PLAYERS], 50, 100, 0, (i % PLAYERS as u64) as usize).expect("a table");
            println!("{}", json!({"s": i / hands, "h": i % hands, "p": hand(&*file, &*others, &models, &config, mix(mix(seed) ^ i))}));
        })
    });
    Ok(())
}

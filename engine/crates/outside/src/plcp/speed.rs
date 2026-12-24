//! How long the reader takes for one question, on one thread.
//!
//! The situations come from hands where six players pick among the bot's own moves by its own chances, so they are
//! the ones a match asks about. Each is asked three times over: the first time the parts of the file it needs
//! may have to come from the disk, the second time they are in memory, and the third time this thread has just
//! answered it.

use std::hint::black_box;
use std::time::Instant;

use lbr::{combo_cards, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Card, Config, Rng, State, Street};
use serde_json::{json, Value};

use super::reader::{drawn, Reader};

/// `n` situations a street that the bot gets into against itself, with the hand its player holds.
fn situations(reader: &Reader, n: usize, seed: u64) -> [Vec<State>; 4] {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut out: [Vec<State>; 4] = Default::default();
    let mut rng = Rng::new(seed);
    while out.iter().any(|s| s.len() < n) {
        let mut state = State::from_seed(&config, rng.next_u64());
        while let Some(seat) = state.current_player() {
            let street = &mut out[state.street().index()];
            if street.len() < n {
                street.push(state.clone());
            }
            let public = PublicState::new(&state);
            let at = reader.situation(&public);
            let hole = state.hole_cards(seat);
            let answer = reader.answer(&at, hole, state.board());
            let u = rng.next_u64() as f64 / u64::MAX as f64;
            state.apply(drawn(&answer.chances, u)).expect("legal");
        }
    }
    out
}

/// Microseconds a call of `ask` takes over `list`: the average, the middle one and the 99th of 100.
fn timed(list: &[State], mut ask: impl FnMut(&PublicState<'_>, [Card; 2])) -> Value {
    let mut each: Vec<f64> = list
        .iter()
        .map(|s| {
            let hole = s.hole_cards(s.current_player().expect("someone is to act"));
            let started = Instant::now();
            ask(&PublicState::new(s), hole);
            started.elapsed().as_secs_f64() * 1e6
        })
        .collect();
    each.sort_by(f64::total_cmp);
    let at = |share: f64| each[((each.len() - 1) as f64 * share) as usize];
    let mean = each.iter().sum::<f64>() / each.len() as f64;
    json!({"mean": mean, "p50": at(0.5), "p99": at(0.99)})
}

/// Times one hand and all hands over `n` situations a street.
pub fn measure(reader: &Reader, n: usize, seed: u64) -> Value {
    let found = situations(reader, n, seed);
    let mut out = json!({"situations": n, "unit": "microseconds, one thread"});
    let hands: Vec<_> = (0..NUM_COMBOS).map(combo_cards).collect();
    let mut chances = vec![0.0; NUM_COMBOS];
    for street in Street::ALL {
        let list = &found[street.index()];
        let one = |s: &PublicState<'_>, hole| {
            black_box(reader.answer(&reader.situation(s), hole, s.board()));
        };
        let all = |s: &PublicState<'_>, _| {
            black_box(reader.all_hands(s));
        };
        let from_disk = timed(list, all);
        let in_memory = {
            // What this thread keeps is pushed out by asking about the other situations in between.
            Reader::forget();
            timed(list, |s, h| {
                all(s, h);
                Reader::forget();
            })
        };
        let mut again = |s: &PublicState<'_>, hole| {
            let a = reader.situation(s).moves().first().copied();
            let Some(a) = a else { return all(s, hole) };
            reader.action_prob_for_range(s, a, &hands, &mut chances);
        };
        let kept: Vec<Value> = list
            .iter()
            .take(n.min(64))
            .map(|s| {
                again(&PublicState::new(s), [0, 1]);
                timed(std::slice::from_ref(s), &mut again)["mean"].clone()
            })
            .collect();
        let kept: f64 = kept.iter().filter_map(Value::as_f64).sum::<f64>() / kept.len() as f64;
        out[format!("{street:?}").to_lowercase()] = json!({
            "one hand": timed(list, one),
            "all hands, first time": from_disk,
            "all hands, in memory": in_memory,
            "one move for all hands, just asked": kept,
        });
    }
    out
}

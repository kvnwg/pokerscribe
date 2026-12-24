//! Where one version's lead over another comes from, by how many players saw the river: both play the same hands, so a
//! hand's difference belongs to the number of players at its river's start.
//!
//! ```text
//! by_players ARM_A,ARM_B TABLE SEED STREAM FIRST SESSIONS HANDS THREADS
//! ```
//!
//! TABLE as `exam play` takes it. It prints a JSON line: for no river, then for 2, 3, 4, 5 and 6 players, the hands, how many of them went
//! differently, and the sum and the sum of squares of B's chips minus A's.

use std::collections::HashMap;
use std::sync::Mutex;

use arena::{SessionConfig, SessionSeen};
use exam::play::{open, play_seen, Others};
use nlhe::{Config, State, Street};
use serde_json::json;

/// The players at the river's start, 0 if the hand ended before it.
fn at_the_river(end: &State) -> usize {
    let table = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), end.ante(), end.button()).expect("a table");
    let mut s = State::new(&table, *end.deal()).expect("a deal");
    for m in end.history() {
        if s.street() == Street::River {
            break;
        }
        s.apply(m.action).expect("it was played");
    }
    match s.street() == Street::River && !s.is_terminal() {
        true => s.active_mask().count_ones() as usize,
        false => 0,
    }
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [arms, table, numbers @ ..] = args.as_slice() else {
        return Err("by_players ARM_A,ARM_B TABLE SEED STREAM FIRST SESSIONS HANDS THREADS".into());
    };
    let number = |i: usize| -> Result<u64, String> {
        numbers.get(i).ok_or("too few arguments")?.parse().map_err(|_| "not a number".to_string())
    };
    let arms = open(&arms.split(',').collect::<Vec<_>>())?;
    if arms.len() != 2 {
        return Err("two versions".into());
    }
    let others = match table.strip_prefix("strong:") {
        Some(name) => Others::Strong(open(&[name])?.remove(0)),
        None => Others::weak(table)?,
    };
    let config = SessionConfig {
        first: number(2)?,
        hands: number(4)? as u32,
        threads: number(5)? as usize,
        ..SessionConfig::new(number(0)?, number(3)?)
    };
    // What the first version to finish a hand won in it, until the other has.
    let open_hands: Mutex<HashMap<(u64, u64), (usize, f64, usize)>> = Mutex::default();
    let sums = Mutex::new([[0.0f64; 4]; 6]);
    play_seen(&config, number(1)?, &others, &arms, &|x: SessionSeen<'_>| {
        let players = at_the_river(&x.hand.state);
        let mut waiting = open_hands.lock().expect("no panics");
        let Some((arm, won, there)) = waiting.remove(&(x.session, x.number)) else {
            waiting.insert((x.session, x.number), (x.arm, x.won, players));
            return;
        };
        drop(waiting);
        assert!(arm != x.arm && there == players, "both see the same river");
        let d = if x.arm == 1 { x.won - won } else { won - x.won };
        let mut sums = sums.lock().expect("no panics");
        let row = &mut sums[players.saturating_sub(1)];
        for (s, v) in row.iter_mut().zip([1.0, (d != 0.0) as u8 as f64, d, d * d]) {
            *s += v;
        }
    })?;
    println!("{}", json!({ "table": table, "by players": sums.into_inner().expect("no panics") }));
    Ok(())
}

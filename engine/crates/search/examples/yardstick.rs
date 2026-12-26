//! Looks at the yardstick (`search::yardstick`) at work, on practice hands. $0.
//!
//!   yardstick clock NAME HANDS SEED     NAME (a yardstick: name) in all six seats: its solves by street and players, their time and size
use std::collections::BTreeMap;
use std::time::Instant;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Config, Rng, State, Street};
use search::cards::mix;
use search::yardstick::seat::Solved;

fn unit(seed: u64) -> f64 {
    (Rng::new(seed).next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [mode, name, hands, seed] = &args[..] else { return Err("clock NAME HANDS SEED".into()) };
    assert_eq!(mode, "clock");
    let (bot, _) = search::agents::yardstick_reader(name).ok_or("a yardstick: name")??;
    let (hands, seed): (u64, u64) = (hands.parse().map_err(|_| "HANDS")?, seed.parse().map_err(|_| "SEED")?);
    let from = Instant::now();
    // By street and players in the pot: solves, ms, the longest, decision points, leaves.
    let mut seen: BTreeMap<(usize, usize), [f64; 5]> = BTreeMap::new();
    let mut probs = ActionProbs::new();
    for deal in 0..hands {
        let own = mix(mix(seed) ^ deal);
        let config = Config::new(&[10_000; 6], 50, 100, 0, deal as usize % 6).map_err(|e| format!("{e:?}"))?;
        let mut state = State::from_seed(&config, own);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            probs.clear();
            let before = bot.counts();
            let clock = Instant::now();
            bot.action_probs(&public, state.hole_cards(seat), &mut probs);
            let ms = clock.elapsed().as_secs_f64() * 1000.0;
            if bot.counts().solves != before.solves {
                let s = bot.solved(&public, state.street(), state.history().len()).ok_or("a solve")?;
                let (players, size) = match &*s {
                    Solved::Two(s) => (2, [s.tree.decisions(), s.table_leaves + s.equity_leaves]),
                    Solved::More(s) => (s.tree.state(0).active_mask().count_ones() as usize, [s.tree.decisions(), s.tree.leaves()]),
                };
                let e = seen.entry((state.street().index(), players)).or_default();
                *e = [e[0] + 1.0, e[1] + ms, e[2].max(ms), e[3] + size[0] as f64, e[4] + size[1] as f64];
            }
            state.apply(probs.sample(unit(mix(own ^ state.history().len() as u64))).expect("a move")).expect("legal");
        }
    }
    let all = from.elapsed().as_secs_f64();
    println!("{hands} hands in {all:.1} s, {:.2} s a hand", all / hands as f64);
    for ((street, players), e) in seen {
        let name = [Street::Preflop, Street::Flop, Street::Turn, Street::River][street];
        println!("{name:?} {players}: {} solves, {:.0} ms each, longest {:.0}, {:.0} decision points, {:.0} leaves", e[0], e[1] / e[0], e[2], e[3] / e[0], e[4] / e[0]);
    }
    println!("{:?}", bot.counts());
    Ok(())
}

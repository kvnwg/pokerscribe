//! With one opponent LBR6 is `lbr`'s rule exactly: the same ranges after every action and the
//! same value for every option at every decision after the flop, with and without a rake,
//! with equal and unequal stacks (side pots, calls all in for less).

mod common;

use std::sync::Arc;

use common::Hashed;
use lbr::{bets_fcpa, Lbr, LbrConfig};
use lbr6::{draw_action as draw, Lbr6, Lbr6Config, Shared};
use nlhe::{Config, Deal, Rake, Rng, State, Street};

fn agree(stacks: [u32; 2], rake: Rake, hands: u64, seed: u64) -> (u64, u64) {
    let opponent = Hashed { salt: seed };
    let shared: Shared = Arc::new(opponent);
    let lbr_config = LbrConfig::new(&bets_fcpa(), Street::Flop);
    let lbr6_config = Arc::new(Lbr6Config::local_from(&lbr6::bets_fcpa(), 1));
    let mut rng = Rng::new(seed);
    let (mut decisions, mut bets) = (0u64, 0u64);
    for h in 0..hands {
        let button = (h % 2) as usize;
        let me = ((h / 2) % 2) as usize;
        let config = Config::new(&stacks, 50, 100, 0, button).unwrap();
        let deal = Deal::from_seed(rng.next_u64(), 2, button);
        let mut state = State::new(&config, deal).unwrap();
        let hole = deal.hole[me];
        let mut lbr = Lbr::new(&lbr_config, &opponent, me, hole, 1).with_rake(rake);
        let mut strategies: Vec<Option<Shared>> = vec![None, None];
        strategies[1 - me] = Some(Arc::clone(&shared));
        let mut lbr6 = Lbr6::new(Arc::clone(&lbr6_config), strategies, me, hole, 1).with_rake(rake);
        while !state.is_terminal() {
            let p = state.current_player().unwrap();
            let action = if p == me {
                let a = lbr.evaluate(&state);
                let b = lbr6.evaluate(&state);
                assert_eq!(a.options.len(), b.options.len(), "hand {h}");
                for (x, y) in a.options.iter().zip(&b.options) {
                    assert_eq!(x.0, y.0, "hand {h}: the same options");
                    let scale = 1.0f64.max(x.1.abs());
                    assert!(
                        (x.1 - y.1).abs() <= 1e-9 * scale,
                        "hand {h}, {:?}: lbr {} and LBR6 {}",
                        x.0,
                        x.1,
                        y.1
                    );
                }
                assert_eq!(a.action, b.action, "hand {h}: the same choice");
                if state.street() != Street::Preflop {
                    decisions += 1;
                    bets += (a.options.len() - 1) as u64;
                }
                a.action
            } else {
                let a = draw(
                    &opponent,
                    &state,
                    deal.hole[p],
                    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64,
                );
                lbr.observe(&state, a);
                lbr6.observe(&state, a);
                // The same range, up to normalization.
                let (x, y) = (lbr.range(), lbr6.range(p));
                let (tx, ty) = (x.total(), y.total());
                for (wx, wy) in x.weights().iter().zip(y.weights()) {
                    assert!(
                        (wx / tx - wy / ty).abs() < 1e-12,
                        "hand {h}: the ranges differ"
                    );
                }
                a
            };
            state.apply(action).unwrap();
        }
    }
    (decisions, bets)
}

#[test]
fn lbr6_is_lbr_heads_up() {
    let (decisions, bets) = agree([10_000, 10_000], Rake::NONE, 300, 1);
    assert!(
        decisions > 300 && bets > 300,
        "{decisions} decisions, {bets} bets weighed"
    );
}

#[test]
fn lbr6_is_lbr_heads_up_with_short_stacks_and_a_rake() {
    // 23 and 61 big blinds: calls and raises all in for less, and a 5% rake capped at 3 big
    // blinds with no flop no drop.
    let rake = Rake::new(500, Some(300), true);
    let (decisions, _) = agree([2_300, 6_100], rake, 300, 2);
    assert!(decisions > 200);
}

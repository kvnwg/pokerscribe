//! LBR6 uses only its own cards, what is public and the opponents' strategies: changing the
//! opponents' hidden cards and the board still to come changes nothing it computes, at any
//! decision, bit for bit.

mod common;

use std::sync::Arc;

use common::Hashed;
use lbr::card_mask;
use lbr6::{bets_wide, draw_action, Bet, Equity, Lbr6, Lbr6Config, Shared, StreetPolicy};
use nlhe::{Card, Config, Deal, Rng, State};

/// The same hand with every card LBR6 can't see dealt again: the opponents' hole cards and
/// the board cards not yet face up.
fn redeal(state: &State, me: usize, rng: &mut Rng) -> State {
    let deal = state.deal();
    let n = state.num_players();
    let shown = state.board().len();
    let mut dead = card_mask(&deal.hole[me]) | card_mask(&deal.board[..shown]);
    let mut take = || loop {
        let c = rng.below(52) as Card;
        if dead & (1 << c) == 0 {
            dead |= 1 << c;
            return c;
        }
    };
    let mut hole: Vec<[Card; 2]> = deal.hole[..n].to_vec();
    for (s, h) in hole.iter_mut().enumerate() {
        if s != me {
            *h = [take(), take()];
        }
    }
    let mut board = deal.board;
    for slot in board.iter_mut().skip(shown) {
        *slot = take();
    }
    let config = Config::new(
        state.starting_stacks(),
        state.small_blind(),
        state.big_blind(),
        state.ante(),
        state.button(),
    )
    .unwrap();
    let mut s = State::new(&config, Deal::new(&hole, board).unwrap()).unwrap();
    for m in state.history() {
        s.apply(m.action).unwrap();
    }
    s
}

#[test]
fn hidden_cards_change_nothing() {
    let players = 4;
    let strategies: Vec<Shared> = (0..players as u64)
        .map(|k| Arc::new(Hashed { salt: 100 + k }) as Shared)
        .collect();
    let mut wide_preflop = lbr6::bets_wide_preflop();
    wide_preflop.push(Bet::Pot(0.75));
    let config = Arc::new(Lbr6Config {
        streets: [
            StreetPolicy::Local { bets: wide_preflop },
            StreetPolicy::Local { bets: bets_wide() },
            StreetPolicy::Local { bets: bets_wide() },
            StreetPolicy::Local { bets: bets_wide() },
        ],
        equity: Equity {
            preflop_boards: 40,
            flop_boards: Some(60),
        },
        name: "test".into(),
    });
    let mut rng = Rng::new(9);
    let mut decisions = 0;
    for h in 0..40u64 {
        let button = (h % players as u64) as usize;
        let me = ((h / 3) % players as u64) as usize;
        let config_t = Config::new(&[10_000, 7_300, 10_000, 4_100], 50, 100, 0, button).unwrap();
        let deal = Deal::from_seed(rng.next_u64(), players, button);
        let mut state = State::new(&config_t, deal).unwrap();
        let seats: Vec<Option<Shared>> = (0..players)
            .map(|s| (s != me).then(|| Arc::clone(&strategies[s])))
            .collect();
        let mut a = Lbr6::new(Arc::clone(&config), seats.clone(), me, deal.hole[me], h);
        let mut b = Lbr6::new(Arc::clone(&config), seats, me, deal.hole[me], h);
        let mut other_rng = Rng::new(1000 + h);
        while !state.is_terminal() {
            let p = state.current_player().unwrap();
            let other = redeal(&state, me, &mut other_rng);
            let action = if p == me {
                let x = a.evaluate(&state);
                let y = b.evaluate(&other);
                assert_eq!(x, y, "hand {h}: hidden cards changed LBR6's evaluation");
                decisions += 1;
                x.action
            } else {
                let u = (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
                let action = draw_action(strategies[p].as_ref(), &state, deal.hole[p], u);
                a.observe(&state, action);
                b.observe(&other, action);
                assert_eq!(a.range(p).weights(), b.range(p).weights());
                action
            };
            state.apply(action).unwrap();
        }
    }
    assert!(decisions >= 40, "{decisions} decisions");
}

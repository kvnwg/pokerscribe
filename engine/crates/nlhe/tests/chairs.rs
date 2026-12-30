//! Empty chairs: a hand of three, four or five at a table of six is the same hand, chip for chip, at every moment ([`nlhe::Chairs`]).

use nlhe::{Action, BruteForceRanker, Chairs, Config, Rng, State, Street};

/// Any legal move, raises of any size among them.
fn any(s: &State, rng: &mut Rng) -> Action {
    let legal = s.legal_actions();
    let dice = rng.next_u64();
    let raise = legal.raise.map(|r| Action::RaiseTo(r.min_to + (dice >> 8) as u32 % (r.max_to - r.min_to + 1).min(if dice & 64 == 0 { 600 } else { u32::MAX })));
    match (dice % 8, raise) {
        (0, _) if !legal.check => Action::Fold,
        (1..=2, Some(raise)) => raise,
        _ if legal.check => Action::Check,
        _ => Action::Call,
    }
}

/// Everything about `real` that anybody at the table can see, and everybody's cards, is the same in `laid`.
fn same(at: &Chairs, real: &State, laid: &State) {
    let n = real.num_players();
    assert_eq!(laid.num_players(), at.chairs());
    assert_eq!((laid.street(), laid.board(), laid.pot(), laid.max_bet(), laid.full_raise()), (real.street(), real.board(), real.pot(), real.max_bet(), real.full_raise()));
    assert_eq!((laid.is_terminal(), laid.legal_actions()), (real.is_terminal(), real.legal_actions()));
    assert_eq!(laid.current_player(), real.current_player().map(|s| at.at(s)));
    assert_eq!([laid.button(), laid.small_blind_seat(), laid.big_blind_seat()], [real.button(), real.small_blind_seat(), real.big_blind_seat()].map(|s| at.at(s)));
    for seat in 0..n {
        let chair = at.at(seat);
        assert_eq!((laid.stacks()[chair], laid.bets()[chair], laid.committed()[chair]), (real.stacks()[seat], real.bets()[seat], real.committed()[seat]));
        assert_eq!((laid.is_folded(chair), laid.is_all_in(chair), laid.hole_cards(chair)), (real.is_folded(seat), real.is_all_in(seat), real.hole_cards(seat)));
    }
    for chair in (0..at.chairs()).filter(|c| at.empty() >> c & 1 == 1) {
        assert!(laid.is_folded(chair) && laid.committed()[chair] == 0);
    }
    // The empty chairs fold before anybody moves, and then comes the hand as it was.
    let (before, moves) = laid.history().split_at(at.chairs() - n);
    assert!(before.iter().all(|m| m.action == Action::Fold && m.street == Street::Preflop && at.seat(m.seat as usize).is_none()));
    assert_eq!(moves.len(), real.history().len());
    for (a, b) in moves.iter().zip(real.history()) {
        assert_eq!((a.street, a.action, a.added, a.seat as usize), (b.street, b.action, b.added, at.at(b.seat as usize)));
    }
}

#[test]
fn a_hand_with_empty_chairs_is_the_same_hand() {
    let mut rng = Rng::new(1_320_911);
    let mut showdowns = 0;
    for hand in 0..if cfg!(debug_assertions) { 1_500 } else { 6_000 } {
        let players = 3 + hand % 3;
        let button = rng.next_u64() as usize % players;
        let even = rng.next_u64() % 2 == 0;
        let stacks: Vec<u32> = (0..players).map(|_| if even { 10_000 } else { 60 + rng.next_u64() as u32 % 20_000 }).collect();
        let config = Config::new(&stacks, 50, 100, 0, button).unwrap();
        let at = Chairs::new(&config, 6).expect("a chair is empty");
        let mut real = State::from_seed(&config, rng.next_u64());
        same(&at, &real, &at.laid(&real));
        while real.current_player().is_some() {
            real.apply(any(&real, &mut rng)).unwrap();
            same(&at, &real, &at.laid(&real));
        }
        let (won, laid) = (real.payouts(&BruteForceRanker).unwrap(), at.laid(&real).payouts(&BruteForceRanker).unwrap());
        assert!((0..players).all(|s| laid[at.at(s)] == won[s]));
        assert!((0..6).filter(|&c| at.seat(c).is_none()).all(|c| laid[c] == 0));
        showdowns += (real.active_mask().count_ones() > 1) as u32;
    }
    assert!(showdowns > 300, "{showdowns}");
}

/// The first to act, then the next, are the ones who are missing: the button and the blinds are there as long as three players are.
#[test]
fn the_first_to_act_are_missing() {
    for (players, chairs) in [(5, [0, 1, 2, 4, 5].as_slice()), (4, &[0, 1, 2, 5]), (3, &[0, 1, 2])] {
        for button in 0..players {
            let at = Chairs::new(&Config::new(&vec![100; players], 1, 2, 0, button).unwrap(), 6).unwrap();
            let sit: Vec<usize> = (0..players).map(|k| at.at((button + k) % players)).collect();
            assert_eq!(sit, chairs);
            assert_eq!(at.empty().count_ones() as usize, 6 - players);
            assert!((0..players).all(|s| at.seat(at.at(s)) == Some(s)));
        }
    }
    // A file for five has five chairs.
    let at = Chairs::new(&Config::new(&[100; 4], 1, 2, 0, 2).unwrap(), 5).unwrap();
    assert_eq!((0..4).map(|k| at.at((2 + k) % 4)).collect::<Vec<_>>(), [0, 1, 2, 4]);
}

/// A full table, two players and a table with an ante are left as they are.
#[test]
fn what_cannot_be_laid_out_is_left_alone() {
    let at = |players: usize, ante, chairs| Chairs::new(&Config::new(&vec![100; players], 1, 2, ante, 0).unwrap(), chairs);
    assert_eq!(at(6, 0, 6), None);
    assert_eq!(at(5, 0, 5), None);
    assert_eq!(at(6, 0, 5), None);
    assert_eq!(at(2, 0, 6), None);
    assert_eq!(at(5, 1, 6), None);
    assert!(at(5, 0, 6).is_some());
}

//! `search::quality::rest`: the rest of a river worked out over every hand, held against playing every pair of hands out.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::cards::mix;
use search::quality::rest::{oddness, Asked, Hands, Moves, Rest, ODDS};

/// Somebody who mixes every move at random, but always in the same way for the same hand and spot. `sizes` are its raises, in shares
/// of the pot.
struct Odd {
    seed: u64,
    sizes: Vec<f64>,
}

impl Strategy for Odd {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let mut moves: Vec<Action> = Vec::new();
        moves.extend(legal.check.then_some(Action::Check));
        moves.extend((!legal.check).then_some(Action::Fold));
        moves.extend(legal.call.map(|_| Action::Call));
        if let Some(raise) = legal.raise {
            for share in &self.sizes {
                let to = public.max_bet() + (share * public.pot() as f64) as u32;
                let to = Action::RaiseTo(to.max(raise.min_to).min(raise.max_to));
                if !moves.contains(&to) {
                    moves.push(to);
                }
            }
        }
        let spot = mix(self.seed ^ mix(public.history().len() as u64 * 64 + hole[0] as u64) ^ mix(hole[1] as u64 + 1000));
        let weights: Vec<f64> = (0..moves.len()).map(|k| (mix(spot ^ k as u64) % 5) as f64).collect();
        let total: f64 = weights.iter().sum();
        if total == 0.0 {
            return out.push(moves[0], 1.0);
        }
        moves.iter().zip(weights).filter(|x| x.1 > 0.0).for_each(|(&m, w)| out.push(m, w / total));
    }
}

/// A river of two at a table of three, 12 big blinds each, the button having folded before the flop after calling.
fn river(seed: u64) -> State {
    let config = Config::new(&[1200; 3], 50, 100, 0, 0).unwrap();
    let mut s = State::from_seed(&config, seed);
    for a in [Action::Call, Action::Call, Action::RaiseTo(300), Action::Fold, Action::Call] {
        s.apply(a).unwrap();
    }
    while s.street() != Street::River {
        s.apply(Action::Check).unwrap();
    }
    s
}

/// What `me` wins with the two hands given, everybody mixing, by following every line.
fn by_hand(state: &State, me: usize, holes: [[Card; 2]; 2], way: &dyn Strategy, them: &dyn Strategy, spare: [Card; 2]) -> f64 {
    let Some(seat) = state.current_player() else {
        let deal = state.deal();
        let holes: Vec<[Card; 2]> = (0..3).map(|s| if s == 0 { spare } else if s == me { holes[0] } else { holes[1] }).collect();
        let board: [Card; 5] = state.board().try_into().expect("a river");
        assert_eq!(board, deal.board);
        let shown = state.with_deal(nlhe::Deal::new(&holes, board).unwrap()).unwrap();
        return shown.payouts(&nlhe::EvalRanker).unwrap()[me] as f64;
    };
    let mine = seat == me;
    let mut probs = ActionProbs::new();
    let who = if mine { way } else { them };
    who.action_probs(&PublicState::new(state), holes[!mine as usize], &mut probs);
    let one = |&(a, p): &(Action, f64)| {
        let mut next = state.clone();
        next.apply(a).unwrap();
        p * by_hand(&next, me, holes, way, them, spare)
    };
    probs.as_slice().iter().map(one).sum()
}

#[test]
fn every_pair_of_hands_played_out_gives_the_same_values() {
    let ways = [Odd { seed: 1, sizes: vec![0.5, 9.0] }, Odd { seed: 2, sizes: vec![1.0] }];
    let them = Odd { seed: 3, sizes: vec![0.7, 2.0] };
    for (seed, me) in [(11, 1), (12, 2), (13, 1)] {
        let state = river(seed);
        let hands = Hands::on(state.board());
        assert_eq!(hands.list.len(), 47 * 46 / 2);
        // A few hands each, some of them sharing cards, and one the same for both.
        let some = |salt: u64| -> Vec<f64> {
            (0..hands.list.len() as u64).map(|h| if mix(h ^ salt) % 90 == 0 || h == 500 { (1 + mix(h ^ salt) % 3) as f64 } else { 0.0 }).collect()
        };
        let (mine, theirs) = (some(5), some(6));
        let (mut all, mut sum) = (0.0, [0.0; 2]);
        for (i, a) in hands.list.iter().enumerate().filter(|x| mine[x.0] > 0.0) {
            for (j, b) in hands.list.iter().enumerate().filter(|x| theirs[x.0] > 0.0) {
                if a.iter().any(|c| b.contains(c)) {
                    continue;
                }
                let mut free = (0..52).filter(|c| !a.contains(c) && !b.contains(c) && !state.board().contains(c));
                let spare = [free.next().unwrap(), free.next().unwrap()];
                all += mine[i] * theirs[j];
                for (s, way) in sum.iter_mut().zip(&ways) {
                    *s += mine[i] * theirs[j] * by_hand(&state, me, [*a, *b], way, &them, spare);
                }
            }
        }
        let (a, b, t) = (Asked(&ways[0]), Asked(&ways[1]), Asked(&them));
        let plays: [&dyn Moves; 2] = [&a, &b];
        let rest = Rest { hands: &hands, me, ways: &plays, them: &t, pairs: &[(1, 0), (0, 1)], rare: 0.0 };
        let out = rest.work(&state, &mine, &theirs).unwrap();
        for w in 0..2 {
            assert!((out.values[w] - sum[w] / all).abs() < 1e-6, "{seed} {w}: {} and {}", out.values[w], sum[w] / all);
        }
        assert!((out.values[0] - out.values[1]).abs() > 1.0, "the two play differently");
        // The parts add up to the difference, from either side.
        for (parts, d) in out.parts.iter().zip([out.values[1] - out.values[0], out.values[0] - out.values[1]]) {
            assert!((parts.iter().sum::<f64>() - d).abs() < 1e-6, "{parts:?} {d}");
            assert!(parts.iter().filter(|p| p.abs() > 1e-9).count() > 1, "{parts:?}");
        }
        for odd in &out.odd {
            assert!((odd.iter().sum::<f64>() - 1.0).abs() < 1e-9 && odd.iter().all(|x| *x > -1e-12), "{odd:?}");
        }
        assert_eq!(out.rare, 0.0);
        // Where everything is rare, everybody is the file.
        let rest = Rest { rare: 2.0, ..rest };
        let file = rest.work(&state, &mine, &theirs).unwrap();
        assert!((file.values[0] - out.values[0]).abs() < 1e-6 && (file.values[1] - out.values[0]).abs() < 1e-6);
        assert_eq!((file.parts, file.rare), (vec![[0.0; ODDS]; 2], 1.0));
    }
}

#[test]
fn a_bet_is_as_odd_as_its_nearest_known_size() {
    let state = river(11);
    let public = PublicState::new(&state);
    let known = [Action::Check, Action::RaiseTo(200), Action::RaiseTo(400)];
    let odd = |to: u32| oddness(&public, Action::RaiseTo(to), known.iter().copied());
    assert_eq!([200, 215, 185, 390, 440].map(odd), [0; 5]);
    assert_eq!([230, 150, 135, 290, 500, 600].map(odd), [1; 6]);
    assert_eq!([100, 125, 610, 900].map(odd), [2; 4]);
    assert_eq!(oddness(&public, Action::Check, known.iter().copied()), 0);
    assert_eq!(oddness(&public, Action::RaiseTo(200), [Action::Check].into_iter()), 2);
}

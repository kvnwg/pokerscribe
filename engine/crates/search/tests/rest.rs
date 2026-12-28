//! `search::quality::rest`: the rest of a river worked out over every hand, held against playing every pair of hands out.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::cards::mix;
use search::quality::rest::{oddness, Asked, Attack, Hands, Size, Spot, Moves, Rest, ODDS};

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

/// What the best answer of a player with the hand `his` wins against the hands `mine`, by following every line hand by hand.
fn best_by_hand(state: &State, me: usize, his: [Card; 2], mine: &[([Card; 2], f64)], way: &Odd, sizes: &[f64]) -> f64 {
    let him = 3 - me;
    let Some(seat) = state.current_player() else {
        let one = |&(hand, w): &([Card; 2], f64)| {
            let mut free = (0..52).filter(|c| !hand.contains(c) && !his.contains(c) && !state.board().contains(c));
            let spare = [free.next().unwrap(), free.next().unwrap()];
            let holes: Vec<[Card; 2]> = (0..3).map(|s| if s == 0 { spare } else if s == me { hand } else { his }).collect();
            let shown = state.with_deal(nlhe::Deal::new(&holes, state.board().try_into().unwrap()).unwrap()).unwrap();
            w * shown.payouts(&nlhe::EvalRanker).unwrap()[him] as f64
        };
        return mine.iter().map(one).sum();
    };
    let public = PublicState::new(state);
    let after = |a: Action| {
        let mut next = state.clone();
        next.apply(a).unwrap();
        next
    };
    if seat == him {
        let legal = public.legal_actions();
        let mut moves = vec![if legal.check { Action::Check } else { Action::Fold }];
        moves.extend(legal.call.map(|_| Action::Call));
        if let Some(raise) = legal.raise {
            let pot = 2 * public.max_bet() + public.pot() - public.bets()[seat];
            moves.push(Action::RaiseTo(raise.max_to));
            for to in sizes.iter().map(|s| public.max_bet() + (s * public.pot() as f64) as u32).chain([pot]) {
                moves.push(Action::RaiseTo(to.max(raise.min_to).min(raise.max_to)));
            }
        }
        return moves.into_iter().map(|a| best_by_hand(&after(a), me, his, mine, way, sizes)).fold(f64::NEG_INFINITY, f64::max);
    }
    let mut out: Vec<(Action, Vec<([Card; 2], f64)>)> = Vec::new();
    for &(hand, w) in mine {
        let mut probs = ActionProbs::new();
        way.action_probs(&public, hand, &mut probs);
        for &(a, p) in probs.as_slice() {
            match out.iter_mut().find(|x| x.0 == a) {
                Some(x) => x.1.push((hand, w * p)),
                None => out.push((a, vec![(hand, w * p)])),
            }
        }
    }
    out.iter().map(|(a, mine)| best_by_hand(&after(*a), me, his, mine, way, sizes)).sum()
}

#[test]
fn an_attacker_takes_his_best_move_with_every_hand() {
    let (file, way) = (Odd { seed: 1, sizes: vec![0.5, 1.4] }, Odd { seed: 2, sizes: vec![1.0] });
    let them = Odd { seed: 3, sizes: vec![1.4] };
    for (seed, me) in [(11, 1), (12, 2)] {
        let state = river(seed);
        let hands = Hands::on(state.board());
        let n = hands.list.len();
        let mine: Vec<f64> = (0..n as u64).map(|h| if mix(h ^ 5) % 60 == 0 { (1 + mix(h) % 3) as f64 } else { 0.0 }).collect();
        let (f, w, t) = (Asked(&file), Asked(&way), Asked(&them));
        let attack = Attack { hands: &hands, me, way: &w, file: &f, rare: 0.0, extra: &[], only: None };
        let won = attack.work(&state, &mine);
        for h in (0..n).step_by(97) {
            let his = hands.list[h];
            let met: Vec<([Card; 2], f64)> = (0..n).filter(|&i| mine[i] > 0.0 && !hands.list[i].iter().any(|c| his.contains(c))).map(|i| (hands.list[i], mine[i])).collect();
            let by_hand = best_by_hand(&state, me, his, &met, &way, &file.sizes);
            assert!((won[h] - by_hand).abs() < 1e-6 * by_hand.abs().max(1.0), "{seed} {his:?}: {} and {by_hand}", won[h]);
        }
        // Nobody who makes some of the same moves wins more, whatever his hands. The one who folded left 100 chips.
        let theirs: Vec<f64> = (0..n as u64).map(|h| (mix(h ^ 77) % 4) as f64).collect();
        let sum = |x: &[f64]| x.iter().zip(&theirs).map(|(x, y)| x * y).sum::<f64>();
        let plays: [&dyn Moves; 1] = [&w];
        let seat = Rest { hands: &hands, me, ways: &plays, them: &t, pairs: &[], rare: 0.0 }.work(&state, &mine, &theirs).unwrap().values[0];
        let best = sum(&won) / sum(&hands.meets(&mine));
        assert!(best > 100.0 - seat + 1.0, "{best} and {}", 100.0 - seat);
        // Where everything is rare the file is attacked.
        let (all, other) = (Attack { rare: 2.0, ..attack }.work(&state, &mine), Attack { hands: &hands, me, way: &f, file: &f, rare: 0.0, extra: &[], only: None }.work(&state, &mine));
        assert!(all.iter().zip(&other).all(|(x, y)| (x - y).abs() < 1e-6 * y.abs().max(1.0)) && all != won);
    }
}

#[test]
fn the_seats_spots_and_the_attackers_sizes_part_the_river() {
    // The pot is 700. Seat 1 acts first.
    let state = river(11);
    let after = |moves: &[Action]| {
        let mut s = state.clone();
        moves.iter().for_each(|&a| s.apply(a).unwrap());
        Spot::of(&PublicState::new(&s))
    };
    assert_eq!(after(&[]), Spot::Lead);
    assert_eq!(after(&[Action::Check]), Spot::Checked);
    for (to, size) in [(200, Size::Tiny), (500, Size::Usual), (700, Size::Usual), (900, Size::Over)] {
        assert_eq!(after(&[Action::RaiseTo(to)]), Spot::Facing(size), "{to}");
        assert_eq!(after(&[Action::Check, Action::RaiseTo(to)]), Spot::Facing(size), "{to}");
    }
    assert_eq!(after(&[Action::RaiseTo(200), Action::RaiseTo(600)]), Spot::Raised);
    let (file, way) = (Odd { seed: 1, sizes: vec![0.5, 1.4] }, Odd { seed: 2, sizes: vec![1.0] });
    let hands = Hands::on(state.board());
    let mine = vec![1.0; hands.list.len()];
    let (f, w) = (Asked(&file), Asked(&way));
    let won = |way: &dyn Moves, extra: &[f64], only: Option<Size>| -> Vec<f64> { Attack { hands: &hands, me: 2, way, file: &f, rare: 0.0, extra, only }.work(&state, &mine) };
    // Whoever may do less wins no more, and every kind of size is worth something to somebody.
    let all = won(&w, &[0.2], None);
    for only in [Size::Tiny, Size::Usual, Size::Over] {
        let less = won(&w, &[0.2], Some(only));
        assert!(less.iter().zip(&all).all(|(l, a)| *l <= a + 1e-6 * a.abs()) && less != all, "{only:?}");
    }
    assert!(won(&w, &[], None).iter().zip(&all).all(|(l, a)| *l <= a + 1e-6 * a.abs()));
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

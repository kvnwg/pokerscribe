//! The rake (`nlhe::rake`): hand-made hands worked out by hand, and random hands against a
//! slow, separate reading of the rule.

use nlhe::rake::BASIS_POINTS;
use nlhe::{
    parse_card, Action, BruteForceRanker, Card, Chips, Config, Deal, HandRanker, Rake, Rng, State,
    Street, MAX_PLAYERS,
};

use Action::{Call, Check, Fold, RaiseTo};

fn cards(s: &str) -> Vec<Card> {
    s.as_bytes()
        .chunks(2)
        .map(|c| parse_card(std::str::from_utf8(c).unwrap()).unwrap())
        .collect()
}

fn deal(holes: &[&str], board: &str) -> Deal {
    let hole: Vec<[Card; 2]> = holes.iter().map(|h| cards(h).try_into().unwrap()).collect();
    Deal::new(&hole, cards(board).try_into().unwrap()).unwrap()
}

fn state(stacks: &[u32], sb: u32, bb: u32, ante: u32, button: usize, d: Deal) -> State {
    State::new(&Config::new(stacks, sb, bb, ante, button).unwrap(), d).unwrap()
}

fn play(s: &mut State, actions: &[Action]) {
    for &a in actions {
        s.apply(a).unwrap();
    }
}

/// K1 at blinds 50/100: 5%, at most 3 big blinds, no flop no drop.
const K1: Rake = Rake::new(500, Some(300), true);

fn raked(s: &State, rake: &Rake) -> Vec<i64> {
    let n = s.num_players();
    s.raked_payouts(&BruteForceRanker, rake).unwrap()[..n].to_vec()
}

// ----- by hand -----

#[test]
fn a_fold_after_the_flop_pays_the_rake_from_the_called_pot() {
    // The button raises to 300, the big blind calls; the big blind bets 300 on the flop
    // and the button folds. The bet nobody called goes back first: the pot is 600, the rake
    // 30, and the big blind wins 270.
    let d = deal(&["AsAh", "2c3d"], "KdQh9c5s4h");
    let mut s = state(&[10_000, 10_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(300), Call, RaiseTo(300), Fold]);
    assert!(s.saw_flop());
    assert_eq!(s.pot(), 600);
    assert_eq!(s.rake(&K1), Some(30));
    assert_eq!(raked(&s, &K1), [-300, 270]);
    assert_eq!(&s.payouts(&BruteForceRanker).unwrap()[..2], &[-300, 300]);
    // Before the end there is no rake to take.
    let mut early = state(&[10_000, 10_000], 50, 100, 0, 0, d);
    play(&mut early, &[RaiseTo(300)]);
    assert_eq!(early.rake(&K1), None);
    assert_eq!(early.raked_payouts(&BruteForceRanker, &K1), None);
}

#[test]
fn no_flop_no_drop() {
    // The button raises to 300 and the big blind folds: no flop, no rake.
    let d = deal(&["AsAh", "2c3d"], "KdQh9c5s4h");
    let mut s = state(&[10_000, 10_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(300), Fold]);
    assert!(!s.saw_flop());
    assert_eq!(s.rake(&K1), Some(0));
    assert_eq!(raked(&s, &K1), [100, -100]);
    // Raking every hand: the 200 of the raise went back, the pot of 200 pays 10.
    let every_hand = Rake::new(500, Some(300), false);
    assert_eq!(s.pot(), 200);
    assert_eq!(raked(&s, &every_hand), [90, -100]);
    // All in before the flop: the board runs out, so the hand saw a flop.
    let mut s = state(&[10_000, 10_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(10_000), Call]);
    assert!(s.saw_flop() && s.street() == Street::River);
    assert_eq!(s.rake(&K1), Some(300)); // 5% of 20,000 is 1,000: the cap
    assert_eq!(raked(&s, &K1), [9_700, -10_000]);
}

#[test]
fn the_cap_holds_and_a_split_pot_shares_the_rake() {
    // Both play the board (a broadway straight): the pot is split.
    let d = deal(&["2c3d", "2d3h"], "AcKdQhJsTc");
    let mut s = state(&[10_000, 10_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(1_000), Call, Check, Check, Check, Check, Check, Check]);
    assert_eq!(s.pot(), 2_000);
    assert_eq!(s.rake(&K1), Some(100));
    assert_eq!(raked(&s, &K1), [-50, -50]);
    // A rake of 5 chips: the odd chip of the 1,995 left goes to the first winner after the
    // button (seat 1, the big blind heads-up).
    let small = Rake::new(25, None, true);
    assert_eq!(s.rake(&small), Some(5));
    assert_eq!(raked(&s, &small), [-3, -2]);
    // Over the cap.
    let mut s = state(&[10_000, 10_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(5_000), Call, Check, Check, Check, Check, Check, Check]);
    assert_eq!(s.rake(&K1), Some(300));
    assert_eq!(raked(&s, &K1), [-150, -150]);
}

#[test]
fn side_pots_pay_the_rake_in_proportion() {
    // Seat 0 (the button) is all in for 1,000; seats 1 and 2 put in 3,000 each.
    // Main pot 3,000 (all three), side pot 4,000 (seats 1 and 2). At 5% uncapped the rake is
    // 350: 150 from the main pot and 200 from the side pot. Seat 0 has the best hand and
    // wins the main pot, seat 1 the side pot.
    let d = deal(&["AsAh", "KsKh", "2c3d"], "Qd9h7c4s8h");
    let mut s = state(&[1_000, 3_000, 3_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(1_000), RaiseTo(3_000), Call]);
    assert!(s.is_terminal());
    let pots: Vec<(Chips, u8)> = s
        .pots()
        .as_slice()
        .iter()
        .map(|p| (p.amount, p.eligible))
        .collect();
    assert_eq!(pots, [(3_000, 0b111), (4_000, 0b110)]);
    let uncapped = Rake::new(500, None, true);
    assert_eq!(s.rake(&uncapped), Some(350));
    assert_eq!(raked(&s, &uncapped), [2_000 - 150, 1_000 - 200, -3_000]);
    // K1: 300 split 128.57 and 171.43, rounded down to 128 and 171; the odd chip from the
    // main pot.
    assert_eq!(s.rake(&K1), Some(300));
    assert_eq!(raked(&s, &K1), [2_000 - 129, 1_000 - 171, -3_000]);
}

#[test]
fn a_pot_formed_again_without_a_dead_hand_pays_the_rake_of_both() {
    // Seat 0 all in for 1,000 with the worst hand; seats 1 and 2 put in 3,000 each and split
    // with the same straight. Seat 0's hand can win nothing, so the two pots are one,
    // shared by seats 1 and 2: 7,000 less the 350 of rake, 3,325 each.
    let d = deal(&["2c2d", "Kd3h", "Kh3s"], "AcQdJhTs5c");
    let mut s = state(&[1_000, 3_000, 3_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(1_000), RaiseTo(3_000), Call]);
    let uncapped = Rake::new(500, None, true);
    assert_eq!(raked(&s, &uncapped), [-1_000, 325, 325]);
    // 351 of rake (an odd chip in the rake's split and one in the pot's): the pots pay 150
    // and 200, the odd chip of the rake from the main pot; 6,649 split, the odd chip to
    // seat 1, the first winner after the button.
    let odd = Rake::new(5_015, Some(351), true);
    assert_eq!(s.rake(&odd), Some(351));
    assert_eq!(raked(&s, &odd), [-1_000, 325, 324]);
}

#[test]
fn antes_and_folded_chips_are_raked_with_the_rest() {
    // Antes of 10 from four seats, blinds 50/100. Seat 3 raises to 300, seat 0 calls, the
    // blinds fold; the flop goes check, check, then everyone checks to the river. Pot:
    // 40 + 50 + 100 + 600 = 790, 5% is 39.5, rounded down to 39.
    let d = deal(&["AsAh", "2c3d", "4c5d", "KsKh"], "Qd9h7c8s2h");
    let mut s = state(&[5_000; 4], 50, 100, 10, 0, d);
    play(&mut s, &[RaiseTo(300), Call, Fold, Fold]);
    play(&mut s, &[Check, Check, Check, Check, Check, Check]);
    assert!(s.is_terminal());
    assert_eq!(s.pot(), 790);
    assert_eq!(s.rake(&K1), Some(39));
    assert_eq!(raked(&s, &K1), [790 - 39 - 310, -60, -110, -310]);
}

#[test]
fn no_rake_pays_exactly_as_before() {
    let d = deal(&["AsAh", "KsKh", "2c3d"], "Qd9h7c4s8h");
    let mut s = state(&[1_000, 3_000, 3_000], 50, 100, 0, 0, d);
    play(&mut s, &[RaiseTo(1_000), RaiseTo(3_000), Call]);
    let r = BruteForceRanker;
    assert_eq!(s.raked_payouts(&r, &Rake::NONE), s.payouts(&r));
    assert_eq!(s.raked_final_stacks(&r, &Rake::NONE), s.final_stacks(&r));
    assert_eq!(s.rake(&Rake::NONE), Some(0));
    assert_eq!(s.rake(&Rake::new(500, Some(0), false)), Some(0));
}

// ----- random hands against the rule read the slow way -----

/// Hands ranked coarsely so that ties, split pots and dead hands are common.
struct Coarse(u32);

impl HandRanker for Coarse {
    fn rank7(&self, cards: &[Card; 7]) -> u32 {
        BruteForceRanker.rank7(cards) / self.0
    }
}

/// The rule as section 3.1 of the Phase 10 plan states it, written out the slow way: every
/// contribution level a slice of chips; the pots as the slices with the same contenders
/// next to each other; the rake from the pots in proportion, the odd chips from the main pot
/// on; the hands that can win no slice dropped and the slices grouped again; each group
/// paid, less the rake of its slices' pots, to its best hands, the odd chips to the first
/// clockwise from the button.
fn slow_final_stacks(s: &State, ranker: &impl HandRanker, rake: &Rake) -> Vec<Chips> {
    let n = s.num_players();
    let committed = s.committed().to_vec();
    let in_hand: Vec<bool> = (0..n).map(|i| !s.is_folded(i)).collect();
    let pot: u64 = committed.iter().map(|&c| c as u64).sum();

    // The rake of the hand.
    let saw_flop = s.board().len() >= 3;
    let mut taken = if rake.no_flop_no_drop && !saw_flop {
        0
    } else {
        (pot as u128 * rake.basis_points as u128 / BASIS_POINTS as u128) as u64
    };
    if let Some(cap) = rake.cap {
        taken = taken.min(cap as u64);
    }

    // The slices: (chips, seats that put in that level).
    let mut levels: Vec<Chips> = committed.clone();
    levels.sort_unstable();
    levels.dedup();
    let mut slices: Vec<(u64, Vec<usize>)> = Vec::new();
    let mut previous = 0;
    for &level in &levels {
        if level == 0 {
            continue;
        }
        let payers: Vec<usize> = (0..n).filter(|&i| committed[i] >= level).collect();
        slices.push(((level - previous) as u64 * payers.len() as u64, payers));
        previous = level;
    }
    // Slices grouped by who can win them.
    let group = |can_win: &dyn Fn(usize) -> bool| -> Vec<usize> {
        let mut out = Vec::new();
        let mut last: Option<Vec<usize>> = None;
        let mut id = 0;
        for (_, payers) in &slices {
            let eligible: Vec<usize> = payers.iter().copied().filter(|&i| can_win(i)).collect();
            if last.as_ref() != Some(&eligible) {
                if last.is_some() {
                    id += 1;
                }
                last = Some(eligible);
            }
            out.push(id);
        }
        out
    };
    let pot_of = group(&|i| in_hand[i]);
    let pots = pot_of.last().map_or(0, |&p| p + 1);
    let mut amounts = vec![0u64; pots];
    for (k, (chips, _)) in slices.iter().enumerate() {
        amounts[pot_of[k]] += chips;
    }
    // Each pot's rake.
    let mut pot_rake: Vec<u64> = amounts.iter().map(|a| taken * a / pot.max(1)).collect();
    let mut left = taken - pot_rake.iter().sum::<u64>();
    for (r, a) in pot_rake.iter_mut().zip(&amounts) {
        let more = left.min(a - *r);
        *r += more;
        left -= more;
    }
    assert_eq!(left, 0);

    let rank = |i: usize| {
        let [a, b] = s.hole_cards(i);
        let d = s.deal().board;
        ranker.rank7(&[a, b, d[0], d[1], d[2], d[3], d[4]])
    };
    let best_in = |seats: &[usize]| seats.iter().map(|&i| rank(i)).max();
    let mut won = vec![0u64; n];
    let contenders: Vec<usize> = (0..n).filter(|&i| in_hand[i]).collect();
    if contenders.len() == 1 {
        won[contenders[0]] = pot - taken;
    } else {
        // Hands that can win some slice.
        let mut alive = vec![false; n];
        for (_, payers) in &slices {
            let eligible: Vec<usize> = payers.iter().copied().filter(|&i| in_hand[i]).collect();
            let best = best_in(&eligible);
            for &i in &eligible {
                if Some(rank(i)) == best {
                    alive[i] = true;
                }
            }
        }
        let paid_of = group(&|i| alive[i]);
        let groups = paid_of.last().map_or(0, |&p| p + 1);
        for g in 0..groups {
            let members: Vec<usize> = (0..slices.len()).filter(|&k| paid_of[k] == g).collect();
            let chips: u64 = members.iter().map(|&k| slices[k].0).sum();
            // The rake of every pot whose slices are in this group (a pot is in one group).
            let mut its_pots: Vec<usize> = members.iter().map(|&k| pot_of[k]).collect();
            its_pots.dedup();
            let raked: u64 = its_pots.iter().map(|&p| pot_rake[p]).sum();
            let eligible: Vec<usize> = slices[members[0]]
                .1
                .iter()
                .copied()
                .filter(|&i| alive[i])
                .collect();
            let best = best_in(&eligible);
            let winners: Vec<usize> = (1..=n)
                .map(|j| (s.button() + j) % n)
                .filter(|&i| eligible.contains(&i) && Some(rank(i)) == best)
                .collect();
            let amount = chips - raked;
            let k = winners.len() as u64;
            for &w in &winners {
                won[w] += amount / k;
            }
            won[winners[0]] += amount % k;
        }
    }
    (0..n)
        .map(|i| s.stacks()[i] + won[i] as Chips)
        .collect()
}

fn random_action(s: &State, rng: &mut Rng) -> Action {
    let legal = s.legal_actions();
    let mut options = Vec::new();
    if legal.fold {
        options.push(Fold);
    }
    if legal.check {
        options.push(Check);
    }
    if legal.call.is_some() {
        options.push(Call);
    }
    if let Some(r) = legal.raise {
        options.push(RaiseTo(r.min_to));
        options.push(RaiseTo(r.max_to));
        options.push(RaiseTo(
            r.min_to + rng.below((r.max_to - r.min_to) as u64 + 1) as u32,
        ));
    }
    options[rng.below(options.len() as u64) as usize]
}

#[test]
fn random_hands_pay_the_rake_as_the_rule_says() {
    let rakes = [
        K1,
        Rake::new(500, Some(3), true),
        Rake::new(500, Some(3), false),
        Rake::new(1, None, false),
        Rake::new(2_500, None, true),
        Rake::new(3_333, Some(57), false),
        Rake::new(BASIS_POINTS, None, false),
        Rake::NONE,
    ];
    let mut rng = Rng::new(31_001);
    let mut seen = [0u32; 4]; // side pots, split pots, dead hands, raked
    for hand in 0..12_000u64 {
        let n = 2 + rng.below(5) as usize;
        let bb = 1 + rng.below(10) as u32;
        let sb = rng.below(bb as u64 + 1) as u32;
        let ante = if rng.below(2) == 0 {
            0
        } else {
            rng.below(bb as u64 + 1) as u32
        };
        let stacks: Vec<u32> = (0..n)
            .map(|_| 1 + rng.below(60 * bb as u64) as u32)
            .collect();
        let config = Config::new(&stacks, sb, bb, ante, rng.below(n as u64) as usize).unwrap();
        let mut s = State::from_seed(&config, hand);
        while s.current_player().is_some() {
            let a = random_action(&s, &mut rng);
            s.apply(a).unwrap();
        }
        let coarse = Coarse(1 + rng.below(4) as u32 * 600);
        let plain = s.final_stacks(&coarse).unwrap();
        let pots = s.pots().as_slice().len();
        seen[0] += (pots > 1) as u32;
        for rake in &rakes {
            let fin = s.raked_final_stacks(&coarse, rake).unwrap();
            let taken = s.rake(rake).unwrap();
            seen[3] += (taken > 0) as u32;
            assert_eq!(
                fin[..n],
                slow_final_stacks(&s, &coarse, rake)[..],
                "hand {hand}, {rake:?}, pots {:?}",
                s.pots().as_slice()
            );
            assert_eq!(fin[n..], [0; MAX_PLAYERS][n..]);
            // Every chip is paid out or raked, and nobody gains from the rake beyond the odd
            // chips of a split (three-way, 300 pays 100 each; 299 pays the first winner 101).
            let total: u32 = stacks.iter().sum();
            assert_eq!(fin[..n].iter().sum::<u32>() + taken, total);
            assert!((0..n).all(|i| fin[i] <= plain[i] + n as Chips));
            let net = s.raked_payouts(&coarse, rake).unwrap();
            assert_eq!(net.iter().sum::<i64>(), -(taken as i64));
        }
        let winners = (0..n).filter(|&i| plain[i] > s.stacks()[i]).count();
        seen[1] += (winners > 1) as u32;
        seen[2] += (s.active_mask().count_ones() as usize > winners && pots > 1) as u32;
        assert_eq!(s.raked_final_stacks(&coarse, &Rake::NONE), Some(plain));
    }
    // The cases the rule is about came up often.
    assert!(seen.iter().all(|&k| k > 500), "{seen:?}");
}

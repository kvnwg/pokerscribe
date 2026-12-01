//! LBR at a raked table (Phase 10): its winnings are after the rake, its action values
//! count the rake of the pot each line ends with, and without a rake everything is as it
//! was, to the bit.

use lbr::{
    card_mask, play_match, win_probability, AlwaysCall, AlwaysFold, Lbr, LbrConfig, MatchConfig,
    MatchResult, Range, Strategy, UniformRandom,
};
use nlhe::{parse_card, Action, Card, Config, Deal, Rake, State, Street};

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap_or_else(|| panic!("bad card {c}")))
        .collect()
}

fn hand(s: &str) -> [Card; 2] {
    cards(s).try_into().expect("two cards")
}

const K1: Rake = Rake::new(500, Some(300), true);
const EVERY_HAND: Rake = Rake::new(1_000, None, false);

fn raked(hands: u64, rake: Rake) -> MatchConfig {
    MatchConfig {
        rake,
        ..MatchConfig::acpc(hands, 20261126)
    }
}

#[test]
fn always_fold_pays_the_rake_on_what_it_gives_up() {
    // As without a rake (`chumps.rs`): on the button LBR calls, the big blind checks, and
    // LBR's first bet after the flop takes the 200 in the middle; in the big blind LBR
    // takes the small blind at once. K1 takes 5% of the 200 (10) and nothing from the hand
    // that ends before the flop: 90 and 50, 70 on average. A 10% rake on every hand takes 20
    // and 10 (the small blind's 50 against the 50 of the big blind it called): 80 and 40.
    for config in [LbrConfig::fcpa(Street::Turn), LbrConfig::fcpa(Street::Flop)] {
        for (rake, button, big_blind) in [(K1, 90.0, 50.0), (EVERY_HAND, 80.0, 40.0)] {
            let result = play_match(&AlwaysFold, &config, &raked(400, rake));
            assert_eq!(result.button_bb_per_100, button, "{rake:?}: {result}");
            assert_eq!(result.big_blind_bb_per_100, big_blind, "{rake:?}: {result}");
            assert_eq!(result.bb_per_100, (button + big_blind) / 2.0);
            assert_eq!(result.std_err, 0.0);
        }
    }
}

#[test]
fn action_values_take_out_the_rake_of_the_pot_each_line_ends_with() {
    // As `action_values_are_the_papers_formula`: LBR on the button, 200 in the pot and 300
    // behind on the river, checked to; bets of 200 and all in for 300. With 10% of every pot
    // the house takes 20 when the hand is checked down or the bet is folded to, and 10% of
    // the called pot when it is called.
    let board = "Kh Th 7s 4c 2s";
    let config = LbrConfig::fcpa(Street::River);
    for lbr_hand in ["Ks Qd", "9c 8c", "7c 7d", "5h 3h"] {
        let stacks = Config::new(&[400, 400], 1, 2, 0, 0).unwrap();
        let deal = Deal::new(
            &[hand(lbr_hand), hand("Jc Jd")],
            cards(board).try_into().unwrap(),
        )
        .unwrap();
        let mut state = State::new(&stacks, deal).unwrap();
        // To the river with 100 each in the pot.
        state.apply(Action::RaiseTo(100)).unwrap();
        state.apply(Action::Call).unwrap();
        for _ in 0..2 {
            state.apply(Action::Check).unwrap();
            state.apply(Action::Check).unwrap();
        }
        let mut range = Range::uniform();
        range.remove_cards(card_mask(&hand(lbr_hand)));
        let wp = win_probability(hand(lbr_hand), &cards(board), &range).unwrap();
        let opponents: [(&dyn Strategy, f64, f64); 3] = [
            (&AlwaysCall, 0.0, 0.0),
            (&AlwaysFold, 1.0, 1.0),
            (&UniformRandom::Kinds, 1.0 / 3.0, 0.5),
        ];
        for (opponent, fold_to_bet, fold_to_all_in) in opponents {
            let pot = 200.0;
            let value = |fp: f64, bet: f64| {
                fp * (pot - 20.0)
                    + (1.0 - fp)
                        * (wp * (pot + bet - 0.1 * (pot + 2.0 * bet)) - (1.0 - wp) * bet)
            };
            let want = [
                (Action::Check, wp * (pot - 20.0)),
                (Action::RaiseTo(200), value(fold_to_bet, 200.0)),
                (Action::RaiseTo(300), value(fold_to_all_in, 300.0)),
            ];
            let mut lbr =
                Lbr::new(&config, opponent, 0, hand(lbr_hand), 0).with_rake(EVERY_HAND);
            let mut plain = Lbr::new(&config, opponent, 0, hand(lbr_hand), 0);
            let mut none = Lbr::new(&config, opponent, 0, hand(lbr_hand), 0).with_rake(Rake::NONE);
            lbr.observe(&state, Action::Check);
            plain.observe(&state, Action::Check);
            none.observe(&state, Action::Check);
            let mut after = state.clone();
            after.apply(Action::Check).unwrap();
            let seen = lbr.evaluate(&after);
            assert_eq!(seen.options.len(), 3);
            for ((action, got), (want_action, want_value)) in seen.options.iter().zip(want) {
                assert_eq!(*action, want_action);
                assert!(
                    (got - want_value).abs() < 1e-9,
                    "{lbr_hand} {action}: {got} against {want_value}"
                );
            }
            // No rake is the plain evaluation, to the bit.
            assert_eq!(none.evaluate(&after), plain.evaluate(&after));
        }
    }
}

#[test]
fn a_fold_before_the_flop_pays_nothing_with_no_flop_no_drop() {
    // LBR in the big blind (seat 1) with aces, raised to 6 by the button at blinds 1 and 2.
    // The button folds to an all-in re-raise before the flop: against folding now that wins
    // the 2 LBR has in and the button's 6, from a called pot of 12 that K1 leaves alone and
    // a 10% rake on every hand takes 1 from.
    let config = LbrConfig::fcpa(Street::Preflop).with_sampled_preflop(2_000);
    let table = Config::new(&[400, 400], 1, 2, 0, 0).unwrap();
    let deal = Deal::new(
        &[hand("7c 2d"), hand("As Ah")],
        cards("Kh Th 7s 4c 2s").try_into().unwrap(),
    )
    .unwrap();
    let mut state = State::new(&table, deal).unwrap();
    let mut values = Vec::new();
    for rake in [Rake::NONE, K1, EVERY_HAND] {
        let mut lbr = Lbr::new(&config, &AlwaysFold, 1, hand("As Ah"), 5).with_rake(rake);
        let mut s = state.clone();
        lbr.observe(&s, Action::RaiseTo(6));
        s.apply(Action::RaiseTo(6)).unwrap();
        let seen = lbr.evaluate(&s);
        let all_in = seen
            .options
            .iter()
            .find(|(a, _)| *a == Action::RaiseTo(400))
            .unwrap()
            .1;
        values.push(all_in);
    }
    assert_eq!(values[0], 8.0);
    assert_eq!(values[1], 8.0);
    assert_eq!(values[2], 8.0 - 1.0);
    state.apply(Action::Fold).unwrap();
    assert_eq!(state.raked_payouts(&lbr::EvalRanker, &K1).unwrap()[1], 1);
}

/// FNV-1a over the bits of a match result.
fn hash(results: &[MatchResult]) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for r in results {
        for x in [
            r.hands,
            r.bb_per_100.to_bits(),
            r.std_err.to_bits(),
            r.button_bb_per_100.to_bits(),
            r.big_blind_bb_per_100.to_bits(),
        ] {
            for b in x.to_le_bytes() {
                h ^= b as u64;
                h = h.wrapping_mul(0x0100_0000_01b3);
            }
        }
    }
    h
}

#[test]
fn without_a_rake_matches_are_unchanged_to_the_bit() {
    // Printed on the commit before Phase 10's rake (7999d95), with `rake` left out of the
    // config there.
    let results: Vec<MatchResult> = [
        (LbrConfig::fcpa(Street::Flop), 300u64),
        (LbrConfig::fc(Street::Turn), 300),
        (LbrConfig::bets56(Street::Flop), 300),
    ]
    .iter()
    .map(|(config, hands)| play_match(&UniformRandom::Kinds, config, &raked(*hands, Rake::NONE)))
    .collect();
    println!("hash: {:#x}", hash(&results));
    assert_eq!(hash(&results), PINNED);
}

const PINNED: u64 = 0xdddd_6640_7dca_66a5;

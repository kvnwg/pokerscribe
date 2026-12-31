//! The chart of the public dice and the least fifth raise (`exam::tricks`), on made-up readings. With a real file: `the_chart_of_a_real_file` in `whole.rs`.

use std::sync::Arc;

use exam::tricks::{rules, Chart, Trick};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Config, State, Street};
use Action::{Call, Check, Fold, RaiseTo};

struct Says(Action);

impl Strategy for Says {
    fn action_probs(&self, _: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
        out.push(self.0, 1.0);
    }
}

/// Six at 100 big blinds, the button in seat 0: the small blind is 1, the big blind 2, the first to act 3.
fn at(moves: &[Action]) -> State {
    let mut state = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 5);
    moves.iter().for_each(|&m| state.apply(m).unwrap());
    state
}

/// A made-up file: it opens to 250, 300 from the small blind, and has the re-raises 750, 1,063 and 1,550 and all-in. What lies between two is read as the upper one by the last digits.
fn reads(public: &PublicState<'_>) -> Option<Chips> {
    let raised: Vec<Chips> = public.history().iter().filter_map(|m| if let RaiseTo(to) = m.action { Some(to) } else { None }).collect();
    match raised[..] {
        [open] => Some(open).filter(|x| [250, 300].contains(x)).or(Some(250)),
        [_, to] => Some(match to {
            ..=759 => 750,
            760..=1_062 => if to % 10 == 0 { 1_063 } else { 750 },
            1_063..=1_125 => 1_063,
            1_126..=1_549 => if to % 7 == 6 { 1_550 } else { 1_063 },
            1_550..=1_650 => 1_550,
            _ => 10_000,
        }),
        _ => None,
    }
}

fn trick(rule: &str, file: Action) -> Trick {
    let rules = rules(rule).unwrap();
    Trick { file: Arc::new(Says(file)), rules, strength: None, chart: Some(Chart::new(Box::new(reads))) }
}

fn plays(rule: &str, file: Action, state: &State) -> Action {
    let mut out = ActionProbs::new();
    trick(rule, file).action_probs(&PublicState::new(state), [0, 5], &mut out);
    assert_eq!(out.len(), 1);
    out.as_slice()[0].0
}

#[test]
fn he_raises_to_what_is_misread_and_gives_up_when_he_is_raised() {
    let cutoff = at(&[Fold, Fold, RaiseTo(250)]);
    // The first amount from 1,126 on that is read as 1,550. The all-in reading isn't one of a re-raise.
    let to = (1_126..).find(|x| x % 7 == 6).unwrap();
    let by_the_big_blind = at(&[Fold, Fold, RaiseTo(250), Fold, Fold]);
    let first_to_act = at(&[RaiseTo(250)]);
    let button_to_small = at(&[Fold, Fold, Fold, RaiseTo(250)]);
    let small_to_big = at(&[Fold, Fold, Fold, Fold, RaiseTo(300)]);
    let small_blind = at(&[Fold, Fold, RaiseTo(250), Fold]);
    let one_called = at(&[RaiseTo(250), Call, Fold, Fold, Fold]);
    let odd_open = at(&[Fold, Fold, RaiseTo(260)]);
    let nobody_yet = at(&[Fold, Fold]);
    for (state, file, his) in [
        // The least re-raise: the button is in one of the six pairs.
        (&cutoff, Fold, RaiseTo(400)),
        (&by_the_big_blind, Fold, RaiseTo(to)),
        (&first_to_act, Fold, RaiseTo(400)),
        (&button_to_small, Fold, RaiseTo(400)),
        (&small_to_big, Fold, RaiseTo(500)),
        // Nothing in the chart, somebody else in, an amount that the file doesn't know, no raise yet, or the file plays on by itself.
        (&small_blind, Fold, Fold),
        (&one_called, Fold, Fold),
        (&odd_open, Fold, Fold),
        (&nobody_yet, Fold, Fold),
        (&cutoff, Call, Call),
        (&cutoff, RaiseTo(750), RaiseTo(750)),
    ] {
        assert_eq!(plays("chart", file, state), his, "{:?}", state.history());
        assert_eq!(plays("chart+fifth", file, state), his);
    }

    // He is raised again: he gives up whatever the file says, or makes the least fifth raise. With a re-raise of the file's own the file plays on.
    let charted = [Fold, Fold, RaiseTo(250), Fold, Fold, RaiseTo(to), RaiseTo(2_600)];
    let own = [Fold, Fold, RaiseTo(250), Fold, Fold, RaiseTo(1_063), RaiseTo(2_600)];
    let least = 2_600 + 2_600 - to;
    for file in [Fold, Call, RaiseTo(10_000)] {
        assert_eq!(plays("chart", file, &at(&charted)), Fold);
        assert_eq!(plays("chart+fifth", file, &at(&charted)), RaiseTo(least));
        assert_eq!(plays("chart", file, &at(&own)), file);
        assert_eq!(plays("chart+fifth", file, &at(&own)), file);
        assert_eq!(plays("fifth", file, &at(&own)), RaiseTo(2_600 + 2_600 - 1_063), "alone it goes for any re-raise of his");
    }
    // The fourth raise is all in, or leaves too little: no fifth.
    for fourth in [10_000, 3_100] {
        let mut moves = charted;
        moves[6] = RaiseTo(fourth);
        assert_eq!(plays("chart+fifth", Call, &at(&moves)), Fold);
    }
    // After the fifth raise no other chip.
    let mut on: Vec<Action> = charted.to_vec();
    on.extend([RaiseTo(least), Call]);
    let flop = at(&on);
    assert_eq!((flop.street(), flop.current_player()), (Street::Flop, Some(2)));
    assert_eq!(plays("chart+fifth", RaiseTo(10_000), &flop), Check);
    on.extend([Check, RaiseTo(1_000)]);
    assert_eq!(plays("chart+fifth", Call, &at(&on)), Fold);
    // After the chart's raise is called he plays as the file.
    let called = at(&[Fold, Fold, RaiseTo(250), Fold, Fold, RaiseTo(to), Call]);
    assert_eq!((plays("chart", Check, &called), plays("chart+fifth", RaiseTo(700), &called)), (Check, RaiseTo(700)));
}

#[test]
fn one_hand_and_all_hands_say_the_same() {
    struct Mixes;
    impl Strategy for Mixes {
        fn action_probs(&self, _: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
            let p = hole[0] as f64 / 104.0;
            [(RaiseTo(750), p), (Call, 0.25), (Fold, 0.75 - p)].into_iter().for_each(|x| out.push(x.0, x.1));
        }
    }
    let trick = Trick { file: Arc::new(Mixes), rules: rules("chart").unwrap(), strength: None, chart: Some(Chart::new(Box::new(reads))) };
    let state = at(&[Fold, Fold, RaiseTo(250)]);
    let hands: Vec<[Card; 2]> = (0..50).map(|c| [c, c + 1]).collect();
    let mut all = vec![0.0; hands.len()];
    trick.action_prob_for_range(&PublicState::new(&state), RaiseTo(400), &hands, &mut all);
    for (&hand, p) in hands.iter().zip(all) {
        let mut one = ActionProbs::new();
        trick.action_probs(&PublicState::new(&state), hand, &mut one);
        assert!((one.prob(RaiseTo(400)) - p).abs() < 1e-12 && one.prob(Fold) == 0.0 && (p - (0.75 - hand[0] as f64 / 104.0)).abs() < 1e-12);
    }
}

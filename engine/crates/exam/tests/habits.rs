//! Habits written by machine (`exam::habits`): when they speak, what they say, and that one hand and all hands say the same.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer};
use exam::forks::Shared;
use exam::habits::Strength;
use exam::tricks::{rules, Trick};
use lbr::{combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Config, State, Street};
use search::quality::rest::Moves;

/// The 169 starting hands, then the category of the best hand.
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 9 }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole.iter().chain(board).map(|&c| eval::Card::from_index(c).unwrap()).collect();
        eval::eval(&cards).category() as u64
    }
}

/// Always the same move.
struct Says(Action);

impl Strategy for Says {
    fn action_probs(&self, _: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
        out.push(self.0, 1.0);
    }
}

/// Folds or checks, calls and raises, each more or less by the hand's number.
struct Mixes;

impl Strategy for Mixes {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let (legal, x) = (public.legal_actions(), (hole[0] as f64 + 52.0 * hole[1] as f64) / 2_704.0);
        out.push(if legal.check { Action::Check } else { Action::Fold }, 0.4 * x);
        let raise = legal.raise.map(|r| Action::RaiseTo(r.min_to));
        let call = if legal.call.is_some() { Action::Call } else { Action::Check };
        out.push(call, if raise.is_some() { 0.3 } else { 1.0 - 0.4 * x });
        if let Some(raise) = raise {
            out.push(raise, 0.7 - 0.4 * x);
        }
    }
}

fn play(moves: &[Action]) -> State {
    let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 6);
    moves.iter().for_each(|&a| s.apply(a).unwrap());
    s
}

fn says(trick: &Trick, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    trick.action_probs(&PublicState::new(state), hole, &mut out);
    out.as_slice().to_vec()
}

#[test]
fn a_habit_speaks_where_it_should_and_nowhere_else() {
    use Action::{Call, Check, Fold, RaiseTo};
    // Six at the table, the button is seat 0: seat 3 is first before the flop, seat 1 after it.
    let open = [Fold, Fold, RaiseTo(250), Fold, Fold, Call];
    let more = [Fold, Fold, RaiseTo(250), Call, Fold, Call];
    let (first, raised, again) = (play(&[]), play(&[RaiseTo(250)]), play(&[RaiseTo(250), RaiseTo(750)]));
    let button = play(&[Fold, Fold, Fold]);
    let small = play(&[Fold, Fold, Fold, Fold]);
    let after = |base: &[Action], then: &[Action]| play(&[base, then].concat());
    let (big_blind, opener) = (after(&open, &[]), after(&open, &[Check]));
    let bet = after(&open, &[RaiseTo(300)]);
    let raise = after(&open, &[RaiseTo(300), RaiseTo(900)]);
    let turn = after(&open, &[RaiseTo(300), Call]);
    let river = after(&open, &[RaiseTo(300), Call, RaiseTo(1_100), Call]);
    let (three, middle, button_of_three) = (after(&more, &[]), after(&more, &[Check]), after(&more, &[Check, Check]));
    let shoved = after(&open, &[RaiseTo(9_750)]);
    // The habit, the hand so far, what the file would do, and what he does.
    let cases: Vec<(&str, &State, Action, Action)> = vec![
        ("pre.free.early~x4", &first, Fold, RaiseTo(400)),
        ("pre.free.late~x4", &first, Fold, Fold),
        ("pre.free.late~x4", &button, Fold, RaiseTo(400)),
        ("pre.free.blinds~x4", &small, Fold, RaiseTo(400)),
        ("pre.free~call", &first, RaiseTo(250), Call),
        ("pre.bet~x5", &raised, Fold, RaiseTo(1_250)),
        ("pre.bet~x5", &again, Fold, Fold),
        ("pre.again~fold", &again, Call, Fold),
        ("pre.again~allin", &again, Fold, RaiseTo(10_000)),
        ("flop.free.first~0.5", &big_blind, Check, RaiseTo(275)),
        ("flop.free.last~0.5", &big_blind, Check, Check),
        ("flop.free.last~0.5", &opener, Check, RaiseTo(275)),
        ("after.free.last.two.small~2", &opener, Check, RaiseTo(1_100)),
        ("after.free.last.two.mid~2", &opener, Check, Check),
        ("turn.free~0.5", &opener, Check, Check),
        ("turn.free.mid~1", &turn, Check, RaiseTo(1_150)),
        ("river.free.big~allin", &river, Check, RaiseTo(8_350)),
        ("river.free.mid~allin", &river, Check, Check),
        ("river.free~check", &river, RaiseTo(500), Check),
        ("flop.free~fold", &opener, Check, Check),
        ("flop.free~call", &opener, Check, Check),
        ("flop.bet.last~min", &bet, Fold, RaiseTo(600)),
        ("flop.bet.first~min", &bet, Fold, Fold),
        ("flop.bet~0.5", &bet, Fold, RaiseTo(875)),
        ("flop.bet~check", &bet, Call, Call),
        // He has bet already, so by habit he doesn't raise once more. He may call.
        ("flop.again~min", &raise, Call, Call),
        ("flop.again.first~call", &raise, Fold, Call),
        ("flop.free.first.two~0.33", &three, Check, Check),
        ("flop.free.first.more~min", &three, Check, RaiseTo(100)),
        ("flop.free.last~min", &middle, Check, Check),
        ("flop.free.first~min", &middle, Check, Check),
        ("flop.free.last~min", &button_of_three, Check, RaiseTo(100)),
        // Nobody can be raised who has everything in.
        ("flop.bet~allin", &shoved, Fold, Fold),
        ("flop.bet~call", &shoved, Fold, Call),
    ];
    for (rule, state, file, his) in cases {
        let trick = Trick { file: Arc::new(Says(file)), rules: rules(&format!("on={rule}")).unwrap(), strength: None, chart: None };
        assert_eq!(says(&trick, state, [0, 5]), [(his, 1.0)], "{rule} at {:?}", state.history());
    }
    // Of two habits the first that has something to say.
    let two = Trick { file: Arc::new(Says(Check)), rules: rules("on=turn.free~2+on=after.free~0.5").unwrap(), strength: None, chart: None };
    assert_eq!([&opener, &turn].map(|s| says(&two, s, [0, 5])[0].0), [RaiseTo(275), RaiseTo(2_300)]);
}

/// By the hand: with a weak one he bets, with a middle one he checks, with a good one he does what the file does. And what he says for all hands at once is what he
/// says for each by itself, also where the habit has nothing to say.
#[test]
fn the_hand_decides() {
    let strength = Arc::new(Strength::counted(Box::new(Category)));
    // Cards: four to a rank, from the deuces up.
    let before = |a: Card, b: Card| strength.class(Street::Preflop, [a, b], &[]);
    assert_eq!([before(48, 49), before(44, 48), before(25, 36), before(0, 20), before(0, 5)], [2, 2, 1, 0, 0]);
    let share = |c| (0..NUM_COMBOS).filter(|&h| strength.class(Street::Preflop, combo_cards(h), &[]) == c).count() as f64 / NUM_COMBOS as f64;
    assert!((share(0) - 0.5).abs() < 0.02 && (share(2) - 0.2).abs() < 0.02, "{} {}", share(0), share(2));

    use Action::{Call, Check, Fold, RaiseTo};
    let open = [Fold, Fold, RaiseTo(250), Fold, Fold, Call];
    let trick = Trick { file: Arc::new(Mixes) as Shared, rules: rules("on=after.free.weak~0.75+on=after.free.middle~check").unwrap(), strength: Some(strength.clone()), chart: None };
    // The groups here are coarse, so on some boards a class is empty. Over all of them none is.
    let mut seen = [[0; 3]; 2];
    for then in [vec![], vec![Check], vec![RaiseTo(300)], vec![Check, Check], vec![Check, Check, Check, Check, Check]] {
        let state = play(&[&open[..], &then].concat());
        let public = PublicState::new(&state);
        let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).filter(|h| h.iter().all(|c| !state.board().contains(c))).collect();
        let weights: Vec<f64> = (0..hands.len()).map(|h| (h % 5) as f64).collect();
        let all = trick.moves(&public, &hands, &weights);
        let free = state.max_bet() == 0;
        for (h, &hole) in hands.iter().enumerate() {
            let one = says(&trick, &state, hole);
            let class = strength.class(state.street(), hole, state.board());
            seen[free as usize][class] += 1;
            match class {
                0 if free => assert!(one.iter().all(|x| matches!(x.0, RaiseTo(to) if to == (0.75 * state.pot() as f64).round() as u32)), "{one:?}"),
                1 if free => assert!(one.iter().all(|x| x.0 == Check), "{one:?}"),
                _ => {
                    let mut file = ActionProbs::new();
                    Mixes.action_probs(&public, hole, &mut file);
                    assert_eq!(one, file.as_slice());
                }
            }
            for action in all.iter().map(|m| m.0).chain(one.iter().map(|x| x.0)) {
                let alone: f64 = one.iter().filter(|x| x.0 == action).map(|x| x.1).sum();
                let mut p = [0.0];
                trick.action_prob_for_range(&public, action, &[hole], &mut p);
                assert!((p[0] - alone).abs() < 1e-9);
                let together = all.iter().find(|m| m.0 == action).map_or(0.0, |m| m.1[h]);
                assert!(weights[h] == 0.0 || (together - alone).abs() < 1e-9, "{action:?}: {together} {alone}");
            }
        }
    }
    assert!(seen.iter().flatten().all(|&n| n > 20), "{seen:?}");
}

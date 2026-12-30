//! The learner for the answers (`council::answers`): what it learns, what it may look at, and that nothing changes without its word.

use std::sync::Arc;

use council::agent::{agent, Council, Named, Trial};
use council::answers::{FirstGuess, Learner, Numbers, Spot};
use council::models::{Boards, Model, OpenBook};
use council::practice::{Others, Practice};
use council::spot::{Did, Facts, Seen};
use council::dice::Dice;
use nlhe::{Action, Config, Deal, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const SEED: u64 = 1_317_111;

fn game() -> Config {
    Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table")
}

/// Hands where `player` 1 to 5 answer by `acts`, and seat 0 opens and bets whenever it may.
fn played(number: u64, acts: impl Fn(&State, usize) -> Action) -> State {
    let mut s = State::from_seed(&game(), SEED + 1_000_000 * number);
    while !s.is_terminal() {
        let p = s.current_player().expect("somebody");
        let action = match s.legal_actions().raise {
            Some(r) if p == 0 && s.max_bet() <= s.big_blind() => Action::RaiseTo(r.min_to.max(s.pot() * 2 / 3).min(r.max_to)),
            _ if p == 0 => if s.legal_actions().check { Action::Check } else { Action::Call },
            _ => acts(&s, p),
        };
        s.apply(action).expect("a legal move");
    }
    s
}

fn along(s: &State) -> Action {
    if s.legal_actions().check { Action::Check } else { Action::Call }
}

fn ids() -> Vec<Option<u32>> {
    (0..6).map(|p| (p > 0).then_some(p as u32)).collect()
}

fn learned(hands: &[State]) -> Learner {
    let mut learner = Learner::default();
    for s in hands {
        let shown = s.active_mask().count_ones() >= 2;
        learner.watch(s, 0, &ids(), |p| shown && !s.is_folded(p));
        learner.learn(FirstGuess::get(), |_| true);
    }
    learner
}

/// Player 5 before a bet of three quarters of the pot on the flop, and how often one with these numbers folds a middling hand.
fn folds(numbers: &Numbers) -> f64 {
    let mut s = State::from_seed(&game(), SEED);
    while s.board().is_empty() {
        s.apply(along(&s)).expect("a legal move");
    }
    while s.current_player() != Some(5) {
        let raise = s.legal_actions().raise.expect("somebody may bet");
        s.apply(if s.max_bet() == 0 { Action::RaiseTo((s.pot() * 3 / 4).max(raise.min_to)) } else { Action::Fold }).expect("a legal move");
    }
    let o = Seen::new(&s, Action::Fold);
    let mut boards = Boards::default();
    boards.see(s.board());
    let spot = Spot::of(&s);
    assert!(spot.answers());
    let all = council::answers::all_looks(&boards, o.street);
    all.iter().map(|x| spot.with(numbers).chances(x)[Did::Fold as usize]).sum::<f64>() / all.len() as f64
}

#[test]
fn it_learns_who_folds_and_a_new_player_starts_where_the_others_stand() {
    // One player calls everything, the others fold to every bet after the flop.
    let acts = |s: &State, p: usize| if !s.legal_actions().check && !s.board().is_empty() && p != 1 { Action::Fold } else { along(s) };
    let hands: Vec<State> = (0..40).map(|i| played(i, acts)).collect();
    let learner = learned(&hands);
    let of = |id: u32| folds(learner.numbers(id).expect("somebody we saw"));
    let first = folds(&FirstGuess::get().middle());
    assert!(of(1) < first - 0.1 && of(5) > first + 0.1, "the first guess {first}, who calls {}, who folds {}", of(1), of(5));
    // Four who fold, and a fifth of whom nothing was seen after the flop: he folds more than the first guess too.
    let mut learner = Learner::default();
    for (i, s) in (0..40).map(|i| played(i, |s, p| if p == 1 && s.board().is_empty() { Action::Fold } else if s.legal_actions().check { Action::Check } else if s.board().is_empty() { Action::Call } else { Action::Fold })).enumerate() {
        assert!(!s.board().is_empty(), "hand {i} came to a flop");
        learner.watch(&s, 0, &ids(), |_| false);
    }
    learner.learn(FirstGuess::get(), |_| true);
    let new = folds(learner.numbers(1).expect("he folded before the flop"));
    assert!(new > first + 0.05, "{new} after {first}");
}

/// The cards of somebody who folded are nobody's to see: other cards in his hand change nothing.
#[test]
fn it_never_looks_at_a_hidden_hand() {
    let acts = |s: &State, p: usize| if !s.legal_actions().check && p > 3 { Action::Fold } else { along(s) };
    let mut changed = 0;
    let (mut a, mut b) = (vec![], vec![]);
    for i in 0..12 {
        let s = played(i, acts);
        let (hidden, deal) = ((1..6).find(|&p| s.is_folded(p)), *s.deal());
        a.push(s.clone());
        let Some(p) = hidden else { b.push(s); continue };
        let q = (1..6).rev().find(|&q| q != p && s.is_folded(q));
        // Two who folded swap their cards.
        let mut hole = deal.hole;
        if let Some(q) = q {
            hole.swap(p, q);
            changed += 1;
        }
        let mut other = State::new(&game(), Deal { hole, ..deal }).expect("the same cards");
        s.history().iter().for_each(|m| { other.apply(m.action).expect("the same moves"); });
        b.push(other);
    }
    assert!(changed > 5, "{changed}");
    let (a, b) = (learned(&a), learned(&b));
    (1..6).for_each(|id| assert_eq!(a.numbers(id), b.numbers(id), "player {id}"));
}

#[test]
fn chances_are_chances() {
    let numbers: Numbers = std::array::from_fn(|i| (i as f64 * 7.3).sin() * 4.0);
    let mut seen = [0; 4];
    for i in 0..60 {
        let mut dice = Dice::new(i);
        let mut s = State::from_seed(&game(), SEED + 7 * i);
        while !s.is_terminal() {
            let (spot, legal) = (Spot::of(&s), s.legal_actions());
            let mut boards = Boards::default();
            boards.see(s.board());
            for x in council::answers::all_looks(&boards, s.street().index()).iter().step_by(37) {
                let all = spot.with(&numbers).chances(x);
                assert!((all.iter().sum::<f64>() - 1.0).abs() < 1e-5 && all.iter().all(|x| *x >= 0.0), "{all:?}");
                assert_eq!([all[0] > 0.0, all[1] > 0.0, all[2] > 0.0, all[3] > 0.0], [!legal.check, legal.check, !legal.check, legal.raise.is_some()]);
            }
            assert_eq!(spot.answers(), if s.board().is_empty() { s.max_bet() > s.big_blind() } else { !legal.check });
            seen[s.street().index()] += 1;
            let next = match legal.raise {
                Some(r) if dice.unit() < 0.3 => Action::RaiseTo(r.min_to),
                _ => along(&s),
            };
            s.apply(next).expect("a legal move");
        }
    }
    assert!(seen.iter().all(|x| *x > 50), "{seen:?}");
}

/// Our own table of six, where the council sits with five invented players.
fn session(words: &str) -> Vec<f64> {
    let (trial, words) = Trial::split(words).expect("a trial");
    let options = Named::parse(&format!("f?{words}")).expect("options").options;
    let council = agent("ours", Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial)));
    let config = arena::SessionConfig { hands: 40, threads: 2, ..arena::SessionConfig::new(SEED, 2) };
    let others = Others { types: vec![], doubles: vec![] };
    let weak = move |session: u64| (0..5).map(|i| arena::Agent::of("weak", Weak(Practice::drawn(council::models::Kind::Invented, &others, &mut Dice::new(session * 5 + i))))).collect();
    arena::play_sessions(&config, &[council], &weak, &|_| {}).expect("a table").iter().map(|r| r.bb_per_100[0]).collect()
}

#[derive(Clone)]
struct Weak(Practice);

impl arena::Player for Weak {
    fn act(&mut self, view: &arena::View<'_>) -> Action {
        self.0.act(&blueprint::seat::visible_state(view), view.seed())
    }
}

#[test]
fn without_its_word_nothing_changes_and_no_name_has_it() {
    let words = "salt=1&home=seat&agree=off&gate=off&pull=1:1:0.03&fitted=16&kinds=GR";
    let (plain, off, on) = (session(words), session(&format!("{words}&answers=0")), session(&format!("{words}&answers=1")));
    assert_eq!(plain, off);
    assert_ne!(plain, on, "with it the council believes other things");
    assert_eq!(on, session(&format!("{words}&answers=1")), "the same cards, the same moves");
    assert!(Named::parse("file?salt=1&home=seat&pull=1:1:0.03&answers=0.5").is_err());
    assert!(Trial::split("answers=2").is_err() && Trial::split("answers=x").is_err());
}

/// What a model with the learner beside it does is what it says it does.
#[test]
fn it_plays_as_it_speaks() {
    let mut s = State::from_seed(&game(), SEED + 3);
    while s.board().is_empty() {
        s.apply(along(&s)).expect("a legal move");
    }
    s.apply(Action::RaiseTo(s.pot() / 2)).expect("a bet");
    let p = s.current_player().expect("he answers");
    let (hand, facts) = (s.hole_cards(p), Facts::of(&s));
    assert!(!facts.free());
    let mut boards = Boards::default();
    boards.see(s.board());
    let numbers: Numbers = std::array::from_fn(|i| (i as f64).cos() * 0.5);
    // A learned type looks at its column, so that its word is exact; the learner guesses its hand's place from a few others, so it gets numbers without the place.
    let mut flat = numbers;
    (28..56).for_each(|i| if [29, 30, 37, 39, 45, 46].contains(&i) { flat[i] = 0.0 });
    let fitted = Model::Fitted(Arc::new(Model::Learned(0, 0)), council::fitted::Fit { floor: 0.03, ..Default::default() });
    let model = Model::Answers(Arc::new(council::models::Answers { ours: fitted, numbers: Arc::new(flat), part: 0.5 }));
    let at = council::cards::Starts::get().at(hand);
    let says = |action: Action| model.chance(&boards, &Seen::new(&s, action), at);
    let says = [says(Action::Fold), says(Action::Call), says(Action::RaiseTo(s.max_bet() + 1))];
    assert!((says.iter().sum::<f64>() - 1.0).abs() < 1e-3, "{says:?}");
    let (n, mut did) = (20_000, [0.0; 4]);
    let mut dice = Dice::new(5);
    (0..n).for_each(|_| did[Did::of(model.act(&s, hand, &mut Default::default(), &mut dice)) as usize] += 1.0 / n as f64);
    for (says, did) in says.iter().zip([did[0], did[2], did[3]]) {
        assert!((says - did).abs() < 0.015, "{says} {did}");
    }
}

//! The council as a fixed strategy: the same spot always gets the same answer, and nothing hidden has
//! a say in it.

use std::path::{Path, PathBuf};
use std::sync::Arc;

use blueprint::{Buckets, TableRun, TableSpec, Training};
use council::agent::{Council, Fixed, Known, Named, Options};
use council::cards::{mask, Starts};
use council::dice::Dice;
use council::fixed::{spot, turned, Asked, Clock, Followed};
use council::models::{Boards, Model};
use council::notes::Notes;
use council::reading::Reading;
use council::spot::Seen;
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, Deal, State};
use rayon::prelude::*;

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

fn council(file: &Arc<dyn File>, salt: u64, notes: bool) -> Council {
    let options = Options { fixed: Some(Fixed::salted(salt)), notes, gate: notes, ..Options::default() };
    Council::new(Arc::clone(file), options)
}

fn toy() -> Arc<dyn File> {
    Arc::new(toy::Toy)
}

fn table(button: usize) -> Config {
    Config::new(&[10_000; 6], 50, 100, 0, button).expect("a table")
}

/// Hands of six who play the file, but stay in with some of the hands it folds.
fn hands(file: &dyn File, count: u64) -> Vec<Vec<State>> {
    let hand = |number: u64| {
        let mut s = State::from_seed(&table(0), 1_317_111_000 + number);
        let mut dice = Dice::new(number);
        let mut states = vec![s.clone()];
        while let Some(p) = s.current_player() {
            let mut probs = ActionProbs::new();
            file.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
            let action = probs.sample(dice.unit()).expect("a move");
            let stays = action == Action::Fold && dice.unit() < 0.4;
            s.apply(if stays { Action::Call } else { action }).expect("a legal move");
            states.push(s.clone());
        }
        states
    };
    (0..count).into_par_iter().map(hand).collect()
}

/// Every spot of the hands where somebody is to act.
fn spots(hands: &[Vec<State>]) -> Vec<State> {
    hands.iter().flatten().filter(|s| s.current_player().is_some()).cloned().collect()
}

/// Notes on each chair after these hands, as somebody saw it who held the cards of the chair before.
fn notes(council: &Council, hands: &[Vec<State>]) -> Vec<Notes> {
    let of_chair = |chair: usize| {
        let mut notes = Notes::new(council.library());
        for end in hands.iter().filter_map(|h| h.last()) {
            let us = (chair + 5) % 6;
            let mut reading = Reading::default();
            reading.follow(end, us, council.file());
            let up = end.active_mask().count_ones() >= 2 && !end.is_folded(chair);
            notes.add(council.library(), &reading, end, us, chair, up);
        }
        notes
    };
    (0..6).into_par_iter().map(of_chair).collect()
}

/// The file's moves with a hand.
fn homes(council: &Council, s: &State, hand: [Card; 2]) -> Vec<Action> {
    let mut probs = ActionProbs::new();
    council.file().chances(&PublicState::new(s), hand, &mut probs);
    probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| x.0).collect()
}

fn answers(council: &Council, notes: &[Notes], s: &State, hands: &[[Card; 2]]) -> Vec<Vec<Action>> {
    let s = turned(s);
    let mut followed = Followed::default();
    followed.follow(&s, s.current_player().expect("our turn"));
    let asked: Vec<Asked> = hands.iter().map(|&hand| Asked { hand, homes: homes(council, &s, hand) }).collect();
    let known: Known = std::array::from_fn(|seat| notes.get(seat));
    council.answer(&s, &asked, &mut followed, &known, &Clock::default())
}

fn answer(council: &Council, notes: &[Notes], s: &State) -> Vec<Action> {
    let us = s.current_player().expect("our turn");
    answers(council, notes, s, &[s.hole_cards(us)]).remove(0)
}

/// The spot with every card nobody sees dealt again.
fn blindfold(s: &State, dice: &mut Dice) -> State {
    let us = s.current_player().expect("our turn");
    let mut used = mask(&s.hole_cards(us)) | mask(s.board());
    let mut deal = *s.deal();
    for seat in (0..6).filter(|&p| p != us) {
        deal.hole[seat] = [dice.card(&mut used), dice.card(&mut used)];
    }
    let seen = s.board().len();
    deal.board[seen..].iter_mut().for_each(|c| *c = dice.card(&mut used));
    let mut again = State::new(&table(0), deal).expect("different cards");
    s.history().iter().for_each(|m| again.apply(m.action).expect("a legal move"));
    again
}

/// The same hand with everybody `by` chairs further.
fn moved(s: &State, by: usize) -> State {
    let hole: Vec<_> = (0..6).map(|p| s.hole_cards((p + 6 - by) % 6)).collect();
    let deal = Deal::new(&hole, s.deal().board).expect("the cards");
    let mut again = State::new(&table(by), deal).expect("the cards");
    s.history().iter().for_each(|m| again.apply(m.action).expect("a legal move"));
    again
}

/// Deals the hidden cards again and moves everybody round the table: no answer may change. How many
/// spots there are, and at how many the answer isn't the file's.
fn nothing_hidden_counts(council: &Council, notes: &[Notes], spots: &[State]) -> (usize, usize) {
    let one = |(i, s): (usize, &State)| {
        let first = answer(council, notes, s);
        let mut dice = Dice::new(i as u64);
        for by in 0..3 {
            let again = moved(&blindfold(s, &mut dice), (i + by) % 6);
            assert_eq!(spot(&turned(&again)), spot(s));
            assert_eq!(answer(council, notes, &again), first, "spot {i}");
        }
        let us = s.current_player().expect("our turn");
        (first != homes(council, s, s.hole_cards(us))) as usize
    };
    let changed = spots.par_iter().enumerate().map(one).sum();
    println!("{} spots, at {changed} another move than the file's", spots.len());
    (spots.len(), changed)
}

/// Asks for every ninth hand at once and then one by one. How many hands get another move than the
/// file's.
fn all_at_once_count(council: &Council, notes: &[Notes], spots: &[State]) -> usize {
    let one = |(i, s): (usize, &State)| {
        let board = mask(s.board());
        let free = Starts::get().hands.iter().copied().filter(|h| board & mask(h) == 0);
        let hands: Vec<[Card; 2]> = free.skip(i % 9).step_by(9).collect();
        let together = answers(council, notes, s, &hands);
        for (hand, together) in hands.iter().zip(&together) {
            assert_eq!(&answers(council, notes, s, &[*hand])[0], together, "spot {i}, {hand:?}");
        }
        hands.iter().zip(&together).filter(|(h, x)| homes(council, s, **h) != **x).count()
    };
    let changed = spots.par_iter().enumerate().map(one).sum();
    println!("{} spots, {changed} hands with another move than the file's", spots.len());
    changed
}

#[test]
fn nothing_hidden_and_no_chair_has_a_say() {
    let council = council(&toy(), 1, false);
    let (spots, changed) = nothing_hidden_counts(&council, &[], &spots(&hands(council.file(), 60)));
    assert!(spots > 400 && changed > 40, "too little to say anything");
}

#[test]
fn nor_with_notes_and_gate() {
    let council = council(&toy(), 3, true);
    let hands = hands(council.file(), 140);
    let notes = notes(&council, &hands[..100]);
    let (_, changed) = nothing_hidden_counts(&council, &notes, &spots(&hands[100..]));
    assert!(changed > 20, "too little to say anything");
}

/// Asked for many hands at once, it gives each the answer it gets alone.
#[test]
fn all_hands_at_once_are_the_same_as_one_by_one() {
    let council = council(&toy(), 2, false);
    let spots: Vec<State> = spots(&hands(council.file(), 200)).into_iter().step_by(61).collect();
    assert!(all_at_once_count(&council, &[], &spots) > 100, "too little to say anything");
}

#[test]
fn so_they_are_with_notes_and_gate() {
    let council = council(&toy(), 4, true);
    let hands = hands(council.file(), 200);
    let notes = notes(&council, &hands[..100]);
    let spots: Vec<State> = spots(&hands[100..]).into_iter().step_by(61).collect();
    assert!(all_at_once_count(&council, &notes, &spots) > 100, "too little to say anything");
}

/// Before the flop the suits don't count.
#[test]
fn all_hands_of_a_kind_get_one_answer_before_the_flop() {
    let council = council(&toy(), 6, false);
    let all = &Starts::get().hands;
    let before = spots(&hands(council.file(), 40)).into_iter().filter(|s| s.board().is_empty());
    let changed: usize = before.step_by(23).map(|s| {
        let answers = answers(&council, &[], &s, all);
        let mut of_kind = vec![None; 169];
        for ((hand, start), answer) in all.iter().zip(&Starts::get().start).zip(&answers) {
            assert_eq!(of_kind[*start as usize].get_or_insert(answer), &answer, "{hand:?}");
        }
        all.iter().zip(&answers).filter(|(h, x)| homes(&council, &s, **h) != **x).count()
    }).sum();
    assert!(changed > 50, "too little to say anything");
}

/// A small strategy file for six on built card tables, for whoever has no other: a few seconds of training.
fn small_file(tables: &Path, dir: &Path) -> PathBuf {
    const MENU: &str = "spec:pre_hu=2.5x,a/3x,a/a pre_mw=2.5x,a/3x,a/a open_sb=2.5x,a limp=none flop_hu=0.5,1/3x flop_mw=1 turn_hu=1/3x turn_mw=1 river_hu=1,a/3x river_mw=1";
    let training = Training { threads: 4, ..Training::default() };
    let spec = TableSpec { players: 6, stack_bb: 100, menu: MENU.into(), abstraction: tables.into(), training, ante: 0, rake: Default::default(), limp: None, share: None };
    let mut run = TableRun::open_with(spec, &dir.join("run"), Arc::new(Buckets::load(tables).expect("the card tables"))).expect("a training");
    run.train(20_000, None).expect("its rounds");
    let path = dir.join("small.bps");
    run.export().expect("the file").file.save(&path).expect("it is written");
    path
}

/// All of it on a strategy file: `COUNCIL_FILE` as in the agent's name, or else a small one trained here on the card tables in `BLUEPRINT_TABLES`. The nightly run has those.
#[test]
#[ignore = "needs a strategy file or built tables: set COUNCIL_FILE, or BLUEPRINT_TABLES to their directory"]
fn all_of_it_on_a_strategy_file() {
    let dir = std::env::temp_dir().join(format!("council-file-{}", std::process::id()));
    let name = match (std::env::var("COUNCIL_FILE"), std::env::var_os("BLUEPRINT_TABLES").map(PathBuf::from)) {
        (Ok(name), _) => name,
        (_, Some(tables)) => {
            let _ = std::fs::remove_dir_all(&dir);
            std::fs::create_dir_all(&dir).expect("a folder");
            format!("{}?tables={}&read=never-all-in&map=1", small_file(&tables, &dir).display(), tables.display())
        }
        _ => {
            eprintln!("COUNCIL_FILE and BLUEPRINT_TABLES are not set: nothing to check");
            return;
        }
    };
    let named = Named::parse(&name).expect("a name");
    let file = blueprint::TableBlueprint::open(named.file, named.tables, named.load).expect("a file");
    let file: Arc<dyn File> = Arc::new(file.with_read_rules(named.read));
    // Fewer hands on the small one: it is there every night, and the night has only so many minutes.
    let hands = hands(&*file, if dir.exists() { 350 } else { 900 });
    for with in [false, true] {
        let council = council(&file, 5, with);
        let notes = if with { notes(&council, &hands[..200]) } else { vec![] };
        let spots = spots(&hands[200..]);
        nothing_hidden_counts(&council, &notes, &spots);
        all_at_once_count(&council, &notes, &spots.into_iter().step_by(101).collect::<Vec<_>>());
    }
    let _ = std::fs::remove_dir_all(&dir);
}

/// What it says somebody holds: for every hand the chance to have done all that was done, each kind's models counted by the notes.
#[test]
fn what_the_models_say_of_the_hands() {
    let fixed = Fixed { asked: 1000, ..Fixed::salted(5) };
    let council = Council::new(toy(), Options { fixed: Some(fixed), notes: true, gate: true, ..Options::default() });
    let hands = hands(council.file(), 200);
    let notes = notes(&council, &hands[..100]);
    let known: Known = std::array::from_fn(|seat| notes.get(seat));
    let rivers: Vec<State> = spots(&hands[100..]).into_iter().filter(|s| s.board().len() == 5).step_by(5).collect();
    let mut looked = 0;
    for s in &rivers {
        let us = s.current_player().expect("somebody's turn");
        let seat = (0..6).find(|&p| p != us && !s.is_folded(p)).expect("another");
        let (mut at, mut boards, mut seen) = (State::new(&table(0), *s.deal()).expect("the cards"), Boards::default(), vec![]);
        for m in s.history() {
            if m.seat as usize == seat {
                boards.see(at.board());
                seen.push(Seen::new(&at, m.action));
            }
            at.apply(m.action).expect("a legal move");
        }
        let board = mask(s.board());
        let said = council.hands_at(s, us, seat, &known);
        assert_eq!(said.len(), council.library().len());
        for (kind, (likely, by_hand)) in said.iter().enumerate() {
            let counts = notes[seat].weights(kind);
            let all: f64 = counts.iter().sum();
            let of = |(model, count): (&Model, &f64)| {
                let mut chances = vec![count / all; 1326];
                seen.iter().for_each(|o| model.weigh(&boards, o, &mut chances));
                chances
            };
            let each: Vec<Vec<f64>> = council.library()[kind].iter().zip(&counts).map(of).collect();
            for (h, hand) in Starts::get().hands.iter().enumerate().step_by(37) {
                let right: f64 = if board & mask(hand) == 0 { each.iter().map(|x| x[h]).sum() } else { 0.0 };
                assert!((by_hand[h] - right).abs() < 1e-9 * (1.0 + right), "{hand:?}: {} and {right}", by_hand[h]);
                looked += 1;
            }
            assert!((likely - by_hand.iter().sum::<f64>() / 1081.0).abs() < 1e-12);
        }
    }
    assert!(looked > 500, "too little to say anything: {looked}");
}

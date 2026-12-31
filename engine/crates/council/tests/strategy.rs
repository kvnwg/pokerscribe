//! The council read as a strategy says what the council at the table does.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen, View};
use council::agent::{agent, heard, Council, Named, Trial};
use council::cards::{mask, Starts};
use council::notes::Notes;
use council::strategy::{Frozen, Readable, SELDOM};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State};
use rayon::prelude::*;

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

fn council(options: &str) -> Arc<Council> {
    let name = format!("toy?notes=off&gate=off&{options}");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&name).expect("options").options))
}

/// Spots of hands in which everybody checks, calls and raises at random.
fn spots(count: u64) -> Vec<State> {
    let mut spots = vec![];
    for number in 0..count {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_317_111_500 + number);
        for turn in 0.. {
            if s.current_player().is_none() {
                break;
            }
            let u = arena::mix(number, turn) % 100;
            let mut probs = ActionProbs::new();
            let hand = s.hole_cards(s.current_player().expect("somebody's turn"));
            toy::Toy.action_probs(&PublicState::new(&s), hand, &mut probs);
            let passive = if s.legal_actions().check { Action::Check } else { Action::Call };
            let action = if u < 55 { passive } else { probs.sample((u as f64 - 55.0) / 45.0).expect("a move") };
            if turn % 3 == number % 3 {
                spots.push(s.clone());
            }
            s.apply(action).expect("a legal move");
        }
    }
    spots
}

fn free(s: &State) -> Vec<[Card; 2]> {
    Starts::get().hands.iter().copied().filter(|h| mask(s.board()) & mask(h) == 0).collect()
}

fn alone(strategy: &dyn Strategy, s: &State, hand: [Card; 2]) -> ActionProbs {
    let mut probs = ActionProbs::new();
    strategy.action_probs(&PublicState::new(s), hand, &mut probs);
    probs
}

/// What the agent does in its seat.
fn at_the_table(agent: &Agent, s: &State) -> Action {
    let mut player = agent.player();
    let view = View::new(s, s.current_player().expect("our turn"), 7);
    player.begin_hand(&view);
    player.act(&view)
}

/// How often we come to `s` with `hand`, by our own moves, each asked about alone.
fn reach(strategy: &dyn Strategy, s: &State, hand: [Card; 2]) -> f64 {
    let config = Config::new(s.starting_stacks(), 50, 100, 0, s.button()).expect("a table");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let mut reach = 1.0;
    for m in s.history() {
        if Some(m.seat as usize) == s.current_player() && reach > 0.0 {
            reach *= alone(strategy, &at, hand).prob(m.action);
        }
        at.apply(m.action).expect("a legal move");
    }
    reach
}

/// Asked about all hands at once, a hand gets the chances it gets alone. Only those it would hardly ever
/// hold here may have the file's instead, and with a bar of 0 not even those.
#[test]
fn a_hand_alone_and_all_hands_get_the_same_chances() {
    let spots: Vec<State> = spots(90).into_iter().step_by(7).collect();
    let counts: Vec<[usize; 3]> = ["salt=3&home=seat", "salt=3&home=salt"]
        .iter()
        .flat_map(|options| {
            let council = council(options);
            let plain = Readable::new(self::council(&format!("{options}&kinds=none")), None);
            let one = |s: &State| {
                let public = PublicState::new(s);
                // Fresh, so that nothing is known from the question about all hands.
                let (all, single) = (Readable::new(council.clone(), None), Readable::new(council.clone(), None));
                let every = Readable::new(council.clone(), None).with_seldom(0.0);
                let (mut changed, mut held, mut seldom) = (0, 0, 0);
                let same = |a: &ActionProbs, b: &ActionProbs| {
                    let moves = a.as_slice().iter().chain(b.as_slice()).map(|x| x.0);
                    moves.into_iter().all(|m| (a.prob(m) - b.prob(m)).abs() < 1e-6)
                };
                for hand in free(s).into_iter().step_by(37) {
                    let (judged, file) = (alone(&single, s, hand), alone(&plain, s, hand));
                    let (mut together, mut finest) = (ActionProbs::new(), ActionProbs::new());
                    let mut moves: Vec<Action> = judged.as_slice().iter().chain(file.as_slice()).map(|x| x.0).collect();
                    moves.sort_by_key(|a| format!("{a:?}"));
                    moves.dedup();
                    for action in moves {
                        let mut chance = [0.0];
                        all.action_prob_for_range(&public, action, &[hand], &mut chance);
                        together.push(action, chance[0]);
                        every.action_prob_for_range(&public, action, &[hand], &mut chance);
                        finest.push(action, chance[0]);
                    }
                    assert!((together.total() - 1.0).abs() < 1e-6);
                    assert!(same(&finest, &judged), "{hand:?}");
                    if reach(&single, s, hand) >= SELDOM {
                        assert!(same(&together, &judged), "{hand:?}");
                        held += 1;
                    } else {
                        assert!(same(&together, &judged) || same(&together, &file), "{hand:?}");
                        seldom += 1;
                    }
                    changed += !same(&together, &file) as usize;
                    // Asked about alone, it is judged, whatever is known of the others: to the last digit and in
                    // the same order, so that the same dice pick the same move.
                    assert_eq!(alone(&all, s, hand).as_slice(), judged.as_slice());
                    assert_eq!(alone(&every, s, hand).as_slice(), judged.as_slice());
                }
                [held, seldom, changed]
            };
            spots.par_iter().map(one).collect::<Vec<_>>()
        })
        .collect();
    let sum = |k: usize| counts.iter().map(|x| x[k]).sum::<usize>();
    println!("{} spots: {} hands held, {} seldom, {} not as the file", spots.len(), sum(0), sum(1), sum(2));
    assert!(sum(0) > 1000 && sum(1) > 1000 && sum(2) > 50, "too little to say anything");
}

/// For an attacker with only some of our hands in mind: whatever else is in the question, a hand gets the chances that it gets alone.
#[test]
fn asked_about_some_hands_it_judges_these_and_says_the_same() {
    let spots: Vec<State> = spots(60).into_iter().step_by(9).collect();
    let council = council("salt=3&home=seat");
    let changed: usize = spots.par_iter().map(|s| {
        let public = PublicState::new(s);
        let (single, few) = (Readable::new(council.clone(), None), Readable::new(council.clone(), None).only_asked());
        let hands: Vec<_> = free(s).into_iter().step_by(61).collect();
        let judged: Vec<ActionProbs> = hands.iter().map(|&hand| alone(&single, s, hand)).collect();
        let mut moves: Vec<Action> = judged.iter().flat_map(|x| x.as_slice().iter().map(|x| x.0)).collect();
        moves.sort_by_key(|a| format!("{a:?}"));
        moves.dedup();
        let mut chances = vec![0.0; hands.len()];
        // Twice, because the second time it only looks the answer up; and the same hands in another order are another question.
        for turned in [false, false, true] {
            let asked: Vec<_> = if turned { hands.iter().rev().copied().collect() } else { hands.clone() };
            for &action in &moves {
                few.action_prob_for_range(&public, action, &asked, &mut chances);
                for (k, chance) in chances.iter().enumerate() {
                    let of = if turned { hands.len() - 1 - k } else { k };
                    assert!((chance - judged[of].prob(action)).abs() < 1e-6, "{action:?} with {:?}", hands[of]);
                }
            }
        }
        moves.len()
    }).sum();
    assert!(changed > spots.len(), "too few moves to say anything");
}

#[test]
fn it_reads_as_it_plays() {
    let spots = spots(80);
    // With the salt's draw there is one move for each hand, the one made at the table.
    let pure = council("salt=5");
    let (seated, read) = (agent("pure", pure.clone()), Readable::new(pure, None));
    spots.par_iter().for_each(|s| {
        let probs = alone(&read, s, s.hole_cards(s.current_player().expect("a turn")));
        assert_eq!(probs.as_slice(), [(at_the_table(&seated, s), 1.0)]);
    });
    // With the seat's draw the move at the table is one of those with a chance.
    let mixed = council("salt=5&home=seat");
    let (seated, read) = (agent("mixed", mixed.clone()), Readable::new(mixed, None));
    spots.par_iter().for_each(|s| {
        let probs = alone(&read, s, s.hole_cards(s.current_player().expect("a turn")));
        assert!(probs.prob(at_the_table(&seated, s)) > 0.0);
        assert!((probs.total() - 1.0).abs() < 1e-9);
    });
}

/// A page of the log for each move of the file, with its chance: added up by what the council makes of them, they are the council's chances.
#[test]
fn the_pages_of_a_hand_add_up_to_its_chances() {
    let (trial, rest) = Trial::split("salt=5&home=seat&notes=off&gate=off&agree=off&log=on").expect("a trial");
    let council = Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{rest}")).expect("options").options).on_trial(trial);
    let read = Readable::new(Arc::new(council), None);
    let (mut pages, mut changed) = (0, 0);
    for s in spots(12) {
        let hand = s.hole_cards(s.current_player().expect("a turn"));
        let written = read.pages(&s, hand);
        if written.is_empty() {
            continue;
        }
        let probs = alone(&read, &s, hand);
        for &(action, chance) in probs.as_slice() {
            let sum: f64 = written.iter().filter(|x| x.1.chosen == action).map(|x| x.0).sum();
            assert!((sum - chance).abs() < 1e-9, "{action:?}: {sum} by the pages, {chance} as it plays");
        }
        pages += written.len();
        changed += written.iter().filter(|x| x.1.chosen != x.1.home).count();
    }
    assert!(pages > 20 && changed > 0, "{pages} pages, {changed} changed moves");
}

/// Nobody asked: the file itself.
#[test]
fn without_models_it_is_the_file() {
    let read = Readable::new(council("kinds=none&salt=1&home=seat"), None);
    for s in spots(20) {
        for hand in free(&s).into_iter().step_by(97) {
            let (file, council) = (alone(&toy::Toy, &s, hand), alone(&read, &s, hand));
            file.as_slice().iter().for_each(|x| assert!((council.prob(x.0) - file.prob(x.0) / file.total()).abs() < 1e-9));
        }
    }
}

/// Notes written down after some hands and read back: the council that is read makes the moves of
/// the one at the table in the next hand, at every place.
#[test]
fn with_frozen_notes_it_plays_the_next_hand_the_same() {
    frozen_notes("toy?salt=9");
    frozen_notes("toy?salt=9&loudest=1");
    frozen_notes("toy?salt=9&pays=0.06");
}

fn frozen_notes(name: &str) {
    const HANDS: u32 = 60;
    let council = Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(name).expect("options").options));
    let text: Arc<Mutex<String>> = Arc::default();
    let write = Arc::clone(&text);
    let listener = move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        if hands == HANDS {
            let lines = notes.iter().map(|(&about, notes)| Frozen::line(session, hands, me, about, notes));
            write.lock().expect("no thread has died").extend(lines);
        }
    };
    let councils = heard("council", council.clone(), Some(Arc::new(listener)));
    let stations = Agent::new("weak", || arena::bots::builtin("call").expect("a bot").player());
    let last: Mutex<Vec<(u64, Vec<u32>, State)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        if x.number == HANDS as u64 {
            last.lock().expect("no thread has died").push((x.session, x.ids.to_vec(), x.hand.state.clone()));
        }
    };
    let config = SessionConfig { hands: HANDS + 1, threads: 4, ..SessionConfig::new(1_317_111, 40) };
    play_sessions(&config, &[stations], &|_| vec![councils.clone(); 5], &seen).expect("a table");
    let text = text.lock().expect("no thread has died").clone();
    let (mut moves, mut changed) = (0, 0);
    for (session, ids, end) in last.into_inner().expect("no thread has died") {
        let of = |place| Frozen::of_lines(&text, session, HANDS, place, &council).expect("the notes");
        let read: Vec<Readable> = (1..6).map(|place| Readable::new(council.clone(), Some(of(place)))).collect();
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
        let mut at = State::new(&config, *end.deal()).expect("the same cards");
        for m in end.history() {
            let seat = m.seat as usize;
            if ids[seat] > 0 {
                let probs = alone(&read[ids[seat] as usize - 1], &at, at.hole_cards(seat));
                assert_eq!(probs.as_slice(), [(m.action, 1.0)], "session {session}");
                let nobody = alone(&Readable::new(council.clone(), None), &at, at.hole_cards(seat));
                moves += 1;
                changed += (nobody != probs) as usize;
            }
            at.apply(m.action).expect("a legal move");
        }
    }
    println!("{moves} moves, {changed} of them another one than without notes");
    assert!(moves > 200 && changed >= 5, "too little to say anything");
}

/// No time at all: the file's move, and the council says how often that was. Plenty of time: the move
/// it makes without a clock.
#[test]
fn when_the_time_is_up_it_makes_the_files_move() {
    let spots = spots(80);
    let moves = |options: &str| -> (Vec<Action>, u64) {
        let council = council(options);
        let seated = agent("clocked", council.clone());
        let moves = spots.par_iter().map(|s| at_the_table(&seated, s)).collect();
        (moves, council.struck())
    };
    let (file, _) = moves("kinds=none&salt=5");
    let (council, never) = moves("salt=5");
    let (none, struck) = moves("salt=5&limit=0");
    let (plenty, late) = moves("salt=5&limit=60000");
    assert_eq!((&none, struck), (&file, spots.len() as u64));
    assert_eq!((&plenty, never, late), (&council, 0, 0));
    assert_ne!(council, file);
}

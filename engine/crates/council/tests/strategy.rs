//! The council read as a strategy says what the council at the table does.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen, View};
use council::agent::{agent, heard, Council, Named};
use council::cards::{mask, Starts};
use council::notes::Notes;
use council::strategy::{Frozen, Readable};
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

#[test]
fn a_hand_alone_and_all_hands_get_the_same_chances() {
    let spots: Vec<State> = spots(60).into_iter().step_by(9).collect();
    let changed: usize = ["salt=3&home=seat", "salt=3&home=salt"]
        .iter()
        .map(|options| {
            let council = council(options);
            let one = |s: &State| {
                let hands = free(s);
                let public = PublicState::new(s);
                // Fresh, so that nothing is known from the question about all hands.
                let (all, single) = (Readable::new(council.clone(), None), Readable::new(council.clone(), None));
                let some: Vec<_> = hands.iter().copied().step_by(13).collect();
                let singles: Vec<_> = some.iter().map(|&h| alone(&single, s, h)).collect();
                let mut sums = vec![0.0; some.len()];
                let mut changed = 0;
                let mut moves: Vec<Action> = singles.iter().flat_map(|p| p.as_slice().iter().map(|x| x.0)).collect();
                moves.sort_by_key(|a| format!("{a:?}"));
                moves.dedup();
                for action in moves {
                    let mut chances = vec![0.0; some.len()];
                    all.action_prob_for_range(&public, action, &some, &mut chances);
                    for (i, chance) in chances.iter().enumerate() {
                        assert!((chance - singles[i].prob(action)).abs() < 1e-6);
                        changed += ((alone(&toy::Toy, s, some[i]).prob(action) - chance).abs() > 0.01) as usize;
                        sums[i] += chance;
                    }
                }
                assert!(sums.iter().all(|x| (x - 1.0).abs() < 1e-6));
                // And what is known from then on is the same too.
                some.iter().zip(&singles).for_each(|(&h, p)| {
                    p.as_slice().iter().for_each(|x| assert!((alone(&all, s, h).prob(x.0) - x.1).abs() < 1e-6))
                });
                changed
            };
            spots.par_iter().map(one).sum::<usize>()
        })
        .sum();
    println!("{} spots, {changed} chances aren't the file's", spots.len());
    assert!(changed > 100, "too little to say anything");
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
    const HANDS: u32 = 60;
    let name = "toy?salt=9";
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

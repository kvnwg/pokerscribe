//! `types=drawn`: kind T holds sixteen people whom nobody ever was, in place of the learned types (`docs/research/runs/council/drawn_types/README.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::dice::Dice;
use council::doubles::furthest;
use council::fixed::{turned, Asked, Clock, Followed};
use council::models::{drawn_types, types_crowd, Kind, Model, Smooth, CROWD, CROWDS, TYPES_CROWD};
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const ROWS: usize = 16;

fn council(words: &str) -> Council {
    let named = Named::parse(&format!("file?salt=1&home=seat{words}")).map(|x| (x.options, x.trial)).expect("a name");
    Council::new(Arc::new(toy::Toy), named.0).on_trial(named.1)
}

#[test]
fn it_is_off_unless_the_name_asks_for_it() {
    let trial = |words: &str| Named::parse(&format!("file?salt=1{words}")).map(|x| x.trial);
    assert!(!Trial::default().drawn_types);
    assert_eq!(trial("&types=learned"), Ok(Trial::default()));
    assert_eq!(trial("&types=drawn"), Ok(Trial { drawn_types: true, ..Trial::default() }));
    // A number is a word of `examples/room.rs`, and in a bot's name it must not pass for nothing.
    for wrong in ["&types=on", "&types=", "&types=4", "&types=drawn:1", "&types=Drawn"] {
        assert!(trial(wrong).is_err(), "{wrong}");
    }
    assert!(Named::parse("file?types=drawn").is_err(), "a fixed council only");
}

/// Nothing but kind T changes, it is asked in the drawn order, and nobody sits in T and in D at once.
#[test]
fn only_the_types_change() {
    let at = |kind| Kind::ALL.iter().position(|k| *k == kind).expect("one of the four");
    let who = |c: &Council| -> Vec<Vec<String>> { c.library().iter().map(|kind| kind.iter().map(|m| format!("{m:?}")).collect()).collect() };
    let (old, new, both) = (who(&council("")), who(&council("&types=drawn")), who(&council("&types=drawn&doubles=small")));
    for kind in Kind::ALL {
        assert_eq!(old[at(kind)] == new[at(kind)], kind != Kind::Learned, "{kind:?}");
        assert_eq!(new[at(kind)] == both[at(kind)], kind != Kind::Doubles, "{kind:?}");
    }
    assert_eq!(new[at(Kind::Learned)], drawn_types().iter().map(|m| format!("{m:?}")).collect::<Vec<_>>());
    assert_eq!((old[at(Kind::Learned)].len(), new[at(Kind::Learned)].len()), (ROWS, ROWS));
    let first = ROWS * (1 + 2 * CROWDS.len());
    assert!(drawn_types().iter().enumerate().all(|(k, m)| matches!(m, Model::Double(person) if *person == first + k)));
    for c in [&new, &both] {
        assert!(c[at(Kind::Learned)].iter().all(|m| !c[at(Kind::Doubles)].contains(m)));
    }
}

/// The same sixteen on every machine, and none of them in a crowd of the doubles.
#[test]
fn the_crowd_is_drawn_once_for_all() {
    assert!(!CROWDS.contains(&TYPES_CROWD));
    let crowd = types_crowd();
    let sixteen = furthest(&crowd, ROWS);
    let number = sixteen.iter().flatten().fold(0u64, |sum, x| sum.rotate_left(7) ^ x.to_bits() as u64);
    assert_eq!((crowd.len(), sixteen.len(), number), (CROWD, ROWS, SIXTEEN), "{number:#x}");
    for large in [true, false] {
        for number in 0..CROWDS.len() {
            assert!((Smooth { large, crowd: number }).people().iter().all(|x| !crowd.contains(x)));
        }
    }
}
const SIXTEEN: u64 = 0xa848_6501_11a3_04cc;

/// Without the word every move is as before, and with it some are others.
#[test]
fn the_word_changes_moves_and_its_absence_none() {
    let councils = ["", "&types=learned", "&types=drawn", "&types=drawn&doubles=small"].map(|words| council(&format!("&notes=off&gate=off&agree=off&hedge=0{words}")));
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let (mut spots, mut other) = (0, [0; 4]);
    for number in 0..400 {
        let mut s = State::from_seed(&game, 1_322_120_000 + number);
        let mut dice = Dice::new(number);
        while let Some(p) = s.current_player() {
            let mut probs = ActionProbs::new();
            toy::Toy.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
            if number % 4 == 0 && !s.board().is_empty() {
                let turned = turned(&s);
                let homes: Vec<Action> = probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| x.0).collect();
                let says = councils.each_ref().map(|c| {
                    let mut followed = Followed::default();
                    followed.follow(&turned, turned.current_player().expect("our turn"));
                    let known: Known = std::array::from_fn(|_| None);
                    c.answer(&turned, &[Asked { hand: s.hole_cards(p), homes: homes.clone() }], &mut followed, &known, &Clock::default())
                });
                spots += 1;
                (0..4).for_each(|k| other[k] += (says[k] != says[0]) as usize);
            }
            let action = probs.sample(dice.unit()).expect("a move");
            let stays = action == Action::Fold && dice.unit() < 0.4;
            s.apply(if stays { Action::Call } else { action }).expect("a legal move");
        }
    }
    println!("{spots} spots, other moves {other:?}");
    assert!(spots > 100 && other[1] == 0 && other[2] > 0 && other[3] > 0, "{spots} {other:?}");
}

/// Beside all the words of our best bot of 31 December 2026 (`docs/research/runs/exam/told/FROZEN_NEXT.md`): only the word itself is new in what is read.
#[test]
fn the_best_bots_name_takes_the_word() {
    const NEXT: &str = "file?notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree\
        &pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off";
    let [old, new] = ["", "&types=drawn"].map(|x| Named::parse(&format!("{NEXT}{x}")).map(|x| (format!("{:?}", x.options), x.trial)).expect("a name"));
    assert_eq!(new.0, old.0);
    assert_eq!(new.1, Trial { drawn_types: true, ..old.1 });
}

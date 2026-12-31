//! `doubles=large|small`: the doubles copy people drawn from a smooth distribution, whom nobody ever was (`docs/research/runs/council/smooth_d/README.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::dice::Dice;
use council::doubles::{furthest, Style, Styles};
use council::fixed::{turned, Asked, Clock, Followed};
use council::models::{library, Kind, Model, Smooth, CROWD, CROWDS};
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const ROWS: usize = 16;

#[test]
fn it_is_off_unless_the_name_asks_for_it() {
    let trial = |words: &str| Named::parse(&format!("file?salt=1{words}")).map(|x| x.trial);
    assert_eq!(Trial::default().smooth, None);
    assert_eq!(trial("&doubles=rows"), Ok(Trial::default()));
    for (word, large, crowd) in [("large", true, 0), ("small", false, 0), ("large:3", true, 3), ("small:1", false, 1)] {
        assert_eq!(trial(&format!("&doubles={word}")), Ok(Trial { smooth: Some(Smooth { large, crowd }), ..Trial::default() }));
    }
    for wrong in ["&doubles=on", "&doubles=", "&doubles=large:4", "&doubles=large:", "&doubles=Large"] {
        assert!(trial(wrong).is_err(), "{wrong}");
    }
    assert!(Named::parse("file?doubles=large").is_err(), "a fixed council only");
}

/// Nothing but the doubles changes, and nobody of the smooth crowds is in a council that wasn't asked for them.
#[test]
fn only_the_doubles_change() {
    let all = library(&Kind::ALL, 1, None);
    let at = Kind::ALL.iter().position(|k| *k == Kind::Doubles).unwrap();
    assert_eq!(all[at].len(), ROWS);
    let mut seen = std::collections::BTreeSet::new();
    for large in [true, false] {
        for crowd in 0..CROWDS.len() {
            for (kind, models) in all.iter().enumerate() {
                for m in models {
                    let new = m.clone().with_smooth(Smooth { large, crowd });
                    match (m, &new) {
                        (Model::Double(old), Model::Double(new)) if kind == at => assert!(*old < ROWS && *new >= ROWS && seen.insert(*new)),
                        (old, new) => assert_eq!(format!("{old:?}"), format!("{new:?}")),
                    }
                }
            }
        }
    }
    assert_eq!(seen, (ROWS..ROWS * (1 + 2 * CROWDS.len())).collect());
}

/// The drawn people have the middle and the spread that the figures ask for, and the same bits on every machine.
#[test]
fn the_crowds_are_drawn_as_the_file_says() {
    for (large, figures, sum) in [(true, 58, LARGE), (false, 21, SMALL)] {
        let smooth = Smooth { large, crowd: 0 };
        let styles = smooth.styles();
        assert!((figures - 5..=figures).contains(&styles.figures()), "{}", styles.figures());
        let sixteen = furthest(&smooth.people(), ROWS);
        let number = sixteen.iter().flatten().fold(0u64, |sum, x| sum.rotate_left(7) ^ x.to_bits() as u64);
        assert_eq!((smooth.people().len(), sixteen.len(), number), (CROWD, ROWS, sum), "{large}: {number:#x}");
        let many = styles.crowd(40_000, 1_321_620);
        for (k, (middle, spread)) in [(-0.22, 0.39), (0.06, 0.41), (0.08, 0.57), (0.17, 0.49), (0.10, 0.78), (0.04, 0.10)].into_iter().enumerate() {
            let mean = many.iter().map(|x| x[k] as f64).sum::<f64>() / many.len() as f64;
            let is = (many.iter().map(|x| (x[k] as f64 - mean).powi(2)).sum::<f64>() / many.len() as f64).sqrt();
            assert!((mean - middle).abs() < 0.03 && (is / spread - 1.0).abs() < 0.08, "{large}, number {}: {mean:.3} {is:.3}", k + 1);
        }
    }
}
const LARGE: u64 = 0x9aaa_4b45_372c_e21e;
const SMALL: u64 = 0xabbc_6435_c3f2_c6df;

#[test]
fn the_sixteen_are_the_most_unlike_ones() {
    let people: Vec<Style> = [0.0, 1.0, 5.0, 4.9, -3.0].iter().map(|&x| [x, 0.0, 0.0, 0.0, 0.0, 100.0 * x]).collect();
    let first = |count| furthest(&people, count).iter().map(|x| x[0]).collect::<Vec<_>>();
    assert_eq!(first(4), [0.0, 5.0, -3.0, 1.0]);
    assert_eq!(first(9).len(), 5);
}

#[test]
fn a_broken_file_is_refused() {
    let whole = "shape a\nshift - - - - - 0.5\nbell 1\nmiddle 0 0 0 0 0 0\nthread 1 1 1 1 1 1\nown 1 1 1 1 1 1\n";
    assert_eq!(Styles::read(whole, "a").map(|x| x.figures()), Ok(19));
    assert!(Styles::read(whole, "b").is_err());
    for (from, to) in [("bell 1", "bell 0.9"), ("own 1 1", "own 1"), ("middle 0", "middle x"), ("thread", "string"), ("bell 1\n", ""), ("shift - ", "shift ")] {
        assert!(Styles::read(&whole.replacen(from, to, 1), "a").is_err(), "{from} {to}");
    }
}

/// Without the word every move is as before, `rows` says the same, and a smooth crowd plays its own part.
#[test]
fn the_word_changes_moves_and_its_absence_none() {
    let council = |words: &str| {
        let named = Named::parse(&format!("file?salt=1&home=seat&notes=off&gate=off&agree=off&hedge=0{words}")).map(|x| (x.options, x.trial)).expect("a name");
        Council::new(Arc::new(toy::Toy), named.0).on_trial(named.1)
    };
    let councils = ["", "&doubles=rows", "&doubles=large", "&doubles=small"].map(council);
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let (mut spots, mut other) = (0, [0; 4]);
    for number in 0..400 {
        let mut s = State::from_seed(&game, 1_321_619_000 + number);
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
    let [old, new] = ["", "&doubles=small"].map(|x| Named::parse(&format!("{NEXT}{x}")).map(|x| (format!("{:?}", x.options), x.trial)).expect("a name"));
    assert_eq!(new.0, old.0);
    assert_eq!(new.1, Trial { smooth: Some(Smooth { large: false, crowd: 0 }), ..old.1 });
    assert!(old.1.door.is_some() && old.1.ahead.is_some() && old.1.trust.is_some());
}

//! `door=X`: a council that is told that it sits alone (`shared=off`) is open too wherever one that isn't told would be, with X in the place of `rise=`. So being told never
//! makes it play less (`docs/research/runs/exam/told/FIVE_WEAK.md`).

use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::notes::Notes;
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const RULE: &str = "toy?salt=9&home=seat&pays=0.19&credit=60&counts=now&copies=2&lent=1";

/// Told with a steep line, not told with a flat one, and told with the second as its other door.
fn three() -> [Arc<Council>; 3] {
    ["rise=0.04&shared=off", "rise=0.02", "rise=0.04&shared=off&door=0.02"].map(|x| council(&format!("{RULE}&{x}")))
}

fn council(options: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(options).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

/// Notes after `hands` hands that are `sure` of a player, who has given `gave`, and on whom `used` was used.
fn notes(council: &Council, hands: u32, sure: f64, gave: f64, used: f64) -> Notes {
    let mut notes = Notes::new(council.library());
    for _ in 0..3 {
        let now = council.sureness(Some(&notes));
        let mut words: Vec<String> = notes.line().split(' ').map(String::from).collect();
        // Our file's own chance: the smaller it is, the surer the notes are.
        words[1] = format!("{:?}", words[1].parse::<f64>().expect("a number") - (sure - now));
        notes = council.recall(&words.join(" "), hands).expect("notes");
    }
    notes.settle(0.0, 60.0);
    notes.settle_apart(used, gave, 1.0, false);
    notes
}

/// A small generator of its own, so that the test deals the same players every time.
struct Dice(u64);

impl Dice {
    fn next(&mut self) -> f64 {
        self.0 = self.0.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1_442_695_040_888_963_407);
        (self.0 >> 33) as f64 / (1u64 << 31) as f64
    }

    /// Five players, most of them near one of the two lines or near an account's end.
    fn table(&mut self, council: &Council) -> Vec<Notes> {
        (0..6).map(|_| {
            let hands = (self.next() * 200.0) as u32;
            let sure = 2.0 + self.next() * 0.05 * hands as f64 + 2.0 * self.next();
            notes(council, hands, sure, 30.0 * self.next(), 60.0 * self.next() * self.next())
        }).collect()
    }
}

#[test]
fn the_word_is_read_with_its_rules() {
    let door = |more: &str| Named::parse(&format!("{RULE}&rise=0.04{more}")).map(|x| x.trial.door);
    assert_eq!((door(""), door("&shared=off"), door("&shared=off&door=0.02"), door("&door=0&shared=off")), (Ok(None), Ok(None), Ok(Some(0.02)), Ok(Some(0.0))));
    for wrong in ["&door=0.02", "&door=0.02&shared=on", "&shared=off&door=0.6", "&shared=off&door=-0.1", "&shared=off&door=nan", "&shared=off&door=on", "&shared=off&door=",
        "&shared=off&door=0.02&gate=off", "&shared=off&door=0.02&notes=off&gate=off", "&shared=off&door=0.02&own=0.5", "&shared=off&door=0.02&guests=0.3:0", "&shared=off&door=0.02&bold=0.5:10:agreed"] {
        assert!(door(wrong).is_err(), "{wrong}");
    }
    assert!(Named::parse("toy?salt=9&shared=off&door=0.02").is_err(), "no account");
}

/// Before the hand, against every player at a table of six: open where the told one is or the other, at the told one's price, and `stands` says the same.
#[test]
fn it_is_open_wherever_one_of_the_two_is() {
    let [told, untold, both] = three();
    let (mut dice, mut seen) = (Dice(7), [0; 4]);
    for _ in 0..400 {
        let table = dice.table(&told);
        for us in 0..6 {
            let known: Known = std::array::from_fn(|p| table.get(p).filter(|_| p != us));
            let [a, b, c] = [&told, &untold, &both].map(|x| x.open_against(6, us, &known));
            for p in (0..6).filter(|&p| p != us) {
                assert_eq!(c[p].is_some(), a[p].is_some() || b[p].is_some(), "{:?} {:?} {:?}", a[p], b[p], c[p]);
                assert!(c[p].is_none_or(|x| (x - 0.19).abs() < 1e-12), "a hand costs what it costs somebody who sits alone: {:?}", c[p]);
                let stands = both.stands(6, us, &known, p);
                assert_eq!(stands[0] >= 0.0 && stands[1] >= stands[2], c[p].is_some(), "{stands:?}");
                seen[a[p].is_some() as usize + 2 * b[p].is_some() as usize] += 1;
            }
        }
    }
    assert!(seen.iter().all(|&x| x > 100), "neither, only told, only not told, both: {seen:?}");
}

/// The same at our turn in the big blind, with the moves of the hand among what is known: one or two others have come in, everybody else has folded.
#[test]
fn it_is_open_at_our_turn_wherever_one_of_the_two_is() {
    let [told, untold, both] = three();
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let (mut dice, mut seen) = (Dice(11), [0; 4]);
    for hand in 0..400 {
        let mut s = State::from_seed(&game, 1_317_111 + hand % 20);
        for k in 0..5 {
            let action = match k == hand % 5 || k == hand % 7 {
                false => Action::Fold,
                true if hand % 3 == 0 => Action::Call,
                true => Action::RaiseTo(250 * (k as u32 + 1)),
            };
            s.apply(if s.legal_actions().allows(action) { action } else { Action::Call }).expect("a legal move");
        }
        let us = s.current_player().expect("our turn");
        let table = dice.table(&told);
        let known: Known = std::array::from_fn(|p| table.get(p).filter(|_| p != us));
        let [a, b, c] = [&told, &untold, &both].map(|x| x.opens(&s, &known));
        assert_eq!(c, a || b, "hand {hand}: {a} {b}");
        let him = (0..6).find(|&p| p != us && !s.is_folded(p)).expect("somebody is still in");
        assert_eq!(both.stands_now(&s, &known, him).expect("he is still in").1, c);
        seen[a as usize + 2 * b as usize] += 1;
    }
    assert!(seen.iter().all(|&x| x > 3), "neither, only told, only not told, both: {seen:?}");
}

/// Without the word, and for a council that isn't told, there is one door only.
#[test]
fn without_the_word_nothing_changes() {
    let [told, untold, _] = three();
    let idle = council(&format!("{RULE}&rise=0.02")).as_ref().open_against(6, 0, &[None; 6]);
    assert_eq!((told.open_against(6, 0, &[None; 6]), untold.open_against(6, 0, &[None; 6])), ([None; 6], idle));
    // On a trial that asks for a door but isn't told, the word does nothing.
    let (trial, _) = Trial::split("door=0&rise=0.02&copies=2&counts=now&lent=1").expect("a trial");
    let options = Named::parse("toy?salt=9&home=seat&pays=0.19&credit=60").expect("options").options;
    let odd = Council::new(Arc::new(toy::Toy), options).on_trial(trial);
    let mut dice = Dice(13);
    for _ in 0..100 {
        let table = dice.table(&untold);
        let known: Known = std::array::from_fn(|p| table.get(p).filter(|_| p != 0));
        assert_eq!(odd.open_against(6, 0, &known), untold.open_against(6, 0, &known));
    }
}

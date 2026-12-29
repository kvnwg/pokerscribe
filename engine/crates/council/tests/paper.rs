//! Notes on paper rebuild the very council that sits at the table, also one that counts hands and fits models to a player.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig};
use council::agent::{heard, Council, Named, Trial};
use council::cards::{mask, Starts};
use council::notes::Notes;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Config, State};

#[path = "common/paper.rs"]
mod paper;
#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

fn council(words: &str) -> Arc<Council> {
    let (trial, rest) = Trial::split(words).expect("a trial");
    let options = Named::parse(&format!("toy?{rest}")).expect("options").options;
    Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial))
}

fn station() -> Agent {
    Agent::new("weak", || arena::bots::builtin("call").expect("a bot").player())
}

fn compared(words: &str, sessions: u64) -> paper::Compared {
    let config = SessionConfig { hands: 41, threads: 4, ..SessionConfig::new(1_317_936, sessions) };
    let x = paper::compare(&council(words), station(), &config, &[3, 12, 40]);
    println!("{words}: {x:?}");
    assert_eq!(x.other, 0, "{words}: the council on paper is another one");
    assert!(x.moves > 80 && x.other_nobody > 0, "{words}: too little to say anything");
    x
}

const PLAIN: &str = "salt=9&home=seat";

/// Not one move differs, whatever the trial. And the test would notice: with the notes as they were written before, which held neither the hands
/// nor the fitted models, the councils that need them play otherwise. Those that don't need them lose nothing.
#[test]
fn the_council_on_paper_makes_every_move_of_the_one_at_the_table() {
    for (words, needs) in [
        ("", false),
        ("&pays=0.06&credit=7.5", false),
        ("&agree=off", false),
        ("&pool=on", false),
        ("&agree=off&within=15&between=15", true),
        ("&pool=on&within=15", true),
        ("&agree=off&pull=1:1:0.03&fitted=6", true),
        ("&agree=off&pays=0.06&credit=7.5&pull=1:1:0.03&fitted=6&within=15&between=15", true),
        ("&pool=on&pull=1:1:0.05&fitted=6", true),
        ("&agree=off&kinds=GTDRP", true),
        ("&agree=off&pays=0.06&credit=7.5&kinds=TP&voice=0.5", true),
        ("&agree=off&bluffs=agree&pays=0.15&credit=7.5&kinds=GTDRP", true),
        ("&agree=off&log=on", false),
        ("&agree=off&bluffs=agree&pays=0.15&credit=7.5&kinds=GTDRP&pull=1:1:0.03&fitted=6", true),
    ] {
        let x = compared(&format!("{PLAIN}{words}"), 4);
        assert_eq!(x.other_without > 0, needs, "{words}: {x:?}");
    }
    // A judge that hears the kinds' surprise: how the player has fooled them is on paper too.
    let file = std::env::temp_dir().join(format!("judge-on-paper-{}.txt", std::process::id()));
    let sorts = ["bluff", "bluff with a draw", "raise", "fold", "call", "quiet", "bigger", "smaller"];
    let zero: String = sorts.iter().map(|x| format!("{x}: mean: 0\n{x}: pot: 0\n")).collect();
    let heard = "mean: 1.5\nleast: 0\nerror: -1\ncopies: 0\nodd: -5\nodd hands: -1\nfitting: 5\nfitting hands: 1\nbefore the flop: 0\nriver: 0\nseveral: 0\nmargin: 0\n";
    std::fs::write(&file, format!("{heard}{zero}")).expect("a place for files");
    let x = compared(&format!("{PLAIN}&judge={}", file.display()), 4);
    assert!(x.other_without > 0, "without the surprise it is another judge: {x:?}");
    // The hand's move drawn by the salt.
    compared("salt=9&agree=off&pull=1:1:0.03&fitted=6", 3);
}

/// What the council at place 1 knows of everybody after `hands` hands of a session, and the lines that say so.
fn told(council: &Arc<Council>, hands: u32) -> (String, HashMap<u32, Notes>) {
    let told: Arc<Mutex<(String, HashMap<u32, Notes>)>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, now: u32, me: u32, notes: &HashMap<u32, Notes>| {
        if (now, me) == (hands, 1) {
            let lines = notes.iter().map(|(&about, notes)| Frozen::line(session, now, me, about, notes));
            *write.lock().expect("no thread has died") = (lines.collect(), notes.clone());
        }
    };
    let councils = heard("council", Arc::clone(council), Some(Arc::new(listener)));
    let config = SessionConfig { hands, threads: 1, ..SessionConfig::new(1_317_936, 1) };
    play_sessions(&config, &[station()], &|_| vec![councils.clone(); 5], &|_| ()).expect("a table");
    let told = std::mem::take(&mut *told.lock().expect("no thread has died"));
    told
}

const FITS: &str = "salt=9&agree=off&pull=1:1:0.03&fitted=6&within=15&between=15";

/// The notes come back from paper to the last digit. A council that fits nothing writes what it always wrote.
#[test]
fn notes_come_back_from_paper_as_they_were() {
    for words in ["salt=9", "salt=9&pays=0.06&credit=7.5", "salt=9&agree=off", FITS, "salt=9&agree=off&kinds=TP", "salt=9&agree=off&bluffs=agree&kinds=GTDRP&pull=1:1:0.03&fitted=6"] {
        let council = council(words);
        let (text, notes) = told(&council, 12);
        let paper = Frozen::of_lines(&text, 0, 12, 1, &council).expect("the notes");
        assert_eq!(notes.len(), 5);
        assert!(notes.iter().all(|(&about, x)| paper.notes[about as usize].as_ref() == Some(x)), "{words}");
        let numbers = council.library().iter().map(Vec::len).sum::<usize>() + 2 + words.contains("pays") as usize;
        for line in text.lines() {
            let words: Vec<&str> = line.split(' ').skip(4).collect();
            let plain = words.iter().take_while(|x| x.parse::<f64>().is_ok()).count();
            assert_eq!(plain, numbers);
            let more = ["fitted=", "past="].iter().any(|x| text.contains(x));
            assert_eq!(words.len() > numbers, more, "nothing but numbers without fitted models and single people");
        }
    }
}

/// A council takes nobody else's fitted models for its own, and doesn't play without them. One that fits nothing plays by the rest, as at a table of its own.
#[test]
fn a_council_only_takes_models_fitted_in_its_own_way() {
    let (text, _) = told(&council(FITS), 12);
    let read = |text: &str, words: &str| Frozen::of_lines(text, 0, 12, 1, &council(words));
    assert!(read(&text, FITS).is_ok());
    for (from, to) in [("pull=1:1", "pull=1:2"), (":0.03", ":0.05"), ("fitted=6", "fitted=7"), ("salt=9", "salt=9&asked=5"), ("salt=9", "salt=9&set=1")] {
        let error = read(&text, &FITS.replace(from, to)).expect_err(to);
        assert!(error.contains("way"), "{to}: {error}");
    }
    let bare: String = text.lines().map(|x| format!("{}\n", x.split(" fitted=").next().expect("a line"))).collect();
    assert!(read(&bare, FITS).expect_err("no models").contains("without fitted models"));
    let (with, without) = (read(&text, "salt=9").expect("today's"), read(&bare, "salt=9").expect("today's"));
    assert_eq!(with.notes, without.notes);
    // Half a line, a word that is no number, and too much.
    for broken in [text[..text.len() - 40].to_string(), text.replace("fitted=1.0", "fitted=one"), text.replace('\n', " 1 2\n")] {
        assert!(read(&broken, FITS).is_err());
    }
}

/// A council that asks single people doesn't play without what a player has been through, and one that doesn't ask them leaves it out.
#[test]
fn a_council_that_asks_single_people_needs_the_past() {
    let (text, _) = told(&council("salt=9&kinds=TP"), 12);
    let read = |text: &str, words: &str| Frozen::of_lines(text, 0, 12, 1, &council(words));
    assert!(text.contains(" past=") && read(&text, "salt=9&kinds=TP").is_ok());
    let bare: String = text.lines().map(|x| format!("{}\n", x.split(" past=").next().expect("a line"))).collect();
    assert!(read(&bare, "salt=9&kinds=TP").expect_err("no past").contains("been through"));
    let (plain, _) = told(&council("salt=9&kinds=T"), 12);
    assert!(!plain.contains(" past=") && read(&plain, "salt=9&kinds=T").is_ok());
    for broken in [text.replace(" past=", " past=x"), text.replace(',', ",-,")] {
        assert!(read(&broken, "salt=9&kinds=TP").is_err());
    }
}

/// An attacker asks about every hand at once, and the council's own play asks about one. On paper with fitted models too, both say the same.
#[test]
fn all_hands_and_one_hand_are_the_same_council_on_paper() {
    let council = council(&FITS.replace("salt=9", "salt=9&home=seat&gate=off"));
    let (text, _) = told(&council, 12);
    let of = |place| Frozen::of_lines(&text, 0, 12, place, &council).expect("the notes");
    let (mut hands, mut other) = (0, 0);
    for number in 0..40u64 {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_317_936_500 + number);
        for turn in 0..number % 9 {
            if s.current_player().is_none() {
                break;
            }
            let legal = s.legal_actions();
            let action = if legal.check { nlhe::Action::Check } else if arena::mix(number, turn) % 100 < 45 { nlhe::Action::Fold } else { nlhe::Action::Call };
            s.apply(action).expect("a legal move");
        }
        if s.current_player().is_none() {
            continue;
        }
        let public = PublicState::new(&s);
        let read = || Readable::new(Arc::clone(&council), Some(of(1))).with_seldom(0.0);
        let nobody = Readable::new(Arc::clone(&council), None);
        let (all, alone) = (read(), read());
        for &hand in Starts::get().hands.iter().filter(|h| mask(s.board()) & mask(&h[..]) == 0).step_by(97) {
            let (mut one, mut blind) = (ActionProbs::new(), ActionProbs::new());
            alone.action_probs(&public, hand, &mut one);
            nobody.action_probs(&public, hand, &mut blind);
            for &(action, chance) in one.as_slice() {
                let mut every = [0.0];
                all.action_prob_for_range(&public, action, &[hand], &mut every);
                assert!((every[0] - chance).abs() < 1e-9, "{hand:?} {action:?}: {} and {chance}", every[0]);
            }
            hands += 1;
            other += (one.as_slice() != blind.as_slice()) as usize;
        }
    }
    println!("{hands} hands, {other} of them played otherwise than by a council that knows nobody");
    assert!(hands > 200 && other > 10, "too little to say anything");
}

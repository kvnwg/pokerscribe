//! A crowd that was learned on earlier evenings as one kind more ([`council::crowd`], `crowd=` in a trial): it says what the program said that measured it, and it changes nothing where
//! it has nothing to say.

use std::path::PathBuf;
use std::sync::Arc;

use council::agent::{Council, Known, Named, Trial};
use council::cards::STARTS;
use council::crowd::{by_hand, foretold, Lesson, Table, WORDS};
use council::dice::Dice;
use council::fixed::{turned, Asked, Clock, Followed};
use council::notes::Notes;
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, Deal, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const TOLD: &str = include_str!("data/crowd.txt");

fn numbers<T: std::str::FromStr>(x: &str) -> Vec<T> {
    x.split(',').map(|x| x.parse().ok().expect("a number")).collect()
}

/// A hand of `data/crowd.txt`, over.
fn hand(words: &[&str]) -> (State, usize) {
    let (us, blinds) = (words[1].parse().expect("a seat"), words[2..6].iter().map(|x| x.parse::<u32>().expect("a number")).collect::<Vec<_>>());
    let (stacks, cards, board): (Vec<u32>, Vec<u8>, Vec<u8>) = (numbers(words[6]), numbers(words[7]), numbers(words[8]));
    let game = Config::new(&stacks, blinds[1], blinds[2], blinds[3], blinds[0] as usize).expect("a table");
    let mut deal = State::from_seed(&game, 1).deal().to_owned();
    deal.hole.iter_mut().zip(cards.chunks(2)).for_each(|(seat, cards)| *seat = [cards[0], cards[1]]);
    deal.board = board.try_into().expect("five cards");
    let mut s = State::new(&game, deal).expect("other cards for everybody");
    for m in words[9].split(',') {
        let action = match m {
            "f" => Action::Fold,
            "x" => Action::Check,
            "c" => Action::Call,
            to => Action::RaiseTo(to[1..].parse().expect("an amount")),
        };
        s.apply(action).expect("a legal move");
    }
    (s, us)
}

/// Every chance, every range and every hand's evidence of some hundred decisions, as the program said them that measured the idea (`docs/research/runs/council/crowd/README.md`).
#[test]
fn it_says_what_the_measuring_program_said() {
    let (mut table, mut played, mut seen) = (Table::nothing(), None, 0);
    let mut at = [0; 6];
    let mut by_seat: Vec<Option<Vec<_>>> = vec![None; 6];
    for line in TOLD.lines().filter(|x| !x.starts_with('#')) {
        let words: Vec<&str> = line.split(' ').collect();
        match words[0] {
            "T" => table = Table::of_words(&line[2..]).expect("a table"),
            "H" => (played, at, by_seat) = (Some(hand(&words)), [0; 6], vec![None; 6]),
            "D" => {
                let (s, us) = played.as_ref().expect("a hand");
                let seat: usize = words[1].parse().expect("a seat");
                let moves = by_seat[seat].get_or_insert_with(|| by_hand(&table, s, *us, seat));
                let said = &moves[at[seat]];
                at[seat] += 1;
                assert_eq!(said.len() == STARTS, words[2] == "0", "{line}");
                for x in &words[3..] {
                    let x: Vec<&str> = x.split(':').collect();
                    let (own, chances) = said[x[0].parse::<usize>().expect("a hand")];
                    let [p, fold, stay, raise] = std::array::from_fn(|i| x[i + 1].parse::<f64>().expect("a number"));
                    assert!((own - p).abs() <= 2e-4 * p + 1e-9, "hand {}: {own:e} and {p:e}: {line}", x[0]);
                    assert!(chances.iter().zip([fold, stay, raise]).all(|(a, b)| (a - b).abs() < 2e-5), "hand {}: {chances:?}: {line}", x[0]);
                }
                seen += 1;
            }
            _ => {
                let (s, us) = played.as_ref().expect("a hand");
                let told = foretold(std::slice::from_ref(&table), s, *us, words[1].parse().expect("a seat"));
                // That program counts in bits.
                let x: Vec<f64> = words[2..].iter().map(|x| x.parse::<f64>().expect("a number") * std::f64::consts::LN_2).collect();
                match told {
                    // Only what comes after the flop is used, so nobody asks for the rest of somebody who did nothing there.
                    None => assert!(x[1] == 0.0 && x[3] == 0.0, "{line}"),
                    Some(told) => assert!(told.iter().flatten().zip(&x).all(|(a, b)| (a - b).abs() < 2e-3), "{told:?}: {line}"),
                }
            }
        }
    }
    assert!(seen > 400, "{seen} decisions");
}

/// A file for a test: what `change` makes of a table that corrects nothing.
fn file(name: &str, change: impl Fn(&mut Vec<f64>)) -> String {
    let mut numbers = vec![0.0; 6 * WORDS];
    change(&mut numbers);
    let words: Vec<String> = numbers.iter().chain(&[9.0, 9.0]).map(|x| x.to_string()).collect();
    let path = PathBuf::from(env!("CARGO_TARGET_TMPDIR")).join(format!("crowd-{name}-{}.txt", std::process::id()));
    std::fs::write(&path, format!("# for a test\n{}\n", words.join(" "))).expect("a file");
    path.to_str().expect("a path").into()
}

/// The constants of staying in against a bet: after the flop on its three streets, and before it.
fn stays(x: f64) -> impl Fn(&mut Vec<f64>) {
    move |all| {
        (0..3).for_each(|i| all[i] = x);
        (0..2).for_each(|i| all[3 * WORDS + i] = x);
    }
}

#[test]
fn the_word_is_read_with_its_rules() {
    let [a, b] = [file("a", |_| ()), file("b", stays(1.0))];
    let way = |words: String| Trial::split(&words).map(|x| x.0.crowd);
    let one = way(format!("crowd={a}")).expect("a word").expect("a crowd");
    assert_eq!((one.tables, one.part, one.first), (&[Table::nothing()].map(|_| Table::read(&a).expect("a table"))[..], 0.6, 0.5));
    let two = way(format!("agree=off&crowd={a}+{b}&crowd-part=0.4&crowd-first=0.2")).expect("words").expect("a crowd");
    assert_eq!((two.tables.len(), two.part, two.first), (2, 0.4, 0.2));
    assert_eq!(way("agree=off".into()), Ok(None));
    for wrong in [format!("crowd={a}+{a}"), format!("crowd={a}x"), "crowd=".into(), "crowd-part=0.5".into(), format!("crowd={a}&crowd-part=1"), format!("crowd={a}&crowd-first=1"), format!("crowd={a}&crowd-first=-0.1")] {
        assert!(way(wrong.clone()).is_err(), "{wrong}");
    }
    assert!(Table::of_words("1 2 3").is_err() && Table::of_words(&vec!["nan"; 6 * WORDS + 2].join(" ")).is_err());
    assert!(Named::parse(&format!("file?salt=1&crowd={a}")).is_err(), "no agent's name leads to one");
}

const WORDS_OF_A_COUNCIL: &str = "salt=1&home=seat&kinds=GTDR&notes=on&gate=off&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&set=0";

fn council(more: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(&format!("{WORDS_OF_A_COUNCIL}{more}")).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{options}")).expect("options").options).on_trial(trial))
}

/// Hands between six who play the toy file and stay in more often: every spot at which somebody thinks, and who sits where.
fn hands(count: u64) -> Vec<Vec<State>> {
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    (0..count).map(|number| {
        let (mut s, mut dice, mut all) = (State::from_seed(&game, 1_318_270_100 + number), Dice::new(number), vec![]);
        while let Some(p) = s.current_player() {
            all.push(s.clone());
            let mut probs = ActionProbs::new();
            toy::Toy.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
            let action = probs.sample(dice.unit()).expect("a move");
            let stays = action == Action::Fold && dice.unit() < 0.4;
            s.apply(if stays { Action::Call } else { action }).expect("a legal move");
        }
        all.push(s);
        all
    }).collect()
}

/// The council's move at `s` with the hand that is held there, for each move the file may make.
fn answer(council: &Council, notes: &[Notes], s: &State) -> Vec<Action> {
    let s = turned(s);
    let us = s.current_player().expect("our turn");
    let (hand, mut probs) = (s.hole_cards(us), ActionProbs::new());
    toy::Toy.chances(&PublicState::new(&s), hand, &mut probs);
    let homes: Vec<Action> = probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|x| x.0).collect();
    let mut followed = Followed::default();
    followed.follow(&s, us);
    let known: Known = std::array::from_fn(|p| notes.get(p).filter(|_| p != us));
    council.answer(&s, &[Asked { hand, homes }], &mut followed, &known, &Clock::default()).remove(0)
}

/// With a part of nothing the council answers as one that never heard of a crowd, move for move; with the usual part and a crowd that gives up everything it bets more and folds less
/// than with one that never lets go.
#[test]
fn it_has_its_part_and_nothing_else() {
    let [calls, folds] = [file("calls", stays(4.0)), file("folds", stays(-4.0))];
    let all = hands(14);
    let spots: Vec<&State> = all.iter().flat_map(|x| &x[..x.len() - 1]).collect();
    let moves = |more: &str| -> Vec<Vec<Action>> { let council = council(more); spots.iter().map(|s| answer(&council, &[], s)).collect() };
    let plain = moves("");
    assert_eq!(plain, moves(&format!("&crowd={calls}&crowd-part=0.01")), "a part that isn't asked");
    let of = |x: &[Vec<Action>]| {
        let count = |yes: &dyn Fn(&Action) -> bool| x.iter().flatten().filter(|a| yes(a)).count();
        [count(&|a| *a == Action::Fold), count(&|a| matches!(a, Action::RaiseTo(_)))]
    };
    let [stations, mice] = [&calls, &folds].map(|x| of(&moves(&format!("&crowd={x}&crowd-part=0.9&crowd-first=0.9"))));
    assert!(mice[1] > stations[1], "folds and raises: against stations {stations:?}, against mice {mice:?}, without a crowd {:?}", of(&plain));
}

/// Tonight's players decide which table is heard, and whether one is at all.
#[test]
fn tonight_decides() {
    let [calls, folds] = [file("tonight-calls", stays(2.0)), file("tonight-folds", stays(-2.0))];
    let both = council(&format!("&crowd={calls}+{folds}"));
    let all = hands(60);
    let mut notes: Vec<Notes> = (0..6).map(|_| Notes::new(both.library())).collect();
    for hand in &all {
        let s = hand.last().expect("a hand");
        (1..6).for_each(|seat| both.add_crowd(&mut notes[seat], s, 0, seat));
    }
    assert!(notes[0].crowd().is_empty());
    let lead: Vec<f64> = (0..2).map(|t| notes[1..].iter().map(|x| x.crowd()[t] - x.crowd()[2]).sum()).collect();
    assert!(lead[0] > lead[1] + 3.0, "these players stay in: {lead:?}");
    let known: Known = std::array::from_fn(|p| notes.get(p).filter(|_| p > 0));
    let (counts, part) = both.hears(&known).expect("it is heard");
    assert!(counts[0] > 10.0 * counts[1], "{counts:?}");
    let sure = lead[0].max(0.0).exp() / 3.0;
    assert!((part - 0.6 * (lead[0].exp() + lead[1].exp()) / (lead[0].exp() + lead[1].exp() + 1.0)).abs() < 1e-9 && part > 0.0, "{part} {sure}");
    let wrong = council(&format!("&crowd={folds}"));
    let mut notes: Vec<Notes> = (0..6).map(|_| Notes::new(wrong.library())).collect();
    for hand in &all {
        (1..6).for_each(|seat| wrong.add_crowd(&mut notes[seat], hand.last().expect("a hand"), 0, seat));
    }
    let known: Known = std::array::from_fn(|p| notes.get(p).filter(|_| p > 0));
    assert!(wrong.hears(&known).is_none_or(|x| x.1 < 0.1), "a table that is wrong isn't heard: {:?}", wrong.hears(&known));
}

/// The rows of a lesson have the numbers that a learner reads, in their places.
#[test]
fn a_lesson_says_what_was_seen() {
    let mut lesson = Lesson::default();
    for (number, hand) in hands(12).iter().enumerate() {
        lesson.hand(7, number, hand.last().expect("a hand"), &[0, 1, 2, 3, 4, 5]);
    }
    assert!(lesson.0.len() % Lesson::EACH == 0 && Lesson::EACH == 327);
    let rows: Vec<&[f32]> = lesson.0.chunks(Lesson::EACH).collect();
    assert!(rows.len() > 30, "{}", rows.len());
    for row in rows {
        let (head, shown, spot) = (&row[..4], &row[4..16], &row[16..27]);
        assert!(head[0] == 7.0 && head[1] < 12.0 && (1.0..6.0).contains(&head[2]) && (0.0..5.0).contains(&head[3]), "{head:?}");
        assert!(spot[0] > 0.0 || head[1] % 3.0 == 0.0, "before the flop every third hand");
        assert_eq!(spot[1] <= 0.0, head[3] >= 3.0, "nobody had bet: {head:?} {spot:?}");
        assert!(shown[0] == -1.0 || (0.0..25.0).contains(&shown[0]) && (-1.0..=1.0).contains(&shown[1]));
        let cells: Vec<&[f32]> = row[27..].chunks(12).collect();
        assert!(cells.len() == 25 && (cells.iter().map(|x| x[0]).sum::<f32>() - 1.0).abs() < 1e-4);
        assert!(cells.iter().all(|c| c[2..].iter().all(|x| (0.0..=1.0).contains(x))));
    }
}

/// So that nothing here depends on how a deal is built.
#[test]
fn the_stored_hands_are_whole() {
    let deals: Vec<Deal> = TOLD.lines().filter(|x| x.starts_with('H')).map(|x| *hand(&x.split(' ').collect::<Vec<_>>()).0.deal()).collect();
    assert!(deals.len() > 20);
}

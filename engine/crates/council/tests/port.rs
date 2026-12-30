//! The port plays the audit's program move for move. The stored hands were played by that program
//! (docs/research/runs/council/prototype/spots.py) with the toy strategy as its file.

use std::sync::Arc;

use council::agent::{Council, Named, Options};
use council::dice::{mix, Dice};
use council::notes::Notes;
use council::reading::{turn, Reading};
use council::spot::SEATS;
use council::File;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, Deal, State};
use rayon::prelude::*;

#[path = "common/toy.rs"]
mod toy;
use toy::Toy;

impl File for Toy {}

fn toy() -> Arc<dyn File> {
    Arc::new(Toy)
}

/// Hands of a session in the stored ones.
const SESSION: u64 = 150;

/// A stored hand: `ARM SEED HAND BUTTON MOVES`.
struct Hand {
    arm: String,
    seed: u64,
    number: u64,
    button: usize,
    /// Everybody's moves; `true` where the council left the file's move.
    moves: Vec<(Action, bool)>,
}

fn read(text: &str) -> Vec<Hand> {
    let action = |word: &str| {
        let bare = word.trim_end_matches('*');
        let action = match bare.split_at(1) {
            ("f", _) => Action::Fold,
            ("k", _) => Action::Check,
            ("c", _) => Action::Call,
            (_, to) => Action::RaiseTo(to.parse().expect("an amount")),
        };
        (action, bare.len() < word.len())
    };
    let hand = |line: &str| {
        let words: Vec<&str> = line.split(' ').collect();
        Hand {
            arm: words[0].into(),
            seed: words[1].parse().expect("a seed"),
            number: words[2].parse().expect("a number"),
            button: words[3].parse().expect("a seat"),
            moves: words[4..].iter().map(|w| action(w)).collect(),
        }
    };
    text.lines().filter(|l| !l.is_empty()).map(hand).collect()
}

fn council(hand: &Hand, file: &Arc<dyn File>) -> Council {
    let full = hand.arm == "full";
    let options = Options {
        notes: full,
        gate: full,
        library_seed: hand.seed,
        ..Options::default()
    };
    Council::new(Arc::clone(file), options)
}

/// The table as seat 0 sees it: every hidden card is another one.
fn blindfold(s: &State) -> State {
    let mut spare = (0..52 as Card).rev().filter(|c| !s.hole_cards(0).contains(c) && !s.board().contains(c));
    let mut hole = s.deal().hole;
    hole[1..].iter_mut().flatten().for_each(|c| *c = spare.next().expect("a card"));
    let mut board = s.deal().board;
    board[s.board().len()..].iter_mut().for_each(|c| *c = spare.next().expect("a card"));
    s.with_deal(Deal { hole, board }).expect("different cards")
}

/// Plays a stored hand again; how many moves were ours, and how many of them weren't the file's.
fn replay(hand: &Hand, council: &Council, notes: &mut [Notes]) -> (usize, usize) {
    let seed = mix(hand.seed * 7 + 3, hand.number);
    let table = Config::new(&[10_000; SEATS], 50, 100, 0, hand.button).expect("a table");
    let mut s = State::from_seed(&table, seed);
    let mut reading = Reading::default();
    let (mut ours, mut changed) = (0, 0);
    for (i, &(action, other)) in hand.moves.iter().enumerate() {
        if s.current_player() == Some(0) {
            let seen = blindfold(&s);
            let mut probs = ActionProbs::new();
            council.file().chances(&PublicState::new(&seen), seen.hole_cards(0), &mut probs);
            let home = probs.sample(Dice::new(mix(seed ^ 0x5555, turn(&seen, 0))).unit()).expect("a move");
            reading.follow(&seen, 0, council.file());
            let known = std::array::from_fn(|p| p.checked_sub(1).and_then(|k| notes.get(k)));
            let at = format!("{} hand {}, move {i}", hand.arm, hand.number);
            assert_eq!(council.choose(&seen, home, &reading, &known, seed), action, "{at}, file {home:?}");
            assert_eq!(home != action, other, "{at}: the file's move is {home:?}");
            ours += 1;
            changed += other as usize;
        }
        s.apply(action).expect("a legal move");
    }
    if council.remembers() {
        reading.follow(&s, 0, council.file());
        for (k, notes) in notes.iter_mut().enumerate() {
            let up = s.active_mask().count_ones() >= 2 && !s.is_folded(k + 1);
            notes.add(council.library(), &reading, &s, 0, k + 1, up);
        }
    }
    (ours, changed)
}

fn all(parts: Vec<(usize, usize)>) -> (usize, usize) {
    parts.into_iter().fold((0, 0), |a, b| (a.0 + b.0, a.1 + b.1))
}

/// Without notes every hand stands alone.
#[test]
fn the_core_makes_the_prototypes_moves() {
    let hands = read(include_str!("data/core.txt"));
    let council = council(&hands[0], &toy());
    let (ours, changed) = all(hands.par_iter().map(|h| replay(h, &council, &mut [])).collect());
    println!("{ours} moves of {} hands, {changed} not the file's", hands.len());
    assert!(ours >= 1000 && changed >= 100, "too few stored moves to say anything: {ours}, {changed}");
}

/// Plays the sessions of each text in turn, every one with new notes.
fn sessions(files: &[&str], file: &Arc<dyn File>) -> (usize, usize) {
    let play = |text: &&str| {
        let hands = read(text);
        let council = council(&hands[0], file);
        let mut notes = vec![];
        let mut last = u64::MAX;
        let one = |hand: &Hand| {
            if hand.number / SESSION != last {
                last = hand.number / SESSION;
                notes = vec![Notes::new(council.library()); SEATS - 1];
            }
            replay(hand, &council, &mut notes)
        };
        all(hands.iter().map(one).collect())
    };
    all(files.par_iter().map(play).collect())
}

/// With notes and gate, the hands of a session follow each other.
#[test]
fn notes_and_gate_make_the_prototypes_moves() {
    let (doubles, five) = (include_str!("data/full-doubles.txt"), include_str!("data/full-real-five.txt"));
    let (ours, changed) = sessions(&[doubles, five, include_str!("data/full-stations.txt")], &toy());
    println!("{ours} moves, {changed} not the file's");
    assert!(changed >= 20, "too few stored moves to say anything: {ours}, {changed}");
}

/// The same on a real strategy file: `COUNCIL_FILE` as in the agent's name, `COUNCIL_SPOTS` the files
/// of hands, with commas between them (docs/research/runs/council/prototype/spots.py makes them).
#[test]
#[ignore = "needs a strategy file and its hands: set COUNCIL_FILE and COUNCIL_SPOTS"]
fn a_strategy_file_makes_the_prototypes_moves() {
    let (Ok(name), Ok(spots)) = (std::env::var("COUNCIL_FILE"), std::env::var("COUNCIL_SPOTS")) else {
        eprintln!("COUNCIL_FILE and COUNCIL_SPOTS are not set: nothing to check");
        return;
    };
    let named = Named::parse(&name).expect("a name");
    let file = blueprint::TableBlueprint::open(named.file, named.tables, named.load).expect("a file");
    let file: Arc<dyn File> = Arc::new(file.with_read_rules(named.read));
    let texts: Vec<String> = spots.split(',').map(|p| std::fs::read_to_string(p).expect("hands")).collect();
    let (core, full): (Vec<&str>, Vec<&str>) = texts.iter().map(String::as_str).partition(|t| t.starts_with("core"));
    for text in core {
        let hands = read(text);
        let council = council(&hands[0], &file);
        println!("core: {:?}", all(hands.par_iter().map(|h| replay(h, &council, &mut [])).collect()));
    }
    println!("full: {:?}", sessions(&full, &file));
}

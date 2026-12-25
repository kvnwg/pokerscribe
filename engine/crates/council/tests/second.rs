//! `second=FILE2&second-pays=X`: another file plays whole hands against players who are surely unlike us and have paid.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::agent::{agent, heard, Council, Known, Named, Trial};
use council::fixed::turned;
use council::notes::{Notes, GATE};
use council::second::{self, Played};
use council::strategy::{Frozen, Readable};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// The second file: the toy, but where the toy folds, it calls now and then. Not so often that it plays like the callers here.
struct Loose;

const CALLS: f64 = 0.3;

impl Strategy for Loose {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        let mut toys = ActionProbs::new();
        toy::Toy.chances(public, hand, &mut toys);
        let folds = toys.prob(Action::Fold);
        for &(action, chance) in toys.as_slice() {
            out.push(action, match action {
                Action::Fold => folds * (1.0 - CALLS),
                Action::Call => chance + folds * CALLS,
                _ => chance,
            });
        }
    }
}

impl File for Loose {}

const V0: &str = "salt=9&home=seat&pays=0.3&credit=2";
const V2: &str = "salt=9&home=seat&pays=0.3&credit=2&agree=off&bluffs=agree";

/// `second`: the second file and its price.
fn council(words: &str, second: Option<(Arc<dyn File>, f64)>) -> Council {
    let (trial, options) = Trial::split(words).expect("options");
    let council = Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{options}")).expect("options").options).on_trial(trial);
    match second {
        Some((file, pays)) => council.with_second(file, pays, GATE),
        None => council,
    }
}

fn loose(words: &str, pays: f64) -> Council {
    council(words, Some((Arc::new(Loose), pays)))
}

fn alone(file: Arc<dyn File>) -> Agent {
    agent("alone", Arc::new(Council::new(file, Named::parse("x?kinds=none&notes=off&gate=off").expect("options").options)))
}

fn caller() -> Agent {
    Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player())
}

/// What happened in a hand: its end, how we played it, and what we knew of everybody after it.
struct Hand {
    end: State,
    ids: Vec<u32>,
    seeds: Vec<u64>,
    played: Option<Played>,
    after: HashMap<u32, Notes>,
}

/// We sit with `others` for some sessions. By session and hand.
fn play(us: Council, others: Vec<Agent>, hands: u32, sessions: u64) -> HashMap<(u64, u64), Hand> {
    let told: Arc<Mutex<HashMap<(u64, u32), HashMap<u32, Notes>>>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        assert_eq!(me, 0);
        write.lock().expect("no thread has died").insert((session, hands), notes.clone());
    };
    let us = heard("council", Arc::new(us), Some(Arc::new(listener)));
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_317_111, sessions) };
    let all: Mutex<HashMap<(u64, u64), Hand>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let hand = Hand { end: x.hand.state.clone(), ids: x.ids.to_vec(), seeds: x.seeds.to_vec(), played: second::take(0), after: HashMap::new() };
        all.lock().expect("no thread has died").insert((x.session, x.number), hand);
    };
    play_sessions(&config, &[us], &|_| others.clone(), &seen).expect("a table");
    let mut all = all.into_inner().expect("no thread has died");
    let mut told = told.lock().expect("no thread has died");
    all.iter_mut().for_each(|((session, number), hand)| hand.after = told.remove(&(*session, *number as u32 + 1)).unwrap_or_default());
    all
}

fn made(hands: &HashMap<(u64, u64), Hand>) -> HashMap<(u64, u64), Vec<Action>> {
    hands.iter().map(|(&k, x)| (k, x.end.history().iter().map(|m| m.action).collect())).collect()
}

/// What our seat does in a hand, replayed: by decision, the state and the move.
fn ours(hand: &Hand) -> Vec<(State, Action)> {
    let us = hand.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
    let config = Config::new(hand.end.starting_stacks(), hand.end.small_blind(), hand.end.big_blind(), 0, hand.end.button()).expect("a table");
    let mut at = State::new(&config, *hand.end.deal()).expect("the same cards");
    let mut out = vec![];
    for m in hand.end.history() {
        if m.seat as usize == us {
            out.push((at.clone(), m.action));
        }
        at.apply(m.action).expect("a legal move");
    }
    out
}

fn mixed() -> Vec<Agent> {
    let ours = || alone(Arc::new(toy::Toy));
    vec![caller(), ours(), caller(), caller(), ours()]
}

/// The words are off, and without them nothing changes. A second file that is the first one over again changes no move: not at a price that nobody can pay, beside a council
/// that opens, and not however often it plays, beside one that never does.
#[test]
fn without_it_and_with_the_same_file_twice_the_very_hands_are_played() {
    for words in [V0, V2] {
        let usual = play(council(words, None), mixed(), 40, 3);
        assert!(usual.values().all(|x| x.played.is_some_and(|p| !p.second && p.charged[1] == 0)));
        assert!(usual.values().any(|x| x.played.is_some_and(|p| p.open && p.charged[0] > 0)));
        assert_eq!(made(&play(council(&format!("{words}&moves=on"), None), mixed(), 40, 3)), made(&usual));
        let never = play(council(words, Some((Arc::new(toy::Toy), 1e6))), mixed(), 40, 3);
        assert_eq!(made(&never), made(&usual));
        assert!(never.iter().all(|(k, x)| x.played == usual[k].played));
        // The notes too, but for what the second file says.
        let lines = |x: &Hand| (1..6).map(|id| x.after[&id].line().split(" also=").next().map(String::from)).collect::<Vec<_>>();
        assert!(never.iter().all(|(k, x)| lines(x) == lines(&usual[k])));
    }
    let plain = play(council("kinds=none&notes=off&gate=off", None), mixed(), 40, 3);
    let twice = play(council("salt=9&home=seat&credit=2&moves=off", Some((Arc::new(toy::Toy), 0.05))), mixed(), 40, 3);
    assert_eq!(made(&twice), made(&plain));
    let seconds = twice.values().filter(|x| x.played.expect("a council").second).count();
    println!("{seconds} of 120 hands from the second file");
    assert!(seconds > 10);
}

/// Hand by hand: which file plays, that it plays every move of it where no move is changed, and what each account is charged.
#[test]
fn a_hand_is_played_from_one_file_and_charged_once() {
    const SMALL: f64 = 0.05;
    let mut count = [0; 6];
    for words in ["salt=9&home=seat&credit=2&moves=off", "salt=9&home=seat&credit=2&pays=0.3&moves=off", V0, V2] {
        let (hands, moves) = (play(loose(words, SMALL), mixed(), 60, 4), !words.contains("moves=off"));
        let number_of = |word: &str| words.split('&').find_map(|x| x.strip_prefix(word)).map(|x| x.parse::<f64>().expect("a number"));
        let (whole, credit) = (number_of("pays="), number_of("credit=").expect("a credit"));
        let (rule, files): (Council, [Agent; 2]) = (loose(words, SMALL), [alone(Arc::new(toy::Toy)), alone(Arc::new(Loose))]);
        for (&(session, number), hand) in &hands {
            let nothing = HashMap::new();
            let before = if number == 0 { &nothing } else { &hands[&(session, number - 1)].after };
            let (played, all) = (hand.played.expect("a council with notes"), ours(hand));
            let us = hand.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
            let known: Known = std::array::from_fn(|seat| before.get(&hand.ids[seat]));
            // the same answer at every decision, and the one that was played
            for (s, _) in &all {
                let chairs = std::array::from_fn(|k| known[(k + s.button()) % 6]);
                assert_eq!(rule.takes_second(&turned(s), &chairs), played.second, "session {session}, hand {number}");
            }
            assert!(played.second <= !all.is_empty());
            if !moves {
                for (s, action) in &all {
                    let mut player = files[played.second as usize].player();
                    assert_eq!(player.act(&View::new(s, us, hand.seeds[us])), *action, "session {session}, hand {number}");
                }
            }
            // The bill, by the notes before the hand.
            let (open, seconds) = (rule.open_against(6, us, &known), rule.second_against(6, us, &known));
            let (mut charged, mut cost, mut change, mut sank) = ([0; 2], 0.0, 0.0, false);
            for seat in (0..6).filter(|&p| p != us) {
                let is = hand.after[&hand.ids[seat]].paid();
                change += is - known[seat].map_or(credit, Notes::paid);
                sank |= is == 0.0;
                if let Some(price) = open[seat].filter(|_| whole.is_some()) {
                    charged[0] += 1;
                    cost += price;
                } else if let Some(price) = seconds[seat] {
                    charged[1] += 1;
                    cost += price;
                }
            }
            // To the last chip where nobody was charged for something within the hand, and no account ended at 0.
            if played.charged == charged && !sank {
                assert!((played.booked - cost - change).abs() < 1e-9, "session {session}, hand {number}: booked {}, cost {cost}, change {change}", played.booked);
                count[5] += (cost > 0.0) as u32;
            }
            // more may be charged by what happened within the hand, never fewer
            assert!(played.charged[0] >= charged[0] && played.charged[0] + played.charged[1] >= charged[0] + charged[1]);
            assert!(whole.is_some() || played.charged[0] == 0);
            count[0] += played.second as u32;
            count[1] += (played.second && played.open) as u32;
            count[2] += (!played.second && played.open) as u32;
            count[3] += (!played.second && played.charged[1] > 0) as u32;
            count[4] += 1;
        }
    }
    println!("second file {}, of them open {}; open without it {}; charged for the second file and not played from it {}; of {} hands; exact bills {}", count[0], count[1], count[2], count[3], count[4], count[5]);
    assert!(count.iter().all(|&x| x > 0), "too little to say anything: {count:?}");
}

/// With `counts=now` one account pays for both files too: a hand uses the council's price or the second file's, once and not for every possible council,
/// and what either of them used counts by who can still be a council now.
#[test]
fn both_files_are_paid_from_one_account_that_counts_by_now() {
    const SMALL: f64 = 0.05;
    let words = format!("{V2}&counts=now");
    let (hands, rule) = (play(loose(&words, SMALL), mixed(), 60, 4), loose(&words, SMALL));
    let used = |notes: &Notes| notes.paid() - notes.left(1);
    let (mut both, mut cheaper) = (0, 0);
    for (&(session, number), hand) in &hands {
        let us = hand.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let before = |id: &u32| number.checked_sub(1).map(|n| &hands[&(session, n)].after[id]);
        let known: Known = std::array::from_fn(|seat| Some(&hand.ids[seat]).filter(|&&id| id != 0).and_then(before));
        let mut charged = [0; 2];
        for seat in (0..6).filter(|&p| p != us) {
            let after = &hand.after[&hand.ids[seat]];
            let price = used(after) - known[seat].map_or(0.0, used);
            let which = [0.3, SMALL].iter().position(|x| (x - price).abs() < 1e-9);
            assert!(which.is_some() || price.abs() < 1e-9, "session {session}, hand {number}: {price}");
            which.into_iter().for_each(|k| charged[k] += 1);
        }
        assert_eq!(charged, hand.played.expect("a council with notes").charged, "session {session}, hand {number}");
        // Open is whose account covers the price with all that both files used counted by as many as could be councils when the hand began.
        for (price, open) in [(0.3, rule.open_against(6, us, &known)), (SMALL, rule.second_against(6, us, &known))] {
            for seat in (0..6).filter(|&p| p != us) {
                let Some(notes) = known[seat] else { continue };
                if let Some(whole) = open[seat] {
                    let many = (whole / price).round() as usize;
                    assert!((1..=5).contains(&many) && notes.left(many) >= whole - 1e-9);
                    cheaper += (many < 5 && used(notes) > 0.0) as u32;
                }
            }
        }
        both += hand.after.values().filter(|x| (used(x) / 0.3).fract() > 1e-6).count();
    }
    println!("accounts that paid the second file {both}, open where fewer than five could be councils {cheaper}");
    assert!(both > 0 && cheaper > 0);
}

/// Against copies of our file the second one hardly ever plays: the gate has to be surer than 19 to 1.
#[test]
fn among_copies_the_strong_file_plays() {
    let hands = play(loose("salt=9&home=seat&credit=50&moves=off", 0.01), vec![alone(Arc::new(toy::Toy)); 5], 60, 8);
    let seconds = hands.values().filter(|x| x.played.expect("a council").second).count();
    println!("{seconds} of {} hands from the second file", hands.len());
    assert!(seconds * 20 <= hands.len());
}

/// Plays the second file in every hand, or in every other one.
struct Switches([Box<dyn Player>; 2], bool, usize);

impl Player for Switches {
    fn begin_hand(&mut self, _: &View<'_>) {
        self.2 = if self.1 { 1 - self.2 } else { 1 };
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0[self.2].act(view)
    }
}

/// One of ours may play its hands from the second file, or from both in turn. By our first file alone it soon looks like somebody else. With what the second file says it goes on
/// being "maybe one of us", so everybody counts it in the price. The notes come back from paper.
#[test]
fn whoever_plays_either_file_may_be_one_of_us() {
    let (hands, sessions, words) = (300, 16, "salt=9&home=seat&credit=2&moves=off");
    let (us, alone_with_the_first) = (loose(words, 0.05), council("salt=9&home=seat", None));
    let who = |turns: bool| Agent::new("switches", move || Box::new(Switches([alone(Arc::new(toy::Toy)).player(), alone(Arc::new(Loose)).player()], turns, 1)) as Box<dyn Player>);
    let told = play(loose(words, 0.05), vec![who(false), who(true), caller(), caller(), caller()], hands, sessions);
    let strange = |council: &Council, id: u32| {
        let unlike = |notes: &Notes| (0..council.library().len()).map(|kind| notes.odds(kind)).sum::<f64>() / council.library().len() as f64 >= 19.0;
        (0..sessions).filter(|&session| unlike(&council.recall(&told[&(session, hands as u64 - 1)].after[&id].line(), hands).expect("the notes"))).count() as u64
    };
    assert!(told.iter().all(|((_, number), x)| x.after.values().all(|x| us.recall(&x.line(), *number as u32 + 1).expect("the notes") == *x)));
    let all = [1, 2, 3].map(|id| (strange(&alone_with_the_first, id), strange(&us, id)));
    println!("a stranger by the first file alone, and by both, of {sessions}: the second file {:?}, both files in turn {:?}, a caller {:?}", all[0], all[1], all[2]);
    assert!(all[0].0 * 2 > sessions && all[1].0 > 0, "nothing to repair here");
    assert!(all[0].1 == 0 && all[1].1 == 0);
    assert!(all[2].0 == sessions && all[2].1 * 2 > sessions);
}

/// What an attacker reads with frozen notes is what the council does at the table, in every mode.
#[test]
fn an_attacker_reads_the_file_that_plays() {
    let mut count = [0; 2];
    for words in ["salt=9&home=seat&credit=2&moves=off", "salt=9&home=seat&credit=2&pays=0.3&agree=off&bluffs=agree"] {
        let hands = play(loose(words, 0.05), mixed(), 60, 2);
        let council = Arc::new(loose(words, 0.05));
        for (&(session, number), hand) in hands.iter().filter(|x| x.0 .1 > 0) {
            let before = &hands[&(session, number - 1)].after;
            let us = hand.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
            // counted from the chair behind ours, as if the attacker sat there
            let notes: Vec<Option<Notes>> = (0..6).map(|k| before.get(&hand.ids[(us + 1 + k) % 6]).cloned()).collect();
            let readable = Readable::new(Arc::clone(&council), Some(Frozen { place: 5, notes }));
            for (s, action) in ours(hand) {
                let public = PublicState::new(&s);
                let mut probs = ActionProbs::new();
                readable.action_probs(&public, s.hole_cards(us), &mut probs);
                assert!((probs.total() - 1.0).abs() < 1e-6);
                assert!(probs.prob(action) > 0.0, "session {session}, hand {number}: {action:?} was made, {:?} was read", probs.as_slice());
                let second = hand.played.expect("a council").second;
                if words.contains("moves=off") {
                    let mut file = ActionProbs::new();
                    council.file_of(second).chances(&public, s.hole_cards(us), &mut file);
                    // the toy's chances don't always add up to 1
                    file.as_slice().iter().for_each(|x| assert!((probs.prob(x.0) - file.prob(x.0) / file.total()).abs() < 1e-6));
                }
                count[second as usize] += 1;
            }
        }
    }
    println!("{} decisions on the strong file, {} on the second", count[0], count[1]);
    assert!(count.iter().all(|&x| x > 20));
}

#[test]
fn a_name_may_ask_for_it() {
    let of = |words: &str| Named::parse(words).map(|x| (x.second.map(|(file, pays, gate)| (file.to_str().expect("a path").to_string(), pays, gate)), x.trial.moves));
    assert_eq!(of("file?salt=1&pays=0.06"), Ok((None, true)));
    assert_eq!(of("file?salt=1&second=b.bps&second-pays=0.05"), Ok((Some(("b.bps".into(), 0.05, 0.95)), true)));
    assert_eq!(of("file?salt=1&second=b.bps&second-pays=0.05&moves=off"), Ok((Some(("b.bps".into(), 0.05, 0.95)), false)));
    assert_eq!(of("file?salt=1&second=b.bps&second-pays=0.05&second-gate=0.99"), Ok((Some(("b.bps".into(), 0.05, 0.99)), true)));
    assert!(of("file?salt=1&pays=0.05&second=b.bps&second-pays=0.05").is_ok());
    for wrong in ["file?salt=1&second=b.bps", "file?salt=1&second-pays=0.05", "file?second=b&second-pays=1", "file?salt=1&notes=off&second=b&second-pays=1", "file?salt=1&gate=off&second=b&second-pays=1", "file?salt=1&second=b&second-pays=0", "file?salt=1&second=b&second-pays=1&second-gate=0.9", "file?salt=1&second-gate=0.99", "file?salt=1&loudest=1&second=b&second-pays=1", "file?salt=1&pays=0.05&second=b&second-pays=0.06", "file?salt=1&moves=no", "file?moves=off"] {
        assert!(of(wrong).is_err(), "{wrong}");
    }
}

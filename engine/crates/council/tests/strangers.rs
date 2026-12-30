//! `stranger=FILE@FOLDER`: a third answer in the notes, "strong, but not one of us" (`docs/research/runs/council/strong_stranger/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen, Stacks};
use blueprint::ReadRules;
use council::agent::{agent, heard, Council, Named, Trial};
use council::notes::{Notes, GATE};
use council::File;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;
#[path = "common/loose.rs"]
mod loose;

impl File for toy::Toy {}
impl File for loose::Loose {}

/// The other file, made for one table: it is lost wherever the button sat down with another stack than 100 big blinds, and then it checks or calls.
struct ForOneTable;

fn at_home(stacks: &[nlhe::Chips], button: usize) -> bool {
    stacks[button] == 10_000
}

impl lbr::Strategy for ForOneTable {
    fn action_probs(&self, public: &lbr::PublicState<'_>, hand: [nlhe::Card; 2], out: &mut lbr::ActionProbs) {
        if !self.is_lost(public) {
            return loose::Loose.action_probs(public, hand, out);
        }
        out.push(if public.legal_actions().check { Action::Check } else { Action::Call }, 1.0);
    }
}

impl File for ForOneTable {
    fn is_lost(&self, public: &lbr::PublicState<'_>) -> bool {
        !at_home(public.starting_stacks(), public.button())
    }
}

const WORDS: &str = "salt=9&home=seat&pays=0.3&credit=2&agree=off&bluffs=agree&rise=0.02";
const HANDS: u32 = 60;

fn council(words: &str, strangers: Vec<Arc<dyn File>>) -> Council {
    let (trial, options) = Trial::split(words).expect("options");
    Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{options}")).expect("options").options).on_trial(trial).with_strangers(strangers)
}

fn alone(file: Arc<dyn File>) -> Agent {
    agent("alone", Arc::new(Council::new(file, Named::parse("x?kinds=none&notes=off&gate=off").expect("options").options)))
}

fn caller() -> Agent {
    Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player())
}

/// By session and hand every move made, and by session, hand and player what we know after it.
type Told = (HashMap<(u64, u64), Vec<Action>>, HashMap<(u64, u32, u32), Notes>);

/// We sit with two who call everything and three who play another file.
fn play(us: Council) -> Told {
    let told = play_at(Stacks::Equal, us);
    (told.0, told.1)
}

/// The same, everybody with the stack that `stacks` says, and by session and hand whether the button had 100 big blinds.
fn play_at(stacks: Stacks, us: Council) -> (HashMap<(u64, u64), Vec<Action>>, HashMap<(u64, u32, u32), Notes>, HashMap<(u64, u64), bool>) {
    let told: Arc<Mutex<HashMap<(u64, u32, u32), Notes>>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, hands: u32, _me: u32, notes: &HashMap<u32, Notes>| {
        write.lock().expect("no thread has died").extend(notes.iter().map(|(&id, x)| ((session, hands, id), x.clone())));
    };
    let us = heard("council", Arc::new(us), Some(Arc::new(listener)));
    let other = || alone(Arc::new(loose::Loose));
    let others = vec![caller(), other(), caller(), other(), other()];
    let config = SessionConfig { hands: HANDS, threads: 4, stacks, ..SessionConfig::new(1_317_111, 6) };
    let home: Mutex<HashMap<(u64, u64), bool>> = Mutex::default();
    let moves: Mutex<HashMap<(u64, u64), Vec<Action>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        home.lock().expect("no thread has died").insert((x.session, x.number), at_home(s.starting_stacks(), s.button()));
        moves.lock().expect("no thread has died").insert((x.session, x.number), x.hand.state.history().iter().map(|m| m.action).collect());
    };
    play_sessions(&config, &[us], &|_| others.clone(), &seen).expect("a table");
    let told = std::mem::take(&mut *told.lock().expect("no thread has died"));
    (moves.into_inner().expect("no thread has died"), told, home.into_inner().expect("no thread has died"))
}

#[test]
fn the_word_is_read_with_its_rules() {
    let read = |options: &str| Named::parse(&format!("file?{options}")).map(|x| x.strangers.iter().map(|x| (x.0.to_string(), x.1.to_string(), x.2)).collect::<Vec<_>>());
    let rules = ReadRules::parse("never-all-in+near-all-in").expect("rules");
    let one = ("a.bps".to_string(), "k".to_string(), ReadRules::default());
    assert_eq!(read("salt=1&pays=0.19&stranger=a.bps@k"), Ok(vec![one.clone()]));
    assert_eq!(read("salt=1&stranger=a.bps@k&stranger=plcp:b@c@never-all-in+near-all-in"), Ok(vec![one, ("plcp:b".to_string(), "c".to_string(), rules)]));
    assert_eq!(read("salt=1&pays=0.19"), Ok(vec![]));
    for wrong in ["stranger=a.bps@k", "salt=1&stranger=a.bps", "salt=1&stranger=@k", "salt=1&stranger=a@", "salt=1&stranger=a@k@never", "salt=1&stranger=a@k@near-all-in@x",
        "salt=1&notes=off&gate=off&stranger=a@k", "salt=1&loudest=1&stranger=a@k", "salt=1&pays=0.2&second=b&second-pays=0.1&stranger=a@k"] {
        assert!(read(wrong).is_err(), "{wrong}");
    }
}

/// Our own file once more as the stranger explains nobody better than our own file does: the very same hands are played, and the notes say the same.
#[test]
fn our_own_file_as_the_stranger_changes_nothing() {
    let (without, with) = (play(council(WORDS, vec![])), play(council(WORDS, vec![Arc::new(toy::Toy)])));
    assert_eq!(without.0, with.0);
    assert_eq!(without.1.len(), with.1.len());
    for (key, notes) in &with.1 {
        let line = notes.line();
        let (before, after) = line.split_once(" strange=").expect("what the stranger's file says");
        assert_eq!(without.1[key].line(), before.to_string() + after.split_once(' ').map_or(String::new(), |x| format!(" {}", x.1)).as_str());
        assert_eq!(line.split(' ').nth(1), after.split(' ').next(), "the same file says the same");
    }
}

/// A stranger whose file we have is never called weak, a weak one still is, and the notes come back from their line.
#[test]
fn a_strong_stranger_is_not_called_weak() {
    let with = council(WORDS, vec![Arc::new(loose::Loose)]);
    let without = council(WORDS, vec![]);
    let told = play(council(WORDS, vec![Arc::new(loose::Loose)])).1;
    let line = (GATE / (1.0 - GATE)).ln();
    let mut open = [[0, 0]; 2];
    for ((_, hands, id), notes) in &told {
        let again = with.recall(&notes.line(), *hands).expect("the notes");
        assert_eq!(&again, notes);
        let strong = [2, 4, 5].contains(id) as usize;
        open[strong][0] += (with.sureness(Some(notes)) >= line) as usize;
        let two = without.recall(&notes.line(), *hands).expect("a council without strangers leaves out what they say");
        open[strong][1] += (without.sureness(Some(&two)) >= line) as usize;
        assert!(with.sureness(Some(notes)) <= without.sureness(Some(&two)) + 1e-9);
        if *hands > 1 {
            assert!(with.recall(&two.line(), *hands).is_err(), "notes that lack what the stranger's file says");
        }
    }
    println!("called weak with the third answer and without: callers {:?}, strangers {:?}", open[0], open[1]);
    let [[weak, weak_before], [strong, strong_before]] = open;
    assert!(strong * 5 < strong_before && strong_before > 100, "strangers {strong} of {strong_before}");
    // (The stranger is a loose file, so he explains somebody who calls everything a little too.)
    assert!(weak * 2 > weak_before && weak_before > 500, "weak ones {weak} of {weak_before}");
}

/// At a table that a stranger's file wasn't made for, it is no guess: what it says of such a hand is what our own file says, and it speaks up again in the next
/// hand at its own table. So nobody hides behind a file that calls because it is lost, and nobody loses what the file knew of him.
#[test]
fn a_guess_that_is_lost_is_no_guess() {
    let drawn = || Stacks::parse("drawn:50,100", 100).expect("stacks");
    let (moves, told, home) = play_at(drawn(), council(WORDS, vec![Arc::new(ForOneTable)]));
    let (known, said, at_home) = play_at(drawn(), council(WORDS, vec![Arc::new(loose::Loose)]));
    assert_eq!(home, at_home);
    // What our file and the stranger's say of all somebody did so far.
    let sums = |notes: &Notes| {
        let line = notes.line();
        let number = |x: &str| x.split(' ').next().expect("a number").parse::<f64>().expect("a number");
        (number(line.split_once(' ').expect("more words").1), number(line.split_once(" strange=").expect("what the stranger's file says").1))
    };
    let (mut lost, mut spoke) = (0, 0);
    for (&(session, hands, id), notes) in &told {
        let (ours, theirs) = sums(notes);
        let (ours_before, theirs_before) = told.get(&(session, hands - 1, id)).map_or((0.0, 0.0), sums);
        let (one, other) = (ours - ours_before, theirs - theirs_before);
        // The hand after which this was written; the players' numbers count from 1.
        if home[&(session, hands as u64 - 1)] {
            // The same guess as somebody whose file knows every table.
            let (now, before) = (sums(&said[&(session, hands, id)]).1, said.get(&(session, hands - 1, id)).map_or(0.0, |x| sums(x).1));
            assert!((other - (now - before)).abs() < 1e-9 || moves[&(session, hands as u64 - 1)] != known[&(session, hands as u64 - 1)]);
            spoke += (one != other) as usize;
        } else {
            assert!((one - other).abs() < 1e-9, "session {session}, hand {hands}, player {id}: {one} and {other}");
            lost += 1;
        }
    }
    println!("{lost} times somebody's hand told a lost guess nothing, {spoke} times the guess said another thing than our file");
    assert!(lost > 500 && spoke > 200, "{lost} {spoke}");
}

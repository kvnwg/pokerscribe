//! `stranger=FILE@FOLDER`: a third answer in the notes, "strong, but not one of us" (`docs/research/runs/council/strong_stranger/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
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
    let told: Arc<Mutex<HashMap<(u64, u32, u32), Notes>>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, hands: u32, _me: u32, notes: &HashMap<u32, Notes>| {
        write.lock().expect("no thread has died").extend(notes.iter().map(|(&id, x)| ((session, hands, id), x.clone())));
    };
    let us = heard("council", Arc::new(us), Some(Arc::new(listener)));
    let other = || alone(Arc::new(loose::Loose));
    let others = vec![caller(), other(), caller(), other(), other()];
    let config = SessionConfig { hands: HANDS, threads: 4, ..SessionConfig::new(1_317_111, 6) };
    let moves: Mutex<HashMap<(u64, u64), Vec<Action>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        moves.lock().expect("no thread has died").insert((x.session, x.number), x.hand.state.history().iter().map(|m| m.action).collect());
    };
    play_sessions(&config, &[us], &|_| others.clone(), &seen).expect("a table");
    let told = std::mem::take(&mut *told.lock().expect("no thread has died"));
    (moves.into_inner().expect("no thread has died"), told)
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

/// Only the first pages of a stranger's file, as `blueprint small cut` leaves them. Whoever asks for more has made a mistake.
struct FirstPages(usize);

impl lbr::Strategy for FirstPages {
    fn action_probs(&self, public: &lbr::PublicState<'_>, hole: [nlhe::Card; 2], out: &mut lbr::ActionProbs) {
        assert!(public.street().index() < self.0, "asked about a page that isn't here");
        loose::Loose.action_probs(public, hole, out)
    }
}

impl File for FirstPages {
    fn until(&self) -> usize {
        self.0
    }
}

/// The council reads on in our own file where such a file ends: the same moves and notes as with the whole file cut there.
#[test]
fn a_file_with_only_its_first_pages_is_read_on_in_ours() {
    let whole = play(council(WORDS, vec![Arc::new(loose::Loose)]));
    for until in 1..4 {
        let ours: Arc<dyn File> = Arc::new(toy::Toy);
        let split = council::split::Split::new(Arc::new(loose::Loose), ours, until);
        let (cut, pages) = (play(council(WORDS, vec![Arc::new(split)])), play(council(WORDS, vec![Arc::new(FirstPages(until))])));
        assert!(cut == pages, "cut before street {until}");
        assert!(pages.1 != whole.1, "it is as if nothing were missing");
    }
}

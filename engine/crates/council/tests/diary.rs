//! What a council believed when it left the file's move (`council::diary`).

use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named, Trial};
use council::diary::{self, Entry};
use council::File;
use nlhe::{Action, Config, EvalRanker, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

fn council(words: &str) -> Agent {
    let (trial, rest) = Trial::split(words).expect("a trial");
    let options = Named::parse(&format!("file?{rest}")).expect("a name").options;
    agent("council", Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial)))
}

#[test]
fn it_holds_what_was_believed_and_changes_no_move() {
    let words = "salt=1&home=seat&gate=off&hedge=0&agree=off";
    let arms = [council(words), council(&format!("{words}&diary=2"))];
    let bots = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
    let table = |_| bots.iter().map(|name| arena::simbots::agent(name).expect("a bot")).collect();
    let all: Mutex<Vec<Entry>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let entries = diary::take();
        assert!(x.arm == 1 || entries.is_empty(), "only who keeps a diary writes one");
        let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere") as u8;
        let mut made = x.hand.state.history().iter().filter(|m| m.seat == us).map(|m| m.action);
        for e in &entries {
            assert!(made.any(|a| a == e.moves[0]), "in the order they were made");
        }
        all.lock().unwrap().extend(entries);
    };
    let rows = play_sessions(&SessionConfig { hands: 12, threads: 4, ..SessionConfig::new(1_317_111, 6) }, &arms, &table, &seen).expect("a table");
    assert!(rows.iter().all(|r| r.bb_per_100[0] == r.bb_per_100[1] && r.illegal == [0; 2]), "{rows:?}");
    let all = all.into_inner().unwrap();
    assert!(all.len() > 20, "{}", all.len());
    // It leaves the file's move only for a gain of more than one standard error, on the very deals of `then`. Other deals often say something else.
    let sure = |x: &diary::Reckoned| x.gain - x.error > 0.0;
    assert!(all.iter().all(|e| e.moves[0] != e.moves[1] && sure(&e.then)), "{all:?}");
    assert!(all.iter().any(|e| !sure(&e.anew)) && all.iter().all(|e| e.then != e.anew));
    for x in all.iter().flat_map(|e| [&e.then, &e.anew]) {
        assert!((x.worth[0] - x.worth[1] - x.gain).abs() < 1e-6 && x.at_once.iter().all(|p| (0.0..=1.0).contains(p)), "{x:?}");
        let kinds: Vec<f64> = x.by_kind.iter().filter(|k| k[1] > 0.0).map(|k| k[0]).collect();
        assert!(kinds.len() < 4 || (kinds.iter().sum::<f64>() / kinds.len() as f64 - x.gain).abs() < 1e-6, "the average of the kinds: {x:?}");
    }
    for e in all.iter().filter(|e| e.moves[0] == Action::Fold) {
        assert!(e.then.at_once[0] == 0.0 && e.then.worth[0] <= 0.0, "a fold never wins the pot");
    }
}

#[test]
fn the_pot_at_once_is_what_we_get_if_everybody_folds() {
    let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 1_317_111);
    s.apply(Action::RaiseTo(300)).unwrap();
    s.apply(Action::Call).unwrap();
    let us = s.current_player().unwrap();
    let pot = diary::at_once(&s, us);
    s.apply(Action::RaiseTo(10_000)).unwrap();
    while s.current_player().is_some() {
        s.apply(Action::Fold).unwrap();
    }
    assert_eq!(s.payouts(&EvalRanker).unwrap()[us] as i64, pot as i64);
}

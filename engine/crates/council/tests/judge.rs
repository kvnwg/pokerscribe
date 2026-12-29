//! A learned judge (`judge=FILE`, `council::judge`): off unless asked for, and it hears what the file of numbers says it hears.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named, Trial};
use council::judge::Judge;
use council::ledger::{self, Page};
use council::File;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const NAMES: [&str; 27] = [
    "mean", "least", "error", "copies", "odd", "odd hands", "fitting", "fitting hands", "before the flop", "river", "several", "bluff: mean", "bluff: pot",
    "bluff with a draw: mean", "bluff with a draw: pot", "raise: mean", "raise: pot", "fold: mean", "fold: pot", "call: mean", "call: pot", "quiet: mean",
    "quiet: pot", "bigger: mean", "bigger: pot", "smaller: mean", "smaller: pot",
];

/// A judge's file with these numbers and 0 for all the others.
fn text(numbers: &[(&str, f64)]) -> String {
    assert!(numbers.iter().all(|x| x.0 == "margin" || NAMES.contains(&x.0)));
    let of = |name: &str| numbers.iter().find(|x| x.0 == name).map_or(0.0, |x| x.1);
    NAMES.iter().chain(&["margin"]).map(|name| format!("{name}: {}\n", of(name))).collect()
}

/// The words that ask for this judge.
fn judge(name: &str, numbers: &[(&str, f64)]) -> String {
    let path = std::env::temp_dir().join(format!("judge-{}-{name}.txt", std::process::id()));
    std::fs::write(&path, text(numbers)).expect("a place for files");
    format!("judge={}", path.display())
}

fn council(words: &str) -> Agent {
    let (trial, rest) = Trial::split(words).expect("a trial");
    let options = Named::parse(&format!("file?{rest}")).expect("a name").options;
    agent("council", Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial)))
}

/// All hands of the arms by `words`, and the pages of those that keep a log.
fn play(words: &[String], sessions: u64, hands: u32) -> (Vec<HashMap<(u64, u64), Vec<Action>>>, Vec<Vec<Page>>) {
    let arms: Vec<Agent> = words.iter().map(|x| council(x)).collect();
    let bots = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
    let table = |_| bots.iter().map(|name| arena::simbots::agent(name).expect("a bot")).collect();
    let moves: Mutex<Vec<HashMap<(u64, u64), Vec<Action>>>> = Mutex::new(vec![HashMap::new(); arms.len()]);
    let pages: Mutex<Vec<Vec<Page>>> = Mutex::new(vec![vec![]; arms.len()]);
    let seen = |x: SessionSeen<'_>| {
        moves.lock().unwrap()[x.arm].insert((x.session, x.number), x.hand.state.history().iter().map(|m| m.action).collect());
        pages.lock().unwrap()[x.arm].extend(ledger::take());
    };
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_317_111, sessions) };
    play_sessions(&config, &arms, &table, &seen).expect("a table");
    (moves.into_inner().unwrap(), pages.into_inner().unwrap())
}

#[test]
fn a_judge_that_repeats_the_average_plays_as_the_average_does() {
    let same = judge("average", &[("mean", 1.0), ("error", -1.0)]);
    let own = "salt=1&home=seat&gate=off";
    let today = "salt=1&home=seat&pays=0.06&credit=7.5";
    let words = [
        format!("{own}&agree=off"),
        format!("{own}&{same}"),
        format!("{today}&bold=0.1:1:average"),
        format!("{today}&bold=0.1:1:judge&{same}"),
        own.to_string(),
        today.to_string(),
    ];
    let (moves, _) = play(&words, 4, 20);
    assert!(moves[0] == moves[1], "in every open hand");
    assert!(moves[2] == moves[3], "in the braver hands only");
    assert!(moves[0] != moves[4] && moves[2] != moves[5], "or the test would show nothing");
}

#[test]
fn a_judge_tells_the_kinds_of_move_apart() {
    let sorts = ["fold", "call", "quiet", "bigger", "smaller", "raise", "bluff", "bluff with a draw"];
    let words: Vec<String> =
        sorts.iter().map(|x| format!("salt=1&home=seat&gate=off&log=on&{}", judge(&x.replace(' ', "-"), &[(&format!("{x}: pot"), 20.0)]))).collect();
    let (_, pages) = play(&words, 3, 12);
    let raise = |a: Action| if let Action::RaiseTo(to) = a { to } else { 0 };
    for (sort, pages) in sorts.iter().zip(&pages) {
        let mut changed = 0;
        for x in pages.iter().filter(|x| x.chosen != x.home) {
            let right = match *sort {
                "fold" => x.chosen == Action::Fold,
                "call" => (x.home, x.chosen) == (Action::Fold, Action::Call),
                "quiet" => raise(x.home) > 0 && matches!(x.chosen, Action::Check | Action::Call),
                "bigger" => raise(x.home) > 0 && raise(x.chosen) > raise(x.home),
                "smaller" => raise(x.chosen) > 0 && raise(x.chosen) < raise(x.home),
                _ => raise(x.home) == 0 && raise(x.chosen) > 0,
            };
            assert!(right, "{sort}: {:?} instead of {:?}", x.chosen, x.home);
            changed += 1;
        }
        assert!(changed > 0 || sort.contains("draw"), "{sort}: nothing to see");
    }
}

#[test]
fn a_judge_is_asked_for_and_its_file_is_whole() {
    assert_eq!(Trial::split("salt=1").expect("a council").0.judge, None);
    let good = text(&[("mean", 0.5), ("raise: pot", 0.01), ("margin", 0.1)]);
    let judge = Judge::of_text(&format!("# a remark\n\n{good}")).expect("a judge");
    assert_eq!(judge.margin, 0.1);
    for wrong in [good.replace("least: 0\n", ""), format!("{good}mean: 1\n"), format!("{good}moon: 1\n"), good.replace("0.5", "half"), good.replace("0.5", "NaN"), "mean".into()] {
        assert!(Judge::of_text(&wrong).is_err(), "{wrong}");
    }
    let refused = |words: &str| Named::parse(&format!("file?salt=1&{words}")).is_err();
    assert!(refused("pays=0.06&credit=7.5&bold=0.19:1:judge"), "which judge?");
    assert!(refused("judge=/there/is/none"));
}

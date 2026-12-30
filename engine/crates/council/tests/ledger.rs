//! Every candidate move at every open decision (`council::ledger`): it changes no move, and what it holds is what the council decided by.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named, Trial};
use council::ledger::{self, Page};
use council::File;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const HEDGE: f64 = 0.3;

fn council(words: &str) -> Agent {
    let (trial, rest) = Trial::split(words).expect("a trial");
    let options = Named::parse(&format!("file?{rest}")).expect("a name").options;
    agent("council", Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial)))
}

/// All hands of the arms by `words`, and the pages each arm wrote.
fn play(words: &[&str], hands: u32) -> (Vec<HashMap<(u64, u64), Vec<Action>>>, Vec<Vec<Page>>) {
    let arms: Vec<Agent> = words.iter().map(|x| council(x)).collect();
    let bots = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
    let table = |_| bots.iter().map(|name| arena::simbots::agent(name).expect("a bot")).collect();
    let moves: Mutex<Vec<HashMap<(u64, u64), Vec<Action>>>> = Mutex::new(vec![HashMap::new(); arms.len()]);
    let pages: Mutex<Vec<Vec<Page>>> = Mutex::new(vec![vec![]; arms.len()]);
    let seen = |x: SessionSeen<'_>| {
        let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere") as u8;
        let history = x.hand.state.history();
        let told = ledger::take();
        for page in &told {
            assert_eq!((history[page.at].seat, history[page.at].action), (us, page.chosen), "a page is about the move that was made there");
        }
        moves.lock().unwrap()[x.arm].insert((x.session, x.number), history.iter().map(|m| m.action).collect());
        pages.lock().unwrap()[x.arm].extend(told);
    };
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_317_111, 6) };
    play_sessions(&config, &arms, &table, &seen).expect("a table");
    (moves.into_inner().unwrap(), pages.into_inner().unwrap())
}

/// The council's move by its own rule, from the page alone.
fn by_the_page(page: &Page, all_agree: bool) -> Action {
    let mut best = (0.0, page.home);
    for x in &page.lines {
        let n = x.kinds.len() as f64;
        let average = |look: usize| {
            let (sum, squares) = x.kinds.iter().fold((0.0, 0.0), |(sum, squares), k| (sum + k[look].0, squares + k[look].1.powi(2)));
            (sum / n, squares.sqrt() / n)
        };
        let least = if all_agree {
            if x.kinds.iter().any(|k| k[0].0 + 1.5 * k[0].1 <= 0.0) {
                continue;
            }
            x.kinds.iter().map(|k| k[1].0 - k[1].1).fold(f64::MAX, f64::min)
        } else {
            let (first, last) = (average(0), average(1));
            if first.0 + 1.5 * first.1 <= 0.0 {
                continue;
            }
            last.0 - last.1
        };
        let worth = (1.0 - HEDGE) * least + HEDGE * x.copies;
        if least > 0.0 && worth > best.0 + 1e-9 {
            best = (worth, x.action);
        }
    }
    best.1
}

#[test]
fn a_log_changes_no_move_and_holds_what_the_council_decided_by() {
    let plain = ["salt=1&home=seat&gate=off", "salt=1&home=seat&gate=off&agree=off", "salt=1&home=seat&pays=0.06&credit=7.5&bold=0.19:1:average",
        "salt=1&home=seat&gate=off&agree=off&pull=1:1:0.03&fitted=6"];
    let logged = plain.map(|x| format!("{x}&log=on"));
    let words: Vec<&str> = plain.into_iter().chain(logged.iter().map(String::as_str)).collect();
    let (moves, pages) = play(&words, 14);
    for k in 0..plain.len() {
        assert_eq!(moves[k], moves[k + plain.len()], "{}: the log changed a move", plain[k]);
        assert!(pages[k].is_empty(), "only who keeps a log writes one");
    }
    let (agree, average, bold, fitted) = (&pages[4], &pages[5], &pages[6], &pages[7]);
    for (pages, all_agree) in [(agree, true), (average, false), (fitted, false)] {
        assert!(pages.len() > 60, "{}", pages.len());
        pages.iter().for_each(|page| assert_eq!(by_the_page(page, all_agree), page.chosen, "{page:?}"));
        assert!(pages.iter().filter(|x| x.home != x.chosen).count() > 3, "it plays other moves than the file");
    }
    // A braver hand is judged in its own way, and the page says which.
    bold.iter().for_each(|page| assert_eq!(by_the_page(page, page.bold.is_none()), page.chosen, "{page:?}"));
    for page in agree.iter().chain(average).chain(bold).chain(fitted) {
        assert!(!page.players.is_empty() && page.lines.iter().all(|x| x.action != page.home && x.kinds.len() == 4 && (0.0..=1.0).contains(&x.file)));
        for x in &page.players {
            assert!(x.told.len() == 4 && x.surprises.len() == 4);
            assert!((x.hands == 0) == x.surprises.iter().all(|k| k.moves.count == 0.0), "everybody acts in every hand of a session: {x:?}");
        }
    }
}

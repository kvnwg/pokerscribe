//! Whoever loses a showdown may throw the cards away unseen, as at most real tables. The notes then know what the player did and not with what. Until 30 December 2026 a council
//! that fits its models to each player (`pull=`) stopped there.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{agent, heard, Council, Named, Trial};
use council::notes::Notes;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

/// A council at a table where nobody but the winner turns cards up (`mucks`), or everybody does.
struct Seat {
    council: Box<dyn Player>,
    mucks: bool,
}

impl Player for Seat {
    fn begin_session(&mut self, session: u64) {
        self.council.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.council.begin_hand(view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.council.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.council.end_hand(&if self.mucks { view.with_mucked(0b11_1111) } else { *view });
    }
}

const RULE: &str = "toy?salt=9&home=seat&pays=0.19&credit=60&counts=now&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03";

/// What the council at the table wrote of the others in 40 hands, as lines.
fn notes(mucks: bool) -> Vec<String> {
    let (trial, options) = Trial::split(RULE).expect("options");
    let council = Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial));
    let lines: Arc<Mutex<Vec<String>>> = Arc::default();
    let write = Arc::clone(&lines);
    let listener = move |_: u64, hands: u32, _: u32, notes: &HashMap<u32, Notes>| {
        if hands == 40 {
            let mut of: Vec<_> = notes.iter().map(|(id, x)| (*id, x.line())).collect();
            of.sort();
            write.lock().expect("no thread has died").extend(of.into_iter().map(|x| x.1));
        }
    };
    let ours = heard("council", council, Some(Arc::new(listener)));
    let seat = Agent::new("council", move || Box::new(Seat { council: ours.player(), mucks }));
    let none = Named::parse("toy?kinds=none&notes=off&gate=off").expect("options").options;
    let file = agent("file", Arc::new(Council::new(Arc::new(toy::Toy), none)));
    let config = SessionConfig { hands: 40, threads: 2, ..SessionConfig::new(1_317_111, 1) };
    play_sessions(&config, &[seat], &|_| vec![file.clone(); 5], &|_| ()).expect("a table");
    let lines = lines.lock().expect("no thread has died").clone();
    lines
}

#[test]
fn cards_that_nobody_shows_dont_stop_a_council_that_fits_its_models() {
    let (all_up, thrown_away) = (notes(false), notes(true));
    assert_eq!(all_up.len(), thrown_away.len());
    assert!(!all_up.is_empty() && all_up != thrown_away, "a shown hand says more than a hidden one");
    assert_eq!(notes(true), thrown_away, "the same evening again");
}

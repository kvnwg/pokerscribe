//! Is the council that somebody rebuilds from notes on paper the very council that sits at the table? Plays sessions, writes down what every council
//! knew after some hands, reads the lines back, and compares every move of the next hand. For the tests, and for `examples/paper.rs` on a real file.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen, View};
use council::agent::{heard, Council, Known};
use council::fixed::{turned, Asked, Clock, Followed};
use council::notes::Notes;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Config, State};

/// What came out, over all councils' moves in the hands that were compared.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Compared {
    pub moves: usize,
    /// Another move than at the table, by the notes on paper or by the strategy that an attacker reads (`council::strategy`). **Has to be 0.**
    pub other: usize,
    /// The same if the paper held only the numbers that every council has: neither the hands counted nor the fitted models, nor what
    /// a player has been through.
    pub other_without: usize,
    /// The same for a council that knows nobody.
    pub other_nobody: usize,
}

/// The lines without what a trial adds, as notes: what was on paper before 25 December 2026.
fn without(line: &str, council: &Council) -> Notes {
    let line = [" fitted=", " past=", " surprised="].iter().fold(line, |x, added| x.split(added).next().expect("a line"));
    Notes::of_line(line, council.library()).expect("notes")
}

/// Five of `council` with `weak`, on 10,000 chips and blinds of 50 and 100. `after`: compared is the hand after so many.
pub fn compare(council: &Arc<Council>, weak: Agent, config: &SessionConfig, after: &[u32]) -> Compared {
    let lines: Arc<Mutex<HashMap<(u64, u32), String>>> = Arc::default();
    let write = Arc::clone(&lines);
    let wanted = after.to_vec();
    let listener = move |session: u64, hands: u32, me: u32, notes: &HashMap<u32, Notes>| {
        if wanted.contains(&hands) {
            let all = notes.iter().map(|(&about, notes)| Frozen::line(session, hands, me, about, notes));
            write.lock().expect("no thread has died").entry((session, hands)).or_default().extend(all);
        }
    };
    let councils = heard("council", Arc::clone(council), Some(Arc::new(listener)));
    let sum: Mutex<Compared> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let hands = x.number as u32;
        if !after.contains(&hands) {
            return;
        }
        let text = lines.lock().expect("no thread has died").remove(&(x.session, hands)).expect("the councils' notes");
        let paper: Vec<Frozen> = (1..6).map(|place| Frozen::of_lines(&text, x.session, hands, place, council).expect("notes")).collect();
        let bare = |place: usize| {
            let mut notes = vec![None; 6];
            let from = format!("{} {hands} {place} ", x.session);
            for (about, line) in text.lines().filter_map(|x| x.strip_prefix(&from)?.split_once(' ')) {
                notes[about.parse::<usize>().expect("a number")] = Some(without(line, council));
            }
            Frozen { place, notes }
        };
        let bare: Vec<Frozen> = (1..6).map(bare).collect();
        let end = &x.hand.state;
        let table = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), end.ante(), end.button()).expect("a table");
        let mut at = State::new(&table, *end.deal()).expect("the same cards");
        let mut here = Compared::default();
        for m in end.history() {
            let seat = m.seat as usize;
            if let Some(place) = (x.ids[seat] as usize).checked_sub(1) {
                let home = council.home(&View::new(&at, seat, x.seeds[seat]), &at, &mut ActionProbs::new());
                // The council's move, where the file makes `home` and the players of the table are known from `notes`.
                let from = |notes: Option<&Frozen>| {
                    let (n, s) = (at.num_players(), turned(&at));
                    let who = |k: usize| x.ids[(k + at.button()) % n] as usize;
                    let known: Known = std::array::from_fn(|k| notes?.notes[who(k)].as_ref());
                    let mut followed = Followed::default();
                    council.follow(&mut followed, &s, &known);
                    let asked = [Asked { hand: at.hole_cards(seat), homes: vec![home] }];
                    council.answer(&s, &asked, &mut followed, &known, &Clock::default())[0][0]
                };
                let mut read = ActionProbs::new();
                Readable::new(Arc::clone(council), Some(paper[place].clone())).action_probs(&PublicState::new(&at), at.hole_cards(seat), &mut read);
                here.moves += 1;
                here.other += (from(Some(&paper[place])) != m.action || read.prob(m.action) <= 0.0) as usize;
                here.other_without += (from(Some(&bare[place])) != m.action) as usize;
                here.other_nobody += (from(None) != m.action) as usize;
            }
            at.apply(m.action).expect("a legal move");
        }
        let mut sum = sum.lock().expect("no thread has died");
        sum.moves += here.moves;
        sum.other += here.other;
        sum.other_without += here.other_without;
        sum.other_nobody += here.other_nobody;
    };
    play_sessions(config, &[weak], &|_| vec![councils.clone(); 5], &seen).expect("a table");
    let sum = *sum.lock().expect("no thread has died");
    sum
}

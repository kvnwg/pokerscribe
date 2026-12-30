//! What a council's accounts hang on, hand by hand, whatever its price may be (`room --books`): who has given how much, how many councils may share it, of
//! whom it is sure. With it any price can be tried on a log that was written without one (`docs/research/runs/council/worth_price/paper.py`).
//!
//! The arm needs `pays=` and a big `credit=`, so that every account covers every hand. A line `H,arm,session,hand` for each hand, with `;id,many,odds,account` for each
//! of the others as they were **when the hand began**: `many` councils may share the account, 0 if the council isn't sure of the player. Then a line
//! `A,street,pot,bet,ours,ids` for each of our decisions, in big blinds, with the numbers of those still in one behind the other.
//!
//! With a clean purse (`clean=`, or `upper=` or `fits=` alone) each of the others has `,clean,doors,gave,after` more: what was in it before the hand; four digits, whether the told door alone and the other door were
//! open to the player when the hand started and then at one of our decisions; and what the player gave in the hand, with all moves and with those after our fold. An endless purse
//! (`clean=900:0.19`) so says what any other would have covered (`docs/research/runs/council/alone/told_cheat/clean/ours.py`).
//!
//! With `log=on` or `fits=` the last field is how far each of them is from the weak kind that fits best, in bits ([`Notes::least_surprise`]).

use std::cell::RefCell;
use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{Agent, SessionSeen};
use council::agent::{heard, Council, Known, Listener};
use council::notes::Notes;
use council::second::Played;
use nlhe::{Config, State};

/// What the council of an arm had written down after the last hand and after the one before it, and what it is.
type Written = (Option<Arc<Council>>, [HashMap<u32, Notes>; 2]);

thread_local! {
    static NOTES: RefCell<HashMap<usize, Written>> = RefCell::new(HashMap::new());
}

/// The council, and somebody who hears what it writes down.
pub fn kept(name: &str, council: &Arc<Council>, arm: usize) -> Agent {
    let its = Arc::clone(council);
    let hear: Listener = Arc::new(move |_: u64, _: u32, _: u32, notes: &HashMap<u32, Notes>| {
        NOTES.with_borrow_mut(|all| {
            let (council, notes_of) = all.entry(arm).or_default();
            council.get_or_insert_with(|| Arc::clone(&its));
            notes_of[1] = notes.clone();
        })
    });
    heard(name, Arc::clone(council), Some(hear))
}

pub struct Books(Mutex<std::io::BufWriter<std::fs::File>>, Vec<(f64, bool)>);

impl Books {
    pub fn new(path: &str, names: &[String]) -> Books {
        let price = |name: &String| (name.split('&').find_map(|x| x.strip_prefix("pays=")).and_then(|x| x.parse().ok()).expect("--books: an arm with pays= and a big credit="), ["&clean=", "&upper=", "&fits="].iter().any(|x| name.contains(x)));
        Books(Mutex::new(std::io::BufWriter::new(std::fs::File::create(path).expect("--books"))), names.iter().map(price).collect())
    }

    pub fn write(&self, x: &SessionSeen<'_>, us: usize, played: &Played) {
        let end = &x.hand.state;
        let bb = end.big_blind() as f64;
        let mut text = format!("H,{},{},{}", x.arm, x.session, x.number);
        NOTES.with_borrow_mut(|all| {
            let (council, [before, after]) = all.get_mut(&x.arm).expect("the council's notes");
            if x.number == 0 {
                before.clear();
            }
            let notes = std::mem::replace(before, after.clone());
            let known: Known = std::array::from_fn(|seat| notes.get(&x.ids[seat]));
            let open = council.as_ref().expect("a council").open_against(6, us, &known);
            for seat in (0..6).filter(|&p| p != us) {
                let many = open[seat].map_or(0.0, |price| price / self.1[x.arm - 1].0);
                let odds = known[seat].map_or(0.0, |x| x.unlike_us(x.foretold().iter().map(|_| 0.0)));
                text += &format!(";{},{many:.0},{odds:.3},{:.4}", x.ids[seat], known[seat].map_or(f64::NAN, Notes::paid));
                if self.1[x.arm - 1].1 {
                    let its = played.purses[seat];
                    let [a, b, c, d] = [its.started[0], its.started[1], its.found[0], its.found[1]].map(|x| x as u8);
                    text += &format!(",{:.4},{a}{b}{c}{d},{:.4},{:.4}", known[seat].map_or(f64::NAN, Notes::clean), its.gave[0], its.gave[1]);
                }
                if let Some(bits) = known[seat].and_then(Notes::least_surprise) {
                    text += &format!(",{bits:.2}");
                }
            }
        });
        let game = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), 0, end.button()).expect("a table");
        let mut at = State::new(&game, *end.deal()).expect("the same cards");
        for m in end.history() {
            if m.seat as usize == us {
                let live: String = (0..6).filter(|&p| p != us && !at.is_folded(p)).map(|p| x.ids[p].to_string()).collect();
                let [pot, bet, ours] = [at.pot(), at.max_bet(), at.bets()[us]].map(|x| x as f64 / bb);
                text += &format!("\nA,{},{pot},{bet},{ours},{live}", at.street().index());
            }
            at.apply(m.action).expect("a legal move");
        }
        text.push('\n');
        self.0.lock().expect("no thread has died").write_all(text.as_bytes()).expect("written");
    }
}

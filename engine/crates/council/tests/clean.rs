//! `clean=CREDIT:PRICE[:debts]`: the door of a council that is told that it sits alone has a purse of its own, which a cheat can't fill by striking, and beside it the other door
//! keeps its account as if there were no told door (`docs/research/runs/council/alone/told_cheat/clean/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use council::account::{compare, paid, paid_apart, DEALS, WOULD};
use council::agent::{agent, Adviser, Clean, Council, Known, Named, Trial};
use council::cards::Starts;
use council::dice::mix;
use council::fixed::{spot, turned};
use council::notes::Notes;
use council::reading::Reading;
use council::second;
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const RULE: &str = "toy?salt=9&home=seat&pays=0.19&credit=60&counts=now&copies=2&lent=1";
/// Today's best council in this small game, and the told one with its door.
const BEST: &str = "&rise=0.02";
const TOLD: &str = "&rise=0.04&shared=off&door=0.02";

fn council(more: &str) -> Arc<Council> {
    let (trial, options) = Trial::split(&format!("{RULE}{more}")).expect("options");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options).on_trial(trial))
}

fn file() -> Agent {
    let (_, options) = Trial::split("toy?kinds=none&notes=off&gate=off").expect("options");
    agent("file", Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&options).expect("options").options)))
}

fn caller() -> Agent {
    Agent::new("caller", || arena::bots::builtin("call").expect("a bot").player())
}

/// Notes that are surely over every line, with `clean` in the purse and an account that is used up.
fn sure(council: &Council, hands: u32, clean: f64) -> Notes {
    let mut words: Vec<String> = Notes::new(council.library()).line().split(' ').map(String::from).collect();
    words[1] = "-60.0".into();
    let mut notes = council.recall(&format!("{} clean={clean:?}", words.join(" ")), hands).expect("notes");
    notes.settle_apart(60.0, 0.0, 1.0, false);
    notes
}

#[test]
fn the_word_is_read_with_its_rules() {
    let clean = |more: &str| Named::parse(&format!("{RULE}&rise=0.04{more}")).map(|x| x.trial.clean);
    let purse = |credit, price, debts| Ok(Some(Clean { credit, price, debts }));
    assert_eq!(clean("&shared=off&door=0.02"), Ok(None));
    assert_eq!(clean("&shared=off&door=0.02&clean=20:0.19"), purse(20.0, 0.19, false));
    assert_eq!(clean("&clean=0:0.3:debts&shared=off&door=0"), purse(0.0, 0.3, true));
    for wrong in ["20", "20:0", ":0.19", "20:0.19:", "20:0.19:debt", "20:0.19:debts:1", "-1:0.19", "901:0.19", "20:nan", "20:11", "on"] {
        assert!(clean(&format!("&shared=off&door=0.02&clean={wrong}")).is_err(), "{wrong}");
    }
    for alone in ["&clean=20:0.19", "&shared=off&clean=20:0.19", "&shared=off&door=0.02&counts=then&clean=20:0.19"] {
        assert!(clean(alone).is_err(), "{alone}");
    }
}

/// The purse stands in the line of the notes, only if there is something in it, and comes back from there. Without the word nobody has one.
#[test]
fn the_purse_is_kept_with_the_notes() {
    let told = council(&format!("{TOLD}&clean=20:0.19"));
    let mut notes = sure(&told, 50, 0.0);
    let without = notes.line();
    assert!(!without.contains("clean"));
    for (cost, gave, debts, left) in [(0.0, 5.0, false, 5.0), (0.19, 0.0, false, 4.81), (0.19, 1.0, false, 5.62), (0.19, -9.0, false, 0.0), (0.0, -2.0, true, -2.0), (0.19, 0.0, true, -2.19)] {
        notes.settle_clean(cost, gave, debts);
        assert!((notes.clean() - left).abs() < 1e-12, "{} and {left}", notes.clean());
        assert_eq!(told.recall(&notes.line(), 50).expect("a line"), notes);
    }
    assert!(Notes::of_line(&format!("{without} clean=x"), told.library()).is_err());
}

/// What a move books by hand, once for all and once for those after our fold, against the plain rule written out again.
#[test]
fn only_what_comes_after_our_fold_counts_apart() {
    let ours = council(BEST);
    // shown hands in which we never folded, folded first, and folded in between; and those of the first and the last kind that book something
    let count: Mutex<[u32; 5]> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        for seat in (0..6).filter(|&p| s.active_mask().count_ones() >= 2 && !s.is_folded(p)) {
            let table = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a table");
            let (mut at, mut reading, mut moves) = (State::new(&table, *s.deal()).expect("the same cards"), Reading::default(), vec![]);
            for (k, m) in s.history().iter().enumerate() {
                if m.seat as usize == seat {
                    let seed = mix(mix(9 ^ 0x9A1D, spot(&turned(&at))), Starts::get().at(s.hole_cards(seat)) as u64);
                    let x = compare(&at, m.action, &mut reading, ours.file(), seed, DEALS);
                    moves.push((k, x.gift(WOULD).0 - x.gain(WOULD)));
                }
                at.apply(m.action).expect("a legal move");
            }
            for us in (0..6).filter(|&p| p != seat) {
                let [all, after] = paid_apart(s, seat, us, ours.file(), 9);
                assert_eq!(all, paid(s, seat, ours.file(), 9));
                let folded = s.history().iter().position(|m| m.seat as usize == us && m.action == Action::Fold);
                let by_hand = moves.iter().filter(|x| folded.is_some_and(|k| x.0 > k)).map(|x| x.1).sum::<f64>() / s.big_blind() as f64;
                assert!((after - by_hand).abs() < 1e-12, "{after} and {by_hand}");
                let mut count = count.lock().expect("no thread has died");
                match folded {
                    None => {
                        assert_eq!(after, 0.0);
                        count[0] += 1;
                        count[3] += (all != 0.0) as u32;
                    }
                    Some(k) if moves.iter().all(|x| x.0 > k) => {
                        assert_eq!(after, all);
                        count[1] += 1;
                    }
                    Some(_) => {
                        count[2] += 1;
                        count[4] += (after != all) as u32;
                    }
                }
            }
        }
    };
    let config = SessionConfig { hands: 40, threads: 4, ..SessionConfig::new(1_317_111, 4) };
    play_sessions(&config, &[caller()], &|_| vec![file(), caller(), file(), caller(), file()], &seen).expect("a table");
    let count = count.into_inner().expect("no thread has died");
    assert!(count.iter().all(|&x| x > 5), "{count:?}");
}

/// With notes that stay sure of a player who gives nothing, the told door is open for as many hands as the credit pays for, and no longer.
#[test]
fn without_a_clean_gift_it_is_open_for_the_credit_only() {
    for (credit, price, hands) in [(20.0, 0.19, 105), (5.0, 0.12, 41), (30.0, 0.15, 200), (0.0, 0.19, 0)] {
        let told = council(&format!("{TOLD}&clean={credit}:{price}"));
        let mut notes: Vec<Notes> = (0..6).map(|_| sure(&told, 0, credit)).collect();
        let mut open = 0;
        for _ in 0..300 {
            let known: Known = std::array::from_fn(|p| notes.get(p).filter(|_| p != 0));
            let stands = told.stands(6, 0, &known, 3);
            let costs = told.open_against(6, 0, &known);
            assert_eq!(costs[3].is_some(), stands[0] >= 0.0 && stands[1] >= stands[2]);
            assert_eq!(costs[3], costs[5]);
            let Some(cost) = costs[3] else { break };
            assert_eq!(cost, price);
            open += 1;
            notes.iter_mut().for_each(|x| x.settle_clean(cost, 0.0, false));
        }
        assert!((open as i32 - hands).abs() <= 1 && open as f64 * price <= credit + 1e-9, "{credit}:{price}: open in {open} hands");
    }
}

/// Today's best council plays. The told one sits behind the same chair, sees the same, and says what it would do. If `later` names a number, whoever has it
/// is somebody new from the 30th hand on for the told one.
struct Beside {
    best: Adviser,
    told: Adviser,
    later: Option<u32>,
    /// `later=N`: after so many hands of theirs whoever is new gets the credit.
    after: Option<u32>,
    hands: u32,
    out: Arc<Mutex<Seen>>,
}

#[derive(Default)]
struct Seen {
    /// Decisions at which neither was open, only the told one, both; and never: only the best one.
    open: [u32; 4],
    /// What books something for the usual account and nothing for the clean purse: a move before our fold in a hand in which the council was open at one of our decisions,
    /// and one after our fold. And hands in which something counted.
    strikes: u32,
    after: u32,
    given: u32,
    charged: u32,
    /// The first clean purse of whoever is new.
    new: Vec<f64>,
    /// The hand of the session after which he got the credit of the others.
    got: Vec<u32>,
}

impl Beside {
    fn ids(&self, view: &View<'_>) -> Vec<u32> {
        let id = |seat| view.player_id(seat).expect("a session");
        (0..view.num_players()).map(id).map(|id| if Some(id) == self.later && self.hands >= 30 { id + 30 } else { id }).collect()
    }
}

impl Player for Beside {
    fn begin_session(&mut self, session: u64) {
        self.best.begin_session(session);
        self.told.begin_session(session);
        self.hands = 0;
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.best.begin_hand(view);
        self.told.begin_hand(&view.with_ids(&self.ids(view)));
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let ids = self.ids(view);
        let (best, told) = (self.best.act(view), self.told.act(&view.with_ids(&ids)));
        let which = [self.told.judged() as usize, self.best.judged() as usize];
        self.out.lock().expect("no thread has died").open[if which == [0, 1] { 3 } else { which[0] + which[1] }] += 1;
        if self.later.is_none() && self.best.judged() {
            assert!(self.told.judged(), "today's best council is open, and the told one isn't");
            assert_eq!(best, told);
        }
        best
    }

    fn end_hand(&mut self, view: &View<'_>) {
        let ids = self.ids(view);
        let clean = self.told.council().clean().expect("a purse");
        let before: HashMap<u32, f64> = self.told.notes().iter().map(|x| (*x.0, x.1.clean())).collect();
        self.best.end_hand(view);
        self.told.end_hand(&view.with_ids(&ids));
        let me = view.player_id(view.seat()).expect("a session");
        let played = second::take(me).expect("the told one played last");
        let mut out = self.out.lock().expect("no thread has died");
        for (seat, id) in ids.iter().enumerate().filter(|x| x.0 != view.seat()) {
            let notes = &self.told.notes()[id];
            if self.later.is_none() {
                // The other door's account is today's best council's own, to the last bit.
                let best = &self.best.notes()[id];
                assert_eq!((notes.paid().to_bits(), notes.left(1.0).to_bits(), notes.left(25.0).to_bits()), (best.paid().to_bits(), best.left(1.0).to_bits(), best.left(25.0).to_bits()));
            }
            let its = played.purses[seat];
            let told = its.started[0] || its.found[0];
            let struck = its.found[0] || its.found[1];
            let counts = if struck { 0.0 } else { its.gave[0] - its.gave[1] };
            assert!(!(its.started[0] && its.started[1]), "the told door pays only where the other is shut");
            let start = before.get(id).copied().unwrap_or(if self.hands == 0 { clean.credit } else { 0.0 });
            assert!(!told || start >= clean.price, "open, and the purse doesn't cover it");
            let then = start - if told { clean.price } else { 0.0 } + counts;
            // Whoever is new has the number of the one before him and 30 more.
            let gets = *id >= 30 && self.after.is_some_and(|n| self.hands + 1 == 30 + n);
            if gets {
                out.got.push(self.hands + 1);
            }
            let then = if clean.debts { then } else { then.max(0.0) } + if gets { clean.credit } else { 0.0 };
            assert!((notes.clean() - then).abs() < 1e-12, "{} and {then}", notes.clean());
            let folded = view_folded(view);
            assert!(folded || its.gave[1] == 0.0, "we never folded");
            out.strikes += (struck && its.gave[0] != its.gave[1]) as u32;
            out.after += (!struck && its.gave[1] != 0.0) as u32;
            out.given += (counts != 0.0) as u32;
            out.charged += told as u32;
            if !before.contains_key(id) && self.hands > 0 {
                out.new.push(start);
                assert!(!told && notes.clean() == counts.max(if clean.debts { f64::MIN } else { 0.0 }), "somebody new has nothing");
            }
        }
        self.hands += 1;
    }
}

fn view_folded(view: &View<'_>) -> bool {
    blueprint::seat::visible_state(view).is_folded(view.seat())
}

fn beside(purse: &str, others: fn() -> Vec<Agent>, later: Option<u32>, hands: u32, sessions: u64) -> Seen {
    let out: Arc<Mutex<Seen>> = Arc::default();
    let (best, told, to) = (council(BEST), council(&format!("{TOLD}&clean={purse}")), Arc::clone(&out));
    let after = purse.split_once("&later=").map(|x| x.1.parse().expect("a number"));
    let us = Agent::new("beside", move || {
        Box::new(Beside { best: Adviser::new(Arc::clone(&best)), told: Adviser::new(Arc::clone(&told)), later, after, hands: 0, out: Arc::clone(&to) }) as Box<dyn Player>
    });
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_317_111, sessions) };
    play_sessions(&config, &[us], &|_| others(), &|_| {}).expect("a table");
    Arc::into_inner(out).map(|x| x.into_inner().expect("no thread has died")).unwrap_or_default()
}

/// For 300 hands, with a purse that is soon empty and with one that never is: the told council is open wherever today's best one is, and moves as it does there, the account
/// behind that door is the same to the last bit, and the clean purse is charged and filled by its rule after every hand.
#[test]
fn it_is_open_wherever_the_best_one_is_for_a_whole_evening() {
    let weak: fn() -> Vec<Agent> = || vec![caller(), caller(), caller(), caller(), caller()];
    let mixed: fn() -> Vec<Agent> = || vec![caller(), file(), file(), caller(), file()];
    for (purse, others, alone) in [("0:0.19", weak, 0), ("5:0.19", mixed, 1), ("900:0.19", mixed, 10), ("10:0.3:debts", mixed, 1)] {
        let seen = beside(purse, others, None, 300, 2);
        println!("{purse}: open {:?}, strikes {}, after {}, given {}, charged {}", seen.open, seen.strikes, seen.after, seen.given, seen.charged);
        assert_eq!(seen.open[3], 0);
        assert!(seen.open[0] > 5);
        if alone > 0 {
            assert!(seen.open[1] >= alone && seen.strikes > 0 && seen.after > 0 && seen.given > 0, "the told door was never open alone");
        } else {
            assert!(seen.open[2] > 100, "today's best council was hardly ever open");
        }
    }
}

/// Somebody with a new name in the 30th hand has no credit, whatever the others had, and has to give first.
#[test]
fn a_late_name_has_no_credit() {
    let seen = beside("20:0.19", || vec![caller(), file(), caller(), file(), caller()], Some(3), 60, 4);
    assert_eq!(seen.new, vec![0.0; 4]);
}

/// With `later=N` he gets, once the notes have seen N of his hands, what the others had from the start, once and on top of what he has. Until then, and for everybody else, nothing changes.
#[test]
fn a_late_name_gets_the_credit_of_the_others_after_a_while() {
    let others: fn() -> Vec<Agent> = || vec![caller(), file(), file(), caller(), file()];
    let never = beside("900:0.19", others, Some(4), 200, 4);
    let seen = beside("900:0.19&later=12", others, Some(4), 200, 4);
    assert_eq!((&seen.new, &seen.got), (&vec![0.0; 4], &vec![42; 4]));
    println!("open {:?} and {:?}, charged {} and {}", never.open, seen.open, never.charged, seen.charged);
    assert!(never.got.is_empty() && seen.charged > never.charged && seen.open[1] > never.open[1], "the told door is open to more");
    // Who comes too late for it gets nothing, and where nobody comes nobody gets anything.
    assert!(beside("20:0.19&later=61", others, Some(3), 90, 2).got.is_empty());
    let (with, without) = (beside("20:0.19&later=12", others, None, 90, 2), beside("20:0.19", others, None, 90, 2));
    assert_eq!((with.open, with.charged, with.given), (without.open, without.charged, without.given));
}

#[test]
fn the_word_for_late_names_has_its_rules() {
    let later = |more: &str| Named::parse(&format!("{RULE}&rise=0.04{more}")).map(|x| x.trial.later);
    assert_eq!(later("&shared=off&door=0.02&fits=10:0.2&later=30"), Ok(Some(30)));
    assert_eq!(later("&shared=off&door=0.02&clean=20:0.19&later=1"), Ok(Some(1)));
    assert_eq!(later("&shared=off&door=0.02&fits=10:0.2"), Ok(None));
    for wrong in ["&shared=off&door=0.02&later=30", "&later=30", "&shared=off&door=0.02&fits=10:0.2&later=0", "&shared=off&door=0.02&fits=10:0.2&later=on", "&shared=off&door=0.02&fits=10:0.2&later=1001"] {
        assert!(later(wrong).is_err(), "{wrong}");
    }
}

/// Without the word there is no purse, and a council that isn't told, or that has no second door, has none even if a trial asks for it.
#[test]
fn without_the_word_nothing_changes() {
    let (door, purse) = (council(TOLD), council(&format!("{TOLD}&clean=900:0.19")));
    let odd = council(&format!("{BEST}&clean=0:0.19"));
    let best = council(BEST);
    let players: Vec<Notes> = (0..6).map(|k| sure(&best, 40 * k, 0.0)).collect();
    for us in 0..6 {
        let known: Known = std::array::from_fn(|p| players.get(p).filter(|_| p != us));
        assert_eq!(odd.open_against(6, us, &known), best.open_against(6, us, &known));
        assert_eq!(door.open_against(6, us, &known), [None; 6]);
        assert_eq!(purse.open_against(6, us, &known), [None; 6]);
        let rich: Vec<Notes> = (0..6).map(|k| sure(&best, 40 * k, 1.0)).collect();
        let known: Known = std::array::from_fn(|p| rich.get(p).filter(|_| p != us));
        assert_eq!(door.open_against(6, us, &known), [None; 6]);
        assert_eq!(purse.open_against(6, us, &known), std::array::from_fn(|p| (p != us).then_some(0.19)));
    }
}

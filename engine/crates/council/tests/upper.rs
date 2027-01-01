//! `upper=FREE:RATE`: the door of a council that is told that it sits alone is shut to whoever its notes are too sure of, `fits=FREE:RATE`: to whoever no weak kind explains.
//! The other door knows nothing of either, unless `lock=both` says that `fits=` shuts it too
//! (`docs/research/runs/council/alone/told_cheat/upper/README.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{agent, Adviser, Clean, Council, Known, Named, Trial, Upper};
use council::notes::Notes;
use nlhe::Action;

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

/// Notes that are so sure of somebody after so many hands, with a purse and so much in the account.
fn notes(council: &Council, odds: f64, hands: u32, account: f64) -> Notes {
    let mut words: Vec<String> = Notes::new(council.library()).line().split(' ').map(String::from).collect();
    words[1] = format!("{:?}", -odds);
    let mut notes = council.recall(&format!("{} clean=900.0", words.join(" ")), hands).expect("notes");
    notes.settle_apart(0.0, account, 1.0, false);
    assert!((council.sureness(Some(&notes)) - odds).abs() < 1e-9);
    notes
}

#[test]
fn the_word_is_read_with_its_rules() {
    let upper = |more: &str| Named::parse(&format!("{RULE}&rise=0.04{more}")).map(|x| x.trial.upper);
    assert_eq!(upper("&shared=off&door=0.02"), Ok(None));
    assert_eq!(upper("&shared=off&door=0.02&upper=6:0.4"), Ok(Some(Upper { free: 6.0, rate: 0.4 })));
    assert_eq!(upper("&upper=0:0&clean=20:0.19&shared=off&door=0.02"), Ok(Some(Upper { free: 0.0, rate: 0.0 })));
    for wrong in ["6", "6:", ":0.4", "6:0.4:1", "-1:0.4", "6:-0.4", "101:0.4", "6:nan", "on"] {
        assert!(upper(&format!("&shared=off&door=0.02&upper={wrong}")).is_err(), "{wrong}");
    }
    let fits = |more: &str| Named::parse(&format!("{RULE}&rise=0.04{more}")).map(|x| x.trial.fits);
    assert_eq!(fits("&shared=off&door=0.02&upper=6:0.4"), Ok(None));
    assert_eq!(fits("&shared=off&door=0.02&fits=10:0.3"), Ok(Some(Upper { free: 10.0, rate: 0.3 })));
    assert!(fits("&shared=off&door=0.02&fits=10").is_err() && fits("&shared=off&fits=10:0.3").is_err() && fits("&fits=10:0.3").is_err());
    for alone in ["&upper=6:0.4", "&shared=off&upper=6:0.4", "&shared=off&door=0.02&counts=then&upper=6:0.4"] {
        assert!(upper(alone).is_err(), "{alone}");
    }
}

/// By itself the word brings a purse that never runs dry; with `clean=` it is that one. A council without a told door beside another one has neither.
#[test]
fn its_purse_is_endless_unless_one_is_named() {
    assert_eq!(council(&format!("{TOLD}&upper=6:0.4")).clean(), Some(Clean::ENDLESS));
    assert_eq!(council(&format!("{TOLD}&fits=10:0.3")).clean(), Some(Clean::ENDLESS));
    assert_eq!(council(&format!("{TOLD}&upper=6:0.4&clean=5:0.3")).clean(), Some(Clean { credit: 5.0, price: 0.3, debts: false }));
    assert_eq!(council(TOLD).clean(), None);
    assert_eq!(council(&format!("{BEST}&upper=6:0.4")).clean(), None);
}

/// The told door is open to those between the two lines and to nobody else. The other door has the lower one only.
#[test]
fn the_told_door_lies_between_two_lines() {
    let (told, best) = (council(&format!("{TOLD}&upper=6:0.4")), council(BEST));
    let mut count = [0; 4];
    for hands in [0, 1, 10, 50, 100, 299] {
        for odds in [0.0, 2.9, 3.0, 5.9, 5.99, 6.01, 7.1, 9.9, 10.1, 20.0, 25.9, 26.1, 45.9, 46.1, 125.5, 125.7, 300.0] {
            let one = notes(&told, odds, hands, 0.0);
            let nobody = notes(&told, 0.0, hands, 0.0);
            let known: Known = std::array::from_fn(|p| match p { 3 => Some(&one), 1 | 2 | 4 | 5 => Some(&nobody), _ => None });
            // Nothing in the account: the other door is shut.
            assert_eq!(best.open_against(6, 0, &known), [None; 6]);
            let between = odds >= 19f64.ln() + 0.04 * hands as f64 && odds <= 6.0 + 0.4 * hands as f64;
            assert_eq!(told.open_against(6, 0, &known)[3], between.then_some(0.19), "{odds} after {hands} hands");
            let stands = told.stands(6, 0, &known, 3);
            assert_eq!(stands[0] >= 0.0 && stands[1] >= stands[2], between);
            // With an account the other door is open, and there is no line above it.
            let one = notes(&told, odds, hands, 60.0);
            let surely = notes(&told, 400.0, hands, 60.0);
            let known: Known = std::array::from_fn(|p| match p { 3 => Some(&one), 1 | 2 | 4 | 5 => Some(&surely), _ => None });
            let (its, bests) = (told.open_against(6, 0, &known), best.open_against(6, 0, &known));
            assert_eq!(bests[3].is_some(), odds >= 19f64.ln() + 0.02 * hands as f64, "{odds} after {hands} hands");
            assert_eq!(its[3].is_some(), bests[3].is_some() || between);
            assert_eq!(its[1], bests[1]);
            count[(odds > 6.0 + 0.4 * hands as f64) as usize + 2 * bests[3].is_some() as usize] += 1;
        }
    }
    // Nobody is over the upper line and under the lower one.
    assert!(count[1] == 0 && [0, 2, 3].iter().all(|&k| count[k] > 10), "{count:?}");
}

/// The same for the line over how badly the weak kinds explain somebody: the kind that fits best decides. With both words each of them shuts. A late name, without the purse of those who sat
/// there first, finds the told door shut.
#[test]
fn the_told_door_is_open_to_those_whom_a_weak_kind_explains() {
    let (fits, both, best) = (council(&format!("{TOLD}&fits=10:0.3")), council(&format!("{TOLD}&fits=10:0.3&upper=6:0.4")), council(BEST));
    let kinds = fits.library().len();
    let mut count = [0; 4];
    for hands in [1, 10, 100, 299] {
        for odds in [2.0, 5.0, 9.0, 20.0, 60.0, 130.0] {
            for far in [0.0, 10.2, 10.4, 12.9, 13.1, 39.9, 40.1, 99.6, 99.8] {
                let words: Vec<String> = (0..kinds).map(|k| format!("9.0,1.0,1.0,2.0,3.0,1.0,{far:?}").replace(&format!("{far:?}"), &format!("{:?}", far + 7.0 * (k != 1) as u8 as f64))).collect();
                let line = |clean: &str| format!("{}{clean} surprised={}", notes(&best, odds, hands, 0.0).line().split(" clean=").next().expect("a line"), words.join(";"));
                let one = fits.recall(&line(" clean=900.0"), hands).expect("notes");
                assert_eq!(one.least_surprise(), Some(far));
                assert_eq!(fits.recall(&one.line(), hands).expect("notes"), one);
                let known: Known = std::array::from_fn(|p| (p == 3).then_some(&one));
                let over_gate = odds >= 19f64.ln() + 0.04 * hands as f64;
                let (explained, near) = (far <= 10.0 + 0.3 * hands as f64, odds <= 6.0 + 0.4 * hands as f64);
                assert_eq!(fits.open_against(6, 0, &known)[3].is_some(), over_gate && explained, "{odds}, {far} after {hands} hands");
                assert_eq!(both.open_against(6, 0, &known)[3].is_some(), over_gate && explained && near, "{odds}, {far} after {hands} hands");
                let late = fits.recall(&line(""), hands).expect("notes");
                assert_eq!(fits.open_against(6, 0, &std::array::from_fn(|p| (p == 3).then_some(&late))), [None; 6]);
                count[explained as usize + 2 * near as usize] += over_gate as u32;
            }
        }
    }
    assert!(count.iter().all(|&x| x > 5), "{count:?}");
}

/// `shout=X`: at the told door no single hand says much, neither one of before nor the one being played. The other door still counts every hand in full.
#[test]
fn one_loud_hand_opens_the_other_door_and_not_the_told_one() {
    let told = "&rise=0&shared=off&door=0.02&fits=10:0.3";
    let shout = |more: &str| Named::parse(&format!("{RULE}{more}")).map(|x| x.trial.shout);
    assert_eq!((shout(told), shout(&format!("{told}&shout=1"))), (Ok(None), Ok(Some(1.0))));
    for wrong in ["&shout=1", "&shared=off&shout=1", &format!("{told}&shout=0"), &format!("{told}&shout=a"), &format!("{told}&shout=1&loudest=1")] {
        assert!(shout(wrong).is_err(), "{wrong}");
    }
    let (calm, plain, best) = (council(&format!("{told}&shout=1")), council(told), council(BEST));
    let line = 19f64.ln();
    let mut count = [0; 2];
    for hands in [1, 10, 100, 299] {
        for odds in [2.0, 3.5, 9.0, 60.0, 400.0] {
            for by_little in [-3.0, 0.5, 2.9, 3.0, 30.0] {
                let words = vec!["9.0,1.0,1.0,2.0,3.0,1.0,0.0"; calm.library().len()].join(";");
                // The first number of the line is the sum in which no hand says much.
                let with = |account: f64| {
                    let all = notes(&best, odds, hands, account).line();
                    let (first, rest) = all.split_once(' ').expect("numbers");
                    assert_eq!(first, "0.0");
                    calm.recall(&format!("{by_little:?} {rest} surprised={words}"), hands).expect("notes")
                };
                let (one, rich) = (with(0.0), with(60.0));
                assert_eq!(calm.recall(&one.line(), hands).expect("notes"), one);
                assert!((calm.sureness(Some(&one)) - odds).abs() < 1e-9 && calm.sure_at_our_door(Some(&one)) == by_little && (plain.sure_at_our_door(Some(&one)) - odds).abs() < 1e-9);
                let known: Known = std::array::from_fn(|p| (p == 3).then_some(&one));
                assert_eq!(calm.open_against(6, 0, &known)[3].is_some(), by_little >= line, "{odds}, {by_little} after {hands} hands");
                assert_eq!(plain.open_against(6, 0, &known)[3].is_some(), odds >= line);
                assert_eq!(calm.stands(6, 0, &known, 3)[0] >= 0.0, by_little >= line);
                // Whoever has paid for it finds the other door open wherever it is open today.
                let surely = with_all(&calm, 400.0, hands);
                let known: Known = std::array::from_fn(|p| match p { 3 => Some(&rich), 1 | 2 | 4 | 5 => Some(&surely), _ => None });
                let bests = best.open_against(6, 0, &known)[3].is_some();
                assert_eq!(calm.open_against(6, 0, &known)[3].is_some(), bests || by_little >= line);
                count[(bests && by_little < line) as usize] += 1;
            }
        }
    }
    assert!(count.iter().all(|&x| x > 10), "{count:?}");
}

/// `lock=both`: the line of `fits=` stands at the other door as well. A full account and notes that are sure of somebody don't open it any more to a player whom no weak kind explains, and
/// everybody else finds it as before.
#[test]
fn the_lock_may_stand_at_both_doors() {
    let told = "&rise=0&shared=off&door=0.02&fits=10:0.3&shout=1";
    let both = |more: &str| Named::parse(&format!("{RULE}{more}")).map(|x| x.trial.both);
    assert_eq!((both(told), both(&format!("{told}&lock=told")), both(&format!("{told}&lock=both"))), (Ok(false), Ok(false), Ok(true)));
    for wrong in ["&lock=both", "&rise=0&shared=off&door=0.02&upper=6:0.4&lock=both", &format!("{told}&lock="), &format!("{told}&lock=on")] {
        assert!(both(wrong).is_err(), "{wrong}");
    }
    let (one, two, best) = (council(told), council(&format!("{told}&lock=both")), council(BEST));
    let mut count = [0; 4];
    for hands in [1, 10, 100, 299] {
        for odds in [2.0, 3.5, 9.0, 60.0, 400.0] {
            for by_little in [-3.0, 3.0] {
                for far in [0.0, 10.2, 10.4, 12.9, 13.1, 39.9, 40.1, 99.6, 99.8] {
                    let words = vec![format!("9.0,1.0,1.0,2.0,3.0,1.0,{far:?}"); two.library().len()].join(";");
                    let line = notes(&best, odds, hands, 60.0).line();
                    let him = two.recall(&format!("{by_little:?} {} surprised={words}", line.split_once(' ').expect("numbers").1), hands).expect("notes");
                    let surely = with_all(&two, 400.0, hands);
                    let known: Known = std::array::from_fn(|p| match p { 3 => Some(&him), 1 | 2 | 4 | 5 => Some(&surely), _ => None });
                    let [with_one, with_two, bests] = [&one, &two, &best].map(|x| x.open_against(6, 0, &known));
                    let explained = far <= 10.0 + 0.3 * hands as f64;
                    assert_eq!(with_one[3].is_some(), bests[3].is_some() || by_little >= 19f64.ln() && explained);
                    assert_eq!(with_two[3], with_one[3].filter(|_| explained), "{odds}, {by_little}, {far} after {hands} hands");
                    // The others are explained, and nothing changes for them.
                    assert_eq!((with_two[1], with_two[2]), (with_one[1], with_one[2]));
                    count[explained as usize + 2 * bests[3].is_some() as usize] += 1;
                }
            }
        }
    }
    assert!(count.iter().all(|&x| x > 10), "{count:?}");
}

/// Notes on somebody who is surely unlike us by either count, with a full account.
fn with_all(council: &Council, odds: f64, hands: u32) -> Notes {
    let line = notes(council, odds, 0, 60.0).line();
    let words = vec!["9.0,1.0,1.0,2.0,3.0,1.0,0.0"; council.library().len()].join(";");
    council.recall(&format!("{odds:?} {} surprised={words}", line.split_once(' ').expect("numbers").1), hands).expect("notes")
}

/// Today's best council plays. Behind the same chair sit the told one with an endless purse and the same with an upper line, and say what they would do.
struct Beside {
    /// What the line is over.
    what: fn(&Council, &Notes) -> f64,
    best: Adviser,
    endless: Adviser,
    upper: Adviser,
    line: Upper,
    /// Whether the line stands at today's best council's door too.
    both: bool,
    hands: u32,
    bits: HashMap<u32, Vec<[f64; 2]>>,
    out: Arc<Mutex<[u32; 5]>>,
}

impl Player for Beside {
    fn begin_session(&mut self, session: u64) {
        [&mut self.best, &mut self.endless, &mut self.upper].into_iter().for_each(|x| x.begin_session(session));
        self.hands = 0;
        self.bits.clear();
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        [&mut self.best, &mut self.endless, &mut self.upper].into_iter().for_each(|x| x.begin_hand(view));
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let [best, endless, upper] = [&mut self.best, &mut self.endless, &mut self.upper].map(|x| x.act(view));
        let state = blueprint::seat::visible_state(view);
        let live = (0..view.num_players()).filter(|&p| p != view.seat() && !state.is_folded(p));
        let over = live.filter_map(|p| self.upper.notes().get(&view.player_id(p).expect("a session")));
        let over = over.filter(|x| (self.what)(self.upper.council(), x) > self.line.at(self.hands)).count();
        // Open where today's best one is, and beyond that where the told one is and nobody still in is over the line.
        let open = [self.best.judged(), self.endless.judged() && over == 0];
        assert_eq!(self.upper.judged(), if self.both { over == 0 && (open[0] || open[1]) } else { open[0] || open[1] });
        if self.upper.judged() || !self.best.judged() {
            assert_eq!(upper, if self.upper.judged() { endless } else { best });
        }
        let at = match (self.best.judged(), self.endless.judged(), over) {
            (true, _, 0) => 0,
            (true, ..) => 1,
            (false, true, 0) => 2,
            (false, true, _) => 3,
            _ => 4,
        };
        self.out.lock().expect("no thread has died")[at] += 1;
        best
    }

    fn end_hand(&mut self, view: &View<'_>) {
        // What somebody who knows our notes would foresee, for all who show nothing.
        let (council, state) = (Arc::clone(self.upper.council()), blueprint::seat::visible_state(view));
        let hidden = (0..view.num_players()).filter(|&p| p != view.seat() && view.shown(p).is_none());
        let id = |p| view.player_id(p).expect("a session");
        let foreseen: Vec<(u32, f64)> = hidden.map(|p| (id(p), council.bits_now(&state, self.upper.notes().get(&id(p)), view.seat(), p))).collect();
        [&mut self.best, &mut self.endless, &mut self.upper].into_iter().for_each(|x| x.end_hand(view));
        for (id, bits) in foreseen {
            assert!(self.upper.notes()[&id].least_surprise().is_none_or(|x| (x - bits).abs() < 1e-9));
        }
        self.hands += 1;
        let bits = |x: &Notes| (x.paid().to_bits(), x.left(1.0).to_bits(), x.left(25.0).to_bits());
        let of = |x: &Adviser| x.notes().iter().map(|x| (*x.0, bits(x.1))).collect::<HashMap<_, _>>();
        if !self.both {
            assert_eq!(of(&self.upper), of(&self.best), "the account behind the other door");
        }
        // By player and kind: all bits so far, and those that count, which are never below 0.
        let bits = |line: &str| -> Option<Vec<[f64; 2]>> {
            let kind = |x: &str| {
                let x: Vec<f64> = x.split(',').map(|x| x.parse().expect("a number")).collect();
                [x[1] + x[4], x[6]]
            };
            Some(line.split_once(" surprised=")?.1.split(' ').next()?.split(';').map(kind).collect())
        };
        for (id, notes) in self.upper.notes() {
            let Some(now) = bits(&notes.line()) else { continue };
            let before = self.bits.insert(*id, now.clone()).unwrap_or(vec![[0.0; 2]; now.len()]);
            for ([all, counts], [all_before, counted]) in now.iter().zip(before) {
                assert!((counts - (counted + all - all_before).max(0.0)).abs() < 1e-6, "{counts} after {counted}, with {all} after {all_before}");
            }
            assert_eq!(notes.least_surprise(), now.iter().map(|x| x[1]).reduce(f64::min));
        }
    }
}

/// How many decisions there were of each sort: both open with everybody still in under the line, with somebody over it; only the told one, the same two; both shut.
fn beside(word: &str, line: &str, what: fn(&Council, &Notes) -> f64, table: fn() -> Vec<Agent>) -> [u32; 5] {
    let out: Arc<Mutex<[u32; 5]>> = Arc::default();
    let councils = [council(BEST), council(&format!("{TOLD}&clean=900:0.19")), council(&format!("{TOLD}&{word}={line}"))];
    let (both, to, (free, rate)) = (word.contains("lock=both"), Arc::clone(&out), line.split_once(':').expect("two numbers"));
    let line_of = Upper { free: free.parse().expect("a number"), rate: rate.parse().expect("a number") };
    let us = Agent::new("beside", move || {
        let [best, endless, upper] = councils.each_ref().map(|x| Adviser::new(Arc::clone(x)));
        Box::new(Beside { what, best, endless, upper, line: line_of, both, hands: 0, bits: HashMap::new(), out: Arc::clone(&to) }) as Box<dyn Player>
    });
    let config = SessionConfig { hands: 300, threads: 4, ..SessionConfig::new(1_317_111, 2) };
    play_sessions(&config, &[us], &|_| table(), &|_| {}).expect("a table");
    let seen = *out.lock().expect("no thread has died");
    println!("{word}={line}: both open under the line {}, over it {}; the told one alone under it {}, over it {}; shut {}", seen[0], seen[1], seen[2], seen[3], seen[4]);
    seen
}

fn mixed() -> Vec<Agent> {
    vec![caller(), file(), file(), caller(), file()]
}

fn weak() -> Vec<Agent> {
    vec![caller(), caller(), caller(), file(), caller()]
}

/// For 300 hands each.
#[test]
fn it_is_open_where_the_best_one_is_and_to_those_under_the_line() {
    let sure: fn(&Council, &Notes) -> f64 = |council, notes| council.sureness(Some(notes));
    let all = [beside("upper", "6:3.5", sure, mixed), beside("upper", "6:0.4", sure, mixed), beside("upper", "6:3.3", sure, weak)];
    assert!((0..5).all(|k| all.iter().map(|x| x[k]).sum::<u32>() > 5), "{all:?}");
}

/// The same where the line is over how badly the best of the weak kinds explains somebody.
#[test]
fn it_is_open_to_those_whom_a_weak_kind_explains() {
    let far: fn(&Council, &Notes) -> f64 = |_, notes| notes.least_surprise().expect("the notes say how surprised the kinds are");
    let all = [beside("fits", "0:0", far, mixed), beside("fits", "10:0.3", far, mixed), beside("fits", "0:0.6", far, weak)];
    assert!((0..5).all(|k| all.iter().map(|x| x[k]).sum::<u32>() > 5), "{all:?}");
}

/// The same with the lock on both doors: nobody over the line gets in, whoever pays.
#[test]
fn with_the_lock_on_both_doors_nobody_over_the_line_gets_in() {
    let far: fn(&Council, &Notes) -> f64 = |_, notes| notes.least_surprise().expect("the notes say how surprised the kinds are");
    let all = [beside("lock=both&fits", "0:0", far, mixed), beside("lock=both&fits", "10:0.3", far, mixed), beside("lock=both&fits", "0:0.6", far, weak)];
    assert!((0..5).all(|k| all.iter().map(|x| x[k]).sum::<u32>() > 5), "{all:?}");
}

/// Somebody whom no weak kind explains and who is unlike our file, like a player who strikes: here one who moves by the dice. The told door is soon shut to such a player, and today's best
/// council isn't touched by that.
#[test]
fn whoever_no_weak_kind_explains_is_shut_out() {
    let far: fn(&Council, &Notes) -> f64 = |_, notes| notes.least_surprise().expect("the notes say how surprised the kinds are");
    let table = || {
        let odd = Agent::new("random", || arena::bots::builtin("random").expect("a bot").player());
        vec![odd.clone(), file(), file(), odd, file()]
    };
    let [best_under, best_over, told_under, told_over, _] = beside("fits", "10:0.3", far, table);
    assert!(best_over > 50 && told_over > 50 && best_under + told_under < 20);
}

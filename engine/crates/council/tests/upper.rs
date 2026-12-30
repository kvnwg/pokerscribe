//! `upper=FREE:RATE`: the door of a council that is told that it sits alone is shut to whoever its notes are too sure of, and the other door knows nothing of it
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
    for alone in ["&upper=6:0.4", "&shared=off&upper=6:0.4", "&shared=off&door=0.02&counts=then&upper=6:0.4"] {
        assert!(upper(alone).is_err(), "{alone}");
    }
}

/// By itself the word brings a purse that never runs dry; with `clean=` it is that one. A council without a told door beside another one has neither.
#[test]
fn its_purse_is_endless_unless_one_is_named() {
    assert_eq!(council(&format!("{TOLD}&upper=6:0.4")).clean(), Some(Clean::ENDLESS));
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

/// Today's best council plays. Behind the same chair sit the told one with an endless purse and the same with an upper line, and say what they would do.
struct Beside {
    best: Adviser,
    endless: Adviser,
    upper: Adviser,
    line: Upper,
    hands: u32,
    out: Arc<Mutex<[u32; 5]>>,
}

impl Player for Beside {
    fn begin_session(&mut self, session: u64) {
        [&mut self.best, &mut self.endless, &mut self.upper].into_iter().for_each(|x| x.begin_session(session));
        self.hands = 0;
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        [&mut self.best, &mut self.endless, &mut self.upper].into_iter().for_each(|x| x.begin_hand(view));
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let [best, endless, upper] = [&mut self.best, &mut self.endless, &mut self.upper].map(|x| x.act(view));
        let state = blueprint::seat::visible_state(view);
        let live = (0..view.num_players()).filter(|&p| p != view.seat() && !state.is_folded(p));
        let over = live.filter_map(|p| self.upper.notes().get(&view.player_id(p).expect("a session")));
        let over = over.filter(|x| self.upper.council().sureness(Some(x)) > self.line.at(self.hands)).count();
        // Open where today's best one is, and beyond that where the told one is and nobody still in is over the line.
        assert_eq!(self.upper.judged(), self.best.judged() || self.endless.judged() && over == 0);
        assert_eq!(upper, if self.upper.judged() { endless } else { best });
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
        [&mut self.best, &mut self.endless, &mut self.upper].into_iter().for_each(|x| x.end_hand(view));
        self.hands += 1;
        let bits = |x: &Notes| (x.paid().to_bits(), x.left(1.0).to_bits(), x.left(25.0).to_bits());
        let of = |x: &Adviser| x.notes().iter().map(|x| (*x.0, bits(x.1))).collect::<HashMap<_, _>>();
        assert_eq!(of(&self.upper), of(&self.best), "the account behind the other door");
    }
}

/// For 300 hands, at two tables and with three lines.
#[test]
fn it_is_open_where_the_best_one_is_and_to_those_under_the_line() {
    let mut all = [0; 5];
    let tables: [fn() -> Vec<Agent>; 2] = [|| vec![caller(), file(), file(), caller(), file()], || vec![caller(), caller(), caller(), file(), caller()]];
    for (word, table) in [("6:3.5", tables[0]), ("6:0.4", tables[0]), ("6:3.3", tables[1])] {
        let out: Arc<Mutex<[u32; 5]>> = Arc::default();
        let councils = [council(BEST), council(&format!("{TOLD}&clean=900:0.19")), council(&format!("{TOLD}&upper={word}"))];
        let (to, (free, rate)) = (Arc::clone(&out), word.split_once(':').expect("two numbers"));
        let line = Upper { free: free.parse().expect("a number"), rate: rate.parse().expect("a number") };
        let us = Agent::new("beside", move || {
            let [best, endless, upper] = councils.each_ref().map(|x| Adviser::new(Arc::clone(x)));
            Box::new(Beside { best, endless, upper, line, hands: 0, out: Arc::clone(&to) }) as Box<dyn Player>
        });
        let config = SessionConfig { hands: 300, threads: 4, ..SessionConfig::new(1_317_111, 2) };
        play_sessions(&config, &[us], &|_| table(), &|_| {}).expect("a table");
        let seen = *out.lock().expect("no thread has died");
        println!("{word}: both open under the line {}, over it {}; the told one alone under it {}, over it {}; shut {}", seen[0], seen[1], seen[2], seen[3], seen[4]);
        all.iter_mut().zip(seen).for_each(|(a, b)| *a += b);
    }
    assert!(all.iter().all(|&x| x > 5), "{all:?}");
}

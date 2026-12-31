//! Three councils behind one chair: without the two plans, with them, and with them behind `trust=`. Whatever is known of everybody still in decides which of the first two the third must be.
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Named};
use council::notes::Notes;
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::player::Shared;
use nlhe::{Action, Card};

struct File(Arc<council::agent::Council>);
impl Strategy for File {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.file().action_probs(public, hole, out)
    }
}

const UNTOLD: &str = "salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02";

type Seen = HashMap<(&'static str, &'static str), [u32; 3]>;

struct Beside {
    base: Adviser,
    plans: Adviser,
    trusts: Adviser,
    /// Today's best council, which isn't told: where it is shut and ours open, only the told door is.
    untold: Adviser,
    line: (f64, f64),
    hands: u32,
    out: Arc<Mutex<Seen>>,
}

impl Player for Beside {
    fn begin_session(&mut self, s: u64) {
        [&mut self.base, &mut self.plans, &mut self.trusts, &mut self.untold].into_iter().for_each(|x| x.begin_session(s));
        self.hands = 0;
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        [&mut self.base, &mut self.plans, &mut self.trusts, &mut self.untold].into_iter().for_each(|x| x.begin_hand(v));
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        let [base, plans, trusts, _] = [&mut self.base, &mut self.plans, &mut self.trusts, &mut self.untold].map(|x| x.act(v));
        assert!(self.base.judged() == self.plans.judged() && self.plans.judged() == self.trusts.judged(), "a door hangs on the plans");
        let state = blueprint::seat::visible_state(v);
        // Counted here once more, from the words that the notes are written down in: the least over the kinds of the last of their seven numbers.
        let far = |n: &Notes| -> f64 {
            let line = n.line();
            line.split_once(" surprised=").map_or(f64::INFINITY, |x| x.1.split(' ').next().unwrap().split(';').map(|k| k.rsplit(',').next().unwrap().parse::<f64>().unwrap()).fold(f64::INFINITY, f64::min))
        };
        let live: Vec<bool> = (0..v.num_players())
            .filter(|&p| p != v.seat() && !state.is_folded(p))
            .map(|p| self.trusts.notes().get(&v.player_id(p).expect("a session")).is_some_and(|n| far(n) <= self.line.0 + self.line.1 * self.hands as f64))
            .collect();
        let who = match (live.iter().all(|x| *x), live.iter().any(|x| *x)) { (true, _) => "all explained", (_, true) => "some of them", _ => "none explained" };
        assert_eq!(trusts, if who == "all explained" { plans } else { base }, "{who}, hand {}", self.hands);
        let mut out = self.out.lock().unwrap();
        let at = out.entry((match (self.base.judged(), self.untold.judged()) { (true, true) => "open at both doors", (true, false) => "open at the told door alone", _ => "shut" }, who)).or_default();
        at[0] += 1;
        at[1] += (plans != base) as u32;
        at[2] += (trusts != base) as u32;
        base
    }
    fn end_hand(&mut self, v: &View<'_>) {
        [&mut self.base, &mut self.plans, &mut self.trusts, &mut self.untold].into_iter().for_each(|x| x.end_hand(v));
        let bits = |x: &Adviser| x.notes().iter().map(|x| (*x.0, (x.1.paid().to_bits(), x.1.left(1.0).to_bits(), x.1.left(25.0).to_bits()))).collect::<HashMap<_, _>>();
        assert!(bits(&self.base) == bits(&self.plans) && bits(&self.plans) == bits(&self.trusts), "an account hangs on the plans");
        self.hands += 1;
    }
}

/// trust_beside FILE STRANGER FORM PLANS TRUST TABLE SEED SESSIONS HANDS. TABLE: KIND:N, N weak players of a kind, then strangers, the last one a player who moves by the dice if it ends in `+dice`.
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [file, stranger, form, plans, trust, table, seed, sessions, hands] = &a[..] else { panic!("nine words") };
    let open = |more: &str| Arc::new(Named::open_on_trial(&format!("{file}&{form}{more}")).unwrap_or_else(|e| panic!("{e}")));
    let councils = [open(""), open(plans), open(&format!("{plans}&trust={trust}")), Arc::new(Named::open_on_trial(&format!("{file}&{UNTOLD}")).unwrap_or_else(|e| panic!("{e}")))];
    let line = trust.split_once(':').map(|(a, b)| (a.parse().unwrap(), b.parse().unwrap())).unwrap();
    let out: Arc<Mutex<Seen>> = Arc::default();
    let to = Arc::clone(&out);
    let us = Agent::new("beside", move || {
        let [base, plans, trusts, untold] = councils.each_ref().map(|x| Adviser::new(Arc::clone(x)));
        Box::new(Beside { base, plans, trusts, untold, line, hands: 0, out: Arc::clone(&to) }) as Box<dyn Player>
    });
    let strong: Shared = Arc::new(File(Arc::new(Named::open_on_trial(&format!("{stranger}&kinds=none&notes=off&gate=off")).unwrap_or_else(|e| panic!("{e}")))));
    let strong = lbr6::agent::strategy_agent("stranger", strong);
    let (table, dice) = table.strip_suffix("+dice").map_or((table.as_str(), false), |x| (x, true));
    let (kind, weak) = table.split_once(':').unwrap();
    let weak: usize = weak.parse().unwrap();
    let who = |session: u64| -> Vec<Agent> {
        let mut all: Vec<Agent> = exam::table(exam::Kind::named(kind).expect("a kind"), 1_316_671, session).expect("a tuning seed").into_iter().take(weak).collect();
        all.resize(5, strong.clone());
        if dice { all[4] = Agent::new("dice", || arena::bots::builtin("random").expect("a bot").player()); }
        all
    };
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: 2, first: 900, ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
    let mut out: Vec<_> = out.lock().unwrap().clone().into_iter().collect();
    out.sort();
    for ((door, who), [n, a, b]) in out { println!("{door}, {who}: {n} decisions, the plans move otherwise in {a}, behind trust= in {b}"); }
}

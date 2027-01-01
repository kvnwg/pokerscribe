//! Many small dials behind one chair (`council::fixed::dials`, `docs/research/runs/council/rest/dials/README.md`): each one picks from the shared play-outs the very move that a
//! council with its words makes by itself at the table.

use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Council, Named, Trial};
use council::fixed::dials::Dial;
use exam::open_book::Open;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const TOLD: &str = "salt=1&home=seat&asked=4&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off";

fn council(words: &str) -> Arc<Council> {
    let (trial, rest) = Trial::split(&format!("{TOLD}&{words}")).expect("words");
    Arc::new(Council::new(Arc::new(toy::Toy), Named::parse(&format!("toy?{rest}")).expect("options").options).on_trial(trial))
}

static OPEN: AtomicU64 = AtomicU64::new(0);
static OTHER: AtomicU64 = AtomicU64::new(0);

/// The one who lends the play-outs leads; beside it each form by itself, with what it has to say.
struct Both {
    lends: Adviser,
    forms: Vec<(Dial, Adviser)>,
}

impl Player for Both {
    fn begin_session(&mut self, s: u64) {
        self.lends.begin_session(s);
        self.forms.iter_mut().for_each(|x| x.1.begin_session(s));
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.lends.begin_hand(v);
        self.forms.iter_mut().for_each(|x| x.1.begin_hand(v));
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        let (home, open) = self.lends.looks(v);
        let dials: Vec<Dial> = self.forms.iter().map(|x| x.0).collect();
        let picks = if open { self.lends.picks(v, home, &dials) } else { vec![home; dials.len()] };
        for (k, ((_, own), pick)) in self.forms.iter_mut().zip(&picks).enumerate() {
            assert_eq!((own.act(v), own.judged()), (*pick, open), "form {k}");
        }
        OPEN.fetch_add(open as u64, Ordering::Relaxed);
        OTHER.fetch_add(picks.iter().filter(|x| **x != picks[0]).count() as u64, Ordering::Relaxed);
        picks[0]
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.lends.end_hand(v);
        self.forms.iter_mut().for_each(|x| x.1.end_hand(v));
        let line = |x: &Adviser| (1..6).map(|id| x.notes()[&id].line()).collect::<Vec<_>>();
        assert!(self.forms.iter().all(|x| line(&x.1) == line(&self.lends)), "other notes or accounts");
    }
}

/// An evening in which every form says the same as by itself. Decisions at which it was open, and moves of forms that weren't the first one's.
fn evening(usual: &str, forms: &[&str]) -> (u64, u64) {
    let (usual, forms) = (usual.to_string(), forms.iter().map(|x| council(&format!("{usual}{x}"))).collect::<Vec<_>>());
    let (lends, from) = (council(&format!("{usual}moves=off")), (OPEN.load(Ordering::Relaxed), OTHER.load(Ordering::Relaxed)));
    let us = Agent::new("both", move || {
        let sit = |x: &Arc<Council>| (x.dial(), Adviser::new(Arc::clone(x)));
        Box::new(Both { lends: Adviser::new(Arc::clone(&lends)), forms: forms.iter().map(sit).collect() }) as Box<dyn Player>
    });
    let who = |session: u64| Open::table(exam::Kind::named("learned").expect("a kind"), 1_316_671, session).expect("a tuning seed").into_iter().map(|x| x.agent("weak")).collect();
    let config = SessionConfig { hands: 120, threads: 1, ..SessionConfig::new(1_323_279, 1) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
    (OPEN.load(Ordering::Relaxed) - from.0, OTHER.load(Ordering::Relaxed) - from.1)
}

#[test]
fn every_dial_picks_what_it_would_do_by_itself() {
    let (open, other) = evening("margin=1&", &["hedge=0.3", "margin=0.3", "margin=2", "hedge=0", "margin=0&hedge=0.9", "margin=0.35&hedge=0.15"]);
    assert!(open > 30 && other > 10, "{open} open decisions, {other} other moves: this test proves nothing");
    // A council that plans ahead lends its own pile of play-outs, and is itself.
    let (open, _) = evening("deals=2&ahead=12:2&trust=10:0.2&margin=0.7&", &["hedge=0.3"]);
    assert!(open > 30);
}

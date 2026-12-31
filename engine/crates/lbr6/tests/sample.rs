//! LBR6 with only some hands of one opponent in mind, for a player that takes long to answer
//! (`Lbr6Setup::with_sample`): whom it asks about how many hands, and that all of them are LBR as it is defined.

mod common;

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

use arena::MatchConfig;
use common::Hashed;
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::{run, Lbr6Config, Lbr6Match, Lbr6Setup, Opponent, Shared};
use nlhe::{Action, Card};

/// Plays as `Hashed` and remembers the longest list of hands it was asked about, and how many in all.
struct Asked {
    inner: Hashed,
    most: AtomicUsize,
    all: AtomicUsize,
}

impl Strategy for Asked {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.inner.action_probs(public, hole, out);
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.most.fetch_max(hands.len(), Ordering::Relaxed);
        self.all.fetch_add(hands.len(), Ordering::Relaxed);
        self.inner.action_prob_for_range(public, action, hands, out);
    }
}

/// What it wins a deal from two players, and for each of them the longest list and all hands it asked about.
fn play(sample: Option<usize>) -> (Vec<f64>, Vec<(usize, usize)>) {
    let players: Vec<Arc<Asked>> = (1..=2).map(|salt| Arc::new(Asked { inner: Hashed { salt }, most: AtomicUsize::new(0), all: AtomicUsize::new(0) })).collect();
    let opponents: Vec<Opponent> = players.iter().enumerate().map(|(k, x)| Opponent::new(format!("place {k}"), Arc::clone(x) as Shared)).collect();
    let setup = Lbr6Setup::new(Lbr6Config::named("fcpa-all").unwrap(), opponents.iter().map(|x| Arc::clone(&x.strategy)).collect(), None);
    let setup = match sample {
        Some(hands) => setup.with_sample(0, hands),
        None => setup,
    };
    let mut arena = MatchConfig::new(&[0; 3], 60, 11).with_block(4);
    arena.threads = 1;
    arena.max_runouts = Some(200);
    let (_, rows, _) = run(&setup, &opponents, None, &Lbr6Match { arena, a6: false, by_line: false }).unwrap();
    let asked = players.iter().map(|x| (x.most.load(Ordering::Relaxed), x.all.load(Ordering::Relaxed))).collect();
    (rows.iter().map(|x| x.plain).collect(), asked)
}

#[test]
fn it_has_so_many_hands_of_that_one_player_in_mind_and_all_of_the_others() {
    let (whole, by_all) = play(None);
    assert_eq!(play(Some(1326)).0, whole, "every hand: LBR as it is defined");
    assert!(by_all.iter().all(|x| x.0 == 1225), "{by_all:?}");
    let (few, by_few) = play(Some(100));
    assert_eq!((by_few[0].0, by_few[1].0), (100, 1225), "place 0 only");
    assert!(by_few[0].1 * 10 < by_all[0].1 && by_few[1].1 * 2 > by_all[1].1, "{by_few:?} against {by_all:?}");
    assert_ne!(few, whole);
    assert_eq!(play(Some(100)).0, few, "the same hands again on the same deals");
}

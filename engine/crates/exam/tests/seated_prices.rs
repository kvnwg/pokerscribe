//! `exam::seated_prices`: two bots in one chair among players who are only asked, held against plain chips.

use std::sync::{Arc, Mutex};

use arena::{Agent, Player, View};
use council::agent::{Council, Fixed, Options};
use exam::forks::{Anew, Five, New, Remembers, Shared, Sums};
use exam::minds::Noted;
use exam::seated_prices::{Pricing, Says};
use exam::Kind;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

/// The toy file, but it calls with a part of what it would fold, before the flop too.
struct Calls(f64);

impl Strategy for Calls {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut file = ActionProbs::new();
        toy::Toy.chances(public, hole, &mut file);
        let more = self.0 * file.prob(Action::Fold);
        for &(action, p) in file.as_slice() {
            out.push(action, p + more * (f64::from(action == Action::Call) - f64::from(action == Action::Fold)));
        }
    }
}

fn says(s: impl Strategy + Send + Sync + 'static) -> New {
    let s: Shared = Arc::new(s);
    Arc::new(move || Box::new(Says(Arc::clone(&s))))
}

fn council() -> New {
    let fixed = Fixed { home: false, ..Fixed::salted(1) };
    let council = Arc::new(Council::new(Arc::new(toy::Toy), Options { fixed: Some(fixed), notes: true, gate: true, ..Options::default() }));
    Arc::new(move || Box::new(Noted::new(Arc::clone(&council))) as Box<dyn Remembers>)
}

fn pricing(bots: [New; 2], on: New, five: Five) -> Pricing {
    Pricing { plain: Arc::new(toy::Toy), bots, on, five, players: 1_316_601, seed: 1_321_009, hands: 50, deals: 20, leads: None }
}

fn rows(job: &Pricing, numbers: u64) -> Vec<Sums> {
    let mut rows: Vec<(u64, Sums)> = std::thread::scope(|s| {
        let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (k..numbers).step_by(4).map(|n| (n, job.row(n).unwrap().arms[0])).collect::<Vec<_>>())).collect();
        parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
    });
    rows.sort_by_key(|x| x.0);
    rows.into_iter().map(|x| x.1).collect()
}

fn read(rows: &[Sums], f: impl Fn(&Sums) -> f64) -> (f64, f64) {
    let x: Vec<f64> = rows.iter().map(f).collect();
    let (n, mean) = (x.len() as f64, x.iter().sum::<f64>() / x.len() as f64);
    (mean, (x.iter().map(|y| (y - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}

/// What the prices say is what the chips say, and far calmer.
fn agrees(job: &Pricing, numbers: u64, calmer: f64) {
    let rows = rows(job, numbers);
    let (worth, by) = read(&rows, |s| s.ways[1]);
    let (chips, off) = read(&rows, |s| s.chips);
    let (apart, error) = read(&rows, |s| s.ways[1] - s.chips);
    println!("prices {worth:.0} ± {by:.0}, chips {chips:.0} ± {off:.0}, apart {apart:.0} ± {error:.0}");
    assert!(worth.abs() > 5.0 * by, "there is something to see");
    assert!(apart.abs() < 3.5 * error, "the prices and the chips are apart");
    assert!(calmer * by < off, "{calmer} times calmer");
}

/// Where the first one plays and the second one plays on, the figure is exact, whoever sits there.
#[test]
fn the_prices_give_what_the_chips_give() {
    let small: Shared = Arc::new(toy::Toy);
    for five in [Five::Weak(Kind::Formula), Five::Weak(Kind::Amateur), Five::Weak(Kind::Learned), Five::Mixed(Kind::Amateur, 2, small)] {
        agrees(&Pricing { leads: Some(0), ..pricing([says(Calls(1.0)), says(toy::Toy)], says(toy::Toy), five) }, 1200, 1.2);
    }
}

/// By the coin, with a third one that plays on for both, as the exam uses it.
#[test]
fn by_the_coin_too() {
    agrees(&pricing([says(Calls(1.0)), says(toy::Toy)], says(Calls(0.5)), Five::Weak(Kind::Learned)), 1600, 2.0);
}

/// Without deals each bot plays its own session in chips: the same figure, and none at all between two that are one.
#[test]
fn each_alone_in_plain_chips() {
    let job = Pricing { deals: 0, ..pricing([says(Calls(1.0)), says(toy::Toy)], says(toy::Toy), Five::Weak(Kind::Learned)) };
    let (alone, off) = read(&rows(&job, 1600), |s| s.chips);
    let (worth, by) = read(&rows(&Pricing { deals: 20, leads: Some(0), ..job }, 400), |s| s.ways[1]);
    println!("alone {alone:.0} ± {off:.0}, prices {worth:.0} ± {by:.0}");
    assert!(alone.abs() > 5.0 * off && (alone - worth).abs() < 3.5 * off.hypot(by));
    let same = pricing([council(), council()], council(), Five::Weak(Kind::Formula));
    assert!(rows(&Pricing { deals: 0, ..same }, 4).iter().all(|s| s.chips == 0.0 && s.forks == 0 && s.decisions > 0));
}

#[test]
fn two_that_play_alike_read_exactly_zero() {
    for bot in [says(Calls(0.7)), council()] {
        for row in rows(&pricing([Arc::clone(&bot), bot], council(), Five::Weak(Kind::Formula)), 4) {
            assert!(row.decisions > 0 && row.forks == 0 && row.ways == [0.0; 3]);
        }
    }
}

/// A council knows here who sits where from one hand to the next. (Without the seats' names it took everybody for somebody new in every hand, and never left its file.)
#[test]
fn a_council_opens_in_the_course_of_a_session() {
    let mut job = pricing([council(), says(toy::Toy)], council(), Five::Weak(Kind::Formula));
    (job.hands, job.deals) = (150, 2);
    assert!(rows(&job, 4).iter().map(|s| s.forks).sum::<u64>() >= 20);
}

/// The same number gives the same row on every machine.
#[test]
fn a_row_can_be_played_again() {
    let job = || pricing([council(), says(toy::Toy)], council(), Five::Weak(Kind::Learned));
    let figures = |s: &Sums| (s.chips, s.ways, s.streets, s.decisions, s.forks);
    assert_eq!(rows(&job(), 4).iter().map(figures).collect::<Vec<_>>(), rows(&job(), 4).iter().map(figures).collect::<Vec<_>>());
}

#[test]
fn strong_players_alone_have_a_better_ruler() {
    assert!(pricing([council(), council()], council(), Five::Strong(Arc::new(toy::Toy))).row(0).is_err());
}

/// People with moods: the folk's open ones and `gut`'s.
fn moody() -> [Five; 2] {
    let folk = |number: u64| Ok(folk::persons(1_317_844, number, 5)?.into_iter().map(|p| Agent::of("still", p)).collect());
    let gut = |number: u64| Ok((0..5).map(|seat| Agent::of("gut", Anew(gut::Gut::new(gut::tables::traits(1_322_800, number, seat))))).collect());
    [Five::People(Arc::new(folk)), Five::People(Arc::new(gut))]
}

/// The folk and `gut` are priced as the exam's three kinds are: what the prices say is what the chips say.
#[test]
fn people_with_moods_are_priced_too() {
    for five in moody() {
        // Asking the folk is slow: fewer hands than above.
        agrees(&Pricing { leads: Some(0), hands: 20, deals: 10, ..pricing([says(Calls(1.0)), says(toy::Toy)], says(toy::Toy), five) }, 160, 1.2);
    }
}

#[test]
fn a_row_with_people_can_be_played_again() {
    for five in moody() {
        let job = || pricing([council(), says(toy::Toy)], council(), five.clone());
        let figures = |s: &Sums| (s.chips, s.ways, s.decisions, s.forks);
        assert_eq!(rows(&job(), 4).iter().map(figures).collect::<Vec<_>>(), rows(&job(), 4).iter().map(figures).collect::<Vec<_>>());
    }
}

/// Calls everything, and writes down what the table tells him.
#[derive(Clone)]
struct Listens(Arc<Mutex<Vec<(char, usize, i64)>>>);

impl Player for Listens {
    fn begin_session(&mut self, _: u64) {
        self.0.lock().unwrap().push(('s', 0, 0));
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        assert!(view.player_id(view.seat()).is_some(), "he has to know who sits where, or he has no evening");
        self.0.lock().unwrap().push(('b', view.seat(), 0));
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        view.check_or_call()
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.lock().unwrap().push(('e', view.seat(), view.net().unwrap()));
    }
}

/// Whoever has moods hears of each hand once, as it was played: not of the plain file's try at the same cards, nor of the deals of a price.
#[test]
fn moods_go_by_the_hands_that_are_played() {
    let heard = Arc::new(Mutex::new(vec![]));
    let five = {
        let heard = Arc::clone(&heard);
        Five::People(Arc::new(move |_| Ok((0..5).map(|_| Agent::of("listens", Listens(Arc::clone(&heard)))).collect())))
    };
    for (deals, evenings) in [(5, 1), (0, 2)] {
        heard.lock().unwrap().clear();
        let job = Pricing { deals, hands: 20, ..pricing([says(Calls(1.0)), says(toy::Toy)], says(toy::Toy), five.clone()) };
        job.row(0).unwrap();
        let heard = heard.lock().unwrap();
        assert_eq!(heard.len(), evenings * (5 + 20 * 10));
        for evening in heard.chunks(5 + 20 * 10) {
            assert!(evening[..5].iter().all(|x| x.0 == 's'));
            for hand in evening[5..].chunks(10) {
                assert_eq!(hand.iter().map(|x| (x.0, x.1)).collect::<Vec<_>>(), "bbbbbeeeee".chars().zip((1..=5).cycle()).collect::<Vec<_>>());
                // What the five win is what the seat that counts loses, and nobody can lose more than he sat down with.
                assert!(hand[5..].iter().map(|x| x.2).sum::<i64>().abs() <= 10_000);
            }
        }
    }
}

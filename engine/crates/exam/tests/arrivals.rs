//! People who leave and others who sit down (`exam::arrivals`), at the tables of `exam::forks` and of `exam::seated_prices`.

use std::sync::{Arc, Mutex};

use arena::{Agent, View};
use council::agent::{Council, Fixed, Options};
use exam::arrivals::Arrivals;
use exam::forks::{Arm, Five, Hands, Job, New, Plays, Remembers, Rivers, Shared, Sums};
use exam::minds::Noted;
use exam::seated_prices::{Pricing, Says};
use exam::Kind;
use nlhe::{Action, Street};

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

const SEED: u64 = 1_322_920;

/// A council that opens in the course of a session: one that asks for more certainty with every hand, or not.
fn council(shy: bool) -> New {
    let fixed = Fixed { home: false, ..Fixed::salted(1) };
    let council = Council::new(Arc::new(toy::Toy), Options { fixed: Some(fixed), notes: true, gate: true, hedge: if shy { 0.9 } else { 0.3 }, ..Options::default() });
    let council = Arc::new(council);
    Arc::new(move || Box::new(Noted::new(Arc::clone(&council))) as Box<dyn Remembers>)
}

fn file() -> New {
    let file: Shared = Arc::new(toy::Toy);
    Arc::new(move || Box::new(Says(Arc::clone(&file))))
}

fn folk() -> Five {
    Five::People(Arc::new(|number| Ok(folk::persons(1_317_858, number, 5)?.into_iter().map(|p| Agent::of("still", p)).collect())))
}

fn tables() -> [Five; 4] {
    let strong: Shared = Arc::new(toy::Toy);
    [Five::Weak(Kind::Formula), Five::Weak(Kind::Learned), Five::Mixed(Kind::Amateur, 2, strong), folk()]
}

fn job(arms: Vec<Arm>, five: Five, arrivals: Option<Arrivals>) -> Job {
    Job {
        plain: Arc::new(toy::Toy),
        arms,
        five,
        his: None,
        lone: false,
        players: 1_316_601,
        seed: SEED,
        hands: 60,
        stacks: arena::Stacks::Equal,
        own: None,
        chairs: 6,
        pairs: 5,
        ways: vec![Hands::Own],
        own_parts: 1,
        last_cards: 1,
        whole_from: 0.0,
        awake: true,
        until: Street::River,
        asked: None,
        side: 0,
        arrivals,
        pile: None,
        rivers: None,
        turns: None,
    }
}

fn two(plays: impl Fn([New; 2]) -> Plays) -> Arm {
    Arm { plays: plays([council(false), council(true)]), same_before_flop: false }
}

fn prices(five: Five, deals: usize, arrivals: Option<Arrivals>) -> Pricing {
    Pricing { plain: Arc::new(toy::Toy), bots: [council(false), file()], on: council(true), five, players: 1_316_601, seed: SEED, hands: 100, deals, leads: None, arrivals }
}

fn figures(s: &Sums) -> (i64, i64, u64, u64) {
    ((s.chips * 1e3).round() as i64, (s.ways[1] * 1e3).round() as i64, s.decisions, s.forks)
}

/// Every row without the word, as the engine of before gave it (8508c4eac, 31 December 2026), and the same rows if nobody ever leaves.
#[test]
fn without_arrivals_every_row_stays() {
    let mut out = vec![];
    for five in tables() {
        for arrivals in [None, Some(Arrivals::new(0.0).unwrap())] {
            let row = |job: Job| job.row(3).unwrap().arms.iter().map(figures).collect::<Vec<_>>();
            let mut all = row(job(vec![two(Plays::Apart), two(Plays::Versus)], five.clone(), arrivals));
            if !matches!(five, Five::People(_)) {
                all.extend([20, 0].map(|deals| figures(&prices(five.clone(), deals, arrivals).row(3).unwrap().arms[0])));
            }
            out.push(all);
        }
    }
    assert!(out.chunks(2).all(|x| x[0] == x[1]));
    let was: Vec<Vec<(i64, i64, u64, u64)>> = vec![
        vec![(0, 0, 78, 1), (400000, 0, 78, 1), (1282000, 7264294, 129, 10), (570000, 570000, 254, 6)],
        vec![(-200000, 208940, 88, 21), (0, 183676, 88, 14), (-818000, 3422793, 139, 12), (-128000, -128000, 273, 14)],
        vec![(0, 7596, 97, 2), (0, 7596, 97, 2), (2712000, 5229490, 139, 5), (8801000, 8801000, 285, 5)],
        vec![(0, -95039, 87, 24), (1000000, -91125, 87, 24)],
    ];
    assert_eq!(out.into_iter().step_by(2).collect::<Vec<_>>(), was);
}

type Seen = Arc<Mutex<Vec<Vec<u32>>>>;

/// Plays as the file and writes down who sits there: in every hand once when it ends, and they must be the people that it began with.
struct Looks(Seen, Vec<u32>);

fn ids(view: &View<'_>) -> Vec<u32> {
    (0..view.num_players()).map(|s| view.player_id(s).unwrap()).collect()
}

impl Remembers for Looks {
    fn begin_session(&mut self, _: u64) {}
    fn begin_hand(&mut self, view: &View<'_>) {
        self.1 = ids(view);
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        assert_eq!(ids(view), self.1);
        file()().chances(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        assert_eq!(ids(view), self.1);
        self.0.lock().unwrap().push(self.1.clone());
    }
    fn this_hand(&self) -> Option<Shared> {
        Some(Arc::new(toy::Toy))
    }
}

fn looks(seen: &Seen) -> New {
    let seen = Arc::clone(seen);
    Arc::new(move || Box::new(Looks(Arc::clone(&seen), vec![])))
}

/// One who has to be greeted before he plays, and is asked for by the number of his table.
struct Greeted(bool);

impl arena::Player for Greeted {
    fn begin_session(&mut self, _: u64) {
        self.0 = true;
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        assert!(self.0, "he has sat down");
        view.check_or_call()
    }
}

/// Every bot in our chair meets the same people in the same hands, at both rulers: us and the five of before, and in the place of whoever has left somebody with a number that nobody had.
#[test]
fn everybody_meets_the_same_people() {
    let often = Arrivals::new(0.05).unwrap();
    let mut next = 6;
    let mut now: Vec<u32> = (0..6).collect();
    let mut meant = vec![];
    for k in 0..60 {
        for who in often.before(SEED, 3, k, &mut next) {
            now[who.chair + 1] = who.id;
        }
        meant.push(now.clone());
    }
    assert!(next > 12 && meant[0] == [0, 1, 2, 3, 4, 5]);
    for five in tables() {
        let seen: [Seen; 6] = Default::default();
        let arm = |plays| Arm { plays, same_before_flop: false };
        let arms = vec![arm(Plays::Apart([looks(&seen[0]), looks(&seen[1])])), arm(Plays::Versus([looks(&seen[2]), looks(&seen[3])])), arm(Plays::Remembers(looks(&seen[4])))];
        job(arms, five.clone(), Some(often)).row(3).unwrap();
        assert!(seen[..5].iter().all(|x| *x.lock().unwrap() == meant));
        for deals in [5, 0] {
            let seen: [Seen; 3] = Default::default();
            let mut table = prices(five.clone(), deals, Some(often));
            (table.hands, table.bots, table.on) = (60, [looks(&seen[0]), looks(&seen[1])], looks(&seen[2]));
            table.row(3).unwrap();
            assert!(seen[..if deals > 0 { 3 } else { 2 }].iter().all(|x| *x.lock().unwrap() == meant));
        }
    }
}

/// Whoever comes is somebody else, from a table number of his own, and he is greeted like the first ones.
#[test]
fn somebody_new_sits_there() {
    let asked: Arc<Mutex<Vec<u64>>> = Default::default();
    let five = || {
        let asked = Arc::clone(&asked);
        Five::People(Arc::new(move |number| {
            asked.lock().unwrap().push(number);
            Ok((0..5).map(|_| Agent::new("greeted", || Box::new(Greeted(false)))).collect())
        }))
    };
    let often = Arrivals::new(0.05).unwrap();
    let mut next = 6;
    let come: usize = (0..60).map(|k| often.before(SEED, 3, k, &mut next).len()).sum();
    let mut table = prices(five(), 5, Some(often));
    table.hands = 60;
    let runs: [&dyn Fn(); 2] = [&|| drop(job(vec![two(Plays::Apart)], five(), Some(often)).row(3).unwrap()), &|| drop(table.row(3).unwrap())];
    for run in runs {
        run();
        let mut numbers = std::mem::take(&mut *asked.lock().unwrap());
        assert!(numbers.len() == 1 + come && numbers[0] == 3 && numbers[1..].iter().all(|n| *n > 1 << 60));
        numbers.sort();
        numbers.dedup();
        assert_eq!(numbers.len(), 1 + come);
    }
    // At a weak table the chips of the first people are what they were until somebody leaves, and then they aren't.
    let file = |arrivals| job(vec![], Five::Weak(Kind::Formula), arrivals).row(3).unwrap().file;
    assert_ne!(file(None), file(Some(often)));
}

/// Where a figure would open books that aren't there, or five bots would have to be made anew, it isn't played.
#[test]
fn what_it_isnt_for() {
    let some = Some(Arrivals::new(0.01).unwrap());
    let with = |change: &dyn Fn(&mut Job)| {
        let mut job = job(vec![two(Plays::Apart)], Five::Weak(Kind::Formula), some);
        change(&mut job);
        job.row(0).is_err()
    };
    assert!(with(&|x| x.ways = Hands::WAYS.to_vec()));
    assert!(with(&|x| x.lone = true));
    assert!(with(&|x| x.five = Five::Bot(Arc::new(Arm { plays: Plays::Remembers(council(false)), same_before_flop: false }))));
}

/// A river that is worked out whole asks the one who sits there now.
#[test]
fn a_whole_river_with_somebody_new() {
    let mut table = job(vec![two(Plays::Versus)], Five::Weak(Kind::Learned), Some(Arrivals::new(0.05).unwrap()));
    table.rivers = Some(Rivers { draws: 8, rare: 0.01 });
    let row = table.row(3).unwrap();
    assert!(row.arms[0].odd == 0 && row.arms[0].decisions > 0);
}

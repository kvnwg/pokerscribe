//! The abstraction errors of ROADMAP S0.3 (`bank::errors`) on small hand-built spots: how
//! an off-menu bet is read, how an answer moves to the real bet, and each student solve
//! against what it must give where the answer is known without it.
//!
//! - A student that ties nothing (every hand its own bucket) is the reference's own solve:
//!   the same game, the same iterations, the same loss.
//! - Facing an all-in on the river, the hero's answer ends the hand, so the tied student
//!   must find the best play by bucket: its loss is the decision-local bound
//!   (`bucket_bound`), which checks the weights the tie uses.
//! - Facing an all-in, every menu has fold and call alone: the menu student is the
//!   reference.

use std::sync::Arc;

use abstract_game::{Bucketer, Street, TableMenus};
use bank::errors::{self, attributes, faced_raise, reading, translate_action, Context, RULES};
use bank::spot::{hand_name, SeatRange, Source, Table};
use bank::{Class, Settings, Spot};
use lbr::{card_mask, combo_cards, combo_index, NUM_COMBOS};
use nlhe::cards::rank_of;
use nlhe::{parse_card, Action, Card, Rng};

fn board(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap())
        .collect()
}

/// About `n` hands the board leaves, weights 0.05 to 1.05 (seeded).
fn random_range(seed: u64, n: usize, dead: u64) -> Vec<f64> {
    let mut rng = Rng::new(seed);
    let mut w = vec![0.0; NUM_COMBOS];
    let mut placed = 0;
    while placed < n {
        let c = rng.below(NUM_COMBOS as u64) as usize;
        let [a, b] = combo_cards(c);
        if w[c] == 0.0 && dead & ((1 << a) | (1 << b)) == 0 {
            w[c] = 0.05 + (rng.below(1001) as f64) / 1000.0;
            placed += 1;
        }
    }
    w
}

fn seat_range(seat: usize, w: &[f64]) -> SeatRange {
    SeatRange {
        seat,
        weights: (0..NUM_COMBOS)
            .filter(|&c| w[c] > 0.0)
            .map(|c| (hand_name(c), w[c]))
            .collect(),
    }
}

fn spot(actions: &str, board: &str, hero: usize, ranges: Vec<SeatRange>) -> Spot {
    Spot {
        id: "test".into(),
        class: Class::OffTree,
        note: String::new(),
        source: Source {
            agent: "test".into(),
            seats: vec![],
            seed: 0,
            hand: 0,
        },
        table: Table {
            stacks: vec![10_000; 6],
            small_blind: 50,
            big_blind: 100,
            ante: 0,
            button: 0,
        },
        actions: actions.split_whitespace().map(String::from).collect(),
        board: board.into(),
        hero,
        ranges,
        recorded: None,
        reference: None,
        menu: None,
    }
}

/// Hands by the rank of their higher card: 13 buckets on every board.
struct HighCard;

impl Bucketer for HighCard {
    fn num_buckets(&self, _: Street) -> u64 {
        13
    }
    fn bucket(&self, hole: [Card; 2], _: &[Card]) -> u64 {
        rank_of(hole[0]).max(rank_of(hole[1])) as u64
    }
}

/// Every hand its own bucket.
struct Alone;

impl Bucketer for Alone {
    fn num_buckets(&self, _: Street) -> u64 {
        NUM_COMBOS as u64
    }
    fn bucket(&self, hole: [Card; 2], _: &[Card]) -> u64 {
        combo_index(hole[0], hole[1]) as u64
    }
}

fn context(buckets: Arc<dyn Bucketer + Send + Sync>, only: &[&str]) -> Context {
    Context {
        settings: Settings {
            multi_stages: vec![10_000, 20_000],
            threads: 2,
            ..Settings::default()
        },
        menu: TableMenus::by_name("six-lean").unwrap(),
        buckets,
        only: only.iter().map(|s| s.to_string()).collect(),
        turn_max_iterations: None,
    }
}

fn lean() -> TableMenus {
    TableMenus::by_name("six-lean").unwrap()
}

/// Heads-up on the river, the button raised and the big blind called (a pot of 550): the
/// big blind (seat 2) bets `bet`, the button (seat 0) to act.
fn facing_a_river_bet(bet: u32) -> Spot {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    spot(
        &format!("f f f r250 f c x x x x r{bet}"),
        "Kh 8d 5c Qs 2h",
        0,
        vec![
            seat_range(0, &random_range(11, 90, dead)),
            seat_range(2, &random_range(12, 80, dead)),
        ],
    )
}

#[test]
fn an_off_menu_bet_is_read_between_the_menu_sizes_around_it() {
    // Six-lean's first bet heads-up after the flop: half the pot, the pot, 1.5 pots, all in.
    let s = facing_a_river_bet(413);
    let replay = s.replay().unwrap();
    let f = faced_raise(&replay, &lean()).expect("a bet faced");
    assert_eq!(f.menu_raises, [275, 550, 825, 9750]);
    assert!(!f.on_menu);
    let a = attributes(&replay, &lean());
    assert_eq!(a.stratum, "r2-raised-off");
    assert_eq!(a.faced, Some(0.7509));
    for rules in RULES {
        let r = reading(&f, rules);
        assert_eq!(r.len(), 2, "{}: {r:?}", rules.name);
        assert_eq!((r[0].0, r[1].0), (275, 550), "{}", rules.name);
        assert!((r[0].1 + r[1].1 - 1.0).abs() < 1e-12);
        // The pseudo-harmonic mapping of 0.75 between 0.5 and 1: (B - x)(1 + A) / ((B - A)(1 + x)).
        let want = (1.0 - 413.0 / 550.0) * 1.5 / (0.5 * (1.0 + 413.0 / 550.0));
        assert!((r[0].1 - want).abs() < 1e-9, "{} {want}", r[0].1);
    }
}

#[test]
fn a_bet_on_the_menu_is_on_the_tree() {
    for bet in [275, 278, 550, 9750] {
        let replay = facing_a_river_bet(bet).replay().unwrap();
        let f = faced_raise(&replay, &lean()).unwrap();
        assert!(f.on_menu, "{bet}");
        assert_eq!(attributes(&replay, &lean()).status, "on", "{bet}");
    }
    // Beyond the tolerance (1% of the pot after calling): off.
    let replay = facing_a_river_bet(290).replay().unwrap();
    assert!(!faced_raise(&replay, &lean()).unwrap().on_menu);
    // Facing nothing: on, no bet.
    let s = spot(
        "f f f r250 f c x x x x",
        "Kh 8d 5c Qs 2h",
        2,
        facing_a_river_bet(300).ranges,
    );
    let replay = s.replay().unwrap();
    assert!(faced_raise(&replay, &lean()).is_none());
    let a = attributes(&replay, &lean());
    assert_eq!((a.status.as_str(), a.facing, a.faced), ("on", false, None));
}

#[test]
fn the_two_rules_read_a_large_bet_apart() {
    // Two pots: Mark 3 reads it between 1.5 pots and all in; Route L never reads a bet that
    // isn't all in as all in, so 1.5 pots.
    let f = faced_raise(&facing_a_river_bet(1100).replay().unwrap(), &lean()).unwrap();
    let mark3 = reading(&f, RULES[0]);
    assert_eq!(mark3.len(), 2);
    assert_eq!((mark3[0].0, mark3[1].0), (825, 9750));
    assert_eq!(reading(&f, RULES[1]), [(825, 1.0)]);
    // A bet that leaves 750 behind with a pot of 18,550 called commits the bettor: Route L
    // reads it as all in; Mark 3 still between.
    let f = faced_raise(&facing_a_river_bet(9000).replay().unwrap(), &lean()).unwrap();
    assert_eq!(reading(&f, RULES[1]), [(9750, 1.0)]);
    let mark3 = reading(&f, RULES[0]);
    assert_eq!((mark3[0].0, mark3[1].0), (825, 9750));
    assert!(mark3[1].1 > 0.9, "{mark3:?}");
    // All in is all in for both.
    let f = faced_raise(&facing_a_river_bet(9750).replay().unwrap(), &lean()).unwrap();
    for rules in RULES {
        assert_eq!(reading(&f, rules), [(9750, 1.0)]);
    }
}

#[test]
fn an_answer_moves_to_the_real_bet_by_its_share_of_the_pot() {
    let real = facing_a_river_bet(413).replay().unwrap().at;
    let mapped = facing_a_river_bet(275).replay().unwrap().at;
    for a in [Action::Fold, Action::Call] {
        assert_eq!(translate_action(&mapped, &real, a), a);
    }
    // All in stays all in.
    assert_eq!(
        translate_action(&mapped, &real, Action::RaiseTo(9750)),
        Action::RaiseTo(9750)
    );
    // A pot raise over 275 (the pot after calling is 1,100): to 1,375. Over 413 the pot
    // after calling is 1,376: to 1,789.
    assert_eq!(
        translate_action(&mapped, &real, Action::RaiseTo(1375)),
        Action::RaiseTo(1789)
    );
}

#[test]
fn a_student_that_ties_nothing_is_the_reference() {
    let mut s = facing_a_river_bet(413);
    // The big blind to act first on the river, nothing faced.
    s.actions.pop();
    s.hero = 2;
    let ctx = context(Arc::new(Alone), &["bucket"]);
    let (e, r) = errors::measure(&s, &ctx).unwrap();
    let b = e.bucket.as_ref().unwrap();
    assert_eq!(b.iterations, r.iterations);
    assert_eq!(e.bucket_bound, 0.0);
    // The reference's stored play is rounded; its loss with it.
    assert!(
        (b.loss - e.reference_loss).abs() < 2e-5,
        "{} against {}",
        b.loss,
        e.reference_loss
    );
    assert!(e.menu.is_none() && e.translation.is_none());
}

#[test]
fn facing_an_all_in_the_tied_student_plays_the_best_play_by_bucket() {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    let s = spot(
        "f f f r250 f c x x x x r300 r9750",
        "Kh 8d 5c Qs 2h",
        2,
        vec![
            seat_range(0, &random_range(2, 260, dead)),
            seat_range(2, &random_range(1, 220, dead)),
        ],
    );
    let ctx = context(Arc::new(HighCard), &[]);
    let (e, r) = errors::measure(&s, &ctx).unwrap();
    assert_eq!(r.actions, ["f", "c"]);
    assert_eq!(e.attributes.status, "on");
    assert!(e.translation.is_none());
    let bucket = e.bucket.as_ref().unwrap();
    assert!(
        e.bucket_bound > 0.001,
        "a tie that costs: {}",
        e.bucket_bound
    );
    assert!(
        (bucket.loss - e.bucket_bound).abs() < 0.02 * e.bucket_bound,
        "{} against the bound {}",
        bucket.loss,
        e.bucket_bound
    );
    let menu = e.menu.as_ref().unwrap();
    assert!(
        (menu.loss - e.reference_loss).abs() < 2e-5,
        "{} against {}",
        menu.loss,
        e.reference_loss
    );
}

#[test]
fn an_off_menu_bet_is_answered_through_each_reading() {
    let s = facing_a_river_bet(413);
    let ctx = context(Arc::new(HighCard), &["translation"]);
    let (e, _) = errors::measure(&s, &ctx).unwrap();
    let t = e.translation.as_ref().expect("off the menu");
    assert_eq!(t.size, 0.7509);
    let tos: Vec<u32> = t.neighbors.iter().map(|n| n.to).collect();
    assert_eq!(tos, [275, 550]);
    for n in &t.neighbors {
        assert!(n.student.loss > -1e-9, "{n:?}");
    }
    for (name, rule) in &t.rules {
        let mixed: f64 = rule
            .reading
            .iter()
            .map(|&(to, p)| {
                p * t
                    .neighbors
                    .iter()
                    .find(|n| n.to == to)
                    .unwrap()
                    .student
                    .loss_bb
            })
            .sum();
        assert!((mixed - rule.loss_bb).abs() < 1e-5, "{name}");
        assert!(rule.loss >= t.best - 1e-9, "{name}");
    }
    assert!(e.bucket.is_none() && e.menu.is_none());
}

/// Three-way on the river, facing an all-in and a call: the multiway solver's bucket keys
/// at the root find the best play by bucket too (sampled, so within a looser bar).
#[test]
fn three_way_facing_an_all_in_the_tied_student_plays_the_best_play_by_bucket() {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    let s = spot(
        "f f f r250 c c x x x x x x r9750 c",
        "Kh 8d 5c Qs 2h",
        0,
        vec![
            seat_range(0, &random_range(5, 120, dead)),
            seat_range(1, &random_range(6, 140, dead)),
            seat_range(2, &random_range(7, 150, dead)),
        ],
    );
    let ctx = context(Arc::new(HighCard), &["bucket", "menu"]);
    let (e, r) = errors::measure(&s, &ctx).unwrap();
    assert_eq!(r.actions, ["f", "c"]);
    assert_eq!(e.solver, "multi");
    let bucket = e.bucket.as_ref().unwrap();
    assert!(
        e.bucket_bound > 0.001,
        "a tie that costs: {}",
        e.bucket_bound
    );
    assert!(
        (bucket.loss - e.bucket_bound).abs() < 0.1 * e.bucket_bound,
        "{} against the bound {}",
        bucket.loss,
        e.bucket_bound
    );
    let menu = e.menu.as_ref().unwrap();
    assert!(menu.loss < 0.1 * e.bucket_bound + 1e-3, "{}", menu.loss);
}

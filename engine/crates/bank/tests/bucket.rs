//! The card-bucket error (`bank::bucket`) on a river spot solved with the bank's reference:
//! each hand in a bucket of its own costs nothing; one bucket for every hand, and a partition
//! of the hands into seven, cost what the values say (worked out here); only the menu's
//! actions count; and the check on the recorded play finds a partition that isn't the one
//! the recorded play was made with.

use bank::bucket::{bucket_error, RECORDED_TOLERANCE};
use bank::menu::{menu_error, summarize};
use bank::spot::{action_token, hand_name, parse_action, SeatRange, Source, Table};
use bank::{reference, Class, Recorded, Settings, Spot};
use lbr::{card_mask, combo_cards, combo_index, NUM_COMBOS};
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
    let top = w.iter().copied().fold(0.0, f64::max);
    SeatRange {
        seat,
        weights: (0..NUM_COMBOS)
            .filter(|&c| w[c] > 0.0)
            .map(|c| (hand_name(c), w[c] / top))
            .collect(),
    }
}

/// Seat 0 faces a bet of 300 into 550 on the river (two players), with `menu`, solved.
fn solved(menu: Vec<String>) -> Spot {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    let mut s = Spot {
        id: "bucket-test".into(),
        class: Class::OnTree,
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
        actions: "f f f r250 f c x x x x r300"
            .split_whitespace()
            .map(String::from)
            .collect(),
        board: "Kh 8d 5c Qs 2h".into(),
        hero: 0,
        ranges: vec![
            seat_range(0, &random_range(20, 150, dead)),
            seat_range(2, &random_range(21, 150, dead)),
        ],
        recorded: None,
        reference: None,
        menu: Some(menu),
    };
    let settings = Settings {
        threads: 2,
        ..Settings::default()
    };
    s.reference = Some(reference::solve(&s, &settings).unwrap());
    s
}

fn menu() -> Vec<String> {
    ["f", "c", "r990", "r9750"].map(String::from).to_vec()
}

/// The combo of a hole pair.
fn combo(hole: [Card; 2]) -> usize {
    combo_index(hole[0], hole[1])
}

/// The menu's columns among the reference's actions.
fn menu_columns(s: &Spot) -> Vec<usize> {
    let r = s.reference.as_ref().unwrap();
    let actions: Vec<Action> = r.actions.iter().map(|a| parse_action(a).unwrap()).collect();
    let menu = s.menu.as_ref().unwrap();
    (0..actions.len())
        .filter(|&a| menu.contains(&action_token(actions[a])))
        .collect()
}

/// The bucket error worked out from the values, for a partition given by `part`.
fn by_hand(s: &Spot, part: impl Fn(usize) -> usize) -> f64 {
    let r = s.reference.as_ref().unwrap();
    let cols = menu_columns(s);
    let mut exact = 0.0;
    let mut sums: std::collections::HashMap<usize, Vec<f64>> = Default::default();
    for h in &r.hands {
        let c = bank::spot::parse_hand(&h.hand).unwrap();
        exact += h.p
            * cols
                .iter()
                .map(|&a| h.q[a])
                .fold(f64::NEG_INFINITY, f64::max);
        let row = sums.entry(part(c)).or_insert_with(|| vec![0.0; cols.len()]);
        for (k, &a) in cols.iter().enumerate() {
            row[k] += h.p * h.q[a];
        }
    }
    let tied: f64 = sums
        .values()
        .map(|row| row.iter().copied().fold(f64::NEG_INFINITY, f64::max))
        .sum();
    exact - tied
}

#[test]
fn the_bucket_error_is_what_the_tie_costs_by_the_values() {
    let s = solved(menu());
    let r = s.reference.as_ref().unwrap();
    assert!(r.hands.len() > 50, "{} hands", r.hands.len());
    let pot = r.pot_bb;

    // Each hand alone: nothing.
    let alone = bucket_error(&s, |hole, _| combo(hole) as u64).unwrap();
    assert_eq!(alone.gap_bb, 0.0);
    assert_eq!(alone.buckets, r.hands.len());
    assert_eq!(alone.hands, r.hands.len());

    // One bucket for every hand.
    let one = bucket_error(&s, |_, _| 7).unwrap();
    let want = by_hand(&s, |_| 0);
    assert!(want > 0.0, "a bet faced: some hands fold, some call");
    assert!(
        (one.gap_bb - want).abs() < 1e-9,
        "{} against {want}",
        one.gap_bb
    );
    assert!((one.gap - want / pot).abs() < 1e-12);
    assert_eq!(one.buckets, 1);

    // Seven buckets: between the two.
    let seven = bucket_error(&s, |hole, _| (combo(hole) % 7) as u64).unwrap();
    let want7 = by_hand(&s, |c| c % 7);
    assert!(
        (seven.gap_bb - want7).abs() < 1e-9,
        "{} against {want7}",
        seven.gap_bb
    );
    assert!(seven.gap_bb > 0.0 && seven.gap_bb <= one.gap_bb + 1e-12);
    assert_eq!(seven.buckets, 7);

    // The board the bucket function is given is the decision's.
    let _ = bucket_error(&s, |_, b| {
        assert_eq!(b, board("Kh 8d 5c Qs 2h").as_slice());
        0
    })
    .unwrap();

    // The spot's description is the menu error's.
    let m = menu_error(&s).unwrap();
    assert_eq!(
        (one.street.as_str(), one.players, one.facing),
        ("river", 2, true)
    );
    assert_eq!(
        (
            m.street.as_str(),
            m.players,
            m.facing,
            m.pot_bb,
            m.value_drift
        ),
        (
            one.street.as_str(),
            one.players,
            one.facing,
            one.pot_bb,
            one.value_drift
        )
    );
    let groups = summarize(&[seven.as_menu_error()]);
    assert_eq!(groups[0].spots, 1);
    assert!((groups[0].mean_gap_bb - seven.gap_bb).abs() < 1e-12);
    println!(
        "bucket error: one bucket {:.3}% of the pot, seven {:.3}%",
        100.0 * one.gap,
        100.0 * seven.gap
    );
}

#[test]
fn only_the_menus_actions_count() {
    // A menu of fold and call only: tying hands that would raise off the menu costs
    // nothing more than the menu itself, whatever the reference's raises are worth.
    let s = solved(["f", "c"].map(String::from).to_vec());
    let got = bucket_error(&s, |hole, _| (combo(hole) % 5) as u64).unwrap();
    let want = by_hand(&s, |c| c % 5);
    assert!((got.gap_bb - want).abs() < 1e-9);
    let r = s.reference.as_ref().unwrap();
    let cols = menu_columns(&s);
    assert_eq!(cols.len(), 2);
    // Through all the reference's actions the tie would cost something else.
    let mut all = 0.0;
    let mut sums: std::collections::HashMap<usize, Vec<f64>> = Default::default();
    for h in &r.hands {
        let c = bank::spot::parse_hand(&h.hand).unwrap();
        all += h.p * h.q.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        let row = sums.entry(c % 5).or_insert_with(|| vec![0.0; h.q.len()]);
        for (a, q) in h.q.iter().enumerate() {
            row[a] += h.p * q;
        }
    }
    let tied_all: f64 = sums
        .values()
        .map(|row| row.iter().copied().fold(f64::NEG_INFINITY, f64::max))
        .sum();
    assert!(
        ((all - tied_all) - got.gap_bb).abs() > 1e-9,
        "the reference's raises must not enter: {} and {}",
        all - tied_all,
        got.gap_bb
    );
}

#[test]
fn the_check_finds_tables_that_are_not_the_recorded_plays() {
    let mut s = solved(menu());
    let r = s.reference.as_ref().unwrap();
    // A recorded play made with seven buckets: every hand of a bucket alike.
    let play_of = |c: usize| -> Vec<(String, f64)> {
        let x = (c % 7) as f64 / 10.0;
        vec![("f".into(), x), ("c".into(), 1.0 - x)]
    };
    let hands: Vec<usize> = r
        .hands
        .iter()
        .map(|h| bank::spot::parse_hand(&h.hand).unwrap())
        .collect();
    s.recorded = Some(Recorded {
        agent: "test".into(),
        play: hands.iter().map(|&c| (hand_name(c), play_of(c))).collect(),
    });
    let right = bucket_error(&s, |hole, _| (combo(hole) % 7) as u64).unwrap();
    assert_eq!(right.recorded_buckets, 7);
    assert_eq!(right.recorded_mismatch, 0);
    // Coarser tables (every hand one bucket of three) put unlike hands together.
    let wrong = bucket_error(&s, |hole, _| (combo(hole) % 3) as u64).unwrap();
    assert_eq!(wrong.recorded_buckets, 3);
    assert_eq!(wrong.recorded_mismatch, 3);
    // Finer tables don't: their buckets sit inside the recorded play's.
    let finer = bucket_error(&s, |hole, _| (combo(hole) % 14) as u64).unwrap();
    assert_eq!(finer.recorded_mismatch, 0);
    // A difference under the tolerance is the same chance.
    let mut near = s.clone();
    if let Some(rec) = near.recorded.as_mut() {
        rec.play[0].1[0].1 += RECORDED_TOLERANCE / 2.0;
    }
    assert_eq!(
        bucket_error(&near, |hole, _| (combo(hole) % 7) as u64)
            .unwrap()
            .recorded_mismatch,
        0
    );
    // Without a recorded play there is nothing to check.
    s.recorded = None;
    let none = bucket_error(&s, |hole, _| (combo(hole) % 7) as u64).unwrap();
    assert_eq!((none.recorded_buckets, none.recorded_mismatch), (0, 0));
    // Without its menu a spot has no bucket error (as no menu error).
    s.menu = None;
    assert!(bucket_error(&s, |_, _| 0).is_err());
}

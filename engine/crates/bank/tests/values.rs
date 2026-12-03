//! The reference's numbers against brute force, where a call ends the betting: the seat to
//! act faces an all-in, so calling is worth its showdown equity, worked out here hand by
//! hand over every hand the others hold (and every river card on the turn), card removal
//! included. Through both solvers and the whole path a bank spot takes: the hand replayed
//! from its actions, the street's earlier actions frozen (two players), the values moved to
//! the decision, each hand's chance at the decision.

use bank::evloss::{agent_loss, loss, read_action};
use bank::spot::{hand_name, parse_action, parse_hand, SeatRange, Source, Table};
use bank::{reference, Class, Settings, Spot};
use eval::Hand;
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Rng};

const BB: f64 = 100.0;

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

fn rank(hole: [Card; 2], board: &[Card]) -> u32 {
    let mut h = Hand::new();
    for &c in hole.iter().chain(board) {
        h = h.add(eval::Card::from_index(c).unwrap());
    }
    h.eval7().value() as u32
}

fn mask2(c: usize) -> u64 {
    let [a, b] = combo_cards(c);
    (1 << a) | (1 << b)
}

/// The reference's own play at the decision loses at most its NashConv there (a deviation
/// at one decision gains at most what a best response gains). The tests' solves are short
/// (the three-way one is far from converged): the values they check don't depend on it.
fn own_loss_within_nash_conv(r: &bank::Reference) {
    // The stored values are rounded to 1e-4 bb, which moves a loss by at most that.
    let own = bank::reference_loss(r);
    assert!(
        own <= r.nash_conv_bb + 1e-4,
        "{own} against {}",
        r.nash_conv_bb
    );
}

fn settings() -> Settings {
    Settings {
        multi_stages: vec![10_000, 20_000],
        threads: 2,
        ..Settings::default()
    }
}

/// Checks the reference's p and q against brute force: `deals(h)` lists every (weight,
/// chips won from the decision on when calling) the hand meets.
fn check(r: &bank::Reference, hero_w: &[f64], deals: impl Fn(usize) -> Vec<(f64, f64)>) {
    assert_eq!(r.actions, ["f", "c"], "facing an all-in: fold or call");
    let mut mass = vec![0.0; NUM_COMBOS];
    let mut call = vec![0.0; NUM_COMBOS];
    for c in 0..NUM_COMBOS {
        if hero_w[c] > 0.0 {
            for (w, v) in deals(c) {
                mass[c] += w;
                call[c] += w * v;
            }
        }
    }
    let total: f64 = (0..NUM_COMBOS).map(|c| hero_w[c] * mass[c]).sum();
    let mut p_sum = 0.0;
    for h in &r.hands {
        let c = parse_hand(&h.hand).unwrap();
        let q_call = call[c] / mass[c] / BB;
        assert!(
            h.q[0].abs() < 1e-9,
            "{}: folding is worth {}",
            h.hand,
            h.q[0]
        );
        assert!(
            (h.q[1] - q_call).abs() < 2e-4,
            "{}: call {} against {q_call} by brute force",
            h.hand,
            h.q[1]
        );
        let p = hero_w[c] * mass[c] / total;
        assert!((h.p - p).abs() < 1e-8, "{}: p {} against {p}", h.hand, h.p);
        p_sum += h.p;
    }
    assert!((p_sum - 1.0).abs() < 1e-6, "the chances add up to {p_sum}");
    let dealt = (0..NUM_COMBOS)
        .filter(|&c| hero_w[c] > 0.0 && mass[c] > 0.0)
        .count();
    assert_eq!(
        r.hands.len(),
        dealt,
        "every hand of the range that can be dealt"
    );
    // Always folding loses the call's value wherever calling is worth more.
    let fold: Vec<Vec<f64>> = r.hands.iter().map(|_| vec![1.0, 0.0]).collect();
    let want: f64 = r.hands.iter().map(|h| h.p * h.q[1].max(0.0)).sum();
    assert!((loss(r, &fold) - want).abs() < 1e-9);
}

/// Heads-up on the river (the button raised, the big blind called): the big blind bets,
/// the button raises all in; the big blind to act. The raise is frozen in the subgame.
#[test]
fn two_player_river_facing_an_all_in() {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    let hero_w = random_range(1, 220, dead);
    let villain_w = random_range(2, 260, dead);
    let s = spot(
        "f f f r250 f c x x x x r300 r9750",
        "Kh 8d 5c Qs 2h",
        2,
        vec![seat_range(0, &villain_w), seat_range(2, &hero_w)],
    );
    let r = reference::solve(&s, &settings()).unwrap();
    assert_eq!(r.solver, "subgame");
    // The pot if called: both stacks and the small blind; the call is 9,450.
    let deals = |h: usize| {
        let mine = rank(combo_cards(h), &b);
        (0..NUM_COMBOS)
            .filter(|&v| villain_w[v] > 0.0 && mask2(v) & mask2(h) == 0)
            .map(|v| {
                let theirs = rank(combo_cards(v), &b);
                let won = match mine.cmp(&theirs) {
                    std::cmp::Ordering::Greater => 20_050.0,
                    std::cmp::Ordering::Equal => 10_025.0,
                    std::cmp::Ordering::Less => 0.0,
                };
                (villain_w[v], won - 9_450.0)
            })
            .collect()
    };
    check(&r, &hero_w, deals);
    own_loss_within_nash_conv(&r);
}

/// The same on the turn: the river card is dealt after the call, each of the 44 left once.
#[test]
fn two_player_turn_facing_an_all_in() {
    let b = board("Kh 8d 5c Qs");
    let dead = card_mask(&b);
    let hero_w = random_range(3, 60, dead);
    let villain_w = random_range(4, 70, dead);
    let s = spot(
        "f f f r250 f c x x r300 r9750",
        "Kh 8d 5c Qs",
        2,
        vec![seat_range(0, &villain_w), seat_range(2, &hero_w)],
    );
    let r = reference::solve(&s, &settings()).unwrap();
    assert_eq!(r.solver, "subgame");
    let deals = |h: usize| {
        (0..NUM_COMBOS)
            .filter(|&v| villain_w[v] > 0.0 && mask2(v) & mask2(h) == 0)
            .map(|v| {
                let used = dead | mask2(h) | mask2(v);
                let mut won = 0.0;
                let mut rivers = 0.0;
                for river in 0..52u8 {
                    if used & (1 << river) != 0 {
                        continue;
                    }
                    let mut full = b.clone();
                    full.push(river);
                    let (mine, theirs) = (rank(combo_cards(h), &full), rank(combo_cards(v), &full));
                    won += match mine.cmp(&theirs) {
                        std::cmp::Ordering::Greater => 20_050.0,
                        std::cmp::Ordering::Equal => 10_025.0,
                        std::cmp::Ordering::Less => 0.0,
                    };
                    rivers += 1.0;
                }
                assert_eq!(rivers, 44.0);
                (villain_w[v], won / rivers - 9_450.0)
            })
            .collect()
    };
    check(&r, &hero_w, deals);
}

/// Three-way on the river (the button raised, both blinds called): the small blind bets all
/// in, the big blind calls; the button to act. The multiway solver, from the decision.
#[test]
fn three_way_river_facing_an_all_in() {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    let hero_w = random_range(5, 120, dead);
    let sb_w = random_range(6, 140, dead);
    let bb_w = random_range(7, 150, dead);
    let s = spot(
        "f f f r250 c c x x x x x x r9750 c",
        "Kh 8d 5c Qs 2h",
        0,
        vec![
            seat_range(0, &hero_w),
            seat_range(1, &sb_w),
            seat_range(2, &bb_w),
        ],
    );
    let r = reference::solve(&s, &settings()).unwrap();
    assert_eq!(r.solver, "multi");
    let deals = |h: usize| {
        let mine = rank(combo_cards(h), &b);
        let mut out = Vec::new();
        for x in (0..NUM_COMBOS).filter(|&x| sb_w[x] > 0.0 && mask2(x) & mask2(h) == 0) {
            for y in
                (0..NUM_COMBOS).filter(|&y| bb_w[y] > 0.0 && mask2(y) & (mask2(h) | mask2(x)) == 0)
            {
                let best = rank(combo_cards(x), &b).max(rank(combo_cards(y), &b));
                let won = if mine > best {
                    30_000.0
                } else if mine == best {
                    let tied = 1
                        + (rank(combo_cards(x), &b) == mine) as u32
                        + (rank(combo_cards(y), &b) == mine) as u32;
                    30_000.0 / tied as f64
                } else {
                    0.0
                };
                out.push((sb_w[x] * bb_w[y], won - 9_750.0));
            }
        }
        out
    };
    check(&r, &hero_w, deals);
    own_loss_within_nash_conv(&r);
    // Both others are all in: the hero decides alone, so its play is the best action of
    // each hand up to sampling noise (before PR #133 external sampling left a lone player's
    // average uniform, a fifth of the pot lost here: the reference reads its current
    // strategy, which was right before the fix and is after it).
    let own = bank::reference_loss(&r) / r.pot_bb;
    assert!(
        own < 0.002,
        "a lone decider's reference loses {own} of the pot"
    );
    assert!(r.teacher_error < 0.002, "teacher error {}", r.teacher_error);
}

/// An agent is asked through `lbr::Strategy` for each hand: always calling there loses what
/// folding the hands worth less than 0 would have saved, exactly.
#[test]
fn an_agent_is_scored_hand_by_hand() {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    let hero_w = random_range(8, 200, dead);
    let villain_w = random_range(9, 200, dead);
    let mut s = spot(
        "f f f r250 f c x x x x r300 r9750",
        "Kh 8d 5c Qs 2h",
        2,
        vec![seat_range(0, &villain_w), seat_range(2, &hero_w)],
    );
    let r = reference::solve(&s, &settings()).unwrap();
    let want: f64 = r.hands.iter().map(|h| h.p * (-h.q[1]).max(0.0)).sum();
    let pot = r.pot_bb;
    s.reference = Some(r);
    let l = agent_loss(&s, &lbr::AlwaysCall).unwrap();
    assert!((l.bb - want).abs() < 1e-9, "{} against {want}", l.bb);
    assert!((l.share - want / pot).abs() < 1e-12);
    assert_eq!(l.mapped, 0.0);
}

/// Where the seat to act may raise, the decision also offers the bank's sizes, and a raise
/// the reference lacks is read as the nearest, counted as mapped when further than the
/// tolerance.
#[test]
fn raises_are_read_onto_the_reference() {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    let s = spot(
        "f f f r250 f c x x x x r300",
        "Kh 8d 5c Qs 2h",
        0,
        vec![
            seat_range(0, &random_range(10, 150, dead)),
            seat_range(2, &random_range(11, 150, dead)),
        ],
    );
    let replay = s.replay().unwrap();
    let r = reference::solve(&s, &settings()).unwrap();
    let actions: Vec<Action> = r.actions.iter().map(|a| parse_action(a).unwrap()).collect();
    // Pot 850 at the decision (550 before the bet, 300 bet), 300 to call: 1,150 after
    // calling. The decision's sizes: 0.33 to 2 pots after calling over the bet, and all in.
    for share in reference::DECISION_SIZES {
        let to = (300.0 + share * 1150.0f64).round() as u32;
        assert!(
            actions.contains(&Action::RaiseTo(to)),
            "{to} in {actions:?}"
        );
    }
    assert!(actions.contains(&Action::RaiseTo(9_750)));
    assert_eq!(
        read_action(&replay.at, &actions, Action::Fold),
        Some((0, false))
    );
    // 1% of 1,150 is 12 chips: 10 away is the same size, 100 away is mapped.
    let half = 300 + (0.5f64 * 1150.0).round() as u32;
    let i = actions
        .iter()
        .position(|&a| a == Action::RaiseTo(half))
        .unwrap();
    assert_eq!(
        read_action(&replay.at, &actions, Action::RaiseTo(half + 10)),
        Some((i, false))
    );
    assert_eq!(
        read_action(&replay.at, &actions, Action::RaiseTo(half + 60)),
        Some((i, true))
    );
    // Every hand's values: folding is worth 0, the reference's own play loses at most about
    // its NashConv.
    for h in &r.hands {
        assert_eq!(h.q[0], 0.0);
    }
    own_loss_within_nash_conv(&r);
}

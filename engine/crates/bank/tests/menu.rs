//! The menu error (`bank::menu`) on a river spot solved with the bank's reference: a size
//! of the menu that no decision size is near is valued as itself, the menu error is each
//! hand's best value less its best value on the menu (worked out here from the values), its
//! credit adds up to it, and a menu with every action of the reference costs nothing.

use bank::menu::{menu_error, size_label, summarize};
use bank::spot::{action_token, hand_name, parse_action, SeatRange, Source, Table};
use bank::{reference, Class, Settings, Spot};
use lbr::{card_mask, combo_cards, NUM_COMBOS};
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

/// Seat 0 faces a bet of 300 into 550 on the river (two players), with `menu`.
fn spot(menu: Option<Vec<String>>) -> Spot {
    let b = board("Kh 8d 5c Qs 2h");
    let dead = card_mask(&b);
    Spot {
        id: "menu-test".into(),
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
            seat_range(0, &random_range(10, 150, dead)),
            seat_range(2, &random_range(11, 150, dead)),
        ],
        recorded: None,
        reference: None,
        menu,
    }
}

fn settings() -> Settings {
    Settings {
        threads: 2,
        ..Settings::default()
    }
}

#[test]
fn the_menu_error_is_the_value_the_reference_finds_off_the_menu() {
    // Pot 1,150 after calling: 0.6 pots over the bet is 990, no decision size (680, 875,
    // 1,163, ...) within the tolerance of it.
    let menu: Vec<String> = ["f", "c", "r990", "r9750"].map(String::from).to_vec();
    let mut s = spot(Some(menu.clone()));
    let replay = s.replay().unwrap();
    let r = reference::solve(&s, &settings()).unwrap();
    let actions: Vec<Action> = r.actions.iter().map(|a| parse_action(a).unwrap()).collect();
    for token in &menu {
        let a = parse_action(token).unwrap();
        assert!(
            actions.contains(&a),
            "the menu's {token} in {:?}",
            r.actions
        );
    }
    assert!(r.actions.len() > menu.len(), "the reference has more sizes");
    let on_menu: Vec<bool> = actions
        .iter()
        .map(|&a| menu.contains(&action_token(a)))
        .collect();
    let mut want = 0.0;
    let mut off = 0.0;
    for h in &r.hands {
        let best = h.q.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        let best_menu = (0..actions.len())
            .filter(|&a| on_menu[a])
            .map(|a| h.q[a])
            .fold(f64::NEG_INFINITY, f64::max);
        want += h.p * (best - best_menu);
        off += h.p
            * (0..actions.len())
                .filter(|&a| !on_menu[a])
                .map(|a| h.play[a])
                .sum::<f64>();
    }
    let pot = r.pot_bb;
    s.reference = Some(r);
    let m = menu_error(&s).unwrap();
    assert!(
        (m.gap_bb - want).abs() < 1e-9,
        "{} against {want}",
        m.gap_bb
    );
    assert!((m.gap - want / pot).abs() < 1e-12);
    assert!((m.off_menu_play - off).abs() < 1e-9);
    let credited: f64 = m.credit.values().sum();
    assert!(
        (credited - m.gap).abs() < 1e-12,
        "{credited} against {}",
        m.gap
    );
    assert!(
        m.credit.keys().all(|k| !m.menu.contains(k)),
        "no gap is credited to a size of the menu: {:?}",
        m.credit
    );
    assert_eq!(m.menu, ["fold", "call", "raise 0.60", "all-in"]);
    assert_eq!(size_label(&replay.at, Action::RaiseTo(990)), "raise 0.60");
    assert!(m.facing && m.players == 2 && m.street == "river");
    let groups = summarize(std::slice::from_ref(&m));
    assert_eq!(groups[0].name, "all");
    assert_eq!(groups[0].spots, 1);
    assert!((groups[0].mean_gap_bb - m.gap_bb).abs() < 1e-12);
    println!(
        "menu error {:.3}% of the pot, the reference off the menu {:.1}%, credit {:?}",
        100.0 * m.gap,
        100.0 * m.off_menu_play,
        m.credit
    );
}

#[test]
fn a_menu_with_every_action_of_the_reference_costs_nothing() {
    let mut s = spot(None);
    let r = reference::solve(&s, &settings()).unwrap();
    s.menu = Some(r.actions.clone());
    s.reference = Some(r);
    let m = menu_error(&s).unwrap();
    assert_eq!(m.gap_bb, 0.0);
    assert!(m.credit.is_empty());
    assert!(m.off_menu_play.abs() < 1e-12);
    // Without its menu (the blueprint off its tree) a spot has no menu error.
    s.menu = None;
    assert!(menu_error(&s).is_err());
}

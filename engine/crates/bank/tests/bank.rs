//! The spot bank's own checks (`data/spot_bank`, README.md there): every stored spot replays
//! to its decision with the ranges of the seats in the hand, its reference is consistent,
//! the play it was found with is a mistake clear of the tolerance, an agent asked at the
//! decision is scored as the recorded play is, and references come back when solved again
//! (the quickest two-player river spot of each class here; the quickest turn and three-way
//! river spot of each class in the slow test, `--ignored`, which CI runs nightly; the rest by
//! hand with `bank solve`, as `docs/research/runs/s0/spot_bank.md` says).

use std::collections::{BTreeMap, HashSet};

use bank::bank::{bank_dir, load, street_letter};
use bank::reference::value_drift;
use bank::spot::{parse_board, parse_hand};
use bank::{agent_loss, recorded_loss, reference_loss, Class, Reference, Settings, Spot};
use lbr::card_mask;
use nlhe::Street;

fn spots() -> Vec<Spot> {
    let spots = load(&bank_dir()).unwrap();
    assert!(spots.len() >= 40, "the bank holds {} spots", spots.len());
    spots
}

fn reference(spot: &Spot) -> &Reference {
    spot.reference
        .as_ref()
        .expect("a bank spot has its reference")
}

fn index() -> serde_json::Value {
    let text = std::fs::read_to_string(bank_dir().join("index.json")).unwrap();
    serde_json::from_str(&text).unwrap()
}

#[test]
fn every_spot_replays_to_its_decision_with_the_ranges_of_the_seats_in_the_hand() {
    for spot in spots() {
        let id = &spot.id;
        let replay = spot.replay().unwrap();
        assert!(
            matches!(spot.street(), Street::Turn | Street::River),
            "{id}: a turn or river spot"
        );
        assert_eq!(
            replay.at.street(),
            spot.street(),
            "{id}: the board's street"
        );
        let in_hand: Vec<usize> = (0..replay.config.num_players())
            .filter(|&s| replay.at.active_mask() & (1 << s) != 0)
            .collect();
        let with_range: Vec<usize> = spot.ranges.iter().map(|r| r.seat).collect();
        assert_eq!(
            with_range, in_hand,
            "{id}: a range for each seat in the hand"
        );
        assert!(
            in_hand.contains(&spot.hero),
            "{id}: the hero is in the hand"
        );
        let board = card_mask(&parse_board(&spot.board).unwrap());
        for r in &spot.ranges {
            assert!(
                !r.weights.is_empty(),
                "{id}: seat {}'s range is empty",
                r.seat
            );
            let mut seen = HashSet::new();
            let mut top: f64 = 0.0;
            for (h, w) in &r.weights {
                let c = parse_hand(h).unwrap();
                assert!(seen.insert(c), "{id}: {h} twice in seat {}'s range", r.seat);
                assert!(*w > 0.0 && *w <= 1.0, "{id}: {h} weighs {w}");
                let [a, b] = lbr::combo_cards(c);
                assert_eq!(
                    card_mask(&[a, b]) & board,
                    0,
                    "{id}: {h} holds a board card"
                );
                top = top.max(*w);
            }
            assert_eq!(
                top, 1.0,
                "{id}: seat {}'s range is scaled to a top of 1",
                r.seat
            );
        }
    }
}

#[test]
fn references_are_consistent() {
    for spot in spots() {
        let id = &spot.id;
        let r = reference(&spot);
        assert_eq!(
            r.tolerance,
            bank::tolerance(r.teacher_error),
            "{id}: the tolerance"
        );
        assert!(r.tolerance >= 0.005, "{id}");
        assert!(r.value_drift >= 0.0 && r.value_drift.is_finite(), "{id}");
        let k = r.actions.len();
        assert!(k >= 2, "{id}: a decision has a choice");
        let p: f64 = r.hands.iter().map(|h| h.p).sum();
        assert!((p - 1.0).abs() < 1e-6, "{id}: the chances add up to {p}");
        for h in &r.hands {
            assert_eq!(h.q.len(), k, "{id}: {}'s values", h.hand);
            assert_eq!(h.play.len(), k, "{id}: {}'s play", h.hand);
            let s: f64 = h.play.iter().sum();
            assert!(
                (s - 1.0).abs() <= 1e-3,
                "{id}: {}'s play adds up to {s}",
                h.hand
            );
        }
        // The reference's own play at the decision loses no more than its NashConv (both
        // a deal from the decision on). The stored figures are rounded (values to 1e-4 bb,
        // the play to 1e-4, chances to 1e-9, NashConv to 1e-6 bb), and the loss read from
        // them can be over the exact one by at most what that rounding moves, hand by hand:
        // half a unit of play on each action times its gap, half a unit of value on the
        // best action and on the play's, half a unit of chance times the largest gap.
        let own = reference_loss(r);
        let rounding: f64 = r
            .hands
            .iter()
            .map(|h| {
                let best = h.q.iter().copied().fold(f64::NEG_INFINITY, f64::max);
                let gaps: f64 = h.q.iter().map(|q| best - q).sum();
                let widest = h.q.iter().map(|q| best - q).fold(0.0, f64::max);
                let play: f64 = h.play.iter().sum();
                h.p * (5e-5 * gaps + 1e-4 * play) + 5e-10 * widest
            })
            .sum();
        assert!(
            own <= r.nash_conv_bb + 5e-7 + rounding,
            "{id}: the reference loses {own} bb at its own decision, NashConv {} (rounding {rounding})",
            r.nash_conv_bb
        );
        assert!(
            r.pruned >= 0.0 && r.pruned < 0.01,
            "{id}: {} pruned",
            r.pruned
        );
    }
}

#[test]
fn the_play_each_spot_was_found_with_is_a_mistake_clear_of_the_tolerance() {
    let spots = spots();
    let index = index();
    // The index lists the spots in the order the build kept them, stratum by stratum.
    let rows: BTreeMap<&str, &serde_json::Value> = index["spots"]
        .as_array()
        .unwrap()
        .iter()
        .map(|row| (row["id"].as_str().unwrap(), row))
        .collect();
    assert_eq!(
        rows.len(),
        index["spots"].as_array().unwrap().len(),
        "the index lists each spot once"
    );
    assert_eq!(rows.len(), spots.len(), "the index lists every spot");
    let mut per_stratum: BTreeMap<String, u64> = BTreeMap::new();
    for spot in &spots {
        let id = &spot.id;
        let row = rows
            .get(id.as_str())
            .unwrap_or_else(|| panic!("{id}: not in the index"));
        let r = reference(spot);
        let loss = recorded_loss(spot).unwrap();
        assert!(
            loss.share > r.tolerance + 2.0 * r.value_drift,
            "{id}: the recorded play loses {:.4}% of the pot, tolerance {:.4}%, drift {:.4}%",
            100.0 * loss.share,
            100.0 * r.tolerance,
            100.0 * r.value_drift
        );
        let stored = row["recorded_loss"].as_f64().unwrap();
        assert!(
            (loss.share - stored).abs() <= 1e-6,
            "{id}: the index's loss"
        );
        let name = format!(
            "{}:{}{}",
            spot.class.name(),
            street_letter(spot.street()),
            spot.players()
        );
        assert_eq!(
            row["class"].as_str().unwrap(),
            spot.class.name(),
            "{id}: the index's class"
        );
        *per_stratum.entry(name).or_default() += 1;
    }
    for st in index["strata"].as_array().unwrap() {
        let name = st["stratum"].as_str().unwrap();
        let kept = st["kept"].as_u64().unwrap();
        assert_eq!(
            per_stratum.get(name).copied().unwrap_or(0),
            kept,
            "{name}: the index's count"
        );
        assert!(
            kept <= st["quota"].as_u64().unwrap(),
            "{name}: over its quota"
        );
    }
}

/// An off-tree spot's play was the blueprint's off the tree: call. An agent that calls is
/// asked hand by hand on a dealt state, the recorded play read from the file: the two
/// routes give the same loss.
#[test]
fn calling_off_the_tree_is_scored_as_the_recorded_play() {
    let mut n = 0;
    for spot in spots().iter().filter(|s| s.class == Class::OffTree) {
        let id = &spot.id;
        let recorded = recorded_loss(spot).unwrap();
        let called = agent_loss(spot, &lbr::AlwaysCall).unwrap();
        assert!(
            (called.share - recorded.share).abs() <= 1e-9,
            "{id}: calling loses {} of the pot, the recorded play {}",
            called.share,
            recorded.share
        );
        assert!(called.over(reference(spot)), "{id}");
        assert_eq!(
            called.mapped, 0.0,
            "{id}: a call is an action of the reference"
        );
        n += 1;
    }
    assert!(n > 0, "the bank has off-tree spots");
}

/// `spot` solved again with the bank's settings: the same hands, values within twice the
/// stored drift (both solves are that close to where the solver converges), and the
/// recorded play still a mistake.
fn solves_again(spot: &Spot, threads: usize) {
    let id = &spot.id;
    let stored = reference(spot);
    let settings = Settings {
        threads,
        ..Settings::default()
    };
    let fresh = bank::solve(spot, &settings).unwrap();
    assert_eq!(fresh.actions, stored.actions, "{id}: the actions");
    let names = |r: &Reference| r.hands.iter().map(|h| h.hand.clone()).collect::<Vec<_>>();
    assert_eq!(names(&fresh), names(stored), "{id}: the hands");
    let moved = value_drift(&fresh.hands, &stored.hands, stored.pot_bb);
    let bound = 2.0 * stored.value_drift + 1e-4 / stored.pot_bb;
    assert!(
        moved <= bound,
        "{id}: the values moved {:.4}% of the pot, over {:.4}%",
        100.0 * moved,
        100.0 * bound
    );
    let mut again = spot.clone();
    again.reference = Some(fresh);
    assert!(
        recorded_loss(&again)
            .unwrap()
            .over(again.reference.as_ref().unwrap()),
        "{id}"
    );
    println!(
        "{id}: {:.1} s, values moved {:.4}% of the pot (bound {:.4}%)",
        again.reference.as_ref().unwrap().seconds,
        100.0 * moved,
        100.0 * bound
    );
}

/// The kind of solve a spot's reference took.
fn kind(spot: &Spot) -> &'static str {
    match (spot.street(), reference(spot).solver.as_str()) {
        (Street::Turn, _) => "turn",
        (Street::River, "multi") => "three-way river",
        _ => "two-player river",
    }
}

/// The quickest stored spot of each class among those of `kinds` (by the reference's
/// seconds), at least one of each kind.
fn quickest(spots: &[Spot], kinds: &[&str]) -> Vec<Spot> {
    let mut picked: BTreeMap<(&str, &str), &Spot> = BTreeMap::new();
    for spot in spots.iter().filter(|s| kinds.contains(&kind(s))) {
        let key = (spot.class.name(), kind(spot));
        let quicker = picked
            .get(&key)
            .is_none_or(|p| reference(spot).seconds < reference(p).seconds);
        if quicker {
            picked.insert(key, spot);
        }
    }
    for k in kinds {
        assert!(
            picked.keys().any(|(_, kk)| kk == k),
            "the bank has {k} spots"
        );
    }
    picked.into_values().cloned().collect()
}

#[test]
fn the_quickest_two_player_river_spot_of_each_class_solves_again_to_its_values() {
    for spot in quickest(&spots(), &["two-player river"]) {
        solves_again(&spot, 1);
    }
}

/// The quickest turn and three-way river spot of each class, solved again (minutes).
#[test]
#[ignore]
fn the_quickest_turn_and_three_way_spot_of_each_class_solve_again() {
    for spot in quickest(&spots(), &["turn", "three-way river"]) {
        solves_again(&spot, 4);
    }
}

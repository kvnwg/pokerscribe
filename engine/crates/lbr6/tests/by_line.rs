//! The breakdown by preflop line (`--by-line on`, `lbr6::lines`): off, the match is as before;
//! on, its cells add up to the report's own figures, and every hand is kept once.

use std::sync::Arc;

use arena::MatchConfig;
use blueprint::Load;
use lbr6::{opponent, run, DealScore, Lbr6Config, Lbr6Match, Lbr6Report, Lbr6Setup, PreflopLine};
use serde_json::Value;

/// LBR6 with fcpa on every street against bots that fold, limp, raise and call at random, and
/// two that always fold: one thread, so the run repeats bit for bit.
fn play(by_line: bool) -> (Lbr6Report, Vec<DealScore>) {
    let specs = ["random", "fold", "random", "fold", "random"];
    let opponents: Vec<_> = specs
        .iter()
        .map(|s| opponent(s, None, Load::Map).expect("a chump"))
        .collect();
    let setup = Lbr6Setup::new(
        Lbr6Config::named("fcpa-all").unwrap(),
        opponents.iter().map(|o| Arc::clone(&o.strategy)).collect(),
        None,
    );
    let mut arena = MatchConfig::new(&[0; 6], 60, 11).with_block(4);
    arena.threads = 1;
    arena.max_runouts = Some(200);
    let (report, rows, _) = run(
        &setup,
        &opponents,
        None,
        &Lbr6Match {
            arena,
            a6: true,
            by_line,
        },
    )
    .unwrap();
    assert_eq!(report.illegal_lbr6, 0);
    (report, rows)
}

/// The report as JSON without what changes from run to run (times and rates).
fn steady(report: &Lbr6Report) -> Value {
    fn strip(v: &mut Value) {
        if let Value::Object(map) = v {
            for k in [
                "seconds",
                "hands_per_second",
                "hands_per_second_per_thread",
                "local_seconds",
                "local_ms_by_opponents",
            ] {
                map.remove(k);
            }
            for (_, x) in map.iter_mut() {
                strip(x);
            }
        }
    }
    let mut v = serde_json::to_value(report).unwrap();
    strip(&mut v);
    v
}

fn close(a: f64, b: f64, what: &str) {
    assert!(
        (a - b).abs() < 1e-9 * (1.0 + b.abs()),
        "{what}: {a} against {b}"
    );
}

#[test]
fn off_by_default_the_report_and_deal_rows_are_unchanged() {
    let (off, off_rows) = play(false);
    let (on, on_rows) = play(true);
    let json = serde_json::to_value(&off).unwrap();
    assert!(json.get("by_line").is_none(), "no by_line key when off");
    assert!(off.line_hands.is_empty());
    // On adds the breakdown and changes nothing else: the same deal rows, the same report.
    assert_eq!(off_rows, on_rows);
    let mut with = steady(&on);
    with.as_object_mut().unwrap().remove("by_line");
    assert_eq!(steady(&off), with);
}

#[test]
fn the_cells_add_up_to_the_reports_figures() {
    let (r, _) = play(true);
    let b = r.by_line.as_ref().expect("the breakdown");
    let total = r.all_in_equity.bb_per_100;
    for (name, cells) in [
        ("lines", &b.lines),
        ("by_players", &b.by_players),
        ("by_position", &b.by_position),
    ] {
        let sum: f64 = cells.iter().map(|c| c.contribution.bb_per_100).sum();
        close(sum, total, name);
        let a6: f64 = cells
            .iter()
            .map(|c| c.contribution_a6.unwrap().bb_per_100)
            .sum();
        close(a6, r.a6.unwrap().bb_per_100, name);
        assert_eq!(
            cells.iter().map(|c| c.hands).sum::<u64>(),
            r.hands,
            "{name}"
        );
    }
    // By players at the flop: each row of the report's own breakdown, over the lines.
    for row in &r.by_players_at_flop {
        let these: Vec<_> = b
            .by_players
            .iter()
            .filter(|c| c.players == Some(row.players))
            .collect();
        let sum: f64 = these.iter().map(|c| c.contribution.bb_per_100).sum();
        close(sum, row.contribution.bb_per_100, "players");
        assert_eq!(these.iter().map(|c| c.hands).sum::<u64>(), row.hands);
    }
    // By position: the report's by_seat is A6 in each seat's own hands, a sixth of them.
    for seat in &r.by_seat {
        let sum: f64 = b
            .by_position
            .iter()
            .filter(|c| c.position == Some(seat.position.as_str()))
            .map(|c| c.contribution_a6.unwrap().bb_per_100)
            .sum();
        close(sum * 6.0, seat.bb_per_100, &seat.position);
    }
    // Every hand once, its line and its players at the flop agreeing; several lines met.
    assert_eq!(r.line_hands.len() as u64, r.hands);
    for h in &r.line_hands {
        assert_eq!(h.line == PreflopLine::NoFlop, h.players == 0);
        if h.line == PreflopLine::SbLimped {
            assert_eq!(h.players, 2);
        }
    }
    // (The blinds alone at the flop, sb-limped, is rare against these bots: the unit tests in
    // src/lines.rs cover it.)
    for name in ["no-flop", "limped", "limp-raised", "raised"] {
        assert!(
            b.lines.iter().any(|c| c.line == name),
            "the test never met a {name} hand"
        );
    }
}

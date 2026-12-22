//! `--decision-rows` (`lbr6::decisions`): off, the match is as before; on, it changes no
//! figure, keeps one row per local decision, and where LBR6's one-step model is exact (heads-up
//! on the river against a player who checks or calls everything) what the decisions realized
//! agrees with what LBR6 expected.

use std::sync::Arc;

use arena::MatchConfig;
use blueprint::Load;
use lbr::AlwaysCall;
use lbr6::{opponent, run, DealScore, Lbr6Config, Lbr6Match, Lbr6Report, Lbr6Setup, Opponent};
use nlhe::{Action, Street};
use serde_json::Value;

/// LBR6 with fcpa on every street against bots that fold, limp, raise and call at random, and
/// two that always fold, on one thread.
fn play_random(rows: bool, by_line: bool) -> (Lbr6Report, Vec<DealScore>) {
    let specs = ["random", "fold", "random", "fold", "random"];
    let opponents: Vec<_> = specs
        .iter()
        .map(|s| opponent(s, None, Load::Map).expect("a chump"))
        .collect();
    play(
        Lbr6Config::named("fcpa-all").unwrap(),
        opponents,
        6,
        60,
        rows,
        by_line,
    )
}

fn play(
    config: Lbr6Config,
    opponents: Vec<Opponent>,
    players: usize,
    deals: u64,
    rows: bool,
    by_line: bool,
) -> (Lbr6Report, Vec<DealScore>) {
    let mut setup = Lbr6Setup::new(
        config,
        opponents.iter().map(|o| Arc::clone(&o.strategy)).collect(),
        None,
    );
    if rows {
        setup = setup.with_decision_rows();
    }
    let mut arena = MatchConfig::new(&vec![0; players], deals, 11).with_block(4);
    arena.threads = 1;
    arena.max_runouts = Some(200);
    let (report, deal_rows, _) = run(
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
    (report, deal_rows)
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

#[test]
fn off_by_default_and_on_changes_no_figure() {
    for by_line in [false, true] {
        let (off, off_rows) = play_random(false, by_line);
        let (on, on_rows) = play_random(true, by_line);
        assert!(off.decision_rows.is_empty(), "no rows when off");
        assert!(!on.decision_rows.is_empty());
        assert_eq!(off_rows, on_rows, "the deal rows");
        assert_eq!(steady(&off), steady(&on), "the report");
        assert_eq!(off.line_hands, on.line_hands);
    }
}

#[test]
fn one_row_per_local_decision_in_order() {
    let (report, _) = play_random(true, false);
    let rows = &report.decision_rows;
    let local: u64 = report.stats.local.iter().sum();
    assert_eq!(rows.len() as u64, local);
    for street in [Street::Preflop, Street::Flop, Street::Turn, Street::River] {
        let k = rows.iter().filter(|r| r.decision.street == street).count() as u64;
        assert_eq!(k, report.stats.local[street.index()], "{street:?}");
    }
    let chosen: f64 = rows.iter().map(|r| r.decision.chosen).sum();
    assert!((chosen - report.stats.chosen_value).abs() < 1e-3 * rows.len() as f64);
    for w in rows.windows(2) {
        let key = |r: &lbr6::DecisionRow| (r.deal, r.replay, r.decision.index);
        assert!(
            key(&w[0]) < key(&w[1]),
            "rows in order: {:?}",
            (key(&w[0]), key(&w[1]))
        );
    }
    let mut folds = 0;
    for r in rows {
        let d = &r.decision;
        assert!(d.chosen <= d.best + 1e-9, "{r:?}");
        assert!(d.opponents_in >= 1);
        if d.action == Action::Fold {
            // A fold adds nothing: it realizes exactly what LBR6 expected, 0.
            folds += 1;
            assert_eq!(d.chosen, 0.0);
            assert_eq!(r.realized_actual, 0.0, "{r:?}");
            assert_eq!(r.realized_all_in_equity, 0.0, "{r:?}");
        }
    }
    assert!(folds > 0, "the test meets some folds");
    let header = lbr6::DecisionRow::HEADER.split(',').count();
    assert_eq!(rows[0].row(6).split(',').count(), header);
}

#[test]
fn heads_up_river_against_always_call_realizes_what_lbr6_expects() {
    // Enough deals that leaving out the chips in at the decision (100 a decision, 200 a deal)
    // would miss by more than 4 SE.
    const DEALS: u64 = 20_000;
    // LBR6 checks or calls to the river, then weighs check, pot and all in. The opponent
    // checks or calls everything, so its range is every hand without LBR6's or the board's
    // cards, it never raises and a check is checked behind: LBR6's values are the exact
    // expectations of what each decision realizes.
    let (report, _) = play(
        Lbr6Config::named("fcpa-river").unwrap(),
        vec![lbr6::Opponent::new("call", Arc::new(AlwaysCall))],
        2,
        DEALS,
        true,
        false,
    );
    let rows = &report.decision_rows;
    assert_eq!(rows.len() as u64, report.stats.local[3]);
    assert!(rows
        .iter()
        .any(|r| matches!(r.decision.action, Action::RaiseTo(_))));
    // The mean over deals of the deal's summed (realized - expected), with its SE.
    let mut per_deal = vec![0.0; DEALS as usize];
    for r in rows {
        per_deal[r.deal as usize] += r.realized_all_in_equity - r.decision.chosen;
    }
    let n = per_deal.len() as f64;
    let mean = per_deal.iter().sum::<f64>() / n;
    let var = per_deal.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0);
    let se = (var / n).sqrt();
    assert!(se > 0.0);
    eprintln!(
        "realized - expected: {mean:.2} ± {se:.2} chips a deal ({} decisions)",
        rows.len()
    );
    assert!(
        mean.abs() < 4.0 * se,
        "realized - expected {mean} ± {se} chips a deal"
    );
}

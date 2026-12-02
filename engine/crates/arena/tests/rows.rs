//! A match's rows (`run_match_rows`, for tools/variance.py): the report is the same as
//! without them, they add up to it deal by deal, AIVAT's score is the real chips minus its
//! corrections by kind, and the deal's correction adds up to exactly 0 over the rotations
//! of a duplicate deal (so a mistake in it could never show in a duplicate match).

use arena::{bots, run_match, run_match_rows, save_rows, HandRow, MatchConfig, PART_NAMES};

fn config(players: usize, deals: u64, seed: u64) -> MatchConfig {
    let mut c = if players == 2 {
        MatchConfig::heads_up(deals, seed)
    } else {
        MatchConfig::one_against_the_rest(players, deals, seed)
    }
    .with_aivat();
    c.stack = 2_000;
    c
}

/// The mean over deals of the per-deal average of `f` over the deal's rows, in bb/100.
fn per_deal_mean(
    rows: &[HandRow],
    replays: usize,
    places: usize,
    f: impl Fn(&HandRow) -> f64,
) -> f64 {
    let deals = rows.len() / replays;
    let total: f64 = rows
        .chunks(replays)
        .map(|deal| deal.iter().map(&f).sum::<f64>() / (replays * places) as f64)
        .sum();
    total / deals as f64
}

#[test]
fn rows_add_up_to_the_report_and_aivat_to_its_parts() {
    // `mixed` reports its chances and answers, so every kind of correction is used.
    let agents = [
        bots::builtin("mixed").unwrap(),
        bots::builtin("mixed-loose").unwrap(),
    ];
    for (players, deals) in [(2, 600), (3, 200), (6, 150)] {
        let config = config(players, deals, 31);
        let plain = run_match(&config, &agents).unwrap();
        let (report, rows) = run_match_rows(&config, &agents, 1).unwrap();
        assert_eq!(report.results, plain.results, "{players} players");
        assert_eq!(report.adjusted_hands, plain.adjusted_hands);
        let replays = config.replays();
        assert_eq!(rows.len() as u64, deals * replays as u64);
        for (i, row) in rows.iter().enumerate() {
            assert_eq!(row.deal, (i / replays) as u64);
            assert_eq!(row.rotation as usize, i % replays);
            let parts: f64 = row.parts.iter().sum();
            assert!(
                (row.aivat - (row.actual - parts)).abs() < 1e-6,
                "{players} players, row {i}: {row:?}"
            );
        }
        // Agent 1 holds one place; the report's figures are the per-deal averages.
        let r = report.result_of(1).unwrap();
        let a = r.aivat.as_ref().unwrap();
        let bb = config.big_blind as f64;
        for (name, mine, theirs) in [
            (
                "main",
                per_deal_mean(&rows, replays, 1, |x| x.main),
                r.bb_per_100,
            ),
            (
                "actual",
                per_deal_mean(&rows, replays, 1, |x| x.actual),
                r.actual_bb_per_100,
            ),
            (
                "aivat",
                per_deal_mean(&rows, replays, 1, |x| x.aivat),
                a.bb_per_100,
            ),
            (
                "aivat minus actual",
                per_deal_mean(&rows, replays, 1, |x| x.aivat - x.actual),
                a.minus_actual,
            ),
        ] {
            let mine = mine * 100.0 / bb;
            assert!(
                (mine - theirs).abs() < 1e-9 * theirs.abs().max(1.0),
                "{name}: {mine} {theirs}"
            );
        }
        assert!(a.minus_actual_se.unwrap() > 0.0);
        // Each kind of correction happened: the deal, the flop, own and others' actions.
        for k in [0, 1, 4, 6] {
            assert!(
                rows.iter().any(|x| x.parts[k] != 0.0),
                "{players} players: no {} correction",
                PART_NAMES[k]
            );
        }
        // The deal: agent 1 sits in every seat once with the same cards, and the deal's
        // correction of all the seats adds up to 0 (the value of the deal is zero-sum).
        for deal in rows.chunks(replays) {
            let total: f64 = deal.iter().map(|x| x.parts[0]).sum();
            assert!(total.abs() < 1e-6, "{players} players: {total}");
        }
    }
}

#[test]
fn rows_need_an_agent_in_the_lineup_and_save_as_described() {
    let agents = [
        bots::builtin("mixed").unwrap(),
        bots::builtin("tag").unwrap(),
    ];
    let config = config(2, 20, 5);
    assert!(run_match_rows(&config, &agents, 2).is_err());
    let (_, rows) = run_match_rows(&config, &agents, 0).unwrap();
    let dir = std::env::temp_dir().join(format!("arena-rows-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("rows.bin");
    save_rows(&path, serde_json::json!({"agent": 0}), &rows).unwrap();
    let bytes = std::fs::read(&path).unwrap();
    let newline = bytes.iter().position(|&b| b == b'\n').unwrap();
    let header: serde_json::Value = serde_json::from_slice(&bytes[..newline]).unwrap();
    let fields = HandRow::fields();
    assert_eq!(header["fields"], serde_json::json!(fields));
    assert_eq!(header["rows"], serde_json::json!(rows.len()));
    assert_eq!(header["agent"], serde_json::json!(0));
    let body = &bytes[newline + 1..];
    assert_eq!(body.len(), rows.len() * fields.len() * 8);
    let numbers: Vec<f64> = body
        .chunks(8)
        .map(|c| f64::from_le_bytes(c.try_into().unwrap()))
        .collect();
    for (row, values) in rows.iter().zip(numbers.chunks(fields.len())) {
        assert_eq!(row.values(), values);
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

//! A match played in shards (`MatchConfig::first_deal`): every hand is the one the whole match
//! plays, so the shards' rows put end to end are the whole match's, row for row and bit for
//! bit, on any number of threads; their hands add up to the whole match's.

use arena::{bots, run_match_rows, MatchConfig};

fn config(deals: u64) -> MatchConfig {
    let mut c = MatchConfig::one_against_the_rest(6, deals, 12).with_aivat();
    c.stack = 2_000;
    c
}

#[test]
fn shards_put_end_to_end_are_the_whole_match_row_for_row() {
    let agents = [
        bots::builtin("mixed").unwrap(),
        bots::builtin("mixed-loose").unwrap(),
    ];
    let whole = config(70);
    let (report, rows) = run_match_rows(&whole, &agents, 1).unwrap();
    // Shards that don't fall on the blocks of 32, one on 3 threads, one of a single deal.
    let mut joined = Vec::new();
    let mut hands = 0;
    for (first, deals, threads) in [(0, 25, 1), (25, 39, 3), (64, 1, 1), (65, 5, 2)] {
        let shard = MatchConfig {
            threads,
            ..config(deals).with_first_deal(first)
        };
        let (r, part) = run_match_rows(&shard, &agents, 1).unwrap();
        assert_eq!(part.first().unwrap().deal, first, "shard from {first}");
        assert_eq!(part.last().unwrap().deal, first + deals - 1);
        assert_eq!(r.hands, deals * whole.replays() as u64);
        hands += r.hands;
        joined.extend(part);
    }
    assert_eq!(joined, rows);
    assert_eq!(hands, report.hands);

    // A shard from deal 0 is the match itself; first_deal is left out of the JSON when 0, so
    // reports and rows headers read as before, and a shard's is written and read back.
    let json = serde_json::to_value(&whole).unwrap();
    assert!(json.get("first_deal").is_none());
    let back: MatchConfig = serde_json::from_value(json).unwrap();
    assert_eq!(back.first_deal, 0);
    let shard = serde_json::to_value(config(5).with_first_deal(65)).unwrap();
    assert_eq!(shard["first_deal"], 65);
    let back: MatchConfig = serde_json::from_value(shard).unwrap();
    assert_eq!(back.first_deal, 65);

    // A shard past the last deal number is refused.
    let e = run_match_rows(&config(2).with_first_deal(u64::MAX), &agents, 1).unwrap_err();
    assert!(e.to_string().contains("too large"), "{e}");
}

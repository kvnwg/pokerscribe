//! LBR6 in the arena: what it wins from bots whose exploitability is known exactly, that it
//! only plays legal actions, that a match repeats exactly on any number of threads, and that
//! A6 (all-hands averaging) has no bias.

mod common;

use std::sync::Arc;

use arena::MatchConfig;
use common::Hashed;
use lbr::{AlwaysCall, AlwaysFold};
use lbr6::{
    bets_fcpa, run, Bet, DealScore, Lbr6Config, Lbr6Match, Lbr6Report, Lbr6Setup, Opponent,
    Overfold, Shared, StreetPolicy,
};

fn opponent(name: &str, strategy: Shared) -> Opponent {
    Opponent::new(name, strategy)
}

/// LBR6 with `config` against `opponents` at a table of `players`, `deals` deals.
fn play(
    config: Lbr6Config,
    opponents: Vec<Opponent>,
    play: Option<Shared>,
    players: usize,
    deals: u64,
    threads: usize,
    a6: bool,
) -> (Lbr6Report, Vec<DealScore>) {
    let setup = Lbr6Setup::new(
        config,
        opponents.iter().map(|o| Arc::clone(&o.strategy)).collect(),
        play,
    );
    let mut arena = MatchConfig::new(&vec![0; players], deals, 5).with_block(4);
    arena.threads = threads;
    arena.max_runouts = Some(500);
    let (report, rows, _) = run(
        &setup,
        &opponents,
        None,
        &Lbr6Match {
            arena,
            a6,
            by_line: false,
        },
    )
    .unwrap();
    assert_eq!(report.illegal_lbr6, 0, "LBR6 played an illegal action");
    (report, rows)
}

fn exactly(report: &Lbr6Report, bb_per_100: f64) {
    for f in [&report.actual, &report.all_in_equity] {
        assert!(
            (f.bb_per_100 - bb_per_100).abs() < 1e-9,
            "{} bb/100, not {bb_per_100}",
            f.bb_per_100
        );
        assert!(f.se.unwrap() < 1e-9, "a standard error of {:?}", f.se);
    }
}

#[test]
fn always_fold_gives_up_the_blinds() {
    // With local play before the flop LBR6 raises first in and everyone folds. Six-max: four
    // seats win both blinds (1.5 big blinds), the small blind wins the big blind (1), the big
    // blind the small blind (0.5): 7.5 big blinds over 6 hands, +125 bb/100. Three-handed
    // (1.5 + 1 + 0.5) / 3 = +100; heads-up (1 + 0.5) / 2 = +75.
    let fold = || vec![opponent("fold", Arc::new(AlwaysFold))];
    for (players, want) in [(6, 125.0), (3, 100.0), (2, 75.0)] {
        let (report, _) = play(
            Lbr6Config::named("fcpa-all").unwrap(),
            fold(),
            None,
            players,
            20,
            2,
            true,
        );
        exactly(&report, want);
        assert_eq!(report.hands, 20 * players as u64);
    }
    // LBR6-wide-T the same (its smallest open, 2 big blinds, takes the blinds as well).
    let mut wide = Lbr6Config::wide();
    wide.equity.preflop_boards = 50;
    let (report, _) = play(wide, fold(), None, 6, 10, 2, true);
    exactly(&report, 125.0);
}

#[test]
fn always_call_pays_exactly_what_lbr6_expects_heads_up() {
    // Heads-up against a player who checks or calls everything: LBR6 checks or calls to the
    // river (1 big blind in) and weighs fold, call, pot and all in there. Its range for the
    // caller is every hand, so its values are exact; A6 scores each showdown by the same
    // average over the caller's hands, so the match pays exactly what the values promised,
    // hand by hand.
    for config in [Lbr6Config::named("fcpa-river").unwrap(), {
        let mut c = Lbr6Config::local_from(&lbr6::bets_wide(), 3);
        c.name = "wide grid on the river".into();
        c
    }] {
        let (report, _) = play(
            config,
            vec![opponent("call", Arc::new(AlwaysCall))],
            None,
            2,
            300,
            0,
            true,
        );
        let hands = report.hands as f64;
        let promised = (-100.0 * hands + report.stats.chosen_value) / hands;
        let a6 = report.a6.unwrap();
        assert!(
            (a6.bb_per_100 - promised).abs() < 0.01,
            "A6 {a6:?}, promised {promised}"
        );
        assert!(report.stats.raises > 0);
        // The decisions by bet taken: all on the river, adding up to the local decisions
        // and to the values taken. Against a caller all in is the best bet of either grid:
        // nothing over fcpa's options.
        let by_size = &report.stats.by_size;
        assert!(
            by_size.keys().all(|k| k.starts_with("river ")),
            "{by_size:?}"
        );
        let count: u64 = by_size.values().map(|g| g.count).sum();
        assert_eq!(count, report.stats.local[3]);
        let value: f64 = by_size.values().map(|g| g.value).sum();
        assert!((value - report.stats.chosen_value).abs() < 1e-3 * count as f64);
        let over: f64 = by_size.values().map(|g| g.over_fcpa).sum();
        assert!(over.abs() < 1e-9, "{by_size:?}");
    }
}

#[test]
fn a_small_bluff_is_counted_over_fcpa() {
    // Heads-up against a bot that folds to any bet of 0.15 pots or more with chance 0.6 and
    // otherwise calls (and checks when it can). On the river the pot is 2 big blinds, so the
    // grid's small bets (min-raise, 0.2 and 0.5 pots) are all the smallest bet, 1 big blind,
    // labelled by the first, `min`. With nothing it wins 0.6 P - 0.4 x 0.5 P = 0.4 P, a
    // pot bet 0.2 P: LBR6 with the wide grid on the river takes it with its weakest hands, and
    // the tally credits it with what it adds over fcpa's best option.
    let config = Lbr6Config::local_from(&lbr6::bets_wide(), 3);
    let overfold = Arc::new(Overfold {
        threshold: 0.15,
        fold: 0.6,
    });
    let (report, _) = play(
        config,
        vec![opponent("overfold 0.15", overfold)],
        None,
        2,
        200,
        0,
        true,
    );
    let by_size = &report.stats.by_size;
    let small = by_size
        .get("river bet min")
        .unwrap_or_else(|| panic!("the small bet is taken: {by_size:?}"));
    assert!(small.count > 0 && small.over_fcpa > 0.0, "{by_size:?}");
    for (label, g) in by_size {
        assert!(g.over_fcpa >= -1e-9, "{label}: {g:?}");
    }
    for (label, g) in by_size {
        if label.ends_with("check-call") || label.ends_with("pot 1") || label.ends_with("all-in") {
            assert!(g.over_fcpa.abs() < 1e-9, "{label} is fcpa's own: {g:?}");
        }
    }
}

#[test]
fn the_held_out_grid_is_only_described() {
    // LBR6-wide-H is never run before a gate (ROADMAP 2.6): its grid is checked, nothing more.
    let h = Lbr6Config::named("wide-h").unwrap();
    let lbr6::StreetPolicy::Local { bets } = &h.streets[0] else {
        panic!("local before the flop")
    };
    assert_eq!(bets.len(), 9);
    let t = Lbr6Config::named("wide-t").unwrap();
    assert_eq!(t, Lbr6Config::named("wide").unwrap().renamed("wide-t"));
    // Another biggest open is wide-t but for that one bet.
    let other = Lbr6Config::named("wide-t:open=4.9").unwrap();
    assert_eq!((other.name.as_str(), &other.streets[1..]), ("wide-t:open=4.9", &t.streets[1..]));
    let bets = |c: &Lbr6Config| match &c.streets[0] { StreetPolicy::Local { bets } => bets.clone(), _ => panic!("it chooses before the flop") };
    let changed: Vec<_> = bets(&t).into_iter().zip(bets(&other)).filter(|(a, b)| a != b).collect();
    assert_eq!(changed, [(Bet::OpenBb(5.0), Bet::OpenBb(4.9))]);
    assert!(["wide-t:open=", "wide-t:open=3.5", "wide-t:open=9", "wide-h:open=4"].iter().all(|x| Lbr6Config::named(x).is_none()));
    for street in 0..4 {
        let (lbr6::StreetPolicy::Local { bets: hb }, lbr6::StreetPolicy::Local { bets: tb }) =
            (&h.streets[street], &t.streets[street])
        else {
            panic!("local")
        };
        // The two grids share only pot and all in.
        let shared: Vec<_> = hb.iter().filter(|b| tb.contains(b)).collect();
        assert_eq!(shared, vec![&lbr6::Bet::Pot(1.0), &lbr6::Bet::AllIn]);
    }
}

#[test]
fn checking_down_with_always_call_is_even() {
    // LBR6 checks or calls before the flop and folds or calls after it; the opponent never
    // bets, so every hand is checked down by six players and LBR6 plays each seat's cards of
    // a deal once: it wins exactly nothing. Its local decisions must never fold when checking
    // is free.
    let (report, _) = play(
        Lbr6Config::local_from(&[], 1),
        vec![opponent("call", Arc::new(AlwaysCall))],
        None,
        6,
        12,
        2,
        false,
    );
    exactly(&report, 0.0);
    assert_eq!(report.stats.folds, 0);
    assert!(report.stats.local.iter().sum::<u64>() > 0);
}

#[test]
fn an_overfolder_loses_the_pot_every_hand() {
    // Everyone limps (LBR6 checks or calls before the flop) and the overfolder folds to any
    // bet of three quarters of the pot or more: LBR6 bets the pot on the flop (or the turn)
    // and wins the 6 big blinds in the middle, 5 of them the others', in every hand.
    let mut config = Lbr6Config::local_from(&bets_fcpa(), 1);
    config.equity.flop_boards = Some(100);
    let overfold = Arc::new(Overfold {
        threshold: 0.75,
        fold: 1.0,
    });
    let (report, _) = play(
        config,
        vec![opponent("overfold", overfold)],
        None,
        6,
        10,
        2,
        true,
    );
    exactly(&report, 500.0);
    assert!(report.stats.raises >= 60);
}

#[test]
fn a_partial_overfolder_loses_what_lbr6_expects() {
    // Heads-up against a bot that folds to a pot bet with chance 0.6 whatever its cards and
    // never bets: LBR6 checks or calls to the river (1 big blind in, in every hand) and then
    // weighs check against a pot bet. Its range for the bot is every hand and the bot can only
    // fold or call, so LBR6's values are exact, and A6 scores each showdown by the same
    // average over the bot's hands: the match must give LBR6 what its values promised, -1 big
    // blind a hand plus the value of what it did on the river, within the luck of the folds.
    let config = Lbr6Config::local_from(&[lbr6::Bet::Pot(1.0)], 3);
    let overfold = Arc::new(Overfold {
        threshold: 0.75,
        fold: 0.6,
    });
    let (report, _) = play(
        config,
        vec![opponent("overfold 0.6", overfold)],
        None,
        2,
        1000,
        0,
        true,
    );
    let hands = report.hands as f64;
    assert_eq!(
        report.stats.local[3], report.hands,
        "one river decision a hand"
    );
    let promised = (-100.0 * hands + report.stats.chosen_value) / hands;
    let a6 = report.a6.unwrap();
    let (got, se) = (a6.bb_per_100, a6.se.unwrap());
    assert!(
        (got - promised).abs() <= 3.0 * se,
        "A6 {got} ± {se} bb/100, LBR6's values {promised} bb/100"
    );
    assert!(se < 5.0, "A6's standard error {se}");
    assert!(report.stats.raises > 500);
}

#[test]
fn a_match_repeats_exactly_on_any_number_of_threads() {
    // Three-handed against two different strategies by place, LBR6-wide everywhere (few
    // boards, to keep the test short).
    let mut config = Lbr6Config::wide();
    config.equity.preflop_boards = 30;
    config.equity.flop_boards = Some(40);
    let opponents = || {
        vec![
            opponent("hashed 1", Arc::new(Hashed { salt: 1 })),
            opponent("hashed 2", Arc::new(Hashed { salt: 2 })),
        ]
    };
    let (one, rows_one) = play(config.clone(), opponents(), None, 3, 16, 1, true);
    let (four, rows_four) = play(config, opponents(), None, 3, 16, 4, true);
    assert_eq!(rows_one, rows_four);
    assert_eq!(one.all_in_equity, four.all_in_equity);
    assert_eq!(one.a6, four.a6);
    assert_eq!(one.illegal_opponents, 0);
    assert!(one.stats.raises > 0);
    assert_eq!(one.stats.decisions, four.stats.decisions);
    assert_eq!(one.stats.questions, four.stats.questions);
    let counts = |r: &Lbr6Report| {
        r.stats
            .by_size
            .iter()
            .map(|(k, g)| (k.clone(), g.count))
            .collect::<Vec<_>>()
    };
    assert_eq!(counts(&one), counts(&four));
}

#[test]
fn a6_has_no_bias() {
    // fcpa6 three-handed: LBR6 plays the opponents' strategy before the flop (Phase 8b's
    // design) and weighs fold, call, pot and all in after it. A6 scores its showdowns by
    // averaging over each opponent's possible hands; the average over many deals must agree
    // with all-in equity's, paired by deal, within the luck left.
    let hashed: Shared = Arc::new(Hashed { salt: 7 });
    let (report, rows) = play(
        Lbr6Config::fcpa6(),
        vec![opponent("hashed", Arc::clone(&hashed))],
        Some(hashed),
        3,
        300,
        0,
        true,
    );
    let d = report.a6_minus_all_in_equity.unwrap();
    assert!(
        d.bb_per_100.abs() <= 3.0 * d.se.unwrap(),
        "A6 minus all-in equity: {d:?}"
    );
    assert!(report.a6_hands > 100, "{} hands averaged", report.a6_hands);
    assert!(rows.iter().any(|r| r.a6 != r.plain));
    assert_eq!(
        report.stats.local[0], 0,
        "fcpa6 plays the strategy before the flop"
    );
    // The results by players at the flop add up to the whole.
    let sum: f64 = report
        .by_players_at_flop
        .iter()
        .map(|b| b.contribution.bb_per_100)
        .sum();
    assert!((sum - report.all_in_equity.bb_per_100).abs() < 1e-6);
    let hands: u64 = report.by_players_at_flop.iter().map(|b| b.hands).sum();
    assert_eq!(hands, report.hands);
}

/// A match played in shards (`--first-deal`): each shard plays the deals the whole match plays
/// there, so the shards' deal rows put end to end are the whole match's, bit for bit, and
/// their hands and decisions add up to its.
#[test]
fn shards_put_end_to_end_are_the_whole_match_deal_for_deal() {
    let mut config = Lbr6Config::wide();
    config.equity.preflop_boards = 30;
    config.equity.flop_boards = Some(40);
    // A setup a run: its counts are the run's own.
    let shard = |first: u64, deals: u64, threads: usize| {
        let opponents = vec![
            opponent("hashed 1", Arc::new(Hashed { salt: 1 })),
            opponent("hashed 2", Arc::new(Hashed { salt: 2 })),
        ];
        let setup = Lbr6Setup::new(
            config.clone(),
            opponents.iter().map(|o| Arc::clone(&o.strategy)).collect(),
            None,
        );
        let mut arena = MatchConfig::new(&[0; 3], deals, 5)
            .with_block(4)
            .with_first_deal(first);
        arena.threads = threads;
        arena.max_runouts = Some(500);
        let (report, rows, _) = run(
            &setup,
            &opponents,
            None,
            &Lbr6Match {
                arena,
                a6: true,
                by_line: false,
            },
        )
        .unwrap();
        (report, rows)
    };
    let (whole, rows) = shard(0, 17, 1);
    assert_eq!(whole.first_deal, 0);
    let mut joined = Vec::new();
    let (mut hands, mut decisions) = (0, [0u64; 4]);
    for (first, deals, threads) in [(0, 6, 1), (6, 1, 1), (7, 10, 3)] {
        let (r, part) = shard(first, deals, threads);
        assert_eq!(
            (r.first_deal, r.deals, part.len() as u64),
            (first, deals, deals)
        );
        assert_eq!(r.illegal_lbr6, 0);
        hands += r.hands;
        for (sum, street) in decisions.iter_mut().zip(r.stats.decisions) {
            *sum += street;
        }
        joined.extend(part);
    }
    assert_eq!(joined, rows);
    assert_eq!((hands, decisions), (whole.hands, whole.stats.decisions));
    // A shard's report says where it starts; the whole match's reads as before.
    let json = serde_json::to_value(&whole).unwrap();
    assert!(json.get("first_deal").is_none());
    assert!(!whole.summary().contains("from deal"));
    let (later, _) = shard(7, 10, 1);
    assert_eq!(serde_json::to_value(&later).unwrap()["first_deal"], 7);
    assert!(
        later.summary().contains("10 deals from deal 7"),
        "{}",
        later.summary()
    );
}

#[test]
fn any_arena_agent_through_its_agent_interface() {
    use lbr6::AgentStrategy;
    // The arena's own always-fold bot, read through its agent interface alone, gives the same
    // exact result as lbr's always-fold strategy.
    let fold = Arc::new(AgentStrategy::new(arena::bots::builtin("fold").unwrap()));
    let (report, _) = play(
        Lbr6Config::named("fcpa-all").unwrap(),
        vec![opponent("agent:fold", fold.clone())],
        None,
        6,
        10,
        2,
        true,
    );
    exactly(&report, 125.0);
    assert!(fold.by_act.load(std::sync::atomic::Ordering::Relaxed) > 0);

    // The tight-aggressive bot plays by its cards and the view only (read by `act`), the mixed
    // bot says its chances (`chances_at`). Against both, LBR6 plays only legal actions, its
    // ranges always explain what they did, and A6 agrees with all-in equity.
    let tag = Arc::new(AgentStrategy::new(arena::bots::builtin("tag").unwrap()));
    let mixed = Arc::new(AgentStrategy::new(arena::bots::builtin("mixed").unwrap()));
    let mut config = Lbr6Config::named("fcpa-flop").unwrap();
    config.equity.flop_boards = Some(100);
    let (report, _) = play(
        config,
        vec![
            opponent("agent:tag", tag.clone()),
            opponent("agent:mixed", mixed.clone()),
        ],
        None,
        3,
        150,
        0,
        true,
    );
    assert_eq!(report.illegal_opponents, 0);
    assert_eq!(report.stats.unexplained, 0);
    assert!(tag.by_act.load(std::sync::atomic::Ordering::Relaxed) > 0);
    assert!(mixed.by_chances.load(std::sync::atomic::Ordering::Relaxed) > 0);
    let d = report.a6_minus_all_in_equity.unwrap();
    assert!(d.bb_per_100.abs() <= 3.0 * d.se.unwrap(), "{d:?}");
    assert!(
        report.all_in_equity.bb_per_100 > 0.0,
        "{:?}",
        report.all_in_equity
    );
}

#[test]
fn always_call_multiway_pays_about_what_lbr6_expects() {
    // Three to six players who check or call everything: LBR6 checks or calls to the river
    // and weighs fold, call, pot and all in there against every opponent's whole range. Its
    // values take the opponents' hands as independent (they share no card in truth), so what
    // it gets falls short of what it expected by a few percent (measured 1 to 4.5% on 3,000
    // deals a size, more with more players; `docs/research/runs/s0/lbr6.md`); a broken pot,
    // side pot or tie share would miss by far more. A6 has no bias, so the bound holds within
    // its luck.
    for players in 3..=6 {
        let (report, _) = play(
            Lbr6Config::named("fcpa-river").unwrap(),
            vec![opponent("call", Arc::new(AlwaysCall))],
            None,
            players,
            1000,
            0,
            true,
        );
        let hands = report.hands as f64;
        let promised = (-100.0 * hands + report.stats.chosen_value) / hands;
        let a6 = report.a6.unwrap();
        let (got, se) = (a6.bb_per_100, a6.se.unwrap());
        assert!(
            (got - promised).abs() <= 0.06 * promised + 3.0 * se,
            "{players} players: A6 {got} ± {se} bb/100, LBR6's values {promised} bb/100"
        );
        assert!(report.stats.raises > 0);
        let d = report.a6_minus_all_in_equity.unwrap();
        assert!(
            d.bb_per_100.abs() <= 3.0 * d.se.unwrap(),
            "{players} players: {d:?}"
        );
    }
}

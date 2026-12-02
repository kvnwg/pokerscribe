//! The subgame solver at a raked table (Phase 10, `docs/research/runs/phase10/README.md`,
//! section 3.2): every end of the hand pays the rake of its called pot, the game is
//! general-sum, and solves report NashConv. Checked here: NashConv is the sum of both
//! players' best-response gains; raked values match a deal-by-deal enumeration with the rake
//! taken by hand; the RESULT records the rake; on the 40 answer-key spots with K1 added
//! (5%, capped at 3 big blinds) raked solves reach the plan's targets (river 0.5% of the pot,
//! turn 2%) read against half the NashConv, judged at a big blind of 10, with the raw NashConv
//! reported beside it and held to them too; and without a rake every solve is the same, to the
//! bit.
//!
//! Run in a release build: the turn spots are skipped in a debug build, as in
//! `answer_keys.rs`.

use std::path::Path;

use subgame::expected::check_expected;
use subgame::exploit::{best_response_value, exploitability, strategy_value, strategy_values};
use subgame::result::{checks, encode, records, SolveInfo};
use subgame::{solve, solve_as, Game, NodeKind, Play, Rake, SolveConfig, Spot, Strategy, IP, OOP};

/// K1 (5%, capped at 3 big blinds) for a big blind of `bb` chips of the spot. The answer-key
/// spots start with 100 chips in the pot and have no big blind, so three are tried: 2 (a
/// pot of 50 big blinds: the cap of 6 chips binds almost everywhere), 10 (the cap of 30
/// binds once the called pot passes 600) and 20 (the cap of 60 never binds here: 5% of
/// every pot).
fn k1(bb: f64) -> Rake {
    Rake::new(500, Some(3.0 * bb))
}

const BIG_BLINDS: [f64; 3] = [2.0, 10.0, 20.0];

/// The big blind the check is judged at (Manager, 1 Dec 2026): 10. The others are reported,
/// and held to the same bounds.
const JUDGED_BIG_BLIND: f64 = 10.0;

/// The plan's targets: river 0.5% of the pot, turn 2%. They read against half the NashConv,
/// the solver's stop (the exploitability as before without a rake), never against the raw
/// NashConv, which is reported beside it.
const RIVER_TARGET: f64 = 0.005;
const TURN_TARGET: f64 = 0.02;

fn fnv(h: &mut u64, bytes: &[u8]) {
    for b in bytes {
        *h ^= *b as u64;
        *h = h.wrapping_mul(0x0100_0000_01b3);
    }
}

fn load(id: &str) -> Game {
    let path = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../../data/answer_keys/spots")
        .join(format!("{id}.json"));
    Game::new(Spot::load(&path).unwrap()).unwrap()
}

fn pin_hash(make: &dyn Fn(&str) -> Game) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    let runs: [(&str, SolveConfig, Play); 3] = [
        ("r05", SolveConfig::default(), Play::Average),
        (
            "r17",
            SolveConfig {
                target_exploitability: 0.004,
                ..SolveConfig::default()
            },
            Play::Final,
        ),
        (
            "t05",
            SolveConfig {
                target_exploitability: 0.0,
                max_iterations: Some(20),
                time_ms: None,
                threads: 2,
                method: Default::default(),
                precision: Default::default(),
            },
            Play::Average,
        ),
    ];
    for (id, config, play) in runs {
        let game = make(id);
        let mut solution = solve_as(&game, &config, play);
        for row in &solution.strategy.probs {
            for p in row {
                fnv(&mut h, &p.to_bits().to_le_bytes());
            }
        }
        fnv(&mut h, &solution.iterations.to_le_bytes());
        fnv(&mut h, &solution.exploitability.to_bits().to_le_bytes());
        for (i, pct) in &solution.trace {
            fnv(&mut h, &i.to_le_bytes());
            fnv(&mut h, &pct.to_bits().to_le_bytes());
        }
        fnv(&mut h, &[solution.converged as u8]);
        for v in solution.values {
            fnv(&mut h, &v.to_bits().to_le_bytes());
        }
        solution.elapsed_ms = 0.0;
        let nodes = records(&game, &solution.strategy);
        let failures = check_expected(&game.spot, &nodes);
        let checked = checks(&game, &nodes, config.threads > 1).unwrap();
        let text = encode(
            &game,
            &SolveInfo {
                config: &config,
                solution: &solution,
                checks: &checked,
                expected_failures: &failures,
                created: Some("2026-12-01T00:00:00Z".to_string()),
            },
            &nodes,
        );
        fnv(&mut h, text.as_bytes());
    }
    h
}

/// What the house takes at an end of the hand, worked out from the node by hand.
fn rake_by_hand(game: &Game, put: [f64; 2]) -> f64 {
    let called = game.spot.pot + 2.0 * put[0].min(put[1]);
    let take = (called * game.rake.basis_points as f64 / 10_000.0).floor();
    game.rake.cap.map_or(take, |cap| take.min(cap))
}

/// Both players' values, the slow way: every (oop combo, ip combo, river card) deal one at
/// a time through the tree, both following the strategy, the winner paying the rake.
fn values_by_enumeration(game: &Game, strategy: &Strategy) -> [f64; 2] {
    fn walk(
        game: &Game,
        strategy: &Strategy,
        id: usize,
        hands: [usize; 2],
        river: Option<eval::Card>,
    ) -> [f64; 2] {
        let node = &game.tree.nodes[id];
        let pot = game.spot.pot;
        let add = |a: [f64; 2], b: [f64; 2], w: f64| [a[0] + w * b[0], a[1] + w * b[1]];
        match &node.kind {
            NodeKind::Decision {
                player,
                actions,
                children,
            } => {
                let row = strategy.row(game, id, hands[*player]);
                (0..actions.len())
                    .filter(|&a| row[a] > 0.0)
                    .fold([0.0, 0.0], |acc, a| {
                        add(acc, walk(game, strategy, children[a], hands, river), row[a])
                    })
            }
            NodeKind::Chance { cards, children } => {
                let (a, b) = (game.combos[0][hands[0]], game.combos[1][hands[1]]);
                let live: Vec<usize> = (0..cards.len())
                    .filter(|&i| !a.contains(cards[i]) && !b.contains(cards[i]))
                    .collect();
                assert_eq!(live.len(), 44);
                live.iter().fold([0.0, 0.0], |acc, &i| {
                    add(
                        acc,
                        walk(game, strategy, children[i], hands, Some(cards[i])),
                        1.0 / 44.0,
                    )
                })
            }
            NodeKind::Fold { folder } => {
                let rake = rake_by_hand(game, node.put);
                let winner = 1 - folder;
                let mut out = [0.0; 2];
                out[*folder] = -node.put[*folder];
                out[winner] = pot + node.put[*folder] - rake;
                out
            }
            NodeKind::Showdown => {
                let rake = rake_by_hand(game, node.put);
                let board: Vec<eval::Card> = game.spot.board.iter().copied().chain(river).collect();
                let rank =
                    |c: subgame::Combo| eval::eval(&[board.as_slice(), &[c.hi, c.lo]].concat());
                match rank(game.combos[0][hands[0]]).cmp(&rank(game.combos[1][hands[1]])) {
                    std::cmp::Ordering::Greater => [pot + node.put[1] - rake, -node.put[1]],
                    std::cmp::Ordering::Less => [-node.put[0], pot + node.put[0] - rake],
                    std::cmp::Ordering::Equal => [0.5 * (pot - rake), 0.5 * (pot - rake)],
                }
            }
        }
    }
    let (mut total, mut weight) = ([0.0, 0.0], 0.0);
    for (i, a) in game.combos[0].iter().enumerate() {
        for (j, b) in game.combos[1].iter().enumerate() {
            if b.contains(a.hi) || b.contains(a.lo) {
                continue;
            }
            let w = game.weights[0][i] * game.weights[1][j];
            let v = walk(game, strategy, 0, [i, j], None);
            total = [total[0] + w * v[0], total[1] + w * v[1]];
            weight += w;
        }
    }
    [total[0] / weight, total[1] / weight]
}

#[test]
fn raked_values_match_deal_by_deal_enumeration() {
    let ids: &[&str] = if cfg!(debug_assertions) {
        &["r05", "r17"]
    } else {
        &["r05", "r17", "t05"]
    };
    for id in ids {
        for bb in [2.0, 10.0] {
            let game = load(id).with_rake(k1(bb));
            let solved = solve(
                &game,
                &SolveConfig {
                    max_iterations: Some(20),
                    target_exploitability: 0.0,
                    ..SolveConfig::default()
                },
            );
            for (name, strategy) in [
                ("uniform", Strategy::uniform(&game)),
                ("solved", solved.strategy.clone()),
            ] {
                let fast = strategy_values(&game, &strategy, false);
                let slow = values_by_enumeration(&game, &strategy);
                for p in 0..2 {
                    assert!(
                        (fast[p] - slow[p]).abs() < 1e-9,
                        "{id} bb {bb} {name} player {p}: {} by vectors, {} deal by deal",
                        fast[p],
                        slow[p]
                    );
                }
                // The rake is paid: the two values add up to less than the pot, by at most
                // the cap.
                let rake = game.spot.pot - fast[0] - fast[1];
                assert!(
                    rake > 0.0 && rake <= 3.0 * bb + 1e-9,
                    "{id} {name}: rake {rake}"
                );
            }
        }
    }
}

#[test]
fn nash_conv_is_the_sum_of_both_players_gains() {
    let plain = load("r05");
    let game = plain.clone().with_rake(k1(2.0));
    let solved = solve(&game, &SolveConfig::default());
    for (name, strategy) in [
        ("uniform", Strategy::uniform(&game)),
        ("solved", solved.strategy.clone()),
    ] {
        let e = exploitability(&game, &strategy, false);
        let gains: f64 = [OOP, IP]
            .iter()
            .map(|&p| {
                best_response_value(&game, &strategy, p, false)
                    - strategy_value(&game, &strategy, p, false)
            })
            .sum();
        assert!(gains >= -1e-9);
        assert!(
            (e.nash_conv() - gains).abs() < 1e-9,
            "{name}: {} against {gains}",
            e.nash_conv()
        );
        assert!((e.nash_conv_share() - gains / game.spot.pot).abs() < 1e-12);
        assert!((e.value[OOP] + e.value[IP] + e.rake - game.spot.pot).abs() < 1e-9);
        assert!(e.rake > 0.0);
        // The same strategy without the rake: the plain measure, and no rake.
        let unraked = exploitability(&plain, &strategy, false);
        assert_eq!(unraked.rake, 0.0);
        assert_eq!(unraked.nash_conv(), 2.0 * unraked.chips());
    }
    // The solver's own number is the checker's.
    let checked = exploitability(&game, &solved.strategy, false);
    assert!((solved.nash_conv() - checked.nash_conv_share()).abs() < 1e-12);
    assert!((solved.exploitability - checked.pot_share()).abs() < 1e-12);
    assert!(solved.converged);
    assert_eq!(solved.values, checked.value);
    // A raked equilibrium is not the unraked one: the rake changes the play.
    let unraked = solve(&plain, &SolveConfig::default());
    assert_ne!(unraked.strategy, solved.strategy);
}

#[test]
fn a_raked_result_records_the_rake_and_nash_conv() {
    for (rake, raked) in [(Rake::NONE, false), (k1(10.0), true)] {
        let game = load("r05").with_rake(rake);
        let config = SolveConfig::default();
        let solution = solve(&game, &config);
        let nodes = records(&game, &solution.strategy);
        let failures = check_expected(&game.spot, &nodes);
        let checked = checks(&game, &nodes, false).unwrap();
        let text = encode(
            &game,
            &SolveInfo {
                config: &config,
                solution: &solution,
                checks: &checked,
                expected_failures: &failures,
                created: Some("2026-12-01T00:00:00Z".to_string()),
            },
            &nodes,
        );
        let header: serde_json::Value = serde_json::from_str(text.lines().next().unwrap()).unwrap();
        assert_eq!(header.get("rake").is_some(), raked, "{header}");
        assert_eq!(header["solver"].get("nash_conv_pot").is_some(), raked);
        assert_eq!(header["checks"].get("nash_conv_pot").is_some(), raked);
        assert_eq!(header["checks"].get("rake_per_hand").is_some(), raked);
        assert_eq!(header["checks"].get("oop_value_bounds").is_some(), !raked);
        if raked {
            assert_eq!(header["rake"]["basis_points"], 500);
            assert_eq!(header["rake"]["cap"], 30.0);
            let nash_conv = header["checks"]["nash_conv_pot"].as_f64().unwrap();
            let half = header["checks"]["exploitability_pot"].as_f64().unwrap();
            assert!((nash_conv - 2.0 * half).abs() < 2e-8);
            let rake = header["checks"]["rake_per_hand"].as_f64().unwrap();
            let values = &header["checks"]["values"];
            let sum = values["oop"].as_f64().unwrap() + values["ip"].as_f64().unwrap();
            assert!((sum + rake - 100.0).abs() < 1e-5, "{sum} + {rake}");
            // The keys come in the format's order: the rake after the street.
            let at = |key: &str| text.find(&format!("\"{key}\":")).unwrap();
            assert!(at("street") < at("rake") && at("rake") < at("solver"));
        }
    }
}

/// The 40 answer-key spots with K1 added, at three big blinds, solved to the default target
/// (half the NashConv at 0.2% of the pot): every solve converges, half its NashConv is under
/// the plan's target (the check, judged at a big blind of 10, the others reported), and with
/// room to spare the raw NashConv is under it too; the checker agrees with the solver, and
/// the values pay the rake.
fn raked_spots_reach_the_targets(street: &str) {
    let ids: Vec<String> = if street == "river" {
        (1..=30).map(|i| format!("r{i:02}")).collect()
    } else {
        (1..=10).map(|i| format!("t{i:02}")).collect()
    };
    let target = if street == "river" {
        RIVER_TARGET
    } else {
        TURN_TARGET
    };
    let threads = std::thread::available_parallelism().map_or(1, |n| n.get());
    let mut worst: f64 = 0.0;
    for id in &ids {
        let plain = load(id);
        for bb in BIG_BLINDS {
            let game = plain.clone().with_rake(k1(bb));
            let config = SolveConfig {
                max_iterations: Some(20_000),
                threads,
                ..SolveConfig::default()
            };
            let solution = solve(&game, &config);
            let e = exploitability(&game, &solution.strategy, threads > 1);
            let judged = if bb == JUDGED_BIG_BLIND {
                "judged"
            } else {
                "reported"
            };
            println!(
                "{id} bb {bb:>2} ({judged}): {:>4} iterations, NashConv / 2 {:.3}% and NashConv {:.3}% of the pot, rake {:.3} a hand, EV oop {:.3} ip {:.3}",
                solution.iterations,
                100.0 * solution.exploitability,
                100.0 * solution.nash_conv(),
                e.rake,
                solution.values[OOP],
                solution.values[IP],
            );
            assert!(
                solution.converged,
                "{id} bb {bb}: {:?}",
                solution.trace.last()
            );
            assert!(
                solution.exploitability <= target,
                "{id} bb {bb} ({judged}): NashConv / 2 {:.3}%",
                100.0 * solution.exploitability
            );
            assert!(
                solution.nash_conv() <= target,
                "{id} bb {bb}: NashConv {:.3}%",
                100.0 * solution.nash_conv()
            );
            assert!((e.nash_conv_share() - solution.nash_conv()).abs() < 1e-9);
            assert!(
                e.rake > 0.0 && e.rake <= 3.0 * bb + 1e-9,
                "{id} bb {bb}: {}",
                e.rake
            );
            worst = worst.max(solution.nash_conv());
        }
    }
    println!(
        "{street}: largest NashConv {:.3}% of the pot",
        100.0 * worst
    );
}

#[test]
fn raked_river_spots_reach_half_a_percent_as_nash_conv() {
    raked_spots_reach_the_targets("river");
}

#[test]
#[cfg_attr(debug_assertions, ignore = "slow in a debug build: run with --release")]
fn raked_turn_spots_reach_two_percent_as_nash_conv() {
    raked_spots_reach_the_targets("turn");
}

#[test]
fn without_a_rake_solves_are_the_same_bits() {
    // Printed on the commit before Phase 10's rake (7999d95) by the same function.
    let plain = pin_hash(&load);
    let none = pin_hash(&|id: &str| load(id).with_rake(Rake::NONE));
    println!("hash: {plain:#x}");
    assert_eq!(plain, PINNED);
    assert_eq!(none, PINNED);
}

const PINNED: u64 = 0x7487_2700_f776_969a;

#[test]
fn the_binary_solves_a_raked_spot_and_refuses_a_bad_rake() {
    let spot =
        Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../data/answer_keys/spots/r05.json");
    let run = |rake: &str| {
        std::process::Command::new(env!("CARGO_BIN_EXE_subgame-solve"))
            .arg(&spot)
            .args(["--rake", rake])
            .output()
            .unwrap()
    };
    let out = run("5,30");
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    let text = String::from_utf8(out.stdout).unwrap();
    let header: serde_json::Value = serde_json::from_str(text.lines().next().unwrap()).unwrap();
    assert_eq!(header["rake"]["basis_points"], 500);
    assert!(header["solver"]["nash_conv_pot"].as_f64().unwrap() < 0.004);
    let summary = String::from_utf8_lossy(&out.stderr);
    assert!(
        summary.contains("rake 5%, capped at 30 chips, NashConv / 2 ")
            && summary.contains("% and NashConv "),
        "{summary}"
    );
    for bad in ["5,x", "200", "5,3,nfnd"] {
        let out = run(bad);
        assert_eq!(out.status.code(), Some(2), "{bad}");
        assert!(
            String::from_utf8_lossy(&out.stderr).contains("--rake"),
            "{bad}"
        );
    }
}

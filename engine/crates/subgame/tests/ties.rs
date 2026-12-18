//! Hands tied in groups inside a solve (`Solver::set_ties`, ROADMAP S0.3's card-bucket error):
//! groups of one combo leave the solve as it was, to the bit; tied combos play alike at the
//! tied nodes and only there; a group's regret is its combos' regrets weighted by their range
//! weights.
//!
//! ```bash
//! cargo test --release -p subgame --test ties
//! ```

use std::path::{Path, PathBuf};

use subgame::{Game, NodeId, Solver, Spot, Ties};

fn keys_dir() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../data/answer_keys")
}

fn load_game(id: &str) -> Game {
    let path = keys_dir().join("spots").join(format!("{id}.json"));
    let spot = Spot::load(&path).unwrap_or_else(|e| panic!("{id}: {e}"));
    Game::new(spot).unwrap_or_else(|e| panic!("{id}: {e}"))
}

/// Every decision node of the game before its first chance node (the spot's own street).
fn first_street_decisions(game: &Game) -> Vec<NodeId> {
    let mut out = Vec::new();
    let mut stack = vec![0usize];
    while let Some(id) = stack.pop() {
        let node = &game.tree.nodes[id];
        if node.player().is_none() {
            continue;
        }
        out.push(id);
        stack.extend(node.children().iter().copied());
    }
    out.sort_unstable();
    out
}

/// Each combo in a group of its own.
fn single(game: &Game, nodes: Vec<NodeId>) -> Ties {
    Ties {
        nodes,
        group: [0, 1].map(|p| (0..game.n(p) as u32).collect()),
        weight: [0, 1].map(|p| game.weights[p].clone()),
    }
}

/// Combos grouped by the rank of their higher card (13 groups at most).
fn by_high_rank(game: &Game, nodes: Vec<NodeId>) -> Ties {
    Ties {
        nodes,
        group: [0, 1].map(|p| {
            game.combos[p]
                .iter()
                .map(|c| {
                    let [a, b] = c.indices();
                    (a.max(b) / 4) as u32
                })
                .collect()
        }),
        weight: [0, 1].map(|p| game.weights[p].clone()),
    }
}

fn run(game: &Game, ties: Option<Ties>, iterations: u32, parallel: bool) -> Solver<'_> {
    let mut s = Solver::new(game);
    s.parallel = parallel;
    if let Some(t) = ties {
        s.set_ties(t);
    }
    for _ in 0..iterations {
        s.iterate();
    }
    s
}

#[test]
fn groups_of_one_leave_a_river_solve_as_it_was_to_the_bit() {
    let game = load_game("r03");
    let nodes = first_street_decisions(&game);
    let plain = run(&game, None, 60, false);
    let tied = run(&game, Some(single(&game, nodes)), 60, false);
    assert_eq!(plain.regrets(), tied.regrets());
    assert_eq!(plain.average().probs, tied.average().probs);
}

#[test]
fn groups_of_one_leave_a_turn_solve_as_it_was_on_many_threads() {
    if cfg!(debug_assertions) {
        return;
    }
    let game = load_game("t01");
    let nodes = first_street_decisions(&game);
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(3)
        .build()
        .unwrap();
    let (plain, tied) = pool.install(|| {
        (
            run(&game, None, 12, true).average().probs,
            run(&game, Some(single(&game, nodes)), 12, true)
                .average()
                .probs,
        )
    });
    assert_eq!(plain, tied);
}

#[test]
fn tied_combos_play_alike_at_tied_nodes_and_the_tie_costs_the_exact_game() {
    let game = load_game("r05");
    let nodes = first_street_decisions(&game);
    let ties = by_high_rank(&game, nodes.clone());
    let groups = ties.group.clone();
    let plain = run(&game, None, 400, false);
    let tied = run(&game, Some(ties), 400, false);
    let avg = tied.average();
    let cur = tied.current();
    for &node in &nodes {
        let p = game.tree.nodes[node].player().unwrap();
        let k = game.tree.nodes[node].actions().len();
        for strategy in [&avg, &cur] {
            let rows = &strategy.probs[node];
            for i in 0..game.n(p) {
                for j in 0..game.n(p) {
                    if groups[p][i] != groups[p][j] {
                        continue;
                    }
                    for a in 0..k {
                        let (x, y) = (rows[i * k + a], rows[j * k + a]);
                        assert!(
                            (x - y).abs() < 1e-9,
                            "node {node}, combos {i} and {j}: {x} against {y}"
                        );
                    }
                }
            }
        }
    }
    // The tied strategy is a strategy of the exact game, and a coarse one: further from
    // equilibrium there than the untied solve.
    let (e_plain, e_tied) = (plain.exploitability(), tied.exploitability());
    assert!(
        e_tied > 10.0 * e_plain,
        "tied {e_tied} against untied {e_plain}"
    );
}

#[test]
fn a_tie_set_after_an_iteration_is_refused() {
    let game = load_game("r03");
    let nodes = first_street_decisions(&game);
    let mut s = Solver::new(&game);
    s.iterate();
    let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
        s.set_ties(single(&game, nodes));
    }));
    assert!(r.is_err());
}

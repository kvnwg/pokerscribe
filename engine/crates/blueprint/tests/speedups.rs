//! The table game's speed-ups (cards looked up when they are needed, moves taken back
//! instead of played on a copy) change nothing: training with and without them saves the
//! same bytes, for the trainer and for a best response, with pruning and without. The third,
//! paying only the trained player, is checked against the full payoff in `abstract_game`
//! (`winnings_split_like_nlhe`).

mod common;
#[path = "../../cfr/tests/common/plain.rs"]
mod plain;

use std::sync::Arc;

use abstract_game::TableGame;
use blueprint::{ResponseGame, StrategyFile};
use cfr::{Game, Mccfr, MccfrConfig, Node, Rng, Sampling, Solver};
use common::{table, Category};
use plain::Plain;

/// The training options the trainer uses, each with a different path through the traversal.
fn configs(seed: u64) -> Vec<(&'static str, MccfrConfig)> {
    let plain = MccfrConfig::new(Sampling::External, seed);
    let compact = plain
        .compact(100.0)
        .linear(50, 1_000)
        .regret_floor(-31_000.0);
    vec![
        ("plain", plain),
        ("compact and linear", compact),
        ("pruning", compact.pruning(100, -5.0, 0.95)),
        (
            "outcome sampling",
            MccfrConfig::new(Sampling::OUTCOME, seed),
        ),
    ]
}

/// The checkpoint a game's training saves.
fn saved<G: Game + Sync>(game: G, cfg: MccfrConfig, iterations: u64, name: &str) -> Vec<u8>
where
    G::State: Send,
{
    let path = std::env::temp_dir().join(format!("speedups-{}-{name}", std::process::id()));
    let mut solver = Mccfr::new(game, cfg);
    solver.run(iterations);
    if cfg.pruning.is_some() {
        assert!(solver.stats().pruned_actions > 0, "nothing was pruned");
    }
    solver.save(&path).unwrap();
    let bytes = std::fs::read(&path).unwrap();
    std::fs::remove_file(&path).unwrap();
    bytes
}

/// How many iterations: enough for the pruning to start and to skip.
fn iterations() -> u64 {
    if cfg!(debug_assertions) {
        300
    } else {
        3_000
    }
}

#[test]
fn training_a_table_game_saves_the_same_bytes() {
    for (k, (name, cfg)) in configs(21).into_iter().enumerate() {
        for players in [2, 3, 6] {
            let game = || table(players, 8);
            let with = saved(game(), cfg, iterations(), &format!("a{k}{players}"));
            let without = saved(Plain(game()), cfg, iterations(), &format!("b{k}{players}"));
            assert!(with == without, "{name}, {players} players");
        }
    }
}

#[test]
fn training_a_response_saves_the_same_bytes() {
    let mut weak = Mccfr::new(table(3, 8), MccfrConfig::new(Sampling::External, 3));
    weak.run(200);
    let file = StrategyFile::from_table_solver(&weak, None, None, 0.0).file;
    let game = Arc::new(table(3, 8));
    for (k, (name, cfg)) in configs(22).into_iter().enumerate() {
        let response = || ResponseGame::new(game.clone(), &file).unwrap();
        let with = saved(response(), cfg, iterations(), &format!("c{k}"));
        let without = saved(Plain(response()), cfg, iterations(), &format!("d{k}"));
        assert!(with == without, "{name}");
    }
}

/// A walk of every line of random deals: `visit` gives each child as `apply` does and leaves
/// the position as it was, and what `look` keeps changes no key and no payoff.
fn walk(
    game: &TableGame<Category>,
    state: &mut <TableGame<Category> as Game>::State,
    rng: &mut Rng,
) -> u64 {
    let before = *state;
    game.look(state);
    assert_eq!(before, *state);
    match game.node(state) {
        Node::Terminal => {
            for p in 0..game.num_players() {
                assert_eq!(
                    game.utility(&before, p).to_bits(),
                    game.utility(state, p).to_bits()
                );
            }
            1
        }
        Node::Chance => {
            let a = game.sample_chance(state, rng, &mut Vec::new());
            game.visit(state, a, |c| walk(game, c, rng))
        }
        Node::Player(_) => {
            assert_eq!(game.info_key(&before), game.info_key(state));
            let mut actions = Vec::new();
            game.legal_actions(state, &mut actions);
            let mut ends = 0;
            for a in actions {
                let child = cfr::child(game, &before, a);
                ends += game.visit(state, a, |c| {
                    assert_eq!(child, *c);
                    walk(game, c, rng)
                });
                assert_eq!(before, *state);
            }
            ends
        }
    }
}

#[test]
fn visiting_and_looking_change_no_position() {
    for game in &[table(2, 20), table(3, 12), table(4, 6)] {
        let mut rng = Rng::new(23);
        for _ in 0..3 {
            let mut root = game.root();
            assert!(walk(game, &mut root, &mut rng) > 10);
        }
    }
}

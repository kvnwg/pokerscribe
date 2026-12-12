//! Part 5 (play and search lookup of a node's group) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`, the blueprint side: the contract. Gated
//! until part 5 lands; part 5 removes the gate, sets `SHARED_LOOKUP` in `src/table_play.rs`
//! and deletes `tests/bp2_p0_groups.rs`'s refusal check, and every test here passes.
//!
//! - A permuted identity's blueprint plays the unshared one's strategy in the real game:
//!   every decision's real actions and probabilities bit for bit, from every button, on two,
//!   three and six seats; the same stored strategy at every decision point and bucket.
//! - A shared blueprint plays: members of a group read one strategy.

#![cfg(feature = "bp2-contracts")]

mod common;

use abstract_game::{Bucketer, TableGame};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, Rng};
use common::bp2::{coarse, reversed, trained};
use common::{deal, real_table, table, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::Card;

fn blueprint(
    game: TableGame<Category>,
    solver: &Mccfr<TableGame<Category>>,
) -> TableBlueprint<Category> {
    let file = StrategyFile::from_table_solver(solver, None, None, 0.0).file;
    TableBlueprint::new(game, file).unwrap()
}

fn perm(players: usize) -> TableGame<Category> {
    let g = table(players, 8);
    let map = reversed(g.tree());
    g.with_group_map(map).unwrap()
}

/// Every decision of `hands` real hands: the real actions and probabilities, in order.
fn played<B: Bucketer + Sync>(
    bp: &TableBlueprint<B>,
    players: usize,
    hands: usize,
) -> Vec<(String, u64)> {
    let mut rng = Rng::new(31);
    let mut out = ActionProbs::new();
    let mut seen = Vec::new();
    for hand in 0..hands {
        let cards = deal(&mut rng, 2 * players + 5);
        let hole: Vec<[Card; 2]> = (0..players)
            .map(|k| [cards[2 * k], cards[2 * k + 1]])
            .collect();
        let board: [Card; 5] = cards[2 * players..].try_into().unwrap();
        let mut state = real_table(800, hand % players, &hole, board);
        while let Some(p) = state.current_player() {
            out.clear();
            bp.action_probs(&PublicState::new(&state), state.hole_cards(p), &mut out);
            let mut x = rng.next_f64();
            let mut chosen = out.as_slice()[0].0;
            for &(a, prob) in out.as_slice() {
                seen.push((format!("{a:?}"), prob.to_bits()));
                if x < prob {
                    chosen = a;
                    x = f64::INFINITY;
                } else {
                    x -= prob;
                }
            }
            state.apply(chosen).unwrap();
        }
    }
    seen
}

#[test]
fn a_permuted_identity_plays_the_unshared_strategy() {
    for players in [2, 3, 6] {
        let plain = blueprint(
            table(players, 8),
            &trained(table(players, 8), false, 800, 5),
        );
        let other = blueprint(perm(players), &trained(perm(players), false, 800, 5));
        let tree = plain.game().tree();
        for node in 0..tree.len() as u32 {
            let street = tree.node(node).street;
            for bucket in 0..plain.game().buckets()[street.index()] {
                assert_eq!(
                    plain.strategy(node, bucket),
                    other.strategy(node, bucket),
                    "{players} seats: node {node} bucket {bucket}"
                );
            }
        }
        assert_eq!(
            played(&plain, players, 300),
            played(&other, players, 300),
            "{players} seats"
        );
        assert_eq!(plain.off_tree_share(), other.off_tree_share());
    }
}

#[test]
fn members_of_a_group_read_one_strategy() {
    let g = table(3, 8);
    let map = coarse(g.tree());
    let shared = || {
        table(3, 8)
            .with_group_map(coarse(table(3, 8).tree()))
            .unwrap()
    };
    let solver = trained(g.with_group_map(map.clone()).unwrap(), false, 800, 5);
    let bp = blueprint(shared(), &solver);
    for node in 0..map.nodes() as u32 {
        let first = map.shape(map.group_of(node)).first;
        assert_eq!(bp.group_of(node), map.group_of(node));
        assert_eq!(bp.strategy(node, 0), bp.strategy(first, 0), "node {node}");
    }
    assert!(!played(&bp, 3, 100).is_empty());
}

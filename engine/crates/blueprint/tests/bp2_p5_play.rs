//! Part 5 (play and search lookup of a node's group) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`, the blueprint side: the contract. Gated
//! until part 5 lands; part 5 removes the gate, sets `SHARED_LOOKUP` in `src/table_play.rs`
//! and deletes `tests/bp2_wait_p5.rs`, and every test here passes.
//!
//! Every public method of `TableBlueprint` that reads stored numbers at a decision point is
//! compared (review finding 1 of #242: `strategy`, `strategy_into`, `menu_at`,
//! `Strategy::action_probs`, `action_probs_uncounted`, `Strategy::action_prob_for_range`,
//! `mapped_action_prob_for_range`, with `decision_point`, `fallback_point`,
//! `decision_points_mapped` and `reading` beside them):
//!
//! - A permuted identity's blueprint answers as the unshared one, bit for bit: at every
//!   decision point and bucket, and at every decision of real hands (on and off the menu,
//!   every legal kind of action asked about, with and without `last-node`), from every
//!   button, on two, three and six seats, trained with the default and the cloud settings,
//!   with the small blind's limp and with every seat's.
//! - A shared blueprint plays: members of a group answer with one strategy at every bucket,
//!   through every method.
//!
//! LBR6 asks a blueprint only `Strategy::action_probs` and `Strategy::action_prob_for_range`
//! (`lbr6/src/player.rs`, `a6.rs`), both compared here at the states LBR6-wide visits (off-menu
//! raises included). Part 5 also adds one LBR6 value on a permuted identity equal to the plain
//! one, in `lbr6/tests/` (it owns the `lbr6` audit).

#![cfg(feature = "bp2-contracts")]

mod common;

use abstract_game::{Bucketer, GroupMap, TableGame};
use blueprint::{ReadRules, StrategyFile, TableBlueprint};
use cfr::{Mccfr, Rng};
use common::bp2::{coarse, reversed, table_limps, trained_with, Settings, SETTINGS};
use common::{deal, real_table, table, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State};

fn blueprint(
    game: TableGame<Category>,
    solver: &Mccfr<TableGame<Category>>,
    rules: ReadRules,
) -> TableBlueprint<Category> {
    let file = StrategyFile::from_table_solver(solver, None, None, 0.0).file;
    TableBlueprint::new(game, file)
        .unwrap()
        .with_read_rules(rules)
}

/// The two games of a comparison: the unshared game and the same tree with `map`.
fn with(
    game: impl Fn() -> TableGame<Category>,
    map: impl Fn(&TableGame<Category>) -> GroupMap,
) -> TableGame<Category> {
    let g = game();
    let m = map(&g);
    g.with_group_map(m).unwrap()
}

/// A legal action of any kind: fold, check or call, the smallest raise, all in, or a raise
/// in between (off the menu, mostly).
fn any_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(4) {
            0 if legal.fold => return Action::Fold,
            1 if legal.check => return Action::Check,
            1 if legal.call.is_some() => return Action::Call,
            2 | 3 => {
                if let Some(r) = legal.raise {
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return Action::RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

/// The actions worth asking a range question about at `state`: every passive one, the
/// smallest raise, all in and one raise in between.
fn asked(state: &State) -> Vec<Action> {
    let legal = state.legal_actions();
    let mut out = Vec::new();
    if legal.fold {
        out.push(Action::Fold);
    }
    if legal.check {
        out.push(Action::Check);
    }
    if legal.call.is_some() {
        out.push(Action::Call);
    }
    if let Some(r) = legal.raise {
        out.push(Action::RaiseTo(r.min_to));
        out.push(Action::RaiseTo(r.max_to));
        out.push(Action::RaiseTo(r.min_to + (r.max_to - r.min_to) / 3));
    }
    out
}

fn bits(x: &[f64]) -> Vec<u64> {
    x.iter().map(|v| v.to_bits()).collect()
}

/// Every answer of `bp` over `hands` real hands, in order, as text: each decision's
/// `action_probs` and `action_probs_uncounted`, the decision point and its reading,
/// `menu_at`, `fallback_point`, `decision_points_mapped`, and for each asked action
/// `action_prob_for_range` and `mapped_action_prob_for_range` over 40 hands; then the
/// counters. The actions taken are drawn from the strategy three times in four and any legal
/// action otherwise, from one seed, so both blueprints of a comparison see the same hands as
/// long as they answer alike.
fn answers<B: Bucketer + Sync>(
    bp: &TableBlueprint<B>,
    players: usize,
    hands: usize,
) -> Vec<String> {
    let mut rng = Rng::new(31);
    let range: Vec<[Card; 2]> = (0..40)
        .map(|_| {
            let c = deal(&mut rng, 2);
            [c[0], c[1]]
        })
        .collect();
    let mut out = ActionProbs::new();
    let mut seen = Vec::new();
    for hand in 0..hands {
        let cards = deal(&mut rng, 2 * players + 5);
        let hole: Vec<[Card; 2]> = (0..players)
            .map(|k| [cards[2 * k], cards[2 * k + 1]])
            .collect();
        let board: [Card; 5] = cards[2 * players..].try_into().unwrap();
        let stack = [800, 1_000, 1_300][hand % 3];
        let mut state = real_table(stack, hand % players, &hole, board);
        while let Some(p) = state.current_player() {
            let public = PublicState::new(&state);
            let hole = state.hole_cards(p);
            out.clear();
            bp.action_probs(&public, hole, &mut out);
            let probs: Vec<(String, u64)> = out
                .as_slice()
                .iter()
                .map(|&(a, q)| (format!("{a:?}"), q.to_bits()))
                .collect();
            seen.push(format!("probs {probs:?}"));
            let mut quiet = ActionProbs::new();
            bp.action_probs_uncounted(&public, hole, &mut quiet);
            assert_eq!(
                quiet.as_slice(),
                out.as_slice(),
                "uncounted answers as counted"
            );
            seen.push(format!("point {:?}", bp.decision_point(&public)));
            seen.push(format!("reading {:?}", bp.reading(&public)));
            seen.push(format!("menu {:?}", bp.menu_at(&public)));
            seen.push(format!("fallback {:?}", bp.fallback_point(&public)));
            let mapped: Vec<(u32, u64)> = bp
                .decision_points_mapped(&public)
                .into_iter()
                .map(|(n, w)| (n, w.to_bits()))
                .collect();
            seen.push(format!("mapped points {mapped:?}"));
            let live: Vec<[Card; 2]> = range
                .iter()
                .copied()
                .filter(|h| !h.iter().any(|c| public.board().contains(c)))
                .collect();
            for action in asked(&state) {
                let mut r = vec![0.0; live.len()];
                bp.action_prob_for_range(&public, action, &live, &mut r);
                seen.push(format!("range {action:?} {:?}", bits(&r)));
                bp.mapped_action_prob_for_range(&public, action, &live, &mut r);
                seen.push(format!("mapped range {action:?} {:?}", bits(&r)));
            }
            let chosen = if rng.below(4) == 0 {
                any_action(&state, &mut rng)
            } else {
                let mut x = rng.next_f64();
                let mut chosen = out.as_slice()[0].0;
                for &(a, prob) in out.as_slice() {
                    if x < prob {
                        chosen = a;
                        break;
                    }
                    x -= prob;
                }
                chosen
            };
            state.apply(chosen).unwrap();
        }
    }
    seen.push(format!(
        "decisions {} off tree {}",
        bp.decisions(),
        bp.off_tree_share().to_bits()
    ));
    seen
}

/// Every stored strategy, through `strategy` and `strategy_into`, decision point by decision
/// point and bucket by bucket.
fn stored<B: Bucketer + Sync>(bp: &TableBlueprint<B>) -> Vec<Vec<u64>> {
    let tree = bp.game().tree();
    let buckets = bp.game().buckets();
    let mut out = Vec::new();
    for node in 0..tree.len() as u32 {
        let street = tree.node(node).street;
        let n = tree.node(node).num_actions();
        for bucket in 0..buckets[street.index()] {
            let s = bp.strategy(node, bucket);
            let mut into = vec![f64::NAN; n];
            bp.strategy_into(node, bucket, &mut into);
            assert_eq!(bits(&s), bits(&into), "node {node} bucket {bucket}");
            out.push(bits(&s));
        }
    }
    out
}

fn compare(
    game: impl Fn() -> TableGame<Category> + Copy,
    players: usize,
    settings: Settings,
    rules: &str,
    hands: usize,
) {
    let rules = ReadRules::parse(rules).unwrap();
    let iterations = 1_500;
    let plain = blueprint(
        game(),
        &trained_with(game(), false, iterations, 5, settings),
        rules,
    );
    let perm = || with(game, |g| reversed(g.tree()));
    let other = blueprint(
        perm(),
        &trained_with(perm(), false, iterations, 5, settings),
        rules,
    );
    let what = format!("{players} seats, {settings:?}, read {}", rules.name());
    let tree = plain.game().tree();
    for node in 0..tree.len() as u32 {
        assert_eq!(other.group_of(node), tree.len() as u32 - 1 - node, "{what}");
    }
    assert_eq!(
        stored(&plain),
        stored(&other),
        "{what}: the stored strategies"
    );
    let (a, b) = (
        answers(&plain, players, hands),
        answers(&other, players, hands),
    );
    assert_eq!(a.len(), b.len(), "{what}: the same decisions");
    for (i, (x, y)) in a.iter().zip(&b).enumerate() {
        assert_eq!(x, y, "{what}: answer {i}");
    }
}

#[test]
fn a_permuted_identity_answers_as_the_unshared_blueprint() {
    for players in [2, 3, 6] {
        for settings in SETTINGS {
            compare(|| table(players, 8), players, settings, "none", 150);
        }
    }
}

#[test]
fn a_permuted_identity_answers_alike_with_every_read_rule() {
    for rules in ["last-node", "never-all-in+last-node+near-all-in"] {
        compare(|| table(3, 8), 3, Settings::Cloud, rules, 150);
    }
}

#[test]
fn a_permuted_identity_answers_alike_when_every_seat_may_limp() {
    for players in [3, 6] {
        compare(
            || table_limps(players, 8),
            players,
            Settings::Cloud,
            "limp-hu",
            150,
        );
    }
}

#[test]
fn members_of_a_group_read_one_strategy() {
    let shared = || with(|| table(3, 8), |g| coarse(g.tree()));
    let map = coarse(table(3, 8).tree());
    let solver = trained_with(shared(), false, 1_500, 5, Settings::Cloud);
    let bp = blueprint(shared(), &solver, ReadRules::default());
    let buckets = bp.game().buckets();
    let mut shared_groups = 0;
    for node in 0..map.nodes() as u32 {
        let group = map.group_of(node);
        let shape = map.shape(group);
        shared_groups += (shape.members > 1 && shape.first == node) as usize;
        assert_eq!(bp.group_of(node), group);
        for bucket in 0..buckets[shape.street.index()] {
            let mut into = vec![f64::NAN; shape.actions as usize];
            bp.strategy_into(node, bucket, &mut into);
            assert_eq!(
                bits(&bp.strategy(node, bucket)),
                bits(&bp.strategy(shape.first, bucket)),
                "node {node} bucket {bucket}"
            );
            assert_eq!(bits(&into), bits(&bp.strategy(shape.first, bucket)));
        }
    }
    assert!(shared_groups > 10, "the coarse map shares: {shared_groups}");
    // Every method answers on the shared file, and the same twice.
    let a = answers(&bp, 3, 100);
    assert!(a.len() > 1_000, "{}", a.len());
    let again = blueprint(shared(), &solver, ReadRules::default());
    assert_eq!(answers(&again, 3, 100), a);
}

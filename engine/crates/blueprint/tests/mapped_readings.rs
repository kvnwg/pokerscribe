//! `TableBlueprint::mapped_readings_of`, for L3's six-max observer (`oppmodel::observe6`):
//! how the real action taken at a public state is read at each decision point the state can
//! be read as. For random hands with raises of any size, at every decision:
//!
//! - the readings are `decision_points_mapped`'s, kept apart: grouped by node, their
//!   probabilities are its numbers, and a node it gives is left out only where it has no
//!   edge of the action's kind (a raise where the abstract line is all in, say);
//! - an action the node plays exactly is weight 1 on each edge that lands on it, and any
//!   other is one edge at 1 or two edges whose weights sum to 1;
//! - where the history has a single reading, the likelihood of the action for any hand (the
//!   weights times the stored strategy) is `mapped_action_prob_for_range`'s, the number the
//!   search's range reading already uses.

mod common;

use abstract_game::Bucketer;
use blueprint::TableBlueprint;
use cfr::Rng;
use common::{deal, real_table, table_play, table_trained, Category};
use lbr::PublicState;
use nlhe::{Action, Card, State};

fn random_action(state: &State, rng: &mut Rng) -> Action {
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

/// The number of edges at decision point `at`.
fn edges_of(bp: &TableBlueprint<Category>, at: u32) -> usize {
    bp.game().tree().actions(at).count()
}

#[test]
fn mapped_readings_are_the_mapped_decision_points_kept_apart() {
    let n = 3;
    let solver = table_trained(n, 40, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let bp = table_play(&solver);
    let mut rng = Rng::new(61);
    let (mut decisions, mut split, mut single) = (0, 0, 0);
    let (mut off_menu, mut exact, mut unreadable) = (0, 0, 0);
    for hand in 0..400 {
        let cards = deal(&mut rng, 2 * n + 5);
        let hole: Vec<[Card; 2]> = (0..n).map(|k| [cards[2 * k], cards[2 * k + 1]]).collect();
        let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
        let stack = [4_000, 6_000][hand % 2];
        let button = hand % n;
        let mut real = real_table(stack, button, &hole, board);
        while real.current_player().is_some() {
            let public = PublicState::new(&real);
            let points = bp.decision_points_mapped(&public);
            let action = random_action(&real, &mut rng);
            let readings = bp.mapped_readings_of(&public, action);
            decisions += 1;
            // Grouped by node, the readings are the mapped decision points.
            let mut grouped: Vec<(u32, f64)> = Vec::new();
            for r in &readings {
                match grouped.iter_mut().find(|(x, _)| *x == r.node) {
                    Some(e) => e.1 += r.prob,
                    None => grouped.push((r.node, r.prob)),
                }
            }
            for (a, p) in &grouped {
                let q = points.iter().find(|x| x.0 == *a).map(|x| x.1);
                assert!(
                    q.is_some_and(|q| (p - q).abs() < 1e-12),
                    "{points:?} {readings:?}"
                );
            }
            // A node left out has no edge of the action's kind.
            for (at, _) in points.iter().filter(|x| grouped.iter().all(|g| g.0 != x.0)) {
                let kinds: Vec<Action> = bp.game().tree().actions(*at).collect();
                let has = |f: fn(&Action) -> bool| kinds.iter().any(f);
                let raise = has(|a| matches!(a, Action::RaiseTo(_)));
                let readable = match action {
                    Action::Fold => has(|a| *a == Action::Fold),
                    Action::Check | Action::Call => {
                        raise || has(|a| matches!(a, Action::Check | Action::Call))
                    }
                    Action::RaiseTo(_) => raise,
                };
                assert!(!readable, "{action:?} at {at}: {kinds:?}");
                unreadable += 1;
            }
            assert!(readings.windows(2).all(|w| w[0].node <= w[1].node));
            split += (readings.len() > 1) as usize;
            // Each reading's edges: weight 1 on every edge that lands on the action, or one
            // edge, or two edges whose weights sum to 1.
            for r in &readings {
                let edges = edges_of(&bp, r.node);
                assert!(!r.taken.is_empty());
                for &(i, w) in &r.taken {
                    assert!(i < edges && w > 0.0 && w <= 1.0, "{r:?}");
                }
                let total: f64 = r.taken.iter().map(|t| t.1).sum();
                if r.taken.iter().all(|t| t.1 == 1.0) {
                    exact += (r.taken.len() > 1) as usize;
                } else {
                    assert_eq!(r.taken.len(), 2, "{r:?}");
                    assert!((total - 1.0).abs() < 1e-12, "{r:?}");
                    assert!(r.taken[0].0 != r.taken[1].0);
                    off_menu += 1;
                }
            }
            // One reading: the likelihood for each hand is the range reading's.
            if let [r] = readings.as_slice() {
                if (r.prob - 1.0).abs() < 1e-12 {
                    single += 1;
                    let hands: Vec<[Card; 2]> = (0..8)
                        .map(|_| {
                            let c = deal(&mut rng, 2);
                            [c[0], c[1]]
                        })
                        .filter(|h| {
                            !public.board().contains(&h[0]) && !public.board().contains(&h[1])
                        })
                        .collect();
                    let mut want = vec![0.0; hands.len()];
                    bp.mapped_action_prob_for_range(&public, action, &hands, &mut want);
                    for (h, w) in hands.iter().zip(&want) {
                        let bucket = Category.bucket(*h, public.board());
                        let sigma = bp.strategy(r.node, bucket);
                        let got: f64 = r.taken.iter().map(|&(i, x)| x * sigma[i]).sum();
                        assert!((got - w).abs() < 1e-12, "{got} {w} {r:?}");
                    }
                }
            }
            real.apply(action).unwrap();
        }
    }
    assert!(
        decisions > 1_500 && split > 40 && single > 800 && off_menu > 50 && unreadable > 50,
        "{decisions} {split} {single} {off_menu} {exact} {unreadable}"
    );
}

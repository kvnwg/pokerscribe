//! A table blueprint at a real six-max table (Phase 8): seated in the arena through its
//! `lbr::Strategy`, as `blueprint:<file>` seats a table file from Python
//! (engine/crates/search/src/agents.rs), every action it returns is legal, AIVAT corrects every
//! one of its decisions (the chances it reports are the ones it drew with, and its answers
//! elsewhere depend only on what it sees), a seed plays the same match on any number of
//! threads, and it beats the arena's rule bot and random bot.

mod common;

use std::sync::Arc;

use arena::{bots, run_match, Agent, MatchConfig, MatchReport, Player, View};
use blueprint::TableBlueprint;
use common::{table_play, table_trained, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Deal, State, MAX_PLAYERS};

/// What `view` shows, as a State: its own cards and the board in sight, every other card
/// made up, as the Python bindings' `visible_state` does.
fn visible_state(view: &View<'_>) -> State {
    let n = view.num_players();
    let shown: Vec<Option<[Card; 2]>> = (0..n).map(|seat| view.shown(seat)).collect();
    let mut used = 0u64;
    for &c in shown.iter().flatten().flatten().chain(view.board()) {
        used |= 1 << c;
    }
    let mut spare = (0..52 as Card).filter(move |&c| used & (1 << c) == 0);
    let mut hole = [[0 as Card; 2]; MAX_PLAYERS];
    for (pair, seen) in hole.iter_mut().zip(&shown) {
        *pair = match seen {
            Some(cards) => *cards,
            None => [spare.next().unwrap(), spare.next().unwrap()],
        };
    }
    let mut board = [0 as Card; 5];
    for (k, slot) in board.iter_mut().enumerate() {
        *slot = match view.board().get(k) {
            Some(&c) => c,
            None => spare.next().unwrap(),
        };
    }
    let deal = Deal::new(&hole[..n], board).expect("distinct cards");
    let mut state = State::new(&view.config(), deal).expect("a valid deal");
    for m in view.history() {
        state.apply(m.action).expect("the history was legal");
    }
    state
}

/// The blueprint in one seat: its action drawn from its probabilities with `View::pick`.
struct Seated {
    bp: Arc<TableBlueprint<Category>>,
    probs: ActionProbs,
    weights: Vec<f64>,
}

impl Player for Seated {
    fn act(&mut self, view: &View<'_>) -> Action {
        self.probs.clear();
        let state = visible_state(view);
        self.bp
            .action_probs(&PublicState::new(&state), view.hole(), &mut self.probs);
        self.weights.clear();
        self.weights
            .extend(self.probs.as_slice().iter().map(|&(_, p)| p));
        self.probs.as_slice()[view.pick(&self.weights)].0
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(self.probs.as_slice())
    }

    fn chances_at(&self, view: &View<'_>, out: &mut Vec<(Action, f64)>) -> bool {
        let state = visible_state(view);
        let mut probs = ActionProbs::new();
        self.bp
            .action_probs(&PublicState::new(&state), view.hole(), &mut probs);
        out.extend_from_slice(probs.as_slice());
        true
    }
}

fn seated(bp: &Arc<TableBlueprint<Category>>) -> Agent {
    let bp = Arc::clone(bp);
    Agent::new("table blueprint", move || {
        Box::new(Seated {
            bp: Arc::clone(&bp),
            probs: ActionProbs::new(),
            weights: Vec::new(),
        })
    })
}

/// Everything but the timing.
fn same(a: &MatchReport, b: &MatchReport) -> bool {
    a.results == b.results && a.hands == b.hands && a.adjusted_hands == b.adjusted_hands
}

#[test]
fn a_table_blueprint_plays_six_max_in_the_arena() {
    let bp = Arc::new(table_play(&table_trained(
        6,
        8,
        if cfg!(debug_assertions) { 300 } else { 3_000 },
    )));
    let deals = if cfg!(debug_assertions) { 60 } else { 400 };
    for (opponent, stack) in [("tag", 800), ("mixed", 800), ("random", 2_500)] {
        // The blueprint in one seat, the bot in the five others, every deal replayed with
        // the lineup rotated through the seats; 8 big blinds deep as the abstract game, then
        // deeper.
        let mut config = MatchConfig::one_against_the_rest(6, deals, 17).with_aivat();
        config.stack = stack;
        let agents = [bots::builtin(opponent).unwrap(), seated(&bp)];
        let report = run_match(&config, &agents).unwrap();
        assert_eq!(report.hands, 6 * deals);
        let me = &report.results[1];
        assert_eq!(me.agent, "table blueprint");
        assert_eq!(me.illegal_actions, 0, "against {opponent}");
        let aivat = me.aivat.as_ref().unwrap();
        assert!(aivat.corrected_decisions > deals, "{aivat:?}");
        assert_eq!(aivat.unknown_decisions, 0, "{aivat:?}");
        assert_eq!(
            aivat.unexplained_decisions, 0,
            "against {opponent}: {aivat:?}"
        );
        let se = aivat.minus_main_se.unwrap();
        assert!(aivat.minus_main.abs() < 4.0 * se + 1e-9, "{aivat:?}");
        // Trained for 3,000 iterations it already beats the rule bot and the random one
        // (by about 10 SE at 400 deals); the debug build's 300 are too few to say.
        if !cfg!(debug_assertions) && opponent != "mixed" {
            assert!(
                aivat.bb_per_100 > 4.0 * aivat.se.unwrap(),
                "against {opponent}: {aivat:?}"
            );
        }
        eprintln!(
            "against {opponent} at {stack}: {:.1} ± {:.1} bb/100, AIVAT {:.1} ± {:.1}",
            me.bb_per_100,
            me.se.unwrap(),
            aivat.bb_per_100,
            aivat.se.unwrap()
        );
        // The same seed, the same match, on one thread or three.
        let mut one = config.clone();
        one.threads = 1;
        let mut three = config.clone();
        three.threads = 3;
        assert!(same(
            &run_match(&one, &agents).unwrap(),
            &run_match(&three, &agents).unwrap()
        ));
    }
}

/// `blueprint::seat`, the seat `blueprint table-match` plays a file with, plays as the seat
/// here (the py crate's): the same match to the last digit, AIVAT included, against a bot
/// and against itself.
#[test]
fn the_seat_module_plays_as_the_bindings_seat() {
    let bp = Arc::new(table_play(&table_trained(
        6,
        8,
        if cfg!(debug_assertions) { 300 } else { 3_000 },
    )));
    let deals = if cfg!(debug_assertions) { 30 } else { 200 };
    let mut config = MatchConfig::one_against_the_rest(6, deals, 29).with_aivat();
    config.stack = 800;
    let module = || blueprint::seat::answering_agent("table blueprint", Arc::clone(&bp));
    for (here, there) in [
        (
            [bots::builtin("tag").unwrap(), seated(&bp)],
            [bots::builtin("tag").unwrap(), module()],
        ),
        ([seated(&bp), seated(&bp)], [module(), module()]),
    ] {
        let a = run_match(&config, &here).unwrap();
        let b = run_match(&config, &there).unwrap();
        assert!(same(&a, &b), "{:?}\n{:?}", a.results, b.results);
        let me = &b.results[1];
        assert_eq!(me.illegal_actions, 0);
        assert_eq!(me.aivat.as_ref().unwrap().unexplained_decisions, 0);
    }
}

/// Mean and SE of per-deal samples.
fn mean_se(x: &[f64]) -> (f64, f64) {
    let n = x.len() as f64;
    let mean = x.iter().sum::<f64>() / n;
    let var = x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / (n - 1.0);
    (mean, (var / n).sqrt())
}

/// Phase 8's AIVAT check (256M among five 64M, 50,000 deals) failed at 2.11 SE on a 2 SE
/// bar, which an unbiased AIVAT does 9% of the time over its two checks; the same match on
/// the gate's two other seeds agreed (docs/research/runs/variance/README.md). This checks
/// six-max AIVAT with table blueprints at a finer scale than that check could: AIVAT minus
/// the main figure and AIVAT minus the real chips, deal by deal, within 3.5 SE of 0;
/// identical agents within 3.5 SE of 0 on AIVAT; and the SEs right, the 30 batches of deals
/// giving z whose mean square is between 0.4 and 2 (about 1 when the SEs are right).
#[test]
#[ignore = "slow: about 2.5 minutes on 4 cores"]
fn six_max_aivat_has_no_bias_on_table_blueprints_at_scale() {
    let early = Arc::new(table_play(&table_trained(6, 20, 2_000)));
    let late = Arc::new(table_play(&table_trained(6, 20, 30_000)));
    let deals = 60_000u64;
    let batches = 30usize;
    for (label, agents, stack, seed) in [
        ("identical", [seated(&early), seated(&early)], 2_000, 61),
        (
            "late among five early",
            [seated(&early), seated(&late)],
            2_000,
            62,
        ),
        (
            "the same at 100bb",
            [seated(&early), seated(&late)],
            10_000,
            63,
        ),
    ] {
        let mut config = MatchConfig::one_against_the_rest(6, deals, seed).with_aivat();
        config.stack = stack;
        let (report, rows) = arena::run_match_rows(&config, &agents, 1).unwrap();
        let me = report.result_of(1).unwrap();
        let aivat = me.aivat.as_ref().unwrap();
        assert_eq!(aivat.unexplained_decisions, 0, "{label}");
        assert_eq!(aivat.unknown_decisions, 0, "{label}");
        // Per deal, in bb/100: AIVAT minus main, AIVAT minus the real chips.
        let per_100 = 100.0 / config.big_blind as f64 / 6.0;
        let minus_main: Vec<f64> = rows
            .chunks(6)
            .map(|d| d.iter().map(|r| r.aivat - r.main).sum::<f64>() * per_100)
            .collect();
        let minus_actual: Vec<f64> = rows
            .chunks(6)
            .map(|d| d.iter().map(|r| r.aivat - r.actual).sum::<f64>() * per_100)
            .collect();
        let (m, se) = mean_se(&minus_main);
        assert!(
            (m - aivat.minus_main).abs() < 1e-9 && (se - aivat.minus_main_se.unwrap()).abs() < 1e-9
        );
        for (what, x) in [("minus main", &minus_main), ("minus actual", &minus_actual)] {
            let (m, se) = mean_se(x);
            assert!(
                (m / se).abs() < 3.5,
                "{label}: AIVAT {what} {m:+.3} ± {se:.3}"
            );
            let size = x.len() / batches;
            let mean_square = x
                .chunks(size)
                .take(batches)
                .map(|b| {
                    let (m, se) = mean_se(b);
                    (m / se).powi(2)
                })
                .sum::<f64>()
                / batches as f64;
            assert!(
                (0.4..2.0).contains(&mean_square),
                "{label}: AIVAT {what}, the batches' mean square z {mean_square:.2}"
            );
            eprintln!(
                "{label}: AIVAT {what} {m:+.3} ± {se:.3} bb/100, batches' z² {mean_square:.2}"
            );
        }
        if label == "identical" {
            let z = aivat.bb_per_100 / aivat.se.unwrap();
            assert!(z.abs() < 3.5, "{label}: {}", report.summary());
        }
        eprintln!(
            "{label}: main {:+.2} ± {:.2}, AIVAT {:+.2} ± {:.2} bb/100 (SE x {:.3})",
            me.bb_per_100,
            me.se.unwrap(),
            aivat.bb_per_100,
            aivat.se.unwrap(),
            aivat.se_ratio.unwrap()
        );
    }
}

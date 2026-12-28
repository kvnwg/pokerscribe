//! Strategy files of games that share storage and let everybody limp
//! (`docs/research/runs/shared_tree/README.md`): `limp: merged` with a `share` rule.
//!
//! Everything is held against the same game with `limp: everyone`, whose tree has every line apart and
//! whose sharing the design's own tests cover. The groups have the same numbers in both, so one seed must
//! give the same training to the bit, by today's trainer and by the fast one, and the files must play alike.

mod common;

use std::path::PathBuf;
use std::sync::Arc;

use abstract_game::{Card, ShareSpec, TableGame, TableRules};
use arena::{run_match_rows, Agent, MatchConfig};
use blueprint::seat::answering_agent;
use blueprint::small::make::{check_with, make_with};
use blueprint::train::{check_groups, open_groups};
use blueprint::{with_limp, FileGame, LimpRule, Load, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use common::{deal, real_table, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, State};

const PLAYERS: usize = 3;
const STACK: u32 = 20;
/// Two opens and two re-raises, so that lines of several sizes share.
const RICH: &str = "spec:pre_hu=2x+1l,2.5x+1.5l,a/3x,1.25,a/a pre_mw=2x+1l,2.5x+1.5l,a/3x,1.25,a/a open_sb=2x+1l,3x+1.5l,a \
    flop_hu=0.75,a/a turn_hu=1,a/a river_hu=1,a/a flop_mw=0.5,a/a turn_mw=0.66,a/a river_mw=a/a limp=merged";

fn game(limp: LimpRule) -> TableGame<Category> {
    let menus = with_limp(blueprint::table_menus(RICH).unwrap(), Some(limp));
    let rules = TableRules::default();
    let game = TableGame::for_sharing(PLAYERS, STACK, rules, &menus, Category, 1 << 24).unwrap();
    game.shared(&ShareSpec::spr13()).unwrap()
}

fn solver(limp: LimpRule, sampling: Sampling, hands: Option<u32>) -> Mccfr<TableGame<Category>> {
    let cfg = MccfrConfig::new(sampling, 11)
        .compact(100.0)
        .regret_floor(-3.1e6)
        .linear(50, 400);
    solver_with(limp, sampling, hands, cfg)
}

fn solver_with(
    limp: LimpRule,
    sampling: Sampling,
    hands: Option<u32>,
    mut cfg: MccfrConfig,
) -> Mccfr<TableGame<Category>> {
    let game = game(limp);
    let layout = game.dense_layout().unwrap();
    cfg.hands_per_deal = hands;
    match sampling {
        Sampling::EveryHand => Mccfr::every_hand(game, cfg, layout),
        _ => Mccfr::dense(game, cfg, layout),
    }
}

fn file(s: &Mccfr<TableGame<Category>>) -> StrategyFile {
    StrategyFile::from_table_solver(s, None, None, 0.0).file
}

const WAYS: [(Sampling, Option<u32>, u64); 3] = [
    (Sampling::External, None, 4_000),
    (Sampling::EveryHand, None, 600),
    (Sampling::EveryHand, Some(128), 1_500),
];

#[test]
fn a_shared_graph_trains_and_plays_as_the_shared_full_tree() {
    for (sampling, hands, rounds) in WAYS {
        let [full, graph] = [LimpRule::Everyone, LimpRule::Merged].map(|limp| {
            let mut s = solver(limp, sampling, hands);
            s.run(rounds);
            s
        });
        assert!(graph.game().tree().len() < full.game().tree().len());
        let (a, b) = (file(&full), file(&graph));
        assert_eq!(b.header.format, 2, "a shared game's format");
        assert_eq!(
            a.probs, b.probs,
            "{sampling:?}, {hands:?}: the same numbers"
        );
        assert!(b.header.visited > 1_000, "{}", b.header.visited);
        let a = TableBlueprint::new(game(LimpRule::Everyone), a).unwrap();
        let b = TableBlueprint::new(game(LimpRule::Merged), b).unwrap();
        plays_alike(&a, &b);
    }
}

/// Real hands with moves on and off the menu, limps among them: every answer, one hand's and a whole
/// range's (what the reading of ranges uses), is the same to the bit.
fn plays_alike(a: &dyn Strategy, b: &dyn Strategy) {
    let mut rng = Rng::new(5);
    let hands: Vec<[Card; 2]> = (0..60)
        .map(|_| deal(&mut rng, 2).try_into().unwrap())
        .collect();
    let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<_>>();
    let (mut decisions, mut limps) = (0, 0);
    for hand in 0..300 {
        let cards = deal(&mut rng, 2 * PLAYERS + 5);
        let hole: Vec<[Card; 2]> = (0..PLAYERS)
            .map(|s| [cards[2 * s], cards[2 * s + 1]])
            .collect();
        let mut real: State = real_table(
            2_000,
            hand % PLAYERS,
            &hole,
            cards[2 * PLAYERS..].try_into().unwrap(),
        );
        while let Some(seat) = real.current_player() {
            let public = PublicState::new(&real);
            let (mut x, mut y) = (ActionProbs::new(), ActionProbs::new());
            a.action_probs(&public, real.hole_cards(seat), &mut x);
            b.action_probs(&public, real.hole_cards(seat), &mut y);
            assert_eq!(x.as_slice(), y.as_slice());
            let legal = real.legal_actions();
            let mut moves = vec![];
            if legal.check {
                moves.push(Action::Check);
            }
            if legal.call.is_some() {
                moves.push(Action::Call);
            }
            if let Some(r) = legal.raise {
                let any = r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32;
                moves.extend([Action::RaiseTo(r.min_to), Action::RaiseTo(any)]);
            }
            if legal.fold && rng.below(3) == 0 {
                moves.push(Action::Fold);
            }
            let action = moves[rng.below(moves.len())];
            let live: Vec<_> = hands
                .iter()
                .copied()
                .filter(|h| !h.iter().any(|c| public.board().contains(c)))
                .collect();
            let (mut x, mut y) = (vec![0.5; live.len()], vec![0.25; live.len()]);
            a.action_prob_for_range(&public, action, &live, &mut x);
            b.action_prob_for_range(&public, action, &live, &mut y);
            assert_eq!(bits(&x), bits(&y), "{action:?}");
            decisions += 1;
            limps += (public.board().is_empty() && action == Action::Call && real.max_bet() == 100)
                as u32;
            real.apply(action).unwrap();
        }
    }
    assert!(
        decisions > 1_000 && limps > 50,
        "{decisions} decisions, {limps} limps"
    );
}

struct Folder(PathBuf);

impl Folder {
    fn new(name: &str) -> Folder {
        let dir = std::env::temp_dir().join(format!("shared-limps-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        Folder(dir)
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

#[test]
fn stopped_and_resumed_it_is_the_run_in_one_session_and_the_small_form_keeps_every_number() {
    let dir = Folder::new("files");
    let mut once = solver(LimpRule::Merged, Sampling::EveryHand, Some(128));
    once.run(900);
    let checkpoint = dir.0.join("checkpoint.ckpt");
    let mut again = solver(LimpRule::Merged, Sampling::EveryHand, Some(128));
    for stop in [130, 511] {
        again.run(stop - again.iterations());
        open_groups(&dir.0, again.game().game_info().groups.as_ref()).unwrap();
        again.save(&checkpoint).unwrap();
        let game = game(LimpRule::Merged);
        check_groups(&checkpoint, game.game_info().groups.as_ref()).unwrap();
        let layout = game.dense_layout().unwrap();
        again = Mccfr::resume_every_hand(game, layout, &checkpoint).unwrap();
    }
    again.run(900 - again.iterations());
    let whole = file(&once);
    assert_eq!(whole.to_bytes(), file(&again).to_bytes());

    let [old, new] = ["old.bps", "new.bps"].map(|f| dir.0.join(f));
    whole.save(&old).unwrap();
    let layout = whole.check_game(once.game()).unwrap();
    make_with(&old, &new, &layout).unwrap();
    assert!(check_with(&old, &new, &layout).unwrap().is_same());
    let open = |path, load| {
        TableBlueprint::from_open(
            game(LimpRule::Merged),
            StrategyFile::open(path, load).unwrap(),
        )
        .unwrap()
    };
    plays_alike(&open(&old, Load::Read), &open(&new, Load::Map));
    // A file is for its own sharing: the full tree's game has the same groups and another tree.
    assert!(whole.check_game(&game(LimpRule::Everyone)).is_err());
}

/// Many lines write to one group here, so threads meet there more often than in a game that shares nothing.
/// Whatever each thread added is in the shared numbers at the end, with copies of the busiest rows and without.
#[test]
fn threads_lose_no_update_where_many_lines_share() {
    const SCALE: f64 = 100.0;
    for merge_every in [0, 16] {
        let cfg = MccfrConfig::new(Sampling::EveryHand, 11)
            .compact(SCALE)
            .threads(4);
        let mut s = solver_with(LimpRule::Merged, Sampling::EveryHand, Some(128), cfg);
        s.set_sharing(cfr::Sharing {
            patient: merge_every > 0,
            merge_every,
        });
        s.count_updates();
        s.run(6_000);
        let (mut regrets, mut sums) = (0, 0.0);
        s.for_each_set(|_, r, q| {
            regrets += r.iter().map(|x| (x * SCALE).round() as i64).sum::<i64>();
            sums += q.iter().sum::<f64>();
        });
        let added = s.added();
        assert!(added.strategies > 100_000, "{added:?}");
        assert_eq!(regrets, added.regrets);
        assert!(
            (sums - added.strategies as f64).abs() < 1.0,
            "{sums} of {}",
            added.strategies
        );
    }
}

/// Files of the shared game by today's trainer and by the fast one play each other level: half of A among
/// two B minus B among two A, on the same deals, in bb/100. A file from few rounds loses clearly, so the
/// test can fail.
#[test]
fn the_fast_trainer_s_shared_file_plays_as_well_as_the_old_one_s() {
    const OLD: u64 = 3_000_000;
    const FAST: u64 = 60_000;
    let train = |sampling, hands, seed, rounds: u64| {
        let cfg = MccfrConfig::new(sampling, seed)
            .compact(100.0)
            .regret_floor(-3.1e6)
            .linear(rounds / 200, rounds / 2);
        let mut s = solver_with(LimpRule::Merged, sampling, hands, cfg);
        s.run(rounds);
        file(&s)
    };
    let (old, fast, few) = std::thread::scope(|s| {
        let old = s.spawn(|| train(Sampling::External, None, 1_319_112, OLD));
        let few = s.spawn(|| train(Sampling::EveryHand, Some(128), 1_319_113, FAST / 100));
        let fast = train(Sampling::EveryHand, Some(128), 1_319_113, FAST);
        (old.join().unwrap(), fast, few.join().unwrap())
    });
    let seat = |name: &str, file: StrategyFile| {
        let played = TableBlueprint::new(game(LimpRule::Merged), file).unwrap();
        answering_agent(name, Arc::new(played))
    };
    let (old, fast, few) = (seat("old", old), seat("fast", fast), seat("few", few));
    let ahead = |a: &Agent, b: &Agent| {
        // A block is one deal, played from every seat both ways round.
        let [x, y] = [(a, b), (b, a)].map(|(one, two)| {
            let mut config = MatchConfig::new(&[0, 1, 1], 60_000, 1_319_114);
            (config.stack, config.shared_randomness) = (2_000, true);
            let (_, hands) = run_match_rows(&config, &[one.clone(), two.clone()], 0).unwrap();
            hands
        });
        let deals: Vec<f64> = x
            .chunks(PLAYERS)
            .zip(y.chunks(PLAYERS))
            .map(|(x, y)| x.iter().zip(y).map(|(x, y)| x.main - y.main).sum::<f64>())
            .map(|sum| sum / (2 * PLAYERS) as f64)
            .collect();
        let n = deals.len() as f64;
        let mean = deals.iter().sum::<f64>() / n;
        let spread = deals.iter().map(|d| (d - mean).powi(2)).sum::<f64>();
        (mean, (spread / (n - 1.0) / n).sqrt())
    };
    let (gap, error) = ahead(&fast, &old);
    println!("the fast trainer's file against the old one's: {gap:+.2} +- {error:.2}");
    let (weak, weak_error) = ahead(&few, &old);
    println!("a hundredth of its rounds: {weak:+.2} +- {weak_error:.2}");
    assert!(error < 1.5 && gap.abs() < 5.0, "{gap} +- {error}");
    assert!(weak < -5.0, "{weak} +- {weak_error}");
}

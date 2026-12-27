//! ABR6's engine side: its features see no hidden card and are what the arena agent reads, its
//! grids offer only legal and distinct actions, the held-out grid is refused without a
//! registered gate, the training table repeats exactly and resumes from a saved generator,
//! the `menu` grid offers the target's own raises, the network file is read as written, and
//! an evaluation match against a player who plays as it does comes out exactly even.

use std::sync::Arc;

use abr6::agent::Pick;
use abr6::grid::{Grid, MAX_COLUMNS};
use abr6::{encode, evaluate, Evaluation, Mlp, SharedTarget, TableEnv, TENSOR_LEN};
use arena::{MatchConfig, View};
use blueprint::{Load, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, Card, Config, Deal, State};

fn call_target() -> SharedTarget {
    abr6::target("call", None, Load::Map).unwrap()
}

fn shuffle<T>(rng: &mut Rng, items: &mut [T]) {
    for i in (1..items.len()).rev() {
        let j = rng.below(i + 1);
        items.swap(i, j);
    }
}

fn random_deal(rng: &mut Rng, players: usize) -> ([[Card; 2]; 6], [Card; 5]) {
    let mut deck: Vec<Card> = (0..52).collect();
    shuffle(rng, &mut deck);
    let mut hole = [[0; 2]; 6];
    for (s, h) in hole.iter_mut().enumerate().take(players) {
        *h = [deck[2 * s], deck[2 * s + 1]];
    }
    let b = 2 * players;
    (
        hole,
        [deck[b], deck[b + 1], deck[b + 2], deck[b + 3], deck[b + 4]],
    )
}

fn state_of(players: usize, hole: &[[Card; 2]; 6], board: [Card; 5], history: &[Action]) -> State {
    let config = Config::new(&vec![10_000; players], 50, 100, 0, 0).unwrap();
    let mut s = State::new(&config, Deal::new(&hole[..players], board).unwrap()).unwrap();
    for &a in history {
        s.apply(a).unwrap();
    }
    s
}

/// A random legal action: fold, check or call, or a raise of any size.
fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(5) {
            0 if legal.fold => return Action::Fold,
            1 | 2 if legal.check => return Action::Check,
            1 | 2 if legal.call.is_some() => return Action::Call,
            3 | 4 => {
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

/// Random decisions of random hands at tables of 2 to 6: (players, cards, board, history).
fn decisions(count: usize, seed: u64) -> Vec<(usize, [[Card; 2]; 6], [Card; 5], Vec<Action>)> {
    let mut rng = Rng::new(seed);
    let mut out = Vec::new();
    while out.len() < count {
        let players = 2 + rng.below(5);
        let (hole, board) = random_deal(&mut rng, players);
        let mut s = state_of(players, &hole, board, &[]);
        let mut history = Vec::new();
        while !s.is_terminal() {
            if rng.below(3) == 0 {
                out.push((players, hole, board, history.clone()));
            }
            let a = random_action(&s, &mut rng);
            s.apply(a).unwrap();
            history.push(a);
        }
    }
    out
}

fn features(state: &State) -> Vec<f32> {
    let me = state.current_player().unwrap();
    let mut x = vec![0.0f32; TENSOR_LEN];
    encode(&PublicState::new(state), me, state.hole_cards(me), &mut x);
    x
}

fn bits(x: &[f32]) -> Vec<u32> {
    x.iter().map(|v| v.to_bits()).collect()
}

#[test]
fn the_features_see_no_hidden_card() {
    let mut rng = Rng::new(11);
    for (players, hole, board, history) in decisions(400, 3) {
        let s = state_of(players, &hole, board, &history);
        let me = s.current_player().unwrap();
        let x = features(&s);
        assert!(x.iter().all(|v| v.is_finite()));
        // Every card the player can't see, dealt again.
        let shown = s.board().len();
        let mut seen = 0u64;
        for &c in hole[me].iter().chain(&board[..shown]) {
            seen |= 1 << c;
        }
        let mut rest: Vec<Card> = (0..52).filter(|&c| seen & (1 << c) == 0).collect();
        shuffle(&mut rng, &mut rest);
        let mut other = hole;
        let mut k = 0;
        for (q, h) in other.iter_mut().enumerate().take(players) {
            if q != me {
                *h = [rest[k], rest[k + 1]];
                k += 2;
            }
        }
        let mut b2 = board;
        for slot in b2.iter_mut().skip(shown) {
            *slot = rest[k];
            k += 1;
        }
        let t = state_of(players, &other, b2, &history);
        assert_eq!(
            bits(&x),
            bits(&features(&t)),
            "a hidden card changed the features"
        );
    }
}

#[test]
fn the_arena_agent_reads_what_the_table_reads() {
    for (players, hole, board, history) in decisions(300, 4) {
        let s = state_of(players, &hole, board, &history);
        let me = s.current_player().unwrap();
        let view = View::new(&s, me, 9);
        let seen = lbr6::visible_state(&view);
        let mut x = vec![0.0f32; TENSOR_LEN];
        encode(&PublicState::new(&seen), me, view.hole(), &mut x);
        assert_eq!(bits(&x), bits(&features(&s)));
    }
}

#[test]
fn size_grids_offer_legal_distinct_actions() {
    let t = call_target();
    for name in ["wide-t", "fcpa"] {
        let g = Grid::named(name, false).unwrap();
        assert!(g.columns() <= MAX_COLUMNS);
        assert_eq!(g.column_names().len(), g.columns());
        let mut opts = Vec::new();
        let mut raises_seen = 0;
        for (players, hole, board, history) in decisions(400, 5) {
            let s = state_of(players, &hole, board, &history);
            g.options(&s, &*t, &mut opts);
            let legal = s.legal_actions();
            assert_eq!(opts.len(), g.columns());
            assert_eq!(opts[0].is_some(), legal.fold);
            assert!(opts[1].is_some());
            let mut amounts = Vec::new();
            for a in opts.iter().flatten() {
                assert!(legal.allows(*a), "{name}: {a:?} is not legal");
                if let Action::RaiseTo(x) = a {
                    assert!(!amounts.contains(x), "{name}: {x} twice");
                    amounts.push(*x);
                }
            }
            assert_eq!(amounts.is_empty(), legal.raise.is_none());
            raises_seen += amounts.len();
        }
        assert!(raises_seen > 0);
    }
    // The wide-t grid: fold, check or call, and LBR6-wide-T's ten sizes.
    assert_eq!(Grid::named("wide-t", false).unwrap().columns(), 12);
}

/// `wide-t:open=4.9` has wide-t's columns and wide-t's amounts, but for the biggest open.
#[test]
fn another_biggest_open_changes_that_column_alone() {
    let grids = ["wide-t", "wide-t:open=4.9"].map(|name| Grid::named(name, false).unwrap());
    assert_eq!(grids[1].name, "wide-t:open=4.9");
    let config = nlhe::Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let after = |line: &[Action]| {
        let hole: Vec<[nlhe::Card; 2]> = (0..6).map(|s| [2 * s, 2 * s + 1]).collect();
        let deal = nlhe::Deal::new(&hole, [40, 41, 42, 43, 44]).unwrap();
        let mut state = State::new(&config, deal).unwrap();
        line.iter().for_each(|&a| state.apply(a).unwrap());
        state
    };
    let calls = [&[Action::Call; 5][..], &[Action::Check]].concat();
    for (line, first_raise) in [(vec![], true), (vec![Action::Fold; 2], true), (vec![Action::RaiseTo(250)], false), (calls, false)] {
        let state = after(&line);
        let [wide, other] = grids.each_ref().map(|grid| {
            let mut out = Vec::new();
            grid.options(&state, &*call_target(), &mut out);
            out
        });
        let changed: Vec<_> = (0..wide.len()).filter(|&c| wide[c] != other[c]).map(|c| (wide[c], other[c])).collect();
        let expected = [(Some(Action::RaiseTo(500)), Some(Action::RaiseTo(490)))];
        assert_eq!(changed, if first_raise { &expected[..] } else { &[] }, "{line:?}");
    }
    for name in ["wide-t:open=", "wide-t:open=x", "wide-t:open=3.5", "wide-t:open=9", "wide-t:open=NaN"] {
        assert!(Grid::named(name, false).is_err(), "{name}");
    }
}

#[test]
fn the_held_out_grid_needs_a_registered_gate() {
    assert!(Grid::named("wide-h", false).is_err());
    assert!(Grid::named("wide-h", true).is_ok());
    let dir = std::env::temp_dir().join(format!("abr6-gate-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let seeds = dir.join("seeds.json");
    std::fs::write(
        &seeds,
        r#"{"allocations": [{"name": "gate-test", "seeds": [1, 2]},
                             {"name": "s0-test", "seeds": [3, 4]}]}"#,
    )
    .unwrap();
    let run = |extra: &[&str]| {
        let mut args: Vec<String> = ["columns", "--grid", "wide-h", "--seeds"]
            .iter()
            .map(|s| s.to_string())
            .collect();
        args.push(seeds.display().to_string());
        args.extend(extra.iter().map(|s| s.to_string()));
        abr6::cli::main_with(&args)
    };
    assert!(run(&[]).is_err(), "no gate");
    assert!(run(&["--gate", "gate-other"]).is_err(), "not registered");
    assert!(
        run(&["--gate", "s0-test"]).is_err(),
        "not a gate's allocation"
    );
    let ok = run(&["--gate", "gate-test"]).unwrap();
    assert_eq!(ok.lines().count(), 11);
    std::fs::remove_dir_all(&dir).unwrap();
}

/// Plays `batches` batches, the learner choosing a legal column from a hash of its features;
/// returns every observation's bits and every payoff.
fn play(env: &mut TableEnv, batches: usize) -> (Vec<u32>, Vec<(usize, f64)>) {
    let (mut games, mut tens, mut masks) = (Vec::new(), Vec::new(), Vec::new());
    let mut seen = Vec::new();
    let mut paid = Vec::new();
    let width = env.grid().columns();
    for _ in 0..batches {
        let mut ended = env.reset();
        while env.num_waiting() > 0 {
            env.observe(&mut games, &mut tens, &mut masks);
            seen.extend(tens.iter().map(|v| v.to_bits()));
            let mut actions = Vec::new();
            for k in 0..games.len() {
                let h = tens[k * TENSOR_LEN..(k + 1) * TENSOR_LEN]
                    .iter()
                    .fold(0u64, |h, v| h.rotate_left(5) ^ u64::from(v.to_bits()));
                let legal: Vec<u32> = (0..width as u32)
                    .filter(|&c| masks[k * width + c as usize] == 1)
                    .collect();
                actions.push(legal[(h % legal.len() as u64) as usize]);
            }
            ended.extend(env.step(&actions).unwrap());
        }
        let mut done = vec![false; env.episodes()];
        for e in &ended {
            assert!(!done[e.game], "a hand ended twice");
            done[e.game] = true;
            assert!(e.payoff >= -10_000.0 && e.payoff <= 50_000.0);
        }
        assert!(done.iter().all(|&d| d), "a hand did not end");
        paid.extend(ended.iter().map(|e| (e.game, e.payoff)));
    }
    (seen, paid)
}

#[test]
fn the_table_repeats_exactly_and_resumes_from_its_saved_generator() {
    let make = || {
        TableEnv::new(
            call_target(),
            Grid::named("wide-t", false).unwrap(),
            6,
            100,
            16,
            77,
        )
        .unwrap()
    };
    let mut a = make();
    let mut b = make();
    let first = play(&mut a, 3);
    assert_eq!(first, play(&mut b, 3));
    // Resume after one batch from the saved state.
    let mut c = make();
    play(&mut c, 1);
    let (state, resets) = c.rng_state();
    let mut d = make();
    d.set_rng_state(state, resets).unwrap();
    let tail_c = play(&mut c, 2);
    let tail_d = play(&mut d, 2);
    assert_eq!(tail_c, tail_d);
    assert_eq!(a.illegal_target(), 0);
    // A wrong number of actions, or a masked column, is refused.
    let mut e = make();
    e.reset();
    assert!(e.step(&[]).is_err());
}

#[test]
fn the_learner_sits_in_every_seat() {
    let mut env = TableEnv::new(
        call_target(),
        Grid::named("fcpa", false).unwrap(),
        6,
        100,
        6,
        1,
    )
    .unwrap();
    let (mut games, mut tens, mut masks) = (Vec::new(), Vec::new(), Vec::new());
    let mut positions = [0usize; 6];
    for _ in 0..6 {
        env.reset();
        // Against a caller every learner acts before the flop: one decision in each game.
        env.observe(&mut games, &mut tens, &mut masks);
        assert_eq!(games.len(), 6);
        for k in 0..games.len() {
            let pos = (0..6).find(|&p| tens[k * TENSOR_LEN + p] == 1.0).unwrap();
            positions[pos] += 1;
        }
        while env.num_waiting() > 0 {
            let n = env.num_waiting();
            env.step(&vec![1; n]).unwrap();
        }
    }
    assert_eq!(positions, [6; 6]);
}

/// A three-player lab blueprint at 20 big blinds, trained briefly.
fn lab_blueprint() -> Arc<TableBlueprint<lbr6::lab::Category>> {
    let game = || lbr6::lab::game(3, 20, "six-lean", lbr6::lab::Category).unwrap();
    let iterations = if cfg!(debug_assertions) { 200 } else { 2_000 };
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

#[test]
fn the_menu_grid_offers_the_targets_own_raises() {
    let bp = lab_blueprint();
    let target: SharedTarget = bp.clone();
    let grid = Grid::named("menu", false).unwrap();
    let mut env = TableEnv::new(Arc::clone(&target), grid.clone(), 3, 20, 64, 9).unwrap();
    let (mut games, mut tens, mut masks) = (Vec::new(), Vec::new(), Vec::new());
    let mut raises = 0;
    for _ in 0..4 {
        env.reset();
        while env.num_waiting() > 0 {
            env.observe(&mut games, &mut tens, &mut masks);
            let mut actions = Vec::new();
            for (k, (_, opts)) in env.options().enumerate() {
                // Raises in the menu, smallest first, as the target's own decision offers them.
                let got: Vec<u32> = opts[2..]
                    .iter()
                    .flatten()
                    .map(|a| match a {
                        Action::RaiseTo(x) => *x,
                        other => panic!("{other:?} in a raise column"),
                    })
                    .collect();
                let mut sorted = got.clone();
                sorted.sort_unstable();
                sorted.dedup();
                assert_eq!(got, sorted);
                raises += got.len();
                // Take the largest column on offer, to reach deep into the tree.
                let last = (0..grid.columns())
                    .rev()
                    .find(|&c| masks[k * grid.columns() + c] == 1);
                actions.push(last.unwrap() as u32);
            }
            env.step(&actions).unwrap();
        }
    }
    assert!(raises > 0);
    assert_eq!(env.illegal_target(), 0);
    // A target with no menu: fold and check or call only.
    let mut plain = TableEnv::new(call_target(), grid, 3, 20, 8, 9).unwrap();
    plain.reset();
    for (_, opts) in plain.options() {
        assert!(opts[2..].iter().all(Option::is_none));
    }
}

#[test]
fn a_mixed_grid_is_wide_on_its_side_of_the_flop_and_the_menu_on_the_other() {
    let bp = lab_blueprint();
    let [wide, menu, before, after] =
        ["wide-t", "menu", "wide-t-before", "wide-t-after"].map(|n| Grid::named(n, false).unwrap());
    let raises = |grid: &Grid, s: &nlhe::State| {
        let mut opts = Vec::new();
        grid.options(s, &*bp, &mut opts);
        assert_eq!(opts.len(), grid.columns());
        opts.into_iter().flatten().collect::<Vec<Action>>()
    };
    for grid in [&before, &after] {
        assert!(grid.columns() <= MAX_COLUMNS);
        assert_eq!(grid.column_names().len(), grid.columns());
    }
    let (mut differ_before, mut differ_after) = (0, 0);
    let mut env = TableEnv::new(bp.clone(), wide.clone(), 3, 20, 64, 9).unwrap();
    for _ in 0..4 {
        env.reset();
        while env.num_waiting() > 0 {
            let states: Vec<nlhe::State> = env.waiting_states().cloned().collect();
            for s in &states {
                let (all, own) = (raises(&wide, s), raises(&menu, s));
                let first = s.street() == nlhe::Street::Preflop;
                assert_eq!(raises(&before, s), if first { all.clone() } else { own.clone() });
                assert_eq!(raises(&after, s), if first { own.clone() } else { all.clone() });
                *(if first { &mut differ_before } else { &mut differ_after }) += usize::from(all != own);
            }
            // Checks and calls, so that hands reach the later streets.
            env.step(&vec![1; states.len()]).unwrap();
        }
    }
    assert!(differ_before > 0 && differ_after > 0);
}

#[test]
fn small_bets_are_folded_to_in_proportion_and_nothing_else_changes() {
    let bp = lab_blueprint();
    let small = abr6::target::Small(bp.clone());
    // Hands without a raise before the flop; after it every third move is the least bet or raise that is allowed.
    let table = nlhe::Config::new(&[2_000; 3], 50, 100, 0, 0).unwrap();
    let mut dice = nlhe::Rng::new(9);
    let (mut cut, mut same) = (0, 0);
    for seed in 0..300 {
        let mut now = nlhe::State::from_seed(&table, seed);
        while !now.is_terminal() {
            {
                let s = &now;
                let public = lbr::PublicState::new(s);
                let hole = s.hole_cards(s.current_player().unwrap());
                let (mut a, mut b) = (lbr::ActionProbs::new(), lbr::ActionProbs::new());
                lbr::Strategy::action_probs(&*bp, &public, hole, &mut a);
                lbr::Strategy::action_probs(&small, &public, hole, &mut b);
                assert!((a.total() - b.total()).abs() < 1e-9);
                let fold = (a.prob(Action::Fold), b.prob(Action::Fold));
                for &(action, p) in a.as_slice() {
                    let mut one = [0.0];
                    lbr::Strategy::action_prob_for_range(&small, &public, action, &[hole], &mut one);
                    assert!((one[0] - b.prob(action)).abs() < 1e-6, "{action:?}");
                    match action {
                        Action::Fold => {}
                        Action::Call => assert!((b.prob(action) - p - (fold.0 - fold.1)).abs() < 1e-9),
                        _ => assert_eq!(b.prob(action), p),
                    }
                }
                if fold.1 == fold.0 {
                    same += 1;
                } else {
                    cut += 1;
                    assert_ne!(s.street(), nlhe::Street::Preflop);
                    // The first bet of a street: its share of the pot before it. The lab's smallest is a third of the pot or more.
                    if abstract_game::raises_this_street(s) == 1 {
                        let x = s.max_bet() as f64 / (s.pot() - s.bets().iter().sum::<u32>()) as f64;
                        let left = fold.1 / fold.0;
                        assert!(left <= x * 1.32 / (0.32 * (1.0 + x)) + 1e-9 && left >= x / (1.0 + x), "a bet of {x}: {left} of the folds left");
                    }
                }
            }
            let legal = now.legal_actions();
            let action = match legal.raise {
                Some(range) if now.street() != nlhe::Street::Preflop && dice.below(3) == 0 => Action::RaiseTo(range.min_to),
                _ if legal.check => Action::Check,
                _ => Action::Call,
            };
            now.apply(action).unwrap();
        }
    }
    assert!(cut > 20 && same > 20, "{cut} {same}");
}

#[test]
fn big_raises_before_the_flop_are_called_less_in_proportion_and_nothing_else_changes() {
    let bp = lab_blueprint();
    let big = abr6::target::Big(bp.clone());
    // Before the flop every third move or so is a raise to 2 to 7 times what stands; after it everybody checks.
    let table = nlhe::Config::new(&[20_000; 3], 50, 100, 0, 0).unwrap();
    let mut dice = nlhe::Rng::new(11);
    let (mut cut, mut same) = (0, 0);
    for seed in 0..300 {
        let mut now = nlhe::State::from_seed(&table, seed);
        // The last raise's size, the biggest of the menu there and whether it may be cut at all.
        let mut faced: Option<(f64, f64)> = None;
        while !now.is_terminal() {
            {
                let s = &now;
                let public = lbr::PublicState::new(s);
                let hole = s.hole_cards(s.current_player().unwrap());
                let (mut a, mut b) = (lbr::ActionProbs::new(), lbr::ActionProbs::new());
                lbr::Strategy::action_probs(&*bp, &public, hole, &mut a);
                lbr::Strategy::action_probs(&big, &public, hole, &mut b);
                assert!((a.total() - b.total()).abs() < 1e-9);
                for action in a.as_slice().iter().map(|x| x.0).chain([Action::Fold]) {
                    let mut one = [0.0];
                    lbr::Strategy::action_prob_for_range(&big, &public, action, &[hole], &mut one);
                    assert!((one[0] - b.prob(action)).abs() < 1e-6, "{action:?}");
                    if matches!(action, Action::RaiseTo(_) | Action::Check) {
                        assert_eq!(b.prob(action), a.prob(action));
                    }
                }
                let raise = a.as_slice().iter().filter(|x| matches!(x.0, Action::RaiseTo(_))).map(|x| x.1).sum::<f64>();
                let (was, is) = (a.prob(Action::Call), b.prob(Action::Call));
                match faced.filter(|_| s.street() == nlhe::Street::Preflop) {
                    Some((x, most)) if x > most => {
                        let kept = (1.0 + most) / (1.0 + x);
                        assert!((is - ((was + raise) * kept - raise).max(0.0).min(was)).abs() < 1e-9, "{was} {raise} {kept} {is}");
                        cut += usize::from(is < was);
                    }
                    _ => {
                        assert_eq!(was, is);
                        same += 1;
                    }
                }
            }
            let legal = now.legal_actions();
            let action = match legal.raise {
                Some(range) if now.street() == nlhe::Street::Preflop && dice.below(3) == 0 => {
                    let to = (now.max_bet() * (2 + dice.below(6) as u32)).clamp(range.min_to, range.max_to);
                    let public = lbr::PublicState::new(&now);
                    let known = abr6::Target::menu(&*bp, &public).unwrap_or_default();
                    let known = known.iter().filter_map(|a| match a {
                        Action::RaiseTo(y) if *y < range.max_to => Some(abstract_game::pot_fraction(&now, *y)),
                        _ => None,
                    });
                    let most = known.fold(f64::NEG_INFINITY, f64::max);
                    let small = blueprint::commits(&now, to) || most == f64::NEG_INFINITY;
                    faced = (!small).then(|| (abstract_game::pot_fraction(&now, to), most));
                    Action::RaiseTo(to)
                }
                _ if legal.check => Action::Check,
                _ => Action::Call,
            };
            now.apply(action).unwrap();
        }
    }
    assert!(cut > 20 && same > 20, "{cut} {same}");
}

/// A network that always gives column `best` the most weight.
fn constant_policy(columns: usize, best: usize) -> Mlp {
    let hidden = 4;
    let mut bias = vec![0.0; columns];
    bias[best] = 50.0;
    let json = serde_json::json!({
        "format": "pokerscribe-abr6-policy/1",
        "activation": "tanh",
        "features": abr6::FEATURES,
        "layers": [
            {"rows": hidden, "cols": TENSOR_LEN,
             "weights": vec![0.001; hidden * TENSOR_LEN], "bias": vec![0.0; hidden]},
            {"rows": columns, "cols": hidden,
             "weights": vec![0.0; columns * hidden], "bias": bias},
        ],
    });
    Mlp::from_json(&json.to_string()).unwrap()
}

#[test]
fn the_network_file_is_read_as_written() {
    let json = serde_json::json!({
        "format": "pokerscribe-abr6-policy/1",
        "activation": "tanh",
        "layers": [
            {"rows": 2, "cols": 3, "weights": [1.0, 0.0, -1.0, 0.5, 0.5, 0.5], "bias": [0.0, 0.1]},
            {"rows": 3, "cols": 2, "weights": [1.0, 0.0, 0.0, 1.0, 1.0, -1.0], "bias": [0.0, 0.0, 0.2]},
        ],
    });
    let m = Mlp::from_json(&json.to_string()).unwrap();
    let x = [0.5f32, -1.0, 0.25];
    let h = [
        (0.5f64 - 0.25).tanh(),
        (0.5 * (0.5 - 1.0 + 0.25) + 0.1f64).tanh(),
    ];
    let z = m.logits(&x);
    let want = [h[0], h[1], h[0] - h[1] + 0.2];
    for (a, b) in z.iter().zip(want) {
        assert!((a - b).abs() < 1e-12, "{a} vs {b}");
    }
    let p = m.probs(&x, &[true, false, true]);
    assert_eq!(p[1], 0.0);
    assert!((p.iter().sum::<f64>() - 1.0).abs() < 1e-12);
    // A wrong format or a mismatched layer is refused.
    let mut bad = json.clone();
    bad["format"] = "something-else".into();
    assert!(Mlp::from_json(&bad.to_string()).is_err());
    let mut bad = json.clone();
    bad["layers"][1]["cols"] = 3.into();
    assert!(Mlp::from_json(&bad.to_string()).is_err());
}

#[test]
fn checking_down_against_a_caller_is_exactly_even() {
    // The policy always checks or calls, as the target does: every hand is checked down by
    // the six players, and over a deal's six replays ABR6 plays each seat's cards once, so it
    // wins exactly nothing in real chips and in all-in equity. A6 scores each showdown against
    // every hand the opponent could have held, so it is 0 only in expectation: within 4 SE.
    let grid = Grid::named("wide-t", false).unwrap();
    let policy = Arc::new(constant_policy(grid.columns(), 1));
    for pick in [Pick::Sample, Pick::Greedy] {
        let mut config = MatchConfig::new(&[0; 6], 12, 5).with_block(4);
        config.threads = 2;
        config.max_runouts = Some(300);
        let ev = Evaluation {
            policy: Arc::clone(&policy),
            policy_name: "constant",
            target: call_target(),
            against: "call",
            grid: grid.clone(),
            pick,
            a6: true,
        };
        let r = evaluate(&ev, &config).unwrap();
        assert_eq!(r.illegal_abr6, 0);
        assert_eq!(r.illegal_target, 0);
        assert_eq!(r.hands, 72);
        for f in [r.actual, r.all_in_equity] {
            assert!(f.bb_per_100.abs() < 1e-9, "{f:?}");
        }
        let a6 = r.a6.unwrap();
        assert!(a6.bb_per_100.abs() < 4.0 * a6.se.unwrap(), "{a6:?}");
    }
}

#[test]
fn raising_against_a_folder_wins_the_blinds() {
    // The policy always raises (fcpa's pot column); the target folds whenever it faces a bet,
    // so everyone before ABR6 folds and its raise takes the blinds. From the four seats
    // before the blinds it wins 150 chips; from the small blind, 100 (the big blind's); in
    // the big blind it never acts, the small blind folding to it: 50. 600 + 100 + 50 = 750
    // chips over a deal's 6 hands.
    let grid = Grid::named("fcpa", false).unwrap();
    let policy = Arc::new(constant_policy(grid.columns(), 2));
    let mut config = MatchConfig::new(&[0; 6], 8, 3);
    config.threads = 1;
    let ev = Evaluation {
        policy,
        policy_name: "raiser",
        target: abr6::target("fold", None, Load::Map).unwrap(),
        against: "fold",
        grid,
        pick: Pick::Greedy,
        a6: false,
    };
    let r = evaluate(&ev, &config).unwrap();
    let want = 750.0 / 6.0;
    assert!((r.actual.bb_per_100 - want).abs() < 1e-9, "{:?}", r.actual);
}

#[test]
fn a_target_without_its_rare_moves_opens_by_name() {
    let probs = |spec: &str| -> Vec<Vec<(Action, f64)>> {
        let t = abr6::target(spec, None, Load::Map).unwrap();
        decisions(400, 77)
            .into_iter()
            .map(|(players, hole, board, history)| {
                let state = state_of(players, &hole, board, &history);
                let mut out = lbr::ActionProbs::new();
                t.action_probs(&PublicState::new(&state), hole[state.current_player().unwrap()], &mut out);
                out.as_slice().to_vec()
            })
            .collect()
    };
    let folds = |all: &[Vec<(Action, f64)>]| all.iter().flatten().filter(|x| x.0 == Action::Fold).count();
    let some = probs("overfold:0.1");
    assert!(folds(&some) > 0);
    // A tenth is under a fifth: what is left is the caller. It is over a twentieth: nothing changes.
    assert_eq!(probs("cut:0.2:overfold:0.1"), probs("call"));
    assert_eq!(folds(&probs("cut:0.05:overfold:0.1")), folds(&some));
    for wrong in ["cut:0.2", "cut:2:call", "cut:0.2:nobody", "quick:/nowhere", "quick:/nowhere?groups=/nowhere"] {
        assert!(abr6::target(wrong, None, Load::Map).is_err(), "{wrong}");
    }
}

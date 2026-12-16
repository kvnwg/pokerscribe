//! The preflop search on a small trained blueprint (the same one as `tests/agent.rs`): off
//! by default and nothing changes; on, it searches only after an opponent's off-menu raise,
//! plays legal actions, keeps the hand held in its range, repeats exactly, and re-solves
//! after an off-tree raise with its earlier decision fixed. And the preflop leaf tables.

use std::sync::Arc;

use abstract_game::{preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Street};
use blueprint::{Blueprint, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal, State};
use search::cards::{combo_cards, combo_index, mix, NUM_COMBOS};
use search::leaf::{
    build, build_part, build_reference, flop_starts, lane_of, BuildConfig, LeafTables, Start,
    BOTH_LANES, MODICUM_LANES,
};
use search::solve::LeafChoice;
use search::street::Kind;
use search::{PreflopSettings, SearchAgent, Settings};

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

/// 20 big blinds, the standard menu: opens to 2, 2.5 and 3 big blinds and all in.
fn blueprint() -> Arc<Blueprint<Category>> {
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(3_000);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    Arc::new(Blueprint::new(AbstractGame::new(config, Category).unwrap(), file).unwrap())
}

fn config(start: Start, deals: u64, lanes: usize) -> BuildConfig {
    BuildConfig {
        deals,
        seed: 3,
        block: 4096,
        lanes,
        start,
        rake: Default::default(),
    }
}

fn tables(bp: &Blueprint<Category>, start: Start, deals: u64, lanes: usize) -> LeafTables {
    let strategy = std::env::current_exe().unwrap(); // any file: only hashed
    build(bp, &strategy, &config(start, deals, lanes), |_| {}).unwrap()
}

struct Setup {
    bp: Arc<Blueprint<Category>>,
    leaf: Arc<LeafTables>,
    preflop: Arc<LeafTables>,
}

fn setup() -> Setup {
    let bp = blueprint();
    let leaf = Arc::new(tables(&bp, Start::Turn, 20_000, MODICUM_LANES));
    let preflop = Arc::new(tables(&bp, Start::Flop, 20_000, MODICUM_LANES));
    Setup { bp, leaf, preflop }
}

fn fast() -> Settings {
    Settings {
        flop_iterations: 40,
        turn_iterations: 16,
        river_iterations: 60,
        prune: 0.02,
        ..Settings::default()
    }
}

fn on() -> Settings {
    Settings {
        preflop: Some(PreflopSettings {
            iterations: 200,
            ..PreflopSettings::default()
        }),
        ..fast()
    }
}

impl Setup {
    /// The agent with `settings`, the flop's leaf tables and the preflop's.
    fn agent(&self, settings: Settings) -> SearchAgent<Category> {
        SearchAgent::new(Arc::clone(&self.bp), Some(Arc::clone(&self.leaf)), settings)
            .with_preflop_leaf(Some(Arc::clone(&self.preflop)))
    }
}

/// A hand at 2,000 chips, blinds 50 and 100, the button (the small blind) in seat 0, after
/// `actions`.
fn hand(seed: u64, actions: &[Action]) -> State {
    let config = Config::new(&[2_000, 2_000], 50, 100, 0, 0).unwrap();
    let mut cards: Vec<u8> = (0..52).collect();
    let mut x = seed;
    for i in 0..9 {
        x = mix(x.wrapping_add(i as u64 + 1));
        let j = i + (x % (52 - i as u64)) as usize;
        cards.swap(i, j);
    }
    let deal = Deal::new(
        &[[cards[0], cards[1]], [cards[2], cards[3]]],
        [cards[4], cards[5], cards[6], cards[7], cards[8]],
    )
    .unwrap();
    let mut s = State::new(&config, deal).unwrap();
    for &a in actions {
        s.apply(a).unwrap();
    }
    s
}

fn probs_of(s: &dyn Strategy, state: &State) -> Vec<(Action, f64)> {
    let seat = state.current_player().unwrap();
    let mut p = ActionProbs::new();
    s.action_probs(&PublicState::new(state), state.hole_cards(seat), &mut p);
    p.as_slice().to_vec()
}

fn uniform(seed: u64) -> f64 {
    (mix(seed) >> 11) as f64 / (1u64 << 53) as f64
}

/// Plays a hand from `start` to the end: `agent` in seat `me`, the blueprint in the other
/// seat, the draws from `seed`. Calls `look` before each of the agent's decisions.
fn play(
    agent: &SearchAgent<Category>,
    bp: &Blueprint<Category>,
    mut state: State,
    me: usize,
    seed: u64,
    mut look: impl FnMut(&State),
) {
    let mut step = 0;
    while !state.is_terminal() {
        let seat = state.current_player().unwrap();
        let mut p = ActionProbs::new();
        let public = PublicState::new(&state);
        if seat == me {
            look(&state);
            agent.action_probs(&public, state.hole_cards(seat), &mut p);
        } else {
            bp.action_probs(&public, state.hole_cards(seat), &mut p);
        }
        step += 1;
        let a = p.sample(uniform(seed * 1000 + step)).unwrap();
        state.apply(a).unwrap();
    }
}

#[test]
fn the_preflop_leaf_tables_are_the_same_on_any_threads_in_parts_and_in_range() {
    let bp = blueprint();
    let nodes = flop_starts(&bp);
    assert!(nodes.len() > 10, "{} flop starts", nodes.len());
    for &n in &nodes {
        assert_eq!(bp.game().tree().node(n).street, Street::Flop);
    }
    // Parts and threads: the reference build bit for bit.
    let c = BuildConfig {
        deals: 3_000,
        seed: 11,
        block: 700,
        lanes: MODICUM_LANES,
        start: Start::Flop,
        rake: Default::default(),
    };
    let reference = build_reference(&bp, &nodes, &c);
    assert_eq!(reference.len(), nodes.len() * MODICUM_LANES * 169 * 169);
    for threads in [1, 3] {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .unwrap();
        pool.install(|| {
            let whole = build_part(&bp, &nodes, &c, &|| false, |_| {}).unwrap();
            assert!(whole.q == reference, "{threads} thread(s)");
            let mut joined = Vec::new();
            for chunk in nodes.chunks(5) {
                joined.extend(build_part(&bp, chunk, &c, &|| false, |_| {}).unwrap().q);
            }
            assert!(joined == reference, "parts, {threads} thread(s)");
        });
    }
    // The header says what they are; every value is a share the stacks allow.
    let t = tables(&bp, Start::Flop, 6_000, MODICUM_LANES);
    assert_eq!(t.header.start, Start::Flop);
    assert_eq!(t.header.buckets, 169);
    assert_eq!(t.header.nodes, nodes);
    for &n in &nodes {
        for lane in 0..MODICUM_LANES {
            let q = t.table(n, lane).unwrap();
            assert_eq!(q.len(), 169 * 169);
            assert!(q
                .iter()
                .all(|v| v.is_finite() && (-20.0..=21.0).contains(v)));
        }
    }
    // Aces against seven-deuce: the aces' share is larger, whoever holds them, wherever
    // the flop starts (a cell is the big blind's class times 169 plus the small blind's).
    let class = |name: &str| abstract_game::class_from_name(name).unwrap() as usize;
    let (aa, o72) = (class("AA"), class("72o"));
    for &n in &nodes {
        let q = t.table(n, 0).unwrap();
        assert!(q[aa * 169 + o72] > q[o72 * 169 + aa], "node {n}");
    }
    // Sixteen lanes hold the seven bit for bit.
    let sixteen = tables(&bp, Start::Flop, 6_000, BOTH_LANES);
    for &n in &nodes {
        for lane in 0..MODICUM_LANES {
            let [sb, bb] = search::leaf::lane_choices(MODICUM_LANES, lane);
            let l16 = lane_of(BOTH_LANES, sb, bb).unwrap();
            assert!(t.table(n, lane).unwrap() == sixteen.table(n, l16).unwrap());
        }
    }
}

#[test]
fn the_leaf_job_builds_the_preflop_tables() {
    use search::leaf_job::{run, JobConfig, JobEnd};
    let bp = blueprint();
    let dir = std::env::temp_dir().join(format!("search-pfleaf-job-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    let strategy = std::env::current_exe().unwrap(); // any file: only hashed
    let config = JobConfig {
        strategy: strategy.clone(),
        tables: None,
        deals: 2_000,
        seed: 3,
        part_nodes: 7,
        lanes: MODICUM_LANES,
        out: None,
        start: Start::Flop,
        rake: Default::default(),

        cells: None,
    };
    assert!(config.out_name().ends_with(".pfleaf"));
    let bad = JobConfig {
        out: Some("t.leaf".into()),
        ..config.clone()
    };
    assert!(run(&bp, &bad, &dir, false, &|| false, &mut |_| {}).is_err());
    let mut events = Vec::new();
    let end = run(&bp, &config, &dir, false, &|| false, &mut |v| {
        events.push(v)
    })
    .unwrap();
    assert_eq!(events[0]["start"], "flop");
    let JobEnd::Done(path) = end else {
        panic!("not done")
    };
    let job = LeafTables::load(&path).unwrap();
    let one = build(
        &bp,
        &strategy,
        &self::config(Start::Flop, 2_000, MODICUM_LANES),
        |_| {},
    )
    .unwrap();
    assert!(job.file_values() == one.file_values());
    assert_eq!(job.header.start, Start::Flop);
    assert_eq!(job.header.nodes, one.header.nodes);
    // A turn job's table is another build: its fingerprint differs.
    let turn = JobConfig {
        start: Start::Turn,
        out: None,
        ..config.clone()
    };
    let err = run(&bp, &turn, &dir, true, &|| false, &mut |_| {}).unwrap_err();
    assert!(err.contains("another build"), "{err}");
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn both_players_pick_on_sixteen_lane_preflop_tables() {
    let bp = blueprint();
    let both = Settings {
        leaf_choice: LeafChoice::Both,
        ..on()
    };
    let leaf = Arc::new(tables(&bp, Start::Turn, 6_000, BOTH_LANES));
    let seven = Arc::new(tables(&bp, Start::Flop, 6_000, MODICUM_LANES));
    let sixteen = Arc::new(tables(&bp, Start::Flop, 6_000, BOTH_LANES));
    // Seven lanes are refused for both players' picks.
    let refused = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
        SearchAgent::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), both.clone())
            .with_preflop_leaf(Some(Arc::clone(&seven)))
    }));
    assert!(refused.is_err());
    let agent =
        SearchAgent::new(Arc::clone(&bp), Some(leaf), both).with_preflop_leaf(Some(sixteen));
    let state = hand(4, &[Action::RaiseTo(450)]);
    let public = PublicState::new(&state);
    let plan = agent.plan(&public).expect("searched");
    assert!(plan.solve.table_leaves > 0);
    let legal = state.legal_actions();
    let mut p = ActionProbs::new();
    agent.action_probs(&public, state.hole_cards(1), &mut p);
    assert!(p.as_slice().iter().all(|&(a, _)| legal.allows(a)));
    assert!((p.total() - 1.0).abs() < 1e-6);
}

#[test]
fn off_by_default_nothing_changes() {
    let s = setup();
    assert!(Settings::default().preflop.is_none());
    // Off, with the preflop tables given; and the agent as it was, without them.
    let off = s.agent(fast());
    let before = SearchAgent::new(Arc::clone(&s.bp), Some(Arc::clone(&s.leaf)), fast());
    assert!(!off.searches_preflop());
    // On without the preflop tables: the blueprint plays the preflop too.
    let untabled = SearchAgent::new(Arc::clone(&s.bp), Some(Arc::clone(&s.leaf)), on());
    assert!(!untabled.searches_preflop());
    let lines: Vec<Vec<Action>> = vec![
        vec![],
        vec![Action::RaiseTo(600)],
        vec![Action::RaiseTo(400)],
        vec![Action::RaiseTo(250), Action::RaiseTo(1_100)],
        vec![Action::Call, Action::RaiseTo(700)],
    ];
    for (k, line) in lines.iter().enumerate() {
        for seed in 0..3u64 {
            let state = hand(seed * 7 + k as u64, line);
            assert!(off.plan(&PublicState::new(&state)).is_none());
            let bp = probs_of(&*s.bp, &state);
            assert_eq!(probs_of(&off, &state), bp);
            assert_eq!(probs_of(&untabled, &state), bp);
            // The rest of the hand: the same decisions and ranges on every street.
            let me = state.current_player().unwrap();
            let mut seen = Vec::new();
            play(&off, &s.bp, state.clone(), me, seed, |st| {
                seen.push(st.clone())
            });
            for st in &seen {
                assert_eq!(probs_of(&off, st), probs_of(&before, st));
                assert_eq!(probs_of(&untabled, st), probs_of(&before, st));
                if st.street() != Street::Preflop {
                    let public = PublicState::new(st);
                    let a = off.street_ranges(&public, st.street(), me);
                    let b = before.street_ranges(&public, st.street(), me);
                    assert!(a == b, "ranges after {line:?}");
                }
            }
        }
    }
}

#[test]
fn on_menu_raises_are_not_searched() {
    let s = setup();
    let agent = s.agent(on());
    let off = s.agent(fast());
    // Opens to 2, 2.5 and 3 big blinds are on the menu, 3.1 is within the trigger, and so
    // is a 3-bet to 3 times the open.
    let lines: Vec<Vec<Action>> = vec![
        vec![],
        vec![Action::Call],
        vec![Action::RaiseTo(200)],
        vec![Action::RaiseTo(250)],
        vec![Action::RaiseTo(310)],
        vec![Action::RaiseTo(250), Action::RaiseTo(750)],
        vec![Action::RaiseTo(2_000)],
    ];
    for (k, line) in lines.iter().enumerate() {
        let state = hand(40 + k as u64, line);
        assert!(agent.plan(&PublicState::new(&state)).is_none(), "{line:?}");
        assert_eq!(probs_of(&agent, &state), probs_of(&*s.bp, &state));
        // The flop's ranges and solves are the same as with the search off.
        let me = state.current_player().unwrap();
        let mut seen = Vec::new();
        play(&off, &s.bp, state.clone(), me, k as u64, |st| {
            seen.push(st.clone())
        });
        for st in seen.iter().filter(|st| st.street() == Street::Flop) {
            let public = PublicState::new(st);
            assert!(
                agent.street_ranges(&public, Street::Flop, me)
                    == off.street_ranges(&public, Street::Flop, me)
            );
            assert_eq!(probs_of(&agent, st), probs_of(&off, st));
        }
    }
}

#[test]
fn an_off_menu_open_is_searched_from_the_raise() {
    let s = setup();
    let agent = s.agent(on());
    // The small blind opens to 6 big blinds: off the menu (2, 2.5, 3 or all in).
    let state = hand(5, &[Action::RaiseTo(600)]);
    let public = PublicState::new(&state);
    let cfg = Config::new(&[2_000, 2_000], 50, 100, 0, 0).unwrap();
    assert_eq!(agent.preflop_root(&cfg, public.history(), 1), Some(0));
    let plan = agent.plan(&public).expect("the raise is searched");
    let solve = &plan.solve;
    assert_eq!(solve.street, Street::Preflop);
    assert_eq!(plan.node, 0);
    assert_eq!(plan.player, 0); // the big blind
    let Kind::Decision { actions, .. } = &solve.tree.nodes[0].kind else {
        panic!("a decision")
    };
    assert_eq!(actions[0], Action::Fold);
    assert_eq!(actions[1], Action::Call);
    assert!(actions.contains(&Action::RaiseTo(2_000)));
    // The flop starts are valued from the tables (a line the blueprint reads as all in
    // has none, and is checked down); every class has a strategy.
    assert!(
        solve.table_leaves > solve.equity_leaves,
        "{} {}",
        solve.table_leaves,
        solve.equity_leaves
    );
    assert_eq!(solve.combos[0].len(), 169);
    assert!(solve.exploitability.is_finite());
    assert!(solve.iterations <= 200);
    // Legal play that sums to one, for many hands.
    let legal = state.legal_actions();
    for c in (0..NUM_COMBOS).step_by(37) {
        let hole = combo_cards(c);
        if state.hole_cards(0).contains(&hole[0]) || state.hole_cards(0).contains(&hole[1]) {
            continue;
        }
        let mut p = ActionProbs::new();
        agent.action_probs(&public, hole, &mut p);
        assert!(p.as_slice().iter().all(|&(a, _)| legal.allows(a)));
        assert!((p.total() - 1.0).abs() < 1e-6);
    }
    // The searched answer: aces never fold, seven-deuce offsuit mostly does.
    let fold_of = |name: &str| {
        let class = abstract_game::class_from_name(name).unwrap() as usize;
        solve.strategy[0][class * actions.len()]
    };
    assert!(fold_of("AA") < 0.01, "{}", fold_of("AA"));
    assert!(fold_of("72o") > 0.5, "{}", fold_of("72o"));
    // With the search off the blueprint answers (it reads 600 as an open it knows).
    let off = s.agent(fast());
    assert!(off.plan(&public).is_none());
}

#[test]
fn the_same_public_state_gets_the_same_answer_on_any_threads() {
    let s = setup();
    let state = hand(21, &[Action::RaiseTo(450)]);
    let public = PublicState::new(&state);
    let hands: Vec<[u8; 2]> = (0..NUM_COMBOS)
        .step_by(11)
        .map(combo_cards)
        .filter(|h| !state.hole_cards(0).contains(&h[0]) && !state.hole_cards(0).contains(&h[1]))
        .collect();
    let answer = || {
        let agent = s.agent(on());
        let mut out = vec![0.0; hands.len()];
        agent.action_prob_for_range(&public, Action::Call, &hands, &mut out);
        out
    };
    let first = answer();
    assert_eq!(first, answer());
    for threads in [1, 3] {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .unwrap();
        assert_eq!(pool.install(answer), first, "{threads} thread(s)");
    }
    assert!(first.iter().any(|&p| p > 0.0) && first.iter().any(|&p| p < 1.0));
}

#[test]
fn an_off_tree_reraise_is_solved_again_with_the_earlier_decision_fixed() {
    let s = setup();
    let agent = s.agent(on());
    // The agent (the small blind) opens to 2 big blinds; the big blind 3-bets to 5, off
    // the menu (6, 8 or all in).
    let root_line = [Action::RaiseTo(200), Action::RaiseTo(500)];
    let first_state = hand(8, &root_line);
    let first = agent.plan(&PublicState::new(&first_state)).unwrap();
    assert_eq!(first.player, 1);
    let Kind::Decision {
        actions, children, ..
    } = &first.solve.tree.nodes[0].kind
    else {
        panic!("a decision")
    };
    // The agent 4-bets with the smallest raise of the tree; the big blind raises again to
    // 17 big blinds, off the tree (all in only there).
    let four = *actions
        .iter()
        .find(|a| matches!(a, Action::RaiseTo(x) if *x < 2_000))
        .expect("a raise under all in");
    assert_eq!(four, Action::RaiseTo(1_100));
    let five = Action::RaiseTo(1_700);
    let line = [root_line[0], root_line[1], four, five];
    let next = hand(8, &line);
    let resolved = agent
        .plan(&PublicState::new(&next))
        .expect("searched again");
    assert!(!Arc::ptr_eq(&resolved.solve, &first.solve));
    assert_eq!(resolved.solve.extras.len(), 1);
    assert_eq!(resolved.solve.extras[0].action, five);
    assert_eq!(
        resolved.solve.tree.nodes[resolved.node].path,
        vec![four, five]
    );
    // The 4-bet is fixed to the strategy it was made with.
    assert_eq!(resolved.solve.strategy[0], first.solve.strategy[0]);
    // Legal answers to the off-tree raise.
    let legal = next.legal_actions();
    for c in (0..NUM_COMBOS).step_by(29) {
        let hole = combo_cards(c);
        if next.hole_cards(1).contains(&hole[0]) || next.hole_cards(1).contains(&hole[1]) {
            continue;
        }
        let mut p = ActionProbs::new();
        agent.action_probs(&PublicState::new(&next), hole, &mut p);
        assert!(p.as_slice().iter().all(|&(a, _)| legal.allows(a)));
    }
    // An answer in the tree (all in) reuses the first solve.
    let at = children[actions.iter().position(|a| *a == four).unwrap()];
    let Kind::Decision { actions: a2, .. } = &first.solve.tree.nodes[at].kind else {
        panic!("the big blind answers the 4-bet")
    };
    assert!(a2.contains(&Action::RaiseTo(2_000)));
    let on_tree = hand(
        8,
        &[root_line[0], root_line[1], four, Action::RaiseTo(2_000)],
    );
    let p = agent.plan(&PublicState::new(&on_tree)).unwrap();
    assert!(Arc::ptr_eq(&p.solve, &first.solve));
}

#[test]
fn the_hand_held_stays_in_its_range_through_a_searched_preflop() {
    let s = setup();
    let agent = s.agent(on());
    let off = s.agent(fast());
    let mut flops = 0;
    let mut differ = 0;
    for h in 0..12u64 {
        // The small blind opens to 5 or 7 big blinds (off the menu); the agent is the big
        // blind and plays the rest of the hand.
        let open = if h % 2 == 0 { 500 } else { 700 };
        let state = hand(mix(h + 300), &[Action::RaiseTo(open)]);
        let mut preflop_searched = 0;
        play(&agent, &s.bp, state, 1, h, |st| {
            let public = PublicState::new(st);
            let hole = st.hole_cards(1);
            let c = combo_index(hole[0], hole[1]);
            if st.street() == Street::Preflop {
                let plan = agent.plan(&public).expect("searched after the raise");
                assert!(plan.solve.position(plan.player, c).is_some());
                preflop_searched += 1;
                return;
            }
            let r = agent.street_ranges(&public, st.street(), 1);
            assert!(r[1][c] > 0.0, "the hand held left its own range");
            if st.street() == Street::Flop {
                flops += 1;
                let o = off.street_ranges(&public, Street::Flop, 1);
                differ += (r[0] != o[0]) as u32;
            }
        });
        assert!(preflop_searched > 0);
    }
    assert!(flops > 0, "no hand reached the flop");
    assert!(
        differ > 0,
        "the searched preflop never changed the flop's ranges"
    );
}

#[test]
fn the_flop_ranges_are_the_root_ranges_times_the_last_solve() {
    let s = setup();
    let agent = s.agent(on());
    // Open to 6 big blinds, the big blind (the agent) calls: the flop.
    let pre = hand(13, &[Action::RaiseTo(600)]);
    let plan = agent.plan(&PublicState::new(&pre)).unwrap();
    let Kind::Decision { actions, .. } = &plan.solve.tree.nodes[0].kind else {
        panic!("a decision")
    };
    let call = actions.iter().position(|a| *a == Action::Call).unwrap();
    let k = actions.len();
    let flop = hand(13, &[Action::RaiseTo(600), Action::Call]);
    assert_eq!(flop.street(), Street::Flop);
    let public = PublicState::new(&flop);
    let r = agent.street_ranges(&public, Street::Flop, 1);
    // The small blind's range: what the blueprint's reading of the raise gave, unchanged
    // after (it made no move after the root). The big blind's: times its calls.
    let mut root_sb = vec![0.0; NUM_COMBOS];
    let before = hand(13, &[]);
    let hands: Vec<[u8; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    s.bp.mapped_action_prob_for_range(
        &PublicState::new(&before),
        Action::RaiseTo(600),
        &hands,
        &mut root_sb,
    );
    let board = public.board();
    for c in 0..NUM_COMBOS {
        let [a, b] = combo_cards(c);
        if board.contains(&a) || board.contains(&b) {
            assert_eq!(r[0][c], 0.0);
            assert_eq!(r[1][c], 0.0);
            continue;
        }
        assert!((r[0][c] - root_sb[c]).abs() < 1e-12, "combo {c}");
        let class = preflop_class([a, b]) as usize;
        let called = plan.solve.strategy[0][class * k + call] as f64;
        assert!((r[1][c] - called).abs() < 1e-9, "combo {c}");
    }
}

#[test]
fn the_paired_match_differs_only_where_the_opponent_raises_off_the_menu() {
    use search::paired::{paired_deals, summary, Rescaled};
    let s = setup();
    let a = s.agent(on());
    let b = s.agent(fast());
    let table = (2_000, 50, 100);
    // At scale 1 the opponent is the blueprint: its raises are on the menu, so the two
    // agents play alike and every deal's difference is 0.
    let plain = Rescaled {
        bp: Arc::clone(&s.bp),
        scale: 1.0,
    };
    let state = hand(3, &[]);
    for (x, y) in probs_of(&plain, &state)
        .iter()
        .zip(probs_of(&*s.bp, &state))
    {
        assert_eq!(*x, y);
    }
    let same = paired_deals(&a, &b, &plain, table, 3, 77);
    assert!(same.iter().all(|d| d[0] == d[1]), "{same:?}");
    // At scale 4 an open to 2.5 big blinds is made to 7 (100 + 4 x 150): off the menu.
    let big = Rescaled {
        bp: Arc::clone(&s.bp),
        scale: 4.0,
    };
    assert_eq!(
        big.rescale(&state, Action::RaiseTo(250)),
        Action::RaiseTo(700)
    );
    assert_eq!(
        big.rescale(&state, Action::RaiseTo(2_000)),
        Action::RaiseTo(2_000)
    );
    assert_eq!(big.rescale(&state, Action::Call), Action::Call);
    let one = rayon::ThreadPoolBuilder::new()
        .num_threads(1)
        .build()
        .unwrap();
    let three = rayon::ThreadPoolBuilder::new()
        .num_threads(3)
        .build()
        .unwrap();
    let x = one.install(|| paired_deals(&a, &b, &big, table, 4, 78));
    let y = three.install(|| paired_deals(&s.agent(on()), &s.agent(fast()), &big, table, 4, 78));
    assert_eq!(x, y, "the same on any threads, with fresh agents");
    let sum = summary(&x);
    assert_eq!(sum["deals"], 4);
    assert!(sum["se"].as_f64().unwrap().is_finite());
    // The opponent raised off the menu in some deal, and there the two played apart.
    assert!(
        sum["deals_played_differently"].as_u64().unwrap() > 0,
        "{sum}"
    );
    // A deal's two hands are scored in big blinds, within the stacks.
    assert!(x.iter().flatten().all(|v| v.abs() <= 40.0));
}

#[test]
fn the_bench_against_the_rescaled_opponent_at_scale_1_is_the_bench_against_the_blueprint() {
    use search::paired::Rescaled;
    use search::runs::{play_hands, play_hands_against};
    let s = setup();
    let a = s.agent(on());
    let plain = Rescaled {
        bp: Arc::clone(&s.bp),
        scale: 1.0,
    };
    let mut seen = (Vec::new(), Vec::new());
    let x = play_hands(&a, 6, 91, |state, _, _| seen.0.push(state.clone()));
    let y = play_hands_against(&a, &plain, 6, 91, |state, _, _| seen.1.push(state.clone()));
    assert_eq!(x, y);
    assert_eq!(seen.0.len(), seen.1.len());
    for (p, q) in seen.0.iter().zip(&seen.1) {
        assert_eq!(p.history(), q.history());
    }
    // At scale 4 the opponent raises off the menu and the preflop search has work.
    let mut b = s.agent(on());
    let big = Rescaled {
        bp: Arc::clone(&s.bp),
        scale: 4.0,
    };
    let report = search::runs::bench_against(&mut b, Some(&big), 12, 92);
    assert!(
        report["preflop"]["solves"].as_u64().unwrap() > 0,
        "{report}"
    );
}

#[test]
fn an_agent_loaded_with_the_preflop_search_on_needs_its_tables() {
    use search::agent::need_preflop_tables;
    let path = std::path::Path::new("/nowhere/strategy.bps.pfleaf");
    let off = Settings::default();
    assert!(need_preflop_tables(&off, false, path).is_ok());
    let on = Settings {
        preflop: Some(PreflopSettings::default()),
        ..Settings::default()
    };
    assert!(need_preflop_tables(&on, true, path).is_ok());
    let e = need_preflop_tables(&on, false, path).unwrap_err();
    assert_eq!(e.kind(), std::io::ErrorKind::NotFound);
    assert!(e.to_string().contains("strategy.bps.pfleaf"), "{e}");
}

/// With a range floor the preflop search floors the opponent's range at its root against
/// every combo at weight 1 (the preflop solve has no prune), and again at the flop after it,
/// pruned first: the small blind's flop range is its root range (the blueprint's reading of
/// the raise) floored, pruned and floored again, bit for bit; the big blind's (the
/// searcher's) is its calls in the last solve, never floored.
#[test]
fn a_range_floor_lifts_the_opponents_range_at_the_preflop_root_and_the_flop() {
    use search::cards::card_mask;
    let s = setup();
    let f = 0.02;
    let agent = s.agent(Settings {
        range_floor: Some(f),
        ..on()
    });
    let pre = hand(13, &[Action::RaiseTo(600)]);
    let plan = agent.plan(&PublicState::new(&pre)).unwrap();
    let Kind::Decision { actions, .. } = &plan.solve.tree.nodes[0].kind else {
        panic!("a decision")
    };
    let call = actions.iter().position(|a| *a == Action::Call).unwrap();
    let k = actions.len();
    let flop = hand(13, &[Action::RaiseTo(600), Action::Call]);
    let public = PublicState::new(&flop);
    let r = agent.street_ranges(&public, Street::Flop, 1);
    let unfloored = s.agent(on()).street_ranges(&public, Street::Flop, 1);
    let mut want = vec![0.0; NUM_COMBOS];
    let hands: Vec<[u8; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    s.bp.mapped_action_prob_for_range(
        &PublicState::new(&hand(13, &[])),
        Action::RaiseTo(600),
        &hands,
        &mut want,
    );
    search::floor::apply(&mut want, &search::floor::uniform(), 0, f);
    let mask = card_mask(public.board());
    for (c, w) in want.iter_mut().enumerate() {
        if search::cards::blocked(c, mask) {
            *w = 0.0;
        }
    }
    search::floor::prune(&mut want, mask, on().prune);
    search::floor::apply(&mut want, &search::floor::uniform(), mask, f);
    let board = public.board();
    let mut lifted = 0;
    for c in 0..NUM_COMBOS {
        let [a, b] = combo_cards(c);
        if board.contains(&a) || board.contains(&b) {
            assert_eq!((r[0][c], r[1][c]), (0.0, 0.0));
            continue;
        }
        assert_eq!(r[0][c], want[c], "combo {c}");
        assert!(r[0][c] > 0.0);
        lifted += (unfloored[0][c] == 0.0) as u32;
        let class = preflop_class([a, b]) as usize;
        let called = plan.solve.strategy[0][class * k + call] as f64;
        assert!((r[1][c] - called).abs() < 1e-9, "combo {c}");
    }
    assert!(lifted > 0, "combos at weight 0 without the floor are back");
}

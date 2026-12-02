//! Hidden information and legal actions through every Rust agent path (roadmap of 2 Dec 2026,
//! S0-min item 1, S0.5): an agent's decisions must not depend on any card its seat can't see,
//! and every action it takes, or gives a chance above 0, must be legal.
//!
//! The check: the same hand is played twice, once as dealt and once with every opponent's hole
//! cards replaced by other cards (none of the opponents' originals, none of the agent's, none
//! on the board). The opponents are card-blind bots ([`Wild`], which draws from its seat's
//! random number only), so the betting changes only if the agent's play changes. The agent's
//! decisions, its action probabilities and its answers to AIVAT ([`Player::chances_at`]) must
//! be the same bit for bit. The same again with the board cards still to come replaced: the
//! decisions made before those cards are dealt must be the same.
//!
//! The paths, each with a small lab file (trained here in seconds, bucketed by hand category so
//! no bucket tables are needed):
//! - the arena's bots (`arena::bots::builtin`: every name `run_match` and the py crate know);
//! - the gate's seat (`blueprint::seat::answering_agent`, `blueprint table-match`) with a
//!   heads-up blueprint and with six-max and three-handed table blueprints;
//! - the search crate's seats (`search::play`, `search head-to-head`), with the blueprint, the
//!   search agent and the rescaled opponent of the paired match;
//! - each strategy asked at the real state, every card in it, as the Python bindings ask it
//!   (`pokerscribe_engine.Strategy.probabilities`, engine/crates/py/src/strategy.rs);
//! - `search serve` (the Slumbot client's path), with the board's future cards sent and not.
//! - heads-up LBR (`lbr::play_match`, the exploiter of Phases 5 to 7), which is handed the real
//!   state: its evaluations, with fcpa and with the 56 sizes.
//! - LBR6 (`lbr6`, the six-max exploiter of S0.2) as the arena seats it, with `fcpa6` and
//!   LBR6-wide-T.
//!
//! The py crate's own seat (`answering_strategy_agent` in engine/crates/py/src/agents.rs) is
//! the same code as `blueprint::seat`; it is checked from Python (app/tests/test_hidden_info.py),
//! with B0 and the simulator's app seat.
//!
//! Players persist from hand to hand within a world, as the arena keeps them, and every world
//! has its own agent (the search agent's caches are its own). That is right for every agent
//! here: none learns from what it sees at a showdown.

use std::sync::{Arc, Mutex};

use abstract_game::{
    preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Size, Street, TableGame,
    TableMenus,
};
use arena::{bots, play_hand, Agent, Player, View};
use blueprint::{Blueprint, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Chips, Config, Deal, Rng, State};
use search::leaf::{build, BuildConfig, LeafTables, MODICUM_LANES};
use search::paired::Rescaled;
use search::serve::{action_code, Server, Table};
use search::{SearchAgent, Settings};
use serde_json::{json, Value};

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

// ------------------------------------------------------------------ the lab files

/// Heads-up stacks: 20 big blinds, blinds 50 and 100.
const HU_STACK: Chips = 2_000;

/// A heads-up blueprint at 20 big blinds, trained briefly.
fn hu_blueprint() -> Arc<Blueprint<Category>> {
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(if cfg!(debug_assertions) { 600 } else { 3_000 });
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    Arc::new(Blueprint::new(AbstractGame::new(config, Category).unwrap(), file).unwrap())
}

fn table_menus() -> TableMenus {
    use Size::*;
    TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    })
}

fn table_game(players: usize, stack_bb: u32) -> TableGame<Category> {
    TableGame::new(players, stack_bb, &table_menus(), Category, 1 << 22).unwrap()
}

/// A table blueprint (Phase 8's kind, as `six-lean`) trained briefly on one thread.
fn table_blueprint(players: usize, stack_bb: u32) -> Arc<TableBlueprint<Category>> {
    let iterations = if cfg!(debug_assertions) { 200 } else { 2_000 };
    let mut solver = Mccfr::new(
        table_game(players, stack_bb),
        MccfrConfig::new(Sampling::External, 5),
    );
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(table_game(players, stack_bb), file).unwrap())
}

fn leaf_tables(bp: &Blueprint<Category>) -> Arc<LeafTables> {
    let strategy = std::env::current_exe().unwrap(); // any file: only hashed
    let config = BuildConfig {
        deals: 20_000,
        seed: 3,
        block: 4096,
        lanes: MODICUM_LANES,
        start: Default::default(),
        rake: Default::default(),
    };
    Arc::new(build(bp, &strategy, &config, |_| {}).unwrap())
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

// ------------------------------------------------------------------ the deals

/// A deal for `n` seats, the same deal with every hole card but `seat`'s replaced, and the
/// same deal with the board replaced from card `k` on, for k = 0 (the flop), 3 (the turn)
/// and 4 (the river). No replacement card is one it replaces, or any card in the deal.
struct Deals {
    dealt: Deal,
    other_holes: Deal,
    other_boards: [(usize, Deal); 3],
}

fn deals(seed: u64, n: usize, seat: usize) -> Deals {
    let mut deck: Vec<Card> = (0..52).collect();
    Rng::new(seed).shuffle(&mut deck);
    let hole: Vec<[Card; 2]> = (0..n).map(|s| [deck[2 * s], deck[2 * s + 1]]).collect();
    let board: [Card; 5] = deck[2 * n..2 * n + 5].try_into().unwrap();
    let mut spare = deck[2 * n + 5..].iter().copied();
    let mut swapped = hole.clone();
    for (s, pair) in swapped.iter_mut().enumerate() {
        if s != seat {
            *pair = [spare.next().unwrap(), spare.next().unwrap()];
        }
    }
    // The board's replacements are drawn after the holes', so they too are cards nobody holds.
    let other_boards = [0usize, 3, 4].map(|k| {
        let mut b = board;
        for slot in &mut b[k..] {
            *slot = spare.next().unwrap();
        }
        (k, Deal::new(&hole, b).unwrap())
    });
    Deals {
        dealt: Deal::new(&hole, board).unwrap(),
        other_holes: Deal::new(&swapped, board).unwrap(),
        other_boards,
    }
}

// ------------------------------------------------------------------ the card-blind opponent

/// An opponent that never looks at its cards: from its seat's random number alone it folds,
/// checks or calls, min-raises, raises a random size up to three pots, or moves all in. Its
/// sizes are mostly off every menu, so the agents meet off-tree bets and all-ins.
#[derive(Clone, Copy, Debug, Default)]
struct Wild;

impl Player for Wild {
    fn act(&mut self, view: &View<'_>) -> Action {
        wild(view)
    }
}

fn wild(view: &View<'_>) -> Action {
    let legal = view.legal();
    let mut rng = view.rng();
    let r = rng.below(100);
    match legal.raise {
        Some(range) if r >= 55 => {
            let to = match r {
                55..=69 => range.min_to,
                70..=89 => {
                    let span = 3 * (view.pot() as u64 + view.to_call() as u64);
                    view.max_bet() + rng.below(span.max(1)) as Chips
                }
                _ => range.max_to,
            };
            Action::RaiseTo(to.clamp(range.min_to, range.max_to))
        }
        _ if r < 15 && legal.fold => Action::Fold,
        _ => view.check_or_call(),
    }
}

// ------------------------------------------------------------------ recording a seat

/// One decision of the agent under test: where it was, what it did, what it said its chances
/// were (as bits, so the comparison is exact) and what it answers there for AIVAT.
#[derive(Clone, Debug, PartialEq)]
struct Decision {
    hand: u64,
    moves: usize,
    board: usize,
    action: Action,
    probs: Option<Vec<(Action, u64)>>,
    chances: Option<Vec<(Action, u64)>>,
}

fn bits(list: &[(Action, f64)]) -> Vec<(Action, u64)> {
    list.iter().map(|&(a, p)| (a, p.to_bits())).collect()
}

/// The agent's player, recording each decision, and checking it is legal (the action, and
/// every action given a chance above 0). The player itself is kept from hand to hand.
struct Recorder {
    inner: Arc<Mutex<Box<dyn Player>>>,
    hand: u64,
    log: Arc<Mutex<Vec<Decision>>>,
    name: String,
}

impl Player for Recorder {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.inner.lock().unwrap().begin_hand(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.inner.lock().unwrap().end_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let mut inner = self.inner.lock().unwrap();
        let action = inner.act(view);
        let legal = view.legal();
        assert!(
            legal.allows(action),
            "{}: {action:?} is not legal at {view:?}",
            self.name
        );
        let probs = inner.probabilities().map(|p| p.to_vec());
        if let Some(p) = &probs {
            for &(a, w) in p {
                assert!(
                    w <= 0.0 || legal.allows(a),
                    "{}: chance {w} for {a:?}, not legal at {view:?}",
                    self.name
                );
            }
        }
        let mut chances = Vec::new();
        let answered = inner.chances_at(view, &mut chances);
        self.log.lock().unwrap().push(Decision {
            hand: self.hand,
            moves: view.history().len(),
            board: view.board().len(),
            action,
            probs: probs.as_deref().map(bits),
            chances: answered.then(|| bits(&chances)),
        });
        action
    }
}

/// Plays `hands` deals with `make()`'s agent in seat `h % n` of hand `h` among card-blind
/// opponents, in a world where each deal is `pick(deals)`: the agent's decisions in order.
fn world(
    make: &dyn Fn() -> Agent,
    n: usize,
    stacks: &[Chips],
    hands: u64,
    seed: u64,
    pick: &dyn Fn(&Deals) -> Deal,
) -> (String, Vec<Decision>) {
    let agent = make();
    let log = Arc::new(Mutex::new(Vec::new()));
    let mine: Vec<Arc<Mutex<Box<dyn Player>>>> = (0..n)
        .map(|_| Arc::new(Mutex::new(agent.player())))
        .collect();
    let config = Config::new(stacks, 50, 100, 0, 0).unwrap();
    for h in 0..hands {
        let seat = (h % n as u64) as usize;
        let d = deals(arena::mix(seed, h), n, seat);
        let mut players: Vec<Box<dyn Player>> = (0..n)
            .map(|s| -> Box<dyn Player> {
                if s == seat {
                    Box::new(Recorder {
                        inner: Arc::clone(&mine[s]),
                        hand: h,
                        log: Arc::clone(&log),
                        name: agent.name().to_string(),
                    })
                } else {
                    Box::new(Wild)
                }
            })
            .collect();
        let seeds: Vec<u64> = (0..n as u64)
            .map(|s| arena::mix(seed ^ 0x5EED, h * 8 + s))
            .collect();
        let played = play_hand(&config, pick(&d), &mut players, &seeds).unwrap();
        assert_eq!(
            played.illegal[seat],
            0,
            "{}: an illegal action",
            agent.name()
        );
    }
    let out = log.lock().unwrap().clone();
    (agent.name().to_string(), out)
}

/// The check for one agent: decisions the same bit for bit whatever the opponents hold, and
/// before each street whatever its cards; every action legal. Returns the decisions played.
fn check_agent(
    make: &dyn Fn() -> Agent,
    n: usize,
    stacks: &[Chips],
    hands: u64,
    seed: u64,
) -> usize {
    let (name, dealt) = world(make, n, stacks, hands, seed, &|d| d.dealt);
    let (_, holes) = world(make, n, stacks, hands, seed, &|d| d.other_holes);
    assert!(!dealt.is_empty(), "{name}: no decision");
    if let Some(k) = (0..dealt.len().min(holes.len())).find(|&k| dealt[k] != holes[k]) {
        panic!(
            "{name}: the opponents' hidden cards changed a decision: {:?} became {:?}",
            dealt[k], holes[k]
        );
    }
    assert_eq!(
        dealt.len(),
        holes.len(),
        "{name}: the opponents' cards changed the play"
    );
    for i in 0..3 {
        let (_, board) = world(make, n, stacks, hands, seed, &|d| d.other_boards[i].1);
        let k = [0usize, 3, 4][i];
        let before = |list: &[Decision]| -> Vec<Decision> {
            list.iter().filter(|x| x.board <= k).cloned().collect()
        };
        let (a, b) = (before(&dealt), before(&board));
        // Decisions before the changed cards are dealt; a hand whose play differs from there
        // on is compared up to that street.
        if let Some(j) = (0..a.len().min(b.len())).find(|&j| a[j] != b[j]) {
            // Within one hand, the decisions before the changed street must match in full.
            panic!(
                "{name}: board cards not yet dealt (from card {k}) changed a decision: {:?} became {:?}",
                a[j], b[j]
            );
        }
        assert_eq!(
            a.len(),
            b.len(),
            "{name}: cards not yet dealt changed the play"
        );
    }
    dealt.len()
}

fn even(n: usize, stack: Chips) -> Vec<Chips> {
    vec![stack; n]
}

// ------------------------------------------------------------------ the arena paths

#[test]
fn the_arenas_bots_see_only_their_own_cards_and_act_legally() {
    for name in [
        "fold",
        "call",
        "raise",
        "minraise",
        "jam",
        "random",
        "tag",
        "tag-loose",
        "mixed",
        "mixed-loose",
    ] {
        for n in [2, 6] {
            let make = || bots::builtin(name).unwrap();
            check_agent(&make, n, &even(n, 10_000), 60, 11);
        }
    }
}

#[test]
fn a_heads_up_blueprint_sees_only_its_own_cards_on_every_seat_path() {
    let bp = hu_blueprint();
    let stacks = even(2, HU_STACK);
    let gate = || blueprint::seat::answering_agent("blueprint-gate", Arc::clone(&bp));
    let decisions = check_agent(&gate, 2, &stacks, 120, 21);
    assert!(decisions > 100, "{decisions}");
    let h2h = || search::play::answering_strategy_agent("blueprint-h2h", Arc::clone(&bp));
    check_agent(&h2h, 2, &stacks, 120, 22);
    let plain = || search::play::strategy_agent("blueprint-plain", Arc::clone(&bp));
    check_agent(&plain, 2, &stacks, 60, 23);
}

#[test]
fn table_blueprints_see_only_their_own_cards() {
    for (players, hands) in [(6, 120), (3, 90)] {
        let bp = table_blueprint(players, 100);
        let make = || blueprint::seat::answering_agent("table-blueprint", Arc::clone(&bp));
        let decisions = check_agent(&make, players, &even(players, 10_000), hands, 31);
        assert!(
            decisions > hands as usize / 2,
            "{players} players: {decisions}"
        );
    }
}

#[test]
fn the_search_agent_sees_only_its_own_cards() {
    let bp = hu_blueprint();
    let leaf = leaf_tables(&bp);
    let make = || {
        search::play::strategy_agent(
            "search",
            Arc::new(SearchAgent::new(
                Arc::clone(&bp),
                Some(Arc::clone(&leaf)),
                fast(),
            )),
        )
    };
    let decisions = check_agent(&make, 2, &even(2, HU_STACK), 30, 41);
    assert!(decisions > 30, "{decisions}");
    // The paired match's opponent (larger preflop raises, off the blueprint's menu).
    let rescaled = || {
        search::play::strategy_agent(
            "rescaled",
            Arc::new(Rescaled {
                bp: Arc::clone(&bp),
                scale: 2.0,
            }),
        )
    };
    check_agent(&rescaled, 2, &even(2, HU_STACK), 80, 42);
}

// ------------------------------------------------------------------ the real state (Python's path)

/// A strategy asked at the real state, every card in it, as `pokerscribe_engine.Strategy`
/// asks it: the same chances with the opponents' cards replaced, or the board still to come;
/// every action given a chance legal. The opponents are card-blind; the agent's own action is
/// drawn from its chances.
fn check_real_state(
    strategy: &dyn Strategy,
    name: &str,
    n: usize,
    stack: Chips,
    hands: u64,
) -> usize {
    let config = Config::new(&even(n, stack), 50, 100, 0, 0).unwrap();
    let mut decisions = 0;
    for h in 0..hands {
        let seat = (h % n as u64) as usize;
        let d = deals(arena::mix(51, h), n, seat);
        let mut worlds: Vec<State> = std::iter::once(d.dealt)
            .chain(std::iter::once(d.other_holes))
            .chain(d.other_boards.iter().map(|x| x.1))
            .map(|deal| State::new(&config, deal).unwrap())
            .collect();
        let firsts = [5usize, 5, 0, 3, 4]; // the first board card each world changes
        let mut step = 0u64;
        while let Some(cur) = worlds[0].current_player() {
            let action = if cur == seat {
                let mut probs = Vec::new();
                for (w, state) in worlds.iter().enumerate() {
                    if state.board().len() > firsts[w] || state.is_terminal() {
                        probs.push(None);
                        continue;
                    }
                    let mut p = ActionProbs::new();
                    strategy.action_probs(&PublicState::new(state), state.hole_cards(seat), &mut p);
                    let legal = state.legal_actions();
                    for &(a, w) in p.as_slice() {
                        assert!(w <= 0.0 || legal.allows(a), "{name}: {a:?} not legal");
                    }
                    probs.push(Some(bits(p.as_slice())));
                }
                for (w, p) in probs.iter().enumerate().skip(1) {
                    if let Some(p) = p {
                        assert_eq!(
                            Some(p),
                            probs[0].as_ref(),
                            "{name}: hand {h}, world {w}: a hidden card changed the chances"
                        );
                    }
                }
                decisions += 1;
                let p = probs[0].clone().unwrap();
                let total: f64 = p.iter().map(|&(_, b)| f64::from_bits(b).max(0.0)).sum();
                let mut u = (arena::mix(h, step) >> 11) as f64 / (1u64 << 53) as f64 * total;
                let mut chosen = p[0].0;
                for &(a, b) in &p {
                    let w = f64::from_bits(b).max(0.0);
                    if w > 0.0 {
                        chosen = a;
                        if u < w {
                            break;
                        }
                        u -= w;
                    }
                }
                chosen
            } else {
                wild(&View::new(
                    &worlds[0],
                    cur,
                    arena::mix(h, 1000 + cur as u64),
                ))
            };
            step += 1;
            for state in &mut worlds {
                if !state.is_terminal() {
                    state.apply(action).unwrap();
                }
            }
        }
    }
    decisions
}

#[test]
fn strategies_asked_at_the_real_state_see_only_their_own_cards() {
    let bp = hu_blueprint();
    assert!(check_real_state(bp.as_ref(), "blueprint", 2, HU_STACK, 150) > 100);
    for players in [6, 3] {
        let table = table_blueprint(players, 100);
        assert!(check_real_state(table.as_ref(), "table blueprint", players, 10_000, 120) > 60);
    }
    let leaf = leaf_tables(&bp);
    let agent = SearchAgent::new(Arc::clone(&bp), Some(leaf), fast());
    assert!(check_real_state(&agent, "search", 2, HU_STACK, 30) > 30);
    for chump in [
        &lbr::AlwaysFold as &dyn Strategy,
        &lbr::AlwaysCall,
        &lbr::CallOrRaise,
        &lbr::UniformRandom::Kinds,
    ] {
        check_real_state(chump, "chump", 6, 10_000, 30);
    }
}

// ------------------------------------------------------------------ LBR (heads-up)

/// LBR (`lbr::play_match`, the heads-up exploiter of Phases 5 to 7) is handed the real state,
/// every card in it. Its evaluations (action, win probability, every option's value) must be
/// the same with the opponent's cards replaced, and before each street with the board still to
/// come replaced. The opponent's moves are the blueprint's in the dealt world, played in every
/// world, so the betting is the same.
fn check_lbr(bp: &Blueprint<Category>, config: &lbr::LbrConfig, hands: u64) -> usize {
    let mut decisions = 0;
    for h in 0..hands {
        let button = (h % 2) as usize;
        let table = Config::new(&even(2, HU_STACK), 50, 100, 0, button).unwrap();
        let d = deals(arena::mix(81, h), 2, 0);
        let mut worlds: Vec<State> = std::iter::once(d.dealt)
            .chain(std::iter::once(d.other_holes))
            .chain(d.other_boards.iter().map(|x| x.1))
            .map(|deal| State::new(&table, deal).unwrap())
            .collect();
        let firsts = [5usize, 5, 0, 3, 4];
        let mut lbrs: Vec<lbr::Lbr<'_>> = worlds
            .iter()
            .map(|w| lbr::Lbr::new(config, bp, 0, w.hole_cards(0), arena::mix(h, 7)))
            .collect();
        let mut step = 0u64;
        while let Some(cur) = worlds[0].current_player() {
            let action = if cur == 0 {
                let first = lbrs[0].evaluate(&worlds[0]);
                assert!(
                    worlds[0].legal_actions().allows(first.action),
                    "LBR: {first:?}"
                );
                for w in 1..worlds.len() {
                    if worlds[w].board().len() <= firsts[w] {
                        let other = lbrs[w].evaluate(&worlds[w]);
                        assert_eq!(
                            other, first,
                            "LBR, hand {h}, world {w}: a hidden card changed its evaluation"
                        );
                    }
                }
                decisions += 1;
                first.action
            } else {
                let mut p = ActionProbs::new();
                bp.action_probs(
                    &PublicState::new(&worlds[0]),
                    worlds[0].hole_cards(1),
                    &mut p,
                );
                let u = (arena::mix(h, step) >> 11) as f64 / (1u64 << 53) as f64;
                let a = p.sample(u).unwrap();
                for (lbr, state) in lbrs.iter_mut().zip(&worlds) {
                    lbr.observe(state, a);
                }
                a
            };
            step += 1;
            for state in &mut worlds {
                state.apply(action).unwrap();
            }
        }
    }
    decisions
}

#[test]
fn lbr_sees_only_its_own_cards() {
    let bp = hu_blueprint();
    let fcpa = lbr::LbrConfig::fcpa(nlhe::Street::Flop);
    assert!(check_lbr(&bp, &fcpa, 200) > 50);
    let wide = lbr::LbrConfig::bets56(nlhe::Street::Turn);
    assert!(check_lbr(&bp, &wide, 100) > 10);
}

// ------------------------------------------------------------------ LBR6 (six-max)

/// LBR6 (`lbr6`, the six-max exploiter of S0.2) as the arena seats it: an agent that sees its
/// seat's view and is handed the opponents' strategy, here the table blueprint. The card-blind
/// opponents don't follow it, so some of their actions are ones the blueprint never plays;
/// LBR6 then keeps the range as it was, which changes nothing here. `fcpa6` (the blueprint
/// before the flop, local after it) six-handed and three-handed, and LBR6-wide-T (local on
/// every street, with fewer boards for its preflop values than it plays with, for speed)
/// three-handed.
#[test]
fn lbr6_sees_only_its_own_cards() {
    let scale = if cfg!(debug_assertions) { 4 } else { 1 };
    let mut wide = lbr6::Lbr6Config::wide();
    wide.equity.preflop_boards = 30;
    wide.equity.flop_boards = Some(60);
    let mut fcpa6 = lbr6::Lbr6Config::fcpa6();
    fcpa6.equity.flop_boards = Some(60);
    for (players, config, hands) in [(6, &fcpa6, 120), (3, &fcpa6, 90), (3, &wide, 30)] {
        let bp: lbr6::Shared = table_blueprint(players, 100);
        let play = config.plays().then(|| Arc::clone(&bp));
        let setup = lbr6::Lbr6Setup::new(config.clone(), vec![Arc::clone(&bp)], play);
        let make = || setup.agent(&format!("LBR6 {}", config.name));
        let decisions = check_agent(&make, players, &even(players, 10_000), hands / scale, 51);
        assert!(decisions > 10, "{players} players, {}: {decisions}", config.name);
        let local: u64 = setup
            .stats
            .local
            .iter()
            .map(|l| l.load(std::sync::atomic::Ordering::Relaxed))
            .sum();
        assert!(local > 0, "{}: no local decision", config.name);
    }
}

// ------------------------------------------------------------------ search serve

/// `search serve`'s answers without the fields that measure time.
fn untimed(mut v: Value) -> Value {
    if let Some(map) = v.as_object_mut() {
        map.remove("ms");
        for (_, x) in map.iter_mut() {
            *x = untimed(x.take());
        }
    } else if let Some(list) = v.as_array_mut() {
        for x in list.iter_mut() {
            *x = untimed(x.take());
        }
    }
    v
}

fn card(c: Card) -> String {
    nlhe::cards::card_string(c)
}

#[test]
fn search_serve_answers_from_the_seats_cards_and_the_board_dealt() {
    let bp = hu_blueprint();
    let leaf = leaf_tables(&bp);
    // Three servers, each with its own agent: the board sent as dealt so far, all five real
    // cards sent (allowed), and five with other cards still to come. Before each hand, the
    // third also scores a finished hand with other hole cards (`equity`, the only request that
    // carries the opponent's cards).
    let agents: Vec<SearchAgent<Category>> = (0..3)
        .map(|_| SearchAgent::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), fast()))
        .collect();
    let servers: Vec<Server<'_>> = agents
        .iter()
        .map(|a| Server {
            strategy: a,
            searcher: Some(a),
            table: Table {
                stack: HU_STACK,
                small_blind: 50,
                big_blind: 100,
                button: 0,
            },
            info: json!({}),
        })
        .collect();
    let mut asked = 0;
    for h in 0..24u64 {
        let seat = (h % 2) as usize;
        let button = ((h / 2) % 2) as usize;
        let table =
            json!({"stack": HU_STACK, "small_blind": 50, "big_blind": 100, "button": button});
        let d = deals(arena::mix(61, h), 2, seat);
        let config = Config::new(&even(2, HU_STACK), 50, 100, 0, button).unwrap();
        let mut state = State::new(&config, d.dealt).unwrap();
        for s in &servers {
            assert_eq!(s.answer(r#"{"cmd": "new_hand"}"#), json!({"ok": true}));
        }
        let names = |cards: &[Card]| cards.iter().map(|&c| card(c)).collect::<Vec<_>>();
        let other = d.other_holes.hole;
        let equity = json!({"cmd": "equity", "holes": [names(&other[0]), names(&other[1])],
                            "board": names(&d.dealt.board), "actions": ["f"], "table": table});
        assert!(servers[2]
            .answer(&equity.to_string())
            .get("error")
            .is_none());
        // Five cards with the ones still to come replaced (the flop's on: every board card).
        let later = d.other_boards[0].1.board;
        let mut step = 0u64;
        while let Some(cur) = state.current_player() {
            let actions: Vec<String> = state
                .history()
                .iter()
                .map(|m| action_code(m.action))
                .collect();
            let action = if cur == seat {
                let hole = state.hole_cards(seat);
                let hole = json!([card(hole[0]), card(hole[1])]);
                let shown = state.street().board_len();
                let real = d.dealt.board;
                let mut other = real;
                other[shown..].copy_from_slice(&later[shown..]);
                let boards = [names(&real[..shown]), names(&real), names(&other)];
                let answers: Vec<Value> = servers
                    .iter()
                    .zip(&boards)
                    .map(|(s, b)| {
                        let req = json!({"cmd": "act", "seat": seat, "hole": hole, "board": b,
                                         "actions": actions, "table": table});
                        untimed(s.answer(&req.to_string()))
                    })
                    .collect();
                assert!(answers[0].get("error").is_none(), "{}", answers[0]);
                assert_eq!(
                    answers[1], answers[0],
                    "hand {h}: the full board changed the answer"
                );
                assert_eq!(
                    answers[2], answers[0],
                    "hand {h}: other cards to come changed the answer"
                );
                asked += 1;
                let probs = answers[0]["probs"].as_array().unwrap().clone();
                let legal = state.legal_actions();
                let mut u = (arena::mix(h, step) >> 11) as f64 / (1u64 << 53) as f64;
                let mut chosen = None;
                for p in &probs {
                    let a = search::serve::parse_action(p[0].as_str().unwrap()).unwrap();
                    assert!(legal.allows(a), "serve offered {a:?}, not legal");
                    let w = p[1].as_f64().unwrap();
                    chosen = Some(a);
                    if u < w {
                        break;
                    }
                    u -= w;
                }
                chosen.unwrap()
            } else {
                wild(&View::new(&state, cur, arena::mix(h, 2000 + step)))
            };
            step += 1;
            state.apply(action).unwrap();
        }
    }
    assert!(asked > 30, "{asked}");
}

// ------------------------------------------------------------------ the check itself

/// A player that peeks: it is given every deal's hole cards by a back door (as a leak would),
/// and raises with the best hand at the table. The check must catch it.
#[derive(Clone)]
struct Peeker {
    holes: Arc<Mutex<Vec<[Card; 2]>>>,
}

impl Player for Peeker {
    fn act(&mut self, view: &View<'_>) -> Action {
        let holes = self.holes.lock().unwrap();
        let mine = preflop_class(view.hole());
        let best = (0..view.num_players())
            .filter(|&s| s != view.seat())
            .all(|s| preflop_class(holes[s]) <= mine);
        if best {
            view.raise_pot(1.0)
        } else {
            view.check_or_call()
        }
    }
}

#[test]
#[should_panic(expected = "hidden cards changed a decision")]
fn the_check_catches_a_player_that_sees_the_opponents_cards() {
    // The back door is filled per world: the cards dealt in the first, the replaced ones after.
    let worlds = Arc::new(Mutex::new(0u32));
    let make = || {
        let mut w = worlds.lock().unwrap();
        *w += 1;
        let which = *w;
        let holes = Arc::new(Mutex::new(Vec::new()));
        let filled = Arc::clone(&holes);
        Agent::new("peeker", move || {
            Box::new(PeekerFor {
                peeker: Peeker {
                    holes: Arc::clone(&filled),
                },
                world: which,
            })
        })
    };
    check_agent(&make, 2, &even(2, 10_000), 60, 71);
}

/// The peeker with its back door filled from the deal of the hand it is in: in the first world
/// the cards dealt, in the second the replaced ones (`deals` with the same seeds).
struct PeekerFor {
    peeker: Peeker,
    world: u32,
}

impl Player for PeekerFor {
    fn begin_hand(&mut self, view: &View<'_>) {
        // Find the hand's deal from the seat's cards: the seeds `world` uses for hand h.
        let n = view.num_players();
        let seat = view.seat();
        let found = (0..60u64)
            .map(|h| (h, deals(arena::mix(71, h), n, (h % n as u64) as usize)))
            .find(|(h, d)| (h % n as u64) as usize == seat && d.dealt.hole[seat] == view.hole());
        if let Some((_, d)) = found {
            let deal = if self.world == 1 {
                d.dealt
            } else {
                d.other_holes
            };
            *self.peeker.holes.lock().unwrap() = deal.hole[..n].to_vec();
        }
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.peeker.act(view)
    }
}

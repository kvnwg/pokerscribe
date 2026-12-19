//! L3's X (`search::adapt`; `docs/research/runs/l3/DESIGN.md`, 5.7 and 10) on a small trained
//! table of four at 20 big blinds. Seat 0 (the big blind) is the agent; seat 1 is a station
//! that limps, calls every bet and, checked to after the flop, sometimes bets 40% of the pot
//! (off the menu, so X adds it and solves again); seats 2 and 3 fold whenever they must pay.
//! Checked to, it also bets the menu's size (75% of the pot on the flop, the pot on the turn,
//! all in on the river), which stays in X's tree, so a commit can hold two decisions of ours.
//! Every hand is a pot of two after the flop between the agent and the station.
//!
//! - Where nothing is material (an empty book, or p = 0 at every node with a book that learns
//!   every hand), X plays S's probabilities bit for bit at every decision and for every hand
//!   (5.7, properties 1, 3 and 4), its reference solves are S's solves, and the ledger takes
//!   the gifts and the pots without changing play.
//! - With no budget (B_start = 0, ε0 = 0, γ = 0) X's own solve runs against a learned station
//!   and λ = 0 in every commit with D > 0, λ = 1 where D ≤ 0; the ledger's risk stays at 0,
//!   its budget at 0, and the shadow ledger (γ = 1) adds up the reports (property 2).
//! - With a small budget the answer is the behavioural mixture of the two solves, q(h)
//!   computed from the solves' rows over our earlier decisions of the commit, and our range
//!   after a mixed round is the mixture's, in the next round's reference solve too
//!   (property 5).
//! - Queries are pure: 10,000 of them from four threads in different orders give the same
//!   answers and leave the book's bytes, the ledgers and the generation unchanged (property 6).
//! - A new stream is a fresh object; the generation only grows; the clock skips X's solve and
//!   counts it; the options version 1 doesn't build are refused.
//! - With S's multiway search (seat 2 sees some flops), X reads a round S played by a multiway
//!   solve as S does: S bit for bit where nothing is material, the model's range S's belief at
//!   w = 0, and S's belief with a learned book wherever every round so far was S's.

use std::sync::Arc;
use std::time::Duration;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal as Cards, Rake, State};
use oppmodel::{
    Book, Environment, Evidence, Format, HandObs, ModelConfig, Observer6, Scratch, SigmaStar,
    FEATURES,
};
use search::adapt::{Adapt, GiftRule, L3Config, Outcome, Safety, Segment, XRound};
use search::cards::{card_mask, combo_cards, combo_index, NUM_COMBOS};
use search::leaf::{build_reference, BuildConfig, Header, LeafGame, LeafTables, Start, BOTH_LANES};
use search::six::{Limit, Multiway, MultiSix, Search6, SixSettings};
use search::solve::{live_combos, LeafChoice, Settings};
use search::street::{find_action, legalize_with, Kind};
use search::table_leaf::TableLeaves;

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

fn menus() -> TableMenus {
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

const PLAYERS: usize = 4;
const STACK: u32 = 2_000;

fn table_game() -> TableGame<Category> {
    TableGame::new(PLAYERS, 20, &menus(), Category, 1 << 22).unwrap()
}

fn blueprint() -> Arc<TableBlueprint<Category>> {
    let iterations = if cfg!(debug_assertions) { 300 } else { 3_000 };
    let mut solver = Mccfr::new(table_game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(table_game(), file).unwrap())
}

/// Leaf tables of the blueprint's two-player turn starts, built in memory.
fn tables(bp: &TableBlueprint<Category>) -> Arc<LeafTables> {
    let leaves = TableLeaves::new(bp, Start::Turn);
    let nodes = leaves.leaf_nodes(Start::Turn);
    let config = BuildConfig {
        deals: if cfg!(debug_assertions) { 300 } else { 2_000 },
        seed: 5,
        block: 1_000,
        lanes: BOTH_LANES,
        start: Start::Turn,
        rake: Rake::NONE,
    };
    let q = build_reference(&leaves, &nodes, &config);
    let header = Header {
        nodes: nodes.clone(),
        buckets: leaves.leaf_cells(Start::Turn),
        start: Start::Turn,
        lanes: BOTH_LANES,
        deals: config.deals,
        seed: config.seed,
        bias: search::leaf::BIAS,
        prior_deals: search::leaf::PRIOR_DEALS,
        strategy: "in memory".into(),
        strategy_hash: "0".into(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: None,
        groups: None,
        cells: None,
    };
    Arc::new(LeafTables::new(header, q))
}

fn settings_with(limit: Limit) -> SixSettings {
    SixSettings {
        two: Settings {
            flop_iterations: 60,
            turn_iterations: 40,
            river_iterations: 200,
            flop_parallel: false,
            leaf_choice: LeafChoice::Both,
            ..Settings::default()
        },
        multiway: Multiway::Blueprint,
        limit,
    }
}

fn settings() -> SixSettings {
    settings_with(Limit::default())
}

fn sigma_star() -> SigmaStar {
    SigmaStar {
        file_sha256: "0".repeat(64),
        read_rules: "none".into(),
        tables: "category".into(),
    }
}

fn empty_book() -> Book {
    Book::new(
        Environment::simulator(),
        Format::SixMax,
        ModelConfig::default(),
        sigma_star(),
        serde_json::Value::Null,
    )
}

const IDS: [Option<&str>; PLAYERS] = [None, Some("sim:station"), Some("sim:fold-button"), Some("sim:fold-small")];

fn ids() -> Vec<Option<String>> {
    IDS.iter().map(|x| x.map(String::from)).collect()
}

/// The button in seat 2: the small blind 3, the big blind 0 (the agent), seat 1 first to act.
fn hand(seed: u64) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
    State::new(&config, Cards::from_seed(seed, PLAYERS, 2)).unwrap()
}

/// The opponents: seat 1 a station, seats 2 and 3 fold whenever they must pay.
fn opponent(seat: usize, state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    if seat != 1 {
        return if legal.check { Action::Check } else { Action::Fold };
    }
    if legal.check {
        if let (true, Some(r)) = (state.street() != Street::Preflop, legal.raise) {
            let share = match (rng.below(10), state.street()) {
                (0..=2, _) => 0.4,
                (3..=4, Street::Flop) => 0.75,
                (3..=4, Street::Turn) => 1.0,
                (3..=4, _) => return Action::RaiseTo(r.max_to),
                _ => return Action::Check,
            };
            let to = (state.pot() as f64 * share).round() as u32;
            return Action::RaiseTo(to.clamp(r.min_to, r.max_to));
        }
        return Action::Check;
    }
    Action::Call
}

fn probs_of<S: Strategy + ?Sized>(s: &S, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hole, &mut out);
    out.as_slice().to_vec()
}

fn sample<S: Strategy + ?Sized>(s: &S, state: &State, rng: &mut Rng) -> Action {
    let probs = probs_of(s, state, state.hole_cards(0));
    let w: Vec<f64> = probs.iter().map(|x| x.1).collect();
    probs[rng.sample(&w)].0
}

/// Hand `seed` with seat 0 played by `ours`.
fn play(seed: u64, rng: &mut Rng, mut ours: impl FnMut(&State, &mut Rng) -> Action) -> State {
    let mut s = hand(seed);
    while let Some(seat) = s.current_player() {
        let a = if seat == 0 { ours(&s, rng) } else { opponent(seat, &s, rng) };
        s.apply(a).unwrap();
    }
    s
}

/// A book that has seen `hands` hands of the opponents from seat 0, seat 0 playing Mark 3.
fn station_book(bp: &TableBlueprint<Category>, hands: usize) -> Book {
    let mut book = empty_book();
    let env = Environment::simulator();
    let mut observer = Observer6::new(bp, &env);
    let mut scratch = Scratch::new();
    let mut obs = HandObs::default();
    let mut rng = Rng::new(17);
    for i in 0..hands {
        let state = play(50_000 + i as u64, &mut rng, |s, rng| sample(bp, s, rng));
        for opp in 1..PLAYERS {
            observer.observe(&state, 0, opp, &mut obs);
            if obs.decisions.is_empty() && obs.shown.is_none() {
                continue;
            }
            let p = book.player_or_add(IDS[opp].unwrap()).unwrap();
            book.observe(p, &obs, &mut scratch);
        }
        book.end_hand();
    }
    book
}

fn x_agent(
    bp: &Arc<TableBlueprint<Category>>,
    leaf: &Arc<LeafTables>,
    six: SixSettings,
    book: Book,
    cfg: L3Config,
    frozen: bool,
) -> Adapt<Category> {
    let x = Adapt::new(Search6::new(Arc::clone(bp), Some(Arc::clone(leaf)), six), book, cfg, frozen).unwrap();
    x.set_ids(&ids());
    x
}

/// Every hand not blocked by the board, every 13th.
fn some_hands(state: &State) -> Vec<[Card; 2]> {
    let mask = card_mask(state.board());
    (0..NUM_COMBOS)
        .step_by(13)
        .map(combo_cards)
        .filter(|h| mask & (1 << h[0] | 1 << h[1]) == 0)
        .collect()
}

/// X and S agree at `state` for seat 0's hand and, for each action S could take, the
/// probability of it for a sample of hands; where X plays the round, its reference solve is
/// S's solve.
fn assert_same(x: &Adapt<Category>, s: &Search6<Category>, state: &State) -> bool {
    let public = PublicState::new(state);
    let hole = state.hole_cards(0);
    let want = probs_of(s, state, hole);
    assert_eq!(probs_of(x, state, hole), want, "at {:?}", state.history());
    let hands = some_hands(state);
    let legal = state.legal_actions();
    for a in [Action::Fold, Action::Check, Action::Call]
        .into_iter()
        .chain(want.iter().map(|w| w.0))
        .filter(|&a| legal.allows(a))
    {
        let (mut px, mut ps) = (vec![0.0; hands.len()], vec![0.0; hands.len()]);
        x.action_prob_for_range(&public, a, &hands, &mut px);
        s.action_prob_for_range(&public, a, &hands, &mut ps);
        assert_eq!(px, ps, "{a:?} at {:?}", state.history());
    }
    match x.decide_round(&public) {
        Some(round) => {
            if let (Outcome::Play { .. }, Some(plan)) = (round.outcome, s.plan(&public)) {
                let seg = round.segments.last().unwrap();
                assert_eq!(seg.reference.strategy, plan.solve.strategy, "S's solve, bit for bit");
                assert!(seg.x.is_none());
            }
            true
        }
        None => false,
    }
}

#[test]
fn where_nothing_is_material_x_plays_s_bit_for_bit() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let s = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings());
    let hands = if cfg!(debug_assertions) { 3 } else { 14 };
    // An empty frozen book: no profile, every decision S's.
    let x = x_agent(&bp, &leaf, settings(), empty_book(), L3Config::default(), true);
    let mut rng = Rng::new(5);
    for seed in 0..hands {
        let state = play(seed, &mut rng, |st, rng| {
            assert!(!assert_same(&x, &s, st));
            sample(&x, st, rng)
        });
        x.observe_hand(&state, 0).unwrap();
    }
    let c = x.take_counts();
    assert!(c.as_s > 0 && c.x_decisions == 0, "{c:?}");

    // Profiles that are never material (p = 0) and a book that learns every hand: X runs its
    // own rounds, ranges and ledger, and plays S.
    let cfg = L3Config {
        p_max: 0.0,
        ..L3Config::default()
    };
    let x = x_agent(&bp, &leaf, settings(), station_book(&bp, 5), cfg, false);
    let mut rng = Rng::new(6);
    let (mut rounds, mut gifts, mut pots) = (0, 0.0, 0);
    for seed in 100..100 + hands {
        let mut by_x = 0;
        let state = play(seed, &mut rng, |st, rng| {
            by_x += assert_same(&x, &s, st) as usize;
            sample(&x, st, rng)
        });
        let report = x.observe_hand(&state, 0).unwrap();
        assert_eq!(report.rounds.is_empty(), by_x == 0, "{report:?}");
        for r in &report.rounds {
            assert_eq!(r.seat, 1);
            assert_eq!(r.restricted_commits, 0);
            assert!(r.charge_bb == 0.0 && r.lambda.iter().all(|&l| l == 0.0));
            assert_eq!(r.gifts_missed, 0, "{r:?}");
            gifts += r.gifts_bb.iter().sum::<f64>();
            rounds += 1;
        }
        pots += !report.rounds.is_empty() as u64;
        let l = x.ledger("sim:station").unwrap();
        assert!((l.gifts_bb - gifts).abs() < 1e-9 && l.risk_bb == 0.0 && l.searched_pots == pots, "{l:?}");
        assert!((l.budget_bb - (0.05 * pots as f64 + gifts)).abs() < 1e-9, "{l:?}");
    }
    let c = x.take_counts();
    println!("{c:?}, {rounds} rounds, gifts {gifts:.3} bb");
    assert!(c.x_decisions > 3 * hands as u64 / 2 && c.segments > hands as u64 && c.restricted_segments == 0 && c.mixed == 0, "{c:?}");
    assert!(rounds > hands);
}

/// q(h) at our combo `pos` (5.4), computed here from the commit's two solves.
fn q_of(seg: &Segment, round: &XRound, pos: usize) -> f64 {
    let Some(x) = &seg.x else { return 0.0 };
    if seg.lambda <= 0.0 {
        return 0.0;
    }
    let (mut px, mut ps) = (seg.lambda, 1.0 - seg.lambda);
    let tree = &seg.reference.tree;
    for &i in round.mine.iter().filter(|&&i| i >= seg.from && i < round.actions.len()) {
        let node = tree.walk(&round.actions[..i]).unwrap();
        let Kind::Decision { actions, .. } = &tree.nodes[node].kind else { panic!() };
        let a = find_action(&tree.nodes[node].state, actions, round.actions[i]).unwrap();
        px *= x.row(node, pos)[a] as f64;
        ps *= seg.reference.row(node, pos)[a] as f64;
    }
    if seg.lambda >= 1.0 {
        1.0
    } else if px + ps > 0.0 {
        px / (px + ps)
    } else {
        seg.lambda
    }
}

/// The mixture's probability of each real action legal at `state` for our combo at `pos`.
fn mixture_probs(seg: &Segment, round: &XRound, node: usize, pos: usize, state: &State) -> Vec<(Action, f64)> {
    let q = q_of(seg, round, pos);
    let Kind::Decision { actions, .. } = &seg.reference.tree.nodes[node].kind else { panic!() };
    let r = seg.reference.row(node, pos);
    let xr = seg.x.as_ref().map(|x| x.row(node, pos));
    let legal = state.legal_actions();
    let mut merged: Vec<(Action, f64)> = Vec::new();
    for (i, &a) in actions.iter().enumerate() {
        let p = match xr {
            Some(xr) => q * xr[i] as f64 + (1.0 - q) * r[i] as f64,
            None => r[i] as f64,
        };
        if p <= 0.0 {
            continue;
        }
        let a = legalize_with(&legal, a);
        match merged.iter_mut().find(|m| m.0 == a) {
            Some(m) => m.1 += p,
            None => merged.push((a, p)),
        }
    }
    let total: f64 = merged.iter().map(|m| m.1).sum();
    merged.into_iter().map(|(a, p)| (a, p / total)).collect()
}

#[test]
fn with_no_budget_x_mixes_only_where_it_is_no_more_exploitable() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let s = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings());
    let cfg = L3Config {
        eps0_bb: 0.0,
        gamma: 0.0,
        b_start_bb: 0.0,
        ..L3Config::default()
    };
    let x = x_agent(&bp, &leaf, settings(), station_book(&bp, 400), cfg, false);
    let hands = if cfg!(debug_assertions) { 3 } else { 16 };
    let mut rng = Rng::new(8);
    let (mut restricted, mut positive, mut negative, mut equal_to_s) = (0, 0, 0, 0);
    let (mut shadow_risk, mut gifts) = (0.0, 0.0);
    let mut ds = Vec::new();
    for seed in 200..200 + hands {
        let mut mixed = false;
        let state = play(seed, &mut rng, |st, rng| {
            let public = PublicState::new(st);
            if let Some(round) = x.decide_round(&public) {
                for seg in &round.segments {
                    mixed |= seg.x.is_some() && seg.lambda > 0.0;
                }
            }
            if !mixed {
                // Nothing mixed in the hand so far: S's play.
                assert_eq!(probs_of(&x, st, st.hole_cards(0)), probs_of(&s, st, st.hole_cards(0)));
                equal_to_s += 1;
            }
            sample(&x, st, rng)
        });
        let report = x.observe_hand(&state, 0).unwrap();
        for r in &report.rounds {
            restricted += r.restricted_commits;
            for (&d, &l) in r.d_bb.iter().zip(&r.lambda) {
                ds.push(d);
                if d > 0.0 {
                    positive += 1;
                    assert_eq!(l, 0.0, "D {d} > 0 with no budget");
                } else if d < 0.0 {
                    negative += 1;
                    assert_eq!(l, 1.0, "D {d} <= 0");
                }
            }
            assert_eq!(r.charge_bb, 0.0);
            shadow_risk += r.shadow_charge_bb;
            gifts += r.gifts_bb.iter().sum::<f64>();
        }
        let l = x.ledger("sim:station").unwrap();
        assert!(l.risk_bb == 0.0 && l.budget_bb == 0.0, "{l:?}");
        assert!((l.gifts_bb - gifts).abs() < 1e-9, "{l:?}");
        assert!((l.shadow.risk_bb - shadow_risk).abs() < 1e-9 && l.shadow.gamma == 1.0, "{l:?}");
        assert!((l.shadow.budget_bb - (l.gifts_bb - l.shadow.risk_bb)).abs() < 1e-9, "{l:?}");
        assert!(l.shadow.risk_bb >= 0.0);
    }
    let c = x.take_counts();
    println!("{c:?}: restricted commits {restricted}, D > 0 {positive}, D < 0 {negative}, decisions as S {equal_to_s}, D {ds:?}, gifts {gifts:.3}, shadow risk {shadow_risk:.4}");
    assert!(restricted >= 3 && c.x_solves >= 3 && positive >= 1, "{c:?}");
}

/// `safety=kappa` (trade-off T3, built and off: DESIGN 5.4, K4). One solve a commit, j held with
/// `λ p`, D predicted as κ × the commit's largest `p × |θ̂|`:
/// - with no budget (λ = 0) X plays S bit for bit at every decision;
/// - with a budget that covers any D (λ = 1) it plays exactly what the measured form plays
///   at λ = 1, its one solve being the measured form's X solve;
/// - with a small budget, λ is the budget's share of κ's D and the ledger never spends past it;
/// - every restricted commit reports its `p × |θ̂|`, κ's D and, with λ > 0, the logged best
///   response; the measured form reports `p × |θ̂|` beside its D (κ's calibration).
#[test]
fn kappa_plays_one_solve_a_commit_s_at_no_budget_and_x_at_a_full_one() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let s = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings());
    let book = station_book(&bp, 400);
    let copy = |b: &Book| Book::from_bytes(&b.to_bytes().unwrap(), &Environment::simulator(), &sigma_star()).unwrap();
    let kappa = [5.0, 4.0, 3.0];
    let full = L3Config { b_start_bb: 1e9, ..L3Config::default() };
    let none = L3Config { eps0_bb: 0.0, gamma: 0.0, b_start_bb: 0.0, ..L3Config::default() };
    let small = L3Config { eps0_bb: 0.0, gamma: 0.0, b_start_bb: 0.02, ..L3Config::default() };
    let k = |c: &L3Config| L3Config { safety: Safety::Kappa, kappa, ..c.clone() };
    let measured_full = x_agent(&bp, &leaf, settings(), copy(&book), full.clone(), false);
    let kappa_full = x_agent(&bp, &leaf, settings(), copy(&book), k(&full), false);
    let kappa_none = x_agent(&bp, &leaf, settings(), copy(&book), k(&none), false);
    let kappa_small = x_agent(&bp, &leaf, settings(), book, k(&small), false);
    let hands = if cfg!(debug_assertions) { 2 } else { 10 };
    let mut rng = Rng::new(51);
    let (mut decisions, mut exploited, mut partial) = (0, 0, 0);
    for seed in 1200..1200 + hands {
        let state = play(seed, &mut rng, |st, rng| {
            let hole = st.hole_cards(0);
            let public = PublicState::new(st);
            assert_eq!(probs_of(&kappa_none, st, hole), probs_of(&s, st, hole), "no budget: S");
            let probs = probs_of(&kappa_full, st, hole);
            assert_eq!(probs, probs_of(&measured_full, st, hole), "a full budget: X's solve");
            if let Some(round) = kappa_full.decide_round(&public) {
                for seg in &round.segments {
                    assert!(seg.kappa == (seg.restricted > 0) && seg.x.is_none());
                    if seg.restricted > 0 {
                        assert_eq!(seg.lambda, 1.0);
                        assert!(seg.p_size > 0.0 && seg.br_bb.is_some_and(f64::is_finite), "{}", seg.p_size);
                        exploited += 1;
                    }
                }
            }
            for x in [&kappa_none, &kappa_small] {
                let Some(round) = x.decide_round(&public) else { continue };
                for seg in round.segments.iter().filter(|g| g.restricted > 0) {
                    let street = st.street();
                    assert_eq!(seg.d_bb, L3Config { kappa, ..L3Config::default() }.kappa_d(street, seg.p_size));
                    if std::ptr::eq(x, &kappa_none) {
                        assert!(seg.lambda == 0.0 && seg.charge_bb == 0.0 && seg.br_bb.is_none());
                    } else if seg.lambda > 0.0 && seg.lambda < 1.0 {
                        partial += 1;
                    }
                }
            }
            decisions += 1;
            let w: Vec<f64> = probs.iter().map(|x| x.1).collect();
            probs[rng.sample(&w)].0
        });
        let a = measured_full.observe_hand(&state, 0).unwrap();
        let b = kappa_full.observe_hand(&state, 0).unwrap();
        kappa_none.observe_hand(&state, 0).unwrap();
        let c = kappa_small.observe_hand(&state, 0).unwrap();
        assert_eq!(a.updated, b.updated);
        for (ra, rb) in a.rounds.iter().zip(&b.rounds) {
            assert_eq!(ra.p_size, rb.p_size, "the same commits, the same p × |θ̂|");
            for ((&d, &p), &br) in rb.d_bb.iter().zip(&rb.p_size).zip(&rb.br_bb) {
                assert_eq!(d > 0.0, p > 0.0);
                assert_eq!(br.is_some(), p > 0.0);
            }
            assert!(ra.br_bb.iter().all(Option::is_none), "the measured form logs no κ check");
            // κ's calibration reads the measured form's restricted commits only
            assert_eq!(ra.measured.len(), ra.p_size.len());
            for (&m, &p) in ra.measured.iter().zip(&ra.p_size) {
                assert_eq!(m, p > 0.0, "a restricted commit of the measured form is measured");
            }
            assert!(rb.measured.iter().all(|&m| !m), "κ measures nothing");
        }
        for r in &c.rounds {
            for (&d, &l) in r.d_bb.iter().zip(&r.lambda) {
                assert!(d == 0.0 || l <= 1.0);
            }
        }
        // the small budget is never overspent: the risk stays within B_start
        let l = kappa_small.ledger("sim:station").unwrap();
        assert!(l.risk_bb <= small.b_start_bb + 1e-12 && l.budget_bb >= -1e-12, "{l:?}");
        assert_eq!(kappa_none.ledger("sim:station").unwrap().risk_bb, 0.0);
    }
    let l = kappa_small.ledger("sim:station").unwrap();
    println!("{decisions} decisions, {exploited} exploited commits seen, {partial} partial; small ledger {l:?}");
    assert!(exploited >= 3 && l.risk_bb > 0.0, "the small budget was spent: {l:?}");
    let c = kappa_full.take_counts();
    assert!(c.x_solves > 0 && c.x_solves == c.restricted_segments, "{c:?}");
    assert!(kappa_none.take_counts().x_solves == 0);
}

#[test]
fn the_answer_is_the_behavioural_mixture_and_our_range_follows_it() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let cfg = L3Config {
        eps0_bb: 0.0,
        b_start_bb: 0.03,
        ..L3Config::default()
    };
    let x = x_agent(&bp, &leaf, settings(), station_book(&bp, 400), cfg, true);
    let hands = if cfg!(debug_assertions) { 3 } else { 24 };
    let mut rng = Rng::new(9);
    let (mut checked, mut fractional, mut later, mut ranges_checked) = (0, 0, 0, 0);
    for seed in 300..300 + hands {
        // Our range by the mixture, by hand: the flop's start, times what we played there.
        let mut track: Option<Vec<f64>> = None;
        let (mut started, mut mixed_flop) = (false, false);
        play(seed, &mut rng, |st, rng| {
            let public = PublicState::new(st);
            let street = st.street();
            if street == Street::Turn {
                if let Some(mut want) = track.take() {
                    let mask = card_mask(&st.board()[..4]);
                    for (c, w) in want.iter_mut().enumerate() {
                        let h = combo_cards(c);
                        if mask & (1 << h[0] | 1 << h[1]) != 0 {
                            *w = 0.0;
                        }
                    }
                    let (belief, _) = x.round_ranges(&public, Street::Turn, 0);
                    for c in 0..NUM_COMBOS {
                        let (g, w) = (belief.seat(0)[c], want[c]);
                        assert!((g - w).abs() <= 1e-9 * w.abs().max(1e-12), "combo {c}: {g} {w}");
                    }
                    // The turn's reference solve holds that range.
                    if let Some(round) = x.decide_round(&public) {
                        if let (Outcome::Play { player, .. }, Some(seg)) = (round.outcome, round.segments.first()) {
                            let (live, _) = live_combos(belief.seat(0), card_mask(&st.board()[..4]), Settings::default().prune);
                            assert_eq!(seg.reference.combos[player], live);
                        }
                    }
                    ranges_checked += mixed_flop as usize;
                }
            }
            let round = x.decide_round(&public);
            let played = round.as_ref().and_then(|r| match r.outcome {
                Outcome::Play { node, player } => Some((node, player)),
                _ => None,
            });
            if let (Some(round), Some((node, player))) = (&round, played) {
                let seg = round.segments.last().unwrap();
                let hole = st.hole_cards(0);
                if let Some(pos) = seg.reference.position(player, combo_index(hole[0], hole[1])) {
                    let want = mixture_probs(seg, round, node, pos, st);
                    let got = probs_of(&x, st, hole);
                    assert_eq!(got.len(), want.len(), "{got:?} {want:?}");
                    for (g, w) in got.iter().zip(&want) {
                        assert!(g.0 == w.0 && (g.1 - w.1).abs() < 1e-6, "{got:?} {want:?}");
                    }
                    checked += 1;
                    if seg.x.is_some() && seg.lambda > 0.0 && seg.lambda < 1.0 {
                        fractional += 1;
                        later += (q_of(seg, round, pos) != seg.lambda) as usize;
                    }
                }
            }
            if street == Street::Flop && !started {
                started = true;
                if played.is_some() {
                    track = Some(x.round_ranges(&public, Street::Flop, 0).0.seat(0).to_vec());
                }
            }
            let a = sample(&x, st, rng);
            // Our flop action, read by the mixture for every combo.
            if street == Street::Flop {
                match (track.as_mut(), &round, played) {
                    (Some(w), Some(round), Some((node, player))) => {
                        let seg = round.segments.last().unwrap();
                        mixed_flop |= seg.x.is_some() && seg.lambda > 0.0;
                        let Kind::Decision { actions, .. } = &seg.reference.tree.nodes[node].kind else { panic!() };
                        let i = find_action(&seg.reference.tree.nodes[node].state, actions, a).unwrap();
                        for (c, wc) in w.iter_mut().enumerate() {
                            if *wc <= 0.0 {
                                continue;
                            }
                            *wc *= match seg.reference.position(player, c) {
                                Some(pos) => {
                                    let r = seg.reference.row(node, pos);
                                    match seg.x.as_ref().filter(|_| seg.lambda > 0.0) {
                                        None => r[i] as f64,
                                        Some(xs) => {
                                            let q = q_of(seg, round, pos);
                                            if q <= 0.0 {
                                                r[i] as f64
                                            } else if q >= 1.0 {
                                                xs.row(node, pos)[i] as f64
                                            } else {
                                                ((q * xs.row(node, pos)[i] as f64 + (1.0 - q) * r[i] as f64) as f32) as f64
                                            }
                                        }
                                    }
                                }
                                None => 0.0,
                            };
                        }
                    }
                    _ => track = None,
                }
            }
            a
        });
    }
    let c = x.take_counts();
    println!("{c:?}: {checked} answers checked, {fractional} with 0 < λ < 1 ({later} later in the commit), {ranges_checked} turns after a mixed flop");
    assert!(checked > hands / 2 && fractional >= 2 && later >= 1 && ranges_checked >= 1, "{c:?}");
}

#[test]
fn queries_are_pure() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let cfg = L3Config {
        b_start_bb: 0.05,
        ..L3Config::default()
    };
    let x = Arc::new(x_agent(&bp, &leaf, settings(), station_book(&bp, 400), cfg, false));
    let mut rng = Rng::new(10);
    let learn = if cfg!(debug_assertions) { 1 } else { 4 };
    for seed in 400..400 + learn {
        let state = play(seed, &mut rng, |st, rng| sample(&*x, st, rng));
        x.observe_hand(&state, 0).unwrap();
    }
    // Decisions of hands never observed.
    let mut states: Vec<State> = Vec::new();
    for seed in 500..503 {
        play(seed, &mut rng, |st, rng| {
            states.push(st.clone());
            sample(&*x, st, rng)
        });
    }
    let bytes = x.book_bytes().unwrap();
    let ledger = x.ledger("sim:station");
    let generation = x.generation();
    let queries: Vec<(usize, [Card; 2])> = (0..if cfg!(debug_assertions) { 400 } else { 10_000 })
        .map(|_| {
            let i = rng.below(states.len());
            let hands = some_hands(&states[i]);
            (i, hands[rng.below(hands.len())])
        })
        .collect();
    let answer = |q: &(usize, [Card; 2])| probs_of(&*x, &states[q.0], q.1);
    let want: Vec<_> = queries.iter().map(answer).collect();
    std::thread::scope(|scope| {
        for t in 0..4u64 {
            let (queries, want, answer) = (&queries, &want, &answer);
            scope.spawn(move || {
                let mut order: Vec<usize> = (0..queries.len()).collect();
                let mut rng = Rng::new(1_000 + t);
                for i in (1..order.len()).rev() {
                    order.swap(i, rng.below(i + 1));
                }
                for &i in &order {
                    assert_eq!(answer(&queries[i]), want[i]);
                }
            });
        }
    });
    assert_eq!(x.book_bytes().unwrap(), bytes);
    assert_eq!(x.ledger("sim:station"), ledger);
    assert_eq!(x.generation(), generation);
}

/// Ids by place (an arena or LBR6 host's rotating lineup, DESIGN 9): X at place 2 of a
/// lineup sits in seat 0 here, so the lineup is rotated by 2 and seat s holds place s + 2.
/// With the places' ids X plays, learns and charges exactly as with the seats' ids, hand for
/// hand: the same answers, the same reports, the same book. Its own place must have no id.
#[test]
fn ids_by_place_play_and_learn_as_ids_by_seat() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let book = station_book(&bp, 400);
    let copy = Book::from_bytes(&book.to_bytes().unwrap(), &Environment::simulator(), &sigma_star()).unwrap();
    let by_seat = x_agent(&bp, &leaf, settings(), copy, L3Config::default(), false);
    let by_place = Adapt::new(
        Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings()),
        book,
        L3Config::default(),
        false,
    )
    .unwrap();
    let seats = ids();
    // Place q sits in seat (q + 2) % 4: place q's id is seat (q + 2) % 4's.
    let places: Vec<Option<String>> = (0..PLAYERS).map(|q| seats[(q + 2) % PLAYERS].clone()).collect();
    assert_eq!(places[2], None);
    assert!(by_place.set_places(1, &places).is_err(), "X's own place has an id");
    assert!(by_place.set_places(7, &places).is_err());
    by_place.set_places(2, &places).unwrap();
    let hands = if cfg!(debug_assertions) { 2 } else { 8 };
    let mut rng = Rng::new(21);
    let mut compared = 0;
    for seed in 700..700 + hands {
        let state = play(seed, &mut rng, |st, rng| {
            let hole = st.hole_cards(0);
            let probs = probs_of(&by_seat, st, hole);
            assert_eq!(probs, probs_of(&by_place, st, hole));
            compared += 1;
            let w: Vec<f64> = probs.iter().map(|x| x.1).collect();
            probs[rng.sample(&w)].0
        });
        let a = by_seat.observe_hand(&state, 0).unwrap();
        let b = by_place.observe_hand(&state, 0).unwrap();
        assert_eq!(a, b);
        assert_eq!(by_seat.book_bytes().unwrap(), by_place.book_bytes().unwrap());
    }
    let (a, b) = (by_seat.take_counts(), by_place.take_counts());
    println!("{compared} decisions compared; {a:?}");
    assert_eq!(a, b);
    assert!(a.x_decisions > 0, "{a:?}");
}

#[test]
fn x_learns_only_what_its_seat_saw() {
    // The simulator hands X the finished hand with every seat's real cards
    // (`adapt_host::observe_seen`): the cards nobody showed never reach the book. The same
    // hand with the hidden seats' cards made up teaches the same, to the byte, and so does
    // the full hand given straight to `observe_hand` (X's own reading never looks at them).
    let bp = blueprint();
    let leaf = tables(&bp);
    let book = station_book(&bp, 300);
    let copy = |b: &Book| Book::from_bytes(&b.to_bytes().unwrap(), &Environment::simulator(), &sigma_star()).unwrap();
    let real = x_agent(&bp, &leaf, settings(), copy(&book), L3Config::default(), false);
    let made_up = x_agent(&bp, &leaf, settings(), copy(&book), L3Config::default(), false);
    let direct = x_agent(&bp, &leaf, settings(), book, L3Config::default(), false);
    let hands = if cfg!(debug_assertions) { 2 } else { 8 };
    let mut rng = Rng::new(31);
    let (mut hidden, mut shown) = (0, 0);
    for seed in 900..900 + hands {
        let state = play(seed, &mut rng, |st, rng| sample(&real, st, rng));
        let showdown = state.active_mask().count_ones() >= 2;
        let known: Vec<Option<[Card; 2]>> = (0..PLAYERS)
            .map(|s| (s == 0 || (showdown && !state.is_folded(s))).then(|| state.hole_cards(s)))
            .collect();
        hidden += known.iter().filter(|k| k.is_none()).count();
        shown += (1..PLAYERS).filter(|&s| known[s].is_some()).count();
        let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
        let seen = search::real::rebuild_seen(&config, state.history(), state.board(), &known);
        assert_ne!(
            (0..PLAYERS).map(|s| seen.hole_cards(s)).collect::<Vec<_>>(),
            (0..PLAYERS).map(|s| state.hole_cards(s)).collect::<Vec<_>>(),
            "the hidden seats' cards differ"
        );
        let a = search::adapt_host::observe_seen(&real, &state, 0).unwrap();
        let b = search::adapt_host::observe_seen(&made_up, &seen, 0).unwrap();
        let c = direct.observe_hand(&state, 0).unwrap();
        assert_eq!(a, b);
        assert_eq!(a, c);
        assert_eq!(real.book_bytes().unwrap(), made_up.book_bytes().unwrap());
        assert_eq!(real.book_bytes().unwrap(), direct.book_bytes().unwrap());
    }
    assert!(hidden > 0 && shown > 0, "hidden {hidden}, shown {shown}");
    assert!(search::adapt_host::observe_seen(&real, &hand(1), 0).is_err(), "a hand not finished");
    assert!(search::adapt_host::observe_seen(&real, &play(5, &mut rng, |st, rng| sample(&real, st, rng)), 9).is_err());
}

/// FC-M (DESIGN 11, PREREG_FC.md). M1-6's scoring reads only: with it on X gives the same
/// reports and learns the same book, to the byte, as with it off, and each opponent who
/// decided in a hand has one finite score of it, the count models starting afresh with each
/// stream. observe_models (N1-6's oracle books) learns the models exactly as observe_hand,
/// with the same scores, but no ledgers. Notes and posterior means are None for an id the book
/// hasn't.
#[test]
fn scoring_reads_only_and_observe_models_learns_the_models_alone() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let copy = |b: &Book| Book::from_bytes(&b.to_bytes().unwrap(), &Environment::simulator(), &sigma_star()).unwrap();
    let book = station_book(&bp, 100);
    let plain = x_agent(&bp, &leaf, settings(), copy(&book), L3Config::default(), false);
    let scored = x_agent(&bp, &leaf, settings(), copy(&book), L3Config::default(), false);
    let models = x_agent(&bp, &leaf, settings(), book, L3Config::default(), false);
    scored.set_scoring(true);
    models.set_scoring(true);
    let hands = if cfg!(debug_assertions) { 2 } else { 6 };
    let mut rng = Rng::new(41);
    let mut all = Vec::new();
    for seed in 1000..1000 + hands {
        let state = play(seed, &mut rng, |st, rng| sample(&plain, st, rng));
        let decided: Vec<String> = (1..PLAYERS)
            .filter(|&s| state.history().iter().any(|a| a.seat as usize == s))
            .map(|s| IDS[s].unwrap().to_string())
            .collect();
        let a = plain.observe_hand(&state, 0).unwrap();
        let b = scored.observe_hand(&state, 0).unwrap();
        assert_eq!(a, b, "scoring changes no report");
        assert_eq!(plain.book_bytes().unwrap(), scored.book_bytes().unwrap(), "nor the book");
        assert_eq!(models.observe_models(&state, 0).unwrap(), a.updated);
        let s = scored.take_scores();
        assert_eq!(s, models.take_scores(), "the same scores from observe_models");
        assert_eq!(s.iter().map(|x| x.id.clone()).collect::<Vec<_>>(), decided);
        for x in &s {
            assert!(x.decisions > 0);
            for v in [x.model, x.sigma, x.count, x.count_sizes] {
                assert!(v.is_finite() && v >= 0.0, "{x:?}");
            }
        }
        all.extend(s);
        for id in IDS.iter().flatten() {
            assert_eq!(plain.posterior_means(id), models.posterior_means(id), "{id}");
            let json = |x: &Adapt<Category>| serde_json::to_string(&x.notes(id)).unwrap();
            assert_eq!(json(&plain), json(&models), "{id}");
        }
        assert!(plain.ledger("sim:station").is_some() && models.ledger("sim:station").unwrap().searched_pots == 0);
    }
    assert!(plain.take_scores().is_empty(), "scoring is off by default");
    assert!(all.iter().any(|x| x.id == "sim:station") && all.len() >= hands as usize);
    // The count models learn within a stream: a stream started afresh scores the first hand as
    // the first stream did, and turning scoring off drops what was taken.
    let first = &all[0];
    scored.new_stream(Some(copy(&station_book(&bp, 100)))).unwrap();
    scored.set_ids(&ids());
    let state = play(1000, &mut Rng::new(41), |st, rng| sample(&scored, st, rng));
    scored.observe_hand(&state, 0).unwrap();
    assert_eq!(&scored.take_scores()[0], first);
    scored.observe_hand(&state, 0).unwrap();
    scored.set_scoring(false);
    assert!(scored.take_scores().is_empty());
    for x in [&plain, &scored, &models] {
        assert!(x.notes("sim:nobody").is_none() && x.posterior_means("sim:nobody").is_none());
    }
    // A frozen book learns nothing and scores nothing.
    let frozen = x_agent(&bp, &leaf, settings(), empty_book(), L3Config::default(), true);
    frozen.set_scoring(true);
    assert_eq!(frozen.observe_models(&state, 0).unwrap(), 0);
    assert!(frozen.take_scores().is_empty() && frozen.notes("sim:station").is_none());
}

#[test]
fn a_new_stream_is_a_fresh_object_and_the_generation_only_grows() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let x = x_agent(&bp, &leaf, settings(), station_book(&bp, 50), L3Config::default(), false);
    let fresh = x_agent(&bp, &leaf, settings(), empty_book(), L3Config::default(), false);
    let g0 = x.generation();
    assert!(fresh.generation() > g0);
    x.set_ids(&ids());
    assert_eq!(x.generation(), g0, "the same ids: the same view");
    let mut other = ids();
    other[2] = Some("sim:someone".into());
    x.set_ids(&other);
    let g1 = x.generation();
    assert!(g1 > fresh.generation());
    x.set_ids(&ids());
    let mut rng = Rng::new(11);
    let state = play(600, &mut rng, |st, rng| sample(&x, st, rng));
    x.observe_hand(&state, 0).unwrap();
    let g2 = x.generation();
    assert!(g2 > g1 && x.ledger("sim:station").is_some());
    x.new_stream(None).unwrap();
    assert!(x.generation() > g2);
    assert_eq!(x.book_bytes().unwrap(), fresh.book_bytes().unwrap());
    assert_eq!(x.take_counts(), fresh.take_counts());
    assert!(x.ledger("sim:station").is_none());
    // With the ids set again, both play the same.
    x.set_ids(&ids());
    let mut r1 = Rng::new(12);
    let mut r2 = Rng::new(12);
    let a = play(601, &mut r1, |st, rng| sample(&x, st, rng));
    let b = play(601, &mut r2, |st, rng| sample(&fresh, st, rng));
    assert_eq!(a.history(), b.history());
}

#[test]
fn the_clock_skips_x_s_solve_and_counts_it() {
    use search::adapt::x_fits;
    assert!(x_fits(Duration::from_millis(1_250), Duration::from_secs(1)));
    assert!(!x_fits(Duration::from_millis(1_249), Duration::from_secs(1)));
    let bp = blueprint();
    let leaf = tables(&bp);
    let bytes = station_book(&bp, 400).to_bytes().unwrap();
    let load = || Book::from_bytes(&bytes, &Environment::simulator(), &sigma_star()).unwrap();
    // No time at all: the reference solve can't run either, and the blueprint plays, as S.
    let none_left = Limit {
        clock: Some(Duration::ZERO),
        ..Limit::default()
    };
    let late = x_agent(&bp, &leaf, settings_with(none_left), load(), L3Config::default(), true);
    // Time for the reference only (the test's squeeze), and time for both.
    let hour = Limit {
        clock: Some(Duration::from_secs(3_600)),
        ..Limit::default()
    };
    let rushed = x_agent(&bp, &leaf, settings_with(hour), load(), L3Config::default(), true);
    rushed.squeeze_clock_for_tests(true);
    let calm = x_agent(&bp, &leaf, settings_with(hour), load(), L3Config::default(), true);
    let s = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings());
    let mut rng = Rng::new(13);
    for seed in 700..700 + if cfg!(debug_assertions) { 2 } else { 10 } {
        play(seed, &mut rng, |st, rng| {
            let hole = st.hole_cards(0);
            let public = PublicState::new(st);
            if x_route(&calm, &public) {
                assert_eq!(probs_of(&late, st, hole), probs_of(&*bp, st, hole));
                // Without X's solve, the reference's play: S's, nothing having been mixed.
                assert_eq!(probs_of(&rushed, st, hole), probs_of(&s, st, hole));
            }
            sample(&calm, st, rng)
        });
    }
    let (l, r, c) = (late.take_counts(), rushed.take_counts(), calm.take_counts());
    println!("late {l:?}\nrushed {r:?}\ncalm {c:?}");
    assert!(l.x_decisions > 0 && l.fallback == l.x_decisions && l.segments == 0, "{l:?}");
    assert!(r.restricted_segments > 0 && r.x_solves == 0, "{r:?}");
    assert_eq!(r.l3_skipped_clock + r.l3_skipped_clock_resolve, r.restricted_segments);
    assert!(r.l3_skipped_clock > 0 && r.l3_skipped_clock_resolve > 0, "{r:?}");
    assert!(c.x_solves > 0 && c.l3_skipped_clock + c.l3_skipped_clock_resolve == 0, "{c:?}");
}

/// Whether X plays the decision at `public` itself (a pot of two with a profile).
fn x_route(x: &Adapt<Category>, public: &PublicState<'_>) -> bool {
    x.decide_round(public).is_some()
}

#[test]
fn the_constants_and_the_options_version_1_does_not_build() {
    let cfg = L3Config::default();
    assert!(cfg.check().is_ok());
    // safety=kappa (T3, built and off) needs κ from a calibration, each street's above 0.
    let kappa = L3Config { safety: Safety::Kappa, kappa: [0.5, 0.4, 0.3], ..L3Config::default() };
    assert!(kappa.check().is_ok());
    assert_eq!(kappa.kappa_d(Street::Turn, 0.5), 0.2);
    for bad in [
        L3Config { safety: Safety::Kappa, ..L3Config::default() },
        L3Config { safety: Safety::Kappa, kappa: [0.5, 0.0, 0.3], ..L3Config::default() },
        L3Config { kappa: [0.5, f64::NAN, 0.3], ..L3Config::default() },
        L3Config { kappa: [-0.1, 0.4, 0.3], ..L3Config::default() },
        L3Config { gifts: GiftRule::Support, ..L3Config::default() },
        L3Config { gamma: 0.5, ..L3Config::default() },
        L3Config { p_max: 1.5, ..L3Config::default() },
        L3Config { sign_ramp: [0.9, 0.8], ..L3Config::default() },
        L3Config { eps0_bb: -0.1, ..L3Config::default() },
    ] {
        assert!(bad.check().is_err(), "{bad:?}");
    }
    assert!(serde_json::from_str::<L3Config>(r#"{"p_maxx": 0.5}"#).is_err());
    assert!(serde_json::from_str::<L3Config>(r#"{"safety": "kappaa"}"#).is_err());
    let parsed: L3Config = serde_json::from_str(r#"{"p_max": 0.5, "safety": "off", "ranges": "sigma"}"#).unwrap();
    assert_eq!(parsed.p_max, 0.5);
    // λ (5.4): 1 where X is no more exploitable, the budget's share of D otherwise, 0 with
    // nothing left or a negative budget, 1 with safety off.
    assert_eq!(cfg.lambda(-0.2, -5.0), 1.0);
    assert_eq!(cfg.lambda(0.0, 0.0), 1.0);
    assert_eq!(cfg.lambda(0.4, 0.1), 0.25);
    assert_eq!(cfg.lambda(0.4, 1.0), 1.0);
    assert_eq!(cfg.lambda(0.4, -5.0), 0.0);
    assert_eq!(cfg.lambda(f64::NAN, 1.0), 0.0);
    let off = L3Config { safety: Safety::Off, ..L3Config::default() };
    assert_eq!(off.lambda(0.4, -5.0), 1.0);
    // The materiality (5.3): 0 below the sample, the ramps' product at the largest feature.
    let mut e = Evidence { mean: [0.0; FEATURES], sd: [0.1; FEATURES], n_eff: 9.9 };
    e.mean[2] = -0.5;
    assert_eq!(cfg.materiality(&e), 0.0);
    e.n_eff = 10.0;
    assert_eq!(cfg.materiality(&e), 1.0);
    e.mean[2] = 0.375;
    e.sd[2] = 0.375 / 1.2815515655446004; // the sign at 0.90: two thirds of the sign's ramp
    let m = cfg.materiality(&e);
    assert!((m - 2.0 / 3.0 * 0.5).abs() < 1e-6, "{m}");

    // The book and the agent refuse what version 1 can't play (S's multiway search it plays:
    // x_reads_s_s_multiway_rounds_by_its_solve_as_s_does).
    let bp = blueprint();
    let leaf = tables(&bp);
    assert!(Adapt::new(Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), multi_settings()), empty_book(), cfg.clone(), false).is_ok());
    let x = Adapt::new(Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings()), empty_book(), cfg.clone(), false).unwrap();
    assert!(x.with_alias("sim:lbr6", "sim:station").is_err(), "alias= only with frozen=1");
    let mut other = empty_book();
    other.l3_config = serde_json::to_value(L3Config { p_max: 0.5, ..L3Config::default() }).unwrap();
    assert!(Adapt::new(Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings()), other, cfg, false).is_err());
}

#[test]
fn the_model_s_range_for_j_is_s_s_at_w_zero_and_keeps_what_sigma_never_plays() {
    use oppmodel::situation_of;
    use oppmodel::tilt::strength_from_weights;
    use search::table::ActionModel;
    let bp = blueprint();
    let leaf = tables(&bp);
    let hands = if cfg!(debug_assertions) { 2 } else { 8 };
    // w = 0: profiles without a decision. The model's range is S's belief, ours S's own.
    let mut book = empty_book();
    for id in IDS.iter().flatten() {
        book.player_or_add(id).unwrap();
    }
    let x = x_agent(&bp, &leaf, settings(), book, L3Config::default(), true);
    let s = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings());
    let mut rng = Rng::new(14);
    let mut checked = 0;
    for seed in 800..800 + hands {
        play(seed, &mut rng, |st, rng| {
            let public = PublicState::new(st);
            if st.street() != Street::Preflop {
                let (belief, model) = x.round_ranges(&public, st.street(), 0);
                let want = s.round_ranges(&public, st.street(), 0);
                assert_eq!(belief, *want);
                assert_eq!(model, *want);
                checked += 1;
            }
            sample(&x, st, rng)
        });
    }
    assert!(checked > hands);

    // A learned station: its range after a limp, by the model, worked out here.
    let bytes = station_book(&bp, 400).to_bytes().unwrap();
    let env = Environment::simulator();
    let book = Book::from_bytes(&bytes, &env, &sigma_star()).unwrap();
    let model = book.store().snapshot(book.player("sim:station").unwrap());
    let x = x_agent(&bp, &leaf, settings(), Book::from_bytes(&bytes, &env, &sigma_star()).unwrap(), L3Config::default(), true);
    let mut observer = Observer6::new(&bp, &env);
    let (mut kept, mut flops) = (0, 0);
    for seed in 900..900 + hands {
        play(seed, &mut rng, |st, rng| {
            let public = PublicState::new(st);
            if st.street() == Street::Flop && st.history().iter().all(|m| m.street == Street::Preflop) {
                let (belief, got) = x.round_ranges(&public, Street::Flop, 0);
                let config = Config::new(st.starting_stacks(), 50, 100, 0, 2).unwrap();
                let mut replay = State::new(&config, *st.deal()).unwrap();
                let mut solid = vec![1.0; NUM_COMBOS];
                let mut want = vec![1.0; NUM_COMBOS];
                for m in st.history() {
                    if m.seat == 1 {
                        let before = PublicState::new(&replay);
                        let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
                        let mut l = vec![0.0; NUM_COMBOS];
                        ActionModel::probs(&*bp, &before, m.action, &hands, &mut l);
                        let mut by_bucket = vec![0.0; 169];
                        for c in 0..NUM_COMBOS {
                            by_bucket[observer.bucket(combo_cards(c), &[]) as usize] += solid[c];
                        }
                        let mut strength = vec![0.0; 169];
                        strength_from_weights(&by_bucket, &mut strength);
                        let strength: Vec<f32> = strength.iter().map(|&x| x as f32).collect();
                        let read = model.read(&situation_of(&replay, Format::SixMax).path(Format::SixMax));
                        let tilted = observer.tilted_probs(&model, &read, &before, m.action, &strength).unwrap();
                        let w = read.w as f64;
                        assert!(w > 0.0);
                        for c in 0..NUM_COMBOS {
                            want[c] *= w * tilted[observer.bucket(combo_cards(c), &[]) as usize] + (1.0 - w) * l[c];
                            solid[c] *= l[c];
                        }
                    }
                    replay.apply(m.action).unwrap();
                }
                let mask = card_mask(&st.board()[..3]);
                for c in 0..NUM_COMBOS {
                    let h = combo_cards(c);
                    if mask & (1 << h[0] | 1 << h[1]) != 0 {
                        want[c] = 0.0;
                        solid[c] = 0.0;
                    }
                    assert!((got.seat(1)[c] - want[c]).abs() <= 1e-12 * want[c].max(1e-300), "{c}: {} {}", got.seat(1)[c], want[c]);
                    assert_eq!(belief.seat(1)[c], solid[c], "S's belief");
                    // A hand σ* never limps with keeps the model's weight.
                    if solid[c] == 0.0 && mask & (1 << h[0] | 1 << h[1]) == 0 {
                        assert!(got.seat(1)[c] > 0.0);
                        kept += 1;
                    }
                }
                flops += 1;
            }
            sample(&x, st, rng)
        });
    }
    println!("{flops} flops, {kept} hands σ* never plays kept by the model");
    assert!(flops >= 2 && kept > 0);
}

/// Seat 2 sees the flop: it calls before the flop, checks when it can and folds to a bet
/// after it, so a flop can start with three players (a round S plays with its multiway
/// search) and the turn with two; seats 1 and 3 as in `opponent`.
fn opponent_three(seat: usize, state: &State, rng: &mut Rng) -> Action {
    if seat != 2 {
        return opponent(seat, state, rng);
    }
    if state.legal_actions().check {
        Action::Check
    } else if state.street() == Street::Preflop {
        Action::Call
    } else {
        Action::Fold
    }
}

fn play_three(seed: u64, rng: &mut Rng, mut ours: impl FnMut(&State, &mut Rng) -> Action) -> State {
    let mut s = hand(seed);
    while let Some(seat) = s.current_player() {
        let a = if seat == 0 { ours(&s, rng) } else { opponent_three(seat, &s, rng) };
        s.apply(a).unwrap();
    }
    s
}

/// Players in the hand at the start of `street`'s round.
fn players_at(state: &State, street: Street) -> usize {
    PLAYERS
        - state
            .history()
            .iter()
            .filter(|m| m.street.index() < street.index() && m.action == Action::Fold)
            .count()
}

fn multi_settings() -> SixSettings {
    SixSettings {
        multiway: Multiway::Search(MultiSix {
            iterations: [2_048; 3],
            min_iterations: 64,
            turn_leaf: true,
            ..MultiSix::plan()
        }),
        ..settings()
    }
}

#[test]
fn x_reads_s_s_multiway_rounds_by_its_solve_as_s_does() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let hands = if cfg!(debug_assertions) { 2 } else { 12 };
    let s = Search6::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), multi_settings());
    // Profiles without a decision (w = 0): X plays its rounds of two and nothing is material,
    // so it is S bit for bit, its reference solves S's solves; the model's range is S's belief
    // through the multiway rounds too (j's ℓ there is S's solve, not the blueprint).
    let mut book = empty_book();
    for id in IDS.iter().flatten() {
        book.player_or_add(id).unwrap();
    }
    let x0 = x_agent(&bp, &leaf, multi_settings(), book, L3Config::default(), true);
    // A learned station: S's belief wherever every round so far was S's.
    let xl = x_agent(&bp, &leaf, multi_settings(), station_book(&bp, 60), L3Config::default(), true);
    let mut rng = Rng::new(31);
    let (mut decisions, mut multi, mut after, mut played) = (0, 0, 0, 0);
    for seed in 900..900 + hands {
        play_three(seed, &mut rng, |st, rng| {
            let public = PublicState::new(st);
            decisions += 1;
            played += assert_same(&x0, &s, st) as usize;
            let street = st.street();
            if street != Street::Preflop {
                let want = s.round_ranges(&public, street, 0);
                let (belief, model) = x0.round_ranges(&public, street, 0);
                assert_eq!(belief, *want, "at {:?}", st.history());
                assert_eq!(model, *want, "at {:?}", st.history());
                let all_s = (1..street.index()).all(|r| players_at(st, Street::ALL[r]) >= 3);
                if all_s {
                    assert_eq!(xl.round_ranges(&public, street, 0).0, *want, "at {:?}", st.history());
                }
                multi += s.multi_plan(&public).is_some() as usize;
                after += (1..street.index()).any(|r| s.multiway_reading(&public, Street::ALL[r], 0).is_some()) as usize;
            }
            sample(&x0, st, rng)
        });
    }
    println!("{decisions} decisions: {multi} from S's multiway solves, {after} after a round read by one, {played} in X's rounds");
    assert!(multi > 0 && after > 0 && played > 0, "the test met S's multiway search and X's rounds after it");
}

/// Materiality's effective sample is counted through the class hierarchy (`PREREG_FC.md`,
/// Amendment 1). With a book of 100 hands of the station, some of its classes after the flop
/// hold few decisions of their own; the count of each is at least the class's own and at most
/// the player's, some are under `n_eff_min` on their own and pass it on their parents'
/// evidence, are material there, and X restricts the station's nodes in its commits.
#[test]
fn a_sparse_class_under_a_watched_parent_counts_its_parents_evidence() {
    let bp = blueprint();
    let leaf = tables(&bp);
    let book = station_book(&bp, 100);
    let model = book.store().snapshot(book.player("sim:station").unwrap());
    let cfg = L3Config::default();
    let rho = ModelConfig::default().rho();
    let now = |n: &oppmodel::Node| n.n_eff as f64 * rho.powi(model.hands.saturating_sub(n.last_hand) as i32);
    let x = x_agent(&bp, &leaf, settings(), book, cfg.clone(), true);
    let hands = 12;
    let mut rng = Rng::new(9);
    let (mut classes, mut sparse_material, mut restricted) = (0, 0, 0);
    for seed in 300..300 + hands {
        let state = play(seed, &mut rng, |st, rng| {
            if let Some(round) = x.decide_round(&PublicState::new(st)) {
                restricted += round.segments.iter().map(|s| s.restricted).sum::<usize>();
            }
            sample(&x, st, rng)
        });
        let mut replay = hand(seed);
        for m in state.history() {
            if replay.current_player() == Some(1) && replay.street() != Street::Preflop {
                let path = oppmodel::situation_of(&replay, Format::SixMax).path(Format::SixMax);
                let e = model.evidence(&path);
                let own = now(&model.dense[path.dense[4] as usize]);
                let player = now(&model.dense[path.dense[0] as usize]);
                assert!(e.n_eff >= own - 1e-6 && e.n_eff <= player + 1e-3, "{e:?}: own {own}, player {player}");
                classes += 1;
                if own < cfg.n_eff_min && e.n_eff >= cfg.n_eff_min && cfg.materiality(&e) > 0.0 {
                    sparse_material += 1;
                }
            }
            replay.apply(m.action).unwrap();
        }
    }
    println!("station decisions after the flop {classes}, sparse and material {sparse_material}, j's nodes restricted {restricted}");
    assert!(classes > 0 && sparse_material > 0 && restricted > 0);
}

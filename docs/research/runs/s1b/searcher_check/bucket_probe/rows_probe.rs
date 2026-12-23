#![allow(unused_imports, dead_code)]
use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{run_match, MatchConfig};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{InfoKey, Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::PublicState;
use nlhe::{Action, Config, Deal as Cards, State};
use search::cards::{combo_cards, NUM_COMBOS};
use search::multi::{
    choose, DepthRule, LaterHands, MultiFix, MultiGame, MultiSettings, MultiSolve, MultiSpot,
    RootKeys, Rollout, StrategyRollout,
};
use search::seat6::{Named, PREFIX};
use search::play::strategy_agent;
use search::six::{
    Limit, LimitCounts, Mark3Hands, Mark3Rollouts, MultiSix, Multiway, Search6, SixSettings,
};
use search::table::{ranges_at, ActionModel, TableRanges};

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
const STACK_BB: u32 = 20;
const STACK: u32 = STACK_BB * 100;

/// Mark 3 here: a table blueprint of four at 20 big blinds, 1,000 iterations on one thread
/// (the same in debug and release builds, so the hashes below hold in both).
fn blueprint() -> Arc<TableBlueprint<Category>> {
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(1_000);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

/// Four at the table, 20 big blinds each, the button in seat 2, dealt from `seed`.
fn hand(seed: u64) -> State {
    let config = Config::new(&[STACK; PLAYERS], 50, 100, 0, 2).unwrap();
    State::new(&config, Cards::from_seed(seed, PLAYERS, 2)).unwrap()
}

/// A flop of three: seat 1 limps, the button folds, the small blind completes and the big
/// blind checks. Seat 3 (the small blind) acts first on the flop, then 0, then 1.
fn flop_of_three(seed: u64) -> State {
    let mut s = hand(seed);
    for a in [Action::Call, Action::Fold, Action::Call, Action::Check] {
        s.apply(a).unwrap();
    }
    assert_eq!(s.street(), Street::Flop);
    s
}

fn mark_3<'a>(bp: &'a TableBlueprint<Category>) -> impl Fn(Street, usize) -> &'a dyn ActionModel {
    move |_: Street, _: usize| -> &'a dyn ActionModel { bp }
}

fn rollout(bp: &Arc<TableBlueprint<Category>>) -> Arc<dyn Rollout> {
    Arc::new(StrategyRollout::new(Arc::new(Mark3Rollouts(Arc::clone(
        bp,
    )))))
}

fn refs(r: &TableRanges) -> Vec<Option<&[f64]>> {
    (0..r.players()).map(|s| Some(r.seat(s))).collect()
}



use abstraction::{Abstraction};

/// The hands of the root's round by the real bucket tables (as `mkeys=bucket` pools them on Mark 3's k200 and
/// the lab's k10); later rounds by the same tables on their own board.
struct Real(Arc<Abstraction>);
impl LaterHands for Real { fn hand_id(&self, h: [Card; 2], board: &[Card]) -> u32 { self.0.bucket(&h, board) as u32 } }

fn turn_of_three(seed: u64) -> State {
    let mut s = flop_of_three(seed);
    for _ in 0..3 { s.apply(Action::Check).unwrap(); }
    assert_eq!(s.street(), Street::Turn);
    s
}

fn run(bp: &Arc<TableBlueprint<Category>>, s: &State, iters: u64, abs: &Arc<Abstraction>, bucket: bool) -> MultiSolve<Real> {
    let street = s.street();
    let public = PublicState::new(s);
    let ranges = ranges_at(&public, street, mark_3(bp)).ranges;
    let depth = DepthRule::for_round(street, 3);
    let choice = choose(s, &[], depth);
    let spot = MultiSpot { start: s, board: s.board(), ranges: refs(&ranges), extras: &[], depth, rollout: Some(rollout(bp)), frozen: &[] };
    let set = MultiSettings { iterations: iters, seed: 5, threads: 1, ..MultiSettings::default() };
    let r = ranges.seat(3);
    let h = (0..NUM_COMBOS).filter(|&c| { let x = combo_cards(c); !s.board().contains(&x[0]) && !s.board().contains(&x[1]) })
        .max_by(|&a, &b| r[a].total_cmp(&r[b])).unwrap();
    let fix = MultiFix { focus: Some((3, h)), keys: if bucket { RootKeys::Bucket } else { RootKeys::Exact }, count: true };
    MultiSolve::solve_with(&spot, &choice.rung.menus, Real(Arc::clone(abs)), &set, &fix).unwrap()
}

fn probe(name: &str, abs: &Arc<Abstraction>, bucket: bool, turn: bool, mult: u64) {
    let bp = blueprint();
    for deal in 11..=18u64 {
        let s0 = if turn { turn_of_three(deal) } else { flop_of_three(deal) };
        let s = run(&bp, &s0, mult * if turn { 33_984 } else { 6_976 }, abs, bucket);
        let tree = s.tree();
        let street = s0.street();
        // Every opponent decision of the root's round reached after at most two actions, by live combo weighted alike.
        let (mut ups, mut first) = (vec![], vec![]);
        for n in 0..tree.len() as u32 {
            let x = tree.node(n);
            if x.kind != search::multi::Kind::Decision || x.street != street || x.seat == 3 || tree.path(n).len() > 2 { continue; }
            let r = s.game().ranges().iter().find(|r| r.seat == x.seat as usize).unwrap();
            for &c in r.combos.iter() {
                let u = s.updates(n, c as usize).map_or(0, |u| u[0]);
                ups.push(u);
                if tree.path(n).len() == 1 { first.push(u); }
            }
        }
        ups.sort(); first.sort();
        let st = |v: &Vec<_>| (v[v.len() / 2], 100.0 * v.iter().filter(|&&u| u < 10).count() as f64 / v.len() as f64);
        let mut b: Vec<u32> = (0..NUM_COMBOS).filter(|&c| { let x = combo_cards(c); !s0.board().contains(&x[0]) && !s0.board().contains(&x[1]) })
            .map(|c| abs.bucket(&combo_cards(c), s0.board()) as u32).collect();
        let live = b.len(); b.sort(); b.dedup();
        println!("{} {name:5} deal {deal} x{mult} | {} buckets in {live} hands | up to 2 actions in: median {}, {:.0}% under 10 | after 1: median {}, {:.0}% under 10",
            if turn { "turn" } else { "flop" }, b.len(), st(&ups).0, st(&ups).1, st(&first).0, st(&first).1);
    }
}

fn tables(d: &str) -> Arc<Abstraction> { Arc::new(Abstraction::load(d.as_ref()).unwrap()) }
#[test] fn k10_flop() { probe("k10", &tables("/root/sc/k10"), true, false, 1) }
#[test] fn k10_turn() { probe("k10", &tables("/root/sc/k10"), true, true, 1) }
#[test] fn k200_flop() { probe("k200", &tables("/root/sc/k200real"), true, false, 1) }
#[test] fn k200_turn() { probe("k200", &tables("/root/sc/k200real"), true, true, 1) }
#[test] fn exact_flop() { probe("exact", &tables("/root/sc/k10"), false, false, 1) }

// --- the second count: Mark 3's own menu (six-lean), six players at 100 big blinds ---

type Lab = Arc<TableBlueprint<Arc<blueprint::Buckets>>>;

/// The free check's lab file (k10, 64M iterations): the ranges, the menu and the continuations.
fn lab() -> Lab {
    Arc::new(TableBlueprint::load("/root/sc/runs/lab/strategy-64000000.bps".as_ref(), None).unwrap())
}

/// The cutoff opens to 2.5 big blinds, the button and the big blind call. The big blind acts first after the
/// flop and is the searcher, as in the first count.
fn raised_pot(seed: u64, turn: bool) -> State {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let mut s = State::new(&config, Cards::from_seed(seed, 6, 2)).unwrap();
    for a in [Action::Fold, Action::Fold, Action::RaiseTo(250), Action::Call, Action::Fold, Action::Call] {
        s.apply(a).unwrap();
    }
    assert_eq!(s.street(), Street::Flop);
    if turn {
        for _ in 0..3 { s.apply(Action::Check).unwrap(); }
        assert_eq!(s.street(), Street::Turn);
    }
    s
}

fn probe_lean(name: &str, abs: &Arc<Abstraction>, bucket: bool, turn: bool) {
    let bp = lab();
    const ME: usize = 2;
    for deal in 11..=18u64 {
        let s0 = raised_pot(deal, turn);
        let street = s0.street();
        let public = PublicState::new(&s0);
        let ranges = ranges_at(&public, street, |_: Street, _: usize| -> &dyn ActionModel { &*bp }).ranges;
        let depth = DepthRule::for_round(street, 3);
        let choice = choose(&s0, &[], depth);
        let roll: Arc<dyn Rollout> = Arc::new(StrategyRollout::new(Arc::new(Mark3Rollouts(Arc::clone(&bp)))));
        let spot = MultiSpot { start: &s0, board: s0.board(), ranges: refs(&ranges), extras: &[], depth, rollout: Some(roll), frozen: &[] };
        let set = MultiSettings { iterations: if turn { 33_984 } else { 6_976 }, seed: 5, threads: 1, ..MultiSettings::default() };
        let r = ranges.seat(ME);
        let h = (0..NUM_COMBOS).filter(|&c| { let x = combo_cards(c); !s0.board().contains(&x[0]) && !s0.board().contains(&x[1]) })
            .max_by(|&a, &b| r[a].total_cmp(&r[b])).unwrap();
        let fix = MultiFix { focus: Some((ME, h)), keys: if bucket { RootKeys::Bucket } else { RootKeys::Exact }, count: true };
        let s = MultiSolve::solve_with(&spot, &choice.rung.menus, Real(Arc::clone(abs)), &set, &fix).unwrap();
        let tree = s.tree();
        let (mut ups, mut nodes) = (vec![], 0);
        for n in 0..tree.len() as u32 {
            let x = tree.node(n);
            if x.kind != search::multi::Kind::Decision || x.street != street || x.seat as usize == ME || tree.path(n).len() > 2 { continue; }
            nodes += 1;
            let r = s.game().ranges().iter().find(|r| r.seat == x.seat as usize).unwrap();
            for &c in r.combos.iter() { ups.push(s.updates(n, c as usize).map_or(0, |u| u[0])); }
        }
        ups.sort();
        println!("lean {} {name:5} deal {deal} | {} tree nodes, {nodes} opponent decisions | up to 2 actions in: {} rows, {} with 10 or more, median {}, {:.0}% under 10",
            if turn { "turn" } else { "flop" }, tree.len(), ups.len(), ups.iter().filter(|&&u| u >= 10).count(), ups[ups.len() / 2],
            100.0 * ups.iter().filter(|&&u| u < 10).count() as f64 / ups.len() as f64);
    }
}

#[test] fn lean_k200_flop() { probe_lean("k200", &tables("/root/sc/k200real"), true, false) }
#[test] fn lean_k200_turn() { probe_lean("k200", &tables("/root/sc/k200real"), true, true) }
#[test] fn lean_k10_flop() { probe_lean("k10", &tables("/root/sc/k10"), true, false) }
#[test] fn lean_k10_turn() { probe_lean("k10", &tables("/root/sc/k10"), true, true) }
#[test] fn lean_exact_flop() { probe_lean("exact", &tables("/root/sc/k10"), false, false) }

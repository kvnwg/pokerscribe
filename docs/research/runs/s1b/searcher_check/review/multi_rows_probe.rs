//! The review's probe (../REVIEW.md, finding 4): how often the opponents' rows learn in S_fix's
//! flop solve, by how many buckets pool them.
//!
//! The set-up (menus, the small table blueprint of four at 20 big blinds, the flop of three) is
//! copied from `engine/crates/search/tests/multi_focus.rs`. The root's hands are put in K classes of
//! equal size by made-hand strength, standing in for K buckets; 6,976 iterations, `mfocus=on`, one
//! thread. Not part of the engine's tests: to run it, copy this file into `engine/crates/search/tests/`
//! of a scratch copy of the engine, then
//! `cargo test --release -p search --test multi_rows_probe -- --nocapture --test-threads 4`
//! (about a minute after the build). Output: `multi_rows_probe.txt`.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{run_match, MatchConfig};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{InfoKey, Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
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


/// The root round's hands in K classes of equal size by made-hand strength (then combo number);
/// later boards by strength modulo nothing: the same K classes of the eval value.
struct K { k: u32, ids: Vec<u32>, root: usize }
fn value(h:[Card;2], board:&[Card])->u32{
    let cards: Vec<eval::Card> = h.iter().chain(board).map(|&c| eval::Card::from_index(c).unwrap()).collect();
    let r = eval::eval(&cards); // ordered
    unsafe { std::mem::transmute_copy::<_, u16>(&r) as u32 }
}
impl K { fn new(k:u32, board:&[Card])->K{
    let mask: u64 = board.iter().fold(0,|m,&c| m|1u64<<c);
    let mut v: Vec<(u32,usize)> = (0..NUM_COMBOS).filter(|&c|{let h=combo_cards(c); mask&((1u64<<h[0])|(1u64<<h[1]))==0})
        .map(|c|(value(combo_cards(c),board),c)).collect();
    v.sort();
    let n=v.len(); let mut ids=vec![0;NUM_COMBOS];
    for (i,&(_,c)) in v.iter().enumerate(){ ids[c]=(i*k as usize/n) as u32; }
    K{k,ids,root:board.len()} } }
impl LaterHands for K { fn hand_id(&self,h:[Card;2],board:&[Card])->u32{
    if board.len()==self.root { self.ids[search::cards::combo_index(h[0],h[1])] } else { value(h,board)*self.k/8192 } } }

fn run(bp:&Arc<TableBlueprint<Category>>, iters:u64, seed:u64, k:Option<u32>, deal:u64)->MultiSolve<K>{
    let s=flop_of_three(deal); let public=PublicState::new(&s);
    let ranges=ranges_at(&public,Street::Flop,mark_3(bp)).ranges;
    let depth=DepthRule::for_round(Street::Flop,3); let choice=choose(&s,&[],depth);
    let spot=MultiSpot{start:&s,board:s.board(),ranges:refs(&ranges),extras:&[],depth,rollout:Some(rollout(bp)),frozen:&[]};
    let set=MultiSettings{iterations:iters,seed,threads:1,..MultiSettings::default()};
    let r=ranges.seat(3); let h=(0..NUM_COMBOS).filter(|&c|{let x=combo_cards(c); !s.board().contains(&x[0])&&!s.board().contains(&x[1])}).max_by(|&a,&b|r[a].total_cmp(&r[b])).unwrap();
    let fix=MultiFix{focus:Some((3,h)),keys:if k.is_some(){RootKeys::Bucket}else{RootKeys::Exact},count:true};
    MultiSolve::solve_with(&spot,&choice.rung.menus,K::new(k.unwrap_or(1),s.board()),&set,&fix).unwrap()
}
/// Opponents' rows at their first decision of the flop (after checks or one bet): how often they
/// learned, and how far their average strategy is from a solve of 16 times the iterations.
fn probe(deal: u64) {
    let bp = blueprint();
    let long = run(&bp, 6976 * 16, 99, None, deal);
    for (name, k) in [("exact", None), ("k200", Some(200)), ("k10", Some(10))] {
        let s = run(&bp, 6976, 5, k, deal);
        let tree = s.tree();
        let street = tree.state(0).street();
        let (mut ups, mut tv, mut w, mut big, mut big_long) = (vec![], 0.0, 0.0, 0.0, 0.0);
        for n in 0..tree.len() as u32 {
            let x = tree.node(n);
            if x.kind != search::multi::Kind::Decision || x.street != street || x.seat == 3
                || tree.path(n).len() > 2 { continue; }
            let m = tree.num_actions(n);
            let acts: Vec<Action> = tree.actions(n).collect();
            let r = s.game().ranges().iter().find(|r| r.seat == x.seat as usize).unwrap();
            for (&c, &q) in r.combos.iter().zip(&r.weights) {
                let c = c as usize;
                ups.push(s.updates(n, c).map_or(0, |u| u[0]));
                let (mut a, mut b) = (vec![0.0; m], vec![0.0; m]);
                s.average(n, c, &mut a);
                long.average(n, c, &mut b);
                tv += q * 0.5 * a.iter().zip(&b).map(|(x, y)| (x - y).abs()).sum::<f64>();
                w += q;
                if let Some(i) = acts.iter().rposition(|z| matches!(z, Action::RaiseTo(_))) {
                    big += q * a[i];
                    big_long += q * b[i];
                }
            }
        }
        ups.sort();
        let under = ups.iter().filter(|&&u| u < 10).count() as f64 / ups.len() as f64;
        let (_, h) = s.focus().unwrap();
        println!("deal {deal} {name:5} | opponents' rows: median {} updates, {:.0}% under 10, largest raise {:.3} (long {:.3}), distance {:.3} | own row: {} updates",
            ups[ups.len() / 2], 100.0 * under, big / w, big_long / w, tv / w, s.updates(0, h).map_or(0, |u| u[0]));
    }
}
#[test] fn deal_11() { probe(11) }
#[test] fn deal_12() { probe(12) }
#[test] fn deal_13() { probe(13) }
#[test] fn deal_14() { probe(14) }

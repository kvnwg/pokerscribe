//! `exam::doubt`: what more or less doubt is worth on the turn and the river, against counts made in another way.

mod strangers;

use std::sync::Arc;

use exam::doubt::{left, Job, Part, Shared, Strays, Turned};
use exam::truth::{self, Five};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, EvalRanker, State, Street};
use search::over::{Named, Over};
use search::quality::rest::{Asked, Moves};
use search::real::{config, rebuild_seen};
use search::six::Limit;
use strangers::{menus, Cards};

fn searcher(options: &str) -> Arc<Over<dyn Strategy + Send + Sync>> {
    let named = Named::parse(&format!("{options}@x")).unwrap();
    let base: Shared = Arc::new(Cards { turned: false });
    let over = Over::new(base, menus(), named.settings, Limit::default(), named.turn).unwrap();
    Arc::new(over.guessing(named.guess).unwrap().staying(named.near))
}

const RIVER: &str = "streets=river&iters=100/200&blind=0.2&known=0.01";
const BOTH: &str = "streets=turn+river&iters=40/60&blind=0.2&known=0.01";
/// Far from solved, but quick, and the same for everybody.
const QUICK: &str = "streets=turn+river&iters=4/10&blind=0.2&known=0.01";

fn job(options: &str, shares: &[[f64; 2]], turned: bool, draws: usize) -> Job {
    Job { over: searcher(options), shares: shares.to_vec(), five: Arc::new(Cards { turned }), seed: 1_316_660, hands: 20, rivers: 4, draws, rare: 0.002 }
}

/// A turn of two with 100 big blinds, `first` the seat to act first on it.
fn turn() -> State {
    let mut s = State::from_seed(&Config::new(&[2_000; 6], 50, 100, 0, 0).unwrap(), 77);
    for a in [Action::Fold, Action::Fold, Action::Fold, Action::Fold, Action::Call] {
        s.apply(a).unwrap();
    }
    while s.street() != Street::Turn {
        s.apply(Action::Check).unwrap();
    }
    s
}

/// What `me` wins from here on with these hands and this river card, move by move: `way` on the turn, the file on the river.
fn count(state: &State, me: usize, way: &dyn Strategy, file: &dyn Strategy, them: &dyn Strategy) -> f64 {
    let Some(seat) = state.current_player() else { return state.payouts(&EvalRanker).unwrap()[me] as f64 };
    let who = match (seat == me, state.street()) {
        (true, Street::Turn) => way,
        (true, _) => file,
        _ => them,
    };
    let mut probs = ActionProbs::new();
    who.action_probs(&PublicState::new(state), state.hole_cards(seat), &mut probs);
    let worth = |&(a, p): &(Action, f64)| {
        let mut next = state.clone();
        next.apply(a).unwrap();
        p * count(&next, me, way, file, them)
    };
    probs.as_slice().iter().filter(|x| x.1 > 0.0).map(worth).sum()
}

#[test]
fn a_turn_is_worth_what_a_count_of_every_card_says() {
    let start = turn();
    let (file, way, them) = (Cards { turned: false }, Cards { turned: true }, Strays::new(Arc::new(Cards { turned: true }), 0.3));
    let list = left(start.board());
    let every: Vec<Card> = (0..52).filter(|c| !start.board().contains(c)).collect();
    // The other player holds one of four hands, not all as often.
    let mut theirs = vec![0.0; list.len()];
    [(3, 1.0), (200, 0.5), (640, 2.0), (1100, 0.25)].iter().for_each(|&(h, w)| theirs[h] = w);
    for me in (0..6).filter(|&s| !start.is_folded(s)) {
        let him = (0..6).find(|&s| s != me && !start.is_folded(s)).unwrap();
        let ways: [&dyn Moves; 2] = [&Asked(&file), &Asked(&way)];
        let work = |cards: &[Card]| Turned { list: &list, me, ways: &ways, them: &Asked(&them), cards, rare: 0.0 }.work(&start, &vec![1.0; list.len()], &theirs).unwrap();
        let (all, rare) = work(&every);
        assert_eq!(rare, 0.0);
        for h in [0, 57, 201, 777, 1127] {
            let mut sums = [0.0; 2];
            for (o, &w) in theirs.iter().enumerate().filter(|x| *x.1 > 0.0) {
                let free: Vec<Card> = every.iter().copied().filter(|c| !list[h].contains(c) && !list[o].contains(c)).collect();
                if list[h].iter().any(|c| list[o].contains(c)) {
                    continue;
                }
                assert_eq!(free.len(), 44);
                for &card in &free {
                    let mut known = vec![None; 6];
                    (known[me], known[him]) = (Some(list[h]), Some(list[o]));
                    let public = PublicState::new(&start);
                    // The board of a real hand is dealt from the start, so the river card is told to it.
                    let state = rebuild_seen(&config(&public), start.history(), &[start.board(), &[card]].concat(), &known);
                    for (sum, turn) in sums.iter_mut().zip([&file as &dyn Strategy, &way]) {
                        *sum += w / 44.0 * count(&state, me, turn, &file, &them);
                    }
                }
            }
            for (way, sum) in sums.iter().enumerate() {
                assert!((all[way][h] - sum).abs() < 1e-6, "seat {me} hand {h} way {way}: {} and {sum}", all[way][h]);
            }
        }
        // A few river cards stand for all: over many choices of them the mean is the same.
        let (mut mean, groups) = (vec![0.0; list.len()], 16);
        for g in 0..groups {
            let some: Vec<Card> = every.iter().copied().skip(g).step_by(groups).collect();
            assert_eq!(some.len(), 3);
            let (part, _) = work(&some);
            mean.iter_mut().zip(&part[1]).for_each(|(m, v)| *m += v / groups as f64);
        }
        let off = mean.iter().zip(&all[1]).map(|(m, v)| m - v).sum::<f64>() / list.len() as f64;
        let size = all[1].iter().map(|v| v.abs()).sum::<f64>() / list.len() as f64;
        assert!(off.abs() < 0.02 * size, "{off} beside {size}");
    }
}

#[test]
fn a_search_of_the_river_alone_wins_what_the_truth_program_says() {
    let shares = [[0.2, 0.2], [0.2, 0.35], [0.2, 0.05]];
    let ours = job(RIVER, &shares, true, 1);
    let over = searcher(RIVER);
    let others = ["0.35", "0.05"].map(|b| over.other(&Named::parse(&format!("streets=river&iters=100/200&known=0.01&blind={b}@")).unwrap()).unwrap()).into();
    let five = Five::Strong(Arc::new(Cards { turned: true }));
    let truth = truth::Job { over, others, told: Vec::new(), reads: Vec::new(), library: Vec::new(), solver: None, five, players: 0, seed: ours.seed, hands: ours.hands, draws: 1, rare: ours.rare, attack: false, sizes: false };
    let mut seen = 0;
    for n in 0..4 {
        let (a, b) = (ours.row(n).unwrap(), truth.row(n).unwrap());
        assert!(a.turns.is_empty());
        assert_eq!(a.rivers.iter().map(|r| r.deal).collect::<Vec<_>>(), b.rivers.iter().map(|r| r.deal).collect::<Vec<_>>());
        for (x, y) in a.rivers.iter().zip(&b.rivers) {
            let v = &y.worked.values;
            for (gain, way) in x.gains.iter().zip([1, 3, 4]) {
                assert!((gain - (v[way] - v[0])).abs() < 1e-6, "{gain} and {}", v[way] - v[0]);
            }
            assert_eq!((x.share, x.pot), (1.0, y.pot));
            seen += 1;
        }
    }
    assert!(seen >= 5, "{seen}");
}

fn parts(job: &Job, numbers: u64) -> (Vec<Part>, Vec<Part>) {
    let rows: Vec<_> = (0..numbers).map(|n| job.row(n).unwrap()).collect();
    (rows.iter().flat_map(|r| r.turns.clone()).collect(), rows.iter().flat_map(|r| r.rivers.clone()).collect())
}

#[test]
fn searchers_that_differ_nowhere_win_the_same_and_those_that_differ_on_the_river_share_the_turn() {
    let (turns, rivers) = parts(&job(QUICK, &[[0.2, 0.2], [0.2, 0.5], [0.4, 0.5], [0.4, 0.2]], true, 2), 2);
    assert!(turns.len() >= 3 && rivers.len() >= 3, "{} {}", turns.len(), rivers.len());
    assert!(turns.iter().all(|t| t.gains[0] == t.gains[1] && t.gains[2] == t.gains[3] && t.bits[0] == t.bits[1] && t.share == 1.0));
    assert!(turns.iter().any(|t| t.gains[0] != t.gains[2]) && turns.iter().all(|t| t.bits[0] != t.bits[2]));
    assert!(rivers.iter().all(|r| r.bits[0] != r.bits[1] && (r.share == 0.5 || r.share == 1.0)));
    // Two that are the same, whether one leans on the other's turn or not.
    let (a, b) = (parts(&job(QUICK, &[[0.2, 0.2], [0.2, 0.2]], true, 2), 2), parts(&job(QUICK, &[[0.2, 0.2]], true, 2), 2));
    assert!(a.0.iter().chain(&a.1).all(|p| p.gains[0] == p.gains[1]));
    let first = |x: &[Part]| x.iter().map(|p| (p.deal, p.gains[0])).collect::<Vec<_>>();
    assert_eq!((first(&a.0), first(&a.1)), (first(&b.0), first(&b.1)));
}

#[test]
fn a_searcher_that_leans_on_another_plays_as_it_would_alone() {
    let over = searcher(BOTH);
    let start = turn();
    let mut bet = start.clone();
    bet.apply(Action::RaiseTo(130)).unwrap();
    let mut river = start.clone();
    while river.street() != Street::River {
        river.apply(Action::Check).unwrap();
    }
    let (alone, leans) = (over.beside(None), over.beside(None).after(Street::Turn, Arc::new(over.beside(None))));
    for state in [&start, &bet, &river] {
        let list = left(state.board());
        let ask = |o: &Over<dyn Strategy + Send + Sync>| o.moves(&PublicState::new(state), &list, &vec![1.0; list.len()]);
        assert_eq!(ask(&alone), ask(&leans));
    }
    assert!(leans.counts().solves < alone.counts().solves);
}

#[test]
fn a_share_for_the_river_is_the_same_as_that_share_all_along_where_only_the_river_is_searched() {
    let (late, all) = (searcher("streets=river&iters=100/200&blind=0.2&blind-river=0.35"), searcher("streets=river&iters=100/200&blind=0.35"));
    let mut river = turn();
    river.apply(Action::RaiseTo(130)).unwrap();
    river.apply(Action::Call).unwrap();
    let (public, me) = (PublicState::new(&river), river.current_player().unwrap());
    let other = (0..6).find(|&s| s != me && !river.is_folded(s)).unwrap();
    assert_eq!(late.guess_at(&public, Street::River, me).seat(other), all.guess_at(&public, Street::River, me).seat(other));
    let list = left(river.board());
    assert_eq!(late.moves(&public, &list, &vec![1.0; list.len()]), all.moves(&public, &list, &vec![1.0; list.len()]));
    // On the turn it is the usual share.
    let (late, usual, more) = (searcher("streets=turn+river&blind=0.2&blind-river=0.35"), searcher(BOTH), searcher("streets=turn+river&blind=0.2&blind-turn=0.25"));
    let seat = |o: &Over<dyn Strategy + Send + Sync>| o.guess_at(&public, Street::Turn, me).seat(other).to_vec();
    assert_eq!(seat(&late), seat(&usual));
    assert_ne!(seat(&late), seat(&more));
}

#[test]
fn a_player_who_strays_plays_its_file_and_now_and_then_any_other_hand() {
    let file = Cards { turned: false };
    let strays = Strays::new(Arc::new(file), 0.25);
    let state = turn();
    let public = PublicState::new(&state);
    let list = left(state.board());
    let of = |s: &dyn Strategy, hand: [Card; 2]| {
        let mut p = ActionProbs::new();
        s.action_probs(&public, hand, &mut p);
        p.prob(Action::Check)
    };
    let mean = list.iter().map(|&h| of(&file, h)).sum::<f64>() / list.len() as f64;
    let mut all = vec![0.0; list.len()];
    strays.action_prob_for_range(&public, Action::Check, &list, &mut all);
    for (&hand, told) in list.iter().zip(all) {
        let p = of(&strays, hand);
        assert!((p - 0.75 * of(&file, hand) - 0.25 * mean).abs() < 1e-9 && (p - told).abs() < 1e-9);
    }
}

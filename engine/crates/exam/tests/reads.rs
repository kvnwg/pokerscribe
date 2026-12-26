//! `exam::reads`: only some of the others' moves read truly.

mod strangers;

use std::sync::Arc;

use exam::reads::{alike, bits, foretold, weights, By, Moves, Reader, Reads, Searcher, LEAST, NAMES};
use exam::truth::{whole, Five, Job, River, HERO};
use exam::Kind;
use lbr::{combo_cards, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Street};
use search::over::{Named, Over};
use search::six::Limit;
use strangers::{menus, over, Cards};

fn job(blind: &str, five: Five, library: Vec<Searcher>, reads: &[&str]) -> Job {
    let reads = reads.iter().map(|r| Reads::parse(r, library.len()).unwrap()).collect();
    Job { over: over(blind), others: Vec::new(), told: Vec::new(), reads, library, solver: None, five, players: 1_316_660, seed: 1_316_660, hands: 20, draws: 8, rare: 0.002, attack: false, sizes: false }
}

fn rivers(blind: &str, five: Five, numbers: u64, reads: &[&str]) -> Vec<River> {
    let job = job(blind, five, Vec::new(), reads);
    (0..numbers).flat_map(|n| job.row(n).unwrap().rivers).collect()
}

/// A file of the library.
fn reader(file: Arc<dyn Strategy + Send + Sync>) -> Searcher {
    let named = Named::parse("streets=river@x").unwrap();
    Over::new(file, menus(), named.settings, Limit::default(), false).unwrap()
}

fn stranger() -> Five {
    Five::Strong(Arc::new(Cards { turned: true }))
}

#[test]
fn a_reading_is_told_by_its_name() {
    let r = Reads::parse("truth=flop+odd&blind=0", 0).unwrap();
    assert_eq!(r, Reads { part: Some((By::Truth, vec![1, 6], By::Ours)), blind: Some(0.0), ..Reads::today() });
    let r = Reads::parse("by=ours+solve+2&learn=0.5&power=0.7&doubt=0.1", 2).unwrap();
    assert_eq!(r, Reads { by: vec![By::Ours, By::Solve, By::Library(1)], learn: Some(0.5), power: 0.7, doubt: [[0.1; 3]; 3], ..Reads::today() });
    let r = Reads::parse("by=ours&doubt=0.1/0.6+0.2+0.5/0.4", 0).unwrap();
    assert_eq!(r.doubt, [[0.1; 3], [0.6, 0.2, 0.5], [0.4; 3]]);
    for bad in ["", "flop", "truth=river", "truth=flop&ours=turn", "blind=0.2", "truth=all&blind=1", "by=3", "by=0", "by=ours&truth=all", "by=ours&doubt=1", "by=ours&doubt=0.1/0.2", "by=ours&doubt=0.1+0.2", "by=ours&no=1", "by=ours&any=hand"] {
        assert!(Reads::parse(bad, 2).is_err(), "{bad}");
    }
}

#[test]
fn all_by_our_file_is_the_guess_and_all_by_the_player_is_the_truth() {
    let all = ["ours=all", "truth=all&blind=0", "ours=all&blind=0", "truth=all", "truth=pre+flop+turn", "ours=pre+flop+turn", "truth=check+call+raise+odd"];
    let none = rivers("", stranger(), 5, &all);
    let some = rivers("&blind=0.2", stranger(), 5, &all);
    assert!(none.len() >= 5 && none.len() == some.len(), "{}", none.len());
    for r in none.iter().chain(&some) {
        let v = &r.worked.values;
        assert_eq!(v.len(), 3 + all.len());
        assert_eq!(v[3], v[1], "today's search, digit for digit");
        assert_eq!((v[7], v[8], v[9]), (v[6], v[3], v[6]), "every move has a street and a kind");
        assert!(r.bits[0] == r.bits[1] && r.bits[2].abs() < 0.01 && r.bits[0] > r.bits[4], "{:?}", r.bits);
    }
    for (a, b) in none.iter().zip(&some) {
        let (a, b) = (&a.worked.values, &b.worked.values);
        assert_eq!(a[4], a[2], "the truth");
        assert_eq!(a[5], a[3], "it has no blind share to leave out");
        // A solve with a blind share in its settings takes the other's hands whole, so that the hands of nearly no weight are cut
        // before it: then it is the solve without one.
        assert!((b[4] - a[4]).abs() < 1e-6 && (b[5] - a[3]).abs() < 1e-6, "{a:?} {b:?}");
    }
    assert!(some.iter().any(|r| r.worked.values[5] != r.worked.values[3]), "without the blind share it is another guess");
}

#[test]
fn a_part_of_the_moves_gives_a_part_of_the_truth() {
    let rows = rivers("&blind=0.2", stranger(), 6, &["truth=all", "truth=pre", "ours=pre", "truth=raise", "truth=odd"]);
    let mean = |f: &dyn Fn(&River) -> f64| rows.iter().map(f).sum::<f64>() / rows.len() as f64;
    // Each part comes nearer to the player's hands than today's guess, and none as near as all of it.
    let far: Vec<f64> = (0..5).map(|k| mean(&|r| r.bits[k])).collect();
    assert!(far[1] < far[2] && far[2] < far[0] && far[1] < far[3] && far[3] < far[0], "{far:?}");
    for r in &rows {
        assert!(r.moves.iter().all(|m| m[0] < 3 && (3..NAMES.len()).contains(&m[1])));
        // The stranger's sizes are ours, so no raise is odd, and then nothing changes.
        assert!(r.moves.iter().all(|m| NAMES[m[1]] != "odd"));
        assert_eq!(r.worked.values[7], r.worked.values[1]);
        if r.moves.iter().all(|m| NAMES[m[1]] != "raise") {
            assert_eq!(r.worked.values[6], r.worked.values[1]);
        }
    }
    assert!(rows.iter().any(|r| r.moves.iter().any(|m| NAMES[m[1]] == "raise")));
}

#[test]
fn a_weak_player_is_asked_for_its_moves() {
    let rows = rivers("&blind=0.2", Five::Weak(Kind::ALL[0]), 2, &["ours=all", "truth=all&blind=0"]);
    assert!(!rows.is_empty());
    for r in &rows {
        assert_eq!(r.worked.values[3], r.worked.values[1]);
        assert!((r.worked.values[4] - r.worked.values[2]).abs() < 0.01 * r.pot as f64, "{:?}", r.worked.values);
    }
}

/// Raises half the time with any hand, and never folds: nobody at these tables plays like it.
struct Wild;

impl Strategy for Wild {
    fn action_probs(&self, public: &PublicState<'_>, _: [u8; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let raise = legal.raise.map_or(0.0, |r| {
            out.push(Action::RaiseTo((public.max_bet() + public.pot().max(200) / 2).max(r.min_to).min(r.max_to)), 0.5);
            0.5
        });
        out.push(if legal.check { Action::Check } else { Action::Call }, 1.0 - raise);
    }
}

#[test]
fn a_library_with_the_stranger_in_it_finds_the_truth() {
    let library = || vec![reader(Arc::new(Cards { turned: false })), reader(Arc::new(Cards { turned: true })), reader(Arc::new(Wild))];
    let reads = ["by=2&blind=0", "truth=all&blind=0", "by=1", "by=ours+2&learn=0", "by=ours+2", "by=2+3&learn=1", "by=2", "by=solve"];
    let job = Job { hands: 60, ..job("&blind=0.2", stranger(), library(), &reads) };
    let rows = job.row(0).unwrap().rivers;
    assert!(rows.len() >= 5, "{}", rows.len());
    for r in &rows {
        let (v, b) = (&r.worked.values[3..], &r.bits[1..]);
        assert_eq!((v[0], b[0]), (v[1], b[1]), "the stranger's own file");
        assert_eq!(v[2], r.worked.values[1], "a copy of our file");
        assert!((b[3] - b[4]).abs() < 1e-9, "equal shares: {b:?}");
        assert_eq!(v[7], r.worked.values[1], "nobody solves here");
        assert_eq!(r.streets, 0);
    }
    // It learns who the player is from the hands before: in the end the file that is the player's counts alone.
    let last = &rows[rows.len() - 1];
    assert_eq!(last.sums.len(), 4);
    assert_eq!(last.sums[0], last.sums[1]);
    assert!(last.sums[2] > last.sums[3] + 5.0, "{:?}", last.sums);
    assert!((last.bits[6] - last.bits[7]).abs() < 0.01, "{:?}", last.bits);
}

#[test]
fn power_and_doubt_flatten_a_guess() {
    let reads = ["by=ours&blind=0", "by=ours&power=1&doubt=0&blind=0", "by=ours&power=0.5&blind=0", "by=ours&doubt=0.999999&blind=0", "by=ours&blind=0.999999", "by=ours&doubt=0/0.4/0&blind=0", "by=ours&doubt=0/0.4+0+0/0&blind=0"];
    let job = job("&blind=0.2", stranger(), Vec::new(), &reads);
    let rows = job.row(0).unwrap().rivers;
    assert!(!rows.is_empty());
    for r in &rows {
        assert_eq!(r.bits[1], r.bits[2]);
        assert!(r.bits[3] < r.bits[1], "against a player of the opposite kind any doubt helps: {:?}", r.bits);
        assert!((r.bits[4] - r.bits[5]).abs() < 0.01, "in the end every hand is as likely: {:?}", r.bits);
        // Doubt about the flop alone changes something if the player moved there, and about its checks alone if it checked there.
        let flop = |kind: &str| r.moves.iter().any(|m| NAMES[m[0]] == "flop" && NAMES[m[1]].contains(kind));
        assert_eq!(r.bits[6] != r.bits[1], flop(""), "{:?} {:?}", r.bits, r.moves);
        assert_eq!(r.bits[7] != r.bits[1], flop("check"), "{:?} {:?}", r.bits, r.moves);
    }
}

#[test]
fn a_move_is_foretold_by_all_the_hands_that_may_make_it() {
    let cards = Cards { turned: false };
    let agent = search::play::strategy_agent("x", Arc::new(cards) as Arc<dyn Strategy + Send + Sync>);
    let file: Arc<dyn Strategy + Send + Sync> = Arc::new(cards);
    let (ours, theirs) = (reader(Arc::new(cards)), reader(Arc::new(Wild)));
    let read = [&ours, &theirs].map(|o| |b: &PublicState<'_>, a, h: &[[u8; 2]], out: &mut [f64]| o.read(b, a, h, out));
    let read: Vec<&Reader<'_>> = read.iter().map(|r| r as &Reader<'_>).collect();
    let mut sums = [0.0; 2];
    for deal in 0..40 {
        let (_, end) = whole(&file, &vec![agent.clone(); 5], 1_316_660, deal, false);
        assert!(end.current_player().is_none(), "the hand is played to its end");
        for seat in 1..6 {
            let told = foretold(&end, seat, &file, &read);
            assert_eq!(told.len(), end.history().iter().filter(|m| m.seat as usize == seat).count());
            for (names, logs) in told {
                assert!(names[0] < 3 && names[1] >= 3 && logs.iter().all(|x| (LEAST..=0.0).contains(x)), "{logs:?}");
                sums[0] += logs[0];
                sums[1] += logs[1];
            }
        }
    }
    assert!(sums[0] > sums[1] + 5.0, "their own file foretells them better: {sums:?}");
    assert_eq!(weights(&[-3.0, -3.0], 1.0), [0.5, 0.5]);
    assert_eq!(weights(&[-1000.0, -3.0], 0.0), [0.5, 0.5]);
    assert!(weights(&[-1000.0, -3.0], 1.0)[1] > 0.999);
}

/// The turn solved to the end of the hand, which needs no leaf values.
#[test]
fn a_solve_of_the_street_reads_the_moves_that_were_made() {
    let named = Named::parse("streets=turn+river&iters=60/60&blind=0.2@x").unwrap();
    let file: Arc<dyn Strategy + Send + Sync> = Arc::new(Cards { turned: false });
    let solver = Over::new(Arc::clone(&file), menus(), named.settings, Limit::default(), true).unwrap();
    let agent = search::play::strategy_agent("x", Arc::new(Cards { turned: true }) as Arc<dyn Strategy + Send + Sync>);
    let today = over("&blind=0.2");
    let truth = |b: &PublicState<'_>, a, h: &[[u8; 2]], out: &mut [f64]| Cards { turned: true }.action_prob_for_range(b, a, h, out);
    let mut seen = 0;
    for deal in 0..400 {
        let (Some(start), _) = whole(&file, &vec![agent.clone(); 5], 1_316_661, deal, true) else { continue };
        let left: Vec<usize> = (1..6).filter(|&s| !start.is_folded(s)).collect();
        let [seat] = left[..] else { continue };
        if !start.history().iter().any(|m| m.street == Street::Turn) {
            continue;
        }
        let mut moves = Moves::of(&start, seat, &today, &truth, &[]);
        let solved = moves.solve(&solver, HERO);
        for m in &moves.list {
            let Some(p) = &m.solve else { continue };
            assert_eq!(NAMES[m.names[0]], "turn", "the flop isn't solved here");
            assert_eq!(solved, 1);
            // A chance for each hand, none for a hand with a card on the board, and not our file's.
            assert!(p.iter().all(|x| (0.0..=1.0).contains(x)) && p.iter().any(|&x| x > 0.0));
            let turn = &start.board()[..4];
            assert!((0..p.len()).filter(|&c| combo_cards(c).iter().any(|x| turn.contains(x))).all(|c| p[c] == 0.0));
            assert_ne!(p, &m.ours);
            seen += 1;
        }
        if seen >= 4 {
            return;
        }
    }
    panic!("only {seen} moves on a turn of two");
}

#[test]
fn any_hand_of_like_strength_keeps_the_players_strength() {
    let board = [0u8, 5, 22, 35, 50];
    let blocked = |c: usize| combo_cards(c).iter().any(|x| board.contains(x));
    // A player that holds the higher combos more often.
    let weights: Vec<f64> = (0..1326).map(|c| if blocked(c) { 0.0 } else { (c % 7) as f64 * f64::from(combo_cards(c)[1] / 4) }).collect();
    let any = alike(&weights, &board);
    let sum = |w: &[f64]| w.iter().sum::<f64>();
    assert!((sum(&any) - sum(&weights)).abs() < 1e-6 * sum(&weights), "the whole stays");
    assert!((0..1326).all(|c| (any[c] == 0.0) == blocked(c)), "every hand that is possible may be there");
    // The two halves by strength keep their shares.
    let rank = |c: usize| combo_cards(c).into_iter().chain(board).fold(eval::Hand::new(), |h, x| h.add(eval::Card::from_index(x).unwrap())).eval();
    let mut order: Vec<_> = (0..1326).filter(|&c| !blocked(c)).map(|c| (rank(c), c)).collect();
    order.sort_unstable();
    let low = |w: &[f64]| order[..order.len() / 2].iter().map(|x| w[x.1]).sum::<f64>();
    assert!((low(&any) - low(&weights)).abs() < 1e-6 * sum(&weights));
    // And in a search it is another guess than any hand at all.
    let job = job("&blind=0.2", stranger(), Vec::new(), &["by=ours", "by=ours&any=alike", "by=ours&blind=0", "by=ours&blind=0&any=alike"]);
    let rows = job.row(0).unwrap().rivers;
    assert!(rows.iter().any(|r| r.bits[1] != r.bits[2]) && rows.iter().all(|r| r.bits[3] == r.bits[4]));
}

#[test]
fn bits_count_how_far_a_guess_is_off() {
    assert_eq!(bits(&[1.0, 1.0], &[2.0, 2.0]), 0.0);
    assert!((bits(&[1.0, 0.0], &[1.0, 1.0]) - 1.0).abs() < 1e-12);
    assert!(bits(&[1.0, 1.0], &[1.0, 0.0]) > 8.0);
}

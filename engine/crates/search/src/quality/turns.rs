//! Repair 4's judge (`docs/research/runs/search_next/PLAN.md`): on a turn with three players, is a
//! solve that stops at the river card better than one that goes to the end of the hand?
//!
//! Real turns of three from the table of stations. Every seat's range is cut to a sample of hands,
//! and one small menu is solved for all of them at once, over every river card ([`River::on_turn`]):
//! the reference. Then the searcher solves the same turn, with the same hands and menu, both ways.
//! Only its play on the turn is scored, with the best play after the river card, since both ways solve
//! the river again when it comes.
//!
//! The reference has to be settled itself: its own play from the turn to the end may give up at most
//! [`SETTLED`] of the pot. It has no opinion on the menu, and it is far too slow for a standing check.

use std::time::Instant;

use abstract_game::Bucketer;
use cfr::Rng;
use lbr::{PublicState, NUM_COMBOS};
use nlhe::{Action, State, Street};
use rayon::prelude::*;

use super::hands::{file_action, file_probs, play, table, HERO};
use super::spots::{combo_seed, on_tree, spread};
use super::vector::{Against, River};
use super::Mean;
use crate::cards::{blocked, card_mask, combo_cards, eval_card, mix};
use crate::multi::{ladder, DepthRule, ExactHands, MultiSettings, MultiSolve, MultiSpot, Rung};
use crate::real::{config, rebuild};
use crate::six::{MultiSix, Multiway, Search6};
use crate::table::RoundRoot;

/// The most of the pot the reference's own play may give up for its verdict to count.
pub const SETTLED: f64 = 0.01;

/// The rung of the ladder solved: `0.66, a / a` on the turn, `0.75, a / a` on the river.
const RUNG: &str = "T3";

/// How much work the judge does.
#[derive(Clone, Copy, Debug)]
pub struct Judge {
    pub spots: usize,
    /// Hands drawn from each seat's range.
    pub hands: usize,
    /// The hero's hands scored, each with its own solves.
    pub scored: usize,
    pub passes: u32,
    pub seed: u64,
}

/// One turn, every loss in shares of the pot.
#[derive(Clone, Debug)]
pub struct TurnScore {
    pub deal: u64,
    pub pot: f64,
    /// The reference's own play to the end of the hand.
    pub reference: f64,
    pub file: f64,
    /// The searcher's turn solved to the end of the hand, and cut at the river card.
    pub end: f64,
    pub cut: f64,
    /// Seconds of the reference, and of one solve each way.
    pub seconds: [f64; 3],
}

/// The start of a turn with three players in, the hero one of them and able to act, for each of the
/// first deals that have one.
fn turns<B: Bucketer + Sync + Send>(agent: &Search6<B>, count: usize, seed: u64) -> Vec<(u64, State)> {
    let (file, stations) = (&agent.bp, table("stations"));
    let stream = mix(seed ^ mix(0x7475_726e));
    let mut out = Vec::new();
    for deal in 0..1_000_000 {
        if out.len() == count {
            break;
        }
        let hand = play(file, &stations, stream, deal, &mut |s, u| file_action(file, s, u));
        let Some(state) = hand.start_of(Street::Turn) else { continue };
        let public = PublicState::new(state);
        let root = RoundRoot::of(&public);
        if root.players() == 3 && root.deciders().count() == 3 {
            out.push((deal, state.clone()));
        }
    }
    out
}

/// How strong `combo` is on the four cards of `board` as they lie.
fn strength(board: &[nlhe::Card], combo: usize) -> u32 {
    let [a, b] = combo_cards(combo);
    let hand = board.iter().chain([&a, &b]).fold(eval::Hand::new(), |h, &c| h.add(eval_card(c)));
    hand.eval().value() as u32
}

/// `count` draws from `weights` over the hands `board` leaves, evenly spread over the hands in the
/// order of their strength on it: a hand's weight becomes the number of draws that fell on it.
fn sample(weights: &[f64], board: &[nlhe::Card], count: usize, draw: f64) -> Vec<f64> {
    let mask = card_mask(board);
    let mut open: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask) && weights[c] > 0.0).collect();
    open.sort_by_key(|&c| (strength(board, c), c));
    let total: f64 = open.iter().map(|&c| weights[c]).sum();
    let (mut out, mut run, mut next) = (vec![0.0; NUM_COMBOS], 0.0, 0usize);
    for c in open {
        run += weights[c];
        while next < count && run > (next as f64 + draw) / count as f64 * total {
            out[c] += 1.0;
            next += 1;
        }
    }
    out
}

/// `agent`, whose name must search pots of three, on the judge's turns.
pub fn judge<B: Bucketer + Sync + Send + 'static>(agent: &Search6<B>, j: &Judge) -> Result<Vec<TurnScore>, String> {
    let Multiway::Search(m) = agent.settings.multiway else {
        return Err("a searcher that plays pots of three by itself (multi=average)".into());
    };
    let rung = ladder(Street::Turn).into_iter().find(|r| r.name == RUNG).expect("the ladder's rung");
    let spots = turns(agent, j.spots, j.seed);
    Ok(spots.par_iter().with_max_len(1).filter_map(|(deal, s)| one(agent, &m, &rung, j, *deal, s)).collect())
}

fn one<B: Bucketer + Sync + Send + 'static>(
    agent: &Search6<B>,
    m: &MultiSix,
    rung: &Rung,
    j: &Judge,
    deal: u64,
    state: &State,
) -> Option<TurnScore> {
    let public = PublicState::new(state);
    let board = public.board();
    let start = rebuild(&config(&public), public.history(), board);
    let pot = state.pot() as f64;
    let seed = mix(deal ^ combo_seed(state));
    let mut rng = Rng::new(seed);
    let ranges = agent.start_ranges_for(&public, Street::Turn, HERO, state.hole_cards(HERO));
    let sampled: Vec<Option<Vec<f64>>> = (0..ranges.players())
        .map(|s| (!state.is_folded(s)).then(|| sample(ranges.seat(s), board, j.hands, rng.next_f64())))
        .collect();
    let on = |depth: DepthRule| MultiSpot {
        start: &start,
        board,
        ranges: sampled.iter().map(|r| r.as_deref()).collect(),
        extras: &[],
        depth,
        rollout: None,
        frozen: &[],
    };
    let whole = on(DepthRule::END);
    let empty = MultiSolve::new(&whole, &rung.menus, ExactHands, &MultiSettings::default()).ok()?;
    let tree = empty.tree();
    let t0 = Instant::now();
    let mut turn = River::on_turn(tree, board, empty.game().ranges());
    turn.run(j.passes);
    let (best, own) = (turn.against(HERO), turn.against_own_rivers(HERO));
    let reference_seconds = t0.elapsed().as_secs_f64();
    let dealt: Vec<f64> = (0..best.combos.len()).map(|h| best.dealt(h)).collect();
    let total: f64 = dealt.iter().sum();
    let by_reference = |a: &Against<'_>, h: usize| {
        a.value(h, &mut |n, o| turn.average(n, best.combos[h] as usize, o))
    };
    let reference = (0..dealt.len()).map(|h| dealt[h] * (best.best(h) - by_reference(&own, h))).sum::<f64>() / total / pot;
    let order: Vec<u32> = best.combos.iter().map(|&c| strength(board, c as usize)).collect();
    let hands = spread(&dealt, &order, j.scored, rng.next_f64());
    let file_row = |node: u32, combo: usize, out: &mut [f64]| {
        let actions: Vec<Action> = tree.actions(node).collect();
        on_tree(&file_probs(&agent.bp, tree.state(node), combo_cards(combo)), &actions, out);
    };
    let mean = |value: &mut dyn FnMut(usize, usize) -> f64| {
        let lost = |&h: &usize| best.best(h) - value(h, best.combos[h] as usize);
        hands.iter().map(lost).sum::<f64>() / hands.len() as f64 / pot
    };
    let file = mean(&mut |h, c| best.value(h, &mut |n, o| file_row(n, c, o)));
    let bound = m.bound(Street::Turn, None);
    let searched = |depth: DepthRule| {
        let (spot, mut seconds) = (on(depth), 0.0);
        let lost = mean(&mut |h, c| {
            let t0 = Instant::now();
            let focus = m.focus.then_some((HERO, c));
            let round = agent.solve_multi(m, &spot, rung, focus, mix(seed ^ c as u64), &bound);
            seconds += t0.elapsed().as_secs_f64();
            let round = round.filter(|r| r.run.playable());
            best.value(h, &mut |n, o| {
                // The cut tree has the same turn: its node is found by the actions to it.
                let at = round.as_ref().and_then(|r| r.solve.tree().node_at(&tree.path(n)).map(|at| (r, at)));
                match at {
                    Some((r, at)) if r.met(at, c) => r.row(at, c, true, o),
                    _ => file_row(n, c, o),
                }
            })
        });
        (lost, seconds / hands.len() as f64)
    };
    let (end, end_seconds) = searched(DepthRule::END);
    let (cut, cut_seconds) = searched(DepthRule { next_card: true, ..DepthRule::END });
    let seconds = [reference_seconds, end_seconds, cut_seconds];
    Some(TurnScore { deal, pot, reference, file, end, cut, seconds })
}

/// The judge's page.
pub fn page(name: &str, scores: &[TurnScore]) -> String {
    let of = |f: &dyn Fn(&TurnScore) -> f64| Mean::of(&scores.iter().map(f).collect::<Vec<_>>());
    let percent = |m: Mean| format!("{:.2} ± {:.2}", 100.0 * m.mean, 100.0 * m.se);
    let gain = of(&|s| s.end - s.cut);
    let reference = of(&|s| s.reference);
    let settled = reference.mean <= SETTLED;
    let verdict = match (settled, gain.mean >= 2.0 * gain.se, gain.mean <= -2.0 * gain.se) {
        (false, ..) => "the reference isn't settled, so nothing is decided",
        (_, true, _) => "cutting at the river card is better by 2 errors",
        (_, _, true) => "cutting at the river card is worse by 2 errors",
        _ => "no difference of 2 errors",
    };
    let second = |i: usize| of(&|s| s.seconds[i]).mean;
    format!(
        "# Turns with three players: to the end of the hand, or cut at the river card?\n\n`{name}`\n\n\
         {} turns at the stations table. What the play on the turn gives up, in % of the pot, with the best play after it.\n\n\
         | | % of the pot | Seconds a solve |\n| --- | --- | --- |\n\
         | The file | {} | |\n| Solved to the end | {} | {:.2} |\n| Cut at the river card | {} | {:.2} |\n\
         | Gained by the cut | {} | |\n| The reference's own play, to the end | {} | {:.0} |\n\n{verdict}\n",
        scores.len(),
        percent(of(&|s| s.file)),
        percent(of(&|s| s.end)),
        second(1),
        percent(of(&|s| s.cut)),
        second(2),
        percent(gain),
        percent(reference),
        second(0),
    )
}

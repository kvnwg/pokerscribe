//! What a flop or a turn of ours gives to somebody who knows how we play it (`docs/research/runs/lean_on_several/EQUALS.md`).
//!
//! The river is worked out to its end ([`super::rest`]); here the round's end is where the solve looks no further. So the question is asked inside the searcher's own game of
//! the round, with its own tables for what comes after: the round is solved once as ever, and then once more for each way of playing it, with our moves **held** as that
//! way plays them with every hand. Everything else is free again, his moves and how both go on from the round's end, and he plays his best against all of it. What he wins more than in the
//! first solve is what knowing that way is worth to him **on this round alone**. Nobody has to play like that in the bot: it solves the next round anew, with the hands that it really holds there.
//!
//! The other half is what a way costs where nobody knows anything: what it wins less than our best reply does against somebody who plays the first solve.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::State;

use super::rest::Moves;
use super::spots::on_tree;
use crate::cards::combo_cards;
use crate::over::Over;
use crate::solve::{Extras, Inputs, Score, SolveError, StreetSolve};
use crate::street::{player_of, pot_seats, Kind, StreetTree};

/// What came out of one round ([`open`]), in chips a deal of it.
#[derive(Clone, Debug)]
pub struct Open {
    /// What he wins where we play as the solve of the round says.
    pub level: f64,
    /// What he wins where we play as each of the ways does, and he knows it.
    pub knows: Vec<f64>,
    /// What each of the ways wins less than the best reply against somebody who plays as the solve of the round says.
    pub costs: Vec<f64>,
    /// How often each way makes another move than the solve: the share of our hands' moves that differ, all decisions of ours together that our own play gets to.
    pub other: Vec<f64>,
}

/// [`Open`] of the flop or the turn that `start` begins, for the searcher in seat `me` and one other player. `mine` and `his` are the hands that both hold there, by place in the list of all
/// 1,326. Where a way gets to more rarely than `rare`, it plays as the solve. `over`'s own brakes, leaning and guesses don't count here: only its bets, its tables and its iterations.
pub fn open<S: Strategy + Send + Sync + ?Sized>(over: &Over<S>, start: &State, me: usize, mine: &[f64], his: &[f64], ways: &[&dyn Moves], rare: f64) -> Result<Open, SolveError> {
    let player = player_of(start, me);
    let street = start.street();
    assert_eq!(pot_seats(start)[player], me);
    let menus = over.wider(street, me);
    let inputs = Inputs { start, board: start.board(), weights: if player == 0 { [mine, his] } else { [his, mine] }, extras: Vec::new(), frozen: Vec::new(), searcher: player };
    let best = || Extras { best_response_for: Some((1 - player, his)), ..Extras::default() };
    let free = over.solve(street, &menus, &inputs, best())?;
    let (mut plays, mut other) = (Vec::new(), Vec::new());
    for way in ways {
        let mut rows = free.strategy.clone();
        let reach: Vec<f64> = free.combos[player].iter().map(|&c| mine[c]).collect();
        let mut moved = [0.0; 2];
        fill(&free, player, *way, 0, &reach, rare * reach.iter().sum::<f64>(), &mut rows, &mut moved);
        other.push(moved[0] / moved[1].max(1e-300));
        plays.push(rows);
    }
    let mut knows = Vec::new();
    for rows in &plays {
        let held = |t: &StreetTree, id: usize, _: &[usize]| {
            matches!(&t.nodes[id].kind, Kind::Decision { player: p, .. } if *p == player).then(|| (1.0, rows[id].iter().map(|&x| x as f64).collect()))
        };
        let solve = over.solve(street, &menus, &inputs, Extras { restrict: Some(&held), ..best() })?;
        knows.push(solve.best_response_value.expect("asked for"));
    }
    let scored = over.solve(street, &menus, &inputs, Extras { score: Some(Score { player, plays: &plays }), ..Extras::default() })?.scores.expect("asked for");
    Ok(Open { level: free.best_response_value.expect("asked for"), knows, costs: scored.plays.iter().map(|x| scored.best - x).collect(), other })
}

/// The moves of `way` at our decisions from `id` on, into `rows`; `reach` is how likely our hands get there as it plays. `moved`: how much of them makes another move than the solve, and how much there is.
#[allow(clippy::too_many_arguments)]
fn fill(solve: &StreetSolve, player: usize, way: &dyn Moves, id: usize, reach: &[f64], least: f64, rows: &mut [Vec<f32>], moved: &mut [f64; 2]) {
    let node = &solve.tree.nodes[id];
    let Kind::Decision { player: p, actions, children } = &node.kind else { return };
    if *p != player {
        return children.iter().for_each(|&c| fill(solve, player, way, c, reach, least, rows, moved));
    }
    if reach.iter().sum::<f64>() <= least {
        return;
    }
    let (k, hands) = (actions.len(), solve.combos[player].iter().map(|&c| combo_cards(c)).collect::<Vec<_>>());
    let says = way.moves(&PublicState::new(&node.state), &hands, reach);
    let (mut probs, mut row) = (ActionProbs::new(), vec![0.0; k]);
    for (h, out) in rows[id].chunks_exact_mut(k).enumerate().filter(|(h, _)| reach[*h] > 0.0) {
        probs.clear();
        says.iter().filter(|m| m.1[h] > 0.0).for_each(|m| probs.push(m.0, m.1[h]));
        on_tree(&probs, actions, &mut row);
        moved[0] += reach[h] * out.iter().zip(&row).map(|(&x, &y)| (x as f64 - y).abs()).sum::<f64>() / 2.0;
        moved[1] += reach[h];
        out.iter_mut().zip(&row).for_each(|(x, &y)| *x = y as f32);
    }
    let now = rows[id].clone();
    for (a, &child) in children.iter().enumerate() {
        let on: Vec<f64> = reach.iter().enumerate().map(|(h, x)| x * now[h * k + a] as f64).collect();
        fill(solve, player, way, child, &on, least, rows, moved);
    }
}

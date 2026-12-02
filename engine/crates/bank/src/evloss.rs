//! EV loss at a spot (ROADMAP S0.3): for each hand of the seat to act, the best action's
//! value less the value of what the agent plays, weighted by the hand's chance at the
//! decision. In big blinds and as a share of the pot at the decision.
//!
//! An agent's actions are read onto the reference's: fold, check and call as they are (a
//! fold when checking is free is a check, as the arena plays it); a raise onto the
//! reference's raise nearest in chips. A raise more than [`search::street::tolerance`] away
//! from every reference raise (1% of the pot after calling, at least 2 chips) is counted in
//! [`Loss::mapped`]: its value is the nearest size's, not its own.

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, State};
use search::street::{legalize, tolerance};

use crate::spot::{parse_action, parse_hand, Reference, Spot};

/// An EV loss.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Loss {
    /// Big blinds a deal.
    pub bb: f64,
    /// A share of the pot at the decision.
    pub share: f64,
    /// The chance (over hands and actions) the agent plays a raise the reference doesn't
    /// have within the tolerance, valued at the nearest.
    pub mapped: f64,
}

impl Loss {
    /// Over the spot's tolerance (ROADMAP S0.3).
    pub fn over(&self, reference: &Reference) -> bool {
        self.share > reference.tolerance
    }

    /// Within twice the reference's value drift of the tolerance: a solve on its next stage
    /// could put it on the other side.
    pub fn marginal(&self, reference: &Reference) -> bool {
        (self.share - reference.tolerance).abs() <= 2.0 * reference.value_drift
    }
}

/// The EV loss of `play` (each reference hand's chances over the reference's actions, in
/// the order of `reference.hands`).
pub fn loss(reference: &Reference, play: &[Vec<f64>]) -> f64 {
    assert_eq!(play.len(), reference.hands.len(), "a play for every hand");
    reference
        .hands
        .iter()
        .zip(play)
        .map(|(h, row)| {
            let best = h.q.iter().copied().fold(f64::NEG_INFINITY, f64::max);
            let total: f64 = row.iter().sum();
            let got: f64 = row.iter().zip(&h.q).map(|(p, q)| p * q).sum::<f64>() / total;
            h.p * (best - got)
        })
        .sum()
}

/// The reference's own play's EV loss (big blinds): its distance from the best action at
/// this decision against its own continuation, at most about its NashConv.
pub fn reference_loss(reference: &Reference) -> f64 {
    let play: Vec<Vec<f64>> = reference.hands.iter().map(|h| h.play.clone()).collect();
    loss(reference, &play)
}

/// Where a real action at `at` falls among the reference's `actions`: its index, and
/// whether it was a raise further than the tolerance from the one it is read as.
pub fn read_action(at: &State, actions: &[Action], action: Action) -> Option<(usize, bool)> {
    let action = legalize(at, action);
    if let Some(i) = actions.iter().position(|&a| a == action) {
        return Some((i, false));
    }
    let Action::RaiseTo(x) = action else {
        return None;
    };
    let (i, d) = actions
        .iter()
        .enumerate()
        .filter_map(|(i, a)| match a {
            Action::RaiseTo(y) => Some((i, x.abs_diff(*y))),
            _ => None,
        })
        .min_by_key(|&(_, d)| d)?;
    Some((i, d > tolerance(at)))
}

/// Real actions with chances (as an agent gives them) read onto the reference's actions.
/// Returns the row and the chance that went to a raise read as a distant one.
pub fn read_play(
    at: &State,
    actions: &[Action],
    play: &[(Action, f64)],
) -> Result<(Vec<f64>, f64), String> {
    let mut row = vec![0.0; actions.len()];
    let mut mapped = 0.0;
    let total: f64 = play.iter().map(|x| x.1).sum();
    if total <= 0.0 {
        return Err("a play with no chance".into());
    }
    for &(a, p) in play {
        let (i, far) = read_action(at, actions, a)
            .ok_or_else(|| format!("{a} is not an action at the decision"))?;
        row[i] += p / total;
        if far {
            mapped += p / total;
        }
    }
    Ok((row, mapped))
}

/// The EV loss of `strategy` at `spot`: it is asked for each hand of the reference what it
/// plays at the decision (the real board, other cards made up).
pub fn agent_loss(spot: &Spot, strategy: &dyn Strategy) -> Result<Loss, String> {
    let reference = spot.reference.as_ref().ok_or("the spot has no reference")?;
    let replay = spot.replay()?;
    let actions: Vec<Action> = reference
        .actions
        .iter()
        .map(|s| parse_action(s))
        .collect::<Result<_, _>>()?;
    let mut rows = Vec::with_capacity(reference.hands.len());
    let mut mapped = 0.0;
    let mut probs = ActionProbs::new();
    for h in &reference.hands {
        let hole = lbr::combo_cards(parse_hand(&h.hand)?);
        let state = spot.dealt(&replay, hole)?;
        probs.clear();
        strategy.action_probs(&PublicState::new(&state), hole, &mut probs);
        let (row, m) = read_play(&replay.at, &actions, probs.as_slice())?;
        mapped += h.p * m;
        rows.push(row);
    }
    Ok(finish_loss(reference, &rows, mapped))
}

/// The EV loss of the play recorded with the spot (the agent it was found with).
pub fn recorded_loss(spot: &Spot) -> Result<Loss, String> {
    let reference = spot.reference.as_ref().ok_or("the spot has no reference")?;
    let recorded = spot
        .recorded
        .as_ref()
        .ok_or("the spot has no recorded play")?;
    let replay = spot.replay()?;
    let actions: Vec<Action> = reference
        .actions
        .iter()
        .map(|s| parse_action(s))
        .collect::<Result<_, _>>()?;
    let mut rows = Vec::with_capacity(reference.hands.len());
    let mut mapped = 0.0;
    let mut k = 0;
    for h in &reference.hands {
        while k < recorded.play.len() && recorded.play[k].0 != h.hand {
            k += 1;
        }
        let (_, play) = recorded
            .play
            .get(k)
            .ok_or_else(|| format!("{}: no recorded play for {}", spot.id, h.hand))?;
        let play: Vec<(Action, f64)> = play
            .iter()
            .map(|(a, p)| parse_action(a).map(|a| (a, *p)))
            .collect::<Result<_, _>>()?;
        let (row, m) = read_play(&replay.at, &actions, &play)?;
        mapped += h.p * m;
        rows.push(row);
    }
    Ok(finish_loss(reference, &rows, mapped))
}

fn finish_loss(reference: &Reference, rows: &[Vec<f64>], mapped: f64) -> Loss {
    let bb = loss(reference, rows);
    Loss {
        bb,
        share: bb / reference.pot_bb,
        mapped,
    }
}

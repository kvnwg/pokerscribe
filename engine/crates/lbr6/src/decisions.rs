//! `--decision-rows`: LBR6's estimate at each of its local decisions beside what the decision
//! realized. A diagnostic, off by default, added for the limp review's audit of LBR6
//! (`docs/research/runs/s1b/limp_review/lbr6_power/PREREG.md`, R5).
//!
//! At a local decision LBR6 values each option one step ahead: the players still to answer a
//! bet fold or call (a raise counts as a call), their hands independent given the public
//! actions, and the hand is checked down after the round (`crate::player`). A row keeps the
//! value of the action taken, of check or call and of the best option, with what LBR6 had in
//! the pot at the decision. The scorer adds what the hand really paid: the realized value of
//! the decision is the final net result plus what was already in at the decision (the chips
//! won from the pots less what LBR6 added from the decision on), in real chips and in all-in
//! equity. The mean of realized minus estimated over many decisions shows where the one-step
//! model is off (later betting, a raise taken as a call, independent ranges).
//!
//! **How a row reaches the scorer.** The arena plays a hand and scores it on the same thread,
//! one hand after another. The LBR6 player pushes each decision to this thread's pending list
//! and clears it when a hand begins; the scorer takes the list when it scores the hand and
//! adds the deal, the replay and the result. Nothing else reads or writes the list, and only
//! when the rows are on (`crate::Lbr6Setup::with_decision_rows`), so with them off a match is
//! as before, bit for bit.

use std::cell::RefCell;

use nlhe::{Action, Chips, State, Street};

use crate::lines::{preflop_line, PreflopLine};

/// A decision as the LBR6 player saw it, before the hand's end.
#[derive(Clone, Debug, PartialEq)]
pub struct Pending {
    /// The number of moves in the history before the decision.
    pub index: usize,
    pub street: Street,
    pub opponents_in: usize,
    pub action: Action,
    /// LBR6's values in chips: of the action taken, of check or call, and of the best option
    /// (fold counted as 0 where folding is legal).
    pub chosen: f64,
    pub passive: f64,
    pub best: f64,
    /// LBR6's chips in the pot at the decision.
    pub committed: Chips,
}

thread_local! {
    static PENDING: RefCell<Vec<Pending>> = const { RefCell::new(Vec::new()) };
}

/// Empties this thread's pending list (a hand begins).
pub fn clear() {
    PENDING.with(|p| p.borrow_mut().clear());
}

/// Adds a decision to this thread's pending list.
pub fn push(decision: Pending) {
    PENDING.with(|p| p.borrow_mut().push(decision));
}

/// Takes this thread's pending list, leaving it empty.
pub fn take() -> Vec<Pending> {
    PENDING.with(|p| std::mem::take(&mut *p.borrow_mut()))
}

/// One row of `--decision-rows`.
#[derive(Clone, Debug, PartialEq)]
pub struct DecisionRow {
    pub deal: u64,
    pub replay: usize,
    /// LBR6's seat counted from the button, as `crate::LineHand::position`.
    pub position: usize,
    /// The hand's preflop line and players at the flop (the whole hand's, as `--line-rows`).
    pub line: PreflopLine,
    pub players: usize,
    pub decision: Pending,
    /// What the decision realized in chips: the final net result plus `committed`, in real
    /// chips and in all-in equity.
    pub realized_actual: f64,
    pub realized_all_in_equity: f64,
}

impl DecisionRow {
    /// The row of the decision `d` in seat `me` of the finished `state`, with LBR6's final net
    /// results `actual` and `all_in_equity`.
    pub fn of(
        deal: u64,
        replay: usize,
        state: &State,
        me: usize,
        d: Pending,
        actual: f64,
        all_in_equity: f64,
    ) -> DecisionRow {
        let n = state.num_players();
        let c = d.committed as f64;
        DecisionRow {
            deal,
            replay,
            position: (me + n - state.button()) % n,
            line: preflop_line(state),
            players: crate::a6::players_at_flop(state),
            decision: d,
            realized_actual: actual + c,
            realized_all_in_equity: all_in_equity + c,
        }
    }

    pub const HEADER: &'static str = "deal,replay,position,line,players,index,street,opponents_in,\
action,chosen,passive,best,committed,realized_actual,realized_all_in_equity";

    /// The row as CSV (position by name for a table of `table`).
    pub fn row(&self, table: usize) -> String {
        let d = &self.decision;
        let action = match d.action {
            Action::Fold => "fold",
            Action::Check | Action::Call => "check-call",
            Action::RaiseTo(_) => "raise",
        };
        format!(
            "{},{},{},{},{},{},{},{},{},{},{},{},{},{},{}",
            self.deal,
            self.replay,
            arena::position_name(table, self.position),
            self.line.name(),
            self.players,
            d.index,
            format!("{:?}", d.street).to_lowercase(),
            d.opponents_in,
            action,
            d.chosen,
            d.passive,
            d.best,
            d.committed,
            self.realized_actual,
            self.realized_all_in_equity
        )
    }
}

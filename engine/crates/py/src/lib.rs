//! Python bindings for the PokerScribe engine. The Python module is `pokerscribe_engine`.
//!
//! Everything is behind the Cargo feature `python`, which maturin turns on
//! (`pyproject.toml`). Without it this crate is empty, so `cargo build` and `cargo test`
//! in the workspace need neither PyO3 nor Python. See README.md for the build and the API.
#![cfg(feature = "python")]

mod abr6;
mod arena;
mod cards;
mod exam_tables;
mod folk_tables;
mod game;
mod hand_eval;
mod play_table;
mod policynet;
mod strategy;
mod toy;

/// The PokerScribe Rust engine: the hand evaluator and the No-Limit Hold'em rules engine.
///
///     import pokerscribe_engine as pe
///
///     pe.eval7(["Ah", "Kh", "Qh", "Jh", "Th", "2c", "3d"])   # 7462, the best hand
///
///     hand = pe.new_hand([200, 200], 1, 2, seed=7)           # heads-up, 1/2 blinds
///     while not hand.is_terminal:
///         legal = hand.legal_actions()
///         hand.apply("check" if legal.check else "call")
///     hand.payouts()                                         # chips won or lost per seat
///
/// A card is a string like "Ah" (rank 23456789TJQKA, suit cdhs) or an int, rank * 4 + suit
/// with rank 0 = two ... 12 = ace and suit 0..3 = c, d, h, s. Chips are whole numbers.
#[pyo3::pymodule]
mod pokerscribe_engine {
    #[pymodule_export]
    use crate::abr6::{abr6_policy_probs, TableEnv};
    #[pymodule_export]
    use crate::arena::{agents, run_match, MatchReport, View};
    #[pymodule_export]
    use crate::cards::{card_index, card_string};
    #[pymodule_export]
    use crate::exam_tables::{b0_equity, b0_range, exam_play};
    #[pymodule_export]
    use crate::folk_tables::folk_play;
    #[pymodule_export]
    use crate::game::{new_hand, LegalActions, State};
    #[pymodule_export]
    use crate::hand_eval::{eval5, eval6, eval7, hand_category};
    #[pymodule_export]
    use crate::play_table::PlayTable;
    #[pymodule_export]
    use crate::policynet::{pf_observations, HuEnv, PolicyNet};
    #[pymodule_export]
    use crate::strategy::Strategy;
    #[pymodule_export]
    use crate::toy::{ToyEnv, ToyGame};

    /// The largest table the rules engine plays.
    #[pymodule_export]
    const MAX_PLAYERS: usize = nlhe::MAX_PLAYERS;

    /// What the app's play table can count on (`app/play/game.py`, `tools/play`). It goes up by one when the table can't do with an
    /// older module. 2: the reading rule `tiny-first`, which our best bot's name has since 26 December 2026. 3: the council's word `patch=` and
    /// names `patched:FILE|PATCH`, the mend for very big raises before the flop, since the same day. 4: the braver council's words (`lent=`, `rise=`,
    /// `sizes=` and others), since 30 December 2026. 5: the words of the council that is told that it sits alone (`fits=`, `shout=`, `ahead=`, `trust=`).
    #[pymodule_export]
    const PLAY_TABLE: u32 = 5;

    /// The best possible hand rank (a royal flush). The worst is 1.
    #[pymodule_export]
    const MAX_RANK: u16 = eval::DISTINCT_RANKS;

    #[pymodule_export]
    #[allow(non_upper_case_globals)]
    const __version__: &str = env!("CARGO_PKG_VERSION");
}

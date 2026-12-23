//! LBR6's result by the line the hand took before the flop (`--by-line on`; off by default,
//! and then nothing here runs and the report is as before).
//!
//! Written for the Route L diagnosis (`docs/research/runs/s1b/blueprint2/route_l/diagnosis/`):
//! merged limps (`abstract_game::Limp::Merged`) share a postflop tree between preflop lines
//! with a limp the small-blind rule doesn't allow, so the breakdown keeps those lines apart
//! from the rest, and keeps apart the ones a raise followed (the only lines the merge can put
//! together: an unraised limped pot's line is fixed by who folded).
//!
//! A **limp** is a call of the big blind before anyone has raised (the big blind's check is
//! not one). The lines:
//!
//! - `no-flop`: the hand ended before the flop (the report's `by_players_at_flop` row 0);
//! - `sb-limped`: nobody raised before the flop and the only limp was the small blind's
//!   complete (the blinds alone at the flop);
//! - `limped`: nobody raised and a seat other than the small blind limped;
//! - `limp-raised`: somebody raised, after a limp by a seat other than the small blind;
//! - `raised`: somebody raised, with no limp before it but the small blind's.
//!
//! `limped` and `limp-raised` are the lines `Limp::Merged` marks (its `Line::limp`); the
//! other three are on the small-blind rule's tree as well.

use nlhe::{Action, Card, State, Street, MAX_PLAYERS};
use serde::Serialize;

use crate::a6::players_at_flop;
use crate::runner::Figure;

/// The line a hand took before the flop (see the module's notes).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum PreflopLine {
    NoFlop,
    SbLimped,
    Limped,
    LimpRaised,
    Raised,
}

/// Every line, in the report's order.
pub const LINES: [PreflopLine; 5] = [
    PreflopLine::NoFlop,
    PreflopLine::SbLimped,
    PreflopLine::Limped,
    PreflopLine::LimpRaised,
    PreflopLine::Raised,
];

impl PreflopLine {
    /// The line's name in the report and the rows.
    pub fn name(self) -> &'static str {
        match self {
            PreflopLine::NoFlop => "no-flop",
            PreflopLine::SbLimped => "sb-limped",
            PreflopLine::Limped => "limped",
            PreflopLine::LimpRaised => "limp-raised",
            PreflopLine::Raised => "raised",
        }
    }

    /// The line's place in [`LINES`].
    pub fn index(self) -> usize {
        self as usize
    }

    /// Whether a seat other than the small blind limped (the lines `Limp::Merged` marks).
    pub fn has_limp(self) -> bool {
        matches!(self, PreflopLine::Limped | PreflopLine::LimpRaised)
    }
}

/// The line `state`'s hand took before the flop (`state` at or after the flop, or finished).
pub fn preflop_line(state: &State) -> PreflopLine {
    if !state.saw_flop() {
        return PreflopLine::NoFlop;
    }
    let small_blind = state.small_blind_seat();
    let mut raised = false;
    let mut limp = false;
    for m in state.history() {
        if m.street != Street::Preflop {
            break;
        }
        match m.action {
            Action::Call if !raised => limp |= m.seat as usize != small_blind,
            Action::RaiseTo(_) => raised = true,
            _ => {}
        }
    }
    match (raised, limp) {
        (false, false) => PreflopLine::SbLimped,
        (false, true) => PreflopLine::Limped,
        (true, true) => PreflopLine::LimpRaised,
        (true, false) => PreflopLine::Raised,
    }
}

/// One of LBR6's hands for the breakdown: where it sat, the line, the players at the flop,
/// and its two figures in chips (all-in equity and A6, as the deal rows have them).
#[derive(Clone, Debug, PartialEq)]
pub struct LineHand {
    pub deal: u64,
    /// The replay of the deal (the rotation of the lineup).
    pub replay: usize,
    /// LBR6's seat counted from the button (0 the button, 1 the small blind, 2 the big
    /// blind, ...), as `arena::position_name` names it.
    pub position: usize,
    pub line: PreflopLine,
    /// Players who saw the flop (0 when the hand ended before it), as `by_players_at_flop`.
    pub players: usize,
    pub all_in_equity: f64,
    pub a6: f64,
    /// LBR6's two cards.
    pub hole: [Card; 2],
    /// The moves before the flop ([`preflop_moves`]), for `--row-detail on`.
    pub preflop: String,
}

/// The moves before the flop of `state`, for the rows' detail: `POS:ACT` joined by `/`, POS
/// the seat's position (`arena::position_name`), ACT `f` (fold), `x` (check), `c` (call) or
/// `r` and the amount raised to in big blinds (`r2.5`). The limp review classifies its lines
/// from it (`docs/research/runs/s1b/limp_review/mechanism/`).
pub fn preflop_moves(state: &State) -> String {
    let n = state.num_players();
    let bb = state.big_blind() as f64;
    let mut out = String::new();
    for m in state.history() {
        if m.street != Street::Preflop {
            break;
        }
        if !out.is_empty() {
            out.push('/');
        }
        let pos = (m.seat as usize + n - state.button()) % n;
        out += arena::position_name(n, pos);
        out.push(':');
        match m.action {
            Action::Fold => out.push('f'),
            Action::Check => out.push('x'),
            Action::Call => out.push('c'),
            Action::RaiseTo(to) => {
                let x = (to as f64 / bb * 100.0).round() / 100.0;
                out += &format!("r{x}");
            }
        }
    }
    out
}

impl LineHand {
    /// The hand of LBR6 in seat `me` of a finished `state`, scored `plain` and `a6`.
    pub fn of(deal: u64, replay: usize, state: &State, me: usize, plain: f64, a6: f64) -> Self {
        let n = state.num_players();
        LineHand {
            deal,
            replay,
            position: (me + n - state.button()) % n,
            line: preflop_line(state),
            players: players_at_flop(state),
            all_in_equity: plain,
            a6,
            hole: state.hole_cards(me),
            preflop: preflop_moves(state),
        }
    }

    /// The per-hand rows' header (`--line-rows`).
    pub const HEADER: &'static str = "deal,replay,position,line,players,all_in_equity,a6";

    /// The detail columns `--row-detail on` adds to each row: LBR6's cards and the moves
    /// before the flop ([`preflop_moves`]).
    pub const HEADER_DETAIL: &'static str = "hole,preflop";

    /// The detail columns of the hand (`HEADER_DETAIL`).
    pub fn detail(&self) -> String {
        format!(
            "{}{},{}",
            nlhe::card_string(self.hole[0]),
            nlhe::card_string(self.hole[1]),
            self.preflop
        )
    }

    /// The hand as a row of `--line-rows` (position by name for a table of `players`).
    pub fn row(&self, table: usize) -> String {
        format!(
            "{},{},{},{},{},{},{}",
            self.deal,
            self.replay,
            arena::position_name(table, self.position),
            self.line.name(),
            self.players,
            self.all_in_equity,
            self.a6
        )
    }
}

/// LBR6's result in one cell of the breakdown: the hands of a line, alone or with a number
/// of players at the flop or with LBR6's position.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct LineCell {
    pub line: &'static str,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub players: Option<usize>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub position: Option<&'static str>,
    pub hands: u64,
    /// What these hands add to LBR6's all-in equity figure (the cells of one table add up
    /// to it), with its standard error over deals.
    pub contribution: Figure,
    /// The same for A6's figure, when A6 is on.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub contribution_a6: Option<Figure>,
    /// LBR6's all-in equity win rate in these hands alone.
    pub bb_per_100_in_these: f64,
}

/// The breakdown by line (`--by-line on`): by line; by line and players at the flop; by line
/// and LBR6's position. Empty cells are left out.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct ByLine {
    pub lines: Vec<LineCell>,
    pub by_players: Vec<LineCell>,
    pub by_position: Vec<LineCell>,
}

/// Which hands a cell takes.
#[derive(Clone, Copy)]
enum Cell {
    Line(PreflopLine),
    Players(PreflopLine, usize),
    Position(PreflopLine, usize),
}

impl Cell {
    fn takes(self, h: &LineHand) -> bool {
        match self {
            Cell::Line(l) => h.line == l,
            Cell::Players(l, k) => h.line == l && h.players == k,
            Cell::Position(l, p) => h.line == l && h.position == p,
        }
    }
}

/// The breakdown from every deal's hands (`hands[k]`: deal `k`'s, every replay) at a table
/// of `players`, the big blind in chips, and whether A6 is on.
pub fn by_line(hands: &[Vec<LineHand>], players: usize, big_blind: f64, a6: bool) -> ByLine {
    let total: u64 = hands.iter().map(|d| d.len() as u64).sum();
    let cell = |c: Cell| -> Option<LineCell> {
        let count: u64 = hands
            .iter()
            .map(|d| d.iter().filter(|h| c.takes(h)).count() as u64)
            .sum();
        if count == 0 {
            return None;
        }
        let per = |f: fn(&LineHand) -> f64| -> Vec<f64> {
            hands
                .iter()
                .map(|d| {
                    let sum: f64 = d.iter().filter(|h| c.takes(h)).map(f).sum();
                    sum / d.len().max(1) as f64
                })
                .collect()
        };
        let contribution = Figure::of(&per(|h| h.all_in_equity), big_blind);
        let (line, players, position) = match c {
            Cell::Line(l) => (l, None, None),
            Cell::Players(l, k) => (l, Some(k), None),
            Cell::Position(l, p) => (l, None, Some(arena::position_name(players, p))),
        };
        Some(LineCell {
            line: line.name(),
            players,
            position,
            hands: count,
            contribution,
            contribution_a6: a6.then(|| Figure::of(&per(|h| h.a6), big_blind)),
            bb_per_100_in_these: contribution.bb_per_100 * total as f64 / count as f64,
        })
    };
    ByLine {
        lines: LINES.iter().filter_map(|&l| cell(Cell::Line(l))).collect(),
        by_players: LINES
            .iter()
            .flat_map(|&l| (0..=MAX_PLAYERS.min(players)).map(move |k| Cell::Players(l, k)))
            .filter_map(cell)
            .collect(),
        by_position: LINES
            .iter()
            .flat_map(|&l| (0..players).map(move |p| Cell::Position(l, p)))
            .filter_map(cell)
            .collect(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use nlhe::{Card, Config, Deal};

    /// A six-handed hand with button 0 (small blind 1, big blind 2, first to act 3), 100bb.
    fn table() -> State {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
        let hole: Vec<[Card; 2]> = (0..6u8).map(|s| [2 * s, 2 * s + 1]).collect();
        let board: [Card; 5] = [20, 21, 22, 23, 24];
        State::new(&config, Deal::new(&hole, board).expect("a deal")).expect("a state")
    }

    fn play(actions: &[Action]) -> State {
        let mut s = table();
        for &a in actions {
            s.apply(a).expect("a legal action");
        }
        s
    }

    use Action::{Call, Check, Fold, RaiseTo};

    #[test]
    fn a_hand_over_before_the_flop_has_no_line() {
        // Everyone folds to the big blind; a raise everyone folds to.
        let s = play(&[Fold, Fold, Fold, Fold, Fold]);
        assert_eq!(preflop_line(&s), PreflopLine::NoFlop);
        let s = play(&[RaiseTo(250), Fold, Fold, Fold, Fold, Fold]);
        assert_eq!(preflop_line(&s), PreflopLine::NoFlop);
    }

    #[test]
    fn the_small_blinds_complete_alone_is_sb_limped() {
        // Seats act from the first after the big blind: 3, 4, 5, the button 0, the small
        // blind 1, the big blind 2.
        let s = play(&[Fold, Fold, Fold, Fold, Call, Check]);
        assert_eq!(s.street(), Street::Flop);
        assert_eq!(preflop_line(&s), PreflopLine::SbLimped);
        assert!(!PreflopLine::SbLimped.has_limp());
    }

    #[test]
    fn a_limp_from_another_seat_is_limped_and_the_big_blinds_check_is_not_one() {
        // UTG limps, the button limps, the small blind completes, the big blind checks.
        let s = play(&[Call, Fold, Fold, Call, Call, Check]);
        assert_eq!(preflop_line(&s), PreflopLine::Limped);
        assert!(PreflopLine::Limped.has_limp());
        // A limp then folds around: the big blind checks with one limper.
        let s = play(&[Fold, Fold, Call, Fold, Fold, Check]);
        assert_eq!(preflop_line(&s), PreflopLine::Limped);
    }

    #[test]
    fn a_raise_after_a_limp_is_limp_raised_and_an_open_is_raised() {
        // UTG limps, the cutoff raises, UTG calls.
        let s = play(&[Call, Fold, RaiseTo(400), Fold, Fold, Fold, Call]);
        assert_eq!(preflop_line(&s), PreflopLine::LimpRaised);
        // The small blind completes and the big blind raises: the small blind's own limp
        // doesn't make a limp line.
        let s = play(&[Fold, Fold, Fold, Fold, Call, RaiseTo(400), Call]);
        assert_eq!(preflop_line(&s), PreflopLine::Raised);
        // An open, called; a call after the raise is not a limp.
        let s = play(&[RaiseTo(250), Fold, Call, Fold, Fold, Call]);
        assert_eq!(preflop_line(&s), PreflopLine::Raised);
    }

    #[test]
    fn the_line_ignores_what_happens_after_the_flop() {
        let mut s = play(&[RaiseTo(250), Fold, Fold, Fold, Fold, Call]);
        s.apply(Check).unwrap();
        s.apply(Check).unwrap();
        assert_eq!(s.street(), Street::Turn);
        assert_eq!(preflop_line(&s), PreflopLine::Raised);
    }

    #[test]
    fn positions_count_from_the_button() {
        let s = play(&[Fold, Fold, Fold, Fold, Call, Check]);
        let h = LineHand::of(7, 2, &s, 2, 10.0, 12.0);
        assert_eq!(h.position, 2);
        assert_eq!(h.row(6), "7,2,BB,sb-limped,2,10,12");
        assert_eq!(h.preflop, "UTG:f/HJ:f/CO:f/BTN:f/SB:c/BB:x");
    }

    #[test]
    fn the_detail_names_every_move_before_the_flop() {
        let s = play(&[Call, RaiseTo(450), Fold, Fold, Call, Fold, Call]);
        assert_eq!(
            preflop_moves(&s),
            "UTG:c/HJ:r4.5/CO:f/BTN:f/SB:c/BB:f/UTG:c"
        );
        let h = LineHand::of(1, 0, &s, 3, 0.0, 0.0);
        assert_eq!(
            h.detail(),
            format!(
                "{}{},{}",
                nlhe::card_string(h.hole[0]),
                nlhe::card_string(h.hole[1]),
                h.preflop
            )
        );
    }

    #[test]
    fn the_cells_add_up_to_the_total() {
        let mk = |deal, line, players, position, x: f64| LineHand {
            deal,
            replay: 0,
            position,
            line,
            players,
            all_in_equity: x,
            a6: 2.0 * x,
            hole: [0, 1],
            preflop: String::new(),
        };
        let hands = vec![
            vec![
                mk(0, PreflopLine::NoFlop, 0, 0, 150.0),
                mk(0, PreflopLine::Limped, 3, 2, -300.0),
                mk(0, PreflopLine::Raised, 2, 3, 500.0),
            ],
            vec![
                mk(1, PreflopLine::Limped, 3, 2, 900.0),
                mk(1, PreflopLine::LimpRaised, 2, 1, -50.0),
                mk(1, PreflopLine::SbLimped, 2, 1, 25.0),
            ],
        ];
        let b = by_line(&hands, 6, 100.0, true);
        // The total: each deal's mean over its hands, then the mean over deals, in bb/100.
        let total = ((150.0 - 300.0 + 500.0) / 3.0 + (900.0 - 50.0 + 25.0) / 3.0) / 2.0;
        for cells in [&b.lines, &b.by_players, &b.by_position] {
            let sum: f64 = cells.iter().map(|c| c.contribution.bb_per_100).sum();
            assert!((sum - total).abs() < 1e-9, "{sum} against {total}");
            let a6: f64 = cells
                .iter()
                .map(|c| c.contribution_a6.unwrap().bb_per_100)
                .sum();
            assert!((a6 - 2.0 * total).abs() < 1e-9);
            assert_eq!(cells.iter().map(|c| c.hands).sum::<u64>(), 6);
        }
        let limped = b.lines.iter().find(|c| c.line == "limped").unwrap();
        assert_eq!(limped.hands, 2);
        // (-300 / 3 + 900 / 3) / 2 chips a hand, 100 chips a big blind, per 100 hands.
        assert!((limped.contribution.bb_per_100 - 100.0).abs() < 1e-9);
        assert!((limped.bb_per_100_in_these - 300.0).abs() < 1e-9);
        let bb = b.by_position.iter().find(|c| c.line == "limped").unwrap();
        assert_eq!(bb.position, Some("BB"));
        assert!(b
            .by_players
            .iter()
            .all(|c| c.position.is_none() && c.players.is_some()));
    }
}

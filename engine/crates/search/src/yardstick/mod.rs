//! The yardstick: a bot that thinks by Pluribus's published recipe, on one of our own table strategy files
//! (`docs/research/runs/pluribus_yardstick/README.md`: the recipe, PIR-1.1, and where it differs from the real one). It is
//! a reference to measure our own searcher against. It isn't Pluribus, and no code of anybody else's was read for it.
//!
//! - **When it thinks**: at every decision after the flop, with any number of players. Before the flop only once somebody has
//!   raised to a size more than one big blind from every size on the file's menu and four or fewer are left. Everything else is the file's,
//!   which reads a strange size as one of its neighbours by the pseudo-harmonic rule.
//! - **What it solves**: the betting round from its start, every player with every hand he can hold. With two players after the flop is
//!   dealt by the solvers our own searcher uses, to the next card or the end of the hand ([`crate::solve`], [`crate::live`]). With three
//!   and more by [`solver`]: the turn and the river to the end of the hand, the flop to the turn card or right after the second raise. Before the
//!   flop to the flop. Behind such an end everybody picks one of four ways to play the file on ([`beyond`]).
//! - **What it plays**: with two players the last iteration. With more the average, because there every iteration sees one drawn
//!   board and the last one is mostly luck. **What it believes** about anybody's hands: the file's chances for the moves before the
//!   first solve, and in a round it solved the average of the round's last solve.
//! - **A bet that isn't in the tree** is added, and the round is solved again from its start. Pluribus then keeps the earlier
//!   moves of the one hand it holds. Here nothing is kept, so that a solve is the same whatever hand asks for it, and whoever does:
//!   one hand in about a thousand of those the others think possible. `examples/yardstick.rs` measures what that changes.
//!
//! By name (`search::agents`): `yardstick:OPTIONS@blueprint:FILE?...` or `yardstick:@blueprint:FILE?...`, OPTIONS `KEY=VALUE` joined by `&`:
//!
//! - `live=`, `live-turn=`, `stop=`, `iters=`: the solves with two players, as in an `over:` name ([`crate::over`]); the
//!   defaults are our own searcher's in `docs/research/runs/search_road/PLAN.md`; `live-turn=end`: the turn goes to the end of the hand;
//! - `many=F/T/R`: iterations of a flop, a turn and a river solve with three players or more; `many=off`, or 0 for a round: the file plays there;
//! - `before=N`: iterations before the flop; 0: it never thinks there;
//! - `play=last/average`: what is played with two players after the flop is dealt, and everywhere else;
//! - `prune=SHARE`: hands under this share of a range's likeliest hand are left out;
//! - `rare=SHARE`: in solves with three and more, lines the others play less often are followed only now and then, 0.1 by default ([`solver::How::rare`]);
//! - `trigger=BB`: how far from every known size a raise before the flop must be, in big blinds (1).;
//! - beside the recipe, for `docs/research/runs/three_in/README.md`: `two=off`: the file plays pots of two; `blind=SHARE`: the doubt, this share of
//!   the others' hands is any hand; `known=SHARE`: the brake, no move that the file makes more rarely than this with the hand; `read=file`: the
//!   others' moves of a solved round are read by the file and not by the solve. The doubt and the brake are for solves with three and more.

pub mod beyond;
pub mod seat;
pub mod solver;

pub use seat::{Judged, Kept, Settings, Yardstick, PREFIX};

//! The yardstick: a bot that thinks by Pluribus's published recipe, on one of our own table strategy files
//! (`docs/research/runs/pluribus_yardstick/README.md`: the recipe, PIR-1.1, and where it differs from the real one). It is
//! a reference to measure our own searcher against. It isn't Pluribus, and no code of anybody else's was read for it.
//!
//! - **When it thinks**: at every decision after the flop, with any number of players. Before the flop only once somebody has
//!   raised to a size more than one big blind from every size on the file's menu and four or fewer are left. Everything else is the file's,
//!   which reads a strange size as one of its neighbours by the pseudo-harmonic rule.
//! - **What it solves** ([`solver`]): the betting round from its start, every player with every hand he can hold. With two players
//!   and on the turn and the river to the end of the hand, with three and more on the flop to the turn card or right after the second raise,
//!   before the flop to the flop. Behind such an end everybody picks one of four ways to play the file on ([`beyond`]).
//! - **What it plays**: the last iteration. **What it believes** about anybody's hands: the file's chances for the moves before the
//!   first solve, and in a round it solved the average of the round's last solve.
//! - **A bet that isn't in the tree** is added, and the round is solved again from its start. Pluribus then keeps the earlier
//!   moves of the one hand it holds. Here nothing is kept, so that a solve is the same whatever hand asks for it, and whoever does:
//!   one hand in about a thousand of those the others think possible. `examples/yardstick.rs` measures what that changes.
//!
//! By name (`search::agents`): `yardstick:OPTIONS@blueprint:FILE?...` or `yardstick:@blueprint:FILE?...`, OPTIONS `KEY=VALUE` joined by `&`:
//!
//! - `two=F/T/R`: iterations of a flop, a turn and a river solve with two players;
//! - `many=F/T/R`: the same with three or more;
//! - `before=N`: iterations before the flop; 0: it never thinks there;
//! - `times=X`: X times as many of all of them;
//! - `flop=end|cut`: a flop with two players is solved to the end of the hand, or cut at the turn card as with more;
//! - `play=last|average`: what is played (`last`, the recipe);
//! - `prune=SHARE`: hands under this share of a range's likeliest hand are left out;
//! - `trigger=BB`: how far from every known size a raise before the flop must be, in big blinds (1).

pub mod beyond;
pub mod seat;
pub mod solver;

pub use seat::{Settings, Yardstick, PREFIX};

//! Small poker games for testing the CFR core, with OpenSpiel's rules:
//! [`Kuhn`] poker for 2 or more players and [`Leduc`] hold'em for 2 or 3. [`Toy`] is either of them for the every-hand traversal.

pub mod hands;
pub mod kuhn;
pub mod leduc;
pub mod rl;

pub use hands::{Toy, ToyCards, ToyDeal};
pub use kuhn::{Kuhn, KuhnState};
pub use leduc::{Leduc, LeducState};

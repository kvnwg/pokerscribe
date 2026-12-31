//! The exam every new version sits (approved 23 Dec 2026).
//!
//! - [`tables`]: the table generator, three kinds of weak players on three ranges of seeds.
//! - [`people`], [`amateur`]: two of the kinds; the third is the simulator's formula
//!   ([`arena::simbots`]).
//! - [`learn`]: fits the learned players to recorded hands.
//! - [`play`]: one table of the exam, for the test job (`tools/exam`).
//! - [`cli`]: the program's commands, which `trainer exam` has too.
//! - [`bait`]: somebody who folds to the one-blind question on purpose, to be asked again and raise.
//! - [`b0`]: the slow part of B0, the project's old rule engine, so that it can sit the weak tables.
//! - [`truth`]: what a wrong guess of the others' hands costs search on the river.
//! - [`reads`]: the same with only some of the others' moves read truly, to see where the guess is wrong.
//! - [`doubt`]: how much a search should doubt its guess of the others' hands, in chips, on the turn and the river.
//! - [`forks`]: what a bot that thinks wins more than its plain file, counted where the two play differently.
//! - [`open_book`]: the weak players' exact chances for every hand. A measuring tool, never a bot.
//! - [`tricks`], [`habits`]: somebody who plays as a file but for one habit, thought up by hand or written by machine.
//! - [`tiny`]: anybody who bets the least there is instead of checking.
//! - [`recorded`]: hands from somewhere else, all cards known, seen through our council, our guess and our file.
//! - [`seated_prices`]: two bots with a memory in one chair among weak players, their moves priced on deals drawn anew, nobody's book opened.
//! - [`shares`]: how often players fold, call and raise, beside real people.
//!
//! See README.md.

pub mod amateur;
pub mod arrivals;
pub mod b0;
pub mod bait;
pub mod cli;
pub mod doubt;
pub mod forks;
pub mod habits;
pub mod holes;
pub mod late;
pub mod learn;
pub mod minds;
pub mod moods;
pub mod open_book;
pub mod people;
pub mod play;
pub mod reads;
pub mod recorded;
pub mod seated_prices;
pub mod shares;
pub mod spot;
pub mod tables;
pub mod tiny;
pub mod tricks;
pub mod truth;

pub use tables::{table, Kind, Range};

//! A kind of weak player made of single real people. See README.md and DECISIONS.md.
//!
//! ```
//! let five = folk::table(1_317_841, 0).unwrap(); // ready for arena::play_sessions
//! assert_eq!(five.len(), 5);
//! assert!(folk::table(1_317_861, 0).is_err()); // sealed, until folk::open_sealed("why")
//! ```

pub mod habits;
pub mod held;
pub mod net;
pub mod num;
pub mod past;
pub mod person;
pub mod read;
pub mod spot;
pub mod tables;

pub use person::Person;
pub use tables::{open_sealed, persons, table, Range};

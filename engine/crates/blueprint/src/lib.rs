//! The heads-up blueprint (Phases 5 and 6 of the roadmap): a strategy for the abstract
//! game, trained with external-sampling Monte Carlo CFR.
//!
//! - [`Buckets`]: the abstraction crate's bucket tables as `abstract_game`'s [`Bucketer`].
//! - [`Spec`]: the game (stack, bet menu, tables) and the training settings of a run.
//! - [`Run`]: training with threads and checkpoints, resumable, with a log of sessions.
//!   [`TableRun`] trains a table of 2 to 6 players the same way, from a [`TableSpec`]
//!   (Phase 8).
//! - [`StrategyFile`]: the average strategy, two bytes a probability, dense, checked. To
//!   play, a file is read into memory or memory-mapped ([`Load`], [`Probs`]): the same play.
//! - [`Blueprint`]: the strategy in the real game, as `lbr`'s [`Strategy`], with bets that
//!   are not on the menu read by the pseudo-harmonic mapping. [`TableBlueprint`] plays a
//!   table strategy the same way at a table of 2 to 6.
//! - [`lbr_match`]: an LBR match that keeps every deal's result ([`Deals`]), so two
//!   strategies measured on the same deals can be compared with a paired standard error.
//! - [`ResponseGame`] and [`response_value`]: BR6, a best response to a table strategy in
//!   the abstract game, and what it wins (Phase 8).
//! - [`PostProcess`]: thresholding or purifying a strategy for play (Phase 8's check A5).
//!
//! ```no_run
//! use blueprint::{Blueprint, Run, Spec, Training};
//! use lbr::{play_match, LbrConfig, MatchConfig};
//!
//! let spec = Spec {
//!     stack_bb: 20,
//!     menu: "small".into(),
//!     abstraction: "/root/abstraction/k50".into(),
//!     training: Training::default(),
//!     ante: 0,
//!     rake: format::Rake::NONE,
//! };
//! let mut run = Run::open(spec, "runs/small-k50".as_ref()).unwrap();
//! run.train(10_000_000, Some(10.0)).unwrap();
//! let file = run.export().unwrap().file;
//! file.save("runs/small-k50/strategy.bps".as_ref()).unwrap();
//!
//! let blueprint = Blueprint::load("runs/small-k50/strategy.bps".as_ref(), None).unwrap();
//! let table = MatchConfig { stack: 2_000, ..MatchConfig::acpc(100_000, 1) };
//! println!("{}", play_match(&blueprint, &LbrConfig::default(), &table));
//! ```
//!
//! See README.md.
//!
//! [`Bucketer`]: abstract_game::Bucketer
//! [`Strategy`]: lbr::Strategy

pub mod before_flop;
pub mod book;
pub mod buckets;
pub mod dense;
pub mod file;
pub mod gate;
pub mod held;
pub mod latency;
pub mod matches;
pub mod pack;
pub mod play;
pub mod post;
pub mod probs;
pub mod program;
pub mod regrets;
pub mod respond;
pub mod route;
pub mod seat;
pub mod small;
pub mod spec;
pub mod speeds;
pub mod stream;
pub mod table_match;
pub mod table_play;
pub mod train;
pub mod weak_seats;

pub use book::{Book, BookId};
pub use buckets::{tables_info, Buckets, TablesInfo};
pub use file::{
    check_ante, check_rake, decode, quantize, Export, FileGame, GameInfo, GroupsInfo, Header,
    Layout, OpenFile, RakeInfo, StrategyFile, FORMAT_VERSION, FORMAT_VERSION_SHARED,
};
pub use matches::{lbr_match, Deals};
pub use play::{Blueprint, SmallBets};
pub use post::{PostProcess, PostStats};
pub use probs::{map_file, resident_split, Advice, Load, Probs, ResidentSplit};
pub use respond::{response_value, ResponseGame, ResponseState, ResponseValue};
pub use route::{open_route, FileRoute, LimpRoute, RouteScope};
pub use spec::{
    describe_menu, describe_table_menus, menu, rake_chips, table_menus, with_limp, DenseSettings,
    LimpRule, PruneSettings, ShareRule, Spec, TableSpec, Training, TrembleSettings,
    WeakSeatsSettings, MENU_NAMES,
};
pub use regrets::RegretSummary;
pub use stream::{export_streamed, StreamedExport};
pub use table_play::{commits, Beside, MappedReading, ReadRules, TableBlueprint, NEAR_ALL_IN_BEHIND, SAME_SIZE};
pub use train::{
    anon_huge_bytes, build_game, build_table_game, free_bytes, load_table_file, open_table_file,
    peak_resident_bytes, resident_bytes, BlueprintGame, GoesOnFrom, Progress, Run, RunSpec, Session,
    TableBlueprintGame, TableRun, Trainer, Watch, MAX_TABLE_DECISIONS,
};
pub use weak_seats::{AtTheTable, WeakPlayers, WeakSeats};

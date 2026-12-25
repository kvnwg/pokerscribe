//! A table strategy file cut down to its play before the flop: the same tree, with no numbers
//! after the flop. For `six-lean` that is 28 MB instead of 5.9 GB.
//!
//! **What it is for.** `lbr6`'s fcpa6 plays a strategy before the flop and works out its own
//! moves after it. So with this file it needs neither the whole strategy nor its card tables
//! (`docs/research/runs/outside_bot/AS_BASE.md`, "fcpa6 and R+").
//!
//! **What it is not.** A player. It has nothing to say after the flop, so nothing that seats
//! strategy files opens it ([`REFUSAL`]). Only [`open`] does, and `lbr6` calls that for `--play`
//! alone, and only with settings that ask nothing after the flop. If something does ask, it
//! stops with a message instead of answering.
//!
//! It is an ordinary strategy file of a game with no card groups after the flop, so it has the
//! ordinary checksum. Its header names the file it comes from ([`PostProcess::BeforeTheFlop`]).

use std::io;
use std::path::Path;

use abstract_game::{Bucketer, Card, Street, TableGame};
use abstraction::{Deck, Preflop};

use crate::file::{check_layout, GameInfo, Header, Layout, StrategyFile};
use crate::post::PostProcess;
use crate::probs::Load;
use crate::table_play::TableBlueprint;
use crate::train::build_table_game;

/// Why such a file isn't seated.
pub const REFUSAL: &str = "holds only the play before the flop, so it can't be played: \
                           it is for lbr6's --play, with settings like fcpa6 that use nothing after the flop";

/// The kinds of hand before the flop, numbered as the card tables number them. After it, only
/// how many groups there are: none in a cut file.
pub struct BeforeTheFlop {
    kinds: Preflop,
    after: [u64; 3],
}

impl BeforeTheFlop {
    fn with_groups_after(after: [u64; 3]) -> BeforeTheFlop {
        BeforeTheFlop { kinds: Preflop::with_deck(Deck::new(13)), after }
    }
}

impl Bucketer for BeforeTheFlop {
    fn num_buckets(&self, street: Street) -> u64 {
        match street {
            Street::Preflop => self.kinds.classes() as u64,
            street => self.after[street.index() - 1],
        }
    }

    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        assert!(board.is_empty(), "asked about a hand after the flop, but the strategy file {REFUSAL}");
        self.kinds.class(hole[0], hole[1]) as u64
    }
}

/// Whether the file with this header holds only the play before the flop.
pub fn is_cut(header: &Header) -> bool {
    matches!(header.post, Some(PostProcess::BeforeTheFlop { .. }))
}

fn bad(problem: String) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, problem)
}

/// The play before the flop of the strategy file at `path`, number for number. It needs no card
/// tables. The whole file is read through once, to check it, but not into memory.
pub fn cut(path: &Path) -> io::Result<StrategyFile> {
    let file = StrategyFile::open(path, Load::Map)?;
    let whole = &file.header;
    if let Some(before) = whole.post {
        return Err(bad(format!("{} was post-processed already ({before:?})", path.display())));
    }
    let missing = || bad(format!("{} is not a table strategy file with a spec", path.display()));
    let spec = whole.table.as_ref().ok_or_else(missing)?;
    let [_, flop, turn, river] = whole.game.buckets;
    let from = {
        let game: TableGame<_> = build_table_game(spec, BeforeTheFlop::with_groups_after([flop, turn, river]))?;
        file.check_game(&game).map_err(bad)?
    };
    let game = build_table_game(spec, BeforeTheFlop::with_groups_after([0; 3]))?;
    let to = Layout::of_table(&game);
    let mut probs = Vec::with_capacity(to.slots() as usize);
    let mut visited = 0;
    for block in (0..to.len() as u32).filter(|&b| to.block_street(b) == 0) {
        for bucket in 0..to.block_buckets(block) {
            debug_assert_eq!(probs.len(), to.block_start(block, bucket));
            file.probs.set(&from, block, bucket, |set| {
                visited += set.iter().any(|&q| q > 0) as u64;
                probs.extend_from_slice(set);
            });
        }
    }
    let header = Header {
        built_by: format!("blueprint {}", env!("CARGO_PKG_VERSION")),
        game: GameInfo::of_table(&game),
        info_sets: to.info_sets(),
        visited,
        slots: to.slots(),
        post: Some(PostProcess::BeforeTheFlop { of: StrategyFile::fingerprint(path)? }),
        ..whole.clone()
    };
    let cut = StrategyFile { header, probs };
    cut.check_game(&game).map_err(bad)?;
    Ok(cut)
}

/// The numbers' places in a whole table file, by its header's spec. It needs no card tables.
pub fn layout_of_whole(header: &Header) -> io::Result<Layout> {
    let spec = header.table.as_ref().ok_or_else(|| bad("it is not a table strategy file with a spec".into()))?;
    let [_, flop, turn, river] = header.game.buckets;
    let game: TableGame<_> = build_table_game(spec, BeforeTheFlop::with_groups_after([flop, turn, river]))?;
    check_layout(header, header.slots, &game).map_err(bad)
}

/// The numbers' places in a cut file, by its header.
pub(crate) fn layout_of(header: &Header) -> io::Result<Layout> {
    let game = game_of(header)?;
    let layout = Layout::of_table(&game);
    if GameInfo::of_table(&game) != header.game || layout.slots() != header.slots {
        return Err(bad("the header is for another game than its spec".into()));
    }
    Ok(layout)
}

/// How many moves each decision before the flop has, in the file's order.
pub(crate) fn actions(layout: &Layout) -> impl Iterator<Item = usize> + '_ {
    (0..layout.len() as u32).filter(|&b| layout.block_street(b) == 0).map(|b| layout.block_actions(b))
}

/// The number of each kind of hand, by its place in the usual chart: aces first, suited hands
/// above the pairs, the others below.
pub(crate) fn kinds_in_chart_order() -> Vec<usize> {
    let kinds = Preflop::with_deck(Deck::new(13));
    let kind = |place: u8| {
        let (row, column) = (place / 13, place % 13);
        kinds.class((12 - row) * 4, (12 - column) * 4 + (row >= column) as u8) as usize
    };
    (0..169).map(kind).collect()
}

/// The game of a cut file, by its header.
fn game_of(header: &Header) -> io::Result<TableGame<BeforeTheFlop>> {
    if !is_cut(header) {
        return Err(bad("it is a whole strategy file, not one cut down to the play before the flop".into()));
    }
    let spec = header.table.as_ref().ok_or_else(|| bad("it has no spec".into()))?;
    build_table_game(spec, BeforeTheFlop::with_groups_after([0; 3]))
}

/// Opens a file made by [`cut`], to be asked before the flop only.
pub fn open(path: &Path, load: Load) -> io::Result<TableBlueprint<BeforeTheFlop>> {
    let file = StrategyFile::open(path, load)?;
    let game = game_of(&file.header)?;
    TableBlueprint::from_open(game, file).map_err(bad)
}

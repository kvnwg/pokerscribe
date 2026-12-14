//! Design B's search test helpers (`docs/research/runs/s1b/blueprint2/INTERFACES.md`, "Test
//! contracts"): the table blueprint of `tests/table_leaf.rs` (four seats, 20 big blinds), and
//! the same game with a permuted identity or a coarse sharing.

#![allow(dead_code)]

use std::collections::HashMap;
use std::path::{Path, PathBuf};

use abstract_game::{
    preflop_class, Bucketer, Card, GroupMap, Menus, Size, Street, TableGame, TableMenus, TableTree,
};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
#[derive(Clone, Copy, Debug, Default)]
pub struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

/// Another cell table: five flop cells from a hash of the cards (any order).
#[derive(Clone, Copy, Debug, Default)]
pub struct FiveCells;

impl Bucketer for FiveCells {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            5
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let mut hole = hole;
        hole.sort_unstable();
        let mut board = board.to_vec();
        board.sort_unstable();
        let mut x: u64 = 0xcbf2_9ce4_8422_2325;
        for &c in hole.iter().chain(&[u8::MAX]).chain(&board) {
            x ^= c as u64;
            x = x.wrapping_mul(0x0000_0100_0000_01b3);
        }
        (x ^ (x >> 29)) % 5
    }
}

pub fn menus() -> TableMenus {
    use Size::*;
    TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    })
}

pub const PLAYERS: usize = 4;
pub const STACK_BB: u32 = 20;

pub fn table_game() -> TableGame<Category> {
    TableGame::new(PLAYERS, STACK_BB, &menus(), Category, 1 << 22).unwrap()
}

/// Every decision point its own group, numbered backwards.
pub fn reversed(tree: &TableTree) -> GroupMap {
    let n = tree.len() as u32;
    GroupMap::from_assignment(tree, (0..n).map(|i| n - 1 - i).collect()).unwrap()
}

/// Preflop decision points alone, later ones grouped by seat, street and number of actions.
pub fn coarse(tree: &TableTree) -> GroupMap {
    let mut ids: HashMap<(u32, u8, usize, usize), u32> = HashMap::new();
    let assignment = (0..tree.len() as u32)
        .map(|id| {
            let node = tree.node(id);
            let alone = if node.street == Street::Preflop {
                id
            } else {
                u32::MAX
            };
            let key = (alone, node.player, node.street.index(), node.num_actions());
            let next = ids.len() as u32;
            *ids.entry(key).or_insert(next)
        })
        .collect();
    GroupMap::from_assignment(tree, assignment).unwrap()
}

/// Which game: unshared, the permuted identity or the coarse sharing.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Kind {
    Plain,
    Reversed,
    Coarse,
}

pub fn game(kind: Kind) -> TableGame<Category> {
    let g = table_game();
    let map = match kind {
        Kind::Plain => return g,
        Kind::Reversed => reversed(g.tree()),
        Kind::Coarse => coarse(g.tree()),
    };
    g.with_group_map(map).unwrap()
}

/// The blueprint of `kind`, trained 1,500 iterations on one thread, and its file saved in
/// `dir` (a leaf build hashes the strategy file).
pub fn blueprint(kind: Kind, dir: &Path) -> (TableBlueprint<Category>, PathBuf) {
    let mut solver = Mccfr::new(game(kind), MccfrConfig::new(Sampling::External, 5));
    solver.run(1_500);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let path = dir.join(format!("{kind:?}.bps"));
    file.save(&path).unwrap();
    (TableBlueprint::new(game(kind), file).unwrap(), path)
}

/// A scratch directory, removed at the end.
pub struct Scratch(pub PathBuf);

impl Scratch {
    pub fn new(name: &str) -> Scratch {
        let dir = std::env::temp_dir().join(format!("search-bp2-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        Scratch(dir)
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

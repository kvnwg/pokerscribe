//! The lab's table blueprints (`blueprint`'s `six_max_lab` example): the real `six-lean` tree
//! with coarse buckets (the 169 starting hands, then the category of the best hand), small
//! enough to train on a laptop. LBR6's tests of speed run against them; their strategy files
//! carry no table spec, so the game comes from the `lab.json` next to them.

use std::io;
use std::path::Path;

use abstract_game::{preflop_class, Bucketer, Card, Street, TableGame};
use blueprint::{table_menus, Load, StrategyFile, TableBlueprint};

/// The 169 starting hands, then the category of the best hand on the board (as the lab
/// example's own bucketer).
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
        let mut hand = eval::Hand::new();
        for &c in hole.iter().chain(board) {
            hand = hand.add(eval::Card::from_index(c).expect("a card below 52"));
        }
        hand.eval().category() as u64
    }
}

/// The largest tree accepted (as the example).
const MAX_DECISIONS: usize = 1 << 24;

/// The lab's game for `players`, `stack_bb` and a table menu, with `bucketer` (which must
/// give the lab's buckets).
pub fn game<B: Bucketer>(
    players: usize,
    stack_bb: u32,
    menu: &str,
    bucketer: B,
) -> io::Result<TableGame<B>> {
    let menus = table_menus(menu).map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, e))?;
    TableGame::new(players, stack_bb, &menus, bucketer, MAX_DECISIONS)
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, format!("{e:?}")))
}

/// A lab strategy file and its game (`lab.json` in the same directory).
pub fn open(path: &Path, load: Load) -> io::Result<TableBlueprint<Category>> {
    open_with(path, load, Category)
}

/// [`open`] with another bucketer giving the same buckets (the speed example's stand-in
/// for the cost of real bucket tables).
pub fn open_with<B: Bucketer>(
    path: &Path,
    load: Load,
    bucketer: B,
) -> io::Result<TableBlueprint<B>> {
    let dir = path.parent().unwrap_or(Path::new("."));
    let text = std::fs::read_to_string(dir.join("lab.json"))?;
    let lab: serde_json::Value = serde_json::from_str(&text)
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e.to_string()))?;
    let field = |k: &str| {
        lab[k]
            .as_u64()
            .ok_or_else(|| io::Error::new(io::ErrorKind::InvalidData, format!("lab.json: {k}")))
    };
    let menu = lab["menu"].as_str().unwrap_or("six-lean");
    let g = game(
        field("players")? as usize,
        field("stack_bb")? as u32,
        menu,
        bucketer,
    )?;
    let file = StrategyFile::open(path, load)?;
    TableBlueprint::from_open(g, file).map_err(|m| io::Error::new(io::ErrorKind::InvalidData, m))
}

//! What fcpa6 needs from the file it plays (`--play`): the chances before the flop, and nothing else
//! (`docs/research/runs/outside_bot/AS_BASE.md`, "fcpa6 and R+"). A file whose numbers after the flop
//! are all wiped, or all others, gives the same result to the last bit. The files are made up.

use std::sync::Arc;

use abstract_game::{Menus, Size, TableGame, TableMenus};
use arena::MatchConfig;
use blueprint::{quantize, FileGame, Header, ReadRules, StrategyFile, TableBlueprint, FORMAT_VERSION};
use lbr6::lab::Category;
use lbr6::{run, DealScore, Lbr6Config, Lbr6Match, Lbr6Setup, Opponent, Shared};

const STACK_BB: u32 = 20;

fn game() -> TableGame<Category> {
    use Size::*;
    let menus = Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    };
    TableGame::new(3, STACK_BB, &TableMenus::from_menus(&menus), Category, 1 << 22).unwrap()
}

/// A made-up file. `seed(street)` draws the numbers of a street, `None` wipes them.
fn file(seed: impl Fn(usize) -> Option<u64>) -> Shared {
    let game = game();
    let layout = FileGame::layout(&game);
    let mut probs = vec![0u16; layout.slots() as usize];
    for block in 0..layout.len() as u32 {
        let Some(seed) = seed(layout.block_street(block)) else { continue };
        let n = layout.block_actions(block);
        for bucket in 0..layout.block_buckets(block) {
            let at = layout.block_start(block, bucket);
            let of = |i| (arena::mix(arena::mix(seed, block as u64), bucket * 16 + i) >> 40) as f64;
            let weights: Vec<f64> = (0..n as u64).map(of).collect();
            quantize(&weights, &mut probs[at..at + n]);
        }
    }
    let header = Header {
        format: FORMAT_VERSION,
        built_by: "made up".into(),
        game: game.game_info(),
        spec: None,
        table: None,
        tables: None,
        info_sets: layout.info_sets(),
        visited: 0,
        slots: layout.slots(),
        iterations: 0,
        train_seconds: 0.0,
        post: None,
        snapshots: None,
    };
    let rules = ReadRules::parse("never-all-in+near-all-in").unwrap();
    let strategy = TableBlueprint::new(game, StrategyFile { header, probs }).unwrap();
    Arc::new(strategy.with_read_rules(rules))
}

fn won(play: Shared) -> Vec<DealScore> {
    let against = file(|_| Some(9));
    let mut config = Lbr6Config::fcpa6();
    config.equity.flop_boards = Some(30);
    let setup = Lbr6Setup::new(config, vec![Arc::clone(&against)], Some(play));
    let mut arena = MatchConfig::new(&[0; 3], 2000, 41);
    arena.stack = 100 * STACK_BB;
    let m = Lbr6Match { arena, a6: false, by_line: false };
    let (report, rows, _) = run(&setup, &[Opponent::new("made up", against)], Some("made up"), &m).unwrap();
    assert!(report.stats.local.iter().sum::<u64>() > 100, "it often got to the flop");
    rows
}

#[test]
fn fcpa6_reads_only_the_play_before_the_flop() {
    let whole = won(file(|_| Some(1)));
    assert_eq!(whole, won(file(|street| (street == 0).then_some(1))), "wiped after the flop");
    assert_eq!(whole, won(file(|street| Some(if street == 0 { 1 } else { 2 }))), "others after the flop");
    assert_ne!(whole, won(file(|street| Some(if street == 0 { 2 } else { 1 }))), "others before it");
}

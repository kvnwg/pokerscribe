//! A whole table strategy file of made-up numbers, for tests of the file's forms.

use abstract_game::{Bucketer, Card, Street};
use blueprint::spec::ShareRule;
use blueprint::{build_table_game, quantize, FileGame, Header, StrategyFile, TableSpec, Training};

/// Only the counts matter here.
pub struct Counts;

impl Bucketer for Counts {
    fn num_buckets(&self, street: Street) -> u64 {
        [169, 5, 4, 3][street.index()]
    }
    fn bucket(&self, _: [Card; 2], _: &[Card]) -> u64 {
        unreachable!("no hand is dealt")
    }
}

/// A file of made-up numbers: some information sets empty, some with one move only, most mixed.
pub fn whole(share: Option<ShareRule>) -> StrategyFile {
    let spec = TableSpec {
        players: 4,
        stack_bb: 30,
        menu: "six-test".into(),
        abstraction: "/nowhere".into(),
        training: Training::default(),
        ante: 0,
        rake: Default::default(),
        limp: None,
        share,
    };
    let game = build_table_game(&spec, Counts).unwrap();
    let layout = game.layout();
    let mut probs = vec![0; layout.slots() as usize];
    let mut set = 0;
    for block in 0..layout.len() as u32 {
        let n = layout.block_actions(block);
        for bucket in 0..layout.block_buckets(block) {
            let at = layout.block_start(block, bucket);
            let number = |a| arena::mix(set, a);
            let weights: Vec<f64> = match number(99) % 10 {
                0..=2 => vec![0.0; n],
                3..=5 => (0..n as u64).map(|a| (number(98) % n as u64 == a) as u8 as f64).collect(),
                _ => (0..n as u64).map(|a| (number(a) % 5_000).saturating_sub(1_000) as f64).collect(),
            };
            if weights.iter().sum::<f64>() > 0.0 {
                quantize(&weights, &mut probs[at..at + n]);
            }
            set += 1;
        }
    }
    let info = game.game_info();
    let header = Header {
        format: info.format_version(),
        built_by: "made up".into(),
        game: info,
        spec: None,
        table: Some(spec),
        tables: None,
        info_sets: layout.info_sets(),
        visited: 0,
        slots: layout.slots(),
        iterations: 77,
        train_seconds: 1.5,
        post: None,
        snapshots: None,
    };
    StrategyFile { header, probs }
}

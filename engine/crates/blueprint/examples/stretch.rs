//! A lab file on more card groups that plays as before: every new group plays what the old group that most of its hands are in
//! plays. For measuring what a full-size file costs to read, never for strength (`docs/research/runs/lab_machine/search/`).
//!
//! ```text
//! cargo run --release -p blueprint --example stretch -- IN.bps IN_TABLES OUT_TABLES OUT.bps SEED
//! ```

use std::io::{BufWriter, Write};
use std::path::Path;

use abstract_game::{Bucketer, Card, Street};
use abstraction::xxh64::Xxh64;
use blueprint::small::make::layout_of;
use blueprint::{Buckets, Load, StrategyFile};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [file, old, new, out, seed] = &args[..] else { panic!("IN.bps IN_TABLES OUT_TABLES OUT.bps SEED") };
    let (old, new) = (Buckets::load(Path::new(old)).unwrap(), Buckets::load(Path::new(new)).unwrap());
    let seed: u64 = seed.parse().unwrap();
    let mut asked = 0u64;
    // For each street, the old group of each new one: the one most drawn hands have.
    let from: Vec<Vec<u64>> = [Street::Preflop, Street::Flop, Street::Turn, Street::River]
        .into_iter()
        .enumerate()
        .map(|(i, street)| {
            let (n, m) = (new.num_buckets(street) as usize, old.num_buckets(street) as usize);
            if i == 0 {
                return (0..n as u64).collect();
            }
            let mut count = vec![0u32; n * m];
            for _ in 0..3_000_000 {
                let mut cards: Vec<Card> = vec![];
                while cards.len() < 4 + i {
                    asked += 1;
                    let c = (arena::mix(seed, asked) % 52) as Card;
                    if !cards.contains(&c) {
                        cards.push(c);
                    }
                }
                let (hole, board) = ([cards[0], cards[1]], &cards[2..]);
                count[new.bucket(hole, board) as usize * m + old.bucket(hole, board) as usize] += 1;
            }
            (0..n).map(|g| (0..m).max_by_key(|&h| (count[g * m + h], m - h)).unwrap() as u64).collect()
        })
        .collect();
    let open = StrategyFile::open(Path::new(file), Load::Map).unwrap();
    let was = layout_of(&open.header).unwrap();
    let mut header = open.header.clone();
    header.game.buckets = new.info().buckets;
    header.tables = Some(new.info().clone());
    if let Some(table) = &mut header.table {
        table.abstraction = new.dir().to_path_buf().into();
    }
    let size = |of: &dyn Fn(u32) -> usize| (0..was.len() as u32).map(|d| header.game.buckets[was.block_street(d)] * of(d) as u64).sum::<u64>();
    (header.info_sets, header.slots) = (size(&|_| 1), size(&|d| was.block_actions(d)));
    layout_of(&header).expect("a header that fits its tree");
    let mut visited = 0u64;
    let groups = |d: u32| &from[was.block_street(d)];
    for d in 0..was.len() as u32 {
        let n = was.block_actions(d);
        open.probs.rows(&was, d, |x| visited += groups(d).iter().filter(|&&g| x[g as usize * n..][..n].iter().any(|&q| q > 0)).count() as u64);
    }
    header.visited = visited;
    let json = serde_json::to_vec(&header).unwrap();
    let mut to = BufWriter::with_capacity(1 << 22, std::fs::File::create(out).unwrap());
    let mut sum = Xxh64::new(0);
    let mut put = |bytes: &[u8]| {
        sum.update(bytes);
        to.write_all(bytes).unwrap();
    };
    put(b"PSBLUEP\n");
    put(&1u32.to_le_bytes());
    put(&(json.len() as u32).to_le_bytes());
    put(&json);
    let mut row: Vec<u8> = vec![];
    for d in 0..was.len() as u32 {
        let n = was.block_actions(d);
        row.clear();
        open.probs.rows(&was, d, |x| groups(d).iter().for_each(|&g| x[g as usize * n..][..n].iter().for_each(|q| row.extend(q.to_le_bytes()))));
        put(&row);
    }
    let sum = sum.finish();
    to.write_all(&sum.to_le_bytes()).unwrap();
    to.flush().unwrap();
    println!("{{\"decisions\":{},\"rows\":{},\"visited\":{visited}}}", was.len(), header.info_sets);
}

//! A stand-in 16-lane leaf table file from a 7-lane one: the same header, nodes and cells,
//! with the nine lanes where both players are biased made up as the sum of the two
//! single-biased lanes less the blueprint lane (`v(s, 0) + v(0, b) - v(0, 0)`). The seven
//! lanes that the 7-lane file holds are copied exactly. The result is the size and layout
//! of the heads-up agent's 16-lane tables (22.2 GB at 200 big blinds), for measuring memory
//! and speed where a 16-lane build doesn't fit (`docs/research/IDEAS.md`, A4): the parts and
//! the file of a build would need 44 GB of disk at once. Never for strength.
//!
//! ```text
//! cargo run --release -p search --example widen_leaf -- --from SEVEN.leaf --out SIXTEEN.leaf
//! ```
//!
//! The input is memory-mapped and the output written a node at a time, so this takes a few
//! megabytes of memory whatever the size of the tables.

use std::collections::HashMap;
use std::io::{BufWriter, Write};
use std::path::PathBuf;
use std::time::Instant;

use search::leaf::{
    lane_of, write_f32s, write_header, LeafTables, LeafValues, BOTH_LANES, CHOICES, MODICUM_LANES,
};

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let opts: HashMap<&str, &str> = args
        .chunks(2)
        .map(|p| {
            (
                p[0].trim_start_matches("--"),
                p.get(1).map_or("", |s| s.as_str()),
            )
        })
        .collect();
    let from = PathBuf::from(opts.get("from").expect("--from SEVEN.leaf"));
    let out = PathBuf::from(opts.get("out").expect("--out SIXTEEN.leaf"));
    let started = Instant::now();
    let seven = LeafTables::map_as(&from, LeafValues::F32).expect("the 7-lane tables open");
    assert_eq!(
        seven.header.lanes, MODICUM_LANES,
        "--from: a 7-lane table file"
    );
    assert!(
        !seven.header.is_raked(),
        "--from: an unraked table file (the rake's shares aren't widened)"
    );
    let mut header = seven.header.clone();
    header.lanes = BOTH_LANES;
    let b = header.buckets;
    let tmp = out.with_extension("tmp");
    let mut w = BufWriter::with_capacity(1 << 22, std::fs::File::create(&tmp).unwrap());
    write_header(&mut w, &header).unwrap();
    let mut values = vec![0f32; BOTH_LANES * b * b];
    for &node in &header.nodes {
        let t = seven.node(node).expect("a node of the header");
        for sb in 0..CHOICES {
            for bb in 0..CHOICES {
                let lane = lane_of(BOTH_LANES, sb, bb).unwrap();
                let row = &mut values[lane * b * b..(lane + 1) * b * b];
                for (cell, v) in row.iter_mut().enumerate() {
                    let at = |l: usize| t.get(cell / b, cell % b, l);
                    *v = match lane_of(MODICUM_LANES, sb, bb) {
                        Some(l) => at(l),
                        None => {
                            at(lane_of(MODICUM_LANES, sb, 0).unwrap())
                                + at(lane_of(MODICUM_LANES, 0, bb).unwrap())
                                - at(0)
                        }
                    };
                }
            }
        }
        write_f32s(&mut w, &values).unwrap();
    }
    w.flush().unwrap();
    w.into_inner().unwrap().sync_all().unwrap();
    std::fs::rename(&tmp, &out).unwrap();
    println!(
        "{}",
        serde_json::json!({"out": out, "nodes": header.nodes.len(), "lanes": BOTH_LANES,
                           "bytes": std::fs::metadata(&out).unwrap().len(),
                           "seconds": started.elapsed().as_secs_f64()})
    );
}

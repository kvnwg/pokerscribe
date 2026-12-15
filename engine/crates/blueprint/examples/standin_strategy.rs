//! A stand-in strategy file: the real game of a spec (its betting tree, buckets, layout and
//! header, so it loads and plays like a trained file of that game, the same size but for a
//! few bytes of header), with made-up probabilities. For measuring memory and speed where the trained file
//! is too large to make (`docs/research/IDEAS.md`, A4: the six-max 5.9 GB file needs 35 GB
//! to train). Never for strength: the numbers are noise. The header says so in `built_by`,
//! with 0 iterations.
//!
//! ```text
//! cargo run --release -p blueprint --example standin_strategy -- --spec SPEC.json --out FILE
//!     [--seed S] [--tables DIR]
//! ```
//!
//! `SPEC.json` is a run's spec, heads-up or table (with `players`), or a trainer config with
//! the spec under `spec`. The file is written as it is made (a block of decision points at a
//! time), so this takes the game's memory and no copy of the file. A table spec with `share`
//! gives a file of the shared game (format 2, a block per storage group), as training would.

use std::collections::HashMap;
use std::fs;
use std::io::{BufWriter, Write};
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use abstraction::xxh64::Xxh64;
use blueprint::file::MAGIC;
use blueprint::{
    build_game, build_table_game, quantize, Buckets, FileGame, GameInfo, Header, Spec, TableSpec,
};

fn mix(mut z: u64) -> u64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// Made-up weights for a stored information set (a block and a bucket): one action usually
/// dominates, as in a trained strategy, and about one in eight sets is left unreached (all
/// zeros).
fn made_up(seed: u64, block: u32, bucket: u64, out: &mut [f64]) {
    let h = mix(seed ^ mix((block as u64) << 20 ^ bucket));
    if h.is_multiple_of(8) {
        out.fill(0.0);
        return;
    }
    let main = (h >> 8) as usize % out.len();
    for (i, w) in out.iter_mut().enumerate() {
        let r = (mix(h ^ i as u64) >> 11) as f64 / (1u64 << 53) as f64;
        *w = if i == main { 2.0 + r * 6.0 } else { r * r };
    }
}

fn write<G: FileGame>(game: &G, mut header: Header, seed: u64, out: &Path) -> std::io::Result<u64> {
    let layout = game.layout();
    header.info_sets = layout.info_sets();
    header.slots = layout.slots();
    let tmp = out.with_extension("tmp");
    let mut w = BufWriter::with_capacity(1 << 22, fs::File::create(&tmp)?);
    let mut hash = Xxh64::new(0);
    let mut put = |w: &mut BufWriter<fs::File>, bytes: &[u8]| -> std::io::Result<()> {
        hash.update(bytes);
        w.write_all(bytes)
    };
    // `visited` is known only once every set is made: count first, the same draws.
    let mut weights = Vec::new();
    let mut visited = 0u64;
    for block in 0..layout.len() as u32 {
        weights.resize(layout.block_actions(block), 0.0);
        for bucket in 0..layout.block_buckets(block) {
            made_up(seed, block, bucket, &mut weights);
            visited += weights.iter().any(|&x| x > 0.0) as u64;
        }
    }
    header.visited = visited;
    let json = serde_json::to_vec(&header)?;
    put(&mut w, MAGIC)?;
    put(&mut w, &header.format.to_le_bytes())?;
    put(&mut w, &(json.len() as u32).to_le_bytes())?;
    put(&mut w, &json)?;
    let (mut q, mut buf) = (Vec::new(), Vec::with_capacity(1 << 20));
    for block in 0..layout.len() as u32 {
        let n = layout.block_actions(block);
        weights.resize(n, 0.0);
        q.resize(n, 0u16);
        for bucket in 0..layout.block_buckets(block) {
            made_up(seed, block, bucket, &mut weights);
            quantize(&weights, &mut q);
            buf.extend(q.iter().flat_map(|x| x.to_le_bytes()));
        }
        if buf.len() >= 1 << 20 {
            put(&mut w, &buf)?;
            buf.clear();
        }
    }
    put(&mut w, &buf)?;
    w.write_all(&hash.finish().to_le_bytes())?;
    w.into_inner().map_err(|e| e.into_error())?.sync_all()?;
    fs::rename(&tmp, out)?;
    Ok(fs::metadata(out)?.len())
}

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
    let spec_path = opts.get("spec").expect("--spec SPEC.json");
    let out = PathBuf::from(opts.get("out").expect("--out FILE"));
    let seed: u64 = opts.get("seed").map_or(1, |s| s.parse().expect("--seed N"));
    let text = fs::read_to_string(spec_path).expect("the spec reads");
    let mut value: serde_json::Value = serde_json::from_str(&text).expect("the spec is JSON");
    if let Some(inner) = value.get("spec") {
        value = inner.clone();
    }
    let table = value.get("players").is_some();
    let started = Instant::now();
    let header =
        |spec: Option<Spec>, table: Option<TableSpec>, buckets: &Buckets, game: GameInfo| Header {
            format: game.format_version(),
            built_by: "blueprint stand-in: made-up numbers, for memory and speed only".into(),
            game,
            spec,
            table,
            tables: Some(buckets.info().clone()),
            info_sets: 0,
            visited: 0,
            slots: 0,
            iterations: 0,
            train_seconds: 0.0,
            post: None,
            snapshots: None,
        };
    let bytes = if table {
        let spec: TableSpec = serde_json::from_value(value).expect("a table spec");
        let dir = opts
            .get("tables")
            .map_or(spec.abstraction.clone(), PathBuf::from);
        let buckets = Arc::new(Buckets::load(&dir).expect("the bucket tables load"));
        let game = build_table_game(&spec, Arc::clone(&buckets)).expect("the game builds");
        let h = header(None, Some(spec.clone()), &buckets, game.game_info());
        write(&game, h, seed, &out)
    } else {
        let spec: Spec = serde_json::from_value(value).expect("a heads-up spec");
        let dir = opts
            .get("tables")
            .map_or(spec.abstraction.clone(), PathBuf::from);
        let buckets = Arc::new(Buckets::load(&dir).expect("the bucket tables load"));
        let game = build_game(&spec, Arc::clone(&buckets)).expect("the game builds");
        let h = header(Some(spec.clone()), None, &buckets, game.game_info());
        write(&game, h, seed, &out)
    }
    .expect("the file writes");
    println!(
        "{}",
        serde_json::json!({"out": out, "bytes": bytes, "seconds": started.elapsed().as_secs_f64(),
                           "peak_resident_bytes": blueprint::peak_resident_bytes()})
    );
}

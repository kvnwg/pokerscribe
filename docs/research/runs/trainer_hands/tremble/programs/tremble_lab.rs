//! LAB, not production code: one training with or without a trembling hand.
//!
//! tremble_lab SPEC.json SEED CHANCE LEAST EXPECTED ROUNDS SECONDS OUT
//!     128 hands a deal. CHANCE 0: nothing trembles. LEAST: `plain`, or the least weight of the corrected form.
//!     EXPECTED rounds only set the discounts, the same for all: the first 27% of them, in 40 steps.
//!     Writes OUT-rounds.bps after ROUNDS rounds (0: not at all) and OUT-time.bps after SECONDS of training,
//!     whichever comes first, and beside each a byte a situation, OUT-*.marks: 0 never touched, 1 touched but
//!     no average, 2 under 8 visits in the average, 3 under 64, 4 under 512, 5 more.
use std::path::Path;
use std::sync::Arc;
use std::time::{Duration, Instant};

use blueprint::{export_streamed, resident_bytes, Buckets, FileGame, RunSpec, TableSpec};
use cfr::{Mccfr, Solver, Tremble};
use serde_json::json;

fn save<G: FileGame + Sync>(s: &Mccfr<G>, spec: &TableSpec, buckets: &Buckets, seconds: f64, base: &str) {
    let e = export_streamed(s, None, Some(spec.clone()), Some(buckets.info().clone()), seconds, Path::new(&format!("{base}.bps")), None).unwrap();
    let layout = s.game().layout();
    let first = layout.first_info_sets();
    let mut marks = vec![0u8; layout.info_sets() as usize];
    let groups = s.dense_layout().unwrap().groups();
    // Of the moves of a situation with an average, by its visits: how many the play of the moment never makes.
    let (mut never, mut moves) = (0.0, 0.0);
    s.for_each_dense_set(0..groups, |key, r, x| {
        let (block, bucket) = ((key % groups as u64) as usize, key / groups as u64);
        let w: f64 = x.iter().sum();
        let touched = w > 0.0 || r.iter().any(|&r| r != 0.0);
        marks[(first[block] + bucket) as usize] = match w {
            _ if !touched => 0,
            w if w <= 0.0 => 1,
            w if w < 8.0 => 2,
            w if w < 64.0 => 3,
            w if w < 512.0 => 4,
            _ => 5,
        };
        if r.iter().any(|&r| r > 0.0) {
            never += w * r.iter().filter(|&&r| r <= 0.0).count() as f64;
            moves += w * r.len() as f64;
        }
    });
    let mut count = [0u64; 6];
    marks.iter().for_each(|&m| count[m as usize] += 1);
    std::fs::write(format!("{base}.marks"), &marks).unwrap();
    println!("{}", json!({"file": base, "rounds": s.iterations(), "seconds": seconds.round(), "situations": count, "visited": e.header.visited, "without_average": e.from_regrets,
        "moves_never_made_now": never / moves, "gb": (resident_bytes().unwrap_or(0) as f64 / 1e7).round() / 100.0}));
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    cfr::huge_pages::set_enabled(false);
    let num = |i: usize| a[i].parse::<f64>().unwrap();
    let mut spec = TableSpec::from_json(&std::fs::read_to_string(&a[0]).unwrap()).unwrap();
    let t = &mut spec.training;
    (t.seed, t.every_hand, t.hands_per_deal) = (num(1) as u64, true, Some(128));
    let interval = num(4) as u64 * 27 / 100 / 40;
    t.linear = Some([interval, 40 * interval]);
    t.check(true).unwrap();
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let game = spec.quicken(spec.build(buckets.clone()).unwrap(), &buckets).unwrap();
    let mut s = spec.solver(game, None).unwrap();
    s.set_tremble((num(2) > 0.0).then(|| Tremble { chance: num(2), corrected: (a[3] != "plain").then(|| num(3)) }));
    let (rounds, until, mut seconds) = (num(5) as u64, num(6), 0.0);
    let (mut by_rounds, mut by_time) = (rounds == 0, false);
    while !(by_rounds && by_time) {
        let t = Instant::now();
        let left = if by_time { 60.0 } else { (until - seconds).min(60.0) };
        s.train_for(if by_rounds { u64::MAX } else { rounds }, Duration::from_secs_f64(left));
        seconds += t.elapsed().as_secs_f64();
        if !by_rounds && s.iterations() >= rounds {
            by_rounds = true;
            save(&s, &spec, &buckets, seconds, &format!("{}-rounds", a[7]));
        }
        if !by_time && seconds >= until - 0.5 {
            by_time = true;
            save(&s, &spec, &buckets, seconds, &format!("{}-time", a[7]));
        }
    }
}

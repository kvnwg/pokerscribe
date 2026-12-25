//! A training whose practice table has weak seats ([`blueprint::WeakSeats`], [`council::population`]). For the lab
//! `docs/research/runs/trainer_hands/weak_seats/`: a lab program, not the trainer of a run.
//!
//! ```text
//! practise SPEC.json SEED KINDS CHANCE EXPECTED ROUNDS SECONDS OUT
//! practise speed SPEC.json SEED KINDS CHANCE,CHANCE,... SECONDS LEGS
//! ```
//!
//! KINDS are the council's letters (`GTDR`), CHANCE each other seat's chance to be weak; with 0 nobody is, and the run is the
//! trainer's own. 128 hands a deal. EXPECTED rounds only set the discounts: the first 27% of them, in 40 steps. It writes OUT-time.bps
//! after SECONDS of training and OUT-rounds.bps after ROUNDS rounds (0: not at all, each of the two). ROUNDS may be several, NAME=N,NAME=N:
//! then each is written as OUT-NAME.bps. Beside each file a byte a situation, OUT-*.marks: 0 never touched, 1 touched but no average,
//! 2 under 8 visits in the average, 3 under 64, 4 under 512, 5 more.
//! `speed`: one solver, and the CHANCEs take turns on it, LEGS times SECONDS each.

use std::path::Path;
use std::sync::Arc;
use std::time::{Duration, Instant};

use blueprint::{export_streamed, resident_bytes, Buckets, FileGame, RunSpec, TableBlueprintGame, TableSpec, WeakSeats};
use cfr::{Mccfr, Solver, Visitors};
use council::population::Population;
use serde_json::json;

type Trainer = Mccfr<TableBlueprintGame>;

fn save(s: &Trainer, spec: &TableSpec, buckets: &Buckets, seconds: f64, base: &str) {
    let path = format!("{base}.bps");
    let e = export_streamed(s, None, Some(spec.clone()), Some(buckets.info().clone()), seconds, Path::new(&path), None).unwrap();
    let layout = s.game().layout();
    let first = layout.first_info_sets();
    let mut marks = vec![0u8; layout.info_sets() as usize];
    let groups = s.dense_layout().unwrap().groups();
    s.for_each_dense_set(0..groups, |key, r, x| {
        let (block, bucket) = ((key % groups as u64) as usize, key / groups as u64);
        let w: f64 = x.iter().sum();
        marks[(first[block] + bucket) as usize] = match w {
            w if w <= 0.0 => r.iter().any(|&r| r != 0.0) as u8,
            w if w < 8.0 => 2,
            w if w < 64.0 => 3,
            w if w < 512.0 => 4,
            _ => 5,
        };
    });
    let mut count = [0u64; 6];
    marks.iter().for_each(|&m| count[m as usize] += 1);
    std::fs::write(format!("{base}.marks"), &marks).unwrap();
    let gb = (resident_bytes().unwrap_or(0) as f64 / 1e7).round() / 100.0;
    println!("{}", json!({"file": base, "rounds": s.iterations(), "seconds": seconds.round(), "situations": count, "visited": e.header.visited, "without_average": e.from_regrets, "gb": gb}));
}

fn weak(kinds: &str, chance: f64, seed: u64) -> Option<Arc<dyn Visitors<TableBlueprintGame>>> {
    (chance > 0.0).then(|| {
        let people = Arc::new(Population::parse(kinds, seed).unwrap());
        Arc::new(WeakSeats::new(people, chance)) as Arc<dyn Visitors<TableBlueprintGame>>
    })
}

fn main() {
    let mut a: Vec<String> = std::env::args().skip(1).collect();
    let speed = a[0] == "speed";
    if speed {
        a.remove(0);
    }
    cfr::huge_pages::set_enabled(false);
    let num = |i: usize| a[i].parse::<f64>().unwrap();
    let mut spec = TableSpec::from_json(&std::fs::read_to_string(&a[0]).unwrap()).unwrap();
    let seed: u64 = a[1].parse().unwrap();
    let t = &mut spec.training;
    (t.seed, t.every_hand, t.hands_per_deal) = (seed, true, Some(128));
    let expected = if speed { 9e6 } else { num(4) };
    let interval = expected as u64 * 27 / 100 / 40;
    t.linear = Some([interval, 40 * interval]);
    t.check(true).unwrap();
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let solver = |chance: f64| {
        let game = spec.quicken(spec.build(buckets.clone()).unwrap(), &buckets).unwrap();
        let mut s = spec.solver(game, None).unwrap();
        s.set_visitors(weak(&a[2], chance, seed));
        s
    };
    if speed {
        let chances: Vec<f64> = a[3].split(',').map(|x| x.parse().unwrap()).collect();
        let mut s = solver(0.0);
        for leg in 0..num(5) as usize {
            for &chance in &chances {
                s.set_visitors(weak(&a[2], chance, seed));
                let (rounds, nodes, t) = (s.iterations(), s.nodes_touched(), Instant::now());
                s.train_for(u64::MAX, Duration::from_secs_f64(num(4)));
                let (n, took) = ((s.iterations() - rounds) as f64, t.elapsed().as_secs_f64());
                let nodes = (s.nodes_touched() - nodes) as f64 / n;
                println!("{}", json!({"kinds": a[2], "chance": chance, "leg": leg, "rounds a second": (n / took).round(), "nodes a round": nodes.round()}));
            }
        }
        return;
    }
    let mut s = solver(num(3));
    let (until, mut seconds) = (num(6), 0.0);
    let stops = a[5].split(',').map(|x| x.split_once('=').unwrap_or(("rounds", x)));
    let mut stops: Vec<(u64, &str)> = stops.map(|(name, n)| (n.parse().expect("ROUNDS"), name)).filter(|x| x.0 > 0).collect();
    stops.sort();
    stops.reverse();
    let mut by_time = until <= 0.0;
    while !(stops.is_empty() && by_time) {
        let t = Instant::now();
        let left = if by_time { 60.0 } else { (until - seconds).min(60.0) };
        s.train_for(stops.last().map_or(u64::MAX, |x| x.0), Duration::from_secs_f64(left));
        seconds += t.elapsed().as_secs_f64();
        while let Some(&(_, name)) = stops.last().filter(|x| s.iterations() >= x.0) {
            stops.pop();
            save(&s, &spec, &buckets, seconds, &format!("{}-{name}", a[7]));
        }
        if !by_time && seconds >= until - 0.5 {
            by_time = true;
            save(&s, &spec, &buckets, seconds, &format!("{}-time", a[7]));
        }
    }
}

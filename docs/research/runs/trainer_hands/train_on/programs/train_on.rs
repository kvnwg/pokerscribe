//! LAB, not production code: can a training go on from a strategy file alone?
//!
//! Numbers files (`.num`) hold, in the layout's order (decision point, card group, action), one 32-bit float an
//! action for the regrets, then one an action for the strategy sums.
//!
//! train_on first SPEC WAY SEED ROUNDS OUT       a training from nothing: OUT.bps and OUT.num. Discounts run for the first 27% in 40 steps
//! train_on shape SPEC OUT.csv                   a line a decision point: street, actions, card groups
//! train_on hold  SPEC X.bps WAY SEED ROUNDS OUT.num  everybody plays X for ROUNDS: what each move would have won more than X's play (as regrets), and
//!                                               X's chances added up at each visit (as sums). Where X has nothing stored it learns from nothing
//! train_on on    SPEC START.num WAY SEED ROUNDS WEIGHT,WEIGHT,... OUT   ROUNDS more from START's regrets, without discounts. A file a WEIGHT:
//!                                               START's sums times WEIGHT plus the new ones, OUT-WEIGHT.bps. LEGS=N: also after each Nth part
//! WAY: `one`, `all`, or a number of hands a deal, as in hands_lab.
use std::io::{Read, Write};
use std::path::Path;
use std::sync::Arc;
use std::time::Instant;

use blueprint::{decode, export_streamed, Buckets, RunSpec, StrategyFile, TableSpec};
use cfr::{Game, Mccfr, Solver};
use serde_json::json;

fn way(mut spec: TableSpec, way: &str, seed: u64, discounts: Option<u64>) -> TableSpec {
    let t = &mut spec.training;
    t.seed = seed;
    t.every_hand = way != "one";
    t.hands_per_deal = way.parse().ok();
    assert!(t.hands_per_deal.is_some() || ["one", "all"].contains(&way), "{way}");
    t.linear = discounts.map(|rounds| [rounds * 27 / 100 / 40, rounds * 27 / 100 / 40 * 40]);
    t.check(true).unwrap();
    spec
}

struct Numbers {
    regrets: Vec<f32>,
    sums: Vec<f32>,
}

impl Numbers {
    fn of<G: Game + Sync>(s: &Mccfr<G>) -> Numbers {
        let (mut regrets, mut sums) = (Vec::new(), Vec::new());
        let groups = s.dense_layout().unwrap().groups();
        s.for_each_dense_set(0..groups, |_, r, x| {
            regrets.extend(r.iter().map(|&x| x as f32));
            sums.extend(x.iter().map(|&x| x as f32));
        });
        assert_eq!(regrets.len(), sums.len());
        Numbers { regrets, sums }
    }
    fn save(&self, path: &str) {
        let mut f = std::io::BufWriter::new(std::fs::File::create(path).unwrap());
        for x in self.regrets.iter().chain(&self.sums) {
            f.write_all(&x.to_le_bytes()).unwrap();
        }
    }
    fn load(path: &str) -> Numbers {
        let mut bytes = Vec::new();
        std::fs::File::open(path).unwrap().read_to_end(&mut bytes).unwrap();
        let mut regrets: Vec<f32> = bytes.chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect();
        let sums = regrets.split_off(regrets.len() / 2);
        Numbers { regrets, sums }
    }
}

/// So large that no regret of a short run moves the play, and small enough for a 64-bit float to count both.
const HOLD: f64 = 1e12;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    cfr::huge_pages::set_enabled(false);
    let spec = TableSpec::from_json(&std::fs::read_to_string(&a[1]).unwrap()).unwrap();
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let num = |i: usize| a[i].parse::<u64>().unwrap();
    let made = |spec: &TableSpec| {
        let game = spec.quicken(spec.build(buckets.clone()).unwrap(), &buckets).unwrap();
        spec.solver(game, None).unwrap()
    };
    let export = |s: &_, spec: &TableSpec, seconds: f64, path: &str| export_streamed(s, None, Some(spec.clone()), Some(buckets.info().clone()), seconds, Path::new(path), None).unwrap();
    let start = Instant::now();
    match a[0].as_str() {
        "first" => {
            let spec = way(spec, &a[2], num(3), Some(num(4)));
            let mut s = made(&spec);
            s.run(num(4));
            let seconds = start.elapsed().as_secs_f64();
            let e = export(&s, &spec, seconds, &format!("{}.bps", a[5]));
            Numbers::of(&s).save(&format!("{}.num", a[5]));
            println!("{}", json!({"file": a[5], "way": a[2], "rounds": s.iterations(), "seconds": seconds.round(), "visited": e.header.visited, "without_average": e.from_regrets}));
        }
        "shape" => {
            let s = made(&way(spec, "all", 1, None));
            let layout = blueprint::FileGame::layout(s.game());
            let mut f = std::io::BufWriter::new(std::fs::File::create(&a[2]).unwrap());
            for b in 0..layout.len() as u32 {
                writeln!(f, "{},{},{}", layout.block_street(b), layout.block_actions(b), layout.block_buckets(b)).unwrap();
            }
        }
        "hold" => {
            let mut spec = way(spec, &a[3], num(4), None);
            spec.training.compact_scale = None;
            spec.training.regret_floor = None;
            let mut s = made(&spec);
            let file = StrategyFile::load(Path::new(&a[2])).unwrap();
            let layout = file.check_game(s.game()).unwrap();
            let groups = s.dense_layout().unwrap().groups();
            let mut play = [0f64; 16];
            let mut held = |key: u64, r: &[f64], f: &mut dyn FnMut(usize, f64)| {
                let at = layout.block_start((key % groups as u64) as u32, key / groups as u64);
                if file.probs[at..at + r.len()].iter().all(|&q| q == 0) {
                    return; // nothing stored: this one learns from nothing meanwhile
                }
                decode(&file.probs[at..at + r.len()], &mut play[..r.len()]);
                (0..r.len()).for_each(|i| f(i, HOLD * play[i]));
            };
            s.edit_dense_sets(0..groups, |key, r, _| held(key, &r.to_vec(), &mut |i, x| r[i] = x));
            s.run(num(5));
            s.edit_dense_sets(0..groups, |key, r, _| held(key, &r.to_vec(), &mut |i, x| r[i] -= x));
            let n = Numbers::of(&s);
            n.save(&a[6]);
            println!("{}", json!({"hold": a[2], "rounds": num(5), "seconds": start.elapsed().as_secs_f64().round(), "largest": n.regrets.iter().fold(0f32, |m, x| m.max(x.abs()))}));
        }
        "on" => {
            let spec = way(spec, &a[3], num(4), None);
            let mut s = made(&spec);
            let from = Numbers::load(&a[2]);
            let groups = s.dense_layout().unwrap().groups();
            let mut at = 0;
            s.edit_dense_sets(0..groups, |_, r, _| {
                r.iter_mut().zip(&from.regrets[at..]).for_each(|(r, &x)| *r = x as f64);
                at += r.len();
            });
            assert_eq!(at, from.regrets.len());
            let legs = std::env::var("LEGS").map_or(1, |x| x.parse::<u64>().unwrap());
            let mut seconds = 0.0;
            for leg in 1..=legs {
                let t = Instant::now();
                s.run(num(5) * leg / legs - s.iterations());
                seconds += t.elapsed().as_secs_f64();
                let mut now = 0.0;
                let mut weigh = |s: &mut Mccfr<_>, w: f64| {
                    let mut at = 0;
                    s.edit_dense_sets(0..groups, |_, _, x| {
                        x.iter_mut().zip(&from.sums[at..]).for_each(|(x, &old)| *x = if w == 0.0 && now == 0.0 { *x } else { (*x + (w - now) * old as f64).max(0.0) });
                        at += x.len();
                    });
                    now = w;
                };
                let kept: Option<Numbers> = (leg < legs).then(|| Numbers::of(&s));
                for w in a[6].split(',') {
                    weigh(&mut s, w.parse().unwrap());
                    let path = if leg == legs { format!("{}-{w}.bps", a[7]) } else { format!("{}-{w}-part{leg}.bps", a[7]) };
                    let e = export(&s, &spec, seconds, &path);
                    println!("{}", json!({"file": path, "rounds": s.iterations(), "seconds": seconds.round(), "visited": e.header.visited, "without_average": e.from_regrets}));
                }
                if let Some(k) = kept {
                    let mut at = 0;
                    s.edit_dense_sets(0..groups, |_, _, x| {
                        x.iter_mut().zip(&k.sums[at..]).for_each(|(x, &old)| *x = old as f64);
                        at += x.len();
                    });
                }
            }
        }
        x => panic!("{x}"),
    }
}

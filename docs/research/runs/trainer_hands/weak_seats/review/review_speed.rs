//! The review's clock: how much of a round the weak seats' own code takes (`sit` and `act`, the model included), and how that
//! goes with the number of threads. `review_speed SPEC.json KINDS CHANCE SECONDS LEGS THREADS`: no weak seats, then with them, in turn.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;
use std::time::{Duration, Instant};

use abstract_game::HandDeal;
use blueprint::{Buckets, FileGame, RunSpec, TableBlueprintGame, TableSpec, WeakSeats};
use cfr::{Rng, Solver, Visiting, Visitors};
use council::population::Population;

static SIT: AtomicU64 = AtomicU64::new(0);
static ACT: AtomicU64 = AtomicU64::new(0);
static ACTS: AtomicU64 = AtomicU64::new(0);

struct Timed(WeakSeats<Population>, bool);
struct Clock(Box<dyn Visiting<TableBlueprintGame>>, bool, [u64; 3]);

impl Visitors<TableBlueprintGame> for Timed {
    fn visiting(&self) -> Box<dyn Visiting<TableBlueprintGame>> {
        Box::new(Clock(Visitors::<TableBlueprintGame>::visiting(&self.0), self.1, [0; 3]))
    }
}

impl Visiting<TableBlueprintGame> for Clock {
    fn sit(&mut self, g: &TableBlueprintGame, d: &HandDeal, p: usize, rng: &mut Rng) -> u16 {
        let t = Instant::now();
        let m = self.0.sit(g, d, p, rng);
        self.2[0] += t.elapsed().as_nanos() as u64;
        if self.1 {
            SIT.fetch_add(self.2[0], Relaxed);
            ACT.fetch_add(self.2[1], Relaxed);
            ACTS.fetch_add(self.2[2], Relaxed);
            self.2 = [0; 3];
        }
        m
    }
    fn act(&mut self, g: &TableBlueprintGame, d: &HandDeal, path: &[u8], id: u32, rng: &mut Rng) -> usize {
        let t = Instant::now();
        let a = self.0.act(g, d, path, id, rng);
        self.2[1] += t.elapsed().as_nanos() as u64;
        self.2[2] += 1;
        a
    }
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    cfr::huge_pages::set_enabled(false);
    let mut spec = TableSpec::from_json(&std::fs::read_to_string(&a[0]).unwrap()).unwrap();
    let (chance, seconds, legs, threads): (f64, f64, usize, usize) =
        (a[2].parse().unwrap(), a[3].parse().unwrap(), a[4].parse().unwrap(), a[5].parse().unwrap());
    let t = &mut spec.training;
    (t.seed, t.every_hand, t.hands_per_deal, t.threads) = (1, true, Some(128), threads);
    t.linear = Some([60_000, 2_400_000]);
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let game = spec.quicken(spec.build(buckets.clone()).unwrap(), &buckets).unwrap();
    let mut s = spec.solver(game, None).unwrap();
    s.train_for(u64::MAX, Duration::from_secs_f64(20.0));
    let people = Arc::new(Population::parse(&a[1], 1).unwrap());
    for leg in 0..legs {
        for c in [0.0, chance] {
            s.set_visitors((c > 0.0).then(|| Arc::new(Timed(WeakSeats::new(people.clone(), c), true)) as Arc<dyn Visitors<_>>));
            [&SIT, &ACT, &ACTS].iter().for_each(|x| x.store(0, Relaxed));
            let (rounds, nodes, t) = (s.iterations(), s.nodes_touched(), Instant::now());
            s.train_for(u64::MAX, Duration::from_secs_f64(seconds));
            let (n, took) = ((s.iterations() - rounds) as f64, t.elapsed().as_secs_f64());
            let nodes = (s.nodes_touched() - nodes) as f64 / n;
            let core = took * threads as f64 * 1e9 / n;
            let [sit, act, acts] = [&SIT, &ACT, &ACTS].map(|x| x.load(Relaxed) as f64 / n);
            println!(
                "{threads} threads, leg {leg}, chance {c}: {:.0} rounds a second; {:.0} us of a core a round; {nodes:.0} nodes; sit {:.1} us, act {:.1} us in {acts:.0} calls ({:.0} ns each): {:.1}% of the round",
                n / took, core / 1e3, sit / 1e3, act / 1e3, act / acts.max(1.0), 100.0 * (sit + act) / core
            );
        }
    }
}

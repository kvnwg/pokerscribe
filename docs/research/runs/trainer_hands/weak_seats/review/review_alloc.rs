//! The review's count of memory requests: how many a weak player's decision makes, by kind.
//! `review_alloc SPEC.json`.
use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use abstract_game::HandDeal;
use blueprint::{Buckets, RunSpec, TableBlueprintGame, TableSpec, WeakSeats};
use cfr::{After, HandGame, Rng, Visitors};
use council::population::Population;

struct Count;
static ASKED: AtomicU64 = AtomicU64::new(0);
unsafe impl GlobalAlloc for Count {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        ASKED.fetch_add(1, Relaxed);
        System.alloc(l)
    }
    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
        System.dealloc(p, l)
    }
    unsafe fn realloc(&self, p: *mut u8, l: Layout, n: usize) -> *mut u8 {
        ASKED.fetch_add(1, Relaxed);
        System.realloc(p, l, n)
    }
}
#[global_allocator]
static A: Count = Count;

fn main() {
    let spec = TableSpec::from_json(&std::fs::read_to_string(std::env::args().nth(1).unwrap()).unwrap()).unwrap();
    let buckets = Arc::new(Buckets::load(spec.abstraction()).unwrap());
    let game: TableBlueprintGame = spec.build(buckets).unwrap();
    println!("a hand's state is {} bytes", std::mem::size_of::<nlhe::State>());
    for kind in ["G", "T", "D", "R"] {
        let seats = WeakSeats::new(Arc::new(Population::parse(kind, 1).unwrap()), 1.0);
        let mut v = Visitors::<TableBlueprintGame>::visiting(&seats);
        let (mut rng, mut deal) = (Rng::new(4), HandDeal::default());
        let (mut asked, mut acts, mut deepest) = (0, 0u64, 0);
        for round in 0..30_000 {
            let me = round % 6;
            HandGame::deal_others(&game, &mut deal, me, &mut rng);
            v.sit(&game, &deal, me, &mut rng);
            let (mut path, mut at) = (Vec::with_capacity(64), game.first());
            loop {
                let p = game.point(at);
                let a = if p.seat as usize == me {
                    rng.below(p.actions as usize)
                } else {
                    let before = ASKED.load(Relaxed);
                    let a = v.act(&game, &deal, &path, at, &mut rng);
                    if round > 3_000 {
                        asked += ASKED.load(Relaxed) - before;
                        acts += 1;
                    }
                    a
                };
                path.push(a as u8);
                deepest = deepest.max(path.len());
                match game.after(at, a) {
                    After::Point(n) => at = n,
                    After::End(_) => break,
                }
            }
        }
        println!("{kind}: {asked} memory requests in {acts} decisions, longest line {deepest}");
    }
}

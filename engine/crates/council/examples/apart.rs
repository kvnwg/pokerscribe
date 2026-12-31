//! How different are the players of a kind of model? The first step of `docs/research/runs/council/drawn_types/README.md`.
//!
//! ```text
//! apart [--hands 4000] [--seed 1322102] [--threads 4]
//! ```
//!
//! Six people of the doubles' smooth crowd, who play as recorded people do, play hands among themselves. At each of their decisions every model says how often it would fold, check, call
//! and raise there with that very hand. So each spot counts as often as it comes up. Two models differ by the share of moves that one would make otherwise than the other: half
//! the sum of the four differences, in moves of 100. No file is needed, and nobody is priced.

use std::collections::HashMap;

use arena::mix;
use council::cards::{Starts, HANDS};
use council::doubles::Doubles;
use council::models::{drawn_types, library, Boards, Kind, Model, OpenBook, Smooth, CROWD};
use council::practice::Practice;
use council::spot::{Did, Seen};
use nlhe::{Action, Config, State};
use rayon::prelude::*;

const DIDS: [Did; 4] = [Did::Fold, Did::Check, Did::Call, Did::Raise];

/// What a model would do at `s` with the hand that the player to act holds.
fn does(model: &Model, s: &State, boards: &Boards) -> [f64; 4] {
    let held = Starts::get().at(s.hole_cards(s.current_player().expect("somebody is to act")));
    let all = DIDS.map(|did| {
        let mut weights = vec![1.0; HANDS];
        let o = Seen { did, ..Seen::new(s, Action::Check) };
        let legal = s.legal_actions();
        let may = match did {
            Did::Fold => !legal.check,
            Did::Check => legal.check,
            Did::Call => !legal.check,
            Did::Raise => legal.raise.is_some(),
        };
        if may {
            model.weigh(boards, &o, &mut weights);
        }
        if may { weights[held] } else { 0.0 }
    });
    let sum: f64 = all.iter().sum();
    all.map(|x| x / sum)
}

fn main() {
    let mut args: HashMap<String, String> = HashMap::new();
    let mut words = std::env::args().skip(1);
    while let Some(key) = words.next() {
        args.insert(key.trim_start_matches("--").into(), words.next().unwrap_or_else(|| panic!("{key} needs a value")));
    }
    let number = |key: &str, usual: u64| args.get(key).map_or(usual, |x| x.parse().unwrap_or_else(|_| panic!("--{key}: a number")));
    let (hands, seed) = (number("hands", 4_000), number("seed", 1_322_102));
    rayon::ThreadPoolBuilder::new().num_threads(number("threads", 4) as usize).build_global().expect("a thread pool");
    let [types, doubles] = [Kind::Learned, Kind::Doubles].map(|kind| library(&[kind], 1, None).remove(0));
    let smooth: Vec<Model> = doubles.iter().map(|m| m.clone().with_smooth(Smooth { large: false, crowd: 0 })).collect();
    // By their places: 16 types (8 of each file), 16 drawn ones, D's rows, D's smooth crowd.
    let all: Vec<Model> = types.into_iter().chain(drawn_types()).chain(doubles).chain(smooth).collect();
    assert_eq!(all.len(), 64);
    let net = Doubles::from_bytes(include_bytes!("../data/doubles.bin")).expect("the file in the repo is whole");
    let people = std::sync::Arc::new(net.peopled(Smooth { large: false, crowd: 0 }.people()));
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let n = all.len();
    // By street before or after the flop: decisions, and by pair the differences.
    let zero = || (vec![0u64; 2], vec![vec![0f64; n * n]; 2]);
    let (count, apart) = (0..hands)
        .into_par_iter()
        .fold(zero, |(mut count, mut apart), hand| {
            let mut s = State::from_seed(&game, mix(seed, hand));
            let mut boards = Boards::default();
            let mut turn = 0;
            while let Some(p) = s.current_player() {
                boards.see(s.board());
                let part = !s.board().is_empty() as usize;
                let does: Vec<[f64; 4]> = all.iter().map(|m| does(m, &s, &boards)).collect();
                count[part] += 1;
                for a in 0..n {
                    for b in 0..a {
                        apart[part][a * n + b] += 50.0 * (0..4).map(|k| (does[a][k] - does[b][k]).abs()).sum::<f64>();
                    }
                }
                let who = (mix(seed ^ 1, hand * 6 + p as u64) % CROWD as u64) as usize;
                let action = Practice::Double(std::sync::Arc::clone(&people), who).act(&s, mix(mix(seed ^ 2, hand), turn));
                s.apply(action).expect("a legal move");
                turn += 1;
            }
            (count, apart)
        })
        .reduce(zero, |(mut a, mut x), (b, y)| {
            a.iter_mut().zip(b).for_each(|(a, b)| *a += b);
            x.iter_mut().zip(y).for_each(|(x, y)| x.iter_mut().zip(y).for_each(|(x, y)| *x += y));
            (a, x)
        });
    println!("{hands} hands, {} decisions before the flop and {} after it. Moves of 100 that two models would make otherwise.", count[0], count[1]);
    let sets: [(&str, std::ops::Range<usize>); 6] = [("T today, small stakes", 0..8), ("T today, bigger stakes", 8..16), ("T today, all 16", 0..16), ("T drawn", 16..32), ("D today, the rows", 32..48), ("D smooth", 48..64)];
    for (name, parts) in [("all decisions", vec![0, 1]), ("before the flop", vec![0]), ("after the flop", vec![1])] {
        let of = |a: usize, b: usize| {
            let at = a.max(b) * n + a.min(b);
            parts.iter().map(|&k| apart[k][at]).sum::<f64>() / parts.iter().map(|&k| count[k]).sum::<u64>() as f64
        };
        println!("\n== {name}\n{:26}{:>9}{:>9}{:>9}{:>9}{:>22}{:>22}", "", "mean", "median", "least", "most", "nearest other, mean", "different players");
        for (what, who) in &sets {
            let mut pairs: Vec<f64> = who.clone().flat_map(|a| (who.start..a).map(move |b| (a, b))).map(|(a, b)| of(a, b)).collect();
            pairs.sort_by(f64::total_cmp);
            let near = who.clone().map(|a| who.clone().filter(|b| *b != a).map(|b| of(a, b)).fold(f64::MAX, f64::min)).sum::<f64>() / who.len() as f64;
            // Whoever is less than one move of 100 from somebody already counted is no other player.
            let mut kept: Vec<usize> = vec![];
            who.clone().for_each(|a| if kept.iter().all(|b| of(a, *b) >= 1.0) { kept.push(a) });
            println!("{what:26}{:9.2}{:9.2}{:9.2}{:9.2}{near:22.2}{:22}", pairs.iter().sum::<f64>() / pairs.len() as f64, pairs[pairs.len() / 2], pairs[0], pairs[pairs.len() - 1], kept.len());
        }
        let to = |a: &std::ops::Range<usize>, b: &std::ops::Range<usize>| a.clone().map(|x| b.clone().map(|y| of(x, y)).fold(f64::MAX, f64::min)).sum::<f64>() / a.len() as f64;
        println!("to the nearest of D's rows: T today {:.2}, T drawn {:.2}, D smooth {:.2}. From D's rows to the nearest of T today {:.2}, of T drawn {:.2}.", to(&(0..16), &(32..48)), to(&(16..32), &(32..48)), to(&(48..64), &(32..48)), to(&(32..48), &(0..16)), to(&(32..48), &(16..32)));
        if parts.len() == 2 {
            for (file, from) in [("small stakes", 0), ("bigger stakes", 8)] {
                println!("T today, {file}, type by type:");
                (0..8).for_each(|a| println!("   {a}: {}", (0..8).map(|b| format!("{:6.2}", if a == b { 0.0 } else { of(from + a, from + b) })).collect::<String>()));
            }
        }
    }
}

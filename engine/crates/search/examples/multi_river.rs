//! The multiway solver's convergence on a river subgame (Phase 8b, S3b): exact NashConv
//! (as a share of the pot) as iterations double, for two and three players, as the search
//! README reports it.
//!
//! ```text
//! cargo run --release -p search --example multi_river -- [players] [hands] [seed] [threads] [batch]
//! ```

use std::time::Instant;

use abstract_game::{Menus, Size};
use cfr::Rng;
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Config, Street};
use search::multi::game::round_start;
use search::multi::{exact, DepthRule, ExactHands, MultiSettings, MultiSolve, MultiSpot};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let arg = |i: usize, d: u64| args.get(i).map_or(d, |s| s.parse().unwrap());
    let players = arg(1, 3) as usize;
    let hands = arg(2, 50) as usize;
    let seed = arg(3, 1);
    let threads = arg(4, 4) as usize;
    let batch = arg(5, 64) as usize;
    let board: Vec<Card> = "Kh 8d 5c Qs 2h"
        .split_whitespace()
        .map(|s| parse_card(s).unwrap())
        .collect();
    let config = Config::new(&vec![10_000; players], 50, 100, 0, 0).unwrap();
    let mut actions = if players == 2 {
        vec![Action::RaiseTo(300), Action::Call]
    } else {
        let mut a = vec![Action::Call; players - 1];
        a.push(Action::Check);
        a
    };
    while round_start(&config, &actions).street() != Street::River {
        actions.push(Action::Check);
    }
    let start = round_start(&config, &actions);
    let ranges: Vec<Vec<f64>> = (0..players)
        .map(|k| {
            let mask = card_mask(&board);
            let mut rng = Rng::new(seed * 1000 + k as u64);
            let mut w = vec![0.0; NUM_COMBOS];
            let mut placed = 0;
            while placed < hands {
                let c = rng.below(NUM_COMBOS);
                let [a, b] = combo_cards(c);
                if mask & ((1 << a) | (1 << b)) != 0 || w[c] > 0.0 {
                    continue;
                }
                w[c] = 0.05 + rng.next_f64();
                placed += 1;
            }
            w
        })
        .collect();
    use Size::*;
    let later = vec![vec![Pot(0.5), Pot(1.0)], vec![AllIn], vec![]];
    let menus = Menus {
        streets: [vec![vec![Times(2.5)]], later.clone(), later.clone(), later],
        limp: true,
    };
    let spot = MultiSpot {
        start: &start,
        board: &board,
        ranges: ranges.iter().map(|r| Some(&r[..])).collect(),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let settings = MultiSettings {
        threads,
        batch,
        seed,
        prune: 0.0,
        linear_until: match std::env::var("UNTIL").ok() {
            Some(u) if u == "none" => None,
            Some(u) => Some(u.parse().unwrap()),
            None => Some(u64::MAX),
        },
        ..MultiSettings::default()
    };
    let mut solve = MultiSolve::new(&spot, &menus, ExactHands, &settings).unwrap();
    let t = Instant::now();
    let mut line = format!(
        "{players} players, {hands} hands each, seed {seed}, batch {batch}, {} decision points:",
        solve.tree().decisions()
    );
    let mut target = 25_600;
    let last: u64 = std::env::var("LAST").map_or(6_553_600, |s| s.parse().unwrap());
    while target <= last {
        solve.run(target - solve.iterations());
        let r = exact(solve.game(), &solve.average_policy());
        line += &format!(" {}:{:.2e}", target, r.nash_conv_share());
        target *= 4;
    }
    println!("{line} ({:.1} s)", t.elapsed().as_secs_f64());
}

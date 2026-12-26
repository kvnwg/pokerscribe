//! Is the quick bot's answer for every hand the sealed bot's answer for the hand it holds?
//!
//! `same-as-sealed GROUPS FILE HANDS`: hands played at random, half by the bot's own moves and half by any bet. At each
//! decision the sealed bot's own code (its files, compiled in unchanged) is asked for the hand held, the quick bot for all.
//! From this folder: `cargo run --release -- ~/quick/groups200.bin ~/quick/sealed.bin 6000`, three minutes on one core.
#![allow(dead_code, unused_imports)]
#[path = "../../../../week_bot/bot/src/bot.rs"]
mod bot;
#[path = "../../../../week_bot/bot/src/cards.rs"]
mod cards;
#[path = "../../../../week_bot/bot/src/game.rs"]
mod game;
#[path = "../../../../week_bot/bot/src/groups.rs"]
mod groups;
#[path = "../../../../week_bot/bot/src/river.rs"]
mod river;
#[path = "../../../../week_bot/bot/src/train.rs"]
mod train;

use std::collections::BTreeMap;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (sealed, ours) = (bot::Brain::load(&a[0], &a[1]), quick::brain::Brain::load(&a[0], &a[1]).unwrap());
    let mut r = cards::Rng::new(99);
    let mut found: BTreeMap<String, (u64, f64, f64, u64, f64)> = BTreeMap::new();
    for _ in 0..a[2].parse::<u64>().unwrap() {
        let deal = train::Deal::new(&sealed.t, &mut r);
        let mut h = game::Hand::new([game::STACK; 6]);
        let mut played: Vec<game::Act> = vec![];
        let wild = r.below(2) == 0;
        while !h.over {
            let i = h.actor as usize;
            let board = &deal.board[..[0, 3, 4, 5][h.street as usize]];
            let seen = bot::Seen { stacks: [game::STACK; 6], hole: deal.hole[i], board, played: &played };
            let (theirs, from) = sealed.decide(&seen, bot::BEST);
            let act = |a: &game::Act| match *a { game::Act::Fold => quick::game::Act::Fold, game::Act::Call => quick::game::Act::Call, game::Act::To(x) => quick::game::Act::To(x) };
            let moves: Vec<_> = played.iter().map(act).collect();
            let t = std::time::Instant::now();
            let every = ours.every(&quick::brain::Seen { stacks: [game::STACK; 6], board, played: &moves }, quick::brain::BEST);
            let ms = t.elapsed().as_secs_f64() * 1e3;
            let (x, y) = (deal.hole[i][0].max(deal.hole[i][1]) as usize, deal.hole[i][0].min(deal.hole[i][1]) as usize);
            let mine = &every.chances[x * (x - 1) / 2 + y];
            let mut apart = 0.0;
            for (k, m) in every.moves.iter().enumerate() {
                let p: f32 = theirs.iter().filter(|t| act(&t.0) == *m).map(|t| t.1).sum();
                apart += (p - mine[k]).abs() as f64 / 2.0;
            }
            apart += theirs.iter().filter(|t| !every.moves.contains(&act(&t.0))).map(|t| t.1 as f64 / 2.0).sum::<f64>();
            // a hand that the sealed bot lifts to two percent before it solves
            let mut lifted = "";
            if from == "river" {
                let mut g = game::Hand::new([game::STACK; 6]);
                let mut n = 0;
                while g.street < 3 { g.apply(played[n]); n += 1; }
                let first = g.actor as usize;
                let second = (0..6).find(|&j| j != first && g.folded >> j & 1 == 0).unwrap();
                let w = sealed.ranges(&seen, n, [first, second]);
                if w[usize::from(i == second)][x * (x - 1) / 2 + y] < 0.02 { lifted = ", hardly ever here"; }
            }
            let e = found.entry(format!("{} {from}{lifted}", h.street)).or_default();
            *e = (e.0 + 1, e.1 + apart, e.2.max(apart), e.3 + u64::from(apart > 0.001), e.4 + ms);
            let mut u = r.f();
            let mut own = theirs[0].0;
            for (a, p) in &theirs { if *p > 0.0 { own = *a; u -= p; if u < 0.0 { break; } } }
            let a = match (if wild { r.below(12) } else { 0 }, h.raise_range()) {
                (0..=5, _) => own,
                (6 | 7, Some((lo, hi))) => game::Act::To(if r.below(4) == 0 { hi } else { lo + r.below(((hi - lo) / 5 + 1) as usize) as i32 }),
                _ => game::Act::Call,
            };
            played.push(a);
            h.apply(a);
        }
    }
    println!("street, where the sealed bot's answer comes from: decisions, mean distance of the two mixes, the largest, how many apart by more than 0.001, ms for every hand");
    for (k, (n, sum, top, off, ms)) in found {
        println!("{k}: {n}, {:.6}, {top:.4}, {off}, {:.2}", sum / n as f64, ms / n as f64);
    }
}

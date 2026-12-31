//! How long whole bots (`both:COUNCIL|SEARCHER`) think about a move at a table of six, each asked at the same decisions with notes of its own
//! (`docs/research/runs/pieces/README.md`).
//!
//! ```text
//! whole_clock OTHER SESSIONS SEED THINKS_FROM BOT [BOT...]
//! ```
//!
//! Five of OTHER, any name that says its chances, sit with the first BOT, whose moves are played, 300 hands a session, the button going round. Up to hand THINKS_FROM of a session nobody
//! thinks: the notes grow. Only the chances are timed, from the decision handed over to the answer; opening isn't in it, nor what is done between two hands. They are asked in
//! turn, each time another one first, on the threads of `RAYON_NUM_THREADS`. Printed for each bot: the decisions after the flop, by how many came to the street, and in seconds the middle, the 95th and 99th of a hundred
//! (nearest rank) and the slowest; the same for those that took a hundredth of a second or more; and how often the thinking was in the high gear.

use std::sync::Arc;
use std::time::Instant;

use arena::{mix, View};
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, State, Street};
use search::both::Seated;

const HANDS: u64 = 300;

fn draw(chances: &[(Action, f64)], u: f64) -> Action {
    let mut left = u * chances.iter().map(|x| x.1).sum::<f64>();
    chances.iter().find(|x| { left -= x.1; left <= 0.0 }).unwrap_or(&chances[0]).0
}

fn line(what: &str, mut s: Vec<f64>) {
    s.sort_by(f64::total_cmp);
    let rank = |share: f64| s[((share * s.len() as f64).ceil() as usize).clamp(1, s.len()) - 1];
    if s.is_empty() {
        return println!("  {what:<28} none");
    }
    println!("  {what:<28} {:>6}: {:7.2} {:7.2} {:7.2} {:7.2}", s.len(), rank(0.5), rank(0.95), rank(0.99), s[s.len() - 1]);
}

fn main() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (Some(other), true) = (a.first(), a.len() >= 5) else { return Err("whole_clock OTHER SESSIONS SEED THINKS_FROM BOT [BOT...]".into()) };
    let [sessions, seed, from] = [1, 2, 3].map(|i| a[i].parse::<u64>().expect("a number"));
    let five = search::agents::strategy(other)?.strategy;
    let bots = a[4..].iter().map(|name| search::agents::both_named(name, 0).ok_or(format!("{name}: a both: name"))?).collect::<Result<Vec<_>, String>>()?;
    let mut times: Vec<Vec<(Street, u32, f64)>> = vec![vec![]; bots.len()];
    let mut gears = vec![[0; 2]; bots.len()];
    let ids = [0, 1, 2, 3, 4, 5];
    for session in 0..sessions {
        let mut seated: Vec<Seated> = bots.iter().map(|b| Seated::new(Arc::clone(b))).collect();
        seated.iter_mut().for_each(|b| b.begin_session(session));
        for hand in 0..HANDS {
            let deal = mix(mix(seed, session), hand);
            let mut state = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, hand as usize % 6).expect("a table"), deal);
            let begin = View::new(&state, 0, hand).with_ids(&ids);
            seated.iter_mut().for_each(|b| b.begin_hand(&begin));
            let (mut began, mut k) = (0, 0);
            while let Some(seat) = state.current_player() {
                if PublicState::new(&state).history().last().is_none_or(|m| m.street != state.street()) {
                    began = state.active_mask().count_ones();
                }
                k += 1;
                let unit = (mix(deal, k) >> 11) as f64 / (1u64 << 53) as f64;
                let action = if seat == 0 {
                    let view = View::new(&state, 0, hand).with_ids(&ids);
                    let mut said = vec![vec![]; seated.len()];
                    for i in 0..seated.len() {
                        let i = (i + k as usize + hand as usize) % seated.len();
                        if hand < from {
                            said[i] = seated[i].without_thinking(&view);
                            continue;
                        }
                        let (before, start) = (search::gears::asked(), Instant::now());
                        said[i] = seated[i].chances(&view).0;
                        let took = start.elapsed().as_secs_f64();
                        let after = search::gears::asked();
                        (0..2).for_each(|g| gears[i][g] += after[g] - before[g]);
                        if state.street() != Street::Preflop {
                            times[i].push((state.street(), began, took));
                        }
                    }
                    draw(&said[0], unit)
                } else {
                    let mut p = ActionProbs::new();
                    five.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut p);
                    p.sample(unit).expect("a move")
                };
                state.apply(action).map_err(|e| format!("{e:?}"))?;
            }
            let net = state.payouts(&nlhe::EvalRanker).expect("it is over")[0];
            let end = View::finished(&state, 0, hand, net).with_ids(&ids);
            seated.iter_mut().for_each(|b| b.end_hand(&end));
        }
        eprintln!("session {} of {sessions}", session + 1);
    }
    for (i, times) in times.iter().enumerate() {
        println!("BOT {}: seconds a decision, how many: middle, 95 and 99 of 100, slowest; high gear in {} of {}", i + 1, gears[i][1], gears[i][0]);
        let of = |keep: &dyn Fn(&(Street, u32, f64)) -> bool| times.iter().filter(|x| keep(x)).map(|x| x.2).collect::<Vec<_>>();
        line("all after the flop", of(&|_| true));
        line("all that took 0.01 or more", of(&|x| x.2 >= 0.01));
        for (word, street) in [("flop", Street::Flop), ("turn", Street::Turn), ("river", Street::River)] {
            line(&format!("{word}, begun by two"), of(&|x| x.0 == street && x.1 == 2 && x.2 >= 0.01));
            line(&format!("{word}, by three and more"), of(&|x| x.0 == street && x.1 > 2 && x.2 >= 0.01));
        }
    }
    Ok(())
}

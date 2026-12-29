//! Are leaf values worked out on the spot (`search::live`) what the strategy really wins from there?
//!
//! ```text
//! live_check --name NAME [--spots 40] [--pairs 4000] [--how 490/2/c200] [--seed 1318951] [--street turn|river]
//! ```
//!
//! NAME (`blueprint:FILE?...` or the outside bot's `plcp:FILE?...`) plays hands in all six seats. Where the turn (or the river) starts with two players, two other hands
//! are dealt many times, and the hand is played to its end by the strategy itself, move by move, as at a table. What the player out of position gets of the pot is
//! compared with the leaf value for the same two hands: over all of them, and by fifths of the leaf value. Both should be the same.

use std::collections::HashMap;

use lbr::{ActionProbs, EvalRanker, PublicState, Strategy};
use nlhe::{Card, Config, Rng, State, Street};
use rayon::prelude::*;
use search::cards::{card_mask, combo_cards, NUM_COMBOS};
use search::live::How;
use search::street::pot_seats;

fn unit(rng: &mut Rng) -> f64 {
    rng.next_u64() as f64 / 2f64.powi(64)
}

fn step(strategy: &dyn Strategy, state: &mut State, rng: &mut Rng) {
    let seat = state.current_player().expect("someone is to act");
    let mut probs = ActionProbs::new();
    strategy.action_probs(&PublicState::new(state), state.hole_cards(seat), &mut probs);
    let mut left = unit(rng) * probs.total();
    let mut action = probs.as_slice()[0].0;
    for &(a, p) in probs.as_slice().iter().filter(|x| x.1 > 0.0) {
        action = a;
        if left < p {
            break;
        }
        left -= p;
    }
    state.apply(action).expect("a legal move");
}

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let o: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let number = |k: &str, d: usize| o.get(k).map_or(d, |v| v.parse().expect("a number"));
    let opened = search::agents::strategy(o["name"])?;
    let (strategy, leaves) = (opened.strategy, opened.leaves.ok_or("this strategy has no leaf values on the spot")?);
    let how = How::parse(o.get("how").unwrap_or(&"490/2/c200"))?;
    let (seed, pairs) = (number("seed", 1_318_951) as u64, number("pairs", 4000));
    let street = if o.get("street") == Some(&"river") { Street::River } else { Street::Turn };
    let mut rows: Vec<(f64, f64)> = Vec::new();
    let mut by_spot: Vec<f64> = Vec::new();
    let (mut spots, mut none, mut deal) = (0, 0, 0);
    while spots < number("spots", 40) {
        deal += 1;
        let config = Config::new(&[10_000; 6], 50, 100, 0, deal as usize % 6).expect("a table");
        let mut rng = Rng::new(seed.wrapping_mul(1_000_003) + deal);
        let mut state = State::from_seed(&config, rng.next_u64());
        while !state.is_terminal() && state.street() < street {
            step(&*strategy, &mut state, &mut rng);
        }
        if state.is_terminal() || (0..6).filter(|&s| !state.is_folded(s)).count() != 2 {
            continue;
        }
        spots += 1;
        let on: Vec<Card> = state.board()[..if street == Street::Turn { 3 } else { 4 }].to_vec();
        let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & card_mask(&on) == 0).collect();
        let values = leaves.values(&how, &on, [&live, &live], &[&state], [4, 4]);
        let Some(table) = &values.tables[0] else {
            none += 1;
            continue;
        };
        let seats = pot_seats(&state);
        let (committed, pot) = (state.committed()[seats[0]] as f64, state.pot() as f64);
        let mine: Vec<(f64, f64)> = (0..pairs)
            .into_par_iter()
            .map(|k| {
                let mut rng = Rng::new((seed ^ deal << 32).wrapping_mul(0x9e37_79b9_7f4a_7c15) ^ (k as u64 + 1).wrapping_mul(0xbf58_476d_1ce4_e5b9));
                let mut pick = |n: usize| (unit(&mut rng) * n as f64) as usize;
                let (i, j) = loop {
                    let (i, j) = (pick(live.len()), pick(live.len()));
                    if card_mask(&combo_cards(live[i])) & card_mask(&combo_cards(live[j])) == 0 {
                        break (i, j);
                    }
                };
                let mut deal = *state.deal();
                (deal.hole[seats[0]], deal.hole[seats[1]]) = (combo_cards(live[i]), combo_cards(live[j]));
                let mut used = card_mask(&on) | card_mask(&deal.hole[seats[0]]) | card_mask(&deal.hole[seats[1]]);
                // The folded hands' cards may come again: nobody knows them here either.
                let mut free = (0..52).filter(|&c| used >> c & 1 == 0);
                for (s, hole) in deal.hole.iter_mut().enumerate().take(6).filter(|(s, _)| !seats.contains(s)) {
                    let _ = s;
                    *hole = [free.next().unwrap(), free.next().unwrap()];
                }
                for slot in &mut deal.board[on.len()..] {
                    *slot = loop {
                        let c = pick(52) as Card;
                        if used >> c & 1 == 0 {
                            break c;
                        }
                    };
                    used |= 1 << *slot;
                }
                // A folded hand may not hold a card of the new board: give it others.
                let mut free = (0..52).filter(|&c| used >> c & 1 == 0);
                for s in (0..6).filter(|s| !seats.contains(s)) {
                    deal.hole[s] = [free.next().unwrap(), free.next().unwrap()];
                }
                let mut hand = state.with_deal(deal).expect("different cards");
                while !hand.is_terminal() {
                    step(&*strategy, &mut hand, &mut rng);
                }
                let net = hand.payouts(&EvalRanker).expect("the hand is over")[seats[0]] as f64;
                let cell = values.classes[0][i] as usize * values.sizes[1] + values.classes[1][j] as usize;
                (table[cell * 16] as f64, (net + committed) / pot)
            })
            .collect();
        by_spot.push(mine.iter().map(|x| x.1 - x.0).sum::<f64>() / pairs as f64);
        rows.extend(mine);
    }
    let mean = |v: &[f64]| {
        let (n, m) = (v.len() as f64, v.iter().sum::<f64>() / v.len() as f64);
        (m, (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0).max(1.0) / n).sqrt())
    };
    println!("{} spots, {none} without values; how {}", spots, how.name());
    let (m, e) = mean(&by_spot);
    println!("played minus leaf value, % of the pot, a spot the unit: {:+.2} ± {:.2}", 100.0 * m, 100.0 * e);
    rows.sort_by(|a, b| a.0.total_cmp(&b.0));
    for part in rows.chunks(rows.len().div_ceil(5)) {
        let (v, (p, e)) = (part.iter().map(|x| x.0).sum::<f64>() / part.len() as f64, mean(&part.iter().map(|x| x.1).collect::<Vec<_>>()));
        println!("  leaf value {:6.1} %   played {:6.1} ± {:.1} %", 100.0 * v, 100.0 * p, 100.0 * e);
    }
    Ok(())
}

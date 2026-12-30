//! Decisions on the flop and the turn that began with three or more players in: how often they come, how big the pots are, and what our file leaves
//! there (`docs/research/runs/three_in/README.md`).
//!
//! ```text
//! three_in --file blueprint:FILE --others blueprint:FILE2 --seed N [--first 0] [--hands 1000] [--threads 4]
//!      [--draws 4000]                                            play-outs a move, 0: none
//!      [--judge 5000] [--boards 400] [--with 300,3000] [--every 1] [--street 1|2]   a solve of so many iterations as the judge, on every so-manieth decision (of the flop, of the turn)
//! ```
//!
//! The file sits in seat 0 with the button going round, the others' strategy in the five other seats. A JSON line for every such decision of seat 0.
//!
//! - **`most`: what somebody who knew the others exactly could win more there.** The others' hands are drawn as they really can be (their own
//!   strategy's chances of all they did), the board and the rest of the hand too, the same for every move, with the file in seat 0 from there on. The
//!   best move of one half of the draws, paid by the other half, less the file's mix (`most`), and the best move of all draws paid by the same
//!   ones (`seen`): the first is too small on average, the second too large. In big blinds. Summed over decisions this bounds what any bot could
//!   win more by thinking there (the performance difference lemma, `exam::forks`), but for one thing: a bot that plays otherwise comes to other
//!   places a little more or less often.
//! - **`lost`: given up against a long solve**, by the solver of the yardstick (`search::yardstick`), in chips a decision over all hands the file can
//!   hold there: by the long solve itself, by the file, and by solves of `--with` iterations.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use lbr::{combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Config, Deal, EvalRanker, Rng, State, Street};
use rayon::prelude::*;
use search::cards::mix;
use search::real::{board_at, config, rebuild, street_start};
use search::yardstick::{Settings, Yardstick};
use serde_json::json;

const HERO: usize = 0;
const PLAYERS: usize = 6;
type Shared = Arc<dyn Strategy + Send + Sync>;

/// One hand of a strategy's own, drawn by its chances.
fn plays(who: &Shared, state: &State, seat: usize, rng: &mut Rng, probs: &mut ActionProbs) -> Action {
    probs.clear();
    who.action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
    probs.sample(unit(rng)).expect("somebody decides")
}

fn unit(rng: &mut Rng) -> f64 {
    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// By seat: every hand's chance to do what the seat did, summed up as it goes.
fn hands(state: &State, others: &Shared) -> Vec<Vec<f64>> {
    let all: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let public = PublicState::new(state);
    let mut at = rebuild(&config(&public), &[], state.board());
    let mut out = vec![vec![1.0; NUM_COMBOS]; PLAYERS];
    for m in state.history() {
        let seat = m.seat as usize;
        if seat != HERO {
            // Only hands that the board leaves are asked for.
            let board = at.board().to_vec();
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| out[seat][c] > 0.0 && !all[c].iter().any(|x| board.contains(x))).collect();
            let list: Vec<[Card; 2]> = live.iter().map(|&c| all[c]).collect();
            let mut p = vec![0.0; list.len()];
            others.action_prob_for_range(&PublicState::new(&at), m.action, &list, &mut p);
            let mut next = vec![0.0; NUM_COMBOS];
            live.iter().zip(&p).for_each(|(&c, p)| next[c] = out[seat][c] * p);
            out[seat] = next;
        }
        at.apply(m.action).expect("it was played");
    }
    out.iter().map(|w| w.iter().scan(0.0, |s, &x| { *s += x; Some(*s) }).collect()).collect()
}

/// Every move's worth over the draws of each half, in chips, all moves on the same draws.
fn worths(state: &State, file: &Shared, others: &Shared, moves: &[Action], draws: usize, seed: u64) -> [Vec<f64>; 2] {
    let sums = hands(state, others);
    let (board, own) = (state.board(), state.hole_cards(HERO));
    let known = board.len();
    let mut rng = Rng::new(seed);
    let mut out = [vec![0.0; moves.len()], vec![0.0; moves.len()]];
    let mut probs = ActionProbs::new();
    let cfg = config(&PublicState::new(state));
    for d in 0..draws {
        let mut hole = [own; PLAYERS];
        let deal = 'again: loop {
            let mut used = board.iter().chain(&own).fold(0u64, |u, &c| u | 1 << c);
            for seat in 1..PLAYERS {
                let x = unit(&mut rng) * sums[seat][NUM_COMBOS - 1];
                let hand = combo_cards(sums[seat].partition_point(|&s| s <= x).min(NUM_COMBOS - 1));
                let mask = 1u64 << hand[0] | 1 << hand[1];
                if used & mask != 0 {
                    continue 'again;
                }
                used |= mask;
                hole[seat] = hand;
            }
            let mut five = [0; 5];
            five[..known].copy_from_slice(board);
            for c in &mut five[known..] {
                *c = loop {
                    let x = (unit(&mut rng) * 52.0) as Card;
                    if used & 1 << x == 0 {
                        used |= 1 << x;
                        break x;
                    }
                };
            }
            break Deal::new(&hole, five).expect("no card twice");
        };
        let mut start = State::new(&cfg, deal).expect("a table");
        state.history().iter().for_each(|m| start.apply(m.action).expect("it was played"));
        let again = rng.next_u64();
        for (a, &action) in moves.iter().enumerate() {
            let (mut s, mut rng) = (start.clone(), Rng::new(again));
            s.apply(action).expect("a move of its own");
            while let Some(seat) = s.current_player() {
                let action = plays(if seat == HERO { file } else { others }, &s, seat, &mut rng, &mut probs);
                s.apply(action).expect("a move");
            }
            out[d % 2][a] += s.payouts(&EvalRanker).expect("over")[HERO] as f64;
        }
    }
    out.iter_mut().for_each(|v| v.iter_mut().for_each(|x| *x /= (draws / 2) as f64));
    out
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = args.chunks_exact(2).map(|x| (x[0].as_str(), x[1].as_str())).collect();
    let number = |k: &str, d: u64| args.get(k).map_or(Ok(d), |v| v.parse::<u64>().map_err(|_| format!("{k} {v}: a number")));
    let need = |k: &str| args.get(k).copied().ok_or(format!("{k} is missing"));
    let file = search::agents::strategy(need("--file")?)?;
    let others: Shared = search::agents::strategy(need("--others")?)?.strategy;
    let table = file.table.clone().ok_or("--file: a table strategy file")?;
    let file: Shared = file.strategy;
    let (seed, first, count) = (need("--seed")?.parse::<u64>().map_err(|_| "--seed")?, number("--first", 0)?, number("--hands", 1000)?);
    let (draws, judge, boards, every) = (number("--draws", 4000)? as usize & !1, number("--judge", 0)?, number("--boards", 400)? as u32, number("--every", 1)?);
    let only = args.get("--street").map(|x| x.parse::<u64>().map_err(|_| "--street: 1, the flop, or 2, the turn")).transpose()?;
    let bot = |n: u64| Yardstick::new(Arc::clone(&table), Settings::parse(&format!("two=off&before=0&many={n}/{n}/0")).expect("settings"));
    let judge = (judge > 0).then(|| bot(judge));
    let with: Vec<_> = args.get("--with").map_or(vec![], |x| x.split(',').map(|n| bot(n.parse().expect("--with: numbers"))).collect());
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", 4)? as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (0..count as usize).into_par_iter().with_max_len(1).map(|i| first + i as u64).for_each(|hand| {
            let button = (hand % PLAYERS as u64) as usize;
            let cfg = Config::new(&[10_000; PLAYERS], 50, 100, 0, button).expect("a table");
            let mut state = State::from_seed(&cfg, mix(mix(seed) ^ hand));
            let (mut rng, mut probs) = (Rng::new(mix(mix(seed ^ 0x7468_7265) ^ hand)), ActionProbs::new());
            let mut nth = 0u64;
            while let Some(seat) = state.current_player() {
                let public = PublicState::new(&state);
                let street = state.street();
                if seat == HERO && matches!(street, Street::Flop | Street::Turn) {
                    let from = street_start(state.history(), street);
                    let began = rebuild(&cfg, &state.history()[..from], board_at(state.board(), street));
                    let players = began.active_mask().count_ones();
                    if players > 2 {
                        nth += 1;
                        let clock = Instant::now();
                        probs.clear();
                        file.action_probs(&public, state.hole_cards(HERO), &mut probs);
                        // All the moves of the file's menu here, also those that it never makes with this hand.
                        let mut menu = Vec::new();
                        table.game().menus().actions(&state, &mut menu);
                        let mut mine: Vec<(Action, f64)> = probs.as_slice().to_vec();
                        for a in menu {
                            if mine.iter().all(|m| m.0 != a) && state.legal_actions().allows(a) {
                                mine.push((a, 0.0));
                            }
                        }
                        let moves: Vec<Action> = mine.iter().map(|x| x.0).collect();
                        let mut line = json!({"hand": hand, "street": street.index(), "players": players, "left": state.active_mask().count_ones(),
                            "pot": state.pot() as f64 / 100.0, "facing": (state.max_bet() - state.bets()[HERO]) as f64 / 100.0, "moves": moves.len()});
                        if draws > 0 && moves.len() > 1 {
                            let v = worths(&state, &file, &others, &moves, draws, mix(mix(seed ^ 0x6472_6177) ^ hand) ^ nth);
                            let best = |v: &[f64]| (0..v.len()).max_by(|&a, &b| v[a].total_cmp(&v[b])).expect("a move");
                            let plays = |v: &[f64]| mine.iter().zip(v).map(|(m, v)| m.1 * v).sum::<f64>();
                            let both: Vec<f64> = v[0].iter().zip(&v[1]).map(|(a, b)| (a + b) / 2.0).collect();
                            let most = (0..2).map(|h| v[1 - h][best(&v[h])] - plays(&v[1 - h])).sum::<f64>() / 2.0;
                            line["most"] = json!(most / 100.0);
                            line["seen"] = json!((both[best(&both)] - plays(&both)) / 100.0);
                        }
                        if let Some(j) = judge.as_ref().filter(|_| mix(hand ^ nth << 40) % every == 0 && only.is_none_or(|s| s == street.index() as u64)) {
                            if let Some(x) = j.judge(&public, boards, &with.iter().collect::<Vec<_>>()) {
                                line["lost"] = json!(x.lost.iter().map(|v| v / 100.0).collect::<Vec<_>>());
                                line["solve_ms"] = json!(x.ms);
                            }
                        }
                        line["ms"] = json!(clock.elapsed().as_secs_f64() * 1000.0);
                        println!("{line}");
                    }
                }
                let action = plays(if seat == HERO { &file } else { &others }, &state, seat, &mut rng, &mut probs);
                state.apply(action).expect("a move");
            }
        });
    });
    println!("{}", json!({"first": first, "hands": count, "done": true}));
    Ok(())
}

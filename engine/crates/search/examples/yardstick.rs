//! Looks at the yardstick (`search::yardstick`) at work, on practice hands. $0.
//!
//!   yardstick clock NAME HANDS SEED [strange]   NAME (a yardstick: name) in all six seats: its solves by street and players, their time and
//!                                       size. `strange`: before the flop every first raise is 1.7 times as big, so that it thinks there too
//!   yardstick settle STREET PLAYERS SEED LONG RARE,RARE.. MS,MS..   spots of a big pot, solved for so many milliseconds with rare lines followed
//!                                       every time (0) or now and then: how far the average is from that of LONG iterations with every line, in
//!                                       chances moved a decision, by how often the decision comes up. The first line: another LONG solve
use std::collections::BTreeMap;
use std::time::Instant;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Rng, State, Street};
use search::cards::mix;
use search::multi::tree::{Kind, MultiTree};
use search::real::board_at;
use search::yardstick::beyond::Beyond;
use search::yardstick::seat::Solved;
use search::yardstick::solver::{How, Solver, Strategy as Solve};

fn unit(seed: u64) -> f64 {
    (Rng::new(seed).next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// Chances moved between two solves' averages, a decision, by how often it comes up in the second.
fn apart(tree: &MultiTree, ranges: &[Vec<f64>], a: &Solve, b: &Solve) -> f64 {
    let (mut sum, mut all) = (0.0, 0.0);
    // Each seat's chances to be here with each hand, and how often the others are.
    let mut todo = vec![(0u32, ranges.to_vec())];
    while let Some((id, reach)) = todo.pop() {
        let node = tree.node(id);
        if node.kind != Kind::Decision {
            continue;
        }
        let (seat, n) = (node.seat as usize, tree.actions(id).count());
        let others: f64 = reach.iter().enumerate().filter(|(s, r)| *s != seat && r.iter().any(|&x| x > 0.0)).map(|(_, r)| r.iter().sum::<f64>()).product();
        let mut next = vec![vec![0.0; reach[seat].len()]; n];
        for (c, &w) in reach[seat].iter().enumerate().filter(|x| *x.1 > 0.0) {
            let (Some(p), Some(q)) = (a.row(id, seat, c), b.row(id, seat, c)) else { continue };
            sum += others * w * 0.5 * p.iter().zip(&q).map(|(p, q)| (p - q).abs()).sum::<f64>();
            all += others * w;
            (0..n).for_each(|i| next[i][c] = w * q[i]);
        }
        for (i, mine) in next.into_iter().enumerate() {
            let mut reach = reach.clone();
            reach[seat] = mine;
            todo.push((tree.child(id, i), reach));
        }
    }
    sum / all
}

fn settle(args: &[String]) -> Result<(), String> {
    let [street, players, seed, long, rares, marks] = args else { return Err("settle STREET PLAYERS SEED LONG RARES MS".into()) };
    let list = |t: &str| t.split(',').map(|x| x.parse::<f64>().map_err(|e| format!("{x}: {e}"))).collect::<Result<Vec<f64>, _>>();
    let (players, seed, long): (usize, u64, u32) = (players.parse().unwrap(), seed.parse().unwrap(), long.parse().unwrap());
    let base = std::env::var("BIG").map_err(|_| "BIG: the file's full name")?;
    let (bot, _) = search::agents::yardstick_reader(&format!("yardstick:many=1/1/1&before=1&live=4/2/s8&live-turn=4/2/s8&stop=0.1@{base}")).unwrap()?;
    let street = [Street::Preflop, Street::Flop, Street::Turn, Street::River][["preflop", "flop", "turn", "river"].iter().position(|x| x == street).ok_or("STREET")?];
    let mut probs = ActionProbs::new();
    for deal in 0.. {
        let own = mix(mix(seed) ^ deal);
        let config = Config::new(&[10_000; 6], 50, 100, 0, deal as usize % 6).map_err(|e| format!("{e:?}"))?;
        let mut state = State::from_seed(&config, own);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if state.street() == street && bot.thinks(&public) && (street == Street::Preflop || state.active_mask().count_ones() as usize == players) {
                let Some(solved) = bot.solved(&public, street, state.history().len()) else { break };
                let Solved::More(more) = &*solved else { break };
                if more.tree.state(0).active_mask().count_ones() as usize != players {
                    break;
                }
                let ranges = bot.ranges(&public, street);
                let by_seat: Vec<Vec<f64>> = (0..6).map(|s| if state.is_folded(s) && more.tree.state(0).is_folded(s) { vec![0.0; 1326] } else { ranges.seat(s).to_vec() }).collect();
                let board = board_at(public.board(), street);
                let solver = |rare: f64, seed: u64| {
                    let seats = (0..6).filter(|&s| !more.tree.state(0).is_folded(s)).collect();
                    let beyond = (more.tree.leaves() > 0).then(|| Beyond::new(&*bot.file, more.tree.root_committed(), seats));
                    Solver::new(&more.tree, board, &by_seat, bot.file.game().bucketer(), beyond, How { iterations: long, prune: 0.001, rare: rare as f32, seed }).expect("a solve")
                };
                let mut s = solver(0.0, 1);
                s.run();
                let truth = s.strategy(true);
                let mut s = solver(0.0, 2);
                s.run();
                println!("{} decisions, {} leaves; another {long} iterations: {:.4} apart", more.tree.decisions(), more.tree.leaves(), apart(&more.tree, &by_seat, &s.strategy(true), &truth));
                for rare in list(rares)? {
                    let (mut s, mut spent) = (solver(rare, 3), 0.0);
                    for &mark in &list(marks)? {
                        while spent < mark {
                            let clock = Instant::now();
                            s.iterate();
                            spent += clock.elapsed().as_secs_f64() * 1000.0;
                        }
                        println!("  rare {rare}, {mark} ms: {} iterations, average {:.4} apart, last {:.4}", s.iterations(), apart(&more.tree, &by_seat, &s.strategy(true), &truth), apart(&more.tree, &by_seat, &s.strategy(false), &truth));
                    }
                }
                return Ok(());
            }
            probs.clear();
            bot.file.action_probs(&public, state.hole_cards(seat), &mut probs);
            let action = match probs.sample(unit(mix(own ^ state.history().len() as u64))).expect("a move") {
                Action::RaiseTo(to) if street == Street::Preflop && state.max_bet() == state.big_blind() => Action::RaiseTo((to as f64 * 1.7) as u32),
                a => a,
            };
            state.apply(action).expect("legal");
        }
    }
    Ok(())
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.first().is_some_and(|m| m == "settle") {
        return settle(&args[1..]);
    }
    let [mode, name, hands, seed, rest @ ..] = &args[..] else { return Err("clock NAME HANDS SEED [strange]".into()) };
    let strange = rest.first().is_some_and(|x| x == "strange");
    assert_eq!(mode, "clock");
    let (bot, _) = search::agents::yardstick_reader(name).ok_or("a yardstick: name")??;
    let (hands, seed): (u64, u64) = (hands.parse().map_err(|_| "HANDS")?, seed.parse().map_err(|_| "SEED")?);
    let from = Instant::now();
    // By street and players in the pot: solves, ms, the longest, decision points, leaves.
    let mut seen: BTreeMap<(usize, usize), [f64; 5]> = BTreeMap::new();
    let mut probs = ActionProbs::new();
    for deal in 0..hands {
        let own = mix(mix(seed) ^ deal);
        let config = Config::new(&[10_000; 6], 50, 100, 0, deal as usize % 6).map_err(|e| format!("{e:?}"))?;
        let mut state = State::from_seed(&config, own);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            probs.clear();
            let before = bot.counts();
            let clock = Instant::now();
            bot.action_probs(&public, state.hole_cards(seat), &mut probs);
            let ms = clock.elapsed().as_secs_f64() * 1000.0;
            if bot.counts().solves != before.solves {
                let s = bot.solved(&public, state.street(), state.history().len()).ok_or("a solve")?;
                let (players, size) = match &*s {
                    Solved::Two(s) => (2, [s.tree.decisions(), s.table_leaves + s.equity_leaves]),
                    Solved::More(s) => (s.tree.state(0).active_mask().count_ones() as usize, [s.tree.decisions(), s.tree.leaves()]),
                };
                let e = seen.entry((state.street().index(), players)).or_default();
                *e = [e[0] + 1.0, e[1] + ms, e[2].max(ms), e[3] + size[0] as f64, e[4] + size[1] as f64];
            }
            let action = match probs.sample(unit(mix(own ^ state.history().len() as u64))).expect("a move") {
                Action::RaiseTo(to) if strange && state.street() == Street::Preflop && state.max_bet() == state.big_blind() => Action::RaiseTo((to as f64 * 1.7) as u32),
                a => a,
            };
            state.apply(action).expect("legal");
        }
    }
    let all = from.elapsed().as_secs_f64();
    println!("{hands} hands in {all:.1} s, {:.2} s a hand", all / hands as f64);
    for ((street, players), e) in seen {
        let name = [Street::Preflop, Street::Flop, Street::Turn, Street::River][street];
        println!("{name:?} {players}: {} solves, {:.0} ms each, longest {:.0}, {:.0} decision points, {:.0} leaves", e[0], e[1] / e[0], e[2], e[3] / e[0], e[4] / e[0]);
    }
    println!("{:?}", bot.counts());
    Ok(())
}

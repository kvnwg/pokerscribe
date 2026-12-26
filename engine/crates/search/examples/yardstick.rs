//! Looks at the yardstick (`search::yardstick`) at work, on practice hands. $0.
//!
//!   yardstick clock NAME HANDS SEED     NAME (a yardstick: name) in all six seats: its solves by street and players, their time and size
//!   yardstick judge NAME SPOTS SEED MS,MS..   flops and turns of two players that NAME's hands come to, solved two ways for the same time:
//!                                       every later move of the other player walked, or one of them drawn. What a perfect opponent wins from
//!                                       both players together over the pot itself, as a share of it, by the average and by the last iteration. All rivers
//!                                       after a turn; after a flop, every turn card with four rivers.
use std::collections::BTreeMap;
use std::time::Instant;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Card, Config, Rng, State, Street};
use search::cards::mix;
use search::real::board_at;
use search::yardstick::solver::{How, Solver};

fn unit(seed: u64) -> f64 {
    (Rng::new(seed).next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// Boards of five cards that can follow: all of them after a turn, 49 turn cards with four rivers each after a flop.
fn boards(known: &[Card], seed: u64) -> Vec<[Card; 5]> {
    let mut out = vec![];
    let free = |b: &[Card]| (0..52).filter(|c| !b.contains(c)).collect::<Vec<Card>>();
    if known.len() == 4 {
        return free(known).iter().map(|&r| [known[0], known[1], known[2], known[3], r]).collect();
    }
    for t in free(known) {
        let mut rivers = free(&[known, &[t]].concat());
        for i in 0..4 {
            let j = i + (mix(seed ^ (t as u64) << 8 ^ i as u64) % (rivers.len() - i) as u64) as usize;
            rivers.swap(i, j);
            out.push([known[0], known[1], known[2], t, rivers[i]]);
        }
    }
    out
}

fn judge(name: &str, spots: usize, seed: u64, marks: &[f64]) -> Result<(), String> {
    let (bot, _) = search::agents::yardstick_reader(name).ok_or("a yardstick: name")??;
    // The spots: the first flops and turns of two players in the hands.
    let mut found: [Vec<State>; 2] = Default::default();
    let mut probs = ActionProbs::new();
    for deal in 0.. {
        if found.iter().all(|f| f.len() >= spots) {
            break;
        }
        let own = mix(mix(seed) ^ deal);
        let config = Config::new(&[10_000; 6], 50, 100, 0, deal as usize % 6).map_err(|e| format!("{e:?}"))?;
        let mut state = State::from_seed(&config, own);
        while let Some(seat) = state.current_player() {
            let (street, starts) = (state.street(), state.history().last().is_none_or(|m| m.street != state.street()));
            if starts && matches!(street, Street::Flop | Street::Turn) && state.active_mask().count_ones() == 2 {
                let f = &mut found[street.index() - 1];
                if f.len() < spots {
                    f.push(state.clone());
                }
            }
            probs.clear();
            bot.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
            state.apply(probs.sample(unit(mix(own ^ state.history().len() as u64))).expect("a move")).expect("legal");
        }
    }
    let jobs: Vec<State> = found.into_iter().flatten().collect();
    let next = std::sync::atomic::AtomicUsize::new(0);
    // By street, way and mark: iterations, the average's share and the last iteration's, by spot.
    let rows = std::sync::Mutex::new(BTreeMap::<(usize, usize, usize), Vec<[f64; 3]>>::new());
    std::thread::scope(|scope| {
        for _ in 0..4 {
            scope.spawn(|| loop {
                let i = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                let Some(state) = jobs.get(i) else { break };
                let public = PublicState::new(state);
                let street = state.street();
                let Some(solved) = bot.solved(&public, street, state.history().len()) else { continue };
                let ranges = bot.ranges(&public, street);
                let by_seat: Vec<Vec<f64>> = (0..6).map(|s| ranges.seat(s).to_vec()).collect();
                let board = board_at(public.board(), street);
                let boards = boards(board, mix(seed ^ i as u64));
                let pot: u32 = state.committed().iter().sum();
                for way in 0..2 {
                    let how = How { iterations: 1, prune: 0.001, draw_later: way == 1, seed: i as u64 };
                    let Some(mut s) = Solver::new(&solved.tree, board, &by_seat, bot.file.game().bucketer(), None, how) else { continue };
                    let mut spent = 0.0;
                    for (m, &mark) in marks.iter().enumerate() {
                        while spent < mark {
                            let clock = Instant::now();
                            s.iterate();
                            spent += clock.elapsed().as_secs_f64() * 1000.0;
                        }
                        let share = |s: &mut Solver<'_>, average| (0..2).map(|k| s.best(k, &boards, average)).sum::<f64>() / pot as f64 - 1.0;
                        let row = [s.iterations() as f64, share(&mut s, true), share(&mut s, false)];
                        rows.lock().unwrap().entry((street.index(), way, m)).or_default().push(row);
                    }
                }
            });
        }
    });
    for ((street, way, m), rows) in rows.into_inner().unwrap() {
        let n = rows.len() as f64;
        let mean = |k: usize| rows.iter().map(|r| r[k]).sum::<f64>() / n;
        let (street, way) = (["", "flop", "turn"][street], ["all walked", "one drawn "][way]);
        println!("{street} {way} {:6.0} ms: {n} spots, {:6.0} iterations, average {:6.2}% of the pot, last {:6.2}%", marks[m], mean(0), 100.0 * mean(1), 100.0 * mean(2));
    }
    Ok(())
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if let [mode, name, spots, seed, marks] = &args[..] {
        assert_eq!(mode, "judge");
        let marks: Vec<f64> = marks.split(',').map(|m| m.parse().map_err(|_| "MS")).collect::<Result<_, _>>()?;
        return judge(name, spots.parse().map_err(|_| "SPOTS")?, seed.parse().map_err(|_| "SEED")?, &marks);
    }
    let [mode, name, hands, seed] = &args[..] else { return Err("clock NAME HANDS SEED".into()) };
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
                let root = s.tree.state(0).active_mask().count_ones() as usize;
                let e = seen.entry((state.street().index(), root)).or_default();
                *e = [e[0] + 1.0, e[1] + ms, e[2].max(ms), e[3] + s.tree.decisions() as f64, e[4] + s.tree.leaves() as f64];
            }
            state.apply(probs.sample(unit(mix(own ^ state.history().len() as u64))).expect("a move")).expect("legal");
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

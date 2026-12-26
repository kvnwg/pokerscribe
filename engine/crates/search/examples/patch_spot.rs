//! At one line before the flop: what one way to play wins more than a file there, by the moves that differ, against others who play
//! from the start (so they hold what they would bring). A check of the patch's trainer by plain play-outs.
//! `patch_spot --file NAME --arm NAME --others NAME --line 0,200 [--deals 1000000] [--seed 1] [--show 12]`; `--others` may be
//! `foreign:FILE|PATCH`: the trainer's own foreign players (`patch_make --foreign-out`) with FILE after the flop.
//! The file plays on after the move. Figures in big blinds for each time the line comes up.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{class_name, preflop_class};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, EvalRanker, State, Street};
use rayon::prelude::*;
use search::patch::Patch;

struct Foreign {
    file: Arc<dyn Strategy + Send + Sync>,
    patch: Patch,
}

impl Strategy for Foreign {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let line: Vec<u16> = public.history().iter().map(|m| match m.action { Action::Fold => 0, Action::RaiseTo(x) => x as u16, _ => 1 }).collect();
        if let (Street::Preflop, Some(a)) = (public.street(), self.patch.lines.get(&line)) {
            let n = a.actions.len();
            let row = &a.chances[preflop_class(hole) as usize * n..][..n];
            if row.iter().any(|&p| p > 0.0) {
                let all: f32 = row.iter().sum();
                for (&x, &p) in a.actions.iter().zip(row).filter(|x| *x.1 > 0.0) {
                    let x = if x == Action::Call && public.legal_actions().check { Action::Check } else { x };
                    out.push(x, f64::from(p / all));
                }
                return;
            }
        }
        self.file.action_probs(public, hole, out)
    }
}

fn open(name: &str) -> Result<Arc<dyn Strategy + Send + Sync>, String> {
    match name.strip_prefix("foreign:") {
        Some(rest) => {
            let (file, patch) = rest.rsplit_once('|').ok_or("foreign:FILE|PATCH")?;
            Ok(Arc::new(Foreign { file: search::agents::strategy(file)?.strategy, patch: Patch::load(patch.as_ref()).map_err(|e| e.to_string())? }))
        }
        None => Ok(search::agents::strategy(name)?.strategy),
    }
}

const MOVES: [&str; 4] = ["fold", "call", "raise", "all in"];

fn kind(a: Action) -> usize {
    match a {
        Action::Fold => 0,
        Action::RaiseTo(10_000) => 3,
        Action::RaiseTo(_) => 2,
        _ => 1,
    }
}

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let number = |key: &str, usual: u64| args.get(key).map_or(usual, |x| x.replace('_', "").parse().expect("a number"));
    let (file, arm, others) = (open(args["--file"])?, open(args["--arm"])?, open(args["--others"])?);
    let line: Vec<u32> = args["--line"].split(',').map(|w| w.parse().expect("a number")).collect();
    let (deals, seed) = (number("--deals", 1_000_000), number("--seed", 1));
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let me = {
        let mut state = State::from_seed(&config, seed);
        for &w in &line {
            let action = match w { 0 => Action::Fold, 1 if state.legal_actions().check => Action::Check, 1 => Action::Call, x => Action::RaiseTo(x) };
            state.apply(action).map_err(|e| format!("--line: {e:?}"))?;
        }
        state.current_player().ok_or("--line: nobody is to act")?
    };
    // By class and move: weight, weight x how much more often the arm makes it, that x its value, and the square of the hand's whole gain.
    type Sums = Vec<[[f64; 3]; 4]>;
    let (sums, [n, gain, squares]) = (0..deals)
        .into_par_iter()
        .fold(
            || (vec![[[0.0; 3]; 4]; 169] as Sums, [0.0; 3]),
            |(mut sums, mut all), d| {
                let own = arena::mix(seed, d);
                let mut state = State::from_seed(&config, own);
                let (mut probs, mut weight) = (ActionProbs::new(), 1.0);
                for &w in &line {
                    let seat = state.current_player().expect("a line before the flop");
                    let action = match w { 0 => Action::Fold, 1 if state.legal_actions().check => Action::Check, 1 => Action::Call, x => Action::RaiseTo(x) };
                    probs.clear();
                    let who = if seat == me { &file } else { &others };
                    who.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
                    weight *= probs.prob(action);
                    if weight == 0.0 {
                        return (sums, all);
                    }
                    state.apply(action).unwrap();
                }
                let hole = state.hole_cards(me);
                let mut mixes: [Vec<(Action, f64)>; 2] = [vec![], vec![]];
                for (mix, s) in mixes.iter_mut().zip([&arm, &file]) {
                    probs.clear();
                    s.action_probs(&PublicState::new(&state), hole, &mut probs);
                    mix.extend(probs.as_slice());
                }
                let moves: Vec<Action> = mixes[1].iter().chain(&mixes[0]).map(|x| x.0).collect();
                let cell = &mut sums[preflop_class(hole) as usize];
                let (mut done, mut whole) = (vec![], 0.0);
                for m in moves {
                    if done.contains(&m) {
                        continue;
                    }
                    done.push(m);
                    let often = |i: usize| mixes[i].iter().filter(|x| x.0 == m).map(|x| x.1).sum::<f64>();
                    let more = often(0) - often(1);
                    let c = &mut cell[kind(m)];
                    c[0] += weight * often(1);
                    c[1] += weight * more;
                    if more == 0.0 {
                        continue;
                    }
                    let mut s = state.clone();
                    s.apply(m).unwrap();
                    while let Some(seat) = s.current_player().filter(|_| !s.is_folded(me)) {
                        probs.clear();
                        let who = if seat == me { &file } else { &others };
                        who.action_probs(&PublicState::new(&s), s.hole_cards(seat), &mut probs);
                        let u = (arena::mix(arena::mix(own, 7 + seat as u64), s.history().len() as u64) >> 11) as f64 / (1u64 << 53) as f64;
                        s.apply(probs.sample(u).unwrap()).unwrap();
                    }
                    let v = if s.is_folded(me) { -(s.committed()[me] as f64) } else { s.payouts(&EvalRanker).unwrap()[me] as f64 };
                    // Against a fold here.
                    let v = (v + state.committed()[me] as f64) / 100.0;
                    c[2] += weight * more * v;
                    whole += more * v;
                }
                all[0] += weight;
                all[1] += weight * whole;
                all[2] += (weight * whole).powi(2);
                (sums, all)
            },
        )
        .reduce(
            || (vec![[[0.0; 3]; 4]; 169], [0.0; 3]),
            |(mut a, mut x), (b, y)| {
                a.iter_mut().flatten().flatten().zip(b.iter().flatten().flatten()).for_each(|(p, q)| *p += q);
                x.iter_mut().zip(y).for_each(|(p, q)| *p += q);
                (a, x)
            },
        );
    println!("line {:?}: comes up {:.1} times in 1,000 hands; the arm wins {:+.3} ± {:.3} more each time", line, 1000.0 * n / deals as f64, gain / n, squares.sqrt() / n);
    for (k, name) in MOVES.iter().enumerate() {
        let t = |i: usize| sums.iter().map(|c| c[k][i]).sum::<f64>();
        println!("  {name:7} the file {:5.1}%, the arm {:+5.1}% more; that brings {:+.3}", 100.0 * t(0) / n, 100.0 * t(1) / n, t(2) / n);
    }
    let mut order: Vec<(f64, usize)> = sums.iter().enumerate().map(|(c, x)| (x.iter().map(|m| m[2]).sum::<f64>() / n, c)).collect();
    order.sort_by(|a, b| a.0.total_cmp(&b.0));
    let show = number("--show", 12) as usize;
    let text = |x: &(f64, usize)| {
        let c = &sums[x.1];
        let held: f64 = c.iter().map(|m| m[0]).sum();
        let more: Vec<String> = MOVES.iter().zip(c).filter(|m| m.1[1].abs() > 0.02 * held).map(|(w, m)| format!("{w} {:+.0}%", 100.0 * m[1] / held)).collect();
        format!("{} {:+.3} ({})", class_name(x.1 as u8), x.0, more.join(", "))
    };
    println!("  worst: {}", order[..show].iter().map(text).collect::<Vec<_>>().join("; "));
    println!("  best:  {}", order[169 - show..].iter().rev().map(text).collect::<Vec<_>>().join("; "));
    Ok(())
}

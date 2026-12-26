//! What each move is worth at one line before the flop, for some hands, in chips: a check of the patch's trainer by plain play-outs.
//! `patch_value --hero NAME --others NAME[;NAME...] --line 200 --hands ATo,76s [--deals 200000] [--seed 1]`; NAME may be
//! `foreign:FILE|PATCH`: the trainer's own foreign players (`--foreign-out`) with FILE after the flop.
//! The others play from the start, so they hold what they would bring here. The hero makes the move, then plays as its name does.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{class_name, preflop_class, Offers};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, EvalRanker, Rng, State, Street};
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

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let number = |key: &str, usual: u64| args.get(key).map_or(usual, |x| x.replace('_', "").parse().expect("a number"));
    let hero = open(args["--hero"])?;
    let others = args["--others"].split(';').map(open).collect::<Result<Vec<_>, _>>()?;
    let line: Vec<u32> = args["--line"].split(',').map(|w| w.parse().expect("a number")).collect();
    let (deals, seed) = (number("--deals", 200_000), number("--seed", 1));
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let menus = blueprint::table_menus("six-mwi")?;
    let me = (3 + line.len()) % 6;
    for (o, five) in others.iter().enumerate() {
        for hand in args["--hands"].split(',') {
            let class = (0..169u8).find(|&c| class_name(c) == hand).ok_or(format!("{hand}: no such hand"))?;
            // For each move: how often, chips, squares; and what happened next: everybody folds, somebody raises again, a flop.
            let sums = (0..deals).into_par_iter().map(|d| {
                let mut out = vec![[0.0f64; 6]; 5];
                let own = arena::mix(arena::mix(seed, class as u64), d);
                let mut rng = Rng::new(own);
                let mut state = State::from_seed(&config, own);
                let suit = |r: &mut Rng, not: u64| loop { let s = r.next_u64() % 4; if s != not { break s; } };
                let (a, b) = ((class / 13) as u64, (class % 13) as u64);
                let (hi, lo) = (12 - a.min(b), 12 - a.max(b));
                let s1 = suit(&mut rng, 9);
                let s2 = if a < b { s1 } else { suit(&mut rng, s1) };
                let mine = [(4 * hi + s1) as Card, (4 * lo + s2) as Card];
                if (0..6).filter(|&s| s != me).any(|s| state.hole_cards(s).iter().any(|c| mine.contains(c))) || state.deal().board.iter().any(|c| mine.contains(c)) {
                    return out;
                }
                let mut deal = *state.deal();
                deal.hole[me] = mine;
                state = state.with_deal(deal).expect("different cards");
                let mut probs = ActionProbs::new();
                let mut weight = 1.0;
                for &w in &line {
                    let seat = state.current_player().unwrap();
                    let action = match w { 0 => Action::Fold, 1 if state.legal_actions().check => Action::Check, 1 => Action::Call, x => Action::RaiseTo(x) };
                    probs.clear();
                    five.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
                    weight *= probs.prob(action);
                    if weight == 0.0 { return out; }
                    state.apply(action).unwrap();
                }
                assert_eq!(state.current_player(), Some(me));
                let mut moves = vec![];
                menus.offer(&state, &mut moves);
                for (k, &m) in moves.iter().enumerate() {
                    let mut s = state.clone();
                    s.apply(m).unwrap();
                    let mut again = false;
                    while let Some(seat) = s.current_player() {
                        if s.is_folded(me) { break; }
                        probs.clear();
                        let who = if seat == me { &hero } else { five };
                        who.action_probs(&PublicState::new(&s), s.hole_cards(seat), &mut probs);
                        let u = (arena::mix(arena::mix(own, 7 + seat as u64), s.history().len() as u64) >> 11) as f64 / (1u64 << 53) as f64;
                        let x = probs.sample(u).unwrap();
                        again |= seat != me && s.street() == Street::Preflop && matches!(x, Action::RaiseTo(_));
                        s.apply(x).unwrap();
                    }
                    let v = if s.is_folded(me) { -(s.committed()[me] as f64) } else { s.payouts(&EvalRanker).unwrap()[me] as f64 };
                    let quiet = s.street() == Street::Preflop && !again;
                    let o = &mut out[k];
                    o[0] += weight; o[1] += weight * v; o[2] += weight * v * v;
                    o[3] += weight * f64::from(u8::from(quiet)); o[4] += weight * f64::from(u8::from(again));
                    o[5] += weight * weight;
                }
                out
            }).reduce(|| vec![[0.0; 6]; 5], |mut a, b| { a.iter_mut().zip(b).for_each(|(x, y)| x.iter_mut().zip(y).for_each(|(p, q)| *p += q)); a });
            let mut text = format!("others {o}, {hand}:");
            for (k, name) in ["fold", "call", "raise", "all in"].iter().enumerate() {
                let s = sums[k];
                let mean = s[1] / s[0];
                let error = ((s[2] / s[0] - mean * mean).max(0.0) * s[5]).sqrt() / s[0];
                text += &format!("  {name} {mean:+.0} ± {error:.0} (over at once {:.0}%, raised {:.0}%)", 100.0 * s[3] / s[0], 100.0 * s[4] / s[0]);
            }
            println!("{text}");
        }
    }
    Ok(())
}

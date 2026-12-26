//! What strategies answer at one line before the flop, side by side: `patch_look --names 'NAME;NAME' --line 0,0,200 [--hands 1]`.
//! A NAME may be `foreign:FILE|PATCH`, the trainer's own foreign players. A line: 0 fold, 1 check or call, otherwise what a raise is to. `--hands 1`: every starting hand too.

use std::collections::HashMap;

use abstract_game::{class_name, preflop_class};
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config};
use search::real::rebuild_actions;

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let who = args["--names"].split(';').map(|n| match search::patch::Foreign::open(n) {
        Some(f) => Ok(std::sync::Arc::new(f?) as search::agents::Shared),
        None => Ok(search::agents::strategy(n)?.strategy),
    }).collect::<Result<Vec<_>, String>>()?;
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    for line in args["--line"].split('/') {
        let mut actions = vec![];
        for w in line.split(',') {
            let quiet = rebuild_actions(&config, &actions, &[]).legal_actions().check;
            actions.push(match w.parse::<u32>().map_err(|e| e.to_string())? { 0 => Action::Fold, 1 if quiet => Action::Check, 1 => Action::Call, to => Action::RaiseTo(to) });
        }
        let state = rebuild_actions(&config, &actions, &[]);
        println!("{line}");
        let mut by_hand: Vec<Vec<String>> = vec![vec![]; 169];
        for (k, s) in who.iter().enumerate() {
            let mut all: Vec<(Action, f64)> = vec![];
            for hand in (0..lbr::NUM_COMBOS).map(lbr::combo_cards) {
                let mut probs = ActionProbs::new();
                s.action_probs(&PublicState::new(&state), hand, &mut probs);
                for &(a, p) in probs.as_slice() {
                    match all.iter_mut().find(|x| x.0 == a) { Some(x) => x.1 += p / 1326.0, None => all.push((a, p / 1326.0)) }
                }
                let cell = &mut by_hand[preflop_class(hand) as usize];
                if cell.len() == k {
                    let of = |f: &dyn Fn(Action) -> bool| 100.0 * probs.as_slice().iter().filter(|x| f(x.0)).map(|x| x.1).sum::<f64>();
                    cell.push(format!("{:3.0}/{:3.0}/{:3.0}", of(&|a| a == Action::Fold), of(&|a| matches!(a, Action::Call | Action::Check)), of(&|a| matches!(a, Action::RaiseTo(_)))));
                }
            }
            println!("  {k}: {}", all.iter().map(|(a, p)| format!("{a} {:.1}%", 100.0 * p)).collect::<Vec<_>>().join(", "));
        }
        if args.contains_key("--hands") {
            for (c, cells) in by_hand.iter().enumerate() {
                println!("    {:4} {}", class_name(c as u8), cells.join("   "));
            }
        }
    }
    Ok(())
}

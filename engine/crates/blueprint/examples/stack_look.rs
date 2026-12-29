//! How a file reads a hand in which the stacks aren't the ones it was trained at, and what it then plays
//! (`docs/research/runs/stack_sizes/README.md`, step 1).
//!
//! ```text
//! stack_look FILE.bps TABLES RULES < hands.txt
//! ```
//!
//! A line of `hands.txt`: `STACKS | MOVES | HAND | BOARD`, for example `50 | f f r2.5 f f a | AhKd |`. STACKS is one number of big blinds for everybody
//! or six, from the button on. MOVES are everybody's, from the seat after the big blind on: `f` fold, `x` check, `c` call, `r7.5` a raise to 7.5 big
//! blinds, `a` all in. Printed: the pot, what the file takes the line for (its own amounts), whether it can follow, and what it plays with the hand.
//! A line that begins with `#` is printed as it is.

use std::io::BufRead;
use std::path::Path;

use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{parse_card, Action, Card, Config, Deal, State};

fn cards(text: &str) -> Vec<Card> {
    let letters: Vec<char> = text.chars().filter(|c| !c.is_whitespace()).collect();
    letters.chunks(2).map(|c| parse_card(&c.iter().collect::<String>()).expect("a card")).collect()
}

fn blinds(chips: u32) -> f64 {
    chips as f64 / 100.0
}

fn word(action: Action) -> String {
    match action {
        Action::Fold => "fold".into(),
        Action::Check => "check".into(),
        Action::Call => "call".into(),
        Action::RaiseTo(to) => format!("to {}", blinds(to)),
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [file, tables, rules] = &args[..] else { panic!("stack_look FILE.bps TABLES RULES") };
    let bp = TableBlueprint::open(Path::new(file), Some(Path::new(tables)), Load::Map).expect("a file").with_read_rules(ReadRules::parse(rules).expect("rules"));
    for line in std::io::stdin().lock().lines() {
        let line = line.expect("text");
        if line.trim().is_empty() || line.starts_with('#') {
            println!("{line}");
            continue;
        }
        let parts: Vec<&str> = line.split('|').map(str::trim).collect();
        let mut stacks: Vec<u32> = parts[0].split_whitespace().map(|x| (x.parse::<f64>().expect("big blinds") * 100.0) as u32).collect();
        if stacks.len() == 1 {
            stacks = vec![stacks[0]; 6];
        }
        let (hand, board) = (cards(parts[2]), cards(parts.get(3).unwrap_or(&"")));
        let mut spare = (0..52 as Card).filter(|c| !hand.contains(c) && !board.contains(c)).collect::<Vec<_>>().into_iter();
        let mut five = [0; 5];
        five.iter_mut().enumerate().for_each(|(i, c)| *c = board.get(i).copied().unwrap_or_else(|| spare.next().expect("a card")));
        let config = Config::new(&stacks, 50, 100, 0, 0).expect("a table");
        // The hand goes to whoever is to act at the end: the line is played once to find that out.
        let play = |us: usize| {
            let mut own = spare.clone();
            let hole: Vec<[Card; 2]> = (0..6).map(|s| if s == us { [hand[0], hand[1]] } else { [own.next().expect("a card"), own.next().expect("a card")] }).collect();
            let mut state = State::new(&config, Deal::new(&hole, five).expect("different cards")).expect("a deal");
            for m in parts[1].split_whitespace() {
                let legal = state.legal_actions();
                let action = match m {
                    "f" => Action::Fold,
                    "x" => Action::Check,
                    "c" => Action::Call,
                    "a" => Action::RaiseTo(legal.raise.expect("a raise is legal").max_to),
                    r => Action::RaiseTo((r.strip_prefix('r').expect("f, x, c, rN or a").parse::<f64>().expect("a size") * 100.0).round() as u32),
                };
                state.apply(action).unwrap_or_else(|e| panic!("{line}: {m}: {e:?}"));
            }
            state
        };
        let us = play(0).current_player().unwrap_or_else(|| panic!("{line}: nobody is to act"));
        let state = play(us);
        let public = PublicState::new(&state);
        let (node, read) = bp.reading(&public);
        let read: Vec<String> = read.iter().skip_while(|x| x.1 == Action::Fold).filter(|x| x.1 != Action::Fold).map(|(seat, a)| format!("seat {seat} {}", word(*a))).collect();
        let mut says = ActionProbs::new();
        bp.action_probs(&public, [hand[0], hand[1]], &mut says);
        let mut plays: Vec<(Action, f64)> = says.as_slice().iter().map(|x| (x.0, x.1 / says.total())).filter(|x| x.1 >= 0.005).collect();
        plays.sort_by(|a, b| b.1.total_cmp(&a.1));
        let owed = (state.max_bet() - state.bets()[us]).min(state.stacks()[us]);
        println!("{line}");
        println!("    pot {}, to call {}, behind {}; read as: {}{}", blinds(state.pot()), blinds(owed), blinds(state.stacks()[us]), read.join(", "), if node.is_none() { "; THE FILE CAN'T FOLLOW" } else { "" });
        println!("    plays {}", plays.iter().map(|x| format!("{} {:.0}%", word(x.0), 100.0 * x.1)).collect::<Vec<_>>().join(", "));
    }
}

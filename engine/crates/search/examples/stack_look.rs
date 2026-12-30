//! How a file reads a hand in which the stacks aren't the ones it was trained at, and what it then plays
//! (`docs/research/runs/stack_sizes/README.md`, step 1).
//!
//! ```text
//! stack_look FILE.bps TABLES RULES [--ask NAME] < hands.txt
//! stack_look FILE.bps TABLES RULES STACKS HANDS SEED
//! stack_look FILE.bps TABLES RULES --moves STACKS HANDS SEED NAME [NAME...]
//! ```
//!
//! The second form lets the file play all six seats with STACKS big blinds each (a number, or a list with commas from which every seat's is drawn anew for
//! each hand) and counts how often it misreads the hand (`count`).
//!
//! The third form is for comparing two builds: one seat, another one each hand, raises to any size it likes, the agents take the others in turns, and every hand is a line
//! with its stacks, its moves and a sum over all chances that the agents gave, to the last digit ([`moves`]).
//!
//! A line of `hands.txt`: `STACKS | MOVES | HAND | BOARD`, for example `50 | f f r2.5 f f a | AhKd |`. STACKS is one number of big blinds for everybody
//! or six, from the button on. MOVES are everybody's, from the seat after the big blind on: `f` fold, `x` check, `c` call, `r7.5` a raise to 7.5 big
//! blinds, `a` all in. Printed: the pot, what the file takes the line for (its own amounts), whether it can follow, and what it plays with the hand.
//! A line that begins with `#` is printed as it is. `--ask NAME`: what another agent plays there too, for example the thinking over the same file
//! (`over:...@blueprint:...`).

use std::io::BufRead;
use std::path::Path;

use abstract_game::pot_fraction;
use arena::{mix, Stacks};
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

/// What a call costs, as a share of the pot with the call in it.
fn price(state: &State) -> f64 {
    let us = state.current_player().expect("somebody is to act");
    let owed = (state.max_bet() - state.bets()[us]).min(state.stacks()[us]) as f64;
    owed / (state.pot() as f64 + owed)
}

/// The file at all six seats: how many decisions it can't follow, how often the price of a call is another one than it thinks, and how often its own
/// all-in is another bet than it means (as shares of the pot).
fn count(bp: &TableBlueprint<std::sync::Arc<blueprint::Buckets>>, stacks: &Stacks, hands: u64, seed: u64) {
    let (mut decisions, mut lost, mut calls, mut wrong_price, mut shoves, mut much_wrong, mut jams, mut wrong_jams) = (0u64, 0u64, 0u64, 0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut lost_hands, mut lost_chips, mut chips) = (0u64, 0f64, 0f64);
    for hand in 0..hands {
        let deal = mix(seed, hand);
        let mut state = State::from_seed(&Config::new(&stacks.of(10_000, 6, deal), 50, 100, 0, 0).expect("a table"), deal);
        let (mut turn, mut off) = (0u64, false);
        while let Some(us) = state.current_player() {
            let public = PublicState::new(&state);
            let hole = state.hole_cards(us);
            let mut says = ActionProbs::new();
            bp.action_probs(&public, hole, &mut says);
            turn += 1;
            let move_ = says.sample((mix(deal, turn) >> 11) as f64 / (1u64 << 53) as f64).expect("a move");
            let (node, abs, _) = bp.walk(&public);
            decisions += 1;
            if node.is_none() {
                lost += 1;
                off = true;
            } else {
                let owes = state.max_bet() > state.bets()[us];
                // Somebody is all in for the bet in front of us.
                let shove = owes && (0..6).any(|s| !state.is_folded(s) && state.stacks()[s] == 0 && state.bets()[s] == state.max_bet());
                if owes {
                    let off = (price(&state) - price(&abs)).abs();
                    calls += 1;
                    wrong_price += (off > 0.05) as u64;
                    shoves += shove as u64;
                    much_wrong += (shove && off > 0.05) as u64;
                }
                if let (Action::RaiseTo(to), Some(all), Some(raise)) = (move_, abs.legal_actions().raise, state.legal_actions().raise) {
                    if to == raise.max_to {
                        let (means, is) = (pot_fraction(&abs, all.max_to), pot_fraction(&state, to));
                        jams += 1;
                        wrong_jams += (is > 1.5 * means || means > 1.5 * is) as u64;
                    }
                }
            }
            state.apply(move_).expect("a legal move");
        }
        let pot = state.pot() as f64;
        chips += pot;
        lost_hands += off as u64;
        lost_chips += if off { pot } else { 0.0 };
    }
    let share = |a: u64, b: u64| if b == 0 { 0.0 } else { 100.0 * a as f64 / b as f64 };
    println!("{{\"hands\": {hands}, \"decisions\": {decisions}, \"cant_follow\": {:.3}, \"hands_lost\": {:.3}, \"chips_in_lost_hands\": {:.2}, \"bets_faced\": {calls}, \"wrong_price\": {:.2}, \"shoves_faced\": {shoves}, \"shoves_wrong_price\": {:.1}, \"own_all_ins\": {jams}, \"own_all_ins_another_size\": {:.1}}}",
        share(lost, decisions), share(lost_hands, hands), 100.0 * lost_chips / chips, share(wrong_price, calls), share(much_wrong, shoves), share(wrong_jams, jams));
}

/// A player without a plan: folds, calls, or raises to any size between the least and all in, small ones more often.
fn wild(state: &State, draw: u64) -> Action {
    let legal = state.legal_actions();
    let passive = if legal.check { Action::Check } else { Action::Call };
    let part = |k: u64| (mix(draw, k) >> 11) as f64 / (1u64 << 53) as f64;
    match (part(1), legal.raise) {
        (x, Some(r)) if x < 0.6 => {
            let (low, high) = ((r.min_to as f64).ln(), (r.max_to as f64).ln());
            Action::RaiseTo(((low + part(2) * (high - low)).exp().round() as u32).clamp(r.min_to, r.max_to))
        }
        (x, _) if x < 0.7 && !legal.check => Action::Fold,
        _ => passive,
    }
}

/// Prints the hands as lines, and at the end how many of the agents' decisions after the flop in pots of two were made where the file can't follow.
fn moves(bp: &TableBlueprint<std::sync::Arc<blueprint::Buckets>>, stacks: &Stacks, hands: u64, seed: u64, names: &[String]) {
    let agents: Vec<_> = names.iter().map(|n| search::agents::strategy(n).expect("an agent that says its chances").strategy).collect();
    let (mut after_flop, mut lost) = (0u64, 0u64);
    for hand in 0..hands {
        let deal = mix(seed, hand);
        let table = stacks.of(10_000, 6, deal);
        let mut state = State::from_seed(&Config::new(&table, 50, 100, 0, 0).expect("a table"), deal);
        let (mut line, mut sum, mut turn) = (String::new(), 0xcbf29ce484222325u64, 0u64);
        while let Some(us) = state.current_player() {
            turn += 1;
            let draw = mix(deal, turn);
            let move_ = if us as u64 == hand % 6 {
                wild(&state, draw)
            } else {
                let public = PublicState::new(&state);
                let mut says = ActionProbs::new();
                agents[us % agents.len()].action_probs(&public, state.hole_cards(us), &mut says);
                for (a, p) in says.as_slice() {
                    for word in [word(*a).bytes().fold(0, |h, b| mix(h, b as u64)), p.to_bits()] {
                        sum = mix(sum, word);
                    }
                }
                if state.street() != nlhe::Street::Preflop && (0..6).filter(|&s| !state.is_folded(s)).count() == 2 {
                    after_flop += 1;
                    lost += bp.decision_point(&public).is_none() as u64;
                }
                says.sample((draw >> 11) as f64 / (1u64 << 53) as f64).expect("a move")
            };
            line += &format!(" {us}:{}", word(move_).replace("to ", "r"));
            state.apply(move_).expect("a legal move");
        }
        println!("{hand} {:?}{line} {sum:016x}", table.iter().map(|&x| blinds(x)).collect::<Vec<_>>());
    }
    eprintln!("{hands} hands; the agents' decisions after the flop in pots of two: {after_flop}, of them where the file can't follow: {lost}");
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [file, tables, rules, rest @ ..] = &args[..] else { panic!("stack_look FILE.bps TABLES RULES [STACKS HANDS SEED]") };
    let bp = TableBlueprint::open(Path::new(file), Some(Path::new(tables)), Load::Map).expect("a file").with_read_rules(ReadRules::parse(rules).expect("rules"));
    let asked = match rest {
        [flag, name] if flag == "--ask" => Some(search::agents::strategy(name).expect("an agent that says its chances").strategy),
        _ => None,
    };
    let list = |stacks: &str| Stacks::Drawn(stacks.split(',').map(|x| x.parse::<u32>().expect("big blinds") * 100).collect());
    if let [stacks, hands, seed] = rest {
        return count(&bp, &list(stacks), hands.parse().expect("a number of hands"), seed.parse().expect("a seed"));
    }
    if let [flag, stacks, hands, seed, names @ ..] = rest {
        assert!(flag == "--moves" && !names.is_empty(), "--moves STACKS HANDS SEED NAME [NAME...]");
        return moves(&bp, &list(stacks), hands.parse().expect("a number of hands"), seed.parse().expect("a seed"), names);
    }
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
        let plays = |who: &dyn Strategy| {
            let mut says = ActionProbs::new();
            who.action_probs(&public, [hand[0], hand[1]], &mut says);
            let mut plays: Vec<(Action, f64)> = says.as_slice().iter().map(|x| (x.0, x.1 / says.total())).filter(|x| x.1 >= 0.005).collect();
            plays.sort_by(|a, b| b.1.total_cmp(&a.1));
            plays.iter().map(|x| format!("{} {:.0}%", word(x.0), 100.0 * x.1)).collect::<Vec<_>>().join(", ")
        };
        let owed = (state.max_bet() - state.bets()[us]).min(state.stacks()[us]);
        println!("{line}");
        println!("    pot {}, to call {}, behind {}; read as: {}{}", blinds(state.pot()), blinds(owed), blinds(state.stacks()[us]), read.join(", "), if node.is_none() { "; THE FILE CAN'T FOLLOW" } else { "" });
        println!("    plays {}", plays(&bp));
        if let Some(asked) = &asked {
            println!("    thinking {}", plays(asked.as_ref()));
        }
    }
}

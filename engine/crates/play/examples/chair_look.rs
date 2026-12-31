//! Our bots at tables with empty chairs (`docs/research/runs/empty_chair/README.md`): what they say in single hands, and whether they get through a session.
//!
//! ```text
//! chair_look ask LABEL=NAME [LABEL=NAME...] < hands.txt
//! chair_look sit LABEL=NAME PLAYERS KIND TABLES HANDS SEED
//! chair_look folded LABEL=NAME [LABEL=NAME...]
//! chair_look beside KIND WEAK FIRST TABLES HANDS SEED LABEL=NAME LABEL=NAME [LABEL=NAME...] [with=NAME]
//! ```
//!
//! A line of `hands.txt`: `PLAYERS | MOVES | HAND | BOARD`, for example `4 | r2.5 f a | 7c2d |`. PLAYERS sit at the table, everybody with 100 big blinds; seats count
//! from the button, which is 0. MOVES are everybody's, from the first to act on: `f` fold, `x` check, `c` call, `r7.5` a raise to 7.5 big blinds, `a` all in. Every bot
//! then says what it plays with HAND. A bot that stops with an error is written down as such. A line that begins with `#` is printed as it is.
//!
//! `sit` puts a bot at tables of the exam's tuning players of KIND and prints how it went: sessions that stopped, moves against the rules, how often it folded,
//! checked or called, and raised, and what it won.
//!
//! `folded`: how often the first one, two and three of six copies of a bot fold before anybody has done anything else, taken over all hands they can hold. That is
//! how much of its practice at six a file had in the hands that an empty chair leaves to it.
//!
//! `beside`: how often does one bot move otherwise than another? The first one plays. The others sit in the same chair, hear every hand from the first one of the session on, and
//! say what they would do. So each is asked in the very spot, with the very past. WEAK players of KIND sit there (tuning players, tables FIRST and after), and `with` in the other chairs.

use std::io::BufRead;
use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use exam::forks::weak_chairs;
use exam::tables::{players, Kind};
use nlhe::{parse_card, Action, Card, Config, Deal, State};
use play::{open, Adviser};

fn cards(text: &str) -> Vec<Card> {
    let letters: Vec<char> = text.chars().filter(|c| !c.is_whitespace()).collect();
    letters.chunks(2).map(|c| parse_card(&c.iter().collect::<String>()).expect("a card")).collect()
}

fn word(action: Action) -> String {
    match action {
        Action::Fold => "fold".into(),
        Action::Check => "check".into(),
        Action::Call => "call".into(),
        Action::RaiseTo(to) => format!("to {}", to as f64 / 100.0),
    }
}

/// The hand of a line, with HAND in the hands of whoever is to act at its end.
fn hand(line: &str) -> State {
    let parts: Vec<&str> = line.split('|').map(str::trim).collect();
    let n: usize = parts[0].parse().expect("a number of players");
    let (hand, board) = (cards(parts[2]), cards(parts.get(3).unwrap_or(&"")));
    let mut spare = (0..52 as Card).filter(|c| !hand.contains(c) && !board.contains(c)).collect::<Vec<_>>().into_iter();
    let five: [Card; 5] = std::array::from_fn(|i| board.get(i).copied().unwrap_or_else(|| spare.next().expect("a card")));
    let config = Config::new(&vec![10_000; n], 50, 100, 0, 0).expect("a table");
    let play = |us: usize| {
        let mut own = spare.clone();
        let hole: Vec<[Card; 2]> = (0..n).map(|s| if s == us { [hand[0], hand[1]] } else { [own.next().expect("a card"), own.next().expect("a card")] }).collect();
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
    play(us)
}

fn why(panic: Box<dyn std::any::Any + Send>) -> String {
    let text = panic.downcast_ref::<String>().cloned().or_else(|| panic.downcast_ref::<&str>().map(|x| x.to_string()));
    text.unwrap_or("no reason given".into()).lines().next().unwrap_or("").chars().take(120).collect()
}

fn ask(named: &[(String, String)]) {
    // The council and the bot with both remember their session, so they are asked from a chair; the others say the same to anybody.
    let one = |name: &str| match name.starts_with("council:") || name.starts_with("both:") {
        true => open(&[None], Some(name)).map(|x| x.1.expect("an adviser")),
        false => search::agents::strategy(name).map(|x| Adviser::File(x.strategy)),
    };
    let mut bots: Vec<(&str, Adviser)> = named.iter().map(|(label, name)| (label.as_str(), one(name).expect("a bot that says its chances"))).collect();
    for line in std::io::stdin().lock().lines() {
        let line = line.expect("text");
        if line.trim().is_empty() || line.starts_with('#') {
            println!("{line}");
            continue;
        }
        let state = hand(&line);
        let us = state.current_player().expect("somebody is to act");
        println!("{line}    (pot {}, to call {})", state.pot() as f64 / 100.0, (state.max_bet() - state.bets()[us]) as f64 / 100.0);
        for (label, bot) in &mut bots {
            let ids: Vec<u32> = (0..state.num_players() as u32).collect();
            let view = View::new(&state, us, 1).with_ids(&ids);
            let legal = state.legal_actions();
            let said = catch_unwind(AssertUnwindSafe(|| {
                bot.begin_session(0);
                bot.begin_hand(&view);
                bot.chances(&view)
            }));
            match said {
                Err(e) => println!("    {label:9} STOPS: {}", why(e)),
                Ok(mut says) => {
                    says.retain(|x| x.1 >= 0.005);
                    says.sort_by(|a, b| b.1.total_cmp(&a.1));
                    let bad = if says.iter().all(|x| legal.allows(x.0)) { "" } else { "   AGAINST THE RULES" };
                    println!("    {label:9} {}{bad}", says.iter().map(|x| format!("{} {:.0}%", word(x.0), 100.0 * x.1)).collect::<Vec<_>>().join(", "));
                }
            }
        }
    }
}

fn sit(label: &str, name: &str, rest: &[String]) {
    let [n, kind, tables, hands, seed] = rest else { panic!("sit LABEL=NAME PLAYERS KIND TABLES HANDS SEED") };
    let number = |x: &String| x.parse::<u64>().expect("a number");
    let (n, kind, tables, hands, seed) = (number(n) as usize, Kind::named(kind).expect("a kind"), number(tables), number(hands) as u32, number(seed));
    let bot = exam::play::open(&[name]).expect("a bot");
    let did = Mutex::new([0u64; 3]);
    let (mut stopped, mut illegal, mut won) = (Vec::new(), 0, Vec::new());
    for table in 0..tables {
        let config = SessionConfig { first: table, hands, ..SessionConfig::new(seed, 1) };
        let seen = |s: SessionSeen<'_>| {
            let mut did = did.lock().expect("no panics");
            for m in s.hand.state.history().iter().filter(|m| s.ids[m.seat as usize] == 0) {
                did[match m.action { Action::Fold => 0, Action::Check | Action::Call => 1, Action::RaiseTo(_) => 2 }] += 1;
            }
        };
        let others = |t: u64| players(kind, 1_316_671, t, n - 1).expect("tuning players");
        match catch_unwind(AssertUnwindSafe(|| play_sessions(&config, &bot, &others, &seen).expect("a table"))) {
            Ok(rows) => {
                illegal += rows[0].illegal[0];
                won.push(rows[0].bb_per_100[0]);
            }
            Err(e) => stopped.push(why(e)),
        }
    }
    let did = did.into_inner().expect("no panics");
    let all = did.iter().sum::<u64>().max(1) as f64;
    let share = did.map(|x| 100.0 * x as f64 / all);
    println!(
        "{label}, {n} players, {}: {} of {tables} sessions stopped{}; {illegal} moves against the rules; folds {:.0}%, checks or calls {:.0}%, raises {:.0}%; {:+.0} bb/100 over {} hands",
        kind.name(), stopped.len(), stopped.first().map_or(String::new(), |x| format!(" ({x})")), share[0], share[1], share[2],
        won.iter().sum::<f64>() / won.len().max(1) as f64, won.len() as u64 * hands as u64
    );
}

/// How often the others in the chair would have moved otherwise: by one of them and street, and in how many hands.
#[derive(Default)]
struct Otherwise {
    moves: [u64; 4],
    other: Vec<[u64; 4]>,
    hands: Vec<u64>,
    played: u64,
}

/// The first one plays, the others hear it.
struct Beside {
    all: Vec<Box<dyn Player>>,
    differed: Vec<bool>,
    seen: Arc<Mutex<Otherwise>>,
}

impl Player for Beside {
    fn begin_session(&mut self, session: u64) {
        self.all.iter_mut().for_each(|x| x.begin_session(session));
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.all.iter_mut().for_each(|x| x.begin_hand(view));
        self.differed = vec![false; self.all.len() - 1];
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let says: Vec<Action> = self.all.iter_mut().map(|x| x.act(view)).collect();
        let (street, mut seen) = (view.street() as usize, self.seen.lock().expect("no panics"));
        seen.moves[street] += 1;
        for (k, other) in says[1..].iter().enumerate() {
            seen.other[k][street] += (*other != says[0]) as u64;
            self.differed[k] |= *other != says[0];
        }
        says[0]
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.all.iter_mut().for_each(|x| x.end_hand(view));
        let mut seen = self.seen.lock().expect("no panics");
        seen.played += 1;
        self.differed.iter().enumerate().for_each(|(k, &x)| seen.hands[k] += x as u64);
    }
}

fn beside(args: &[String]) {
    let [kind, weak, first, tables, hands, seed, named @ ..] = args else { panic!("beside KIND WEAK FIRST TABLES HANDS SEED LABEL=NAME LABEL=NAME...") };
    let number = |x: &String| x.parse::<u64>().expect("a number");
    let (kind, weak) = (Kind::named(kind).expect("a kind"), number(weak) as usize);
    let (with, bots): (Vec<_>, Vec<_>) = named.iter().map(|x| x.split_once('=').expect("LABEL=NAME")).partition(|x| x.0 == "with");
    assert!(bots.len() > 1 && (weak == 5 || (weak < 5 && with.len() == 1)), "two bots at least, and with=NAME if fewer than five are weak");
    let names: Vec<&str> = bots.iter().chain(&with).map(|x| x.1).collect();
    let mut all = exam::play::open(&names).expect("bots");
    let strong = (!with.is_empty()).then(|| all.pop().expect("the last one"));
    let seen = Arc::new(Mutex::new(Otherwise { other: vec![[0; 4]; all.len() - 1], hands: vec![0; all.len() - 1], ..Otherwise::default() }));
    let chair = {
        let seen = Arc::clone(&seen);
        Agent::new("beside", move || Box::new(Beside { all: all.iter().map(Agent::player).collect(), differed: vec![], seen: Arc::clone(&seen) }) as Box<dyn Player>)
    };
    let config = SessionConfig { first: number(first), hands: number(hands) as u32, ..SessionConfig::new(number(seed), number(tables)) };
    let others = |t: u64| {
        let five = players(kind, 1_316_671, t, 5).expect("tuning players").into_iter();
        five.zip(if weak == 5 { [true; 5] } else { weak_chairs(weak, t) }).map(|(x, is)| if is { x } else { strong.clone().expect("with=NAME") }).collect()
    };
    let rows = play_sessions(&config, &[chair], &others, &|_| {}).expect("a table");
    let illegal: u64 = rows.iter().map(|x| x.illegal[0] as u64).sum();
    let seen = seen.lock().expect("no panics");
    let all: u64 = seen.moves.iter().sum();
    println!("{} plays, {} {weak} of five: {} hands, {all} moves (by street {:?}), {illegal} against the rules", bots[0].0, kind.name(), seen.played, seen.moves);
    for (k, (label, _)) in bots[1..].iter().enumerate() {
        let other: u64 = seen.other[k].iter().sum();
        let (moves, hands) = (100.0 * other as f64 / all.max(1) as f64, 100.0 * seen.hands[k] as f64 / seen.played.max(1) as f64);
        println!("    {label} moves otherwise {other} times (by street {:?}): {moves:.2}% of the moves, in {} hands, {hands:.2}%", seen.other[k], seen.hands[k]);
    }
}

fn folded(label: &str, name: &str) {
    let bot = search::agents::strategy(name).expect("a bot that says its chances").strategy;
    let mut state = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table"), 1);
    let all: Vec<[Card; 2]> = (0..52).flat_map(|a| (0..a).map(move |b| [a, b])).collect();
    let (mut fold, mut still) = (vec![0.0; all.len()], 1.0);
    let mut said = Vec::new();
    for _ in 0..3 {
        bot.action_prob_for_range(&lbr::PublicState::new(&state), Action::Fold, &all, &mut fold);
        still *= fold.iter().sum::<f64>() / all.len() as f64;
        said.push(format!("{:.1}%", 100.0 * still));
        state.apply(Action::Fold).expect("folding is allowed");
    }
    println!("{label}: the first folds {}, the first two {}, the first three {}", said[0], said[1], said[2]);
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let named = |x: &String| x.split_once('=').map(|(a, b)| (a.to_string(), b.to_string())).expect("LABEL=NAME");
    match args.first().map(String::as_str) {
        Some("ask") => ask(&args[1..].iter().map(named).collect::<Vec<_>>()),
        Some("sit") => {
            let (label, name) = named(&args[1]);
            sit(&label, &name, &args[2..])
        }
        Some("folded") => args[1..].iter().map(named).for_each(|(label, name)| folded(&label, &name)),
        Some("beside") => beside(&args[1..]),
        _ => panic!("chair_look ask LABEL=NAME... < hands.txt, chair_look sit LABEL=NAME PLAYERS KIND TABLES HANDS SEED, chair_look folded LABEL=NAME..., or chair_look beside KIND WEAK FIRST TABLES HANDS SEED LABEL=NAME LABEL=NAME..."),
    }
}

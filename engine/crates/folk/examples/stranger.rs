//! One seat of a six-max table, several versions in it on the same cards, and a line for every hand
//! (`docs/research/runs/week_bot/README.md`). Any version, and the five others, may be a bot of somebody else.
//!
//! ```text
//! stranger --arms NAME[;NAME...] --at formula|amateur|learned|folk|five:NAME [--players N] --seed N
//!          --sessions N [--first 0] [--hands 300] [--threads 4] [--out FILE] [--rows FILE] [--split FILE] [--worst N]
//! ```
//!
//! `--seed` deals the cards. `--players` names the weak people: the exam's tuning seeds and the folk's open ones only.
//! NAME is an agent of `search::agents` or `outside:127.0.0.1:PORT`. `--out` writes a row a hand and arm:
//! session, hand, arm, seat after the button, chips won (all-in equity), street of its last move (0: none), whether it put chips in
//! by choice before the flop, whether it raised there. Beside every figure stands what the house would take from the arm's pots (`Rake::K1`: 5%, at most 3 big
//! blinds, nothing without a flop); nobody at the table knows of it, so the play is the same. `--split FILE`, for two arms: what the first wins more than the second, by the first move
//! that they make differently (a hand they play alike adds nothing): street, situation, the first's move, the second's; hands, sum and sum of squares in
//! big blinds. `--rows`: a row a session, every arm's bb/100. The split is exact only where nobody remembers earlier hands. `--worst` prints the hands in which the first arm lost most.

use std::collections::{BTreeMap, HashMap};
use std::io::Write;
use std::sync::Mutex;

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use blueprint::table_match::OtherSeat;
use nlhe::{Action, Street};

/// The agent of a name, and the bot behind it if it is somebody else's.
fn open(name: &str) -> Result<(Agent, Option<OtherSeat>), String> {
    match name.strip_prefix("outside:") {
        Some(at) => outside::seat(at, false).map(|bot| ((bot.make)(name), Some(bot))),
        None => search::agents::agent(name, 0, &nlhe::Rake::NONE).map(|a| (a, None)),
    }
}

const PLACES: [&str; 6] = ["BTN", "SB", "BB", "UTG", "HJ", "CO"];

/// The hand in one line, in big blinds, with a star at the arm's moves.
fn told(s: &SessionSeen<'_>, us: usize) -> String {
    let state = &s.hand.state;
    let place = |seat: usize| PLACES[(seat + 6 - state.button()) % 6];
    let cards = |c: &[nlhe::Card]| c.iter().map(|&c| nlhe::card_string(c)).collect::<String>();
    let mut out = format!("{:+.1} bb, session {} hand {}: {} {} |", s.won / 100.0, s.session, s.number, place(us), cards(&state.hole_cards(us)));
    let mut street = Street::Preflop;
    let mut last = [false; 6];
    for m in state.history() {
        if m.street != street {
            street = m.street;
            let n = [0, 3, 4, 5][street as usize];
            out += &format!(" [{}]", cards(&state.deal().board[..n]));
        }
        let seat = m.seat as usize;
        last[seat] = m.action != Action::Fold;
        if m.action == Action::Fold && seat != us {
            continue;
        }
        let what = match m.action {
            Action::Fold => "f".into(),
            Action::Check => "x".into(),
            Action::Call => "c".into(),
            Action::RaiseTo(x) => format!("r{}", x as f64 / 100.0),
        };
        out += &format!(" {}{}{what}", place(seat), if seat == us { "* " } else { " " });
    }
    for seat in (0..6).filter(|&x| x != us && last[x]) {
        out += &format!("; {} {}", place(seat), cards(&state.hole_cards(seat)));
    }
    out + &format!("; board {}", cards(&state.deal().board))
}

/// A bet as a part of the pot, or an amount before the flop, in words.
fn size(street: Street, to: f64, pot: f64, call: f64, all_in: bool) -> String {
    let words = |x: f64, edges: &[f64]| match edges.iter().position(|&e| x < e) {
        Some(0) => format!("<{}", edges[0]),
        Some(i) => format!("{}-{}", edges[i - 1], edges[i]),
        None => format!(">{}", edges[edges.len() - 1]),
    };
    if all_in {
        return "raise all-in".into();
    }
    match street {
        Street::Preflop => format!("raise to {} bb", words(to / 100.0, &[2.2, 2.8, 3.6, 5.5, 8.5, 12.0, 20.0, 40.0])),
        _ => format!("raise {} pot", words((to - call) / pot, &[0.2, 0.3, 0.4, 0.55, 0.7, 0.9, 1.2, 1.7, 2.5])),
    }
}

/// The first move that the seat `us` makes differently in two hands with the same cards: where, and the two moves.
fn first_difference(game: &nlhe::Config, a: &nlhe::State, b: &nlhe::State, us: usize) -> Option<[String; 4]> {
    let k = a.history().iter().zip(b.history()).position(|(x, y)| x.action != y.action)?;
    let (x, y) = (a.history()[k], b.history()[k]);
    if x.seat as usize != us {
        return Some(["another seat first".into(), String::new(), String::new(), String::new()]);
    }
    let mut at = nlhe::State::new(game, *a.deal()).expect("the same cards");
    let (mut street, mut raises, mut last) = (Street::Preflop, 0, String::new());
    // The pot and the bets of this street, by the moves so far.
    let (mut pot, mut bets) = (0.0, [0.0f64; 6]);
    bets[(at.button() + 1) % 6] = 50.0;
    bets[(at.button() + 2) % 6] = 100.0;
    let mut spent = [0.0f64; 6];
    let mut limps = 0;
    let mut out = 0;
    let name = |m: &nlhe::Move, street: Street, pot: f64, bets: &[f64; 6], spent: &[f64; 6]| {
        let top = bets.iter().fold(0.0f64, |a, &b| a.max(b));
        let seat = m.seat as usize;
        match m.action {
            Action::Fold => "fold".to_string(),
            Action::Check => "check".into(),
            Action::Call => "call".into(),
            Action::RaiseTo(to) => {
                let all = pot + bets.iter().sum::<f64>() + (top - bets[seat]);
                size(street, to as f64, all, top, to as f64 + spent[seat] >= 9_999.0)
            }
        }
    };
    for m in &a.history()[..k] {
        if m.street != street {
            street = m.street;
            for s in 0..6 {
                spent[s] += bets[s];
            }
            pot += bets.iter().sum::<f64>();
            bets = [0.0; 6];
            raises = 0;
            last = String::new();
        }
        let top = bets.iter().fold(0.0f64, |a, &b| a.max(b));
        let seat = m.seat as usize;
        match m.action {
            Action::RaiseTo(to) => {
                last = name(m, street, pot, &bets, &spent);
                raises += 1;
                bets[seat] = to as f64;
            }
            Action::Call => {
                if street == Street::Preflop && raises == 0 {
                    limps += 1;
                }
                bets[seat] = top.min(10_000.0 - spent[seat]);
            }
            Action::Fold => out += 1,
            Action::Check => {}
        }
        at.apply(m.action).expect("a legal move");
    }
    if x.street != street {
        street = x.street;
        for s in 0..6 {
            spent[s] += bets[s];
        }
        pot += bets.iter().sum::<f64>();
        bets = [0.0; 6];
        raises = 0;
    }
    let place = PLACES[(us + 6 - at.button()) % 6];
    let spot = match (street, raises) {
        (Street::Preflop, 0) if limps == 0 => format!("{place}, nobody in yet"),
        (Street::Preflop, 0) => format!("{place}, after a limp"),
        (Street::Preflop, 1) => format!("{place}, facing one raise"),
        (Street::Preflop, _) => format!("{place}, facing a re-raise"),
        (_, n) => {
            let many = if 6 - out == 2 { "two players" } else { "three or more" };
            if n == 0 { format!("{many}, no bet yet") } else { format!("{many}, facing {}{last}", if n > 1 { "a raise: " } else { "" }) }
        }
    };
    Some([format!("{street:?}"), spot, name(&x, street, pot, &bets, &spent), name(&y, street, pot, &bets, &spent)])
}

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, d: Option<u64>| match flags.get(k) {
        Some(v) => v.parse::<u64>().map_err(|_| format!("--{k} {v}: a number")),
        None => d.ok_or_else(|| format!("--{k} is needed")),
    };
    let (at, names) = (get("at")?, get("arms")?);
    let (mut arms, mut guests) = (Vec::new(), Vec::new());
    for name in names.split(';') {
        let (agent, bot) = open(name)?;
        guests.extend(bot.map(|b| (name.to_string(), b)));
        arms.push(agent);
    }
    let kind = exam::Kind::named(&at);
    let five = match at.strip_prefix("five:") {
        Some(name) => {
            let (agent, bot) = open(name)?;
            guests.extend(bot.map(|b| (format!("five:{name}"), b)));
            Some(vec![agent; 5])
        }
        None => None,
    };
    let players = if five.is_none() { num("players", None)? } else { 0 };
    match (kind, five.is_some() || at == "folk") {
        (Some(_), _) if matches!(exam::Range::of(players), Ok(exam::Range::Tuning)) => {}
        (Some(_), _) => return Err(format!("--players {players}: the exam's kinds on a tuning seed only")),
        (None, true) => {}
        (None, false) => return Err(format!("--at {at}: formula, amateur, learned, folk or five:NAME")),
    }
    let table = |s: u64| match (&five, kind) {
        (Some(five), _) => Ok(five.clone()),
        (None, Some(kind)) => exam::table(kind, players, s),
        (None, None) => folk::table(players, s), // refuses the sealed people
    };
    table(0)?;
    let config = SessionConfig {
        first: num("first", Some(0))?,
        hands: num("hands", Some(300))? as u32,
        threads: num("threads", Some(4))? as usize,
        ..SessionConfig::new(num("seed", None)?, num("sessions", None)?)
    };
    let keep = num("worst", Some(0))? as usize;
    let worst: Mutex<Vec<(f64, String)>> = Mutex::default();
    let hands: Mutex<Vec<[i64; 8]>> = Mutex::default();
    let split = flags.get("split");
    if split.is_some() && arms.len() != 2 {
        return Err("--split compares two arms".into());
    }
    let game = nlhe::Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).map_err(|e| e.to_string())?;
    let waiting: Mutex<HashMap<(u64, u64), (nlhe::State, f64)>> = Mutex::default();
    let parts: Mutex<BTreeMap<[String; 4], (u64, f64, f64)>> = Mutex::default();
    let rake = format::Rake::K1.at(config.big_blind).map_err(|e| e.to_string())?;
    let house: Mutex<HashMap<(u64, usize), i64>> = Mutex::default();
    let seen = |s: SessionSeen<'_>| {
        {
            let us = s.ids.iter().position(|&id| id == 0).expect("the arm sits somewhere");
            let after = s.hand.state.raked_payouts(&arena::EvalRanker, &rake).expect("the hand is over");
            *house.lock().expect("no panics").entry((s.session, s.arm)).or_default() += s.hand.payouts[us] - after[us];
        }
        if split.is_some() {
            let key = (s.session, s.number);
            if s.arm == 0 {
                waiting.lock().expect("no panics").insert(key, (s.hand.state.clone(), s.won));
            } else {
                let (first, won) = waiting.lock().expect("no panics").remove(&key).expect("the first arm has played it");
                let us = s.ids.iter().position(|&id| id == 0).expect("the arm sits somewhere");
                if let Some(what) = first_difference(&game, &first, &s.hand.state, us) {
                    let d = (won - s.won) / 100.0;
                    let mut parts = parts.lock().expect("no panics");
                    let part = parts.entry(what).or_default();
                    *part = (part.0 + 1, part.1 + d, part.2 + d * d);
                }
            }
        }
        let us = s.ids.iter().position(|&id| id == 0).expect("the arm sits somewhere");
        let state = &s.hand.state;
        let mine: Vec<_> = state.history().iter().filter(|m| m.seat as usize == us).collect();
        let first = mine.iter().filter(|m| m.street == Street::Preflop);
        let raised = first.clone().any(|m| matches!(m.action, Action::RaiseTo(_)));
        let entered = raised || first.clone().any(|m| m.action == Action::Call);
        let last = mine.last().map_or(0, |m| m.street as i64 + 1);
        let place = (us + 6 - state.button()) % 6;
        let row = [s.session as i64, s.number as i64, s.arm as i64, place as i64, s.won.round() as i64, last, entered as i64, raised as i64];
        if flags.contains_key("out") {
            hands.lock().expect("no panics").push(row);
        }
        if keep > 0 && s.arm == 0 {
            let mut w = worst.lock().expect("no panics");
            if w.len() < keep || s.won < w[keep - 1].0 {
                w.push((s.won, told(&s, us)));
                w.sort_by(|a, b| a.0.total_cmp(&b.0));
                w.truncate(keep);
            }
        }
    };
    let from = std::time::Instant::now();
    let rows = play_sessions(&config, &arms, &|s| table(s).expect("the seed was checked"), &seen).map_err(|e| e.to_string())?;
    let seconds = from.elapsed().as_secs_f64();
    let house = house.into_inner().expect("no panics");
    let mean = |v: Vec<f64>| {
        let n = v.len() as f64;
        let m = v.iter().sum::<f64>() / n;
        (m, (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0).max(1.0) / n).sqrt())
    };
    println!("{at} players {players} cards {}: sessions {} to {}, {} hands each, {seconds:.0} s", config.seed, config.first, config.first + config.sessions - 1, config.hands);
    for (a, name) in names.split(';').enumerate() {
        let (m, e) = mean(rows.iter().map(|r| r.bb_per_100[a]).collect());
        let (d, f) = mean(rows.iter().map(|r| r.bb_per_100[a] - r.bb_per_100[0]).collect());
        let taken = |s: u64| house[&(s, a)] as f64 / config.hands as f64;
        let (r, g) = mean(rows.iter().map(|r| taken(r.session)).collect());
        println!("{m:+8.2} ± {e:5.2} bb/100, rake {r:5.2} ± {g:4.2}, more than the first {d:+7.2} ± {f:5.2}, illegal at its table {}  {name}", rows.iter().map(|r| r.illegal[a]).sum::<u64>());
    }
    for (name, bot) in guests {
        println!("{name}: {}", (bot.report)());
    }
    for (_, line) in worst.into_inner().expect("no panics") {
        println!("{line}");
    }
    if let Some(path) = split {
        let mut text = format!("hands {}\n", rows.len() as u64 * config.hands as u64);
        for ([street, spot, first, second], (n, sum, squares)) in parts.into_inner().expect("no panics") {
            text += &format!("{street};{spot};{first};{second};{n};{sum:.3};{squares:.3}\n");
        }
        std::fs::write(path, text).map_err(|e| e.to_string())?;
    }
    if let Some(path) = flags.get("rows") {
        let text: String = rows.iter().map(|r| format!("{}{}\n", r.session, r.bb_per_100.iter().map(|x| format!(",{x:.4}")).collect::<String>())).collect();
        std::fs::write(path, text).map_err(|e| e.to_string())?;
    }
    if let Some(out) = flags.get("out") {
        let mut file = std::io::BufWriter::new(std::fs::File::create(out).map_err(|e| e.to_string())?);
        let mut hands = hands.into_inner().expect("no panics");
        hands.sort();
        for h in hands {
            writeln!(file, "{}", h.map(|x| x.to_string()).join(",")).map_err(|e| e.to_string())?;
        }
    }
    Ok(())
}

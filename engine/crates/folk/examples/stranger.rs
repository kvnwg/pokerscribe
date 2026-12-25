//! One seat of a six-max table, several versions in it on the same cards, and a line for every hand
//! (`docs/research/runs/week_bot/README.md`). Any version, and the five others, may be a bot of somebody else.
//!
//! ```text
//! stranger --arms NAME[;NAME...] --at formula|amateur|learned|folk|five:NAME [--players N] --seed N
//!          --sessions N [--first 0] [--hands 300] [--threads 4] [--out FILE] [--worst N]
//! ```
//!
//! `--seed` deals the cards. `--players` names the weak people: the exam's tuning seeds and the folk's open ones only.
//! NAME is an agent of `search::agents` or `outside:127.0.0.1:PORT`. `--out` writes a row a hand and arm:
//! session, hand, arm, seat after the button, chips won (all-in equity), street of its last move (0: none), whether it put chips in
//! by choice before the flop, whether it raised there. `--worst` prints the hands in which the first arm lost most.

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
    let seen = |s: SessionSeen<'_>| {
        let us = s.ids.iter().position(|&id| id == 0).expect("the arm sits somewhere");
        let state = &s.hand.state;
        let mine: Vec<_> = state.history().iter().filter(|m| m.seat as usize == us).collect();
        let first = mine.iter().filter(|m| m.street == Street::Preflop);
        let raised = first.clone().any(|m| matches!(m.action, Action::RaiseTo(_)));
        let entered = raised || first.clone().any(|m| m.action == Action::Call);
        let last = mine.last().map_or(0, |m| m.street as i64 + 1);
        let place = (us + 6 - state.button()) % 6;
        let row = [s.session as i64, s.number as i64, s.arm as i64, place as i64, s.won.round() as i64, last, entered as i64, raised as i64];
        hands.lock().expect("no panics").push(row);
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
    let mean = |v: Vec<f64>| {
        let n = v.len() as f64;
        let m = v.iter().sum::<f64>() / n;
        (m, (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0).max(1.0) / n).sqrt())
    };
    println!("{at} players {players} cards {}: sessions {} to {}, {} hands each, {seconds:.0} s", config.seed, config.first, config.first + config.sessions - 1, config.hands);
    for (a, name) in names.split(';').enumerate() {
        let (m, e) = mean(rows.iter().map(|r| r.bb_per_100[a]).collect());
        let (d, f) = mean(rows.iter().map(|r| r.bb_per_100[a] - r.bb_per_100[0]).collect());
        println!("{m:+8.2} ± {e:5.2} bb/100, more than the first {d:+7.2} ± {f:5.2}, illegal at its table {}  {name}", rows.iter().map(|r| r.illegal[a]).sum::<u64>());
    }
    for (name, bot) in guests {
        println!("{name}: {}", (bot.report)());
    }
    for (_, line) in worst.into_inner().expect("no panics") {
        println!("{line}");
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

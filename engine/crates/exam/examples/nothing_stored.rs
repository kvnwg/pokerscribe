//! Where the outside bot's file has nothing stored, and what other answers there are worth.
//!
//! ```text
//! nothing_stored FILE?tables=DIR KIND STREAM SEED FIRST SESSIONS THREADS [ARM...]
//! ```
//!
//! The first arm is the bot as it is (`plcp:FILE?tables=DIR`), the others are what follows, each on the same cards.
//! One line for every hand in which the first arm had to decide without a stored answer: that decision, and what
//! every arm won in the hand, in big blinds. The last line counts all hands.

use std::collections::BTreeMap;
use std::path::Path;
use std::sync::Mutex;

use arena::{SessionConfig, SessionSeen};
use exam::play::{open, play_seen, Others};
use lbr::PublicState;
use nlhe::{Action, Config, State};
use outside::plcp::reader::Reader;
use outside::plcp::rule;
use serde_json::{json, Value};

/// A hand of the first arm with such a decision, and its place in the session.
type Gap = (usize, Value);

fn text(a: Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "x".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(to) => format!("r{to}"),
    }
}

/// The decisions the bot made without a stored answer in a finished hand: the first one, and how many.
fn gap(reader: &Reader, end: &State, seat: usize) -> Option<Value> {
    let config = Config::new(end.starting_stacks(), 50, 100, 0, end.button()).ok()?;
    let mut s = State::new(&config, *end.deal()).ok()?;
    let (mut first, mut n) = (None, 0);
    for (i, m) in end.history().iter().enumerate() {
        if m.seat as usize == seat {
            let public = PublicState::new(&s);
            let at = reader.situation(&public);
            let hole = s.hole_cards(seat);
            if !reader.answer(&at, hole, s.board()).stored {
                n += 1;
                first.get_or_insert_with(|| {
                    let (w, legal) = (at.walk(), s.legal_actions());
                    let others = rule::opponents(&s);
                    json!({
                        "street": s.street().index(), "others": others,
                        "seat": (seat + 6 - s.button()) % 6,
                        "why": if at.lost() { "lost" } else { "no entry" },
                        "groups": reader.stored_groups(&at),
                        "strange_at": w.strange_at, "lost_at": w.lost_at, "at": i,
                        "pot": s.pot(), "call": legal.call.unwrap_or(0), "in": s.committed()[seat], "behind": s.stacks()[seat],
                        "wins": rule::wins(hole, s.board(), others), "move": text(m.action),
                        "hole": hole, "board": s.board(),
                    })
                });
            }
        }
        s.apply(m.action).ok()?;
    }
    let mut first = first?;
    first["decisions"] = n.into();
    first["history"] = end.history().iter().map(|m| json!([m.seat, text(m.action)])).collect();
    Some(first)
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [file, kind, numbers @ ..] = args.as_slice() else {
        return Err("nothing_stored FILE?tables=DIR KIND STREAM SEED FIRST SESSIONS THREADS [ARM...]".into());
    };
    let number = |i: usize| -> Result<u64, String> {
        let text = numbers.get(i).ok_or("too few arguments")?;
        text.parse().map_err(|_| format!("{text} is not a number"))
    };
    let (path, tables) = file.split_once("?tables=").ok_or("FILE?tables=DIR")?;
    let reader = Reader::open(Path::new(path), Path::new(tables)).map_err(|e| e.to_string())?;
    let plain = format!("plcp:{file}");
    let names: Vec<&str> = std::iter::once(plain.as_str()).chain(numbers[5..].iter().map(String::as_str)).collect();
    let arms = open(&names)?;
    let config = SessionConfig {
        first: number(2)?,
        threads: number(4)? as usize,
        ..SessionConfig::new(number(1)?, number(3)?)
    };
    // By session: what each arm won hand by hand, and the first arm's gaps.
    let all: Mutex<BTreeMap<u64, (Vec<Vec<f64>>, Vec<Gap>)>> = Mutex::default();
    let done = Mutex::new((0u64, vec![(0.0, 0.0); arms.len()]));
    let seen = |x: SessionSeen<'_>| {
        let seat = x.ids.iter().position(|&id| id == 0).expect("the arm sits somewhere");
        let found = if x.arm == 0 { gap(&reader, &x.hand.state, seat) } else { None };
        let mut all = all.lock().expect("no panics");
        let (won, gaps) = all.entry(x.session).or_insert_with(|| (vec![Vec::new(); arms.len()], Vec::new()));
        gaps.extend(found.map(|g| (won[0].len(), g)));
        won[x.arm].push(x.won / 100.0);
        if won[arms.len() - 1].len() == config.hands as usize {
            let (won, gaps) = all.remove(&x.session).expect("it is there");
            drop(all);
            for (hand, mut g) in gaps {
                g["session"] = x.session.into();
                g["hand"] = hand.into();
                g["won"] = won.iter().map(|w| w[hand]).collect();
                println!("{g}");
            }
            let mut done = done.lock().expect("no panics");
            done.0 += 1;
            for (sum, w) in done.1.iter_mut().zip(&won) {
                // The arm minus the first one, in bb/100 of the session.
                let d = w.iter().zip(&won[0]).map(|(a, b)| a - b).sum::<f64>() * 100.0 / w.len() as f64;
                *sum = (sum.0 + d, sum.1 + d * d);
            }
        }
    };
    let rows = play_seen(&config, number(0)?, &Others::weak(kind)?, &arms, &seen)?;
    let illegal: u64 = rows.iter().flat_map(|r| &r.illegal).sum();
    let won = (0..arms.len()).map(|a| rows.iter().map(|r| r.bb_per_100[a]).sum::<f64>() / rows.len() as f64);
    let done = done.into_inner().expect("no panics");
    println!("{}", json!({"all": true, "arms": names, "kind": kind, "sessions": rows.len(), "hands": config.hands, "illegal": illegal,
        "bb_per_100": won.collect::<Vec<_>>(), "minus_first": done.1}));
    Ok(())
}

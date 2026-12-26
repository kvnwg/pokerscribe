//! The door: `POST /v1/act` and `GET /v1/info` on this machine only.
use crate::bot::*;
use crate::cards::*;
use crate::game::*;
use serde_json::{json, Value};
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::Arc;

pub fn serve(brain: Brain, port: u16) {
    let brain = Arc::new(brain);
    let l = TcpListener::bind(("127.0.0.1", port)).unwrap();
    eprintln!("listening on {}", l.local_addr().unwrap());
    for s in l.incoming().flatten() {
        let brain = Arc::clone(&brain);
        std::thread::spawn(move || {
            let _ = talk(&brain, s);
        });
    }
}

fn talk(brain: &Brain, s: TcpStream) -> std::io::Result<()> {
    s.set_nodelay(true)?;
    let mut c = BufReader::new(s);
    loop {
        let (mut head, mut line, mut length) = (String::new(), String::new(), 0);
        if c.read_line(&mut head)? == 0 {
            return Ok(());
        }
        loop {
            line.clear();
            if c.read_line(&mut line)? == 0 {
                return Ok(());
            }
            let l = line.trim().to_ascii_lowercase();
            if let Some(n) = l.strip_prefix("content-length:") {
                length = n.trim().parse().unwrap_or(0);
            }
            if l.is_empty() {
                break;
            }
        }
        let mut body = vec![0; length];
        c.read_exact(&mut body)?;
        let (status, v) = if head.starts_with("GET /v1/info") {
            ("200 OK", json!({"model_id": "weekbot", "blueprint": "self-play", "sizing": "own", "search": "river"}))
        } else if head.starts_with("POST /v1/act") {
            let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| answer(brain, &body)));
            match r {
                Ok(Ok(v)) => ("200 OK", v),
                Ok(Err(e)) => ("422 Unprocessable Entity", json!({"error": e})),
                Err(_) => ("500 Internal Server Error", json!({"error": "crash"})),
            }
        } else {
            ("404 Not Found", json!({}))
        };
        let t = v.to_string();
        c.get_mut().write_all(format!("HTTP/1.1 {status}\r\nContent-Type: application/json\r\nContent-Length: {}\r\n\r\n{t}", t.len()).as_bytes())?;
    }
}

pub fn answer(brain: &Brain, body: &[u8]) -> Result<Value, String> {
    let q: Value = serde_json::from_slice(body).map_err(|e| e.to_string())?;
    let num = |v: &Value| v.as_i64().ok_or("a number is missing".to_string());
    let list = |v: &Value| v.as_array().cloned().ok_or("a list is missing".to_string());
    let players = list(&q["players"])?;
    if players.len() != N || num(&q["small_blind"])? != SB as i64 || num(&q["big_blind"])? != BB as i64 {
        return Err("six seats, blinds 50 and 100".into());
    }
    let button = num(&q["button_seat"])? as usize;
    let place = |seat: i64| (seat as usize + N - button) % N;
    let mut stacks = [0; N];
    for p in &players {
        stacks[place(num(&p["seat"])?)] = num(&p["stack_start"])? as i32;
    }
    let cards = |v: &Value| -> Result<Vec<u8>, String> { Ok(list(v)?.iter().map(|c| parse(c.as_str().unwrap())).collect()) };
    let (hole, board) = (cards(&q["hole_cards"])?, cards(&q["board"])?);
    let mut h = Hand::new(stacks);
    let mut played = vec![];
    for m in list(&q["history"])? {
        let a = match m["type"].as_str() {
            Some("fold") => Act::Fold,
            Some("check" | "call") => Act::Call,
            Some("raise" | "bet") => Act::To(num(&m["to"])? as i32),
            _ => continue,
        };
        if h.over || h.actor as usize != place(num(&m["seat"])?) {
            return Err(format!("not this seat's turn: {m}"));
        }
        h.apply(a);
        played.push(a);
    }
    if h.over || h.actor as usize != place(num(&q["hero_seat"])?) {
        return Err("not my turn".into());
    }
    if board.len() != [0, 3, 4, 5][h.street as usize] {
        return Err("the board doesn't fit the betting".into());
    }
    let (moves, source) = brain.decide(&Seen { stacks, hole: [hole[0], hole[1]], board: &board, played: &played }, BEST);
    let call = h.to_call();
    let tell = |a: Act| match a {
        Act::Fold => json!({"type": "fold"}),
        Act::Call => json!({"type": if call > 0 { "call" } else { "check" }}),
        Act::To(x) => json!({"type": "raise", "to": x}),
    };
    let mut rng = Rng::new(q["options"]["seed"].as_u64().unwrap_or(1));
    let mut x = rng.f();
    let mut pick = moves.iter().max_by(|a, b| a.1.total_cmp(&b.1)).unwrap().0;
    for (a, p) in &moves {
        if *p > 0.0 {
            x -= p;
            if x < 0.0 {
                pick = *a;
                break;
            }
        }
    }
    let probs: Vec<Value> = moves.iter().map(|(a, p)| {
        let mut v = tell(*a);
        v["p"] = json!((*p as f64).clamp(0.0, 1.0));
        v
    }).collect();
    Ok(json!({
        "action": tell(pick),
        "source": source,
        "fallback_reason": null,
        "probs": probs,
        "legal": {
            "fold": call > 0,
            "check": call == 0,
            "call": (call > 0).then(|| json!({"added": call})),
            "raise": h.raise_range().map(|(lo, hi)| json!({"min_to": lo, "max_to": hi})),
        },
        "notes": [],
    }))
}

/// Asks about hands played at random with any bet sizes: every answer must be legal and complete.
pub fn check(brain: &Brain, hands: u64) {
    let mut from = std::collections::BTreeMap::<String, (usize, f64, f64)>::new();
    let mut r = Rng::new(99);
    for _ in 0..hands {
        let deal = crate::train::Deal::new(&brain.t, &mut r);
        let mut h = Hand::new([STACK; N]);
        let mut history = vec![json!({"seat": 1, "type": "post_sb"}), json!({"seat": 2, "type": "post_bb"})];
        while !h.over {
            let i = h.actor as usize;
            let street = ["preflop", "flop", "turn", "river"][h.street as usize];
            let q = json!({"small_blind": 50, "big_blind": 100, "button_seat": 0, "hero_seat": i,
                "hole_cards": deal.hole[i].map(show), "board": deal.board[..[0, 3, 4, 5][h.street as usize]].iter().map(|&c| show(c)).collect::<Vec<_>>(),
                "players": (0..N).map(|s| json!({"seat": s, "stack_start": STACK})).collect::<Vec<_>>(),
                "history": history, "options": {"seed": r.next()}});
            let t = std::time::Instant::now();
            let v = answer(brain, q.to_string().as_bytes()).unwrap();
            let ms = t.elapsed().as_secs_f64() * 1e3;
            let e = from.entry(format!("{street} {}", v["source"])).or_default();
            *e = (e.0 + 1, e.1 + ms, e.2.max(ms));
            let sum: f64 = v["probs"].as_array().unwrap().iter().map(|p| p["p"].as_f64().unwrap()).sum();
            assert!((sum - 1.0).abs() < 1e-3, "{v}");
            let a = match v["action"]["type"].as_str().unwrap() {
                "fold" => { assert!(h.to_call() > 0); Act::Fold }
                "raise" => {
                    let x = v["action"]["to"].as_i64().unwrap() as i32;
                    let (lo, hi) = h.raise_range().unwrap();
                    assert!(lo <= x && x <= hi, "{v}");
                    Act::To(x)
                }
                _ => Act::Call,
            };
            // half the time the hand goes on with something else
            let a = match (r.below(12), h.raise_range()) {
                (0..=5, _) => a,
                (6 | 7, Some((lo, hi))) => Act::To(if r.below(4) == 0 { hi } else { lo + r.below(((hi - lo) / 5 + 1) as usize) as i32 }),
                _ => Act::Call,
            };
            history.push(match a {
                Act::Fold => json!({"seat": i, "street": street, "type": "fold"}),
                Act::Call => json!({"seat": i, "street": street, "type": if h.to_call() > 0 { "call" } else { "check" }}),
                Act::To(x) => json!({"seat": i, "street": street, "type": "raise", "to": x}),
            });
            h.apply(a);
        }
    }
    for (k, (n, ms, top)) in from {
        println!("{k}: {n} answers, {:.2} ms on average, {top:.0} at most", ms / n as f64);
    }
}

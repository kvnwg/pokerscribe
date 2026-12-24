//! The stand-in server: a few lines of HTTP that rebuild the hand from the request with our own rules
//! and answer in the outside bot's format. Also used by the exam's tests.
#![allow(dead_code)]

use std::io::{BufRead, BufReader, Read, Write};
use std::net::{SocketAddr, TcpListener, TcpStream};

use nlhe::{parse_card, Action, Card, Config, Deal, Rng, State};
use serde_json::{json, Value};

/// What the stand-in does wrong, if anything.
#[derive(Clone, Copy, PartialEq)]
pub enum Mood {
    Fine,
    /// Its rules allow a smaller raise than ours.
    OtherRules,
    /// It raises by more than its stack.
    IllegalMove,
    /// It refuses every request.
    Refuses,
    /// It answers, then closes the connection without saying so.
    HangsUp,
    /// Its chances depend on its two cards and the board, but not on the names of the suits. With a pair
    /// it says that its answer comes from a rule.
    ByHand,
    /// Its chances also depend on the name of a suit.
    BySuit,
    /// With a pair it lists only the move it makes, with chance 1, and still says "blueprint".
    OneMove,
}

/// Chances that tell most hands apart: from the ranks, whether the two cards share a suit, and how
/// many cards of the board have the suit of each.
fn weights(q: &Value, mood: Mood, moves: usize) -> Vec<f64> {
    let (mut hole, board) = (cards(&q["hole_cards"]), cards(&q["board"]));
    let on_board = |c: Card| board.iter().filter(|&&b| b % 4 == c % 4).count() as u64;
    hole.sort_by_key(|&c| (c / 4, on_board(c), c));
    let name = if mood == Mood::BySuit { hole[0] % 4 } else { 0 };
    let same = u64::from(hole[0] % 4 == hole[1] % 4);
    let told = hole
        .iter()
        .fold(same, |x, &c| x * 64 + u64::from(c / 4) * 4 + on_board(c));
    let mut rng = Rng::new(told * 4 + u64::from(name));
    let w: Vec<f64> = (0..moves).map(|_| 1.0 + rng.below(1000) as f64).collect();
    let all: f64 = w.iter().sum();
    w.iter().map(|x| x / all).collect()
}

fn cards(v: &Value) -> Vec<Card> {
    let list = v.as_array().expect("a list of cards");
    list.iter()
        .map(|c| parse_card(c.as_str().unwrap()).unwrap())
        .collect()
}

/// The hand the request describes. The cards it doesn't tell are filled from the rest of the
/// deck: a legal move never depends on them.
fn rebuild(q: &Value) -> State {
    let n = |v: &Value| v.as_u64().unwrap() as u32;
    let stacks: Vec<u32> = q["players"]
        .as_array()
        .unwrap()
        .iter()
        .map(|p| n(&p["stack_start"]))
        .collect();
    let button = n(&q["button_seat"]) as usize;
    let config = Config::new(&stacks, n(&q["small_blind"]), n(&q["big_blind"]), 0, button).unwrap();
    let (hole, mut board) = (cards(&q["hole_cards"]), cards(&q["board"]));
    let used: Vec<Card> = hole.iter().chain(&board).copied().collect();
    let mut rest = (0..52u8).filter(|c| !used.contains(c));
    let mut holes: Vec<[Card; 2]> = stacks
        .iter()
        .map(|_| [rest.next().unwrap(), rest.next().unwrap()])
        .collect();
    let told = board.len();
    holes[n(&q["hero_seat"]) as usize] = [hole[0], hole[1]];
    board.extend(rest.take(5 - told));
    let deal = Deal::new(&holes, board.try_into().unwrap()).unwrap();
    let mut s = State::new(&config, deal).unwrap();
    let history = q["history"].as_array().unwrap();
    assert_eq!(history[0]["type"], "post_sb");
    assert_eq!(history[0]["seat"], json!(s.small_blind_seat()));
    assert_eq!(history[1]["type"], "post_bb");
    assert_eq!(history[1]["seat"], json!(s.big_blind_seat()));
    for m in &history[2..] {
        assert_eq!(m["seat"], json!(s.current_player().unwrap()));
        let street = ["preflop", "flop", "turn", "river"][s.street().index()];
        assert_eq!(m["street"], street);
        let action = match m["type"].as_str().unwrap() {
            "fold" => Action::Fold,
            "check" => Action::Check,
            "call" => Action::Call,
            "raise" => Action::RaiseTo(n(&m["to"])),
            other => panic!("{other}"),
        };
        s.apply(action).unwrap();
    }
    assert_eq!(s.current_player(), Some(n(&q["hero_seat"]) as usize));
    assert_eq!(s.board().len(), told, "the board of the street and no more");
    s
}

fn describe(a: Action) -> Value {
    match a {
        Action::Fold => json!({"type": "fold"}),
        Action::Check => json!({"type": "check"}),
        Action::Call => json!({"type": "call"}),
        Action::RaiseTo(to) => json!({"type": "raise", "to": to}),
    }
}

pub fn answer(q: &Value, mood: Mood) -> Value {
    let s = rebuild(q);
    let l = s.legal_actions();
    let mut moves = vec![if l.check { Action::Check } else { Action::Call }];
    if l.fold {
        moves.push(Action::Fold);
    }
    if let Some(r) = l.raise {
        moves.push(Action::RaiseTo(r.min_to));
        if r.max_to > r.min_to {
            moves.push(Action::RaiseTo(r.max_to.min(r.min_to * 2)));
        }
    }
    let seed = q["options"]["seed"].as_u64().unwrap();
    let mut action = moves[Rng::new(seed).below(moves.len() as u64) as usize];
    if mood == Mood::IllegalMove {
        action = Action::RaiseTo(1_000_000);
    }
    let by_hand = matches!(mood, Mood::ByHand | Mood::BySuit);
    let p = if by_hand {
        weights(q, mood, moves.len())
    } else {
        vec![1.0 / moves.len() as f64; moves.len()]
    };
    if by_hand {
        let mut left = Rng::new(seed).below(1 << 20) as f64 / f64::from(1 << 20);
        let at = p.iter().position(|x| {
            left -= x;
            left < 0.0
        });
        action = moves[at.unwrap_or(0)];
    }
    let hole = cards(&q["hole_cards"]);
    let (moves, p) = if mood == Mood::OneMove && hole[0] / 4 == hole[1] / 4 {
        (vec![action], vec![1.0])
    } else {
        (moves, p)
    };
    let ruled = mood == Mood::ByHand && hole[0] / 4 == hole[1] / 4;
    let slack = u32::from(mood == Mood::OtherRules);
    json!({
        "action": describe(action),
        "source": if ruled { "rule" } else { "blueprint" },
        "fallback_reason": ruled.then_some("not stored: a pair"),
        "probs": moves.iter().zip(&p).map(|(&a, p)| {
            let mut v = describe(a);
            v["p"] = json!(p);
            v
        }).collect::<Vec<_>>(),
        "legal": {
            "fold": l.fold,
            "check": l.check,
            "call": l.call.map(|c| json!({"to": 0, "added": c, "all_in": false})),
            "raise": l.raise.map(|r| json!({"min_to": r.min_to - slack, "max_to": r.max_to})),
        },
        "notes": [],
    })
}

fn talk(stream: TcpStream, mood: Mood) {
    let mut conn = BufReader::new(stream);
    loop {
        let (mut line, mut length) = (String::new(), 0);
        loop {
            line.clear();
            if conn.read_line(&mut line).unwrap_or(0) == 0 {
                return;
            }
            if let Some(n) = line.strip_prefix("content-length:") {
                length = n.trim().parse().unwrap();
            }
            if line == "\r\n" {
                break;
            }
        }
        let mut body = vec![0; length];
        conn.read_exact(&mut body).unwrap();
        let (status, text) = if mood == Mood::Refuses {
            ("422 Unprocessable Entity", "{}".to_string())
        } else if body.is_empty() {
            ("200 OK", json!({"model_id": "stand-in"}).to_string())
        } else {
            let q = serde_json::from_slice(&body).unwrap();
            ("200 OK", answer(&q, mood).to_string())
        };
        let head = format!(
            "HTTP/1.1 {status}\r\nContent-Length: {}\r\n\r\n",
            text.len()
        );
        conn.get_mut().write_all((head + &text).as_bytes()).unwrap();
        if mood == Mood::HangsUp {
            return;
        }
    }
}

pub fn stand_in(mood: Mood) -> SocketAddr {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let addr = listener.local_addr().unwrap();
    std::thread::spawn(move || {
        for stream in listener.incoming() {
            let stream = stream.unwrap();
            std::thread::spawn(move || talk(stream, mood));
        }
    });
    addr
}

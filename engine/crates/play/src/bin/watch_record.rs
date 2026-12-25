//! Plays hands between bots and writes them down for the page on which a person watches them (`tools/watch`).
//!
//! ```text
//! watch-record --bot NAME --others NAME --hands 200 --seed N --out FILE
//! ```
//!
//! The names are the table's (`play::seats::open`): `blueprint:FILE?tables=DIR&read=...`, `plcp:FILE?tables=DIR`, `council:...`.
//! `--bot` sits at place 0, `--others` at the five other places. Everybody has 100 big blinds in every hand. Hands are written in the
//! order they were dealt, one a line in a JSON list, and none is left out. At each of the bot's decisions stand the very chances its
//! move was drawn with ([`arena::Player::probabilities`]).

use std::sync::{Arc, Mutex};

use arena::{Agent, Player, View};
use nlhe::Action;
use play::{open, Seat, Settings, Table};
use serde_json::{json, Value};

const PLACES: usize = 6;

/// One decision of the bot: how many moves came before it, what it did, and the chances it drew that from.
struct Decision {
    after: usize,
    did: Action,
    chances: Option<Vec<(Action, f64)>>,
}

/// The bot itself, and somebody who writes down what it says.
struct Watched {
    player: Box<dyn Player>,
    notes: Arc<Mutex<Vec<Decision>>>,
}

impl Player for Watched {
    fn act(&mut self, view: &View<'_>) -> Action {
        let did = self.player.act(view);
        let chances = self.player.probabilities().map(<[_]>::to_vec);
        self.notes.lock().expect("one thread").push(Decision { after: view.history().len(), did, chances });
        did
    }
    fn begin_session(&mut self, session: u64) {
        self.player.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.player.begin_hand(view);
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.player.end_hand(view);
    }
}

/// `f`old, chec`x`, `c`all, `r`aise, and for a raise the street's total bet.
fn letter(action: Action) -> (&'static str, i64) {
    match action {
        Action::Fold => ("f", 0),
        Action::Check => ("x", 0),
        Action::Call => ("c", 0),
        Action::RaiseTo(to) => ("r", i64::from(to)),
    }
}

/// The chances of one decision as `[letter, to, chance]`, adding up to 1, from fold to the biggest raise.
fn chances(d: &Decision) -> Result<Value, String> {
    let given = d.chances.as_ref().ok_or("this bot can't say its chances")?;
    let mut moves: Vec<(&str, i64, f64)> = vec![];
    for &(action, p) in given.iter().filter(|x| x.1 > 0.0) {
        let (name, to) = letter(action);
        match moves.iter_mut().find(|m| (m.0, m.1) == (name, to)) {
            Some(m) => m.2 += p,
            None => moves.push((name, to, p)),
        }
    }
    let all: f64 = moves.iter().map(|m| m.2).sum();
    let did = letter(d.did);
    if !moves.iter().any(|m| (m.0, m.1) == did) {
        return Err(format!("it did {did:?}, which had no chance: {moves:?}"));
    }
    moves.sort_by_key(|m| ("fxcr".find(m.0), m.1));
    Ok(moves.iter().map(|m| json!([m.0, m.1, (m.2 / all * 1e4).round() / 1e4])).collect())
}

fn hand(table: &Table, notes: &[Decision]) -> Result<Value, String> {
    let seen = table.seen();
    let result = &seen["result"];
    if result["illegal"] != 0 {
        return Err("the engine refused a move".into());
    }
    let moves = seen["moves"].as_array().ok_or("no moves")?.iter().enumerate().map(|(i, m)| {
        let street = ["preflop", "flop", "turn", "river"].iter().position(|s| m["street"] == *s);
        let name = match m["action"].as_str() {
            Some("check") => "x",
            Some(a) => &a[..1],
            None => return Err("a move without a name".to_string()),
        };
        let mut line = json!([m["place"], street, name, m["added"], m["to"].as_i64().unwrap_or(0)]);
        if m["place"] == 0 {
            let note = notes.iter().find(|d| d.after == i).ok_or("a move nobody wrote down")?;
            line.as_array_mut().expect("a list").push(chances(note)?);
        }
        Ok(line)
    });
    let moves = moves.collect::<Result<Vec<_>, String>>()?;
    if moves.iter().filter(|m| m[0] == 0).count() != notes.len() {
        return Err("a decision without a move".into());
    }
    Ok(json!({
        "n": seen["hand"], "button": seen["button"], "sb": seen["small_blind"], "bb": seen["big_blind"],
        "cards": table.all_cards()?.iter().map(|c| c.concat()).collect::<Vec<_>>(),
        "board": seen["board"], "moves": moves, "net": result["net"], "showdown": result["showdown"],
        "made": result["made"], "pots": result["pots"],
    }))
}

fn work() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let get = |name: &str| args.iter().position(|a| a == name).and_then(|i| args.get(i + 1)).cloned();
    let need = |name: &str| get(name).ok_or(format!("{name} is missing: --bot NAME --others NAME --hands N --seed N --out FILE"));
    let (bot, others, out) = (need("--bot")?, need("--others")?, need("--out")?);
    let number = |name: &str| need(name)?.parse::<u64>().map_err(|e| format!("{name}: {e}"));
    let (hands, seed) = (number("--hands")?, number("--seed")?);

    let mut names = vec![Some(others); PLACES];
    names[0] = Some(bot);
    let (mut seats, _) = open(&names, None)?;
    let notes = Arc::new(Mutex::new(vec![]));
    if let Seat::Bot(agent) = seats[0].clone() {
        let notes = notes.clone();
        let watched = move || Box::new(Watched { player: agent.player(), notes: notes.clone() }) as Box<dyn Player>;
        seats[0] = Seat::Bot(Agent::new("watched", watched));
    }
    let mut table = Table::new(seats, None, Settings::new(seed))?;
    let mut lines = vec![];
    for n in 1..=hands {
        notes.lock().expect("one thread").clear();
        table.deal()?;
        while table.to_act().is_some() {
            table.bot_moves()?;
        }
        let line = hand(&table, &notes.lock().expect("one thread")).map_err(|e| format!("hand {n}: {e}"))?;
        lines.push(line.to_string());
    }
    std::fs::write(&out, format!("[\n{}\n]\n", lines.join(",\n"))).map_err(|e| format!("{out}: {e}"))?;
    println!("{hands} hands, seed {seed}: {out}");
    Ok(())
}

fn main() {
    if let Err(e) = work() {
        eprintln!("watch-record: {e}");
        std::process::exit(1);
    }
}

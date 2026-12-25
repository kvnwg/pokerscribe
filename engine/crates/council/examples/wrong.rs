//! What the players with a wrong goal are like (`council::wrong`): each sits with five practice players of our own four makers and plays by its file.
//!
//! ```text
//! wrong --dir DIR --tables N --seed N [--sessions 8] [--hands 300] [--threads 4]
//! ```
//!
//! For each: hands it plays by its own will, hands it raises before the flop, how often it folds to a bet and raises after the flop, hands it takes to
//! a showdown of those that saw a flop, the share of its decisions for which its file has an answer, and what it wins (bb/100). To see that the files
//! are trained enough and unlike each other. It chooses nothing.

use std::collections::HashMap;
use std::path::Path;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::seat::visible_state;
use council::dice::Dice;
use council::models::{Kind, Memo, Model};
use council::wrong::{open, Wrong};
use nlhe::{Action, Config, State, Street};

#[allow(dead_code)] // the other programs use the rest
#[path = "players/own.rs"]
mod own;

#[derive(Clone)]
struct Seat(Arc<Wrong>);

impl Player for Seat {
    fn act(&mut self, view: &View<'_>) -> Action {
        let s = visible_state(view);
        let hand = s.hole_cards(s.current_player().expect("somebody to act"));
        Model::Wrong(Arc::clone(&self.0)).act(&s, hand, &mut Memo::default(), &mut Dice::new(mix(view.seed(), s.history().len() as u64)))
    }
}

/// Hands, played, raised before the flop, flops seen, shown, bets faced after the flop, folded to, chances to raise after it, raised, decisions, known.
type Counts = [f64; 11];

fn count(who: &Wrong, s: &State, seat: usize, c: &mut Counts) {
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let (mut played, mut raised) = (false, false);
    for m in s.history() {
        if m.seat as usize == seat {
            let raises = matches!(m.action, Action::RaiseTo(_));
            if at.street() == Street::Preflop {
                played |= raises || m.action == Action::Call;
                raised |= raises;
            } else {
                let bet = at.max_bet() > at.bets()[seat];
                c[5] += bet as u8 as f64;
                c[6] += (bet && m.action == Action::Fold) as u8 as f64;
                c[7] += 1.0;
                c[8] += raises as u8 as f64;
            }
            c[9] += 1.0;
            c[10] += who.knows(&at, s.hole_cards(seat)) as u8 as f64;
        }
        at.apply(m.action).expect("a legal move");
    }
    let flop = s.board().len() >= 3 && (played || !s.is_folded(seat));
    c[0] += 1.0;
    c[1] += played as u8 as f64;
    c[2] += raised as u8 as f64;
    c[3] += flop as u8 as f64;
    c[4] += (flop && !s.is_folded(seat) && s.active_mask().count_ones() >= 2) as u8 as f64;
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let number = |key: &str, usual: u64| args.get(key).map_or(usual, |x| x.parse().expect("a number"));
    let (tables, seed) = (number("tables", 0), number("seed", 0));
    assert!(own::seed(tables) && own::seed(seed), "--tables, --seed: practice seeds");
    let all = open(Path::new(args["dir"])).unwrap_or_else(|e| panic!("{e}"));
    let config = SessionConfig { hands: number("hands", 300) as u32, threads: number("threads", 4) as usize, ..SessionConfig::new(seed, number("sessions", 8)) };
    println!("{:24} plays raises | folds raises shows | known | bb/100", "");
    for who in &all {
        let counts: Mutex<Counts> = Mutex::default();
        let seen = |x: SessionSeen<'_>| {
            let seat = x.ids.iter().position(|&id| id == 0).expect("it sits somewhere");
            count(who, &x.hand.state, seat, &mut counts.lock().expect("no thread has died"));
        };
        let player = Agent::of("wrong", Seat(Arc::clone(who)));
        let table = |s: u64| own::agents(Kind::ALL[s as usize % 4], tables, s);
        let rows = play_sessions(&config, &[player], &table, &seen).expect("a table");
        let c = counts.into_inner().expect("no thread has died");
        let won: f64 = rows.iter().map(|r| r.bb_per_100[0]).sum::<f64>() / rows.len() as f64;
        let part = |a: usize, b: usize| 100.0 * c[a] / c[b].max(1.0);
        println!(
            "{:24} {:5.0} {:6.0} | {:5.0} {:6.0} {:5.0} | {:5.0} | {won:6.0}",
            who.name, part(1, 0), part(2, 0), part(6, 5), part(8, 7), part(4, 3), part(10, 9)
        );
    }
}

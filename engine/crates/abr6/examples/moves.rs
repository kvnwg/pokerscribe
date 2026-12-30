//! What does a trained ABR6 do, and what does each bet bring it? A measurement for `docs/research/runs/adapting/README.md`.
//!
//! ```text
//! moves --policy FILE --against 'blueprint:FILE?read=...' [--tables DIR] --seed N [--first 0] [--sessions 100] [--hands 1000] [--threads 4]
//!       [--five NAME] [--cap FIRST:AGAIN] [--least SHARE] [--out ROWS.csv]
//! ```
//!
//! `--five`: the agent of `search::agents` that sits in the five other seats instead of the target, for example the file with a council. The target still says which
//! sizes the `menu` grid has; a learner with sizes of its own (`wide-t`) needs none then. `--cap`: before the flop the learner's first raise is cut to at most FIRST big blinds (one more for each limper), a later one to at most
//! AGAIN times the bet that stands, or to the least that is allowed; `-` leaves one alone. `--least`: after the flop a bet or raise of the learner under this share of the pot becomes a check or a call. `--out`: a row a session with what the learner won, bb/100, and street by street.
//!
//! It plays as it learned (sampled) against five of the target. Three tables:
//! - **by street**: what it wins in hands that are over for it before the flop (won, folded or all in); in the others, what it would win if everybody checked from the flop on (its share of the pot with
//!   everybody's real cards, over every board that can come, less what it has put in); and what the betting on each street adds to that. It all adds up to its winnings;
//! - **by hand**: hands sorted by the learner's first bet or raise in them (none: what it did instead), how often, and what they brought, in big blinds for 100 of
//!   ALL its hands, so the column adds up to its winnings;
//! - **by bet**: every bet or raise, how often, the pot it was made into, how often everybody folded at once, and what the hand brought from start to end.
//!
//! A size is a share of the pot after calling; before the flop it is big blinds for the first raise and times the bet faced for later ones.

use std::collections::BTreeMap;
use std::path::Path;
use std::sync::{Arc, Mutex};

use abr6::grid::Raises;
use abr6::target::as_shared;
use abr6::{agent, agent_target, target, Grid, Mlp, Pick};
use abstract_game::{pot_fraction, raises_this_street};
use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::Load;
use nlhe::{Action, Card, Deal, State, Street};

/// How many, big blinds won in those hands, big blinds in the pots, how often everybody folded at once.
type Tally = BTreeMap<String, [f64; 4]>;

fn name(state: &State, to: u32) -> String {
    let raises = raises_this_street(state);
    let all_in = state.legal_actions().raise.is_some_and(|r| r.max_to == to);
    let street = ["preflop", "flop", "turn", "river"][state.street().index()];
    let (place, size) = if state.street() == Street::Preflop {
        match raises {
            0 => ("first raise".to_string(), format!("{:.1} bb", to as f64 / state.big_blind() as f64)),
            _ => (format!("raise {}", raises + 1), format!("{:.1} times", to as f64 / state.max_bet() as f64)),
        }
    } else {
        ((if raises == 0 { "bet" } else { "raise" }).to_string(), format!("{:.1} pot", pot_fraction(state, to)))
    };
    format!("{street}, {place}, {}", if all_in { "all in" } else { &size })
}

fn add(tally: &mut Tally, key: String, x: [f64; 4]) {
    for (a, b) in tally.entry(key).or_default().iter_mut().zip(x) {
        *a += b;
    }
}

/// The learner with some of its sizes taken away ([module docs](self), `--cap` and `--least`).
struct Cut {
    learner: Box<dyn Player>,
    first: Option<f64>,
    again: Option<f64>,
    least: f64,
}

impl Player for Cut {
    fn begin_session(&mut self, session: u64) {
        self.learner.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.learner.begin_hand(view);
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.learner.end_hand(view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.learner.act(view);
        let Action::RaiseTo(to) = action else {
            return action;
        };
        if view.street() != Street::Preflop {
            // The share of the pot after calling, as `name` counts it.
            let (stands, mine) = (view.max_bet() as f64, view.bets()[view.seat()] as f64);
            let share = (to as f64 - stands) / (view.pot() as f64 + stands - mine);
            return if share < self.least { view.check_or_call() } else { action };
        }
        let (blind, stands) = (view.big_blind(), view.max_bet());
        let most = if stands > blind {
            self.again.map(|x| x * stands as f64)
        } else {
            let limpers = (0..view.num_players()).filter(|&i| i != view.big_blind_seat() && !view.is_folded(i) && view.bets()[i] == blind).count();
            self.first.map(|x| (x + limpers as f64) * blind as f64)
        };
        match most {
            Some(most) if to as f64 > most => view.raise_to(most.round() as nlhe::Chips),
            _ => action,
        }
    }
}

/// The share of the pot that `me` gets on average over every board that can follow the first `known` cards, if nobody of `active` folds. The pot is one: all have put in the
/// same.
fn share(deal: &Deal, players: usize, known: usize, active: u8, me: usize) -> f64 {
    let card = |c: Card| eval::Card::from_index(c).expect("a card");
    let gone = deal.hole[..players].iter().flatten().chain(&deal.board[..known]).fold(0u64, |x, &c| x | 1 << c);
    let left: Vec<Card> = (0..52).filter(|&c| gone >> c & 1 == 0).collect();
    let (mut won, mut boards) = (0.0, 0.0);
    let mut one = |board: [Card; 5]| {
        let rank = |seat: usize| {
            let [a, b] = deal.hole[seat];
            eval::eval7(&[board[0], board[1], board[2], board[3], board[4], a, b].map(card))
        };
        let mine = rank(me);
        let mut ties = 1.0;
        boards += 1.0;
        for seat in (0..players).filter(|&i| i != me && active >> i & 1 == 1) {
            let theirs = rank(seat);
            if theirs > mine {
                return;
            }
            ties += f64::from(u8::from(theirs == mine));
        }
        won += 1.0 / ties;
    };
    let mut board = deal.board;
    match known {
        3 => {
            for (i, &a) in left.iter().enumerate() {
                for &b in &left[i + 1..] {
                    (board[3], board[4]) = (a, b);
                    one(board);
                }
            }
        }
        4 => {
            for &a in &left {
                board[4] = a;
                one(board);
            }
        }
        _ => one(board),
    }
    won / boards
}

/// What `me` wins in chips if everybody still there checks from here on.
fn worth(state: &State, deal: &Deal, me: usize) -> f64 {
    state.pot() as f64 * share(deal, state.num_players(), state.street().board_len(), state.active_mask(), me) - state.committed()[me] as f64
}

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, or: u64| flags.get(k).map_or(Ok(or), |x| x.parse::<u64>().map_err(|_| format!("--{k}: a number")));
    let policy = Mlp::load(Path::new(&get("policy")?))?;
    let grid = Grid::named(&policy.grid.clone().ok_or("the policy names no grid")?, false)?;
    let five = flags.get("five").map(|name| search::agents::agent(name, 0, &nlhe::Rake::NONE)).transpose()?;
    let against = match (flags.get("against"), &five) {
        (None, Some(five)) if grid.raises != Raises::Menu => agent_target(five.clone()),
        _ => target(&get("against")?, flags.get("tables").map(Path::new), Load::Read)?,
    };
    let other = five.unwrap_or_else(|| lbr6::strategy_agent("target", as_shared(&against)));
    let five = vec![other; 5];
    let mut learner = agent("ABR6", Arc::new(policy), grid, against, Pick::Sample);
    if flags.contains_key("cap") || flags.contains_key("least") {
        let cap = flags.get("cap").map_or("-:-", |x| x);
        let least: f64 = flags.get("least").map_or(Ok(0.0), |x| x.parse().map_err(|_| format!("--least {x}: a share of the pot")))?;
        let one = |x: &str| if x == "-" { Ok(None) } else { x.parse::<f64>().map(Some).map_err(|_| format!("--cap {cap}: FIRST:AGAIN")) };
        let (first, again) = cap.split_once(':').ok_or_else(|| format!("--cap {cap}: FIRST:AGAIN"))?;
        let (first, again, whole) = (one(first)?, one(again)?, learner);
        learner = Agent::new("ABR6 cut", move || Box::new(Cut { learner: whole.player(), first, again, least }));
    }
    let config = SessionConfig {
        hands: num("hands", 1000)? as u32,
        threads: num("threads", 4)? as usize,
        first: num("first", 0)?,
        ..SessionConfig::new(get("seed")?.parse().map_err(|_| "--seed: a number")?, num("sessions", 100)?)
    };
    let tallies: Mutex<[Tally; 2]> = Mutex::default();
    // By session: what each street has brought, in big blinds, and the hands that saw a flop.
    let streets: Mutex<BTreeMap<u64, [f64; 6]>> = Mutex::default();
    let seen = |s: SessionSeen<'_>| {
        let state = &s.hand.state;
        let table = nlhe::Config::new(state.starting_stacks(), state.small_blind(), state.big_blind(), state.ante(), state.button());
        let mut now = State::from_seed(&table.expect("a table"), 0);
        let (bb, won) = (state.big_blind() as f64, s.won / state.big_blind() as f64);
        let mut mine = Vec::new();
        let mut called = false;
        let me = s.ids.iter().position(|&id| id == 0).expect("the learner sits somewhere");
        // What the learner has at the start of each street that is played, folded hands as they ended.
        let mut stands = vec![];
        let mut street = Street::Preflop;
        for (i, m) in state.history().iter().enumerate() {
            if m.street != street {
                street = m.street;
                if !now.is_folded(me) {
                    stands.push(worth(&now, state.deal(), me) / bb);
                } else if !stands.is_empty() {
                    stands.push(won);
                }
            }
            if s.ids[m.seat as usize] == 0 {
                match m.action {
                    Action::RaiseTo(to) => {
                        let alone = state.history()[i + 1..].iter().all(|m| m.action == Action::Fold);
                        mine.push((name(&now, to), [1.0, won, now.pot() as f64 / bb, f64::from(u8::from(alone))]));
                    }
                    Action::Call => called = true,
                    _ => {}
                }
            }
            now.apply(m.action).expect("it was played");
        }
        // The arena's own figure of a hand that is all in with a flop on the table, against ours. Odd chips of a shared pot are left out here.
        if let (Some(known @ 3..=4), false) = (arena::all_in_runout(state), state.is_folded(me)) {
            let mine = (state.pot() as f64 * share(state.deal(), state.num_players(), known, state.active_mask(), me) - state.committed()[me] as f64) / bb;
            assert!((mine - won).abs() < 0.01, "all in: {mine} here, {won} in the arena");
        }
        let mut brought = [0.0; 6];
        if stands.is_empty() {
            brought[0] = won;
        } else {
            brought[1] = stands[0];
            for (i, &here) in stands.iter().enumerate() {
                brought[2 + i] = stands.get(i + 1).unwrap_or(&won) - here;
            }
            brought[5] = 1.0;
        }
        for (a, b) in streets.lock().expect("no panics").entry(s.session).or_default().iter_mut().zip(brought) {
            *a += b;
        }
        let first = mine.first().map_or_else(|| (if called { "no bet, called" } else { "no bet, no call" }).to_string(), |x| x.0.clone());
        let mut all = tallies.lock().expect("no panics");
        add(&mut all[0], first, [1.0, won, 0.0, 0.0]);
        for (key, x) in mine {
            add(&mut all[1], key, x);
        }
    };
    let rows = play_sessions(&config, &[learner], &|_| five.clone(), &seen).map_err(|e| e.to_string())?;
    if let Some(out) = flags.get("out") {
        let all = streets.lock().expect("no panics");
        let more = |s: &u64| all[s].map(|x| format!(",{:.4}", 100.0 * x / f64::from(config.hands))).concat();
        let text: String = rows.iter().map(|r| format!("{},{:.4},{}{}\n", r.session, r.bb_per_100[0], r.illegal[0], more(&r.session))).collect();
        std::fs::write(out, format!("session,learner,illegal,before_flop,checked_down,flop,turn,river,flops\n{text}")).map_err(|e| format!("{out}: {e}"))?;
    }
    let hands = (config.sessions * u64::from(config.hands)) as f64;
    let mean = rows.iter().map(|r| r.bb_per_100[0]).sum::<f64>() / rows.len() as f64;
    let var = rows.iter().map(|r| (r.bb_per_100[0] - mean).powi(2)).sum::<f64>() / (rows.len().max(2) - 1) as f64;
    println!("{mean:+.1} ± {:.1} bb/100 in {hands} hands, {} illegal moves", (var / rows.len() as f64).sqrt(), rows.iter().map(|r| r.illegal[0]).sum::<u64>());
    let by: Vec<[f64; 6]> = streets.into_inner().expect("no panics").into_values().map(|x| x.map(|v| 100.0 * v / f64::from(config.hands))).collect();
    println!("\nBy street, bb for 100 of all its hands");
    for (i, word) in ["out, over or all in before the flop", "the others, if all check from the flop on", "betting on the flop", "betting on the turn", "betting on the river", "hands of 100 that go on after the flop"].iter().enumerate() {
        let mean = by.iter().map(|x| x[i]).sum::<f64>() / by.len() as f64;
        let var = by.iter().map(|x| (x[i] - mean).powi(2)).sum::<f64>() / (by.len().max(2) - 1) as f64;
        println!("  {word:42} {mean:+8.1} ± {:.1}", (var / by.len() as f64).sqrt());
    }
    let all = tallies.into_inner().expect("no panics");
    println!("\nBy hand, sorted by the learner's first bet: share of its hands, bb for 100 of all its hands");
    let mut by: Vec<_> = all[0].iter().collect();
    by.sort_by(|a, b| b.1[1].total_cmp(&a.1[1]));
    for (key, x) in by.iter().filter(|(_, x)| x[0] >= 0.0005 * hands) {
        println!("  {key:36} {:5.1}%  {:+8.1}", 100.0 * x[0] / hands, 100.0 * x[1] / hands);
    }
    println!("\nBy bet: how many for 100 hands, bb in the pot before it, everybody folds at once, bb the hand brings");
    let mut by: Vec<_> = all[1].iter().collect();
    by.sort_by(|a, b| b.1[0].total_cmp(&a.1[0]));
    for (key, x) in by.iter().filter(|(_, x)| x[0] >= 0.001 * hands) {
        println!("  {key:36} {:5.1}  {:6.1}  {:3.0}%  {:+7.1}", 100.0 * x[0] / hands, x[2] / x[0], 100.0 * x[3] / x[0], x[1] / x[0]);
    }
    Ok(())
}

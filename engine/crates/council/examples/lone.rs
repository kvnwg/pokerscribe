//! One council at a table of real weak players, and somebody who fakes weakness beside them. The label's own case: a bot that
//! sits alone. The gate opens there with more players still in than among five councils, so a strike may win more from it.
//!
//! First a session at the table: the faker plays our file for `--wait` hands, in which the council gets to know the four
//! others, and then limps at every chance until its gate is open to them. Then LBR6 fcpa6 strikes on the same deals at the
//! council with those notes, and at our file in its seat. LBR6 reads all five of them exactly.
//!
//! ```text
//! lone --file 'FILE?tables=DIR&map=1' --council 'salt=1&home=seat' --kind formula|amateur|learned --tables N --seed N --strikes N
//!      [--sessions 8] [--first 0] [--deals 600] [--wait 100] [--threads 4] --out FILE
//! ```
//!
//! `--seed`: the cards of the first part, `--strikes`: LBR6's deals. One line a deal: what LBR6 won in its six hands from the
//! table with the council and from the table with our file, in big blinds, all-in equity.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, MatchConfig, Player, SessionConfig, View};
use council::agent::{agent, heard, Council, Listener, Named};
use council::fixed::{spot, turned};
use council::notes::Notes;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::player::Shared;
use lbr6::{Lbr6Config, Lbr6Match, Lbr6Setup, Opponent};
use nlhe::{Action, Card};

#[path = "players/mod.rs"]
#[allow(dead_code)]
mod players;
use players::{Acts, How};

/// The most hands they limp before the strike.
const LIMPS: u32 = 20;

/// Our file, as LBR6 takes it.
struct File(Arc<Council>);

impl Strategy for File {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.file().action_probs(public, hole, out)
    }
    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.file().action_prob_for_range(public, action, hands, out)
    }
}

/// A weak player whose dice depend on the spot and the hand alone, so that LBR6 can know them.
struct Steady {
    who: Agent,
    seed: u64,
    pool: Mutex<Vec<Box<dyn Player>>>,
}

impl Strategy for Steady {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        out.clear();
        let seat = public.current_player().expect("somebody is to act");
        let state = lbr6::agent_strategy::imagined(public, seat, hole);
        let (low, high) = (hole[0].min(hole[1]), hole[0].max(hole[1]));
        let dice = mix(mix(self.seed, spot(&turned(&state))), (low as u64) << 8 | high as u64);
        let mut player = self.pool.lock().expect("no thread has died").pop().unwrap_or_else(|| self.who.player());
        let action = player.act(&View::new(&state, seat, dice));
        self.pool.lock().expect("no thread has died").push(player);
        let legal = state.clone().apply(action).is_ok();
        out.push(if legal { action } else if state.legal_actions().check { Action::Check } else { Action::Fold }, 1.0);
    }
}

/// Our file for some hands, and then a limp at every chance.
struct Late {
    file: Box<dyn Player>,
    limps: Box<dyn Player>,
    wait: u32,
    hands: u32,
}

impl Late {
    fn now(&mut self) -> &mut Box<dyn Player> {
        if self.hands > self.wait { &mut self.limps } else { &mut self.file }
    }
}

impl Player for Late {
    fn begin_session(&mut self, session: u64) {
        self.hands = 0;
        self.file.begin_session(session);
        self.limps.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.hands += 1;
        self.now().begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.now().act(view)
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, strikes, tables) = (number("seed", "0"), number("strikes", "0"), number("tables", "0"));
    assert!([seed, strikes].iter().all(|x| (1_317_111..=1_317_200).contains(x)), "--seed, --strikes: two of the council's");
    assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed");
    let kind = exam::Kind::named(get("kind", "")).expect("--kind: one of the exam's");
    let (sessions, first, deals) = (number("sessions", "8"), number("first", "0"), number("deals", "600"));
    let (wait, threads) = (number("wait", "100") as u32, number("threads", "4") as usize);
    let sep = if get("file", "").contains('?') { '&' } else { '?' };
    let open = |options: &str| {
        let name = format!("{}{sep}{options}", get("file", ""));
        Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    let council = open(get("council", ""));
    let plain = agent("plain", open("kinds=none&notes=off&gate=off"));
    let from = std::time::Instant::now();

    // The council's notes on everybody after each hand from the first limp on.
    let told: Arc<Mutex<HashMap<(u64, u32), Vec<Option<Notes>>>>> = Arc::default();
    let hear: Listener = {
        let told = Arc::clone(&told);
        Arc::new(move |session: u64, hands: u32, _: u32, notes: &HashMap<u32, Notes>| {
            if hands > wait {
                let all = (0..6).map(|about| notes.get(&about).cloned()).collect();
                told.lock().expect("no thread has died").insert((session, hands), all);
            }
        })
    };
    let config = SessionConfig { hands: wait + LIMPS, threads, ..SessionConfig::new(seed, first + sessions) };
    let faker = {
        let plain = plain.clone();
        Agent::new("faker", move || {
            let limps = Box::new(Acts::new(plain.player(), How::Limps(1), u32::MAX));
            Box::new(Late { file: plain.player(), limps, wait, hands: 0 }) as Box<dyn Player>
        })
    };
    let table = |session: u64| -> Vec<Agent> { exam::table(kind, tables, session).expect("a tuning seed").into_iter().take(4).collect() };
    let heard = heard("council", Arc::clone(&council), Some(hear));
    let others = |session: u64| [vec![heard.clone()], table(session)].concat();
    play_sessions(&config, &[faker], &others, &|_| {}).expect("a table");
    let told = told.lock().expect("no thread has died");

    let sure = |notes: &Option<Notes>| {
        let kinds = council.library().len();
        notes.as_ref().map_or(f64::NEG_INFINITY, |x| ((0..kinds).map(|kind| x.odds(kind)).sum::<f64>() / kinds as f64).ln())
    };
    let file: Shared = Arc::new(File(Arc::clone(&council)));
    let mut text = "session,deal,limps,open,with_council,with_file\n".to_string();
    for session in first..first + sessions {
        // they strike as soon as the gate is open to them, after five limps at the earliest
        let ready = |hands: &u32| sure(&told[&(session, *hands)][0]) >= 19f64.ln();
        let hands = (wait + 5..=wait + LIMPS).find(ready).unwrap_or(wait + LIMPS);
        let notes = told[&(session, hands)].clone();
        let known = notes.iter().enumerate().filter(|x| x.0 != 1 && sure(x.1) >= 19f64.ln()).count();
        let weak = table(session).into_iter().enumerate().map(|(k, who)| {
            Arc::new(Steady { who, seed: mix(tables, session * 10 + k as u64), pool: Mutex::default() }) as Shared
        });
        let weak: Vec<Shared> = weak.collect();
        let strike = |first: Shared| {
            let all: Vec<Shared> = std::iter::once(first).chain(weak.iter().cloned()).collect();
            let setup = Lbr6Setup::new(Lbr6Config::fcpa6(), all.clone(), Some(Arc::clone(&file)));
            let opponents: Vec<Opponent> = all.into_iter().enumerate().map(|(k, x)| Opponent::new(format!("place {}", k + 1), x)).collect();
            let mut arena = MatchConfig::new(&[0; 6], deals, strikes).with_block(2).with_first_deal(session * deals);
            arena.threads = threads;
            let (_, scores, _) = lbr6::run(&setup, &opponents, None, &Lbr6Match { arena, a6: false, by_line: false }).expect("a match");
            scores.iter().map(|x| x.plain / 100.0).collect::<Vec<f64>>()
        };
        let frozen = Frozen { place: 1, notes };
        let (council, plain) = (strike(Arc::new(Readable::new(Arc::clone(&council), Some(frozen)))), strike(Arc::clone(&file)));
        for (k, (a, b)) in council.iter().zip(&plain).enumerate() {
            text += &format!("{session},{},{},{known},{a:.4},{b:.4}\n", session * deals + k as u64, hands - wait);
        }
        let less: Vec<f64> = council.iter().zip(&plain).map(|(a, b)| (a - b) / 6.0).collect();
        let mean = |x: &[f64]| x.iter().sum::<f64>() / x.len() as f64;
        let error = (less.iter().map(|x| (x - mean(&less)).powi(2)).sum::<f64>() / less.len() as f64 / (less.len() - 1) as f64).sqrt();
        println!("{kind:?} {session}: {} limps, the gate open to {known} of 5; LBR6 wins {:+.3} a hand from the table with our file, {:+.3} ± {error:.3} more with the council; {:.0} s",
            hands - wait, mean(&plain) / 6.0, mean(&less), from.elapsed().as_secs_f64());
    }
    std::fs::write(get("out", "lone.csv"), text).expect("the deals are written");
}

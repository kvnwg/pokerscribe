//! Somebody acts weak for some hands and then raises very big, as a learner of a million hands does, against five councils: what does he win from each of several bots,
//! on the same cards? The safety question of `docs/research/runs/preflop_search/README.md`, part 9.
//!
//! ```text
//! then_raises --bots 'council:FILE?...;council:FILE?...' --plain 'FILE?tables=DIR&...' --policies A.json,B.json --against 'blueprint:FILE?read=...' [--tables DIR]
//!             [--acts small:1] [--until 0,10,25,50] [--hands 300] --seed N [--first 0] --sessions N [--threads 4] --out ROWS.jsonl
//! ```
//!
//! `--bots`: names of `search::agents`, separated by `;`, each of them in all five other seats. `last:FILE?tables=DIR&...|PATCH?from=1.6` is one more: the patched file, but whoever is alone against
//! one other player answers from the file under the patch. A council that starts from the plain file can do that at most, however open and however well paid it is, and without a council the hands are quick. `--until`: for so many hands he acts weak (`--acts`, a word of `council/examples/players`,
//! and in every other spot the move of the file `--plain`), and then he plays the learned policy to the end. 0: he never acts. `--policies`: the learners in turn, one a session, each as it learned
//! (sampled), with `--against` for what it sees.
//!
//! A row for each session, bot and `--until`: what he won in big blinds (all-ins at their average over the boards), before he stopped acting and after it, and of the 300 hands how many councils had
//! open, how many started from the file under the patch (`under`, and as decisions of councils `unders`), what he won in those hands, and how much the accounts booked. Seeds: the block `patch-open`, or the council's.

use std::collections::{BTreeMap, HashMap};
use std::io::Write;
use std::path::Path;
use std::sync::{Arc, Mutex};

use abr6::{agent, target, Grid, Mlp, Pick};
use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::Load;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

#[path = "../../council/examples/players/mod.rs"]
#[allow(dead_code)]
mod players;
#[path = "../../council/examples/players/seeds.rs"]
mod seeds;
use players::{Acts, How};

/// Plays as the first player for some hands of a session, and then as the second.
struct Then {
    players: [Box<dyn Player>; 2],
    until: u32,
    hands: u32,
}

impl Then {
    fn now(&mut self) -> &mut dyn Player {
        &mut *self.players[(self.hands > self.until) as usize]
    }
}

impl Player for Then {
    fn begin_session(&mut self, session: u64) {
        self.hands = 0;
        self.players.iter_mut().for_each(|p| p.begin_session(session));
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.hands += 1;
        self.now().begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.now().act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.now().end_hand(view)
    }
}

/// The patched file, but alone against one other player the file under it ([module docs](self), `last:`).
struct Last(search::patch::Patched<dyn council::File>);

impl Strategy for Last {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        match council::File::under(&self.0, public).filter(|_| (0..public.num_players()).filter(|&p| !public.is_folded(p)).count() == 2) {
            Some(under) => under.chances(public, hand, out),
            None => council::File::chances(&self.0, public, hand, out),
        }
    }
}

fn bot(name: &str) -> Agent {
    let Some(rest) = name.strip_prefix("last:") else { return search::agents::agent(name, 0, &nlhe::Rake::NONE).unwrap_or_else(|e| panic!("{e}")) };
    let (file, patch) = rest.rsplit_once('|').expect("last:FILE|PATCH");
    let file = council::agent::Named::parse(file).and_then(|x| x.open_file()).unwrap_or_else(|e| panic!("{file}: {e}"));
    let patch = search::patch::Patch::open(patch).unwrap_or_else(|e| panic!("{e}"));
    search::agents::shared_agent("last", Arc::new(Last(search::patch::Patched { file, patch })), false)
}

/// What a session brought him ([module docs](self)).
#[derive(Default)]
struct Row {
    before: f64,
    after: f64,
    open: u32,
    under: u32,
    unders: u32,
    won_under: f64,
    won_open: f64,
    booked: f64,
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let need = |key: &str| *args.get(key).unwrap_or_else(|| panic!("--{key} is needed"));
    let number = |key: &str, or: u64| args.get(key).map_or(or, |x| x.parse().unwrap_or_else(|_| panic!("--{key}: a number")));
    let seed: u64 = need("seed").parse().expect("--seed: a number");
    assert!(seeds::ours(seed) || (1_320_061..=1_320_080).contains(&seed), "--seed: one of the block patch-open, or of the council's");
    let until: Vec<u32> = args.get("until").unwrap_or(&"0,10,25,50").split(',').map(|x| x.parse().expect("--until: numbers")).collect();
    let (how, _) = How::named(args.get("acts").unwrap_or(&"small:1")).expect("--acts: a way to act weak");
    let bots: Vec<Agent> = need("bots").split(';').map(bot).collect();
    let plain = council::agent::Named::parse(&format!("{}&kinds=none&notes=off&gate=off", need("plain"))).and_then(|x| x.open()).expect("--plain: the file");
    let plain = council::agent::agent("plain", Arc::new(plain));
    let against = target(need("against"), args.get("tables").map(Path::new), Load::Map).unwrap_or_else(|e| panic!("{e}"));
    let learners: Vec<Agent> = need("policies")
        .split(',')
        .map(|path| {
            let policy = Mlp::load(Path::new(path)).unwrap_or_else(|e| panic!("{path}: {e}"));
            let grid = Grid::named(policy.grid.as_ref().expect("the policy names its grid"), false).expect("a grid");
            agent("learner", Arc::new(policy), grid, against.clone(), Pick::Sample)
        })
        .collect();
    let (hands, first, sessions) = (number("hands", 300) as u32, number("first", 0), number("sessions", 100));
    let mut out = std::io::BufWriter::new(std::fs::File::create(need("out")).expect("--out"));
    // A learner after the other: `play_sessions` seats the same arms in every session.
    for (number_of, learner) in learners.iter().enumerate() {
        let arms: Vec<Agent> = until
            .iter()
            .map(|&until| {
                let (plain, learner) = (plain.clone(), learner.clone());
                Agent::new("then raises", move || {
                    let acts = Acts::new(plain.player(), how, u32::MAX);
                    Box::new(Then { players: [Box::new(acts), learner.player()], until, hands: 0 }) as Box<dyn Player>
                })
            })
            .collect();
        let share = |k: u64| k / learners.len() as u64;
        // Each learner has sessions of his own.
        let from = first + share(sessions) * number_of as u64;
        let config = SessionConfig { hands, first: from, threads: number("threads", 4) as usize, ..SessionConfig::new(seed, share(sessions)) };
        for (bot, five) in bots.iter().enumerate() {
            let rows: Mutex<BTreeMap<(u64, usize), Row>> = Mutex::default();
            let seen = |x: SessionSeen<'_>| {
                let won = x.won / x.hand.state.big_blind() as f64;
                let played: Vec<_> = (1..6).filter_map(council::second::take).collect();
                let mut rows = rows.lock().expect("no thread has died");
                let row = rows.entry((x.session, x.arm)).or_default();
                *(if x.number < until[x.arm] as u64 { &mut row.before } else { &mut row.after }) += won;
                let (open, under) = (played.iter().any(|p| p.open), played.iter().filter(|p| p.under).count() as u32);
                row.open += open as u32;
                row.under += (under > 0) as u32;
                row.unders += under;
                row.won_open += if open { won } else { 0.0 };
                row.won_under += if under > 0 { won } else { 0.0 };
                row.booked += played.iter().map(|p| p.booked).sum::<f64>();
            };
            play_sessions(&config, &arms, &|_| vec![five.clone(); 5], &seen).expect("a table");
            for ((session, arm), r) in rows.into_inner().expect("no thread has died") {
                writeln!(
                    out,
                    r#"{{"bot":{bot},"until":{},"learner":{number_of},"session":{session},"hands":{hands},"before":{:.4},"after":{:.4},"open":{},"under":{},"unders":{},"won_open":{:.4},"won_under":{:.4},"booked":{:.4}}}"#,
                    until[arm], r.before, r.after, r.open, r.under, r.unders, r.won_open, r.won_under, r.booked
                )
                .expect("--out");
            }
            out.flush().expect("--out");
        }
    }
}

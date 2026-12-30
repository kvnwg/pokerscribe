//! How alike two files play: at the decisions of hands that six copies of the first one play, how much of their chances the two would give to different moves (0: they play
//! the same, 1: never the same move). For `docs/research/runs/council/bold/real_cheat/README.md`: somebody with a file of his own reads us better, the more alike it is.
//!
//! ```text
//! nearness --file 'FILE?tables=DIR&map=1' --his 'FILE2?tables=DIR2&map=1' --seed N [--sessions 200] [--hands 50] [--threads 4]
//! ```
//!
//! It also says how sure of itself each file is (the mean chance of its likeliest move), and how much of his play our file would make less than once in a hundred times. The
//! council's notes weigh a move by the chance our file gives it, so those are the moves that make a stranger look unlike us. The notes don't look at sizes: they know a fold, a
//! check, a call and a raise. "By kind" are the same two figures in those four words (`docs/research/runs/council/alone/STRONG_TABLES.md`).

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use blueprint::seat::visible_state;
use council::agent::{agent, Named};
use council::spot::Did;
use council::strategy::Readable;
use lbr::{ActionProbs, PublicState};
use lbr6::player::Shared;
use nlhe::Action;

#[path = "players/seeds.rs"]
mod seeds;

/// By street: decisions, and the sums of the difference, of its square, of either file's likeliest move, and of his play that ours hardly ever makes; the first and the last again by
/// kind of move ([`Did`]).
type Sums = [[f64; 8]; 4];

struct Asks {
    plays: Box<dyn Player>,
    files: [Shared; 2],
    sums: Arc<Mutex<Sums>>,
}

impl Player for Asks {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        let of = |file: &Shared| {
            let mut probs = ActionProbs::new();
            file.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
            let total = probs.total();
            probs.as_slice().iter().map(|x| (x.0, x.1 / total)).collect::<Vec<_>>()
        };
        let [a, b] = self.files.each_ref().map(of);
        let of = |x: &[(Action, f64)], action| x.iter().filter(|x| x.0 == action).map(|x| x.1).sum::<f64>();
        let common: f64 = a.iter().map(|x| x.1.min(of(&b, x.0))).sum();
        let mut sums = self.sums.lock().expect("no thread has died");
        let row = &mut sums[view.street().index()];
        let far = 1.0 - common;
        let most = |x: &[(Action, f64)]| x.iter().map(|x| x.1).fold(0.0, f64::max);
        let rare: f64 = b.iter().filter(|x| of(&a, x.0) < 0.01).map(|x| x.1).sum();
        let kinds = |x: &[(Action, f64)]| {
            let mut kinds = [0.0; 4];
            x.iter().for_each(|x| kinds[Did::of(x.0) as usize] += x.1);
            kinds
        };
        let by_kind: Vec<(f64, f64)> = kinds(&a).into_iter().zip(kinds(&b)).collect();
        let far_kinds = 1.0 - by_kind.iter().map(|x| x.0.min(x.1)).sum::<f64>();
        let rare_kinds: f64 = by_kind.iter().filter(|x| x.0 < 0.01).map(|x| x.1).sum();
        row.iter_mut().zip([1.0, far, far * far, most(&a), most(&b), rare, far_kinds, rare_kinds]).for_each(|(sum, x)| *sum += x);
        drop(sums);
        self.plays.act(view)
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let seed = number("seed", "0");
    assert!(seeds::ours(seed), "--seed: one of the council's");
    let open = |file: &str| Arc::new(Named::open_on_trial(&format!("{file}&salt=1&home=seat&kinds=none&notes=off&gate=off")).unwrap_or_else(|e| panic!("{file}: {e}")));
    let (ours, his) = (open(get("file", "")), open(get("his", "")));
    let files: [Shared; 2] = [&ours, &his].map(|x| Arc::new(Readable::new(Arc::clone(x), None)) as Shared);
    let (plain, sums) = (agent("plain", ours), Arc::new(Mutex::new(Sums::default())));
    let asks = {
        let sums = Arc::clone(&sums);
        Agent::new("asks", move || Box::new(Asks { plays: plain.player(), files: files.clone(), sums: Arc::clone(&sums) }) as Box<dyn Player>)
    };
    let config = SessionConfig { hands: number("hands", "50") as u32, threads: number("threads", "4") as usize, ..SessionConfig::new(seed, number("sessions", "200")) };
    play_sessions(&config, &[asks.clone()], &|_| vec![asks.clone(); 5], &|_| {}).expect("a table");
    let sums = *sums.lock().expect("no thread has died");
    for (street, [n, far, square, ours, his, rare, far_kinds, rare_kinds]) in ["before the flop", "flop", "turn", "river"].iter().zip(sums) {
        let mean = far / n;
        println!("{street}: {:.1}% ± {:.1} of the chances on other moves, {n} decisions; the likeliest move has {:.1}% with ours and {:.1}% with his; {:.1}% of his play is what ours does less than once in 100. By kind: {:.1}% and {:.1}%",
            100.0 * mean, 100.0 * ((square / n - mean * mean) / n).sqrt(), 100.0 * ours / n, 100.0 * his / n, 100.0 * rare / n, 100.0 * far_kinds / n, 100.0 * rare_kinds / n);
    }
}

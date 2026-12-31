//! How long a named bot thinks about a move at a table of two (`docs/research/runs/two_players/README.md`, section 9).
//!
//! ```text
//! two_clock BOT OTHER HANDS SEED [STACK_BB]
//! ```
//!
//! BOT and OTHER are any names the arena takes (`blueprint:FILE?...`, `over:THINKING@blueprint:FILE?...`). They play HANDS hands, the button going round, one
//! after the other, on the threads of `RAYON_NUM_THREADS`. Only BOT is timed, from the complete hand handed over to its move back; opening it is not in it.
//! Printed for every street and in all: the moves, and in milliseconds the median, the 95th and 99th of a hundred (nearest rank) and the longest.

use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{mix, play_hand_known, Agent, Decisions, Player, View};
use nlhe::{Action, Config, Deal, Rake, Street};

type Times = Arc<Mutex<Vec<(Street, f64)>>>;

struct Timed {
    bot: Box<dyn Player>,
    times: Times,
}

impl Player for Timed {
    fn begin_session(&mut self, session: u64) {
        self.bot.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.bot.begin_hand(view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let start = Instant::now();
        let action = self.bot.act(view);
        self.times.lock().unwrap().push((view.street(), start.elapsed().as_secs_f64() * 1e3));
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.bot.end_hand(view);
    }
}

fn line(what: &str, mut ms: Vec<f64>) {
    if ms.is_empty() {
        return println!("{what:<8} no move");
    }
    ms.sort_by(f64::total_cmp);
    let rank = |share: f64| ms[((share * ms.len() as f64).ceil() as usize).clamp(1, ms.len()) - 1];
    println!("{what:<8} {:>7} moves, ms: median {:.3}, p95 {:.3}, p99 {:.3}, longest {:.3}", ms.len(), rank(0.5), rank(0.95), rank(0.99), ms[ms.len() - 1]);
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    assert!(a.len() == 4 || a.len() == 5, "two_clock BOT OTHER HANDS SEED [STACK_BB]");
    let (hands, seed): (u64, u64) = (a[2].parse().expect("HANDS"), a[3].parse().expect("SEED"));
    let stack = a.get(4).map_or(100, |x| x.parse::<u32>().expect("STACK_BB")) * 100;
    let open = |name: &str| -> Agent { search::agents::agent(name, 0, &Rake::NONE).unwrap_or_else(|e| panic!("{name}: {e}")) };
    let start = Instant::now();
    let bot = open(&a[0]);
    println!("{}\n    opened in {:.2} s, {} threads", a[0], start.elapsed().as_secs_f64(), rayon::current_num_threads());
    let times = Times::default();
    let mut players: Vec<Box<dyn Player>> = vec![Box::new(Timed { bot: bot.player(), times: Arc::clone(&times) }), open(&a[1]).player()];
    players.iter_mut().for_each(|p| p.begin_session(0));
    let mut decisions = Decisions::new();
    for h in 0..hands {
        let deal = mix(seed, h);
        let config = Config::new(&[stack; 2], 50, 100, 0, h as usize % 2).expect("a table");
        let hand = play_hand_known(&config, &Rake::NONE, Deal::from_seed(deal, 2, 0), &mut players, &[mix(deal, 100), mix(deal, 101)], &[0, 1], &mut decisions).expect("a deal");
        assert_eq!(hand.illegal[..2], [0, 0], "an illegal move in hand {h}");
    }
    let times = times.lock().unwrap();
    for (what, street) in [("preflop", Street::Preflop), ("flop", Street::Flop), ("turn", Street::Turn), ("river", Street::River)] {
        line(what, times.iter().filter(|t| t.0 == street).map(|t| t.1).collect());
    }
    line("all", times.iter().map(|t| t.1).collect());
}

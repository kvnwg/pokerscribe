//! How long whole bots (`both:COUNCIL|SEARCHER`) think about a move at a table of six, each asked at the same decisions with notes of its own
//! (`docs/research/runs/pieces/README.md`).
//!
//! ```text
//! whole_clock OTHERS SESSIONS SEED THINKS_FROM BOT [BOT...]
//! ```
//!
//! OTHERS: `strong:NAME`, five of any agent; `mixed:N:KIND:NAME`, N weak players of a kind (`formula`, `amateur`, `learned`) and copies of that agent; or KIND, five weak ones. They sit with the
//! first BOT, whose moves are played, 300 hands a session. Up to hand THINKS_FROM of a session nobody thinks: the notes grow. Only the chances are timed, from the decision handed over
//! to the answer; opening isn't in it, nor what is done between two hands. They are asked in turn, each time another one first, on the threads of `RAYON_NUM_THREADS`. Printed for each bot: the
//! decisions after the flop, by how many came to the street, and in seconds the middle, the 95th and 99th of a hundred (nearest rank) and the slowest; the same for those that took a
//! hundredth of a second or more, and for those that the council spoke at; and how often the thinking was in the high gear.

use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{Agent, Player, SessionConfig, View};
use exam::play::{play, Others};
use exam::tables::{table, Kind};
use nlhe::{Action, Street};
use search::both::{Both, From, Seated};

const HANDS: u32 = 300;
/// Whose weak players sit there: a tuning seed of the exam's.
const WEAK: u64 = 1_316_605;

/// A decision after the flop: its street, how many came to it, whether the council spoke, and the seconds.
type Took = (Street, u32, bool, f64);

/// What is kept of each bot: its decisions, and its questions after the flop with two in, all and those in the high gear.
#[derive(Clone, Default)]
struct Kept {
    took: Vec<Took>,
    gears: [u64; 2],
    /// Decisions at which the second file was asked, and those at which it wasn't as the council was open: with `adviser-when=shut` alone, by street.
    second: [[u64; 2]; 4],
}

/// All the bots in one chair. The first one plays.
struct Clock {
    bots: Vec<Seated>,
    from: u32,
    hand: u32,
    asked: usize,
    kept: Arc<Mutex<Vec<Kept>>>,
    /// The session itself runs in a pool of one thread. A move thinks on all of them.
    pool: Arc<rayon::ThreadPool>,
}

impl Player for Clock {
    fn begin_session(&mut self, session: u64) {
        self.bots.iter_mut().for_each(|b| b.begin_session(session));
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.bots.iter_mut().for_each(|b| b.begin_hand(view));
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let mut said = vec![vec![]; self.bots.len()];
        self.asked += 1;
        for i in 0..self.bots.len() {
            let i = (i + self.asked) % self.bots.len();
            if self.hand < self.from {
                said[i] = self.bots[i].without_thinking(view);
                continue;
            }
            let (before, second, start) = (search::gears::asked(), search::adviser::asked_and_not(), Instant::now());
            let bot = &mut self.bots[i];
            let (chances, from) = self.pool.install(|| bot.chances(view));
            let took = start.elapsed().as_secs_f64();
            let (after, now) = (search::gears::asked(), search::adviser::asked_and_not());
            said[i] = chances;
            let kept = &mut self.kept.lock().unwrap()[i];
            (0..2).for_each(|g| kept.gears[g] += after[g] - before[g]);
            (0..2).for_each(|k| kept.second[view.street().index()][k] += now[k] - second[k]);
            if view.street() != Street::Preflop {
                // Whoever was still in when the street began: they haven't folded, or they folded on it.
                let folded = view.history().iter().filter(|m| m.action == Action::Fold && m.street != view.street()).count();
                kept.took.push((view.street(), (view.num_players() - folded) as u32, from == From::Council, took));
            }
        }
        let weights: Vec<f64> = said[0].iter().map(|x| x.1.max(0.0)).collect();
        said[0][view.pick(&weights)].0
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.bots.iter_mut().for_each(|b| b.end_hand(view));
        self.hand += 1;
    }
}

fn others(name: &str) -> Result<Others, String> {
    let open = |name: &str| search::agents::agent(name, 0, &nlhe::Rake::NONE);
    if let Some(strong) = name.strip_prefix("strong:") {
        return Ok(Others::Strong(open(strong)?));
    }
    let Some(rest) = name.strip_prefix("mixed:") else { return Others::weak(name) };
    let [weak, kind, strong] = rest.splitn(3, ':').collect::<Vec<_>>()[..] else { return Err("mixed:N:KIND:NAME".into()) };
    let (weak, kind) = (weak.parse::<usize>().map_err(|_| "mixed:N:KIND:NAME")?, Kind::named(kind).ok_or(format!("no kind is called {kind}"))?);
    let (theirs, strong) = (table(kind, WEAK, 0).expect("a seed of the exam's"), open(strong)?);
    Ok(Others::Five(theirs.into_iter().enumerate().map(|(i, player)| if i < weak { player } else { strong.clone() }).collect()))
}

fn line(what: &str, mut s: Vec<f64>) {
    s.sort_by(f64::total_cmp);
    let rank = |share: f64| s[((share * s.len() as f64).ceil() as usize).clamp(1, s.len()) - 1];
    if s.is_empty() {
        return println!("  {what:<28} none");
    }
    println!("  {what:<28} {:>6}: {:7.2} {:7.2} {:7.2} {:7.2}", s.len(), rank(0.5), rank(0.95), rank(0.99), s[s.len() - 1]);
}

fn main() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (Some(five), true) = (a.first(), a.len() >= 5) else { return Err("whole_clock OTHERS SESSIONS SEED THINKS_FROM BOT [BOT...]".into()) };
    let [sessions, seed, from] = [1, 2, 3].map(|i| a[i].parse::<u64>().expect("a number"));
    let five = others(five)?;
    let bots = a[4..].iter().map(|name| search::agents::both_named(name, 0).ok_or(format!("{name}: a both: name"))?).collect::<Result<Vec<Arc<Both>>, String>>()?;
    let kept = Arc::new(Mutex::new(vec![Kept::default(); bots.len()]));
    let pool = Arc::new(rayon::ThreadPoolBuilder::new().build().map_err(|e| e.to_string())?);
    let chair = {
        let (bots, kept) = (bots.clone(), Arc::clone(&kept));
        Agent::new("clock", move || {
            let bots = bots.iter().map(|b| Seated::new(Arc::clone(b))).collect();
            Box::new(Clock { bots, from: from as u32, hand: 0, asked: 0, kept: Arc::clone(&kept), pool: Arc::clone(&pool) }) as Box<dyn Player>
        })
    };
    // One session after the other, so that nothing runs beside a move that is timed.
    let config = SessionConfig { hands: HANDS, threads: 1, ..SessionConfig::new(seed, sessions) };
    play(&config, 0, &five, &[chair])?;
    for (i, Kept { took, gears, second }) in kept.lock().unwrap().iter().enumerate() {
        println!("BOT {}: seconds a decision, how many: middle, 95 and 99 of 100, slowest; high gear in {} of {}", i + 1, gears[1], gears[0]);
        println!("  adviser-when=shut, on the flop, the turn and the river: the second file asked, and not asked as the council was open: {:?}", &second[1..]);
        let of = |keep: &dyn Fn(&Took) -> bool| took.iter().filter(|x| keep(x)).map(|x| x.3).collect::<Vec<_>>();
        line("all after the flop", of(&|_| true));
        line("all that took 0.01 or more", of(&|x| x.3 >= 0.01));
        line("the council's own moves", of(&|x| x.2));
        for (word, street) in [("flop", Street::Flop), ("turn", Street::Turn), ("river", Street::River)] {
            line(&format!("{word}, begun by two"), of(&|x| x.0 == street && x.1 == 2 && !x.2 && x.3 >= 0.01));
            line(&format!("{word}, by three and more"), of(&|x| x.0 == street && x.1 > 2 && !x.2 && x.3 >= 0.01));
        }
    }
    Ok(())
}

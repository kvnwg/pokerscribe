//! One table of the exam: several versions (*arms*) in the same seat, against the same five
//! players, on the same cards. The test job (`tools/exam`) runs this once for each table and
//! keeps the line it prints; everything that decides is in its reader.
//!
//! [`lone`] is the other seating: one player stays in the seat, and the five others are copies of
//! each arm in turn. The figures are then what that one player wins from five of the arm.
//!
//! The unit is the session (300 hands, then new players). For every arm, and for every two arms
//! the difference between them, the line has the sum and the sum of squares over sessions, so
//! that pieces of a table can be added up afterwards without rounding.

use std::collections::{BTreeMap, BTreeSet};
use std::sync::Mutex;
use std::time::Instant;

use arena::{mix, play_sessions, Agent, SessionConfig, SessionRow, SessionSeen};
use blueprint::table_match::OtherSeat;
use serde_json::{json, Value};

use crate::tables::{old_table, table, Kind, OTHERS};

/// Who the arms play against.
pub enum Others {
    /// A new table of weak players every session.
    Weak(Kind),
    /// Five copies of one strong agent.
    Strong(Agent),
    /// The same five players every session: an old table ([`crate::tables::old_table`]).
    Five(Vec<Agent>),
    /// So many weak players of a kind, and copies of one strong agent in the other chairs, as [`crate::forks::Five::Mixed`] seats them
    /// (`docs/research/runs/stack_sizes/README.md`, "How much to bring"). No exam plays it.
    Mixed(Kind, usize, Agent),
    /// The first so many of those, and the other chairs are empty (`docs/research/runs/empty_chair/README.md`). No exam plays it.
    Few(Box<Others>, usize),
}

impl Others {
    /// The weak players a table's name stands for: one of the three kinds, or `old:NAME`.
    pub fn weak(name: &str) -> Result<Others, String> {
        match name.strip_prefix("old:") {
            Some(old) => old_table(old).map(Others::Five),
            None => Kind::named(name).map(Others::Weak).ok_or(format!("no kind is called {name}")),
        }
    }

    /// `mixed:2:formula:AGENT`: how many weak ones, of which kind, and the name of who sits in the other chairs.
    pub fn mixed(name: &str) -> Option<Result<(usize, Kind, &str), String>> {
        let wrong = || format!("{name}: mixed:N:KIND:AGENT, N from 1 to {}", OTHERS - 1);
        let read = |words: &'_ str| -> Option<(usize, Kind)> {
            let (weak, kind) = words.split_once(':')?;
            Some((weak.parse().ok().filter(|n| (1..OTHERS).contains(n))?, Kind::named(kind)?))
        };
        let rest = name.strip_prefix("mixed:")?;
        let cut = rest.match_indices(':').nth(1).map(|x| x.0);
        Some(cut.and_then(|at| read(&rest[..at]).map(|(weak, kind)| (weak, kind, &rest[at + 1..]))).ok_or_else(wrong))
    }

    /// These at a table with so many chairs taken, the arm's own among them.
    pub fn at(self, chairs: usize) -> Result<Others, String> {
        match chairs {
            c if c == OTHERS + 1 => Ok(self),
            c if (2..=OTHERS).contains(&c) => Ok(Others::Few(Box::new(self), c - 1)),
            c => Err(format!("{c} players: a table seats 2 to {}", OTHERS + 1)),
        }
    }

    /// Who sits there in session `s`, clockwise from the arm's left. `seed`: the exam's, which names the weak ones.
    fn seated(&self, seed: u64, s: u64) -> Vec<Agent> {
        match self {
            Others::Weak(kind) => table(*kind, seed, s).expect("the seed was checked"),
            Others::Strong(agent) => vec![agent.clone(); OTHERS],
            Others::Five(five) => five.clone(),
            Others::Mixed(kind, weak, strong) => {
                let theirs = table(*kind, seed, s).expect("the seed was checked").into_iter().zip(crate::forks::weak_chairs(*weak, s));
                theirs.map(|(player, is_weak)| if is_weak { player } else { strong.clone() }).collect()
            }
            Others::Few(these, few) => {
                let mut these = these.seated(seed, s);
                these.truncate(*few);
                these
            }
        }
    }
}

/// A sum and a sum of squares over sessions.
fn sums(values: impl Iterator<Item = f64>) -> Value {
    let (a, b) = values.fold((0.0, 0.0), |(a, b), x| (a + x, b + x * x));
    json!([a, b])
}

/// Opens agents by name: each name once, all at the same time (a file takes seconds to open).
pub fn open(names: &[&str]) -> Result<Vec<Agent>, String> {
    let one = |name: &str| search::agents::agent(name, 0, &nlhe::Rake::NONE);
    let once: BTreeSet<&str> = names.iter().copied().collect();
    let opened: BTreeMap<&str, Result<Agent, String>> = std::thread::scope(|scope| {
        let going: Vec<_> = once.iter().map(|&n| (n, scope.spawn(move || one(n)))).collect();
        going.into_iter().map(|(n, t)| (n, t.join().expect("no panics"))).collect()
    });
    names.iter().map(|n| opened[n].clone()).collect()
}

/// The arms of a table, and which of them are a bot of somebody else.
pub struct Arms {
    pub agents: Vec<Agent>,
    /// Its place among `agents`, and the bot.
    pub guests: Vec<(usize, OtherSeat)>,
}

/// [`open`], where a name may also be `outside:127.0.0.1:PORT[-LAST_PORT]`: a bot of somebody else
/// (`crates/outside`) sits where a version would.
pub fn open_arms(names: &[&str]) -> Result<Arms, String> {
    let ours: Vec<&str> = names.iter().copied().filter(|n| !n.starts_with("outside:")).collect();
    let mut ours = open(&ours)?.into_iter();
    let mut arms = Arms { agents: Vec::new(), guests: Vec::new() };
    for (i, name) in names.iter().enumerate() {
        arms.agents.push(match name.strip_prefix("outside:") {
            Some(at) => {
                // Every question is really asked: nobody else at the table asks the same.
                let bot = outside::seat(at, false)?;
                let agent = (bot.make)(name);
                arms.guests.push((i, bot));
                agent
            }
            None => ours.next().expect("as many as were opened"),
        });
    }
    Ok(arms)
}

/// What an arm won in the hands where the outside bot answered in one way (`outside::answered`):
/// the hands, and the chips by session.
type Won = (u64, BTreeMap<u64, f64>);

/// The result of the arms that are somebody else's bot, split by how it answered in the hand. So a hand where
/// it had no stored move is told from the others, as far as the bot says so itself.
#[derive(Default)]
pub struct ByAnswer(Mutex<BTreeMap<(usize, String), Won>>);

impl ByAnswer {
    /// Told of every hand, on the thread that played it.
    pub fn seen(&self, guests: &[usize], hand: &SessionSeen<'_>) {
        if guests.contains(&hand.arm) {
            let how = outside::answered().into_iter().collect::<Vec<_>>().join(" + ");
            let mut all = self.0.lock().expect("no panics");
            let (hands, won) = all.entry((hand.arm, how)).or_default();
            *hands += 1;
            *won.entry(hand.session).or_default() += hand.won;
        }
    }

    /// One arm's hands by how the bot answered in them (`none`: it decided nothing), each with the sum and
    /// the sum of squares over sessions of what they add to its bb/100. The sums add up to the arm's own.
    pub fn to_json(&self, arm: usize, config: &SessionConfig) -> Value {
        let per_100 = 100.0 / config.big_blind as f64 / config.hands as f64;
        let all = self.0.lock().expect("no panics");
        let mine = all.iter().filter(|((a, _), _)| *a == arm);
        let line = |(hands, won): &Won| json!({"hands": hands, "sums": sums(won.values().map(|x| x * per_100))});
        let name = |how: &str| if how.is_empty() { "none".to_string() } else { how.to_string() };
        mine.map(|((_, how), won)| (name(how), line(won))).collect::<serde_json::Map<_, _>>().into()
    }
}

/// The table's sessions, played by every arm. `config.seed` is the exam's seed and names the
/// players. The cards also depend on `stream`, the table's number in its test, so that two tables
/// of one test never share them and their errors can be added up.
pub fn play(config: &SessionConfig, stream: u64, others: &Others, arms: &[Agent]) -> Result<Vec<SessionRow>, String> {
    play_seen(config, stream, others, arms, &|_| {})
}

/// [`play`], and `seen` is told of every hand (from many threads at once).
pub fn play_seen(
    config: &SessionConfig,
    stream: u64,
    others: &Others,
    arms: &[Agent],
    seen: &(dyn Fn(SessionSeen<'_>) + Sync),
) -> Result<Vec<SessionRow>, String> {
    let seed = config.seed;
    let config = SessionConfig { seed: mix(mix(seed, 7), stream), ..config.clone() };
    play_sessions(&config, arms, &|s| others.seated(seed, s), seen).map_err(|e| e.to_string())
}

/// The other seating: `one` sits alone among five copies of each arm, every arm on the same cards.
/// A row's figures are what `one` wins from five of each arm, so a higher one is worse for the arm.
pub fn lone(config: &SessionConfig, stream: u64, one: &Agent, arms: &[Agent]) -> Result<Vec<SessionRow>, String> {
    let mut rows: Vec<SessionRow> = Vec::new();
    for five in arms {
        let of_this = play(config, stream, &Others::Strong(five.clone()), std::slice::from_ref(one))?;
        if rows.is_empty() {
            rows = of_this;
            continue;
        }
        for (row, new) in rows.iter_mut().zip(of_this) {
            row.bb_per_100.extend(new.bb_per_100);
            row.illegal.extend(new.illegal);
        }
    }
    Ok(rows)
}

/// The first `keep` sessions by themselves: each arm's bb/100 in every one, to three digits. A player
/// who sits the same sessions elsewhere (B0, `tools/exam/b0.py`) is compared with them one by one.
pub fn kept(rows: &[SessionRow], arms: usize, keep: usize) -> Value {
    let round = |x: f64| (x * 1000.0).round() / 1000.0;
    (0..arms).map(|a| rows.iter().take(keep).map(|r| round(r.bb_per_100[a])).collect::<Vec<_>>()).collect()
}

/// The line the job keeps.
pub fn report(rows: &[SessionRow], arms: usize, started: Instant) -> Value {
    let of = |a: usize| rows.iter().map(move |r| r.bb_per_100[a]);
    let pairs = (0..arms).flat_map(|a| (a + 1..arms).map(move |b| (a, b)));
    json!({
        "sessions": rows.len(),
        "arms": (0..arms).map(|a| sums(of(a))).collect::<Vec<_>>(),
        // Arm a minus arm b, by the same sessions.
        "minus": pairs.map(|(a, b)| json!({"a": a, "b": b, "sums": sums(of(a).zip(of(b)).map(|(x, y)| x - y))})).collect::<Vec<_>>(),
        "illegal": (0..arms).map(|a| rows.iter().map(|r| r.illegal[a]).sum::<u64>()).collect::<Vec<_>>(),
        "seconds": started.elapsed().as_secs_f64(),
    })
}

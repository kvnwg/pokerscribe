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
    open_at(names, &nlhe::Rake::NONE)
}

/// [`open`] for a table where the house takes `rake`: a file that practised with a rake sits only where it is the same.
pub fn open_at(names: &[&str], rake: &nlhe::Rake) -> Result<Vec<Agent>, String> {
    let one = |name: &str| search::agents::agent(name, 0, rake);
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

/// [`open_at`], where a name may also be `outside:127.0.0.1:PORT[-LAST_PORT]`: a bot of somebody else
/// (`crates/outside`) sits where a version would.
pub fn open_arms(names: &[&str], rake: &nlhe::Rake) -> Result<Arms, String> {
    let ours: Vec<&str> = names.iter().copied().filter(|n| !n.starts_with("outside:")).collect();
    let mut ours = open_at(&ours, rake)?.into_iter();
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
            row.house.extend(new.house);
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

/// Every arm by one figure of a session (its row and the arm), and every two arms' difference (a minus b, by the same sessions).
fn figures(rows: &[SessionRow], arms: usize, of: &dyn Fn(&SessionRow, usize) -> f64) -> (Value, Value) {
    let each = (0..arms).map(|a| sums(rows.iter().map(|r| of(r, a))));
    let pairs = (0..arms).flat_map(|a| (a + 1..arms).map(move |b| (a, b)));
    let minus = pairs.map(|(a, b)| json!({"a": a, "b": b, "sums": sums(rows.iter().map(|r| of(r, a) - of(r, b)))}));
    (each.collect(), minus.collect())
}

/// At a table with a rake: what the house took from each arm (`house`), and what each would have won had it taken nothing
/// (`before`). A bot that doesn't look at the rake plays the same hands without it, so `before` is then the unraked table.
pub fn cut(rows: &[SessionRow], arms: usize) -> Value {
    let block = |of: &dyn Fn(&SessionRow, usize) -> f64| {
        let (arms, minus) = figures(rows, arms, of);
        json!({"arms": arms, "minus": minus})
    };
    json!({"house": block(&|r, a| r.house[a]), "before": block(&|r, a| r.bb_per_100[a] + r.house[a])})
}

/// The line the job keeps.
pub fn report(rows: &[SessionRow], arms: usize, started: Instant) -> Value {
    let (each, minus) = figures(rows, arms, &|r, a| r.bb_per_100[a]);
    json!({
        "sessions": rows.len(),
        "arms": each,
        // Arm a minus arm b, by the same sessions.
        "minus": minus,
        "illegal": (0..arms).map(|a| rows.iter().map(|r| r.illegal[a]).sum::<u64>()).collect::<Vec<_>>(),
        "seconds": started.elapsed().as_secs_f64(),
    })
}

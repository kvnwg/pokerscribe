//! The folk's tools: play an agent against them, look at how they play, and prepare recorded hands
//! for the trainer. See README.md.

use std::collections::HashMap;
use std::sync::Mutex;
use std::time::Instant;

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use folk::habits::{count, figure, tenths, Halves, HABITS, NAMES};
use folk::past::{Past, PAST};
use folk::tables::{persons, solid, OTHERS};
use folk::{Person, Range};
use nlhe::{Action, Street};
use rayon::prelude::*;
use serde_json::json;

const USAGE: &str = "usage:
  folk play --agent NAME[,NAME...] --seed N [--sessions 200] [--first 0] [--hands 300] [--threads 0] [--open-sealed WHY]
            NAME: tag, lbr-call, a strategy file, or any other the exam can seat (search::agents)
  folk habits --seed N [--tables 300] [--hands 600] [--open-sealed WHY]
  folk habits --lines FOLDER --people FILE --weights FILE
  folk moods --seed N [--tables 1000] [--hands 300] [--open-sealed WHY]
  folk read --lines FOLDER --people FILE --out FOLDER [--most 1200]";

struct Args(Vec<String>);

impl Args {
    fn get(&self, key: &str) -> Option<&str> {
        let i = self.0.iter().position(|a| a == key)?;
        self.0.get(i + 1).map(String::as_str)
    }
    fn need(&self, key: &str) -> Result<&str, String> {
        self.get(key).ok_or(format!("{key} is missing\n{USAGE}"))
    }
    fn number(&self, key: &str, usual: u64) -> Result<u64, String> {
        self.get(key).map_or(Ok(usual), |x| x.parse().map_err(|_| format!("{key} {x} is not a number")))
    }
    /// The seed; a sealed one is opened if a reason is given.
    fn seed(&self) -> Result<u64, String> {
        let seed = self.need("--seed")?.parse().map_err(|_| "--seed is a number")?;
        Range::of(seed)?;
        if let Some(why) = self.get("--open-sealed") {
            folk::open_sealed(why)?;
        }
        folk::table(seed, 0).map(|_| seed)
    }
}

/// The mean and its standard error over sessions.
fn mean(v: &[f64]) -> (f64, f64) {
    let n = v.len() as f64;
    let m = v.iter().sum::<f64>() / n;
    (m, (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0).max(1.0) / n).sqrt())
}

fn play(args: &Args) -> Result<(), String> {
    let seed = args.seed()?;
    let names: Vec<&str> = args.need("--agent")?.split(',').collect();
    let arms = names.iter().map(|n| search::agents::agent(n, 0, &nlhe::Rake::NONE)).collect::<Result<Vec<_>, _>>()?;
    let config = SessionConfig {
        first: args.number("--first", 0)?,
        hands: args.number("--hands", 300)? as u32,
        threads: args.number("--threads", 0)? as usize,
        ..SessionConfig::new(mix(seed, 7), args.number("--sessions", 200)?)
    };
    let started = Instant::now();
    let table = |s: u64| folk::table(seed, s).expect("the seed was checked");
    let rows = play_sessions(&config, &arms, &table, &|_| {}).map_err(|e| e.to_string())?;
    let seconds = started.elapsed().as_secs_f64();
    for (a, name) in names.iter().enumerate() {
        let (m, e) = mean(&rows.iter().map(|r| r.bb_per_100[a]).collect::<Vec<_>>());
        let illegal: u64 = rows.iter().map(|r| r.illegal[a]).sum();
        let mut line = json!({"agent": name, "seed": seed, "sessions": rows.len(), "hands": config.hands, "bb_per_100": m, "error": e, "illegal": illegal, "seconds": seconds});
        if a > 0 {
            // Same seat, cards and people, so the difference by session is far surer than the two figures.
            let (more, its) = mean(&rows.iter().map(|r| r.bb_per_100[a] - r.bb_per_100[0]).collect::<Vec<_>>());
            line["more_than_the_first"] = json!(more);
            line["error_of_that"] = json!(its);
        }
        println!("{line}");
    }
    Ok(())
}

/// The sixth person of whatever table is played.
#[derive(Clone)]
struct Sixth(u64, Option<Person>);

impl Player for Sixth {
    fn begin_session(&mut self, session: u64) {
        self.1 = persons(self.0, session, OTHERS + 1).expect("the seed was checked").pop();
        self.1.iter_mut().for_each(|p| p.begin_session(session));
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.1.as_mut().expect("the session has begun").act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.1.as_mut().expect("the session has begun").end_hand(view)
    }
}

/// Tables with six of the folk, watched: what `see` made of each, in order.
fn six<T: Default + Send>(args: &Args, tables: u64, hands: u64, see: impl Fn(&mut T, &SessionSeen<'_>) + Sync) -> Result<Vec<T>, String> {
    let (seed, tables) = (args.seed()?, args.number("--tables", tables)?);
    let config = SessionConfig { hands: args.number("--hands", hands)? as u32, ..SessionConfig::new(mix(seed, 11), tables) };
    let seen: Vec<Mutex<T>> = (0..tables).map(|_| Mutex::default()).collect();
    let watch = |s: SessionSeen<'_>| see(&mut seen[s.session as usize].lock().expect("no panics"), &s);
    let others = |t: u64| folk::table(seed, t).expect("the seed was checked");
    play_sessions(&config, &[Agent::of("folk", Sixth(seed, None))], &others, &watch).map_err(|e| e.to_string())?;
    Ok(seen.into_iter().map(|x| x.into_inner().expect("no panics")).collect())
}

/// Whether the player in a seat put chips in before the flop by choice; nothing if they had no say.
fn entered(s: &SessionSeen<'_>, seat: usize) -> Option<bool> {
    let mut mine = s.hand.state.history().iter().filter(|m| m.seat as usize == seat && m.street == Street::Preflop).peekable();
    mine.peek()?;
    Some(mine.any(|m| matches!(m.action, Action::Call | Action::RaiseTo(_))))
}

/// The mean of some people's sums over their counts, and its error by table.
fn by_table(parts: impl Iterator<Item = (f64, f64)> + Clone) -> (f64, f64) {
    let (sum, count) = parts.clone().fold((0.0, 0.0), |s, x| (s.0 + x.0, s.1 + x.1));
    (sum / count, parts.map(|x| (x.0 - sum / count * x.1).powi(2)).sum::<f64>().sqrt() / count)
}

/// What somebody has been through, by name, from [`Past::numbers`].
type Been = fn(&[f32; PAST]) -> bool;
const AFTER: [(&str, Been); 6] = [
    ("lost 50 or more in one of the last ten hands", |x| x[5] <= -50.0),
    ("won 50 or more in one of the last ten hands", |x| x[6] >= 50.0),
    ("50 or more down since they sat down", |x| x[1] <= -50.0),
    ("50 or more up since they sat down", |x| x[1] >= 50.0),
    ("ten or more folds in a row", |x| x[7] >= 10.0),
    ("150 or more hands at the table", |x| x[0] >= 150.0),
];

/// Everybody compared with themselves in the same seat: how much more often they enter a pot after something.
fn moods(args: &Args) -> Result<(), String> {
    /// A person's past, and by what is behind them and by seat: hands and times entered, without it and with it.
    #[derive(Clone, Default)]
    struct One(Past, [[[[f64; 2]; 2]; 6]; AFTER.len()]);
    let see = |six: &mut Vec<One>, s: &SessionSeen<'_>| {
        six.resize(OTHERS + 1, One::default());
        for (seat, &id) in s.ids.iter().enumerate() {
            let one = &mut six[id as usize];
            let (numbers, place) = (one.0.numbers(), (seat + 6 - s.hand.state.button()) % 6);
            if let Some(entered) = entered(s, seat) {
                for (i, (_, been)) in AFTER.iter().enumerate() {
                    let x = &mut one.1[i][place][been(&numbers) as usize];
                    x[0] += 1.0;
                    x[1] += entered as u8 as f64;
                }
            }
            one.0.add(s.hand.payouts[seat] as f32 / 100.0, entered(s, seat) == Some(true));
        }
    };
    let people = six(args, 1000, 300, see)?.concat();
    println!("| After | part of the hands | they enter more often, in points |\n| --- | --- | --- |");
    for (i, (name, _)) in AFTER.iter().enumerate() {
        let one = |p: &One| {
            let seat = |x: &[[f64; 2]; 2]| {
                let [[n, a], [m, b]] = *x;
                let w = if n > 0.0 && m > 0.0 { n * m / (n + m) } else { return (0.0, 0.0) };
                (w * (b / m - a / n), w)
            };
            p.1[i].iter().map(seat).fold((0.0, 0.0), |s, x| (s.0 + x.0, s.1 + x.1))
        };
        let (more, error) = by_table(people.iter().map(one));
        let count = |k: usize| people.iter().flat_map(|p| p.1[i]).map(|x| x[k][0]).sum::<f64>();
        println!("| {name} | {:.3} | {:+.2} ± {:.2} |", count(1) / (count(0) + count(1)), 100.0 * more, 100.0 * error);
    }
    Ok(())
}

/// Six of the folk at every table: how each of them played, everybody weighing the same.
fn invented(args: &Args) -> Result<Vec<(f64, Halves)>, String> {
    let see = |six: &mut Vec<(Halves, f64)>, s: &SessionSeen<'_>| {
        six.resize(OTHERS + 1, Default::default());
        for (seat, &id) in s.ids.iter().enumerate() {
            let one = &mut six[id as usize];
            count(&s.hand.state, seat, s.hand.payouts[seat] > 0, &mut one.0[s.number as usize % 2]);
            one.1 += s.hand.payouts[seat] as f64 / 100.0;
        }
    };
    let (seed, tables) = (args.seed()?, six(args, 300, 600, see)?);
    let range = Range::of(seed)?;
    eprintln!("solid people have {:.3} of the seats ({})", solid(range)?, range.name());
    // Player 0 of a table is the arm, the sixth person.
    let kinds = |t: u64| persons(seed, t, OTHERS + 1).map(|six| (0..=OTHERS).map(|id| six[(id + OTHERS) % (OTHERS + 1)].solid()).collect());
    let kinds: Vec<Vec<bool>> = (0..tables.len() as u64).map(kinds).collect::<Result<_, _>>()?;
    println!("| People | how many | big blinds a hundred hands |\n| --- | --- | --- |");
    let plays = |h: &Halves| (h[0][0][1] + h[1][0][1]) as f64 / (h[0][0][0] + h[1][0][0]) as f64;
    let line = |name: &str, is: &dyn Fn(bool, f64) -> bool| {
        let mine = |(t, k): (&Vec<(Halves, f64)>, &Vec<bool>)| -> (f64, f64, f64) {
            let all = t.iter().zip(k).filter(|(x, k)| is(**k, plays(&x.0)));
            all.fold((0.0, 0.0, 0.0), |s, (x, _)| (s.0 + x.1, s.1 + (x.0[0][0][0] + x.0[1][0][0]) as f64 / 100.0, s.2 + 1.0))
        };
        let parts: Vec<_> = tables.iter().zip(&kinds).map(mine).collect();
        let (won, error) = by_table(parts.iter().map(|x| (x.0, x.1)));
        println!("| {name} | {} | {won:+.1} ± {error:.1} |", parts.iter().map(|x| x.2).sum::<f64>());
    };
    line("solid", &|solid, _| solid);
    line("weak", &|solid, _| !solid);
    line("play under 25% of their hands", &|_, x| x < 0.25);
    line("play 25 to 40%", &|_, x| (0.25..0.40).contains(&x));
    line("play 40 to 60%", &|_, x| (0.40..0.60).contains(&x));
    line("play 60% or more", &|_, x| x >= 0.60);
    println!();
    Ok(tables.into_iter().flatten().map(|x| (1.0, x.0)).collect())
}

/// The people list and the lines of recorded hands.
fn lines(args: &Args) -> Result<(String, Vec<String>), String> {
    let open = |p: &std::path::Path| std::fs::read_to_string(p).map_err(|e| format!("{}: {e}", p.display()));
    let mut files: Vec<_> = std::fs::read_dir(args.need("--lines")?).map_err(|e| e.to_string())?.flatten().map(|f| f.path()).collect();
    files.retain(|f| f.extension().is_some_and(|e| e == "txt"));
    files.sort();
    Ok((open(args.need("--people")?.as_ref())?, files.iter().map(|f| open(f)).collect::<Result<_, _>>()?))
}

/// The list has one hash a line; those that end in `*` are learned from.
fn numbered(list: &str) -> HashMap<&str, u32> {
    list.lines().enumerate().map(|(i, l)| (l.trim_end_matches('*'), i as u32)).collect()
}

fn habits(args: &Args) -> Result<(), String> {
    let people = if args.get("--lines").is_some() {
        let (list, texts) = lines(args)?;
        let weights = std::fs::read_to_string(args.need("--weights")?).map_err(|e| e.to_string())?;
        let weights: Vec<f64> = weights.lines().map(|l| l.parse().map_err(|_| "a weight is a number")).collect::<Result<_, _>>()?;
        folk::read::watch(&texts, &numbered(&list), &weights)
    } else {
        invented(args)?
    };
    let of: Vec<_> = (0..HABITS).into_par_iter().map(|i| figure(&people, i, 6)).collect();
    println!("| Figure | mean | spread between people | people |\n| --- | --- | --- | --- |");
    for (name, f) in NAMES.iter().zip(of) {
        println!("| {name} | {:.1} ± {:.1} | {:.1} ± {:.1} | {} |", 100.0 * f.mean, 100.0 * f.mean_error, 100.0 * f.spread, 100.0 * f.spread_error, f.people);
    }
    println!("\n| Figure | a tenth of the people stay under | half | nine tenths |\n| --- | --- | --- | --- |");
    for i in 0..3 {
        let [a, b, c] = tenths(&people, i).map(|x| 100.0 * x);
        println!("| {} | {a:.0} | {b:.0} | {c:.0} |", NAMES[i]);
    }
    Ok(())
}

fn read(args: &Args) -> Result<(), String> {
    let (list, texts) = lines(args)?;
    let wanted: Vec<bool> = list.lines().map(|l| l.ends_with('*')).collect();
    let out = args.need("--out")?;
    std::fs::create_dir_all(out).map_err(|e| e.to_string())?;
    folk::read::write(&texts, &numbered(&list), &wanted, args.number("--most", 1200)? as usize, &folk::read::FOLK, out.as_ref()).map_err(|e| e.to_string())
}

fn main() -> Result<(), String> {
    let mut words = std::env::args().skip(1);
    let what = words.next().unwrap_or_default();
    let args = Args(words.collect());
    match what.as_str() {
        "play" => play(&args),
        "habits" => habits(&args),
        "moods" => moods(&args),
        "read" => read(&args),
        _ => Err(USAGE.into()),
    }
}

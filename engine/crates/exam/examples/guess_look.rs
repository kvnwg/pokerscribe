//! What a stranger's file does to the council's notes at stacks that it wasn't made for (`docs/research/runs/stack_sizes/README.md`, "The third answer and a shelf").
//!
//! ```text
//! guess_look --us 'council:shelf:LIST?...&moves=off' --guess 'FILE?tables=DIR&map=1' [--shelf 'FILE?..;FILE?..'] --five formula|amateur|learned|strong
//!            --stacks 50|drawn:50,100 --seed N [--players 1316671] [--first 0] [--sessions 12] [--hands 300] [--threads 2]
//! ```
//!
//! One council sits at the table, plays its own file's moves and keeps notes; the five others are a table of the exam's weak players or five of the stranger (from his shelf, if there is one). After
//! every hand the program asks of each of them: do the notes call him surely unlike us? Once without a stranger's file, and with that file as a guess in
//! three ways: `as it was` answers everywhere, and calls wherever it is lost; `where it knows` steps aside for our own file there (`council::File::is_lost`,
//! what the council does); `at its own table` steps aside in every hand in which not everybody has 100 big blinds. With `--shelf` a fourth: a book of that
//! stranger for each depth. All of them read the very same hands. Printed: the share of the hands before which the notes call somebody weak, with one
//! standard error by session, what each guess says of a hand of his more than our file does, in natural logarithms, and how often it steps aside.

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};

use arena::{play_sessions, SessionConfig, Stacks};
use council::agent::{heard, Council, Named};
use council::notes::{Notes, GATE};
use council::File;
use exam::tables::{players, Kind};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};
use search::depth::{Depths, Table};

/// A stranger's file that says for itself where it is no guess.
struct Told {
    file: Arc<dyn File>,
    /// How often it was asked where it stands, and how often it was lost there.
    asked: Arc<[AtomicU64; 2]>,
    lost: fn(&dyn File, &PublicState<'_>) -> bool,
}

impl Strategy for Told {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.file.action_probs(public, hand, out)
    }
    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.file.action_prob_for_range(public, action, hands, out)
    }
}

impl File for Told {
    fn chances(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        self.file.chances(public, hand, out)
    }
    fn is_lost(&self, public: &PublicState<'_>) -> bool {
        let lost = (self.lost)(&*self.file, public);
        self.asked[0].fetch_add(1, Relaxed);
        self.asked[1].fetch_add(lost as u64, Relaxed);
        lost
    }
}

fn hundred(public: &PublicState<'_>) -> bool {
    public.starting_stacks().iter().all(|&s| s == 10_000)
}

/// What our file and each guess say of all that somebody did: the numbers in the line of the notes.
fn sums(notes: &Notes) -> Vec<f64> {
    let line = notes.line();
    let number = |x: &str| x.parse::<f64>().expect("a number");
    let ours = number(line.split(' ').nth(1).expect("what our file says"));
    let strange = line.split_once(" strange=").expect("the guesses").1.split(' ').next().expect("the guesses");
    std::iter::once(ours).chain(strange.split(',').map(number)).collect()
}

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: u64| args.get(key).map_or(Ok(usual), |x| x.parse::<u64>().map_err(|_| format!("{key}: a number")));
    let (us, five, stacks) = (need("--us")?, need("--five")?, need("--stacks")?);
    let open = |name: &str| Named::parse(name)?.open_file();
    let file = open(need("--guess")?)?;
    let mut counts: Vec<Arc<[AtomicU64; 2]>> = vec![Arc::default()];
    let mut told = |file: &Arc<dyn File>, lost| {
        counts.push(Arc::default());
        Arc::new(Told { file: Arc::clone(file), asked: Arc::clone(&counts[counts.len() - 1]), lost }) as Arc<dyn File>
    };
    let mut names = vec!["no stranger's file", "as it was", "where it knows", "at its own table"];
    let mut guesses = vec![told(&file, |_, _| false), told(&file, |file, public| file.is_lost(public)), told(&file, |_, public| !hundred(public))];
    let mut theirs = Arc::clone(&file);
    if let Some(shelf) = args.get("--shelf") {
        // The guess is one of the books, and each is opened once.
        let book = |name: &str| {
            let of = name.split('?').next().expect("a file");
            let spec = blueprint::TableBlueprint::spec_of(std::path::Path::new(of)).map_err(|e| format!("{of}: {e}"))?.ok_or("a table's file")?;
            let of = if Some(&name) == args.get("--guess") { Arc::clone(&file) } else { open(name)? };
            Ok::<_, String>((Table { players: spec.players, blinds: spec.stack_bb }, of))
        };
        let books = shelf.split(';').map(book).collect::<Result<Vec<_>, _>>()?;
        names.push("a book for each depth");
        theirs = Arc::new(Depths::<dyn File>::at_tables(books));
        guesses.push(told(&theirs, |file, public| file.is_lost(public)));
    }
    let council = Arc::into_inner(search::agents::council_named(us, 0).ok_or("--us: a council")??).ok_or("one council")?;
    let council = Arc::new(council.with_strangers(guesses));
    let hands = number("--hands", 300)? as u32;
    // By session: for each way, in how many hands before which somebody was called weak, and what it says a hand more than our file.
    let rows: Mutex<HashMap<u64, Vec<(f64, f64)>>> = Mutex::default();
    let line = (GATE / (1.0 - GATE)).ln();
    let (ways, watched) = (names.len(), Arc::clone(&council));
    let notes: Arc<Mutex<Vec<(u64, u32, Vec<f64>, f64)>>> = Arc::default();
    let write = Arc::clone(&notes);
    let listener = move |session: u64, hands: u32, _me: u32, all: &HashMap<u32, Notes>| {
        let read = all.values().map(|x| {
            // The notes hold the best guess against him: without any he is as much more unlike us as that one is better than our file.
            let sums = sums(x);
            let best = sums.iter().map(|y| y - sums[0]).fold(0.0, f64::max);
            (session, hands, sums, watched.sureness(Some(x)) + best)
        });
        write.lock().expect("no thread has died").extend(read.collect::<Vec<_>>());
    };
    let agent = heard("council", council, Some(Arc::new(listener)));
    // The strangers themselves: a council without any model is its file.
    let alone = Named::parse("x?kinds=none&notes=off&gate=off")?.options;
    let strong = (five == "strong").then(|| council::agent::agent("stranger", Arc::new(Council::new(theirs, alone))));
    let (kind, seed) = (strong.is_none().then(|| Kind::named(five).ok_or(format!("--five: {five}"))).transpose()?, number("--players", 1_316_671)?);
    let table = |session: u64| match &strong {
        Some(one) => vec![one.clone(); 5],
        None => players(kind.expect("a kind"), seed, session, 5).expect("a tuning seed"),
    };
    let mut config = SessionConfig { hands, threads: number("--threads", 2)? as usize, first: number("--first", 0)?, ..SessionConfig::new(need("--seed")?.parse().map_err(|_| "--seed")?, number("--sessions", 12)?) };
    match stacks.parse::<u32>() {
        Ok(all) => config.stack = all * 100,
        Err(_) => config.stacks = Stacks::parse(stacks, 100)?,
    }
    play_sessions(&config, &[agent], &table, &|_| {}).map_err(|e| format!("{e:?}"))?;
    let mut rows = rows.into_inner().expect("no thread has died");
    for (session, after, sums, alone) in notes.lock().expect("no thread has died").iter() {
        let row = rows.entry(*session).or_insert_with(|| vec![(0.0, 0.0); ways]);
        for (way, slot) in row.iter_mut().enumerate() {
            let better = if way == 0 { 0.0 } else { sums[way] - sums[0] };
            if *after < hands {
                slot.0 += (alone - better.max(0.0) >= line) as u8 as f64 / (5.0 * (hands - 1) as f64);
            } else {
                slot.1 += better / (5.0 * hands as f64);
            }
        }
    }
    println!("{five}, {stacks} blinds, {} sessions of {hands} hands", rows.len());
    for (way, name) in names.iter().enumerate() {
        let of = |pick: fn(&(f64, f64)) -> f64| {
            let all: Vec<f64> = rows.values().map(|r| pick(&r[way])).collect();
            let (n, mean) = (all.len() as f64, all.iter().sum::<f64>() / all.len() as f64);
            (mean, (all.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
        };
        let (open, says) = (of(|x| x.0), of(|x| x.1));
        let [asked, lost] = [0, 1].map(|i| counts[way][i].load(Relaxed) as f64);
        println!("  {name:22} called weak before {:5.1} ± {:.1}% of the hands; {:+.3} ± {:.3} a hand; lost at {:.2}% of the questions", 100.0 * open.0, 100.0 * open.1, says.0, says.1, 100.0 * lost / asked.max(1.0));
    }
    Ok(())
}

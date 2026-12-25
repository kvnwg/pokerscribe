//! The versions of `docs/research/runs/outside_bot/WHERE.md` among weaker players: one seat, everybody on the same cards against the same
//! five people. One JSON line a table of 300 hands.
//!
//! ```text
//! borrow_weak --ours FILE.bps --tables DIR --other plcp:FILE?tables=DIR --versions "none;all;river" \
//!     --at formula|amateur|learned|folk --players SEED --seed N --sessions N [--first 0] [--threads 4]
//! ```
//!
//! `--players` is the people's own seed: the exam's kinds on a tuning seed only, the folk's open people only. `--seed` deals the
//! cards. Versions as `borrow_lead` takes them (`engine/crates/search/examples`). For
//! `docs/research/runs/outside_bot/FOREIGN_AT_WEAK_TABLES.md` a version may end in `~stored` (the other file answers only where it has
//! something stored, ours elsewhere) or `~blunt` (it reads raises before the flop as we would, `Walk::blunt`;
//! `~blunt-opens`, `-small`, `-large` and `-reraises`: only first raises, only the small or the large ones, only second raises).
//!
//! `--moves yes`: how often the two files fold, call and raise where the seat faces its first foreign raise, as more lines, by the
//! words of that raise. Only with one version, `foreign`.

use std::collections::BTreeMap;
use std::path::Path;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig};
use abstract_game::Offers;
use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};
use outside::plcp::reader::Reader;
use search::borrow::{agent, words, Borrow, WORDS};
use serde_json::json;

type File = Arc<dyn Strategy + Send + Sync>;

/// The outside file where it has something stored, ours elsewhere.
struct Stored(Arc<Reader>, File);

impl Strategy for Stored {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut hole_in = [false];
        self.0.unstored(public, &[hole], &mut hole_in);
        if hole_in[0] { &*self.1 as &dyn Strategy } else { &*self.0 }.action_probs(public, hole, out)
    }

    fn action_prob_for_range(&self, _: &PublicState<'_>, _: Action, _: &[[Card; 2]], _: &mut [f64]) {
        unreachable!("only a seat plays this")
    }
}

/// By the words of the first foreign raise and the street: decisions, and the sums of both files' chances to fold, call or check, and raise.
type Sums = Mutex<BTreeMap<u32, [f64; 7]>>;

/// Plays `theirs`, and keeps what both would do where the last raise is the first foreign one.
struct Compared {
    theirs: File,
    ours: File,
    menus: Arc<dyn Offers + Send + Sync>,
    sums: Arc<Sums>,
}

impl Strategy for Compared {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.theirs.action_probs(public, hole, out);
        let w = words(public, &*self.menus, true);
        let has = |word: &str| w & 1 << WORDS.iter().position(|x| *x == word).unwrap() != 0;
        // On the street of the first one, facing a foreign one. A second foreign raise of the same street is rare and counted too.
        let street = if has("met-pre") { "pre" } else { "flop" };
        if !has("odd-now") || !(has(street) || !has("met-pre") && !has("met-flop")) {
            return;
        }
        let mut own = ActionProbs::new();
        self.ours.action_probs(public, hole, &mut own);
        let mut add = [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
        for (at, probs) in [(1, own.as_slice()), (4, out.as_slice())] {
            for &(a, p) in probs {
                add[at + match a { Action::Fold => 0, Action::Check | Action::Call => 1, Action::RaiseTo(_) => 2 }] += p;
            }
        }
        let mut sums = self.sums.lock().unwrap();
        // Bits 11 to 15: the words of the first one.
        for (s, a) in sums.entry(w >> 11).or_default().iter_mut().zip(add) {
            *s += a;
        }
    }

    fn action_prob_for_range(&self, _: &PublicState<'_>, _: Action, _: &[[Card; 2]], _: &mut [f64]) {
        unreachable!("only a seat plays this")
    }
}

fn main() -> Result<(), String> {
    let flags = blueprint::table_match::parse_flags(&std::env::args().skip(1).collect::<Vec<_>>())?;
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, d: Option<u64>| match flags.get(k) {
        Some(v) => v.parse::<u64>().map_err(|_| format!("--{k} {v}: a number")),
        None => d.ok_or_else(|| format!("--{k} is needed")),
    };
    let (at, players) = (get("at")?, num("players", None)?);
    let kind = exam::Kind::named(&at);
    match (kind, at.as_str()) {
        (Some(_), _) if !matches!(exam::Range::of(players), Ok(exam::Range::Tuning)) => {
            return Err(format!("--players {players}: the exam's kinds on a tuning seed only"))
        }
        (Some(_), _) | (None, "folk") => {}
        _ => return Err(format!("--at {at}: formula, amateur, learned or folk")),
    }
    // Refuses the sealed people.
    folk_or(kind, players, 0)?;
    let file = TableBlueprint::open(Path::new(&get("ours")?), Some(Path::new(&get("tables")?)), Load::Map).map_err(|e| e.to_string())?;
    let ours = Arc::new(file.with_read_rules(ReadRules::parse("never-all-in+near-all-in")?));
    let menus = Arc::new(ours.game().menus().clone());
    let named = get("other")?;
    let other = search::agents::strategy(&named)?.strategy;
    let reader = |more: &str| Reader::named(&format!("{}{more}", named.strip_prefix("plcp:").ok_or("--other: plcp:")?));
    let sums = Arc::new(Sums::default());
    let compared = flags.contains_key("moves");
    let names = get("versions")?;
    let mut seats = Vec::new();
    for version in names.split(';') {
        let (text, how) = version.split_once('~').unwrap_or((version, ""));
        let other: File = match how {
            "" if compared => Arc::new(Compared { theirs: other.clone(), ours: ours.clone(), menus: menus.clone(), sums: sums.clone() }),
            "" => other.clone(),
            "stored" => Arc::new(Stored(Arc::new(reader("")?), ours.clone())),
            _ if how.starts_with("blunt") => Arc::new(reader(&format!("&gaps={how}"))?),
            _ => return Err(format!("{version}: ~stored, ~blunt, ~blunt-opens, ~blunt-small, ~blunt-large or ~blunt-reraises")),
        };
        let (kind, sizes) = search::borrow::version(text)?;
        let borrow = Arc::new(Borrow::new(ours.clone(), other, menus.clone(), kind, sizes));
        seats.push((version, borrow));
    }
    let arms: Vec<Agent> = seats.iter().map(|(name, b)| agent(name, b.clone())).collect();
    let (first, sessions) = (num("first", Some(0))?, num("sessions", None)?);
    let config = SessionConfig { first, threads: num("threads", Some(4))? as usize, ..SessionConfig::new(num("seed", None)?, sessions) };
    let table = |s: u64| folk_or(kind, players, s).expect("the seed was checked");
    let rows = play_sessions(&config, &arms, &table, &|_| {}).map_err(|e| e.to_string())?;
    let counts: Vec<[u64; 2]> = seats.iter().map(|(_, b)| b.counts()).collect();
    println!("{}", json!({"at": at, "versions": names, "players": players, "seed": config.seed, "decisions_and_borrowed": counts}));
    for r in rows {
        println!("{}", json!({"session": r.session, "bb100": r.bb_per_100, "illegal": r.illegal.iter().sum::<u64>()}));
    }
    for (w, s) in sums.lock().unwrap().iter() {
        let met: Vec<&str> = (0..5).filter(|i| w & 1 << i != 0).map(|i| WORDS[11 + i]).collect();
        println!("{}", json!({"first_foreign": met.join("."), "times": s[0], "ours": s[1..4].iter().map(|x| x / s[0]).collect::<Vec<_>>(), "theirs": s[4..].iter().map(|x| x / s[0]).collect::<Vec<_>>()}));
    }
    Ok(())
}

/// Table `number` of the exam's kind, or of the folk.
fn folk_or(kind: Option<exam::Kind>, players: u64, number: u64) -> Result<Vec<Agent>, String> {
    match kind {
        Some(kind) => exam::table(kind, players, number),
        None => folk::table(players, number),
    }
}

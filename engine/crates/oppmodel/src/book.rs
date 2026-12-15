//! The opponent book (L3, `docs/research/runs/l3/DESIGN.md`, section 6): one file per book,
//! holding F2's store, the opponents' ids, each opponent's safety ledger and counters, the
//! environment and σ*'s identity.
//!
//! ```text
//! "PSOPBK1\n"     8 bytes
//! header length   u32, little-endian
//! header          JSON, UTF-8 ([`FORMAT`], the environment, σ*, the configs, the players)
//! store           F2's store bytes, unchanged ("PSOPPMD\n", its own version and checksum)
//! checksum        u64, little-endian, FNV-1a over everything before it
//! ```
//!
//! Saved atomically (a temporary file beside it, written, flushed, renamed over the old one).
//! Refused on load, with the reason: a bad checksum, an unknown magic or format, an
//! environment the caller may not open (a simulator or arena book opens in either; a live book
//! never), a σ* that isn't the agent's, an id outside the book's namespace, or a header that
//! doesn't match the store. Nothing else is in the file: no timestamps, no screen names, no
//! cards but the showdowns F2 keeps for the notes. Book files are written only in the
//! simulator's and arena's work folders, never in the repository (`.gitignore` lists
//! `*.psbook`, and a repository test fails on any tracked file that starts with the magic).

use std::collections::HashMap;
use std::fmt;
use std::io::Write;
use std::path::Path;

use serde::{Deserialize, Serialize};

use crate::class::Format;
use crate::config::{ModelConfig, NoteConfig};
use crate::env::{EnvError, Environment};
use crate::obs::HandObs;
use crate::store::{PlayerId, Store};
use crate::update::{Scratch, UpdateInfo};

pub const MAGIC: &[u8; 8] = b"PSOPBK1\n";
pub const FORMAT: &str = "pokerscribe-opponent-book/1";

/// The strategy θ is a deviation from: a book built on another σ* means something else.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct SigmaStar {
    /// sha256 of the blueprint file.
    pub file_sha256: String,
    /// Its read rules (as the agent's name gives them).
    pub read_rules: String,
    /// The tables after the flop (`k10`, `k200`, ...).
    pub tables: String,
}

/// The ledger of the other γ (5.4): what the budget would be under the funding rule not
/// played.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Shadow {
    pub gamma: f64,
    pub risk_bb: f64,
    pub budget_bb: f64,
}

/// One opponent's safety ledger and counters (5.4), in big blinds.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Ledger {
    /// Hands observed with this opponent.
    pub hands: u64,
    /// Pots of two with this opponent that X searched.
    pub searched_pots: u64,
    /// Gifts measured (what the opponent gave up against S's solve).
    pub gifts_bb: f64,
    /// Of those, the ones in rounds X played its own solve.
    pub gifts_played_bb: f64,
    /// Risk charged: the extra exploitability over S of the rounds played.
    pub risk_bb: f64,
    /// The budget left.
    pub budget_bb: f64,
    pub shadow: Shadow,
    /// Changes the detector declared.
    pub changes: u64,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct PlayerEntry {
    id: String,
    slot: usize,
    #[serde(flatten)]
    ledger: Ledger,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Header {
    format: String,
    environment: String,
    sigma_star: SigmaStar,
    model_config: serde_json::Value,
    l3_config: serde_json::Value,
    generation: u64,
    hands: u64,
    players: Vec<PlayerEntry>,
}

/// A refusal, with the reason.
#[derive(Debug)]
pub enum BookError {
    Env(EnvError),
    Io(std::io::Error),
    Bad(String),
}

impl fmt::Display for BookError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            BookError::Env(e) => write!(f, "{e}"),
            BookError::Io(e) => write!(f, "{e}"),
            BookError::Bad(s) => f.write_str(s),
        }
    }
}

impl std::error::Error for BookError {}

impl From<EnvError> for BookError {
    fn from(e: EnvError) -> BookError {
        BookError::Env(e)
    }
}

impl From<std::io::Error> for BookError {
    fn from(e: std::io::Error) -> BookError {
        BookError::Io(e)
    }
}

fn bad(s: impl Into<String>) -> BookError {
    BookError::Bad(s.into())
}

pub fn fnv1a(bytes: &[u8]) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for &b in bytes {
        h ^= b as u64;
        h = h.wrapping_mul(0x0000_0100_0000_01b3);
    }
    h
}

/// The opponents' profiles and ledgers in one environment, built on one σ*.
pub struct Book {
    env: Environment,
    sigma_star: SigmaStar,
    store: Store,
    ids: Vec<String>,
    index: HashMap<String, PlayerId>,
    ledgers: Vec<Ledger>,
    /// L3's constants (5.5), as `l3.json` gives them; carried, not read here.
    pub l3_config: serde_json::Value,
    generation: u64,
    hands: u64,
}

impl Book {
    /// An empty book. Only our own environments exist to pass ([`Environment`]).
    pub fn new(
        env: Environment,
        format: Format,
        cfg: ModelConfig,
        sigma_star: SigmaStar,
        l3_config: serde_json::Value,
    ) -> Book {
        Book {
            env,
            sigma_star,
            store: Store::new(format, cfg),
            ids: Vec::new(),
            index: HashMap::new(),
            ledgers: Vec::new(),
            l3_config,
            generation: 0,
            hands: 0,
        }
    }

    pub fn environment(&self) -> &Environment {
        &self.env
    }

    pub fn sigma_star(&self) -> &SigmaStar {
        &self.sigma_star
    }

    /// The model store: decisions read snapshots from it.
    pub fn store(&self) -> &Store {
        &self.store
    }

    /// Updates observed so far (one per opponent per hand): grows with every update and is
    /// saved with the book.
    pub fn generation(&self) -> u64 {
        self.generation
    }

    /// Hands observed so far.
    pub fn hands(&self) -> u64 {
        self.hands
    }

    pub fn players(&self) -> usize {
        self.ids.len()
    }

    /// The player with this id, if the book has one.
    pub fn player(&self, id: &str) -> Option<PlayerId> {
        self.index.get(id).copied()
    }

    /// The player with this id, added if new. Refused outside the book's namespace.
    pub fn player_or_add(&mut self, id: &str) -> Result<PlayerId, BookError> {
        if let Some(p) = self.player(id) {
            return Ok(p);
        }
        self.env.check_id(id)?;
        let p = self.store.add_player();
        debug_assert_eq!(p, self.ids.len());
        self.ids.push(id.to_string());
        self.index.insert(id.to_string(), p);
        self.ledgers.push(Ledger::default());
        Ok(p)
    }

    pub fn id(&self, p: PlayerId) -> &str {
        &self.ids[p]
    }

    pub fn ledger(&self, p: PlayerId) -> &Ledger {
        &self.ledgers[p]
    }

    pub fn ledger_mut(&mut self, p: PlayerId) -> &mut Ledger {
        &mut self.ledgers[p]
    }

    /// Learns one hand of player `p` (F2's update; its counters in the ledger).
    pub fn observe(&mut self, p: PlayerId, obs: &HandObs, scratch: &mut Scratch) -> UpdateInfo {
        let info = self.store.update(p, obs, scratch);
        self.generation += 1;
        let ledger = &mut self.ledgers[p];
        ledger.hands += 1;
        if info.change {
            ledger.changes += 1;
        }
        info
    }

    /// Counts a finished hand (once per hand, whoever was in it).
    pub fn end_hand(&mut self) {
        self.hands += 1;
    }

    /// The notes page of player `p`, for people (never read by decisions). Only for books of
    /// our own environments (7.1(6)).
    pub fn page(&self, p: PlayerId, nc: &NoteConfig) -> Result<String, BookError> {
        self.env.check_notes()?;
        Ok(crate::notes::page(
            &self.store.snapshot(p),
            self.store.config(),
            nc,
            &self.ids[p],
        ))
    }

    /// The file's bytes.
    pub fn to_bytes(&self) -> Result<Vec<u8>, BookError> {
        let header = Header {
            format: FORMAT.to_string(),
            environment: self.env.name(),
            sigma_star: self.sigma_star.clone(),
            model_config: serde_json::to_value(self.store.config())
                .map_err(|e| bad(format!("model config: {e}")))?,
            l3_config: self.l3_config.clone(),
            generation: self.generation,
            hands: self.hands,
            players: self
                .ids
                .iter()
                .zip(&self.ledgers)
                .enumerate()
                .map(|(slot, (id, ledger))| PlayerEntry {
                    id: id.clone(),
                    slot,
                    ledger: ledger.clone(),
                })
                .collect(),
        };
        let json = serde_json::to_vec(&header).map_err(|e| bad(format!("header: {e}")))?;
        let mut out = Vec::with_capacity(16 + json.len());
        out.extend_from_slice(MAGIC);
        out.extend_from_slice(&(json.len() as u32).to_le_bytes());
        out.extend_from_slice(&json);
        self.store.save(&mut out)?;
        let sum = fnv1a(&out);
        out.extend_from_slice(&sum.to_le_bytes());
        Ok(out)
    }

    /// Saves to `path` atomically: a temporary file beside it, written, flushed and synced,
    /// then renamed over the old one.
    pub fn save(&self, path: &Path) -> Result<(), BookError> {
        let bytes = self.to_bytes()?;
        let mut tmp = path.as_os_str().to_owned();
        tmp.push(".tmp");
        let tmp = std::path::PathBuf::from(tmp);
        {
            let mut f = std::fs::File::create(&tmp)?;
            f.write_all(&bytes)?;
            f.flush()?;
            f.sync_all()?;
        }
        std::fs::rename(&tmp, path)?;
        Ok(())
    }

    /// Reads a book in environment `here`, for an agent whose σ* is `sigma_star`.
    pub fn from_bytes(
        bytes: &[u8],
        here: &Environment,
        sigma_star: &SigmaStar,
    ) -> Result<Book, BookError> {
        if bytes.len() < MAGIC.len() + 4 + 8 {
            return Err(bad("too short to be a book"));
        }
        if &bytes[..MAGIC.len()] != MAGIC {
            return Err(bad("not an opponent book (unknown magic)"));
        }
        let (body, tail) = bytes.split_at(bytes.len() - 8);
        if fnv1a(body).to_le_bytes() != tail {
            return Err(bad(
                "the book's checksum doesn't match: the file is damaged",
            ));
        }
        let at = MAGIC.len();
        let len = u32::from_le_bytes(body[at..at + 4].try_into().unwrap()) as usize;
        let start = at + 4;
        if start + len > body.len() {
            return Err(bad("the header runs past the end"));
        }
        let header: Header = serde_json::from_slice(&body[start..start + len])
            .map_err(|e| bad(format!("the header can't be read: {e}")))?;
        if header.format != FORMAT {
            return Err(bad(format!("unknown book format {:?}", header.format)));
        }
        here.may_open(&header.environment)?;
        let env = Environment::from_name(&header.environment)?;
        if header.sigma_star.file_sha256 != sigma_star.file_sha256
            || header.sigma_star.read_rules != sigma_star.read_rules
            || header.sigma_star.tables != sigma_star.tables
        {
            return Err(bad(format!(
                "the book was built on another sigma* ({:?}), not the agent's ({:?})",
                header.sigma_star, sigma_star
            )));
        }
        let store = Store::load(&mut &body[start + len..])?;
        let cfg = serde_json::to_value(store.config()).map_err(|e| bad(e.to_string()))?;
        if cfg != header.model_config {
            return Err(bad("the header's model config isn't the store's"));
        }
        if header.players.len() != store.players() {
            return Err(bad(format!(
                "the header lists {} players and the store holds {}",
                header.players.len(),
                store.players()
            )));
        }
        let mut ids = Vec::new();
        let mut index = HashMap::new();
        let mut ledgers = Vec::new();
        for (slot, entry) in header.players.into_iter().enumerate() {
            if entry.slot != slot {
                return Err(bad(format!("player {:?} is out of order", entry.id)));
            }
            env.check_id(&entry.id)?;
            if index.insert(entry.id.clone(), slot).is_some() {
                return Err(bad(format!("the id {:?} is listed twice", entry.id)));
            }
            ids.push(entry.id);
            ledgers.push(entry.ledger);
        }
        Ok(Book {
            env,
            sigma_star: header.sigma_star,
            store,
            ids,
            index,
            ledgers,
            l3_config: header.l3_config,
            generation: header.generation,
            hands: header.hands,
        })
    }

    /// Loads the book at `path`; see [`Book::from_bytes`].
    pub fn load(
        path: &Path,
        here: &Environment,
        sigma_star: &SigmaStar,
    ) -> Result<Book, BookError> {
        let bytes = std::fs::read(path)?;
        Book::from_bytes(&bytes, here, sigma_star)
    }

    /// The book at `path`, or an empty one when there is no file there (a host that names a
    /// book starts it empty the first time).
    pub fn load_or_new(
        path: &Path,
        here: Environment,
        format: Format,
        cfg: ModelConfig,
        sigma_star: SigmaStar,
        l3_config: serde_json::Value,
    ) -> Result<Book, BookError> {
        if path.exists() {
            Book::load(path, &here, &sigma_star)
        } else {
            Ok(Book::new(here, format, cfg, sigma_star, l3_config))
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::class::{Facing, Situation};
    use crate::obs::{ActionKind, Combo};

    fn sigma_star() -> SigmaStar {
        SigmaStar {
            file_sha256: "ab".repeat(32),
            read_rules: "never-all-in+near-all-in".to_string(),
            tables: "k10".to_string(),
        }
    }

    /// A hand of a player who raises the flop with bucket `b` (of 10).
    fn hand(b: u16, raised: bool) -> HandObs {
        let actions = [
            ActionKind::Fold,
            ActionKind::Passive,
            ActionKind::Raise { index: 0, count: 1 },
        ];
        let mut sigma = Vec::new();
        for k in 0..10 {
            let s = k as f32 / 10.0;
            sigma.extend_from_slice(&[0.5 - 0.4 * s, 0.4, 0.1 + 0.4 * s]);
        }
        let situation = Situation {
            street: 1,
            facing: Facing::Bet,
            pot_type: 1,
            multiway: false,
            position: 2,
            depth: 1,
            texture: 2,
            size: 1,
        };
        let mut obs = HandObs::default();
        obs.push_decision(situation, &actions, if raised { 2 } else { 1 }, &sigma);
        obs.combos = (0..60u8)
            .map(|i| Combo {
                cards: [i % 52, (i + 7) % 52],
                weight: 1.0,
                bucket: [0, (i % 10) as u16, 0, 0],
            })
            .collect();
        obs.shown = Some(b as u32);
        obs
    }

    fn played() -> Book {
        let mut book = Book::new(
            Environment::simulator(),
            Format::SixMax,
            ModelConfig::default(),
            sigma_star(),
            serde_json::json!({"p_max": 0.5}),
        );
        let mut sc = Scratch::new();
        let a = book.player_or_add("sim:station0").unwrap();
        let b = book.player_or_add("sim:nit1").unwrap();
        assert_eq!(book.player_or_add("sim:station0").unwrap(), a);
        for i in 0..40u16 {
            book.observe(a, &hand(i % 10, true), &mut sc);
            book.observe(b, &hand(i % 10, i % 3 == 0), &mut sc);
            book.end_hand();
        }
        book.ledger_mut(a).gifts_bb = 3.25;
        book.ledger_mut(b).shadow.gamma = 1.0;
        book
    }

    fn rewrite_header(bytes: &[u8], edit: impl Fn(&mut serde_json::Value)) -> Vec<u8> {
        let len = u32::from_le_bytes(bytes[8..12].try_into().unwrap()) as usize;
        let mut header: serde_json::Value = serde_json::from_slice(&bytes[12..12 + len]).unwrap();
        edit(&mut header);
        let json = serde_json::to_vec(&header).unwrap();
        let mut out = Vec::new();
        out.extend_from_slice(MAGIC);
        out.extend_from_slice(&(json.len() as u32).to_le_bytes());
        out.extend_from_slice(&json);
        out.extend_from_slice(&bytes[12 + len..bytes.len() - 8]);
        let sum = fnv1a(&out);
        out.extend_from_slice(&sum.to_le_bytes());
        out
    }

    #[test]
    fn a_book_round_trips_to_the_byte() {
        let book = played();
        let bytes = book.to_bytes().unwrap();
        assert_eq!(&bytes[..8], MAGIC);
        for here in [Environment::simulator(), Environment::arena()] {
            let back = Book::from_bytes(&bytes, &here, &sigma_star()).unwrap();
            assert_eq!(back.to_bytes().unwrap(), bytes);
            assert_eq!(back.environment(), &Environment::simulator());
            assert_eq!(back.players(), 2);
            assert_eq!(back.player("sim:nit1"), Some(1));
            assert_eq!(back.ledger(0).gifts_bb, 3.25);
            assert_eq!(back.ledger(0).hands, 40);
            assert_eq!(back.ledger(1).shadow.gamma, 1.0);
            assert_eq!((back.hands(), back.generation()), (40, 80));
            assert_eq!(back.l3_config, serde_json::json!({"p_max": 0.5}));
            for p in 0..2 {
                assert_eq!(
                    back.store().snapshot(p).root_mean(),
                    book.store().snapshot(p).root_mean()
                );
            }
        }
    }

    #[test]
    fn a_book_saves_atomically_and_loads() {
        let dir = std::env::temp_dir().join(format!("psbook-test-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("lab.psbook");
        let book = played();
        book.save(&path).unwrap();
        // Saved again over itself: replaced, and no temporary file left behind.
        book.save(&path).unwrap();
        let names: Vec<_> = std::fs::read_dir(&dir)
            .unwrap()
            .map(|e| e.unwrap().file_name())
            .collect();
        assert_eq!(names, vec![std::ffi::OsString::from("lab.psbook")]);
        let back = Book::load(&path, &Environment::arena(), &sigma_star()).unwrap();
        assert_eq!(back.to_bytes().unwrap(), book.to_bytes().unwrap());
        let fresh = Book::load_or_new(
            &dir.join("none.psbook"),
            Environment::simulator(),
            Format::SixMax,
            ModelConfig::default(),
            sigma_star(),
            serde_json::Value::Null,
        )
        .unwrap();
        assert_eq!(fresh.players(), 0);
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn bad_books_are_refused_with_the_reason() {
        let bytes = played().to_bytes().unwrap();
        let here = Environment::simulator();
        let refused = |b: &[u8], sigma: &SigmaStar, why: &str| {
            let e = Book::from_bytes(b, &here, sigma).err().expect(why);
            assert!(e.to_string().contains(why), "{why}: {e}");
        };
        let mut flipped = bytes.clone();
        let mid = flipped.len() / 2;
        flipped[mid] ^= 1;
        refused(&flipped, &sigma_star(), "checksum");
        let mut magic = bytes.clone();
        magic[0] = b'X';
        refused(&magic, &sigma_star(), "magic");
        refused(&bytes[..10], &sigma_star(), "too short");
        let other = SigmaStar {
            file_sha256: "cd".repeat(32),
            ..sigma_star()
        };
        refused(&bytes, &other, "another sigma*");
        let rules = SigmaStar {
            read_rules: "never-all-in".to_string(),
            ..sigma_star()
        };
        refused(&bytes, &rules, "another sigma*");
        let live = rewrite_header(&bytes, |h| h["environment"] = "live:ggpoker".into());
        refused(&live, &sigma_star(), "no live environment");
        let unknown = rewrite_header(&bytes, |h| h["environment"] = "lab".into());
        refused(&unknown, &sigma_star(), "unknown environment");
        let format = rewrite_header(&bytes, |h| {
            h["format"] = "pokerscribe-opponent-book/2".into()
        });
        refused(&format, &sigma_star(), "unknown book format");
        let outside = rewrite_header(&bytes, |h| h["players"][1]["id"] = "arena:x#1".into());
        refused(&outside, &sigma_star(), "namespace");
        let twice = rewrite_header(&bytes, |h| h["players"][1]["id"] = "sim:station0".into());
        refused(&twice, &sigma_star(), "twice");
        let order = rewrite_header(&bytes, |h| h["players"][1]["slot"] = 0.into());
        refused(&order, &sigma_star(), "out of order");
        let fewer = rewrite_header(&bytes, |h| {
            h["players"].as_array_mut().unwrap().pop();
        });
        refused(&fewer, &sigma_star(), "players");
        let extra = rewrite_header(&bytes, |h| h["screen_name"] = "x".into());
        refused(&extra, &sigma_star(), "header can't be read");
    }

    #[test]
    fn ids_outside_the_namespace_are_refused() {
        let mut book = played();
        assert!(book.player_or_add("arena:x#1").is_err());
        assert!(book.player_or_add("station0").is_err());
        assert!(book.player_or_add("sim:").is_err());
        assert!(book.player_or_add("sim:station1").is_ok());
        assert!(book.page(0, &NoteConfig::default()).is_ok());
    }
}

//! The one list of agent names (`engine/crates/arena/agents.json`), read by every program in
//! both languages (Python: `tools/agents.py`). It says what each name means and which programs
//! can play it; `search::agents` opens them (a crate can only open what it depends on, and the
//! search crate depends on them all).

use std::sync::OnceLock;

use serde::Deserialize;

/// One name of the list.
#[derive(Clone, Debug, Deserialize)]
pub struct Entry {
    /// The whole name, or a prefix ending in `:`.
    pub name: String,
    /// How it is written, options included.
    pub form: String,
    pub what: String,
    /// Who can seat it: `engine` (`search::agents::open`) or `python`.
    #[serde(rename = "match")]
    pub seated_by: String,
    /// It says its chances for any hand (`lbr::Strategy`).
    pub strategy: bool,
    /// The command that lets the attackers read it.
    pub lbr6: Option<String>,
    /// Why they can't.
    pub lbr6_why: Option<String>,
    /// It remembers the players of a session ([`crate::Player::begin_session`]).
    pub memory: bool,
}

impl Entry {
    pub fn is_prefix(&self) -> bool {
        self.name.ends_with(':')
    }
}

#[derive(Deserialize)]
struct List {
    agents: Vec<Entry>,
    lbr6_names: std::collections::BTreeMap<String, String>,
}

fn list() -> &'static List {
    static LIST: OnceLock<List> = OnceLock::new();
    LIST.get_or_init(|| {
        serde_json::from_str(include_str!("../agents.json")).expect("agents.json is a list of agents")
    })
}

/// Every entry, in the list's order.
pub fn all() -> &'static [Entry] {
    &list().agents
}

/// The entry `name` belongs to: the name itself, or its prefix.
pub fn entry(name: &str) -> Option<&'static Entry> {
    all().iter().find(|e| {
        if e.is_prefix() {
            name.starts_with(&e.name)
        } else {
            name == e.name
        }
    })
}

/// The entry of `name`, or an error that lists the names.
pub fn known(name: &str) -> Result<&'static Entry, String> {
    entry(name).ok_or_else(|| {
        let forms: Vec<&str> = all().iter().map(|e| e.form.as_str()).collect();
        format!("no agent is called {name:?}: the names are {}", forms.join(", "))
    })
}

/// A name of LBR6's command line as the list has it: `agent:NAME` is the arena's `NAME`, and
/// the short names it had first (`fold`, `random`, ...) are LBR's test players.
pub fn from_lbr6(name: &str) -> &str {
    match name.strip_prefix("agent:") {
        Some(rest) if !rest.contains(':') => rest,
        _ => list().lbr6_names.get(name).map_or(name, String::as_str),
    }
}

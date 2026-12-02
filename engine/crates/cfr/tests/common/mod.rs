#![allow(dead_code)]

use cfr::{expected_values, exploitability, Game, Solver};

/// Exploitability and player 0's value of a solver's average policy.
pub fn measure<G: Game, S: Solver>(game: &G, solver: &S) -> (f64, f64) {
    let pol = solver.average_policy();
    (exploitability(game, &pol), expected_values(game, &pol)[0])
}

/// A minimal JSON reader, enough for the committed reference file.
#[derive(Debug, Clone)]
pub enum Json {
    Null,
    Bool(bool),
    Num(f64),
    Str(String),
    Arr(Vec<Json>),
    Obj(Vec<(String, Json)>),
}

impl Json {
    pub fn parse(text: &str) -> Json {
        let mut p = Parser {
            s: text.as_bytes(),
            i: 0,
        };
        let v = p.value();
        p.ws();
        assert_eq!(p.i, p.s.len(), "trailing data in JSON");
        v
    }

    pub fn get(&self, key: &str) -> &Json {
        match self {
            Json::Obj(kv) => {
                &kv.iter()
                    .find(|(k, _)| k == key)
                    .unwrap_or_else(|| panic!("no key {key}"))
                    .1
            }
            _ => panic!("not an object"),
        }
    }

    pub fn num(&self) -> f64 {
        match self {
            Json::Num(x) => *x,
            _ => panic!("not a number: {self:?}"),
        }
    }

    pub fn arr(&self) -> &[Json] {
        match self {
            Json::Arr(a) => a,
            _ => panic!("not an array"),
        }
    }
}

struct Parser<'a> {
    s: &'a [u8],
    i: usize,
}

impl Parser<'_> {
    fn ws(&mut self) {
        while self.i < self.s.len() && self.s[self.i].is_ascii_whitespace() {
            self.i += 1;
        }
    }

    fn eat(&mut self, c: u8) {
        self.ws();
        assert_eq!(
            self.s[self.i], c,
            "expected '{}' at byte {}",
            c as char, self.i
        );
        self.i += 1;
    }

    fn string(&mut self) -> String {
        self.eat(b'"');
        let start = self.i;
        while self.s[self.i] != b'"' {
            assert_ne!(self.s[self.i], b'\\', "escapes not supported");
            self.i += 1;
        }
        let out = String::from_utf8(self.s[start..self.i].to_vec()).unwrap();
        self.i += 1;
        out
    }

    fn value(&mut self) -> Json {
        self.ws();
        match self.s[self.i] {
            b'{' => {
                self.i += 1;
                let mut kv = Vec::new();
                self.ws();
                if self.s[self.i] == b'}' {
                    self.i += 1;
                    return Json::Obj(kv);
                }
                loop {
                    let k = self.string();
                    self.eat(b':');
                    kv.push((k, self.value()));
                    self.ws();
                    self.i += 1;
                    if self.s[self.i - 1] == b'}' {
                        return Json::Obj(kv);
                    }
                }
            }
            b'[' => {
                self.i += 1;
                let mut a = Vec::new();
                self.ws();
                if self.s[self.i] == b']' {
                    self.i += 1;
                    return Json::Arr(a);
                }
                loop {
                    a.push(self.value());
                    self.ws();
                    self.i += 1;
                    if self.s[self.i - 1] == b']' {
                        return Json::Arr(a);
                    }
                }
            }
            b'"' => Json::Str(self.string()),
            b't' => {
                self.i += 4;
                Json::Bool(true)
            }
            b'f' => {
                self.i += 5;
                Json::Bool(false)
            }
            b'n' => {
                self.i += 4;
                Json::Null
            }
            _ => {
                let start = self.i;
                while self.i < self.s.len() && b"+-0123456789.eE".contains(&self.s[self.i]) {
                    self.i += 1;
                }
                Json::Num(
                    std::str::from_utf8(&self.s[start..self.i])
                        .unwrap()
                        .parse()
                        .unwrap(),
                )
            }
        }
    }
}

/// Everything a Monte Carlo run is, as raw bits in key order: what must be
/// equal for two runs to be the same run.
#[derive(Debug, PartialEq, Eq, Clone)]
pub struct RunState {
    pub iterations: u64,
    pub stats: cfr::MccfrStats,
    pub keys: Vec<u64>,
    pub regrets: Vec<u64>,
    pub strategy_sums: Vec<u64>,
}

pub fn run_state<G: Game + Sync>(solver: &cfr::Mccfr<G>) -> RunState {
    RunState {
        iterations: solver.iterations(),
        stats: solver.stats(),
        keys: solver.table().keys().to_vec(),
        regrets: solver.regrets().iter().map(|x| x.to_bits()).collect(),
        strategy_sums: solver.strategy_sums().iter().map(|x| x.to_bits()).collect(),
    }
}

/// A folder of its own for a test's files, removed when dropped.
pub struct TempDir(pub std::path::PathBuf);

impl TempDir {
    pub fn new(name: &str) -> Self {
        let dir = std::env::temp_dir().join(format!("cfr-test-{}-{name}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        TempDir(dir)
    }

    pub fn file(&self, name: &str) -> std::path::PathBuf {
        self.0.join(name)
    }
}

impl Drop for TempDir {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

/// Which groups of a [`Densified`] game keep an average.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Averages {
    /// Every group: the algorithm of the index, so the same run.
    All,
    /// Only the sets before the first chance node after a decision (the first betting
    /// round), as Pluribus kept them.
    FirstRound,
}

/// A game with its information sets numbered as [`cfr::DenseLayout`] wants them: the whole
/// tree is walked, the sets grouped by (first round or not, player, actions), each group's
/// members in key order, and keys renumbered `member * groups + group`. Everything else is
/// the inner game's, draws included, so a run of it is the inner game's run with other keys.
pub struct Densified<G: cfr::Game> {
    pub inner: G,
    /// Inner key to dense key.
    pub keys: std::collections::HashMap<cfr::InfoKey, cfr::InfoKey>,
    /// Inner keys of the first round.
    pub first_round: std::collections::HashSet<cfr::InfoKey>,
    pub groups: Vec<cfr::DenseGroup>,
}

impl<G: cfr::Game> Densified<G> {
    /// `extra` groups go after the game's own: sets no play reaches.
    pub fn new(inner: G, averages: Averages, extra: &[cfr::DenseGroup]) -> Self {
        use std::collections::{BTreeMap, BTreeSet};
        let mut found: BTreeMap<(bool, usize, usize), BTreeSet<cfr::InfoKey>> = BTreeMap::new();
        fn walk<G: cfr::Game>(
            g: &G,
            s: &G::State,
            decided: bool,
            later: bool,
            found: &mut BTreeMap<(bool, usize, usize), BTreeSet<cfr::InfoKey>>,
        ) {
            match g.node(s) {
                cfr::Node::Terminal => {}
                cfr::Node::Chance => {
                    let mut out = Vec::new();
                    g.chance_outcomes(s, &mut out);
                    for (a, _) in out {
                        walk(g, &cfr::child(g, s, a), decided, later || decided, found);
                    }
                }
                cfr::Node::Player(p) => {
                    let mut actions = Vec::new();
                    g.legal_actions(s, &mut actions);
                    found
                        .entry((later, p, actions.len()))
                        .or_default()
                        .insert(g.info_key(s));
                    for a in actions {
                        walk(g, &cfr::child(g, s, a), true, later, found);
                    }
                }
            }
        }
        walk(&inner, &inner.root(), false, false, &mut found);
        let total = (found.len() + extra.len()) as u64;
        let mut keys = std::collections::HashMap::new();
        let mut first_round = std::collections::HashSet::new();
        let mut groups = Vec::new();
        for (g, ((later, player, actions), members)) in found.into_iter().enumerate() {
            for (m, &key) in members.iter().enumerate() {
                keys.insert(key, m as u64 * total + g as u64);
                if !later {
                    first_round.insert(key);
                }
            }
            groups.push(cfr::DenseGroup {
                sets: members.len() as u64,
                actions,
                player,
                average: averages == Averages::All || !later,
            });
        }
        groups.extend_from_slice(extra);
        Densified {
            inner,
            keys,
            first_round,
            groups,
        }
    }

    pub fn layout(&self) -> cfr::DenseLayout {
        cfr::DenseLayout::new(self.groups.iter().copied())
    }
}

impl<G: cfr::Game> cfr::Game for Densified<G> {
    type State = G::State;
    fn num_players(&self) -> usize {
        self.inner.num_players()
    }
    fn root(&self) -> G::State {
        self.inner.root()
    }
    fn node(&self, s: &G::State) -> cfr::Node {
        self.inner.node(s)
    }
    fn chance_outcomes(&self, s: &G::State, out: &mut Vec<(cfr::Action, f64)>) {
        self.inner.chance_outcomes(s, out)
    }
    fn legal_actions(&self, s: &G::State, out: &mut Vec<cfr::Action>) {
        self.inner.legal_actions(s, out)
    }
    fn apply(&self, s: &mut G::State, a: cfr::Action) {
        self.inner.apply(s, a)
    }
    fn info_key(&self, s: &G::State) -> cfr::InfoKey {
        self.keys[&self.inner.info_key(s)]
    }
    fn utility(&self, s: &G::State, player: usize) -> f64 {
        self.inner.utility(s, player)
    }
    fn sample_chance(
        &self,
        s: &G::State,
        rng: &mut cfr::Rng,
        scratch: &mut Vec<(cfr::Action, f64)>,
    ) -> cfr::Action {
        self.inner.sample_chance(s, rng, scratch)
    }
    fn prune_exempt(&self, s: &G::State) -> bool {
        self.inner.prune_exempt(s)
    }
}

/// Each information set's regrets and strategy sums as raw bits, by key: what
/// [`cfr::Mccfr::for_each_set`] gives (no sums where the dense layout keeps none).
pub fn numbers<G: cfr::Game + Sync>(
    solver: &cfr::Mccfr<G>,
) -> std::collections::HashMap<cfr::InfoKey, (Vec<u64>, Vec<u64>)> {
    let mut out = std::collections::HashMap::new();
    solver.for_each_set(|key, r, s| {
        let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<u64>>();
        assert!(out.insert(key, (bits(r), bits(s))).is_none(), "{key} twice");
    });
    out
}

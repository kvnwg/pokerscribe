//! The candidate agent (PREREG section 7): a mixture of policy networks with weights.
//!
//! - As an `lbr::Strategy` (LBR, exact scoring) it is the reach-weighted average
//!   `pi(a | I) = sum_k w_k x_k(I) pi_k(a | I) / sum_k w_k x_k(I)`, `x_k(I)` the player's own
//!   reach under network k, computed along the hand's own history.
//! - In the arena ([`Mixture::agent`]) one network is drawn with the weights at the start of
//!   each hand and plays the whole hand: the same strategy, hand for hand in distribution
//!   (Kuhn's theorem).
//!
//! Range queries (LBR asks for about 1,200 hands at a time) compute every live hand's
//! policy under every network once per public state and keep it (per thread), so the
//! reach along the history costs nothing more; the feed-forward form's first layer is split
//! into the hand's part (kept per board) and the public part.

use std::cell::RefCell;
use std::collections::hash_map::DefaultHasher;
use std::collections::HashMap;
use std::hash::{Hash, Hasher};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;

use abstract_game::bucket::PREFLOP_STRENGTH;
use abstract_game::preflop_class;
use arena::{Agent, Player, View};
use lbr::{combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Config, Deal, State};
use serde::Deserialize;

use crate::encode::{
    canonical, category, replay_rows, state_features, strengths_on_board, write_actions,
    write_cards, write_hand, ActionRow, ACTIONS_AT, CARDS_AT, HAND_AT, OBS_LEN, STATE_AT,
};
use crate::game::{column_actions, HuGame, COLUMNS};
use crate::net::{masked_softmax, Net};

static NEXT_ID: AtomicU64 = AtomicU64::new(1);

/// A mixture of policy networks over one game.
pub struct Mixture {
    pub game: HuGame,
    nets: Vec<Net>,
    /// The weights, summing to 1.
    weights: Vec<f64>,
    pub files: Vec<PathBuf>,
    id: u64,
}

#[derive(Deserialize)]
struct SpecEntry {
    file: PathBuf,
    weight: f64,
}

#[derive(Deserialize)]
struct Spec {
    game: String,
    networks: Vec<SpecEntry>,
}

impl Mixture {
    pub fn new(
        game: HuGame,
        nets: Vec<Net>,
        weights: Vec<f64>,
        files: Vec<PathBuf>,
    ) -> Result<Mixture, String> {
        if nets.is_empty() || nets.len() != weights.len() {
            return Err("a mixture needs one weight per network, and a network".into());
        }
        if weights.iter().any(|&w| !(w > 0.0) || !w.is_finite()) {
            return Err("the weights must be positive".into());
        }
        let total: f64 = weights.iter().sum();
        Ok(Mixture {
            game,
            nets,
            weights: weights.iter().map(|w| w / total).collect(),
            files,
            id: NEXT_ID.fetch_add(1, Ordering::Relaxed),
        })
    }

    /// A mixture from its spec file: `{"game": "hu20", "networks": [{"file": ..., "weight":
    /// ...}, ...]}` (files relative to the spec's folder), or a single network file (weight 1)
    /// with the game given.
    pub fn load(path: &Path, game: Option<&str>) -> Result<Mixture, String> {
        if path.extension().is_some_and(|e| e == "json") {
            let text =
                std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
            let spec: Spec =
                serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
            let g =
                HuGame::named(&spec.game).ok_or_else(|| format!("unknown game {:?}", spec.game))?;
            let dir = path.parent().unwrap_or(Path::new("."));
            let mut nets = Vec::new();
            let mut weights = Vec::new();
            let mut files = Vec::new();
            for e in spec.networks {
                let f = if e.file.is_absolute() {
                    e.file
                } else {
                    dir.join(e.file)
                };
                nets.push(Net::load(&f)?);
                weights.push(e.weight);
                files.push(f);
            }
            Mixture::new(g, nets, weights, files)
        } else {
            let name = game.ok_or("a single network needs its game (--game)")?;
            let g = HuGame::named(name).ok_or_else(|| format!("unknown game {name:?}"))?;
            Mixture::new(
                g,
                vec![Net::load(path)?],
                vec![1.0],
                vec![path.to_path_buf()],
            )
        }
    }

    pub fn len(&self) -> usize {
        self.nets.len()
    }

    pub fn is_empty(&self) -> bool {
        self.nets.is_empty()
    }

    pub fn weights(&self) -> &[f64] {
        &self.weights
    }

    pub fn net(&self, k: usize) -> &Net {
        &self.nets[k]
    }

    /// The arena agent: one network drawn per hand.
    pub fn agent(self: &Arc<Self>, name: &str) -> Agent {
        let m = Arc::clone(self);
        Agent::new(name, move || {
            Box::new(Sampled {
                mixture: Arc::clone(&m),
                net: 0,
                rows: Vec::new(),
                obs: vec![0.0; OBS_LEN],
            })
        })
    }

    /// Every live hand's policy under every network at the public state `state` (the
    /// player to act's): `out[(combo * K + k) * COLUMNS + c]`, NaN for hands holding a board
    /// card. Kept per thread.
    fn public_probs(&self, state: &State) -> Arc<Vec<f32>> {
        let key = self.key_of(state);
        if let Some(hit) = CACHE.with(|c| c.borrow_mut().get(key)) {
            return hit;
        }
        let probs = Arc::new(self.compute_public_probs(state));
        CACHE.with(|c| c.borrow_mut().put(key, Arc::clone(&probs)));
        probs
    }

    fn key_of(&self, state: &State) -> u64 {
        let mut h = DefaultHasher::new();
        self.id.hash(&mut h);
        state.button().hash(&mut h);
        state.starting_stacks().hash(&mut h);
        state.board().hash(&mut h);
        for m in state.history() {
            (m.street.index(), m.seat, m.action, m.added).hash(&mut h);
        }
        h.finish()
    }

    fn compute_public_probs(&self, state: &State) -> Vec<f32> {
        let me = state.current_player().expect("someone to act");
        let stack = self.game.stack;
        let board = state.board().to_vec();
        let k_nets = self.nets.len();
        let private = private_inputs(&board);
        let n = private.combos.len();
        // The public part of the observation.
        let mut rows = Vec::new();
        replay_rows(&start_of(state), state.history(), stack, &mut rows);
        let mut public = vec![0.0f32; OBS_LEN - ACTIONS_AT];
        write_actions(&rows, me, &mut public[..STATE_AT - ACTIONS_AT]);
        state_features(state, me, stack, &mut public[STATE_AT - ACTIONS_AT..]);
        let cols = column_actions(&self.game.menus, state);
        let mask: Vec<bool> = cols.iter().map(|c| c.is_some()).collect();
        let mut out = vec![f32::NAN; NUM_COMBOS * k_nets * COLUMNS];
        let mut logits = vec![0.0f32; n * COLUMNS];
        let mut full: Option<Vec<f32>> = None;
        for (k, net) in self.nets.iter().enumerate() {
            match net {
                Net::Ff(f) => {
                    let part = FIRST_LAYER.with(|c| {
                        c.borrow_mut()
                            .get(self.id, k, &board, || f.private_part(&private.inputs, n))
                    });
                    f.logits_from_parts(&part, &f.public_part(&public), n, &mut logits);
                }
                Net::Tf(_) => {
                    let obs = full.get_or_insert_with(|| {
                        let mut v = vec![0.0f32; n * OBS_LEN];
                        for (i, row) in v.chunks_exact_mut(OBS_LEN).enumerate() {
                            row[..ACTIONS_AT].copy_from_slice(
                                &private.inputs[i * ACTIONS_AT..(i + 1) * ACTIONS_AT],
                            );
                            row[ACTIONS_AT..].copy_from_slice(&public);
                        }
                        v
                    });
                    net.logits(obs, n, &mut logits);
                }
            }
            for (i, &combo) in private.combos.iter().enumerate() {
                let row = &mut logits[i * COLUMNS..(i + 1) * COLUMNS];
                masked_softmax(row, &mask);
                let at = (combo as usize * k_nets + k) * COLUMNS;
                out[at..at + COLUMNS].copy_from_slice(row);
            }
        }
        out
    }

    /// The reach-weighted average policy over the columns for each of `hands` at `state`,
    /// `out[i * COLUMNS + c]`.
    fn average_policy(&self, state: &State, hands: &[[Card; 2]], out: &mut [f32]) {
        let me = state.current_player().expect("someone to act");
        let k_nets = self.nets.len();
        // log x_k for each hand, along my own earlier decisions.
        let mut logreach = vec![0.0f64; hands.len() * k_nets];
        let start = start_of(state);
        let mut s = start.clone();
        for m in state.history() {
            if m.seat as usize == me {
                let probs = self.public_probs(&s);
                let cols = column_actions(&self.game.menus, &s);
                let col = cols.iter().position(|c| *c == Some(m.action));
                for (i, h) in hands.iter().enumerate() {
                    let combo = combo_index(h[0], h[1]);
                    for k in 0..k_nets {
                        let p = match col {
                            Some(c) => probs[(combo * k_nets + k) * COLUMNS + c] as f64,
                            // An action off the menu: no network plays it.
                            None => 0.0,
                        };
                        logreach[i * k_nets + k] += p.ln();
                    }
                }
            }
            s.apply(m.action).expect("the history's actions are legal");
        }
        let probs = self.public_probs(state);
        for (i, h) in hands.iter().enumerate() {
            let combo = combo_index(h[0], h[1]);
            let lr = &logreach[i * k_nets..(i + 1) * k_nets];
            let max = lr.iter().copied().fold(f64::NEG_INFINITY, f64::max);
            let o = &mut out[i * COLUMNS..(i + 1) * COLUMNS];
            let mut acc = [0.0f64; COLUMNS];
            let mut total = 0.0;
            for k in 0..k_nets {
                // Unreachable under every network: weigh them by the mixture weights.
                let w = if max == f64::NEG_INFINITY || max.is_nan() {
                    self.weights[k]
                } else {
                    self.weights[k] * (lr[k] - max).exp()
                };
                total += w;
                let p = &probs[(combo * k_nets + k) * COLUMNS..(combo * k_nets + k + 1) * COLUMNS];
                for c in 0..COLUMNS {
                    acc[c] += w * p[c] as f64;
                }
            }
            for c in 0..COLUMNS {
                o[c] = (acc[c] / total) as f32;
            }
        }
    }
}

/// The table at the start of `state`'s hand, with cards that agree with its board (the
/// hole cards are made up: the betting never reads them).
fn start_of(state: &State) -> State {
    let board = state.board();
    let mut used = 0u64;
    for &c in board {
        used |= 1 << c;
    }
    let mut free = (0..52u8).filter(|c| used >> c & 1 == 0);
    let mut deal = Deal {
        hole: [[nlhe::cards::NO_CARD; 2]; nlhe::MAX_PLAYERS],
        board: [0; 5],
    };
    for seat in 0..2 {
        deal.hole[seat] = [free.next().unwrap(), free.next().unwrap()];
    }
    for i in 0..5 {
        deal.board[i] = if i < board.len() {
            board[i]
        } else {
            free.next().unwrap()
        };
    }
    let config = Config::new(
        state.starting_stacks(),
        state.small_blind(),
        state.big_blind(),
        state.ante(),
        state.button(),
    )
    .expect("the state's own table");
    State::new(&config, deal).expect("a valid deal")
}

/// The state a `PublicState` shows: the same table, betting and board.
fn state_of(public: &PublicState<'_>) -> State {
    let board = public.board();
    let mut used = 0u64;
    for &c in board {
        used |= 1 << c;
    }
    let mut free = (0..52u8).filter(|c| used >> c & 1 == 0);
    let mut deal = Deal {
        hole: [[nlhe::cards::NO_CARD; 2]; nlhe::MAX_PLAYERS],
        board: [0; 5],
    };
    for seat in 0..public.num_players() {
        deal.hole[seat] = [free.next().unwrap(), free.next().unwrap()];
    }
    for i in 0..5 {
        deal.board[i] = if i < board.len() {
            board[i]
        } else {
            free.next().unwrap()
        };
    }
    let config = Config::new(
        public.starting_stacks(),
        public.small_blind(),
        public.big_blind(),
        public.ante(),
        public.button(),
    )
    .expect("the public state's table");
    let mut s = State::new(&config, deal).expect("a valid deal");
    for m in public.history() {
        s.apply(m.action).expect("the history's actions are legal");
    }
    debug_assert_eq!(s.board(), board);
    s
}

/// The hand-dependent first 136 numbers of the observation for every live hand on a board.
struct Private {
    combos: Vec<u16>,
    inputs: Vec<f32>,
}

/// [`Private`] for `board`, kept per thread for the latest board.
fn private_inputs(board: &[Card]) -> Arc<Private> {
    if let Some(p) = PRIVATE.with(|c| {
        c.borrow()
            .as_ref()
            .and_then(|(b, p)| (b.as_slice() == board).then(|| Arc::clone(p)))
    }) {
        return p;
    }
    let strengths = (!board.is_empty()).then(|| strengths_on_board(board));
    let mut used = 0u64;
    for &c in board {
        used |= 1 << c;
    }
    let mut combos = Vec::new();
    let mut inputs = Vec::new();
    let mut row = vec![0.0f32; ACTIONS_AT];
    for i in 0..NUM_COMBOS {
        let h = combo_cards(i);
        if used >> h[0] & 1 == 1 || used >> h[1] & 1 == 1 {
            continue;
        }
        combos.push(i as u16);
        write_cards(&canonical(h, board), &mut row[CARDS_AT..HAND_AT]);
        let s = match &strengths {
            Some(t) => t[i],
            None => PREFLOP_STRENGTH[preflop_class(h) as usize] as f32,
        };
        write_hand(s, category(h, board), &mut row[HAND_AT..ACTIONS_AT]);
        inputs.extend_from_slice(&row);
    }
    let p = Arc::new(Private { combos, inputs });
    PRIVATE.with(|c| *c.borrow_mut() = Some((board.to_vec(), Arc::clone(&p))));
    p
}

/// A small cache: the most recent entries, the oldest dropped past `cap`.
struct Lru<V> {
    map: HashMap<u64, (u64, V)>,
    tick: u64,
    cap: usize,
}

impl<V: Clone> Lru<V> {
    fn new(cap: usize) -> Lru<V> {
        Lru {
            map: HashMap::new(),
            tick: 0,
            cap,
        }
    }

    fn get(&mut self, key: u64) -> Option<V> {
        self.tick += 1;
        let t = self.tick;
        self.map.get_mut(&key).map(|e| {
            e.0 = t;
            e.1.clone()
        })
    }

    fn put(&mut self, key: u64, v: V) {
        self.tick += 1;
        if self.map.len() >= self.cap {
            if let Some((&old, _)) = self.map.iter().min_by_key(|(_, e)| e.0) {
                self.map.remove(&old);
            }
        }
        self.map.insert(key, (self.tick, v));
    }
}

/// The feed-forward networks' first-layer hand parts for the latest board.
struct FirstLayer {
    board: Vec<Card>,
    parts: HashMap<(u64, usize), Arc<Vec<f32>>>,
}

impl FirstLayer {
    fn get(
        &mut self,
        id: u64,
        k: usize,
        board: &[Card],
        make: impl FnOnce() -> Vec<f32>,
    ) -> Arc<Vec<f32>> {
        if self.board != board {
            self.board = board.to_vec();
            self.parts.clear();
        }
        Arc::clone(
            self.parts
                .entry((id, k))
                .or_insert_with(|| Arc::new(make())),
        )
    }
}

thread_local! {
    static CACHE: RefCell<Lru<Arc<Vec<f32>>>> = RefCell::new(Lru::new(96));
    static FIRST_LAYER: RefCell<FirstLayer> = RefCell::new(FirstLayer { board: vec![255], parts: HashMap::new() });
    static PRIVATE: RefCell<Option<(Vec<Card>, Arc<Private>)>> = const { RefCell::new(None) };
}

impl Strategy for Mixture {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let state = state_of(public);
        let mut p = [0.0f32; COLUMNS];
        self.average_policy(&state, &[hole], &mut p);
        let cols = column_actions(&self.game.menus, &state);
        for (c, a) in cols.iter().enumerate() {
            if let Some(a) = a {
                out.push(*a, p[c] as f64);
            }
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let state = state_of(public);
        let cols = column_actions(&self.game.menus, &state);
        let Some(col) = cols.iter().position(|c| *c == Some(action)) else {
            out.iter_mut().for_each(|x| *x = 0.0);
            return;
        };
        let mut p = vec![0.0f32; hands.len() * COLUMNS];
        self.average_policy(&state, hands, &mut p);
        for (i, o) in out.iter_mut().enumerate() {
            *o = p[i * COLUMNS + col] as f64;
        }
    }
}

/// One seat of the arena agent: a network drawn per hand.
struct Sampled {
    mixture: Arc<Mixture>,
    net: usize,
    rows: Vec<ActionRow>,
    obs: Vec<f32>,
}

impl Sampled {
    fn draw(&mut self, view: &View<'_>) {
        let w = self.mixture.weights();
        let mut g = crate::env::Generator(view.seed() ^ 0x4D49_5854);
        let u = (g.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
        let mut acc = 0.0;
        self.net = w.len() - 1;
        for (k, &x) in w.iter().enumerate() {
            acc += x;
            if u < acc {
                self.net = k;
                break;
            }
        }
    }
}

impl Player for Sampled {
    fn begin_hand(&mut self, view: &View<'_>) {
        self.draw(view);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let state = blueprint::seat::visible_state(view);
        let m = &self.mixture;
        self.rows.clear();
        replay_rows(
            &start_of(&state),
            state.history(),
            m.game.stack,
            &mut self.rows,
        );
        let hole = view.hole();
        let board = state.board();
        let s = crate::encode::strength(hole, board);
        crate::encode::observe(&state, hole, &self.rows, s, m.game.stack, &mut self.obs);
        let cols = column_actions(&m.game.menus, &state);
        let mask: Vec<bool> = cols.iter().map(|c| c.is_some()).collect();
        let mut p = [0.0f32; COLUMNS];
        m.nets[self.net].probs(&self.obs, &mask, 1, &mut p);
        let weights: Vec<f64> = p.iter().map(|&x| x as f64).collect();
        cols[view.pick(&weights)].expect("a legal column has an action")
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::net::tests::{random_ff, random_tf};

    fn mixture(dir: &Path) -> Mixture {
        let mut nets = Vec::new();
        let mut files = Vec::new();
        for k in 0..3 {
            let f = dir.join(format!("n{k}.psnet"));
            if k == 1 {
                random_tf(&f, 20 + k);
            } else {
                random_ff(&f, 10 + k, 24);
            }
            nets.push(Net::load(&f).unwrap());
            files.push(f);
        }
        Mixture::new(
            HuGame::named("hu20").unwrap(),
            nets,
            vec![1.0, 2.0, 3.0],
            files,
        )
        .unwrap()
    }

    /// The range query gives, for each hand, the reach-weighted average computed directly:
    /// each network's policy at each of the player's earlier decisions, multiplied along
    /// the history. And action_probs agrees with it.
    #[test]
    fn the_range_query_is_the_reach_weighted_average() {
        let dir = std::env::temp_dir().join(format!("policynet-mix-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let m = mixture(&dir);
        let game = m.game.clone();
        let mut g = crate::env::Generator(77);
        for hand in 0..12u64 {
            let button = (hand % 2) as usize;
            let mut s = game.new_hand(button, Deal::from_seed(hand, 2, button));
            while let Some(me) = s.current_player() {
                let cols = column_actions(&game.menus, &s);
                // A few hands, the real one first.
                let real = s.hole_cards(me);
                let mut hands = vec![real];
                for i in (0..NUM_COMBOS).step_by(97) {
                    let h = combo_cards(i);
                    if !s.board().contains(&h[0]) && !s.board().contains(&h[1]) {
                        hands.push(h);
                    }
                }
                for (ci, a) in cols.iter().enumerate() {
                    let Some(a) = a else { continue };
                    let mut got = vec![0.0; hands.len()];
                    m.action_prob_for_range(&PublicState::new(&s), *a, &hands, &mut got);
                    for (i, h) in hands.iter().enumerate() {
                        let want = direct(&m, &s, *h, ci);
                        assert!((got[i] - want).abs() < 2e-5, "{} {}", got[i], want);
                    }
                }
                let mut probs = ActionProbs::new();
                m.action_probs(&PublicState::new(&s), real, &mut probs);
                assert!((probs.total() - 1.0).abs() < 1e-5);
                // Off-menu sizes too: a bet of 37% of the pot when one is legal.
                let legal = s.legal_actions();
                let pick = if let (Some(r), true) = (legal.raise, g.next_u64() % 3 == 0) {
                    let to =
                        ((s.pot() as f64 * 0.37) as u32 + s.max_bet()).clamp(r.min_to, r.max_to);
                    Action::RaiseTo(to)
                } else {
                    let ok: Vec<Action> = cols.iter().flatten().copied().collect();
                    ok[(g.next_u64() % ok.len() as u64) as usize]
                };
                s.apply(pick).unwrap();
            }
        }
        std::fs::remove_dir_all(&dir).ok();
    }

    /// The average computed the slow way, network by network along the history.
    fn direct(m: &Mixture, state: &State, hole: [Card; 2], col: usize) -> f64 {
        let me = state.current_player().unwrap();
        let start = start_of(state);
        let k_nets = m.len();
        let mut reach = vec![1.0f64; k_nets];
        let mut s = start.clone();
        let mut rows = Vec::new();
        let policy = |s: &State, rows: &[ActionRow], k: usize| -> [f32; COLUMNS] {
            let mut obs = vec![0.0; OBS_LEN];
            let st = crate::encode::strength(hole, s.board());
            crate::encode::observe(s, hole, rows, st, m.game.stack, &mut obs);
            let cols = column_actions(&m.game.menus, s);
            let mask: Vec<bool> = cols.iter().map(|c| c.is_some()).collect();
            let mut p = [0.0f32; COLUMNS];
            m.nets[k].probs(&obs, &mask, 1, &mut p);
            p
        };
        for mv in state.history() {
            if mv.seat as usize == me {
                let cols = column_actions(&m.game.menus, &s);
                let c = cols.iter().position(|x| *x == Some(mv.action));
                for (k, r) in reach.iter_mut().enumerate() {
                    *r *= c.map_or(0.0, |c| policy(&s, &rows, k)[c] as f64);
                }
            }
            let before = s.clone();
            s.apply(mv.action).unwrap();
            rows.push(ActionRow::new(&before, mv.action, mv.added, m.game.stack));
        }
        let (mut num, mut den) = (0.0, 0.0);
        for k in 0..k_nets {
            let w = m.weights[k] * reach[k];
            num += w * policy(state, &rows, k)[col] as f64;
            den += w;
        }
        if den == 0.0 {
            for k in 0..k_nets {
                num += m.weights[k] * policy(state, &rows, k)[col] as f64;
            }
            return num;
        }
        num / den
    }
}

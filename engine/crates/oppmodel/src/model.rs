//! One player's model: the class nodes (dense L0 to L4, L5 in a hash table), the change
//! detector, the image, the showdowns kept for the notes; and what search reads from it at
//! decision time (plan, section 1.5).
//!
//! **The tree.** Each class node `l` holds `y_l`, the typical θ of the situations under it,
//! with `y_l = y_parent + x_l` and `x_l ~ N(0, τ_l² I)` (L0's parent is the population's
//! numbers). A decision of class c is played with `θ_c = y_leaf + Σ ι_j image_j`. The
//! hands' evidence on a node's subtree is kept as Gaussian information `(J_l, h_l)`, and the
//! posterior is exact on this tree for those Gaussian terms (it is Gaussian belief
//! propagation on a tree): given the parent, `E[y_l | y_parent, data] = A_l y_parent + b_l`
//! with `A_l = (I + τ_l² J_l)^-1` and `b_l = τ_l² A_l h_l`, so a decision reads its class's
//! posterior mean top-down, one 6 by 6 product a level. A node stores `A_l` and `b_l`
//! (nothing else is needed: `J_l` and `h_l` follow from them), and passes up to its parent
//! the information `τ_l^-2 (I - A_l)` and `τ_l^-2 b_l`. An earlier version kept each node's
//! own mean and precision independently, which let every node on a path take the full
//! information of each hand, so a hand counted once a level: on the recovery test (8 seeds
//! of 3,000 hands) its error was 1.8 times this tree's (0.25 against 0.14, RMS over the six
//! numbers; `docs/research/runs/phase10/f2/README.md`).

use crate::changes::Detector;
use crate::class::{dense_parent, ClassPath, Format, DENSE_LEVELS, FEATURES, L5_PER_L4, LEVELS};
use crate::config::ModelConfig;
use crate::linalg::{mul, pack, solve6, sym_affine, sym_index, unpack, Mat6, SYM};
use crate::obs::ActionKind;
use crate::tilt::{floored_row, tilt};

/// A class node, any level: `b` and the upper triangle of the symmetric `A` (see the module
/// notes), the effective count `n_eff`, decisions and showdowns seen, the hand it was last
/// brought up to date. f32, two cache lines. A node no decision has reached has `A = I` and
/// `b = 0`: it reads as its parent.
#[repr(C, align(64))]
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Node {
    pub b: [f32; FEATURES],
    pub n_eff: f32,
    pub last_hand: u32,
    pub decisions: u32,
    pub showdowns: u32,
    pub a: [f32; SYM],
    pub spare: f32,
}

const _: () = assert!(std::mem::size_of::<Node>() == 128);

const IDENTITY: [f32; SYM] = {
    let mut a = [0.0f32; SYM];
    let mut i = 0;
    while i < FEATURES {
        a[sym_index(i, i)] = 1.0;
        i += 1;
    }
    a
};

impl Node {
    /// A node no decision has reached.
    pub fn empty(hand: u32) -> Node {
        Node {
            b: [0.0; FEATURES],
            n_eff: 0.0,
            last_hand: hand,
            decisions: 0,
            showdowns: 0,
            a: IDENTITY,
            spare: 0.0,
        }
    }

    /// `A y_parent + b`: the node's posterior mean given its parent's.
    #[inline(always)]
    pub fn apply(&self, parent: &[f32; FEATURES]) -> [f32; FEATURES] {
        if self.decisions == 0 {
            *parent
        } else {
            sym_affine(&self.a, parent, &self.b)
        }
    }

    /// Forgets: the information `(J, h)` is multiplied by `g` (in `(0, 1]`), so the node
    /// moves back toward its parent. `A' = N^-1 A` and `b' = g N^-1 b` with
    /// `N = (1 - g) A + g I`. `n_eff` decays by the same factor.
    pub fn decay(&mut self, g: f64) {
        if !(g < 1.0) || self.decisions == 0 {
            return;
        }
        let g = g.max(1e-6);
        let a = unpack(&self.a);
        let mut n = [[0.0; FEATURES]; FEATURES];
        let mut r = [[0.0; FEATURES + 1]; FEATURES];
        for i in 0..FEATURES {
            for j in 0..FEATURES {
                n[i][j] = (1.0 - g) * a[i][j] + if i == j { g } else { 0.0 };
                r[i][j] = a[i][j];
            }
            r[i][FEATURES] = self.b[i] as f64;
        }
        if !solve6(&n, &mut r) {
            return;
        }
        let new_a: Mat6 = std::array::from_fn(|i| std::array::from_fn(|j| r[i][j]));
        self.a = pack(&new_a);
        for i in 0..FEATURES {
            self.b[i] = (g * r[i][FEATURES]) as f32;
        }
        self.n_eff = (self.n_eff as f64 * g) as f32;
    }

    /// Adds Gaussian evidence on the node's `y` (information `dj`, natural mean `dh`, so
    /// `(J, h) += (dj, dh)`), with `tau2` the node's prior variance. Returns what changes
    /// in the message to its parent, to be absorbed there the same way.
    /// `A' = M^-1 A` and `b' = M^-1 (b + τ² A dh)` with `M = I + τ² A dj`.
    pub fn absorb(&mut self, tau2: f64, dj: &Mat6, dh: &[f64; FEATURES]) -> (Mat6, [f64; FEATURES]) {
        let a = unpack(&self.a);
        let b: [f64; FEATURES] = self.b.map(|x| x as f64);
        let ad = mul(&a, dj);
        let mut m = [[0.0; FEATURES]; FEATURES];
        let mut r = [[0.0; FEATURES + 1]; FEATURES];
        for i in 0..FEATURES {
            let mut adh = 0.0;
            for k in 0..FEATURES {
                adh += a[i][k] * dh[k];
            }
            for j in 0..FEATURES {
                m[i][j] = tau2 * ad[i][j] + if i == j { 1.0 } else { 0.0 };
                r[i][j] = a[i][j];
            }
            r[i][FEATURES] = b[i] + tau2 * adh;
        }
        if !solve6(&m, &mut r) {
            return ([[0.0; FEATURES]; FEATURES], [0.0; FEATURES]);
        }
        let new_a: Mat6 = std::array::from_fn(|i| std::array::from_fn(|j| r[i][j]));
        self.a = pack(&new_a);
        for i in 0..FEATURES {
            self.b[i] = r[i][FEATURES] as f32;
        }
        // The message's change, from the stored (rounded) numbers.
        let stored = unpack(&self.a);
        let inv = 1.0 / tau2;
        let msg_j: Mat6 = std::array::from_fn(|i| std::array::from_fn(|j| inv * (a[i][j] - stored[i][j])));
        let msg_h: [f64; FEATURES] = std::array::from_fn(|i| inv * (self.b[i] as f64 - b[i]));
        (msg_j, msg_h)
    }
}

/// An image coefficient node: its own mean and precision (online Laplace), prior
/// `N(0, tau_image² I)`.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ImageNode {
    pub mean: [f32; FEATURES],
    pub prec: [f32; SYM],
    pub n_eff: f32,
    pub last_hand: u32,
}

impl ImageNode {
    pub fn prior(tau: f64) -> ImageNode {
        let mut prec = [0.0; SYM];
        for i in 0..FEATURES {
            prec[sym_index(i, i)] = (1.0 / (tau * tau)) as f32;
        }
        ImageNode {
            mean: [0.0; FEATURES],
            prec,
            n_eff: 0.0,
            last_hand: 0,
        }
    }

    /// The posterior variance of each number.
    pub fn variances(&self) -> [f64; FEATURES] {
        match crate::linalg::inverse6(&unpack(&self.prec)) {
            Some(inv) => std::array::from_fn(|i| inv[i][i]),
            None => [f64::INFINITY; FEATURES],
        }
    }

    /// Keeps a share `g` of the information beyond the prior's (and, with `pull`, of the
    /// distance from 0: a change).
    pub fn scale(&mut self, g: f64, tau: f64, pull: bool) {
        let p0 = 1.0 / (tau * tau);
        for i in 0..FEATURES {
            for j in i..FEATURES {
                let k = sym_index(i, j);
                let base = if i == j { p0 } else { 0.0 };
                self.prec[k] = (base + g * (self.prec[k] as f64 - base)) as f32;
            }
        }
        if pull {
            self.mean = self.mean.map(|x| (g * x as f64) as f32);
        }
        self.n_eff = (self.n_eff as f64 * g) as f32;
    }
}

/// Counts kept beside each dense node for the notes (not read by decisions). Every count is
/// "effective": it decays with the node.
#[repr(C)]
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Tally {
    pub v: [f32; 16],
}

/// What each [`Tally`] number counts.
pub mod tally {
    /// Decisions facing a bet (fold on offer).
    pub const FACED: usize = 0;
    /// Folds among them.
    pub const FOLDS: usize = 1;
    /// Folds solid play would make with the same hands (expected, over the model's posterior
    /// on the hand).
    pub const FOLDS_SOLID: usize = 2;
    /// Folds the model predicted.
    pub const FOLDS_MODEL: usize = 3;
    /// Decisions with a bet or raise on offer.
    pub const RAISE_OFFERED: usize = 4;
    pub const RAISES: usize = 5;
    pub const RAISES_SOLID: usize = 6;
    pub const RAISES_MODEL: usize = 7;
    /// Bets and raises with the hand shown at a showdown.
    pub const SHOWN_RAISES: usize = 8;
    /// Of those, with a weak hand (the bottom third of their range).
    pub const SHOWN_RAISES_WEAK: usize = 9;
    /// Weak hands solid play's bets would have shown, in the same spots (expected).
    pub const SHOWN_RAISES_WEAK_SOLID: usize = 10;
    /// Shown bets in the bigger half of the sizes on offer.
    pub const SHOWN_BIG: usize = 11;
    /// Of those, with a strong hand (the top third).
    pub const SHOWN_BIG_STRONG: usize = 12;
    /// Shown strong hands (the top sixth) with a bet or raise on offer.
    pub const SHOWN_STRONG: usize = 13;
    /// Of those, bet or raised.
    pub const SHOWN_STRONG_RAISED: usize = 14;
    /// What solid play would have done with them (expected raises).
    pub const SHOWN_STRONG_RAISED_SOLID: usize = 15;
}

/// The L5 nodes met, found by a 32-bit class code through an open-addressing table kept at
/// most half full. Two tables are equal when they hold the same nodes under the same codes.
#[derive(Clone, Debug)]
pub struct L5Table {
    keys: Vec<u32>,
    slots: Vec<u32>,
    pub nodes: Vec<Node>,
    pub codes: Vec<u32>,
}

const EMPTY: u32 = u32::MAX;

impl PartialEq for L5Table {
    fn eq(&self, other: &L5Table) -> bool {
        self.nodes == other.nodes && self.codes == other.codes
    }
}

impl Default for L5Table {
    fn default() -> L5Table {
        L5Table::with_capacity(64)
    }
}

impl L5Table {
    pub fn with_capacity(cap: usize) -> L5Table {
        let cap = cap.next_power_of_two().max(16);
        L5Table {
            keys: vec![EMPTY; cap],
            slots: vec![0; cap],
            nodes: Vec::new(),
            codes: Vec::new(),
        }
    }

    #[inline(always)]
    fn home(&self, code: u32) -> usize {
        let bits = self.keys.len().trailing_zeros();
        (code.wrapping_mul(0x9E37_79B1) >> (32 - bits)) as usize
    }

    #[inline]
    pub fn find(&self, code: u32) -> Option<usize> {
        let mask = self.keys.len() - 1;
        let mut i = self.home(code);
        loop {
            let k = self.keys[i];
            if k == code {
                return Some(self.slots[i] as usize);
            }
            if k == EMPTY {
                return None;
            }
            i = (i + 1) & mask;
        }
    }

    /// The node of `code`, inserted at `prior` if it is new.
    pub fn get_or_insert(&mut self, code: u32, prior: Node) -> usize {
        if let Some(i) = self.find(code) {
            return i;
        }
        if (self.nodes.len() + 1) * 2 > self.keys.len() {
            self.grow();
        }
        let index = self.nodes.len();
        self.nodes.push(prior);
        self.codes.push(code);
        self.place(code, index as u32);
        index
    }

    fn place(&mut self, code: u32, slot: u32) {
        let mask = self.keys.len() - 1;
        let mut i = self.home(code);
        while self.keys[i] != EMPTY {
            i = (i + 1) & mask;
        }
        self.keys[i] = code;
        self.slots[i] = slot;
    }

    fn grow(&mut self) {
        let cap = self.keys.len() * 2;
        self.keys = vec![EMPTY; cap];
        self.slots = vec![0; cap];
        for (i, &code) in self.codes.clone().iter().enumerate() {
            self.place(code, i as u32);
        }
    }

    pub fn len(&self) -> usize {
        self.nodes.len()
    }

    pub fn is_empty(&self) -> bool {
        self.nodes.is_empty()
    }

    /// Makes `self` a copy of `other`, reusing `self`'s buffers.
    pub fn copy_from(&mut self, other: &L5Table) {
        self.keys.clone_from(&other.keys);
        self.slots.clone_from(&other.slots);
        self.nodes.clone_from(&other.nodes);
        self.codes.clone_from(&other.codes);
    }

    /// Bytes in use: the nodes and codes, and the table.
    pub fn bytes(&self) -> usize {
        self.nodes.capacity() * std::mem::size_of::<Node>()
            + self.codes.capacity() * 4
            + self.keys.capacity() * 8
    }
}

/// A showdown kept for the notes: 48 bytes.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Showdown {
    pub hand: u32,
    pub cards: [u8; 2],
    pub board: [u8; 5],
    pub board_len: u8,
    pub line_len: u8,
    /// One byte a decision: street << 6 | facing << 4 | action code (0 fold, 1 check or
    /// call, 2 + size index a bet or raise).
    pub line: [u8; 35],
}

const _: () = assert!(std::mem::size_of::<Showdown>() == 48);

/// What the opponent has seen of us: the last hands with them and running counts, the two
/// image features, and their two coefficient nodes.
#[derive(Clone, Debug, PartialEq)]
pub struct Image {
    /// One byte a hand: bit 0 we bet or raised, bit 1 our hand was shown after a bet, bit 2
    /// it was strong.
    pub ring: Vec<u8>,
    pub head: usize,
    pub hands: u32,
    pub aggressive: u32,
    /// The features before the next hand: [bluffs seen, aggression seen].
    pub iota: [f32; 2],
    pub nodes: [ImageNode; 2],
}

impl Image {
    pub fn new(cfg: &ModelConfig) -> Image {
        Image {
            ring: Vec::with_capacity(cfg.image_hands),
            head: 0,
            hands: 0,
            aggressive: 0,
            iota: [0.0; 2],
            nodes: [ImageNode::prior(cfg.tau_image); 2],
        }
    }

    /// Makes `self` a copy of `other`, reusing `self`'s buffers.
    pub fn copy_from(&mut self, other: &Image) {
        self.ring.clone_from(&other.ring);
        self.head = other.head;
        self.hands = other.hands;
        self.aggressive = other.aggressive;
        self.iota = other.iota;
        self.nodes = other.nodes;
    }

    pub fn push(&mut self, image: crate::obs::ImageObs, cfg: &ModelConfig) {
        let mut b = image.we_aggressive as u8;
        if let Some(strong) = image.we_shown_after_bet {
            b |= 2 | (strong as u8) << 2;
        }
        if self.ring.len() < cfg.image_hands.max(1) {
            self.ring.push(b);
        } else {
            self.ring[self.head] = b;
            self.head = (self.head + 1) % self.ring.len();
        }
        self.hands += 1;
        self.aggressive += image.we_aggressive as u32;
        // Bluffs seen: weak minus strong hands we showed after betting, shrunk to 0.
        let (mut weak, mut strong, mut aggr) = (0.0f32, 0.0f32, 0.0f32);
        for &x in &self.ring {
            aggr += (x & 1) as f32;
            if x & 2 != 0 {
                if x & 4 != 0 {
                    strong += 1.0;
                } else {
                    weak += 1.0;
                }
            }
        }
        self.iota[0] = (weak - strong) / (weak + strong + 2.0);
        // Aggression seen: the recent share against the all-time share with them, once
        // there are enough hands to tell.
        self.iota[1] = if self.hands >= 20 {
            2.0 * (aggr / self.ring.len() as f32 - self.aggressive as f32 / self.hands as f32)
        } else {
            0.0
        };
    }
}

/// One player's model.
#[derive(Clone, Debug, PartialEq)]
pub struct PlayerModel {
    pub format: Format,
    /// Hands observed (the model's clock).
    pub hands: u32,
    /// L0 to L4, indexed by [`ClassPath::dense`].
    pub dense: Vec<Node>,
    /// Counts for the notes, beside `dense`.
    pub tallies: Vec<Tally>,
    pub l5: L5Table,
    pub detector: Detector,
    pub image: Image,
    pub showdowns: Vec<Showdown>,
    pub showdown_head: usize,
    /// The hand of the last declared change (0: none).
    pub change_hand: u32,
    /// L0's prior mean: the population's numbers when the player was first met, or at the
    /// last declared change.
    pub population: [f32; FEATURES],
    /// τ² by level (L0 to L5).
    pub tau2: [f32; LEVELS],
    pub n0: f32,
    /// ln of the per-hand forgetting factor.
    pub ln_rho: f32,
    pub floor: f32,
}

/// What a decision reads for a class: the posterior mean θ̂ (image term included) and the
/// confidence `w` (from the effective counts along the path, each level weighted by its
/// prior variance: `w = Σ τ_l² n_l / (n_l + n0) / Σ τ_l²`, which is `n / (n + n0)` when every
/// level has seen `n`).
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct ClassRead {
    pub theta: [f32; FEATURES],
    pub w: f32,
}

/// What L3's materiality reads at a class ([`PlayerModel::evidence`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Evidence {
    pub mean: [f64; FEATURES],
    pub sd: [f64; FEATURES],
    pub n_eff: f64,
}

/// A class's effective sample counted through the hierarchy (`docs/research/runs/l3/
/// PREREG_FC.md`, Amendment 1): `counts[l]` is the player's decayed decision count at the
/// class's level-`l` node (L0 first; each decision counts at every node of its path, so the
/// counts fall down the path) and `n0` the model's prior strength. `E_0 = N_0` and
/// `E_l = N_l + H(E_{l-1} - N_l)` with `H(x) = x n0 / (x + n0)` for `x > 0`, else 0: the
/// parent's evidence from outside the class reaches the class only through the parent's mean,
/// a prior spread away, so it is worth at most `n0` decisions there (`1/H = 1/x + 1/n0`, the
/// Gaussian rule with `n0` as one decision's variance over τ²). Returns the last level's `E`.
/// With one level it is that level's count; `E` never falls below the class's own count nor
/// rises above `N_0` (for counts that fall down the path), and never falls when a count rises.
pub fn hierarchical_n_eff(counts: &[f64], n0: f64) -> f64 {
    let Some((&first, rest)) = counts.split_first() else {
        return 0.0;
    };
    let mut e = first.max(0.0);
    for &n in rest {
        let n = n.max(0.0);
        let outside = e - n;
        e = n + if outside > 0.0 && n0 > 0.0 { outside * n0 / (outside + n0) } else { 0.0 };
    }
    e
}

/// One decision of the real hand, as a range adjustment needs it: the actions on offer, σ*
/// by bucket (`buckets x actions`) and each bucket's place in the player's range.
#[derive(Clone, Copy, Debug)]
pub struct Spot<'a> {
    pub actions: &'a [ActionKind],
    pub sigma: &'a [f32],
    pub strength: &'a [f32],
}

impl PlayerModel {
    pub fn new(format: Format, cfg: &ModelConfig, population: [f32; FEATURES]) -> PlayerModel {
        let dense = vec![Node::empty(0); format.dense_nodes()];
        PlayerModel {
            format,
            hands: 0,
            tallies: vec![Tally::default(); dense.len()],
            dense,
            l5: L5Table::default(),
            detector: Detector::new(cfg),
            image: Image::new(cfg),
            showdowns: Vec::new(),
            showdown_head: 0,
            change_hand: 0,
            population,
            tau2: cfg.tau.map(|t| (t * t) as f32),
            n0: cfg.n0 as f32,
            ln_rho: cfg.rho().ln() as f32,
            floor: cfg.floor as f32,
        }
    }

    /// A node's `n_eff` as of now (forgotten for the hands since it was last updated).
    #[inline(always)]
    fn n_now(&self, node: &Node) -> f32 {
        let dt = self.hands.saturating_sub(node.last_hand);
        if dt > 0 && node.n_eff > 0.0 {
            node.n_eff * (self.ln_rho * dt as f32).exp()
        } else {
            node.n_eff
        }
    }

    /// L0's posterior mean: the player's numbers over all situations.
    pub fn root_mean(&self) -> [f32; FEATURES] {
        self.dense[0].apply(&self.population)
    }

    /// θ̂ and the confidence `w` for a class: the posterior mean down the path (five array
    /// loads, one hash probe, one 6 by 6 product a level reached) plus the image terms.
    /// Forgetting since a node's last update is not applied here (the next update applies
    /// it); `w` uses the forgotten counts.
    #[inline]
    pub fn read(&self, path: &ClassPath) -> ClassRead {
        let mut theta = self.population;
        let mut num = 0.0f32;
        let mut den = 0.0f32;
        for l in 0..DENSE_LEVELS {
            let node = &self.dense[path.dense[l] as usize];
            theta = node.apply(&theta);
            let n = self.n_now(node);
            num += self.tau2[l] * n / (n + self.n0);
            den += self.tau2[l];
        }
        if let Some(code) = path.l5 {
            den += self.tau2[5];
            if let Some(i) = self.l5.find(code) {
                let node = &self.l5.nodes[i];
                theta = node.apply(&theta);
                let n = self.n_now(node);
                num += self.tau2[5] * n / (n + self.n0);
            }
        }
        for j in 0..2 {
            let iota = self.image.iota[j];
            if iota != 0.0 {
                let mean = &self.image.nodes[j].mean;
                for f in 0..FEATURES {
                    theta[f] += iota * mean[f];
                }
            }
        }
        ClassRead {
            theta,
            w: if den > 0.0 { num / den } else { 0.0 },
        }
    }

    /// The posterior mean and covariance of every dense node's `y` (for the notes and the
    /// checks), forgetting applied on copies as of now. Parents come before children in
    /// the dense array.
    pub fn dense_posteriors(&self) -> Vec<([f64; FEATURES], Mat6)> {
        let mut out: Vec<([f64; FEATURES], Mat6)> = Vec::with_capacity(self.dense.len());
        let pop = self.population.map(|x| x as f64);
        for i in 0..self.dense.len() {
            let (level, _) = crate::class::dense_level(self.format, i);
            let (pm, pc) = match dense_parent(self.format, i) {
                Some(p) => out[p],
                None => (pop, [[0.0; FEATURES]; FEATURES]),
            };
            out.push(self.child_posterior(&self.dense[i], level, &pm, &pc));
        }
        out
    }

    /// The posterior mean and covariance of a class's `y` (the image terms left out), from
    /// the tree down its path; forgetting since each node's last update applied on copies.
    pub fn class_posterior(&self, path: &ClassPath) -> ([f64; FEATURES], Mat6) {
        let mut mean = self.population.map(|x| x as f64);
        let mut cov = [[0.0; FEATURES]; FEATURES];
        for l in 0..DENSE_LEVELS {
            (mean, cov) = self.child_posterior(&self.dense[path.dense[l] as usize], l, &mean, &cov);
        }
        if let Some(code) = path.l5 {
            let empty = Node::empty(self.hands);
            let node = self.l5.find(code).map(|i| &self.l5.nodes[i]).unwrap_or(&empty);
            (mean, cov) = self.child_posterior(node, 5, &mean, &cov);
        }
        (mean, cov)
    }

    /// The evidence at a class, as L3's materiality reads it (`docs/research/runs/l3/DESIGN.md`,
    /// 5.3): the posterior mean and standard deviation of each feature at the class
    /// ([`PlayerModel::class_posterior`], image terms left out), and the effective sample of
    /// the class's L4 node (the class without the board's texture and the size faced) counted
    /// through the hierarchy ([`hierarchical_n_eff`], `PREREG_FC.md` Amendment 1), from each
    /// level's decayed count brought to now. The notes keep each node's own count.
    pub fn evidence(&self, path: &ClassPath) -> Evidence {
        let (mean, cov) = self.class_posterior(path);
        let counts: [f64; DENSE_LEVELS] = std::array::from_fn(|l| self.n_now(&self.dense[path.dense[l] as usize]) as f64);
        Evidence {
            mean,
            sd: std::array::from_fn(|f| cov[f][f].max(0.0).sqrt()),
            n_eff: hierarchical_n_eff(&counts, self.n0 as f64),
        }
    }

    /// The posterior of an L5 node's `y`, given the dense posteriors.
    pub fn l5_posterior(&self, i: usize, dense: &[([f64; FEATURES], Mat6)]) -> ([f64; FEATURES], Mat6) {
        let code = self.l5.codes[i] as usize;
        let parent = self.format.level_start()[4] + code / L5_PER_L4;
        let (pm, pc) = dense[parent];
        self.child_posterior(&self.l5.nodes[i], 5, &pm, &pc)
    }

    /// `m = A m_parent + b`, `C = A C_parent A + τ² A`, for a copy of `node` brought to now.
    pub fn child_posterior(&self, node: &Node, level: usize, pm: &[f64; FEATURES], pc: &Mat6) -> ([f64; FEATURES], Mat6) {
        let tau2 = self.tau2[level] as f64;
        if node.decisions == 0 {
            let mut c = *pc;
            for (i, row) in c.iter_mut().enumerate() {
                row[i] += tau2;
            }
            return (*pm, c);
        }
        let mut n = *node;
        let dt = self.hands.saturating_sub(n.last_hand);
        if dt > 0 {
            n.decay((self.ln_rho as f64 * dt as f64).exp());
        }
        let a = unpack(&n.a);
        let m: [f64; FEATURES] = std::array::from_fn(|i| n.b[i] as f64 + (0..FEATURES).map(|k| a[i][k] * pm[k]).sum::<f64>());
        let mut c = mul(&mul(&a, pc), &a);
        for i in 0..FEATURES {
            for j in 0..FEATURES {
                c[i][j] += tau2 * a[i][j];
            }
        }
        (m, c)
    }

    /// The model's strategy for every bucket at a spot: `out[b * actions + a]` = π_θ̂(a | b)
    /// (the floored σ* tilted by θ̂). The fixed part of the restricted opponent (F5) is
    /// `p` times this.
    pub fn tilt_table(&self, read: &ClassRead, spot: &Spot<'_>, out: &mut [f32]) {
        let na = spot.actions.len();
        let theta = read.theta.map(|x| x as f64);
        let mut sig = [0.0f64; 64];
        let mut pi = [0.0f64; 64];
        for (b, row) in spot.sigma.chunks_exact(na).enumerate() {
            floored_row(row, self.floor as f64, &mut sig[..na]);
            tilt(&sig[..na], spot.actions, spot.strength[b] as f64, &theta, &mut pi[..na]);
            for a in 0..na {
                out[b * na + a] = pi[a] as f32;
            }
        }
    }

    /// The range adjustment for an opponent action in the real hand: each hand's weight is
    /// multiplied by `w π_θ̂(taken | b) + (1 - w) σ*(taken | b)`, its bucket `b` given by
    /// `hand_buckets` (one per entry of `range`). `factors` is scratch, one per bucket.
    pub fn adjust_range(
        &self,
        read: &ClassRead,
        spot: &Spot<'_>,
        taken: usize,
        hand_buckets: &[u16],
        range: &mut [f32],
        factors: &mut Vec<f32>,
    ) {
        let na = spot.actions.len();
        let nb = spot.sigma.len() / na;
        factors.clear();
        factors.resize(nb, 0.0);
        let w = read.w;
        let floor = self.floor;
        let mut logit = [0.0f32; 64];
        // The tilt in f32: logits ln σ̃ + θ̂·φ, then the taken action's share.
        for (b, row) in spot.sigma.chunks_exact(na).enumerate() {
            let sum: f32 = row.iter().map(|&p| p.max(0.0)).sum();
            let s = spot.strength[b];
            let c = s - 0.5;
            let mut max = f32::NEG_INFINITY;
            for a in 0..na {
                let base = if sum > 0.0 { row[a].max(0.0) / sum } else { 1.0 / na as f32 };
                let sig = (1.0 - floor) * base + floor / na as f32;
                let act = spot.actions[a];
                let raise = act.is_raise() as u8 as f32;
                let fold = (act == ActionKind::Fold) as u8 as f32;
                let size = act.size_position() as f32;
                let dot = read.theta[0] * raise + read.theta[1] * fold - read.theta[2] * 2.0 * raise * c
                    - read.theta[3] * 4.0 * raise * c * c
                    + read.theta[4] * size
                    + read.theta[5] * 2.0 * size * c;
                logit[a] = sig.ln() + dot;
                max = max.max(logit[a]);
            }
            let mut total = 0.0f32;
            let mut mine = 0.0f32;
            for a in 0..na {
                let e = (logit[a] - max).exp();
                total += e;
                if a == taken {
                    mine = e;
                }
            }
            let solid = if sum > 0.0 { row[taken].max(0.0) / sum } else { 1.0 / na as f32 };
            factors[b] = w * (mine / total) + (1.0 - w) * solid;
        }
        for (x, &b) in range.iter_mut().zip(hand_buckets) {
            *x *= factors[b as usize];
        }
    }

    /// Bytes this model holds (capacity of every array).
    pub fn bytes(&self) -> usize {
        std::mem::size_of::<PlayerModel>()
            + self.dense.capacity() * std::mem::size_of::<Node>()
            + self.tallies.capacity() * std::mem::size_of::<Tally>()
            + self.l5.bytes()
            + self.detector.bytes()
            + self.image.ring.capacity()
            + self.showdowns.capacity() * std::mem::size_of::<Showdown>()
    }

    /// The model's showdowns, oldest first.
    pub fn showdowns_in_order(&self) -> impl Iterator<Item = &Showdown> {
        let (a, b) = self.showdowns.split_at(self.showdown_head.min(self.showdowns.len()));
        b.iter().chain(a.iter())
    }

    /// Brings a dense node and its counts up to date (forgets for the hands since).
    pub(crate) fn refresh_dense(&mut self, d: usize, now: u32) {
        let node = &mut self.dense[d];
        let dt = now.saturating_sub(node.last_hand);
        if dt > 0 {
            let g = (self.ln_rho as f64 * dt as f64).exp();
            node.decay(g);
            for v in self.tallies[d].v.iter_mut() {
                *v = (*v as f64 * g) as f32;
            }
        }
        node.last_hand = now;
    }

    pub(crate) fn refresh_l5(&mut self, i: usize, now: u32) {
        let ln_rho = self.ln_rho as f64;
        let node = &mut self.l5.nodes[i];
        let dt = now.saturating_sub(node.last_hand);
        if dt > 0 {
            node.decay((ln_rho * dt as f64).exp());
        }
        node.last_hand = now;
    }

    pub(crate) fn refresh_image(&mut self, j: usize, now: u32, tau_image: f64) {
        let ln_rho = self.ln_rho as f64;
        let node = &mut self.image.nodes[j];
        let dt = now.saturating_sub(node.last_hand);
        if dt > 0 {
            node.scale((ln_rho * dt as f64).exp(), tau_image, false);
        }
        node.last_hand = now;
    }

    /// A declared change: every node keeps a share `relax` of its information (after
    /// forgetting up to `now`), so it moves back toward its parent; L0's prior mean becomes
    /// `population`; the image coefficients are pulled toward 0 the same way.
    pub(crate) fn relax_all(&mut self, relax: f64, now: u32, population: [f32; FEATURES], tau_image: f64) {
        let ln_rho = self.ln_rho as f64;
        for (d, node) in self.dense.iter_mut().enumerate() {
            if node.decisions == 0 {
                node.last_hand = now;
                continue;
            }
            let g = relax * (ln_rho * now.saturating_sub(node.last_hand) as f64).exp();
            node.decay(g);
            node.last_hand = now;
            for v in self.tallies[d].v.iter_mut() {
                *v = (*v as f64 * g) as f32;
            }
        }
        for node in self.l5.nodes.iter_mut() {
            let g = relax * (ln_rho * now.saturating_sub(node.last_hand) as f64).exp();
            node.decay(g);
            node.last_hand = now;
        }
        for j in 0..2 {
            self.refresh_image(j, now, tau_image);
            self.image.nodes[j].scale(relax, tau_image, true);
        }
        self.population = population;
        self.change_hand = now;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::linalg::identity_scaled;

    #[test]
    fn the_hash_table_finds_what_it_holds() {
        let mut t = L5Table::default();
        let prior = Node::empty(0);
        let codes: Vec<u32> = (0..5_000u32).map(|i| i.wrapping_mul(2_654_435_761) % 49_152).collect();
        let mut distinct = std::collections::HashMap::new();
        for &c in &codes {
            let i = t.get_or_insert(c, prior);
            let e = distinct.entry(c).or_insert(i);
            assert_eq!(*e, i);
        }
        assert_eq!(t.len(), distinct.len());
        for (&c, &i) in &distinct {
            assert_eq!(t.find(c), Some(i));
            assert_eq!(t.codes[i], c);
        }
        assert!(t.len() * 2 <= t.keys.len(), "at most half full");
        assert_eq!(t.find(60_000), None);
    }

    #[test]
    fn an_empty_model_reads_the_population_with_no_confidence() {
        let cfg = ModelConfig::default();
        let m = PlayerModel::new(Format::HeadsUp, &cfg, [0.5, 0.0, 0.0, 0.0, 0.0, -0.25]);
        let s = crate::class::Situation {
            street: 2,
            facing: crate::class::Facing::Bet,
            pot_type: 1,
            multiway: false,
            position: 0,
            depth: 0,
            texture: 1,
            size: 2,
        };
        let r = m.read(&s.path(Format::HeadsUp));
        assert_eq!(r.theta, [0.5, 0.0, 0.0, 0.0, 0.0, -0.25]);
        assert_eq!(r.w, 0.0);
    }

    /// `hierarchical_n_eff` (`PREREG_FC.md`, Amendment 1): the closed form on a worked path,
    /// and the properties the amendment lists.
    #[test]
    fn the_hierarchical_count_has_the_amendments_properties() {
        let n0 = 20.0;
        let h = |x: f64| if x > 0.0 { x * n0 / (x + n0) } else { 0.0 };
        // A worked path, by hand: E = 600, 100 + H(500), 40 + H(E1 - 40), 20 + H(E2 - 20), 5 + H(E3 - 5).
        let counts = [600.0, 100.0, 40.0, 20.0, 5.0];
        let mut want = counts[0];
        for &n in &counts[1..] {
            want = n + h(want - n);
        }
        let got = hierarchical_n_eff(&counts, n0);
        assert!((got - want).abs() < 1e-12 && (got - 16.0).abs() < 1.0, "{got} {want}");
        // One level: its count; nothing from outside: the class's own count.
        assert_eq!(hierarchical_n_eff(&[7.5], n0), 7.5);
        assert_eq!(hierarchical_n_eff(&[12.0; 5], n0), 12.0);
        assert_eq!(hierarchical_n_eff(&[0.0; 5], n0), 0.0);
        assert_eq!(hierarchical_n_eff(&[], n0), 0.0);
        // No decision below L0: 20, 10, 6.7, 5.0 as N_0 grows, never 10 at L4.
        for (levels, limit) in [(2, 20.0), (3, 10.0), (4, 20.0 / 3.0), (5, 5.0)] {
            let mut c = vec![0.0; levels];
            c[0] = 1e12;
            let e = hierarchical_n_eff(&c, n0);
            assert!((e - limit).abs() < 1e-6 && e <= limit, "{levels} levels: {e}");
        }
        // No decision of its own: 10 exactly when the L3 parent's E is 20.
        assert!((hierarchical_n_eff(&[20.0, 20.0, 20.0, 20.0, 0.0], n0) - 10.0).abs() < 1e-12);
        assert!(hierarchical_n_eff(&[19.9, 19.9, 19.9, 19.9, 0.0], n0) < 10.0);
        assert!(hierarchical_n_eff(&[1e6, 300.0, 80.0, 25.0, 0.0], n0) >= 10.0);
        // Bounds and monotonicity on random falling paths.
        let mut rng = 3u64;
        let mut next = || {
            rng = rng.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            (rng >> 11) as f64 / (1u64 << 53) as f64
        };
        for _ in 0..2_000 {
            let mut c = [0.0f64; 5];
            c[0] = 1_000.0 * next();
            for l in 1..5 {
                c[l] = c[l - 1] * next();
            }
            let e = hierarchical_n_eff(&c, n0);
            assert!(c[4] <= e + 1e-9 && e <= c[0] + 1e-9, "{c:?} {e}");
            for l in 0..5 {
                let mut up = c;
                let room = if l == 0 { 100.0 } else { c[l - 1] - c[l] };
                up[l] += room * next();
                assert!(hierarchical_n_eff(&up, n0) >= e - 1e-9, "{c:?} -> {up:?}");
            }
        }
    }

    /// `PlayerModel::evidence` counts the path's decayed counts through the hierarchy; an L5
    /// node changes nothing in the count, and the notes' nodes keep their own counts.
    #[test]
    fn evidence_counts_the_path_through_the_hierarchy() {
        let cfg = ModelConfig::default();
        let mut m = PlayerModel::new(Format::SixMax, &cfg, [0.0; FEATURES]);
        let s = crate::class::Situation {
            street: 3,
            facing: crate::class::Facing::Bet,
            pot_type: 1,
            multiway: false,
            position: 2,
            depth: 1,
            texture: 3,
            size: 1,
        };
        let path = s.path(Format::SixMax);
        assert!(path.l5.is_some());
        let counts = [400.0f32, 90.0, 35.0, 18.0, 3.0];
        m.hands = 50;
        for (l, &n) in counts.iter().enumerate() {
            let node = &mut m.dense[path.dense[l] as usize];
            node.n_eff = n;
            node.decisions = n as u32;
            node.last_hand = 50;
        }
        let want = hierarchical_n_eff(&counts.map(|x| x as f64), cfg.n0);
        let e = m.evidence(&path);
        assert!((e.n_eff - want).abs() < 1e-4 && e.n_eff > 10.0 && e.n_eff > counts[4] as f64, "{e:?} {want}");
        assert_eq!(m.dense[path.dense[4] as usize].n_eff, 3.0);
        // Forgetting: every count brought to now before the hierarchy, as `n_now` does.
        m.hands = 50 + 700;
        let g = (cfg.rho().ln() * 700.0).exp();
        let decayed = counts.map(|x| x as f64 * g);
        let e = m.evidence(&path);
        assert!((e.n_eff - hierarchical_n_eff(&decayed, cfg.n0)).abs() < 1e-3, "{e:?}");
        // The L5 node's own count is not read.
        let slot = m.l5.get_or_insert(path.l5.unwrap(), Node::empty(750));
        m.l5.nodes[slot].n_eff = 500.0;
        assert!((m.evidence(&path).n_eff - e.n_eff).abs() < 1e-12);
    }

    /// One node, scalar-like: evidence `(j, h)` on each number; the posterior of y given a
    /// parent at 0 is `N(h / (τ^-2 + j), 1 / (τ^-2 + j))`.
    #[test]
    fn absorb_and_decay_match_the_closed_form() {
        let tau2 = 0.25;
        let mut n = Node::empty(0);
        n.decisions = 1;
        let dj = identity_scaled(12.0);
        let dh = [6.0, -3.0, 0.0, 1.2, 0.0, 2.4];
        let (msg_j, msg_h) = n.absorb(tau2, &dj, &dh);
        let parent = [0.0f32; FEATURES];
        let y = n.apply(&parent);
        for i in 0..FEATURES {
            let want = dh[i] / (1.0 / tau2 + 12.0);
            assert!((y[i] as f64 - want).abs() < 1e-6, "{y:?}");
            // The message: J / (1 + τ² J) and h / (1 + τ² J).
            assert!((msg_j[i][i] - 12.0 / (1.0 + tau2 * 12.0)).abs() < 1e-4);
            assert!((msg_h[i] - dh[i] / (1.0 + tau2 * 12.0)).abs() < 1e-5);
        }
        // Absorbing in two halves is the same as at once.
        let mut halves = Node::empty(0);
        halves.decisions = 1;
        let half_j = identity_scaled(6.0);
        let half_h = dh.map(|x| x / 2.0);
        let (j1, h1) = halves.absorb(tau2, &half_j, &half_h);
        let (j2, h2) = halves.absorb(tau2, &half_j, &half_h);
        for i in 0..FEATURES {
            assert!((halves.b[i] - n.b[i]).abs() < 1e-6);
            assert!((j1[i][i] + j2[i][i] - msg_j[i][i]).abs() < 1e-3);
            assert!((h1[i] + h2[i] - msg_h[i]).abs() < 1e-4);
        }
        // Forgetting half the information: (6, h / 2).
        let mut d = n;
        d.decay(0.5);
        for i in 0..FEATURES {
            let want = (dh[i] / 2.0) / (1.0 / tau2 + 6.0);
            assert!((d.b[i] as f64 - want).abs() < 1e-6);
            assert!((d.a[sym_index(i, i)] as f64 - 1.0 / (1.0 + tau2 * 6.0)).abs() < 1e-6);
        }
    }

    /// A path of six nodes, every hand's evidence at the leaf: the leaf's posterior is the
    /// one-level posterior with prior variance Σ τ², whatever the split.
    #[test]
    fn evidence_at_a_leaf_gives_the_one_level_posterior() {
        let taus = [1.0, 0.6, 0.6, 0.45, 0.35, 0.3];
        let mut nodes = [Node::empty(0); 6];
        for n in nodes.iter_mut() {
            n.decisions = 1;
        }
        let mut rng = 1u64;
        let mut total_j = 0.0;
        let mut total_h = [0.0; FEATURES];
        for _ in 0..50 {
            rng = rng.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            let j = 0.5 + (rng >> 40) as f64 / (1u64 << 24) as f64;
            let h: [f64; FEATURES] = std::array::from_fn(|f| j * (0.3 * f as f64 - 0.7));
            total_j += j;
            for f in 0..FEATURES {
                total_h[f] += h[f];
            }
            let (mut dj, mut dh) = (identity_scaled(j), h);
            for l in (0..6).rev() {
                let (mj, mh) = nodes[l].absorb(taus[l] * taus[l], &dj, &dh);
                dj = mj;
                dh = mh;
            }
        }
        let mut y = [0.0f32; FEATURES];
        for n in &nodes {
            y = n.apply(&y);
        }
        let prior: f64 = taus.iter().map(|t| t * t).sum();
        for f in 0..FEATURES {
            let want = total_h[f] / (1.0 / prior + total_j);
            assert!((y[f] as f64 - want).abs() < 1e-4, "feature {f}: {} vs {want}", y[f]);
        }
    }
}

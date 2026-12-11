//! L3 (ROADMAP 5.8): X, Mark 4 adapting to its opponents (`docs/research/runs/l3/DESIGN.md`).
//!
//! X wraps a [`Search6`] (S) and an opponent book ([`oppmodel::Book`]). It plays as S before the
//! flop, in rounds of three or more players, and against an opponent the book has no profile
//! of (5.1): those decisions go to S unchanged. In a searched pot of two after the flop against
//! an opponent j with a profile, it runs its own round, S's machinery with three changes:
//!
//! - **Ranges** (5.2): every range is replayed from the hand's start as S replays it, except
//!   that our own actions in X's rounds are read by what X played (the behavioural mixture
//!   below), and j's range for X's own solve is the model's: each of j's actions multiplies a
//!   hand's weight by `w π_θ̂(a | b(h)) + (1 - w) ℓ(a | h)`, π_θ̂ the model's tilt of the floored
//!   σ* ([`Observer6::tilted_probs`]) and ℓ S's reading (the blueprint, or S's solve in a searched
//!   multiway round). With `w = 0` that is
//!   S's reading exactly.
//! - **Two solves a commit** (5.3, 5.4): the reference solve (S's inputs for j, our actual
//!   range: "S from here", S's own solve when nothing earlier in the hand was mixed), and,
//!   where some node of j's in the round's tree is material, X's solve: the model's range for
//!   j, j held at those nodes to the model's rows with probability `p = p_max w m`
//!   ([`Extras::restrict`]). Both solves give the value of a best response holding S's belief
//!   about j's range ([`Extras::best_response_for`], free at the restricted nodes), and their
//!   difference D in big blinds a hand sets λ from the budget.
//! - **The behavioural mixture** (5.4): at our decision holding h, `q(h) P_X + (1 - q(h)) P_S`,
//!   `q(h) = λ Π P_X(a_k | h) / (λ Π P_X + (1 - λ) Π P_S)` over our earlier decisions in the
//!   commit: "X's solve for the whole commit with probability λ, else the reference's", the
//!   choice independent of our cards. An action off the tree starts a new commit, our earlier
//!   decisions frozen to the mixture's rows in both solves.
//!
//! Decisions are pure (3): they read a [`View`] of the book (each seat's model snapshot and
//! budget) made when the book or the players' ids last changed, under a process-wide
//! generation that keys every cache. The ids are by seat ([`Adapt::set_ids`], a host that
//! plays one hand at a time and knows who sits where) or by place ([`Adapt::set_places`], an
//! arena or LBR6 host whose lineup rotates: each query finds the rotation from X's own seat,
//! so hands at different rotations can be asked at once from several threads). The hand's charges `λ max(D, 0)` and the gifts (5.4, from the
//! reference solves' gift tables) are worked out from the finished hand and committed in
//! [`Adapt::observe_hand`], with the model's update ([`Observer6`]).
//!
//! `safety=kappa` (trade-off T3, 5.4; built and off, Kevin's K4): one solve a commit instead of
//! two. D is predicted, `κ[street] × max(p × |θ̂|)` over j's material nodes, λ is the measured
//! form's share of D the budget covers, and the one solve holds j at each node with `λ p`: S's own
//! solve at λ = 0, X's at λ = 1. The solve's unrestricted best response is logged to check κ, and
//! its gift table is the commit's. κ by street comes from a calibration on measured commits
//! (`tools/l3_kappa.py`); without one the option is refused.
//!
//! Rounds of three or more players are S's, with S's multiway search where S has it: X's
//! ranges read such a round by S's solve there as S does, j's actions by the model over that
//! reading (5.2). Version 1 doesn't build `gifts=support` (5.5): refused by name.
//!
//! Rule 4: a book exists only in our own environments ([`oppmodel::Environment`]); X is only
//! built from one.

use std::collections::HashMap;
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex, RwLock};
use std::time::{Duration, Instant};

use abstract_game::Bucketer;
use blueprint::{Buckets, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State, Street};
use oppmodel::notes::normal_cdf;
use oppmodel::tilt::strength_from_weights;
use oppmodel::{
    situation_of, Book, CountModel, Environment, Evidence, Format, HandObs, Ledger, Note,
    NoteConfig, Observer6, PlayerModel, Scratch, FEATURES,
};
use serde::{Deserialize, Serialize};

use crate::agent::{extras_for, plan_probs, row_probs, Bounded, Plan, CACHE_ENTRIES};
use crate::cards::{blocked, card_mask, combo_cards, combo_index, NUM_COMBOS};
use crate::real::{board_at, config, rebuild, street_start};
use crate::six::{previous, searched_round, table_key, MultiRound, Search6};
use crate::solve::{
    live_combos, prune_of, solve_street_with, Extras, Inputs, SolveError, StreetSolve,
};
use crate::street::{find_action, player_of, pot_seats, Extra, Kind, StreetTree};
use crate::table::{ActionModel, Subgame, TableRanges};

/// How the round's extra exploitability is bounded (5.4, 5.5).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Safety {
    /// Two solves and two best-response passes a commit, λ from the budget.
    Measured,
    /// Phase 10's single solve with a calibrated κ (trade-off T3): one solve a commit, j held
    /// with `λ p`, λ from the predicted D. Built and off (K4).
    Kappa,
    /// λ = 1 always: for tests only, refused in judged runs.
    Off,
}

/// How a gift is measured (5.4).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum GiftRule {
    /// The posterior-weighted regret of the action taken under the reference solve.
    Posterior,
    /// Only actions outside the reference's support (the fallback): not built.
    Support,
}

/// Which range of j X's own solve uses (5.2).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum RangeRule {
    /// The model's.
    Model,
    /// S's reading (for the bit-for-bit properties, 5.7).
    Sigma,
}

/// L3's constants (5.5), as `l3.json` gives them; the defaults are the proposed starting
/// values.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields, default)]
pub struct L3Config {
    /// The most j is held to the model at full confidence.
    pub p_max: f64,
    /// The materiality's ramps (5.3): the sign's posterior probability, the size of the mean.
    pub sign_ramp: [f64; 2],
    pub size_ramp: [f64; 2],
    /// The effective sample a class needs to be material.
    pub n_eff_min: f64,
    /// The allowance a searched pot of two, in big blinds.
    pub eps0_bb: f64,
    /// The funding rule: 1 funds the budget from the gifts, 0 from the allowance alone.
    pub gamma: f64,
    /// The floor on the reference's strategy for j in the gifts' posterior.
    pub gift_floor: f64,
    pub gifts: GiftRule,
    /// A new opponent's budget, in big blinds.
    pub b_start_bb: f64,
    pub safety: Safety,
    pub ranges: RangeRule,
    /// `safety=kappa`'s κ by street (flop, turn, river): the extra exploitability in big blinds
    /// a hand per unit of `p × |θ̂|`, from a calibration on measured commits. Unused otherwise.
    pub kappa: [f64; 3],
}

impl Default for L3Config {
    fn default() -> L3Config {
        L3Config {
            p_max: 0.8,
            sign_ramp: [0.80, 0.95],
            size_ramp: [0.25, 0.50],
            n_eff_min: 10.0,
            eps0_bb: 0.05,
            gamma: 1.0,
            gift_floor: 0.02,
            gifts: GiftRule::Posterior,
            b_start_bb: 0.0,
            safety: Safety::Measured,
            ranges: RangeRule::Model,
            kappa: [0.0; 3],
        }
    }
}

fn ramp(x: f64, [a, b]: [f64; 2]) -> f64 {
    ((x - a) / (b - a)).clamp(0.0, 1.0)
}

impl L3Config {
    /// Refuses values out of range and the options version 1 doesn't build.
    pub fn check(&self) -> Result<(), String> {
        let unit = |x: f64| (0.0..=1.0).contains(&x);
        if !unit(self.p_max) || !unit(self.gift_floor) || self.gift_floor >= 1.0 {
            return Err("p_max and gift_floor are in [0, 1) (p_max up to 1)".into());
        }
        for r in [self.sign_ramp, self.size_ramp] {
            if !(r[0] < r[1]) || !r[0].is_finite() || !r[1].is_finite() {
                return Err(format!("a ramp needs its start below its end: {r:?}"));
            }
        }
        if !(self.n_eff_min >= 0.0) || !(self.eps0_bb >= 0.0) || !self.b_start_bb.is_finite() {
            return Err("n_eff_min and eps0_bb are at least 0, b_start_bb finite".into());
        }
        if self.gamma != 0.0 && self.gamma != 1.0 {
            return Err(format!("gamma is 0 or 1 (5.4), not {}", self.gamma));
        }
        if !self.kappa.iter().all(|k| k.is_finite() && *k >= 0.0) {
            return Err(format!("kappa is finite and at least 0 by street: {:?}", self.kappa));
        }
        if self.safety == Safety::Kappa && !self.kappa.iter().all(|&k| k > 0.0) {
            return Err(format!(
                "safety=kappa needs kappa by street (flop, turn, river) from a calibration \
                 (tools/l3_kappa.py), each above 0: {:?}",
                self.kappa
            ));
        }
        if self.gifts == GiftRule::Support {
            return Err("gifts=support (the fallback, 5.4) is not built in version 1".into());
        }
        Ok(())
    }

    /// The γ of the shadow ledger: the other funding rule.
    pub fn shadow_gamma(&self) -> f64 {
        1.0 - self.gamma
    }

    /// The materiality m at a class (5.3): the largest over the features of
    /// `ramp(P(sign)) ramp(|mean|)`, 0 below the effective sample.
    pub fn materiality(&self, e: &Evidence) -> f64 {
        if !(e.n_eff >= self.n_eff_min) {
            return 0.0;
        }
        (0..FEATURES)
            .map(|f| {
                let mu = e.mean[f].abs();
                let sign = if e.sd[f] > 0.0 {
                    normal_cdf(mu / e.sd[f])
                } else if mu > 0.0 {
                    1.0
                } else {
                    0.5
                };
                ramp(sign, self.sign_ramp) * ramp(mu, self.size_ramp)
            })
            .fold(0.0, f64::max)
    }

    /// `B = B_start + ε0 n + γ G - R` (5.4).
    pub fn budget(&self, l: &Ledger) -> f64 {
        self.b_start_bb + self.eps0_bb * l.searched_pots as f64 + self.gamma * l.gifts_bb - l.risk_bb
    }

    /// The shadow ledger's budget: the other γ, its own risk.
    pub fn shadow_budget(&self, l: &Ledger) -> f64 {
        self.b_start_bb + self.eps0_bb * l.searched_pots as f64 + self.shadow_gamma() * l.gifts_bb
            - l.shadow.risk_bb
    }

    /// `safety=kappa`'s predicted D on `street` (flop, turn or river) for a commit whose
    /// largest `p × |θ̂|` over j's material nodes is `p_size`.
    pub fn kappa_d(&self, street: Street, p_size: f64) -> f64 {
        let i = street.index().checked_sub(1).expect("X's rounds are after the flop");
        self.kappa[i] * p_size
    }

    /// λ for a commit with extra exploitability `d_bb` and budget `budget_bb` left: 1 when X
    /// is no more exploitable, else the share of D the budget covers; 1 with `safety=off`.
    pub fn lambda(&self, d_bb: f64, budget_bb: f64) -> f64 {
        if self.safety == Safety::Off {
            return 1.0;
        }
        if d_bb.is_nan() {
            return 0.0;
        }
        if d_bb <= 0.0 {
            1.0
        } else {
            (budget_bb.max(0.0) / d_bb).min(1.0)
        }
    }
}

/// Whether X's solve and its best-response pass fit in `left`, the reference solve having
/// taken `reference` (8): X's solve is the reference's size (j's combos the union of two
/// ranges) and the passes a tree walk each, so a quarter more than the reference's time.
pub fn x_fits(left: Duration, reference: Duration) -> bool {
    left >= reference.mul_f64(1.25)
}

/// The cache generation (3): process-wide, only grows, a new one for every view.
static GENERATION: AtomicU64 = AtomicU64::new(0);

fn next_generation() -> u64 {
    GENERATION.fetch_add(1, Relaxed) + 1
}

/// What a decision reads of an opponent with a profile.
#[derive(Clone)]
struct SeatView {
    model: Arc<PlayerModel>,
    budget_bb: f64,
    shadow_budget_bb: f64,
}

/// The book as decisions read it, as of the last observed hand: each player's profile by
/// seat, or by place with X at `place`.
struct View {
    generation: u64,
    profiles: Vec<Option<SeatView>>,
    place: Option<usize>,
}

impl View {
    /// The profile of the player in seat `s` of a hand X plays from seat `me`.
    fn seat(&self, s: usize, me: usize) -> Option<&SeatView> {
        match self.place {
            None => self.profiles.get(s)?.as_ref(),
            Some(place) => {
                let n = self.profiles.len();
                if s >= n || me >= n {
                    return None;
                }
                // X's place sits in seat `me`: the lineup is rotated by `me - place`.
                let rotation = (me + n - place) % n;
                self.profiles[(s + n - rotation) % n].as_ref()
            }
        }
    }
}

/// Who the players are: by seat for the hands to come, or by place of a rotating lineup
/// with X at `place` (its own entry `None`).
#[derive(Clone, Debug, Default, PartialEq)]
enum Ids {
    #[default]
    None,
    BySeat(Vec<Option<String>>),
    ByPlace {
        place: usize,
        ids: Vec<Option<String>>,
    },
}

impl Ids {
    /// The ids in this order (by seat or by place).
    fn list(&self) -> &[Option<String>] {
        match self {
            Ids::None => &[],
            Ids::BySeat(ids) | Ids::ByPlace { ids, .. } => ids,
        }
    }

    fn place(&self) -> Option<usize> {
        match self {
            Ids::ByPlace { place, .. } => Some(*place),
            _ => None,
        }
    }

    /// The ids by seat of a hand of `n` X plays from seat `me`.
    fn by_seat(&self, me: usize, n: usize) -> Vec<Option<String>> {
        match self {
            Ids::None => Vec::new(),
            Ids::BySeat(ids) => ids.clone(),
            Ids::ByPlace { place, ids } => {
                if ids.len() != n || me >= n {
                    return Vec::new();
                }
                let rotation = (me + n - place) % n;
                (0..n).map(|s| ids[(s + n - rotation) % n].clone()).collect()
            }
        }
    }
}

/// One commit of a round (5.4): the reference solve, X's solve where it ran, and λ.
pub struct Segment {
    /// Our decision it was solved for (an index into the round's actions).
    pub from: usize,
    pub reference: Arc<StreetSolve>,
    /// X's solve: `None` where no node of j's was material, or the clock left no time.
    pub x: Option<Arc<StreetSolve>>,
    /// j's nodes held to the model, the largest p, and the largest `p × |θ̂|` (what κ
    /// multiplies; with D, what calibrates it).
    pub restricted: usize,
    pub p_largest: f64,
    pub p_size: f64,
    /// BR(X) - BR(reference) in big blinds a hand reaching the round's root; with
    /// `safety=kappa`, κ's prediction.
    pub d_bb: f64,
    pub lambda: f64,
    /// λ max(D, 0), provisional until the hand is observed.
    pub charge_bb: f64,
    pub shadow_lambda: f64,
    pub shadow_charge_bb: f64,
    /// X's solve was due and the clock left no room for it (8).
    pub skipped_clock: bool,
    /// `safety=kappa`: `reference` is the commit's one solve (j held with `λ p`), `x` is None.
    pub kappa: bool,
    /// `safety=kappa` with λ > 0: the value in big blinds of j's unrestricted best response to
    /// the solve (S's belief about j's range), logged to check κ.
    pub br_bb: Option<f64>,
}

impl Segment {
    /// Whether the commit plays something other than S's solve: X's solve mixed in with λ > 0,
    /// or (`safety=kappa`) the one solve held j with λ > 0.
    pub fn exploits(&self) -> bool {
        self.lambda > 0.0 && (self.x.is_some() || (self.kappa && self.restricted > 0))
    }
}

/// How X's decision in a round falls.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Outcome {
    Play { node: usize, player: usize },
    /// A bound left the round's reference solve short: the blueprint plays (as S).
    Fallback,
    Unsolved,
}

/// X's round up to a decision: its commits so far (the last in force) and the outcome.
pub struct XRound {
    pub segments: Vec<Arc<Segment>>,
    pub outcome: Outcome,
    /// The round's actions so far, and the indices of ours (then their count).
    pub actions: Vec<Action>,
    pub mine: Vec<usize>,
}

/// The ranges at a round's start, for X in one seat.
struct XRanges {
    /// S's beliefs about the others; ours what X actually played.
    belief: TableRanges,
    /// The same, with each seat with a profile read by the model (5.2).
    model: TableRanges,
}

struct Caches {
    ranges: Bounded<Arc<XRanges>>,
    segments: Bounded<Arc<Segment>>,
    fallbacks: Bounded<bool>,
}

impl Caches {
    fn new() -> Caches {
        Caches {
            ranges: Bounded::new(CACHE_ENTRIES),
            segments: Bounded::new(CACHE_ENTRIES),
            fallbacks: Bounded::new(CACHE_ENTRIES),
        }
    }
}

/// What X did since the last [`Adapt::take_counts`].
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize)]
pub struct AdaptCounts {
    /// Decisions played as S (before the flop, multiway, no profile; S counts them too).
    pub as_s: u64,
    /// Decisions in X's pots of two, and of those: answered with λ > 0, by the blueprint after
    /// a bound, unsolved, out of the solve.
    pub x_decisions: u64,
    pub mixed: u64,
    pub fallback: u64,
    pub unsolved: u64,
    pub pruned: u64,
    /// Commits solved; with a material node of j's; X's solves run.
    pub segments: u64,
    pub restricted_segments: u64,
    pub x_solves: u64,
    /// X's solve skipped for the clock (8), at a round's first commit and at a re-solve.
    pub l3_skipped_clock: u64,
    pub l3_skipped_clock_resolve: u64,
}

/// One round of an observed hand, as the ledger takes it.
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct RoundReport {
    pub street: usize,
    /// j's seat.
    pub seat: usize,
    pub commits: usize,
    pub restricted_commits: usize,
    pub d_bb: Vec<f64>,
    pub lambda: Vec<f64>,
    /// Each commit's largest `p × |θ̂|` (0 where nothing was material): with `d_bb` from
    /// measured commits, κ's calibration (`tools/l3_kappa.py`).
    pub p_size: Vec<f64>,
    /// `safety=kappa`: each commit's logged best-response value (`Segment::br_bb`).
    pub br_bb: Vec<Option<f64>>,
    /// Each commit whose `d_bb` was measured (the measured form's X solve and both passes ran;
    /// false where nothing was restricted, the clock skipped X, or under `safety=kappa`): the
    /// commits κ's calibration reads.
    pub measured: Vec<bool>,
    pub charge_bb: f64,
    pub shadow_charge_bb: f64,
    /// The gifts of j's decisions, in big blinds each.
    pub gifts_bb: Vec<f64>,
    pub gifts_played_bb: f64,
    /// j's decisions whose gift couldn't be read (not in the commit's tree).
    pub gifts_missed: usize,
}

/// One opponent's decisions in one hand, scored before the model learned the hand (FC-M's
/// M1-6, `docs/research/runs/l3/DESIGN.md` 10 and 11; [`Adapt::set_scoring`]): minus the
/// log-likelihood in nats of the actions under the model (`model`), σ* (`sigma`), the B0-like
/// counts (`count`) and the counts with three size bins (`count_sizes`), each predictor having
/// learned every earlier hand of the stream and none of this one, as F2's M1 scores.
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct HandScore {
    pub id: String,
    pub model: f64,
    pub sigma: f64,
    pub count: f64,
    pub count_sizes: f64,
    pub decisions: usize,
}

/// The scores of [`Adapt::set_scoring`]: the count models by id, from the stream's start.
#[derive(Default)]
struct Scorer {
    on: bool,
    counts: HashMap<String, [CountModel; 2]>,
    scores: Vec<HandScore>,
}

/// What [`Adapt::observe_hand`] did.
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct HandReport {
    pub rounds: Vec<RoundReport>,
    /// Opponents whose model learned the hand.
    pub updated: usize,
}

/// X: S with the opponent book (see the module notes).
pub struct Adapt<B: Bucketer + Sync + Send = Arc<Buckets>> {
    /// S's machinery: X's own, never shared with an S variant (3).
    pub s: Search6<B>,
    cfg: L3Config,
    frozen: bool,
    env: Environment,
    book: RwLock<Book>,
    /// Who the players are ([`Adapt::set_ids`], [`Adapt::set_places`]).
    ids: RwLock<Ids>,
    /// A seat id read as another book id (`alias=`, frozen books only).
    aliases: HashMap<String, String>,
    view: RwLock<Arc<View>>,
    caches: Mutex<Caches>,
    counts: Mutex<AdaptCounts>,
    scratch: Mutex<Scratch>,
    /// FC-M's scores ([`Adapt::set_scoring`]).
    scorer: Mutex<Scorer>,
    /// A test's clock with no room for X's solve ([`Adapt::squeeze_clock_for_tests`]).
    squeezed: AtomicBool,
}

/// An FNV digest of ranges, for the cache keys.
fn digest(ranges: &[&[f64]]) -> u64 {
    let mut h = 0xcbf2_9ce4_8422_2325u64;
    for r in ranges {
        for x in r.iter() {
            for b in x.to_bits().to_le_bytes() {
                h = (h ^ b as u64).wrapping_mul(0x0100_0000_01b3);
            }
        }
    }
    h
}

/// The place of each bucket in a range given by its weight on each bucket (F2's strength).
fn strength_of(by_bucket: &[f64]) -> Vec<f32> {
    let mut s = vec![0.0; by_bucket.len()];
    strength_from_weights(by_bucket, &mut s);
    s.into_iter().map(|x| x as f32).collect()
}

/// q(h) for our combo at `pos` in a commit (5.4): `λ Π P_X / (λ Π P_X + (1 - λ) Π P_S)` over
/// our decisions in the commit before `upto` (indices into the round's `actions`); 0 without
/// X's solve.
fn q_at(seg: &Segment, actions: &[Action], mine: &[usize], upto: usize, pos: usize) -> f64 {
    let Some(x) = &seg.x else {
        return 0.0;
    };
    let lambda = seg.lambda;
    if lambda <= 0.0 {
        return 0.0;
    }
    if lambda >= 1.0 {
        return 1.0;
    }
    let (mut px, mut ps) = (lambda, 1.0 - lambda);
    let tree = &seg.reference.tree;
    for &i in mine.iter().filter(|&&i| i >= seg.from && i < upto) {
        let Ok(node) = tree.walk(&actions[..i]) else {
            continue;
        };
        let Kind::Decision { actions: here, .. } = &tree.nodes[node].kind else {
            continue;
        };
        let Some(a) = find_action(&tree.nodes[node].state, here, actions[i]) else {
            continue;
        };
        px *= x.row(node, pos)[a] as f64;
        ps *= seg.reference.row(node, pos)[a] as f64;
    }
    if px + ps > 0.0 {
        px / (px + ps)
    } else {
        lambda
    }
}

/// Both players' weights: ours, and `j` for player `jp`.
fn pair<'a>(ours: &'a [f64], j: &'a [f64], jp: usize) -> [&'a [f64]; 2] {
    let mut w = [ours, ours];
    w[jp] = j;
    w
}

/// The mixture's row: `q P_X + (1 - q) P_S`, the reference's own at q = 0 and X's at q = 1.
fn mixed_row(reference: &[f32], x: &[f32], q: f64) -> Vec<f32> {
    if q <= 0.0 {
        return reference.to_vec();
    }
    if q >= 1.0 {
        return x.to_vec();
    }
    reference
        .iter()
        .zip(x)
        .map(|(&r, &x)| (q * x as f64 + (1.0 - q) * r as f64) as f32)
        .collect()
}

/// The mixture's rows at `node` for every combo of ours (`[combo][action]`): what a re-solve
/// freezes there (5.4, step 6), the reference's own rows where X didn't mix.
fn mixture_rows(seg: &Segment, round: (&[Action], &[usize]), upto: usize, node: usize, player: usize) -> Vec<f32> {
    let reference = &seg.reference.strategy[node];
    let Some(x) = seg.x.as_ref().filter(|_| seg.lambda > 0.0) else {
        return reference.clone();
    };
    let n = seg.reference.combos[player].len();
    let k = reference.len() / n.max(1);
    let mut out = Vec::with_capacity(reference.len());
    for pos in 0..n {
        let q = q_at(seg, round.0, round.1, upto, pos);
        out.extend(mixed_row(&reference[pos * k..(pos + 1) * k], &x.strategy[node][pos * k..(pos + 1) * k], q));
    }
    out
}

/// j's actions read by the model (5.2): S's reading ℓ (the blueprint, or S's solve in a
/// searched multiway round), mixed with the model's probability by bucket where the model
/// reads the action.
struct ModelReader<'a> {
    ell: &'a dyn ActionModel,
    /// w and the model's probability of the action by bucket (strength order).
    tilted: Option<(f64, Vec<f64>)>,
    /// Each combo's bucket on the board then (strength order).
    bucket: Vec<u16>,
}

impl ActionModel for ModelReader<'_> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.ell.probs(before, action, hands, out);
        if let Some((w, t)) = &self.tilted {
            for (h, o) in hands.iter().zip(out.iter_mut()) {
                let b = self.bucket[combo_index(h[0], h[1])] as usize;
                *o = w * t[b] + (1.0 - w) * *o;
            }
        }
    }
}

/// Our own actions in X's rounds, read by what X played there (the mixture), the blueprint's
/// where it played.
struct XOwn<'a, B: Bucketer + Sync + Send> {
    adapt: &'a Adapt<B>,
    view: &'a Arc<View>,
}

impl<B: Bucketer + Sync + Send + 'static> ActionModel for XOwn<'_, B> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let round = self.adapt.decide_x(before, self.view, None);
        let Outcome::Play { node, player } = round.outcome else {
            return ActionModel::probs(&*self.adapt.s.bp, before, action, hands, out);
        };
        let seg = round.segments.last().expect("a played round has a commit");
        let solve = &seg.reference;
        let Kind::Decision { actions, .. } = &solve.tree.nodes[node].kind else {
            unreachable!("a plan is at a decision");
        };
        let Some(a) = find_action(&solve.tree.nodes[node].state, actions, action) else {
            // Not an action of the solve it played: nothing explains it, the range is kept.
            out.fill(0.0);
            return;
        };
        let upto = round.actions.len();
        for (hand, slot) in hands.iter().zip(out.iter_mut()) {
            let c = combo_index(hand[0], hand[1]);
            *slot = match solve.position(player, c) {
                Some(pos) => match seg.x.as_ref().filter(|_| seg.lambda > 0.0) {
                    None => solve.row(node, pos)[a] as f64,
                    Some(x) => {
                        let q = q_at(seg, &round.actions, &round.mine, upto, pos);
                        mixed_row(solve.row(node, pos), x.row(node, pos), q)[a] as f64
                    }
                },
                None => 0.0,
            };
        }
    }
}

/// Our own actions before the flop with the preflop search on, as S reads them.
struct OwnPreflop<'a, B> {
    pre: &'a crate::table_preflop::TablePreflop<B>,
    bp: &'a TableBlueprint<B>,
}

impl<B: Bucketer + Sync + Send> ActionModel for OwnPreflop<'_, B> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        if self.pre.plan(before).is_some() {
            self.pre.action_prob_for_range(before, action, hands, out)
        } else {
            ActionModel::probs(self.bp, before, action, hands, out)
        }
    }
}

/// An action in a searched multiway round as S's solve there reads it
/// ([`MultiRound::ranges_after`]): the strategy at the action's node of the round's tree, the
/// searcher's (`own`) by what S played.
struct MultiReader<'a, B: Bucketer + Sync + Send> {
    round: &'a MultiRound<B>,
    node: u32,
    /// The action's index among the node's.
    action: usize,
    own: bool,
}

impl<B: Bucketer + Sync + Send> ActionModel for MultiReader<'_, B> {
    fn probs(&self, _before: &PublicState<'_>, _action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let mut row = vec![0.0; self.round.solve.tree().num_actions(self.node)];
        for (h, o) in hands.iter().zip(out.iter_mut()) {
            self.round.row(self.node, combo_index(h[0], h[1]), self.own, &mut row);
            *o = row[self.action];
        }
    }
}

/// j's material nodes in a round's tree: p and the model's rows by bucket.
struct Restrictions {
    /// By street-tree node: p, the rows (`[bucket][action]`), the node's path and |θ̂| there
    /// (the largest posterior mean's size over the class's features).
    nodes: HashMap<usize, (f64, Vec<f32>, Vec<Action>, f64)>,
    /// Each combo's bucket on the street's board (strength order).
    bucket: Vec<u16>,
}

impl Restrictions {
    fn p_largest(&self) -> f64 {
        self.nodes.values().map(|r| r.0).fold(0.0, f64::max)
    }

    /// The largest `p × |θ̂|` over the material nodes: what κ multiplies.
    fn p_size(&self) -> f64 {
        self.nodes.values().map(|r| r.0 * r.3).fold(0.0, f64::max)
    }
}

/// What a commit's solves start from.
struct SegmentInputs<'a> {
    from: usize,
    start: &'a State,
    board: &'a [Card],
    extras: Vec<Extra>,
    frozen: Vec<(Vec<Action>, Vec<f32>)>,
    player: usize,
    ours: &'a [f64],
    belief_j: &'a [f64],
    model_j: &'a [f64],
    seat: &'a SeatView,
    /// The budget left (B'), and the shadow ledger's.
    budget_bb: (f64, f64),
    big_blind: f64,
    deadline: Option<Instant>,
    resolve: bool,
}

impl<B: Bucketer + Sync + Send + 'static> Adapt<B> {
    /// X on S's machinery `s` and `book`, with L3's constants `cfg`; `frozen`: the book never
    /// learns (a frozen-book run). The book's recorded constants must be `cfg` (a book without
    /// them takes them).
    pub fn new(s: Search6<B>, mut book: Book, cfg: L3Config, frozen: bool) -> Result<Adapt<B>, String> {
        cfg.check()?;
        let env = book.environment().clone();
        if !env.is_ours() {
            return Err(format!("a book of the {} environment can't play (rule 4)", env.name()));
        }
        let value = serde_json::to_value(&cfg).map_err(|e| e.to_string())?;
        if book.l3_config.is_null() {
            book.l3_config = value;
        } else if book.l3_config != value {
            return Err("the book was built with other L3 constants".into());
        }
        let adapt = Adapt {
            s,
            cfg,
            frozen,
            env,
            book: RwLock::new(book),
            ids: RwLock::new(Ids::None),
            aliases: HashMap::new(),
            view: RwLock::new(Arc::new(View {
                generation: next_generation(),
                profiles: Vec::new(),
                place: None,
            })),
            caches: Mutex::new(Caches::new()),
            counts: Mutex::new(AdaptCounts::default()),
            scratch: Mutex::new(Scratch::new()),
            scorer: Mutex::new(Scorer::default()),
            squeezed: AtomicBool::new(false),
        };
        Ok(adapt)
    }

    /// Reads the seat id `from` as the book's `to` (`alias=`): frozen books only (9).
    pub fn with_alias(mut self, from: &str, to: &str) -> Result<Adapt<B>, String> {
        if !self.frozen {
            return Err("alias= is allowed only with frozen=1".into());
        }
        self.aliases.insert(from.to_string(), to.to_string());
        self.refresh();
        Ok(self)
    }

    /// For tests of the clock (8, 10): every commit after this runs as if the clock left no
    /// room for X's solve once the reference solve is done ([`x_fits`] false), whatever the
    /// time. Never used in play.
    #[doc(hidden)]
    pub fn squeeze_clock_for_tests(&self, on: bool) {
        self.squeezed.store(on, Relaxed);
        *self.caches.lock().unwrap() = Caches::new();
    }

    pub fn config(&self) -> &L3Config {
        &self.cfg
    }

    pub fn is_frozen(&self) -> bool {
        self.frozen
    }

    /// The ids of the seats' players for the hands to come (`None`: a seat without one, never
    /// modelled), for a host that plays one hand at a time. A change makes a new view.
    pub fn set_ids(&self, ids: &[Option<String>]) {
        self.set(Ids::BySeat(ids.to_vec()));
    }

    /// The ids of a rotating lineup's players by place, X at `place` (its own entry must be
    /// `None`): each query finds the rotation from X's seat (the module notes). Set once
    /// before play; a change makes a new view.
    pub fn set_places(&self, place: usize, ids: &[Option<String>]) -> Result<(), String> {
        match ids.get(place) {
            Some(None) => {}
            Some(Some(id)) => return Err(format!("X's own place {place} has the id {id:?}")),
            None => return Err(format!("place {place} of a lineup of {}", ids.len())),
        }
        self.set(Ids::ByPlace {
            place,
            ids: ids.to_vec(),
        });
        Ok(())
    }

    fn set(&self, ids: Ids) {
        {
            let mut cur = self.ids.write().unwrap();
            if *cur == ids {
                return;
            }
            *cur = ids;
        }
        self.refresh();
    }

    /// A new view of the book (a new generation), X's caches cleared.
    fn refresh(&self) {
        let ids = self.ids.read().unwrap().clone();
        let profiles = {
            let book = self.book.read().unwrap();
            ids.list()
                .iter()
                .map(|id| {
                    let id = id.as_ref()?;
                    let id = self.aliases.get(id).unwrap_or(id);
                    let p = book.player(id)?;
                    let l = book.ledger(p);
                    Some(SeatView {
                        model: book.store().snapshot(p),
                        budget_bb: self.cfg.budget(l),
                        shadow_budget_bb: self.cfg.shadow_budget(l),
                    })
                })
                .collect()
        };
        *self.caches.lock().unwrap() = Caches::new();
        *self.view.write().unwrap() = Arc::new(View {
            generation: next_generation(),
            profiles,
            place: ids.place(),
        });
    }

    fn view(&self) -> Arc<View> {
        Arc::clone(&self.view.read().unwrap())
    }

    /// The generation decisions read now (for tests).
    pub fn generation(&self) -> u64 {
        self.view().generation
    }

    /// What X did since the last call.
    pub fn take_counts(&self) -> AdaptCounts {
        std::mem::take(&mut self.counts.lock().unwrap())
    }

    /// The ledger of the player with book id `id`.
    pub fn ledger(&self, id: &str) -> Option<Ledger> {
        let book = self.book.read().unwrap();
        book.player(id).map(|p| book.ledger(p).clone())
    }

    /// Every player in the book with its ledger, in the book's order.
    pub fn ledgers(&self) -> Vec<(String, Ledger)> {
        let book = self.book.read().unwrap();
        (0..book.players())
            .map(|p| (book.id(p).to_string(), book.ledger(p).clone()))
            .collect()
    }

    /// The book's bytes (6).
    pub fn book_bytes(&self) -> Result<Vec<u8>, String> {
        self.book.read().unwrap().to_bytes().map_err(|e| e.to_string())
    }

    pub fn save_book(&self, path: &std::path::Path) -> Result<(), String> {
        self.book.read().unwrap().save(path).map_err(|e| e.to_string())
    }

    /// Replaces the book with the one at `path` (refused unless it was built here on this σ*
    /// with these constants).
    pub fn load_book(&self, path: &std::path::Path) -> Result<(), String> {
        let sigma = self.book.read().unwrap().sigma_star().clone();
        let book = Book::load(path, &self.env, &sigma).map_err(|e| e.to_string())?;
        self.replace_book(book)
    }

    fn replace_book(&self, book: Book) -> Result<(), String> {
        let value = serde_json::to_value(&self.cfg).map_err(|e| e.to_string())?;
        if !book.l3_config.is_null() && book.l3_config != value {
            return Err("the book was built with other L3 constants".into());
        }
        *self.book.write().unwrap() = book;
        self.refresh();
        Ok(())
    }

    /// A new stream (9): an empty book (or `book`), no ids, counters at 0, caches cleared;
    /// the generation keeps growing.
    pub fn new_stream(&self, book: Option<Book>) -> Result<(), String> {
        let book = match book {
            Some(b) => {
                if b.environment() != &self.env {
                    return Err("the stream's book is of another environment".into());
                }
                b
            }
            None => {
                let cur = self.book.read().unwrap();
                Book::new(
                    self.env.clone(),
                    Format::SixMax,
                    cur.store().config().clone(),
                    cur.sigma_star().clone(),
                    serde_json::to_value(&self.cfg).map_err(|e| e.to_string())?,
                )
            }
        };
        *self.ids.write().unwrap() = Ids::None;
        *self.counts.lock().unwrap() = AdaptCounts::default();
        {
            let mut scorer = self.scorer.lock().unwrap();
            scorer.counts.clear();
            scorer.scores.clear();
        }
        self.replace_book(book)
    }

    /// FC-M's M1-6 (DESIGN 11): with `on`, each hand [`Adapt::observe_hand`] or
    /// [`Adapt::observe_models`] learns has each opponent's decisions scored first
    /// ([`HandScore`]), and [`Adapt::take_scores`] hands the scores over. Reads only: the book
    /// and every decision are the same on or off. The count models start afresh with each
    /// stream ([`Adapt::new_stream`]) and when scoring is turned off.
    pub fn set_scoring(&self, on: bool) {
        let mut scorer = self.scorer.lock().unwrap();
        scorer.on = on;
        if !on {
            scorer.counts.clear();
            scorer.scores.clear();
        }
    }

    /// The scores since the last call ([`Adapt::set_scoring`]), in the order taken.
    pub fn take_scores(&self) -> Vec<HandScore> {
        std::mem::take(&mut self.scorer.lock().unwrap().scores)
    }

    /// F2's notes on the player `id` in the book (`oppmodel::notes`, the default note
    /// settings, the book's model constants); `None` for an id the book hasn't (N1-6).
    pub fn notes(&self, id: &str) -> Option<Vec<Note>> {
        let book = self.book.read().unwrap();
        let p = book.player(id)?;
        let m = book.store().snapshot(p);
        Some(oppmodel::notes(&m, book.store().config(), &NoteConfig::default()))
    }

    /// The posterior means of the player's class nodes' features and of its image's two
    /// nodes' (θ̂): where an oracle's numbers lie, to read a note's sign against (N1-6).
    pub fn posterior_means(
        &self,
        id: &str,
    ) -> Option<(Vec<[f64; FEATURES]>, [[f64; FEATURES]; 2])> {
        let book = self.book.read().unwrap();
        let p = book.player(id)?;
        let m = book.store().snapshot(p);
        let dense = m.dense_posteriors().into_iter().map(|(mean, _)| mean).collect();
        let image = [0, 1].map(|j| m.image.nodes[j].mean.map(|x| x as f64));
        Some((dense, image))
    }

    /// The seat of the opponent X plays at `public` with a profile (5.1); `None` where X plays
    /// as S.
    fn route(&self, public: &PublicState<'_>, view: &View) -> Option<usize> {
        if self.s.searched(public) != Some(Subgame::TwoPlayer) {
            return None;
        }
        let me = public.current_player()?;
        let history = public.history();
        let start = street_start(history, public.street());
        let state = rebuild(&config(public), &history[..start], public.board());
        let seats = pot_seats(&state);
        let j = if seats[0] == me { seats[1] } else { seats[0] };
        view.seat(j, me).map(|_| j)
    }

    /// X's ranges at the start of the round of `street` for the agent in seat `me` (5.2): S's
    /// beliefs about the others with ours what X played, and the same with each seat with a
    /// profile read by the model.
    pub fn round_ranges(&self, public: &PublicState<'_>, street: Street, me: usize) -> (TableRanges, TableRanges) {
        let r = self.x_ranges(public, street, me, &self.view());
        (r.belief.clone(), r.model.clone())
    }

    /// X's ranges at the start of the round of `street`, for the agent in seat `me`.
    fn x_ranges(&self, public: &PublicState<'_>, street: Street, me: usize, view: &Arc<View>) -> Arc<XRanges> {
        let history = public.history();
        let k = format!(
            "XR{me}|g{}|{}",
            view.generation,
            table_key(public, street_start(history, street), street)
        );
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&k) {
            return r;
        }
        let r = Arc::new(self.compute_x_ranges(public, street, me, view));
        self.caches.lock().unwrap().ranges.insert(k, Arc::clone(&r));
        r
    }

    fn compute_x_ranges(&self, public: &PublicState<'_>, street: Street, me: usize, view: &Arc<View>) -> XRanges {
        let n = public.num_players();
        let Some(prev) = previous(street) else {
            return XRanges {
                belief: TableRanges::uniform(n),
                model: TableRanges::uniform(n),
            };
        };
        let earlier = self.x_ranges(public, prev, me, view);
        let (mut belief, mut model) = (earlier.belief.clone(), earlier.model.clone());
        let history = public.history();
        let cfg = config(public);
        let (from, to) = (street_start(history, prev), street_start(history, street));
        let own_by_solve = searched_round(public, prev, self.s.settings.multiway) == Some(Subgame::TwoPlayer);
        let own = XOwn { adapt: self, view };
        let own_preflop = match &self.s.preflop {
            Some(pre) if prev == Street::Preflop => Some(OwnPreflop { pre, bp: &self.s.bp }),
            _ => None,
        };
        let mut observer = Observer6::new(&self.s.bp, &self.env);
        let mut state = rebuild(&cfg, &history[..from], public.board());
        // A round S played with its multiway search: every seat's actions are read by S's
        // solve there as far as S reads the round by it (the solve, the end of its reading and
        // the node reached), j's by the model over that reading; after it, as in a round Mark
        // 3 plays (5.2).
        let mut reading = if own_by_solve {
            None
        } else {
            self.s.multiway_reading(public, prev, me).map(|(round, end)| (round, end, 0u32))
        };
        for (i, m) in history.iter().enumerate().take(to).skip(from) {
            let before = PublicState::new(&state);
            let seat = m.seat as usize;
            let step = match &reading {
                Some((round, end, at)) if i < *end => round.step(*at, m.action).map(|(a, child)| (*at, a, child)),
                _ => None,
            };
            if let (Some((node, a, child)), Some((round, _, at))) = (step, reading.as_mut()) {
                let solve = MultiReader { round: &**round, node, action: a, own: seat == me };
                if seat != me {
                    if let Some(sv) = view.seat(seat, me) {
                        let reader = self.model_reader(&mut observer, sv, &state, &before, m.action, belief.seat(seat), &solve);
                        model.update(&before, m.action, &reader);
                    }
                }
                belief.update(&before, m.action, &solve);
                *at = child;
                state.apply(m.action).expect("the public history is legal in its own table");
                continue;
            }
            reading = None;
            if seat == me {
                let reader: &dyn ActionModel = if own_by_solve {
                    &own
                } else if let Some(p) = &own_preflop {
                    p
                } else {
                    &*self.s.bp
                };
                belief.update(&before, m.action, reader);
            } else {
                if let Some(sv) = view.seat(seat, me) {
                    let reader = self.model_reader(&mut observer, sv, &state, &before, m.action, belief.seat(seat), &*self.s.bp);
                    model.update(&before, m.action, &reader);
                }
                belief.update(&before, m.action, &*self.s.bp);
            }
            state.apply(m.action).expect("the public history is legal in its own table");
        }
        let board = board_at(public.board(), street);
        belief.remove_cards(board);
        model.remove_cards(board);
        for s in 0..n {
            if s == me || view.seat(s, me).is_none() {
                model.seat_mut(s).copy_from_slice(belief.seat(s));
            }
        }
        XRanges { belief, model }
    }

    /// The model's reading of seat j's `action` at `state` (5.2), the hand's place in S's belief
    /// `belief` about j's range then.
    fn model_reader<'a>(
        &'a self,
        observer: &mut Observer6<'_, B>,
        sv: &SeatView,
        state: &State,
        before: &PublicState<'_>,
        action: Action,
        belief: &[f64],
        ell: &'a dyn ActionModel,
    ) -> ModelReader<'a> {
        let street = before.street();
        let board = before.board();
        let nb = observer.num_buckets(street);
        let mask = card_mask(board);
        let mut bucket = vec![0u16; NUM_COMBOS];
        let mut by_bucket = vec![0.0; nb];
        for c in 0..NUM_COMBOS {
            if blocked(c, mask) {
                continue;
            }
            let b = observer.bucket(combo_cards(c), board);
            bucket[c] = b;
            by_bucket[b as usize] += belief[c];
        }
        let strength = strength_of(&by_bucket);
        let path = situation_of(state, Format::SixMax).path(Format::SixMax);
        let read = sv.model.read(&path);
        let tilted = observer
            .tilted_probs(&sv.model, &read, before, action, &strength)
            .map(|t| (read.w as f64, t));
        ModelReader {
            ell,
            tilted,
            bucket,
        }
    }

    /// j's material nodes in a commit's tree (5.3): p = p_max w m at each node of j's, and the
    /// model's rows there by bucket (each bucket's place in S's belief about j's range at the
    /// round's root).
    fn restrictions(&self, tree: &StreetTree, board: &[Card], belief_j: &[f64], sv: &SeatView, jp: usize, extras: &[Extra]) -> Restrictions {
        let mut observer = Observer6::new(&self.s.bp, &self.env);
        let nb = observer.num_buckets(tree.street);
        let mask = card_mask(board);
        let mut bucket = vec![0u16; NUM_COMBOS];
        let mut by_bucket = vec![0.0; nb];
        for c in 0..NUM_COMBOS {
            if blocked(c, mask) {
                continue;
            }
            let b = observer.bucket(combo_cards(c), board);
            bucket[c] = b;
            by_bucket[b as usize] += belief_j[c];
        }
        let strength = strength_of(&by_bucket);
        let mut nodes = HashMap::new();
        for (id, node) in tree.nodes.iter().enumerate() {
            let Kind::Decision { player, actions, .. } = &node.kind else {
                continue;
            };
            if *player != jp {
                continue;
            }
            let path = situation_of(&node.state, Format::SixMax).path(Format::SixMax);
            let read = sv.model.read(&path);
            let evidence = sv.model.evidence(&path);
            let p = (self.cfg.p_max * read.w as f64 * self.cfg.materiality(&evidence)).min(1.0);
            if !(p > 0.0) {
                continue;
            }
            let size = evidence.mean.iter().map(|m| m.abs()).fold(0.0, f64::max);
            let extra: Vec<bool> = actions
                .iter()
                .map(|a| extras.iter().any(|e| e.path == node.path && e.action == *a))
                .collect();
            let public = PublicState::new(&node.state);
            if let Some(rows) = observer.node_rows(&sv.model, &read, &public, actions, &extra, &strength) {
                nodes.insert(id, (p, rows, node.path.clone(), size));
            }
        }
        Restrictions { nodes, bucket }
    }

    /// The charges (and the shadow ledger's) of the rounds of this hand before `street` that X
    /// played against j, as of their last decision of ours (5.4, B').
    fn prior_charges(&self, public: &PublicState<'_>, street: Street, me: usize, view: &Arc<View>) -> (f64, f64) {
        let history = public.history();
        let cfg = config(public);
        let mut total = (0.0, 0.0);
        for r in [Street::Flop, Street::Turn] {
            if r.index() >= street.index() {
                break;
            }
            if searched_round(public, r, self.s.settings.multiway) != Some(Subgame::TwoPlayer) {
                continue;
            }
            let next = Street::ALL[r.index() + 1];
            let (from, to) = (street_start(history, r), street_start(history, next));
            let Some(last) = (from..to).rev().find(|&i| history[i].seat as usize == me) else {
                continue;
            };
            let state = rebuild(&cfg, &history[..last], public.board());
            let round = self.decide_x(&PublicState::new(&state), view, None);
            for s in &round.segments {
                total.0 += s.charge_bb;
                total.1 += s.shadow_charge_bb;
            }
        }
        total
    }

    /// X's round at the decision at `public` (a searched pot of two with j's profile in
    /// `view`): every commit so far, solved or from the caches, and where the decision falls.
    pub fn decide_round(&self, public: &PublicState<'_>) -> Option<XRound> {
        let view = self.view();
        self.route(public, &view)?;
        Some(self.decide_x(public, &view, None))
    }

    fn decide_x(&self, public: &PublicState<'_>, view: &Arc<View>, deadline: Option<Instant>) -> XRound {
        let empty = |outcome| XRound {
            segments: Vec::new(),
            outcome,
            actions: Vec::new(),
            mine: Vec::new(),
        };
        let Some(me) = public.current_player() else {
            return empty(Outcome::Unsolved);
        };
        let street = public.street();
        let history = public.history();
        let cfg = config(public);
        let start = street_start(history, street);
        let actions: Vec<Action> = history[start..].iter().map(|m| m.action).collect();
        let mine: Vec<usize> = (0..actions.len())
            .filter(|&k| history[start + k].seat as usize == me)
            .chain(std::iter::once(actions.len()))
            .collect();
        let start_state = rebuild(&cfg, &history[..start], public.board());
        let seats = pot_seats(&start_state);
        let player = player_of(&start_state, me);
        let jp = 1 - player;
        let Some(sv) = view.seat(seats[jp], me) else {
            return empty(Outcome::Unsolved);
        };
        let menus = self.s.bp.game().menus();
        let board = board_at(public.board(), street);
        let ranges = self.x_ranges(public, street, me, view);
        let ours = ranges.belief.seat(me);
        let belief_j = ranges.belief.seat(seats[jp]);
        let model_j = match self.cfg.ranges {
            RangeRule::Model => ranges.model.seat(seats[jp]),
            RangeRule::Sigma => belief_j,
        };
        let key_digest = digest(&[ours, belief_j, model_j]);
        let spent = self.prior_charges(public, street, me, view);
        let round = |segments: Vec<Arc<Segment>>, outcome| XRound {
            segments,
            outcome,
            actions: actions.clone(),
            mine: mine.clone(),
        };
        let mut segments: Vec<Arc<Segment>> = Vec::new();
        let mut frozen: Vec<(Vec<Action>, Vec<f32>)> = Vec::new();
        for &k in &mine {
            let ck = format!(
                "X{me}|g{}|{key_digest:016x}|{}",
                view.generation,
                table_key(public, start + k, street)
            );
            let (cached, fell_back) = {
                let c = self.caches.lock().unwrap();
                (c.segments.get(&ck), c.fallbacks.get(&ck).is_some())
            };
            if fell_back {
                return round(segments, Outcome::Fallback);
            }
            let seg = match cached {
                Some(s) => s,
                None => {
                    let s = match segments.last() {
                        Some(p) if p.reference.tree.walk(&actions[..k]).is_ok() => Arc::clone(p),
                        _ => {
                            let Some(extras) = extras_for(
                                &start_state,
                                menus,
                                segments.last().map(|p| p.reference.extras.clone()).unwrap_or_default(),
                                &actions[..k],
                            ) else {
                                return round(segments, Outcome::Unsolved);
                            };
                            let charged: (f64, f64) = segments
                                .iter()
                                .fold(spent, |t, s| (t.0 + s.charge_bb, t.1 + s.shadow_charge_bb));
                            let inputs = SegmentInputs {
                                from: k,
                                start: &start_state,
                                board,
                                extras,
                                frozen: frozen.clone(),
                                player,
                                ours,
                                belief_j,
                                model_j,
                                seat: sv,
                                budget_bb: (sv.budget_bb - charged.0, sv.shadow_budget_bb - charged.1),
                                big_blind: public.big_blind() as f64,
                                deadline,
                                resolve: !segments.is_empty(),
                            };
                            match self.solve_segment(&inputs) {
                                Ok(s) => Arc::new(s),
                                Err(e) if e.is_bound() => {
                                    self.caches.lock().unwrap().fallbacks.insert(ck, true);
                                    return round(segments, Outcome::Fallback);
                                }
                                Err(_) => return round(segments, Outcome::Unsolved),
                            }
                        }
                    };
                    self.caches.lock().unwrap().segments.insert(ck, Arc::clone(&s));
                    s
                }
            };
            if !segments.last().is_some_and(|p| Arc::ptr_eq(p, &seg)) {
                segments.push(Arc::clone(&seg));
            }
            if k < actions.len() {
                let Ok(node) = seg.reference.tree.walk(&actions[..k]) else {
                    return round(segments, Outcome::Unsolved);
                };
                frozen.push((
                    seg.reference.tree.nodes[node].path.clone(),
                    mixture_rows(&seg, (&actions[..], &mine[..]), k, node, player),
                ));
            }
        }
        let Some(seg) = segments.last() else {
            return round(segments, Outcome::Unsolved);
        };
        let Ok(node) = seg.reference.tree.walk(&actions) else {
            return round(segments, Outcome::Unsolved);
        };
        match &seg.reference.tree.nodes[node].kind {
            Kind::Decision { player: p, .. } if *p == player => round(segments, Outcome::Play { node, player }),
            _ => round(segments, Outcome::Unsolved),
        }
    }

    /// One commit (5.4): the reference solve; where a node of j's is material and the clock
    /// leaves room, X's solve; D, λ and the charge. With `safety=kappa`, one solve
    /// ([`Adapt::solve_kappa`]).
    fn solve_segment(&self, si: &SegmentInputs<'_>) -> Result<Segment, SolveError> {
        let jp = 1 - si.player;
        let street = si.start.street();
        let menus = self.s.bp.game().menus();
        let settings = &self.s.settings.two;
        let eq = |f: &[Card], c: [&[usize]; 2]| self.s.equity(f, c);
        let tree = StreetTree::build(si.start, menus, &si.extras);
        let rows = self.restrictions(&tree, si.board, si.belief_j, si.seat, jp, &si.extras);
        let restricted = !rows.nodes.is_empty();
        let ref_inputs = Inputs {
            start: si.start,
            board: si.board,
            weights: pair(si.ours, si.belief_j, jp),
            extras: si.extras.clone(),
            frozen: si.frozen.clone(),
            searcher: si.player,
        };
        if restricted && self.cfg.safety == Safety::Kappa {
            return self.solve_kappa(si, &rows, ref_inputs);
        }
        let t0 = Instant::now();
        let reference = solve_street_with(
            &*self.s.bp,
            self.s.leaf.as_deref(),
            &Extras {
                bound: self.s.settings.limit.bound(street, si.deadline),
                gifts: Some((jp, self.cfg.gift_floor)),
                best_response_for: restricted.then_some((jp, si.belief_j)),
                ..Extras::default()
            },
            menus,
            settings,
            &ref_inputs,
            Some(&eq),
        )?;
        let took = t0.elapsed();
        {
            let mut c = self.counts.lock().unwrap();
            c.segments += 1;
            c.restricted_segments += restricted as u64;
        }
        let mut seg = Segment {
            from: si.from,
            reference: Arc::new(reference),
            x: None,
            restricted: rows.nodes.len(),
            p_largest: rows.p_largest(),
            p_size: rows.p_size(),
            d_bb: 0.0,
            lambda: 0.0,
            charge_bb: 0.0,
            shadow_lambda: 0.0,
            shadow_charge_bb: 0.0,
            skipped_clock: false,
            kappa: false,
            br_bb: None,
        };
        if !restricted {
            return Ok(seg);
        }
        let skip_clock = |seg: &mut Segment| {
            seg.skipped_clock = true;
            let mut c = self.counts.lock().unwrap();
            if si.resolve {
                c.l3_skipped_clock_resolve += 1;
            } else {
                c.l3_skipped_clock += 1;
            }
        };
        // The clock (8): X's solve and its pass only where they fit, by the reference's time.
        let squeezed = self.squeezed.load(Relaxed);
        if squeezed || si.deadline.is_some_and(|d| !x_fits(d.saturating_duration_since(Instant::now()), took)) {
            skip_clock(&mut seg);
            return Ok(seg);
        }
        let prune = prune_of(settings, &ref_inputs, jp);
        let (keep, _) = live_combos(si.belief_j, card_mask(si.board), prune);
        let restrict = |t: &StreetTree, id: usize, combos: &[usize]| -> Option<(f64, Vec<f64>)> {
            let (p, by_bucket, path, _) = rows.nodes.get(&id)?;
            assert_eq!(&t.nodes[id].path, path, "the solve's tree is the one the restriction was built on");
            let Kind::Decision { actions, .. } = &t.nodes[id].kind else {
                return None;
            };
            let na = actions.len();
            let mut out = Vec::with_capacity(combos.len() * na);
            for &c in combos {
                let b = rows.bucket[c] as usize;
                let row = &by_bucket[b * na..(b + 1) * na];
                let sum: f64 = row.iter().map(|&x| x as f64).sum();
                out.extend(row.iter().map(|&x| x as f64 / sum));
            }
            Some((*p, out))
        };
        let mut keep_for: [Option<&[usize]>; 2] = [None, None];
        keep_for[jp] = Some(&keep);
        let x_inputs = Inputs {
            weights: pair(si.ours, si.model_j, jp),
            ..ref_inputs
        };
        let x = match solve_street_with(
            &*self.s.bp,
            self.s.leaf.as_deref(),
            &Extras {
                bound: self.s.settings.limit.bound(street, si.deadline),
                restrict: Some(&restrict),
                keep: keep_for,
                best_response_for: Some((jp, si.belief_j)),
                ..Extras::default()
            },
            menus,
            settings,
            &x_inputs,
            Some(&eq),
        ) {
            Ok(x) => x,
            Err(e) if e.is_bound() => {
                skip_clock(&mut seg);
                return Ok(seg);
            }
            Err(e) => return Err(e),
        };
        self.counts.lock().unwrap().x_solves += 1;
        if x.combos[si.player] != seg.reference.combos[si.player] {
            return Err(SolveError("X's solve has other combos of ours than the reference's".into()));
        }
        let (Some(bx), Some(br)) = (x.best_response_value, seg.reference.best_response_value) else {
            return Err(SolveError("a best-response pass is missing".into()));
        };
        let d = (bx - br) / si.big_blind;
        seg.d_bb = d;
        seg.lambda = self.cfg.lambda(d, si.budget_bb.0);
        seg.charge_bb = seg.lambda * d.max(0.0);
        seg.shadow_lambda = self.cfg.lambda(d, si.budget_bb.1);
        seg.shadow_charge_bb = seg.shadow_lambda * d.max(0.0);
        seg.x = Some(Arc::new(x));
        Ok(seg)
    }

    /// `safety=kappa`'s commit (T3): D predicted from κ, λ from the budget as in the measured
    /// form, and one solve holding j at each material node with `λ p` (the model's range for j,
    /// as X's solve): S's own solve at λ = 0. Its gift table is the commit's, and with λ > 0
    /// its unrestricted best response is logged to check κ. No clock rule: there is no second
    /// solve, and a bound on the one solve falls back as the reference's would.
    fn solve_kappa(&self, si: &SegmentInputs<'_>, rows: &Restrictions, ref_inputs: Inputs<'_>) -> Result<Segment, SolveError> {
        let jp = 1 - si.player;
        let street = si.start.street();
        let menus = self.s.bp.game().menus();
        let settings = &self.s.settings.two;
        let eq = |f: &[Card], c: [&[usize]; 2]| self.s.equity(f, c);
        let p_size = rows.p_size();
        let d = self.cfg.kappa_d(street, p_size);
        let lambda = self.cfg.lambda(d, si.budget_bb.0);
        let shadow_lambda = self.cfg.lambda(d, si.budget_bb.1);
        let bound = self.s.settings.limit.bound(street, si.deadline);
        let solve = if lambda > 0.0 {
            let prune = prune_of(settings, &ref_inputs, jp);
            let (keep, _) = live_combos(si.belief_j, card_mask(si.board), prune);
            let restrict = |t: &StreetTree, id: usize, combos: &[usize]| -> Option<(f64, Vec<f64>)> {
                let (p, by_bucket, path, _) = rows.nodes.get(&id)?;
                assert_eq!(&t.nodes[id].path, path, "the solve's tree is the one the restriction was built on");
                let Kind::Decision { actions, .. } = &t.nodes[id].kind else {
                    return None;
                };
                let na = actions.len();
                let mut out = Vec::with_capacity(combos.len() * na);
                for &c in combos {
                    let b = rows.bucket[c] as usize;
                    let row = &by_bucket[b * na..(b + 1) * na];
                    let sum: f64 = row.iter().map(|&x| x as f64).sum();
                    out.extend(row.iter().map(|&x| x as f64 / sum));
                }
                Some((*p * lambda, out))
            };
            let mut keep_for: [Option<&[usize]>; 2] = [None, None];
            keep_for[jp] = Some(&keep);
            let x_inputs = Inputs {
                weights: pair(si.ours, si.model_j, jp),
                ..ref_inputs
            };
            solve_street_with(
                &*self.s.bp,
                self.s.leaf.as_deref(),
                &Extras {
                    bound,
                    restrict: Some(&restrict),
                    keep: keep_for,
                    gifts: Some((jp, self.cfg.gift_floor)),
                    best_response_for: Some((jp, si.belief_j)),
                    ..Extras::default()
                },
                menus,
                settings,
                &x_inputs,
                Some(&eq),
            )?
        } else {
            solve_street_with(
                &*self.s.bp,
                self.s.leaf.as_deref(),
                &Extras {
                    bound,
                    gifts: Some((jp, self.cfg.gift_floor)),
                    ..Extras::default()
                },
                menus,
                settings,
                &ref_inputs,
                Some(&eq),
            )?
        };
        {
            let mut c = self.counts.lock().unwrap();
            c.segments += 1;
            c.restricted_segments += 1;
            c.x_solves += (lambda > 0.0) as u64;
        }
        let br_bb = if lambda > 0.0 {
            let Some(b) = solve.best_response_value else {
                return Err(SolveError("a best-response pass is missing".into()));
            };
            Some(b / si.big_blind)
        } else {
            None
        };
        Ok(Segment {
            from: si.from,
            reference: Arc::new(solve),
            x: None,
            restricted: rows.nodes.len(),
            p_largest: rows.p_largest(),
            p_size,
            d_bb: d,
            lambda,
            charge_bb: lambda * d.max(0.0),
            shadow_lambda,
            shadow_charge_bb: shadow_lambda * d.max(0.0),
            skipped_clock: false,
            kappa: true,
            br_bb,
        })
    }

    /// X's answer for `hole` in `round` (5.4, step 4); `false` where the hand is out of the
    /// solve or the round isn't played.
    fn answer(&self, round: &XRound, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) -> bool {
        let Outcome::Play { node, player } = round.outcome else {
            return false;
        };
        let seg = round.segments.last().expect("a played round has a commit");
        let Some(x) = seg.x.as_ref().filter(|_| seg.lambda > 0.0) else {
            let plan = Plan {
                solve: Arc::clone(&seg.reference),
                node,
                player,
            };
            return plan_probs(&plan, public, hole, out);
        };
        let Some(pos) = seg.reference.position(player, combo_index(hole[0], hole[1])) else {
            return false;
        };
        let Kind::Decision { actions, .. } = &seg.reference.tree.nodes[node].kind else {
            return false;
        };
        let q = q_at(seg, &round.actions, &round.mine, round.actions.len(), pos);
        let row = mixed_row(seg.reference.row(node, pos), x.row(node, pos), q);
        row_probs(actions, &row, public, out)
    }

    /// Learns the finished hand `state`, X having played seat `me` with the ids of
    /// [`Adapt::set_ids`] or [`Adapt::set_places`] (5.4, 9): the charges and gifts of X's rounds worked out with the
    /// view its decisions read, then each opponent's model updated from what `me` saw, the
    /// ledgers committed, and a new view. Once per hand, after all its plays. A frozen book
    /// learns nothing.
    pub fn observe_hand(&self, state: &State, me: usize) -> Result<HandReport, String> {
        let ids = self.hand_ids(state, me)?;
        let mut report = HandReport::default();
        if self.frozen {
            return Ok(report);
        }
        let view = self.view();
        report.rounds = self.hand_rounds(state, me, &view);
        {
            let mut book = self.book.write().unwrap();
            let mut scratch = self.scratch.lock().unwrap();
            report.updated = self.learn_models(&mut book, &mut scratch, state, me, &ids)?;
            let mut touched: Vec<usize> = Vec::new();
            for r in &report.rounds {
                let id = ids[r.seat].as_ref().expect("a round X played has j's id");
                let p = book.player(id).expect("a profile the view read");
                let l = book.ledger_mut(p);
                l.risk_bb += r.charge_bb;
                l.shadow.risk_bb += r.shadow_charge_bb;
                l.gifts_bb += r.gifts_bb.iter().sum::<f64>();
                l.gifts_played_bb += r.gifts_played_bb;
                if !touched.contains(&p) {
                    touched.push(p);
                    l.searched_pots += 1;
                }
            }
            for p in touched {
                let l = book.ledger(p).clone();
                let budget = self.cfg.budget(&l);
                let shadow = self.cfg.shadow_budget(&l);
                let l = book.ledger_mut(p);
                l.budget_bb = budget;
                l.shadow.gamma = self.cfg.shadow_gamma();
                l.shadow.budget_bb = shadow;
            }
            book.end_hand();
        }
        self.refresh();
        Ok(report)
    }

    /// Learns the finished hand `state`, seen from seat `me`, into the opponents' models alone
    /// (as [`Adapt::observe_hand`] does, scores included): no rounds, no ledgers, nothing of
    /// X's own decisions, so the seat may have been played by any agent. For FC-M's oracle
    /// books (N1-6: a long run of a bot watched from a blueprint's seat). A frozen book learns
    /// nothing. Returns the opponents whose model learned the hand.
    pub fn observe_models(&self, state: &State, me: usize) -> Result<usize, String> {
        let ids = self.hand_ids(state, me)?;
        if self.frozen {
            return Ok(0);
        }
        let updated = {
            let mut book = self.book.write().unwrap();
            let mut scratch = self.scratch.lock().unwrap();
            let updated = self.learn_models(&mut book, &mut scratch, state, me, &ids)?;
            book.end_hand();
            updated
        };
        self.refresh();
        Ok(updated)
    }

    /// The ids by seat of the finished hand `state` X watched from seat `me`.
    fn hand_ids(&self, state: &State, me: usize) -> Result<Vec<Option<String>>, String> {
        if !state.is_terminal() {
            return Err("observe_hand takes a finished hand".into());
        }
        let ids = self
            .ids
            .read()
            .unwrap()
            .by_seat(me, state.num_players());
        if ids.len() != state.num_players() {
            return Err(format!(
                "{} seats' ids for a hand of {} (set_ids or set_places)",
                ids.len(),
                state.num_players()
            ));
        }
        Ok(ids)
    }

    /// Each opponent's model learns what seat `me` saw of the hand (Observer6), each
    /// opponent's decisions scored first when scoring is on ([`HandScore`]). Returns the
    /// opponents whose model learned it.
    fn learn_models(
        &self,
        book: &mut Book,
        scratch: &mut Scratch,
        state: &State,
        me: usize,
        ids: &[Option<String>],
    ) -> Result<usize, String> {
        let mut scorer = self.scorer.lock().unwrap();
        let mut observer = Observer6::new(&self.s.bp, &self.env);
        let mut obs = HandObs::default();
        let mut updated = 0;
        for (opp, id) in ids.iter().enumerate() {
            let Some(id) = id else {
                continue;
            };
            if opp == me {
                continue;
            }
            observer.observe(state, me, opp, &mut obs);
            if obs.decisions.is_empty() && obs.shown.is_none() {
                continue;
            }
            let p = book.player_or_add(id).map_err(|e| e.to_string())?;
            if scorer.on && !obs.decisions.is_empty() {
                let cfg = book.store().config().clone();
                let m = book.store().snapshot(p);
                let model = -m.predictive_log_lik(&obs, &cfg, false, scratch);
                let sigma = -m.predictive_log_lik(&obs, &cfg, true, scratch);
                let counts = scorer.counts.entry(id.clone()).or_insert_with(|| {
                    [
                        CountModel::new(cfg.n0, cfg.floor, false),
                        CountModel::new(cfg.n0, cfg.floor, true),
                    ]
                });
                let (count, count_sizes) = (-counts[0].log_lik(&obs), -counts[1].log_lik(&obs));
                counts[0].update(&obs);
                counts[1].update(&obs);
                scorer.scores.push(HandScore {
                    id: id.clone(),
                    model,
                    sigma,
                    count,
                    count_sizes,
                    decisions: obs.decisions.len(),
                });
            }
            book.observe(p, &obs, scratch);
            updated += 1;
        }
        Ok(updated)
    }

    /// The rounds of the finished hand that X played against an opponent with a profile:
    /// each commit's D, λ and charge, and the gift of each of j's decisions from the reference
    /// solve of the commit in force then.
    fn hand_rounds(&self, state: &State, me: usize, view: &Arc<View>) -> Vec<RoundReport> {
        let public = PublicState::new(state);
        let history = public.history();
        let cfg = config(&public);
        let bb = public.big_blind() as f64;
        let mut out = Vec::new();
        for r in [Street::Flop, Street::Turn, Street::River] {
            if searched_round(&public, r, self.s.settings.multiway) != Some(Subgame::TwoPlayer) {
                continue;
            }
            let from = street_start(history, r);
            let to = match r {
                Street::River => history.len(),
                _ => street_start(history, Street::ALL[r.index() + 1]),
            };
            let ours: Vec<usize> = (from..to).filter(|&i| history[i].seat as usize == me).collect();
            let Some(&last) = ours.last() else {
                continue;
            };
            let start_state = rebuild(&cfg, &history[..from], public.board());
            let seats = pot_seats(&start_state);
            if !seats.contains(&me) {
                continue;
            }
            let player = player_of(&start_state, me);
            let j = seats[1 - player];
            if view.seat(j, me).is_none() {
                continue;
            }
            let at = rebuild(&cfg, &history[..last], public.board());
            let round = self.decide_x(&PublicState::new(&at), view, None);
            let mut rep = RoundReport {
                street: r.index(),
                seat: j,
                commits: round.segments.len(),
                ..RoundReport::default()
            };
            for s in &round.segments {
                rep.restricted_commits += (s.restricted > 0) as usize;
                rep.d_bb.push(s.d_bb);
                rep.lambda.push(s.lambda);
                rep.p_size.push(s.p_size);
                rep.br_bb.push(s.br_bb);
                rep.measured.push(s.x.is_some());
                rep.charge_bb += s.charge_bb;
                rep.shadow_charge_bb += s.shadow_charge_bb;
            }
            let actions: Vec<Action> = history[from..to].iter().map(|m| m.action).collect();
            for t in (from..to).filter(|&i| history[i].seat as usize == j) {
                let next = ours.iter().find(|&&k| k > t).map(|&k| k - from);
                let seg = match next {
                    Some(k) => round.segments.iter().rev().find(|s| s.from <= k),
                    None => round.segments.last(),
                };
                let gift = seg.and_then(|seg| {
                    let tree = &seg.reference.tree;
                    let node = tree.walk(&actions[..t - from]).ok()?;
                    let Kind::Decision { player: p, actions: here, .. } = &tree.nodes[node].kind else {
                        return None;
                    };
                    if *p != 1 - player {
                        return None;
                    }
                    let a = find_action(&tree.nodes[node].state, here, history[t].action)?;
                    let g = seg.reference.gifts.as_ref()?[node].as_ref()?[a] / bb;
                    Some((g, seg.exploits()))
                });
                match gift {
                    Some((g, played)) => {
                        rep.gifts_bb.push(g);
                        if played {
                            rep.gifts_played_bb += g;
                        }
                    }
                    None => rep.gifts_missed += 1,
                }
            }
            out.push(rep);
        }
        out
    }
}

impl<B: Bucketer + Sync + Send + 'static> Strategy for Adapt<B> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let view = self.view();
        if self.route(public, &view).is_none() {
            self.counts.lock().unwrap().as_s += 1;
            return self.s.action_probs(public, hole, out);
        }
        let deadline = self.s.settings.limit.clock.map(|c| Instant::now() + c);
        let round = self.decide_x(public, &view, deadline);
        let played = self.answer(&round, public, hole, out);
        {
            let mut c = self.counts.lock().unwrap();
            c.x_decisions += 1;
            match round.outcome {
                Outcome::Play { .. } if played => {
                    let seg = round.segments.last().expect("a played round has a commit");
                    c.mixed += seg.exploits() as u64;
                }
                Outcome::Play { .. } => c.pruned += 1,
                Outcome::Fallback => c.fallback += 1,
                Outcome::Unsolved => c.unsolved += 1,
            }
        }
        if !played {
            out.clear();
            self.s.bp.action_probs(public, hole, out);
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let view = self.view();
        if self.route(public, &view).is_none() {
            return self.s.action_prob_for_range(public, action, hands, out);
        }
        let round = self.decide_x(public, &view, None);
        if !matches!(round.outcome, Outcome::Play { .. }) {
            return self.s.bp.action_prob_for_range(public, action, hands, out);
        }
        let mut probs = ActionProbs::new();
        let mut missing = Vec::new();
        for (i, (hand, slot)) in hands.iter().zip(out.iter_mut()).enumerate() {
            probs.clear();
            if self.answer(&round, public, *hand, &mut probs) {
                *slot = probs.prob(action);
            } else {
                missing.push(i);
            }
        }
        if !missing.is_empty() {
            let hs: Vec<[Card; 2]> = missing.iter().map(|&i| hands[i]).collect();
            let mut p = vec![0.0; hs.len()];
            self.s.bp.action_prob_for_range(public, action, &hs, &mut p);
            for (&i, x) in missing.iter().zip(p) {
                out[i] = x;
            }
        }
    }
}

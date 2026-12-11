//! Observer6 (L3, `docs/research/runs/l3/DESIGN.md`, 4.2): from a finished six-max `nlhe` hand
//! to a [`HandObs`] for one opponent, with a table blueprint (the searcher's own, with its read
//! rules) as σ*.
//!
//! For each of the opponent's decisions: the class from the public state
//! ([`situation_of`], six-max), and σ* over **every reading** the blueprint's mapping gives
//! of that public state, with its probability
//! (`blueprint::TableBlueprint::mapped_readings_of`): after an earlier action off the menu
//! (a bot's overbet, our own off-menu size) σ* is a mixture over readings, as the search's
//! range reading averages over the mapping. Each reading gives its menu (the node's actions,
//! raises ranked by size), the menu actions the real one is read as there with their weights
//! (1 on each it is exactly; off the menu, the mapping's two), and σ* for every bucket of the
//! street, buckets in strength order (after the flop the tables' order, weakest first; before
//! it the 169 classes by `PREFLOP_STRENGTH`, as F2). The readings' probabilities are
//! renormalized over those kept: a reading with one action, or none of the action's kind, is
//! left out. A decision none of whose readings is kept is left out, as F2 leaves out the
//! decisions the abstract game can't follow and those with one action. One reading of one
//! action is F2's plain decision.
//!
//! The combos are every hand the opponent could hold given what the observer saw: its own
//! cards, the board, and the cards a forced showdown turned up (the opponent's, which is the
//! shown hand, and any other player's, which only remove combos). Hands shown at will count as
//! hidden (F2's rule). The image features: whether we bet or raised, and whether our hand was
//! shown after that.
//!
//! An observer needs an [`Environment`] (rule 4's guard, DESIGN 7.1): only ours, the
//! simulator and the arena, can be had without written authorization recorded in
//! `docs/research/AUTHORIZATION.md`, and none is.

use abstract_game::bucket::PREFLOP_STRENGTH;
use abstract_game::{preflop_class, Bucketer, PREFLOP_CLASSES};
use blueprint::{MappedReading, TableBlueprint};
use lbr::range::{combo_cards, NUM_COMBOS};
use lbr::PublicState;
use nlhe::{Action, Card, Config, State, Street};

use crate::class::Format;
use crate::env::Environment;
use crate::model::{ClassRead, PlayerModel, Spot};
use crate::obs::{ActionKind, Combo, HandObs, ImageObs, Reading};
use crate::observe::situation_of;

/// What [`Observer6::observe`] did with the opponent's decisions.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Observe6Info {
    pub decisions: usize,
    /// The abstract game could not follow the hand (no reading reads the action).
    pub off_tree: usize,
    /// Every reading kept had one action.
    pub forced: usize,
    /// Kept, read more than one way (several readings, or the action read as several of a
    /// reading's actions).
    pub read_ways: usize,
}

pub struct Observer6<'a, B> {
    bp: &'a TableBlueprint<B>,
    env: Environment,
    /// The blueprint's preflop bucket of each strength rank (weakest first), and the rank of
    /// each of its preflop buckets.
    id_of_rank: [u16; PREFLOP_CLASSES],
    rank_of_id: [u16; PREFLOP_CLASSES],
    row: Vec<f64>,
}

/// A reading kept, with its menu, σ* table and the actions taken.
struct Kept {
    prob: f64,
    kinds: Vec<ActionKind>,
    sigma: Vec<f32>,
    taken: Vec<(usize, f64)>,
}

/// The kinds of a node's actions, raises ranked by size (0 the smallest).
pub fn kinds_of(actions: &[Action]) -> Vec<ActionKind> {
    let mut raises: Vec<(u32, usize)> = actions
        .iter()
        .enumerate()
        .filter_map(|(i, a)| match a {
            Action::RaiseTo(x) => Some((*x, i)),
            _ => None,
        })
        .collect();
    raises.sort();
    let count = raises.len() as u8;
    actions
        .iter()
        .enumerate()
        .map(|(i, a)| match a {
            Action::Fold => ActionKind::Fold,
            Action::Check | Action::Call => ActionKind::Passive,
            Action::RaiseTo(_) => ActionKind::Raise {
                index: raises.iter().position(|&(_, j)| j == i).unwrap() as u8,
                count,
            },
        })
        .collect()
}

impl<B> Clone for Observer6<'_, B> {
    fn clone(&self) -> Self {
        Observer6 {
            bp: self.bp,
            env: self.env.clone(),
            id_of_rank: self.id_of_rank,
            rank_of_id: self.rank_of_id,
            row: Vec::new(),
        }
    }
}

impl<'a, B: Bucketer> Observer6<'a, B> {
    /// An observer over `bp` in environment `env`.
    pub fn new(bp: &'a TableBlueprint<B>, env: &Environment) -> Observer6<'a, B> {
        let bucketer = bp.game().bucketer();
        assert_eq!(
            bucketer.num_buckets(Street::Preflop),
            PREFLOP_CLASSES as u64,
            "169 preflop buckets"
        );
        let mut class_id = [usize::MAX; PREFLOP_CLASSES];
        for i in 0..NUM_COMBOS {
            let hole = combo_cards(i);
            let c = preflop_class(hole) as usize;
            if class_id[c] == usize::MAX {
                class_id[c] = bucketer.bucket(hole, &[]) as usize;
            }
        }
        let mut order: Vec<usize> = (0..PREFLOP_CLASSES).collect();
        order.sort_by(|&a, &b| PREFLOP_STRENGTH[a].total_cmp(&PREFLOP_STRENGTH[b]).then(a.cmp(&b)));
        let mut id_of_rank = [0u16; PREFLOP_CLASSES];
        let mut rank_of_id = [u16::MAX; PREFLOP_CLASSES];
        for (r, &c) in order.iter().enumerate() {
            let id = class_id[c];
            id_of_rank[r] = id as u16;
            rank_of_id[id] = r as u16;
        }
        assert!(rank_of_id.iter().all(|&r| r != u16::MAX), "each class its own bucket");
        Observer6 {
            bp,
            env: env.clone(),
            id_of_rank,
            rank_of_id,
            row: Vec::new(),
        }
    }

    pub fn environment(&self) -> &Environment {
        &self.env
    }

    /// The bucket of `hole` on `board` in strength order.
    #[inline]
    pub fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u16 {
        let bucketer = self.bp.game().bucketer();
        if board.is_empty() {
            self.rank_of_id[bucketer.bucket(hole, &[]) as usize]
        } else {
            bucketer.bucket(hole, board) as u16
        }
    }

    /// The number of buckets of `street` (strength order: [`Observer6::bucket`]).
    pub fn num_buckets(&self, street: Street) -> usize {
        self.bp.game().bucketer().num_buckets(street) as usize
    }

    /// The model's probability of `action` at `public` for each bucket of the street
    /// (strength order): over the readings an observation keeps (the module notes), each
    /// reading's floored σ* tilted by `read` ([`PlayerModel::tilt_table`]) with each bucket's
    /// place `strength[b]` in the player's range, the action as the reading reads it (its
    /// edges and their weights), averaged with the readings' probabilities: the likelihood an
    /// observation's decision has at θ̂. `None` where an observation leaves the decision out
    /// (no reading reads the action, or every one has one action). L3's model ranges
    /// (`docs/research/runs/l3/DESIGN.md`, 5.2).
    pub fn tilted_probs(
        &mut self,
        model: &PlayerModel,
        read: &ClassRead,
        public: &PublicState<'_>,
        action: Action,
        strength: &[f32],
    ) -> Option<Vec<f64>> {
        let street = public.street();
        let kept = self.readings(public, action, street)?;
        if kept.is_empty() {
            return None;
        }
        let nb = self.num_buckets(street);
        assert_eq!(strength.len(), nb, "a place for each bucket");
        let mut out = vec![0.0; nb];
        let mut table = Vec::new();
        for k in &kept {
            let na = k.kinds.len();
            table.resize(nb * na, 0.0);
            let spot = Spot {
                actions: &k.kinds,
                sigma: &k.sigma,
                strength,
            };
            model.tilt_table(read, &spot, &mut table);
            for (b, o) in out.iter_mut().enumerate() {
                let p: f64 = k.taken.iter().map(|&(i, w)| w * table[b * na + i] as f64).sum();
                *o += k.prob * p;
            }
        }
        Some(out)
    }

    /// The model's strategy at a decision of a solve's tree (L3's restricted opponent,
    /// `docs/research/runs/l3/DESIGN.md`, 5.3): for each bucket of the street (strength
    /// order), a row over the node's `actions` (the tree's, `extra[a]` for an action added off
    /// the menu), `[bucket][action]`. σ* there is the blueprint's over every reading of
    /// `public` (`decision_points_mapped`), each of the node's actions read at each reading as
    /// the mapping reads it (its edges and their weights; an action added off the menu gets
    /// nothing, so only the floor's share); each reading's rows are floored and tilted by
    /// `read` with each bucket's place `strength[b]` ([`PlayerModel::tilt_table`]), and the
    /// readings averaged with their probabilities. `None` where the blueprint can't read the
    /// state.
    pub fn node_rows(
        &mut self,
        model: &PlayerModel,
        read: &ClassRead,
        public: &PublicState<'_>,
        actions: &[Action],
        extra: &[bool],
        strength: &[f32],
    ) -> Option<Vec<f32>> {
        assert_eq!(actions.len(), extra.len());
        let street = public.street();
        let points = self.bp.decision_points_mapped(public);
        let total: f64 = points.iter().map(|p| p.1).sum();
        if points.is_empty() || !(total > 0.0) {
            return None;
        }
        let nb = self.num_buckets(street);
        assert_eq!(strength.len(), nb, "a place for each bucket");
        let na = actions.len();
        let kinds = kinds_of(actions);
        let taken: Vec<Vec<MappedReading>> = actions
            .iter()
            .zip(extra)
            .map(|(&a, &x)| if x { Vec::new() } else { self.bp.mapped_readings_of(public, a) })
            .collect();
        let mut out = vec![0.0f64; nb * na];
        let mut sig = vec![0.0f32; nb * na];
        let mut tilted = vec![0.0f32; nb * na];
        for &(node, prob) in &points {
            let menu = self.bp.game().tree().actions(node).count();
            let rows = self.sigma_at(node, street, menu);
            sig.fill(0.0);
            for (a, readings) in taken.iter().enumerate() {
                let Some(r) = readings.iter().find(|r| r.node == node) else {
                    continue;
                };
                for &(i, w) in &r.taken {
                    for b in 0..nb {
                        sig[b * na + a] += (w * rows[b * menu + i] as f64) as f32;
                    }
                }
            }
            let spot = Spot {
                actions: &kinds,
                sigma: &sig,
                strength,
            };
            model.tilt_table(read, &spot, &mut tilted);
            for (o, &t) in out.iter_mut().zip(&tilted) {
                *o += prob / total * t as f64;
            }
        }
        Some(out.into_iter().map(|x| x as f32).collect())
    }

    /// σ* at decision point `at` for every bucket of `street`, in strength order.
    fn sigma_at(&mut self, at: u32, street: Street, na: usize) -> Vec<f32> {
        let nb = self.bp.game().bucketer().num_buckets(street) as usize;
        self.row.resize(na, 0.0);
        let mut out = Vec::with_capacity(nb * na);
        for r in 0..nb {
            let b = if street == Street::Preflop {
                self.id_of_rank[r] as u64
            } else {
                r as u64
            };
            self.bp.strategy_into(at, b, &mut self.row[..na]);
            out.extend(self.row[..na].iter().map(|&p| p as f32));
        }
        out
    }

    /// The readings of the action taken at `public` that say something about the player:
    /// each with at least two actions, probabilities renormalized over them. `None` when
    /// no reading reads the action; empty when every reading has one action.
    fn readings(&mut self, public: &PublicState<'_>, action: Action, street: Street) -> Option<Vec<Kept>> {
        let readings: Vec<MappedReading> = self.bp.mapped_readings_of(public, action);
        if readings.is_empty() {
            return None;
        }
        let mut kept = Vec::new();
        for r in readings {
            let actions: Vec<Action> = self.bp.game().tree().actions(r.node).collect();
            if actions.len() < 2 {
                continue;
            }
            let sigma = self.sigma_at(r.node, street, actions.len());
            kept.push(Kept {
                prob: r.prob,
                kinds: kinds_of(&actions),
                sigma,
                taken: r.taken,
            });
        }
        let total: f64 = kept.iter().map(|k| k.prob).sum();
        for k in kept.iter_mut() {
            k.prob /= total;
        }
        Some(kept)
    }

    /// What seat `me` saw of seat `opp` in the finished hand `state` (any number of seats; the
    /// blueprint's table must have as many).
    pub fn observe(&mut self, state: &State, me: usize, opp: usize, obs: &mut HandObs) -> Observe6Info {
        assert_ne!(me, opp);
        obs.clear();
        let mut info = Observe6Info::default();
        let config = Config::new(
            state.starting_stacks(),
            state.small_blind(),
            state.big_blind(),
            state.ante(),
            state.button(),
        )
        .expect("the hand started from a valid table");
        let mut replay = State::new(&config, *state.deal()).expect("the hand's own deal");
        let mut streets_seen = [false; 4];
        let mut we_aggressive = false;
        for m in state.history() {
            if m.seat as usize == me && matches!(m.action, Action::RaiseTo(_)) {
                we_aggressive = true;
            }
            if m.seat as usize == opp {
                info.decisions += 1;
                let public = PublicState::new(&replay);
                let street = replay.street();
                match self.readings(&public, m.action, street) {
                    None => info.off_tree += 1,
                    Some(kept) if kept.is_empty() => info.forced += 1,
                    Some(kept) => {
                        let main = (0..kept.len())
                            .max_by(|&a, &b| kept[a].prob.total_cmp(&kept[b].prob).then(b.cmp(&a)))
                            .unwrap();
                        let list: Vec<Reading> = kept
                            .iter()
                            .map(|k| Reading {
                                prob: k.prob,
                                actions: &k.kinds,
                                sigma: &k.sigma,
                                taken: &k.taken,
                            })
                            .collect();
                        let situation = situation_of(&replay, Format::SixMax);
                        obs.push_read_decision(situation, &list, main);
                        info.read_ways += (obs.decisions.last().unwrap().parts > 0) as usize;
                        streets_seen[street.index()] = true;
                    }
                }
            }
            replay.apply(m.action).expect("the history is legal");
        }
        // Every hand the opponent could hold, as the observer saw the cards.
        let board = state.board();
        let showdown = state.is_terminal() && state.active_mask().count_ones() >= 2;
        let mut known = 0u64;
        for &c in state.hole_cards(me).iter().chain(board) {
            known |= 1 << c;
        }
        if showdown {
            for s in 0..state.num_players() {
                if s != opp && s != me && !state.is_folded(s) {
                    for c in state.hole_cards(s) {
                        known |= 1 << c;
                    }
                }
            }
        }
        let shown_cards = (showdown && !state.is_folded(opp)).then(|| state.hole_cards(opp));
        if !obs.decisions.is_empty() || shown_cards.is_some() {
            for i in 0..NUM_COMBOS {
                let cards = combo_cards(i);
                if known & (1 << cards[0] | 1 << cards[1]) != 0 {
                    continue;
                }
                let mut bucket = [0u16; 4];
                for (s, seen) in streets_seen.iter().enumerate() {
                    if *seen {
                        bucket[s] = self.bucket(cards, &board[..Street::ALL[s].board_len()]);
                    }
                }
                if shown_cards.is_some_and(|h| {
                    let (a, b) = if h[0] < h[1] { (h[0], h[1]) } else { (h[1], h[0]) };
                    [a, b] == cards
                }) {
                    obs.shown = Some(obs.combos.len() as u32);
                }
                obs.combos.push(Combo {
                    cards,
                    weight: 1.0,
                    bucket,
                });
            }
        }
        // The image: did we bet, and was our hand shown after it.
        let we_shown = showdown && !state.is_folded(me);
        obs.image = ImageObs {
            we_aggressive,
            we_shown_after_bet: (we_shown && we_aggressive).then(|| {
                let nb = self.bp.game().bucketer().num_buckets(state.street()) as usize;
                let b = self.bucket(state.hole_cards(me), board) as usize;
                2 * b >= nb
            }),
        };
        obs.board.extend_from_slice(board);
        info
    }
}

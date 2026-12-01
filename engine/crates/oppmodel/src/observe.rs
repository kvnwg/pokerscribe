//! From a finished `nlhe` hand to a [`HandObs`], with a heads-up blueprint as σ*.
//!
//! For each decision of the opponent: the class from the public state, the blueprint's
//! decision point and its actions (the menu), the menu action the real one is read as (the
//! blueprint's own reading, `Blueprint::read_action_edge`), and σ* for every bucket of the
//! street. Buckets are put in strength order: after the flop the tables' buckets already are
//! (weakest first); before it the 169 classes are ranked by `PREFLOP_STRENGTH`. Decisions the
//! abstract game can't follow (the blueprint would check or call) and decisions with one
//! action are left out: they say nothing about the player.
//!
//! Only what the observer saw is used: its own cards, the board, the betting, and the
//! opponent's cards when a showdown turned them up.

use abstract_game::bucket::PREFLOP_STRENGTH;
use abstract_game::{preflop_class, Bucketer, PREFLOP_CLASSES};
use blueprint::Blueprint;
use lbr::range::{combo_cards, NUM_COMBOS};
use lbr::PublicState;
use nlhe::{Action, Card, Config, State};

use crate::class::{depth_band, size_bin, texture, Facing, Format, Situation};
use crate::obs::{ActionKind, Combo, HandObs, ImageObs};

/// Counts of what [`Observer::observe`] left out.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct ObserveInfo {
    pub decisions: usize,
    /// The abstract game could not follow the hand.
    pub off_tree: usize,
    /// One action on offer.
    pub forced: usize,
}

pub struct Observer<'a, B> {
    bp: &'a Blueprint<B>,
    /// The blueprint's preflop bucket of each strength rank (weakest first), and the rank of
    /// each of its preflop buckets.
    id_of_rank: [u16; PREFLOP_CLASSES],
    rank_of_id: [u16; PREFLOP_CLASSES],
    row: Vec<f64>,
    sigma: Vec<f32>,
    kinds: Vec<ActionKind>,
}

/// The situation of the player to act in `state` (before their action), cards `rank * 4 +
/// suit`.
pub fn situation_of(state: &State, format: Format) -> Situation {
    let seat = state.current_player().expect("someone is to act");
    let street = state.street();
    let history = state.history();
    let mut aggressive = if street.index() == 0 { 1 } else { 0 };
    let mut acted = false;
    let mut preflop_raises = 0u8;
    for m in history {
        if m.street.index() == 0 && matches!(m.action, Action::RaiseTo(_)) {
            preflop_raises += 1;
        }
        if m.street == street {
            acted = true;
            if matches!(m.action, Action::RaiseTo(_)) {
                aggressive += 1;
            }
        }
    }
    let to_call = state.max_bet() - state.bets()[seat];
    let facing = if to_call == 0 {
        if acted || street.index() == 0 {
            Facing::CheckedTo
        } else {
            Facing::First
        }
    } else if aggressive <= 1 {
        Facing::Bet
    } else {
        Facing::Raise
    };
    let n = state.num_players();
    let active = (0..n).filter(|&s| !state.is_folded(s)).count();
    let position = match format {
        Format::HeadsUp => (seat == state.button()) as u8,
        Format::SixMax => {
            let rel = (seat + n - state.button()) % n;
            if rel == 1 || rel == 2 {
                3
            } else if rel == 0 || rel + 1 == n {
                2
            } else if rel == 3 {
                0
            } else {
                1
            }
        }
    };
    let starts = state.starting_stacks();
    let others = (0..n).filter(|&s| s != seat).map(|s| starts[s]).max().unwrap_or(0);
    let effective = starts[seat].min(others) as f64 / state.big_blind() as f64;
    let size = if to_call > 0 {
        let before = state.pot().saturating_sub(to_call);
        size_bin(if before > 0 { to_call as f64 / before as f64 } else { 10.0 })
    } else {
        0
    };
    Situation {
        street: street.index() as u8,
        facing,
        pot_type: preflop_raises.min(3),
        multiway: active >= 3,
        position,
        depth: depth_band(effective),
        texture: texture(state.board()),
        size,
    }
}

impl<'a, B: Bucketer> Observer<'a, B> {
    pub fn new(bp: &'a Blueprint<B>) -> Observer<'a, B> {
        // One hand of each class, its class (abstract_game's numbering, which
        // PREFLOP_STRENGTH follows) and the blueprint's own preflop bucket for it.
        let mut class_id = [(0usize, 0usize); PREFLOP_CLASSES];
        let mut seen = [false; PREFLOP_CLASSES];
        for i in 0..NUM_COMBOS {
            let hole = combo_cards(i);
            let c = preflop_class(hole) as usize;
            if !seen[c] {
                seen[c] = true;
                let id = bp.game().bucketer().bucket(hole, &[]) as usize;
                assert!(id < PREFLOP_CLASSES, "169 preflop buckets");
                class_id[c] = (c, id);
            }
        }
        let mut order: Vec<usize> = (0..PREFLOP_CLASSES).collect();
        order.sort_by(|&a, &b| PREFLOP_STRENGTH[a].total_cmp(&PREFLOP_STRENGTH[b]).then(a.cmp(&b)));
        let mut id_of_rank = [0u16; PREFLOP_CLASSES];
        let mut rank_of_id = [u16::MAX; PREFLOP_CLASSES];
        for (r, &c) in order.iter().enumerate() {
            let id = class_id[c].1;
            id_of_rank[r] = id as u16;
            rank_of_id[id] = r as u16;
        }
        assert!(rank_of_id.iter().all(|&r| r != u16::MAX), "each class its own bucket");
        Observer {
            bp,
            id_of_rank,
            rank_of_id,
            row: Vec::new(),
            sigma: Vec::new(),
            kinds: Vec::new(),
        }
    }

    /// The bucket of `hole` on `board` in strength order.
    #[inline]
    pub fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u16 {
        if board.is_empty() {
            self.rank_of_id[self.bp.game().bucketer().bucket(hole, &[]) as usize]
        } else {
            self.bp.game().bucketer().bucket(hole, board) as u16
        }
    }

    /// What seat `me` saw of seat `opp` in the finished heads-up hand `state`.
    pub fn observe(&mut self, state: &State, me: usize, opp: usize, obs: &mut HandObs) -> ObserveInfo {
        obs.clear();
        let mut info = ObserveInfo::default();
        let config = Config::new(
            state.starting_stacks(),
            state.small_blind(),
            state.big_blind(),
            state.ante(),
            state.button(),
        )
        .expect("the hand started from a valid table");
        let mut replay = State::new(&config, *state.deal()).expect("the hand's own deal");
        let bucketer = self.bp.game().bucketer();
        let mut streets_seen = [false; 4];
        let mut we_aggressive = false;
        for m in state.history() {
            if m.seat as usize == me && matches!(m.action, Action::RaiseTo(_)) {
                we_aggressive = true;
            }
            if m.seat as usize == opp {
                info.decisions += 1;
                let public = PublicState::new(&replay);
                match self.bp.read_action_edge(&public, m.action) {
                    None => info.off_tree += 1,
                    Some((at, taken)) => {
                        let edges = self.bp.game().tree().edges(at);
                        if edges.len() < 2 {
                            info.forced += 1;
                        } else {
                            self.kinds.clear();
                            let mut raises: Vec<(u32, usize)> = edges
                                .iter()
                                .enumerate()
                                .filter_map(|(i, e)| match e.action {
                                    Action::RaiseTo(x) => Some((x, i)),
                                    _ => None,
                                })
                                .collect();
                            raises.sort();
                            let count = raises.len() as u8;
                            for (i, e) in edges.iter().enumerate() {
                                self.kinds.push(match e.action {
                                    Action::Fold => ActionKind::Fold,
                                    Action::Check | Action::Call => ActionKind::Passive,
                                    Action::RaiseTo(_) => ActionKind::Raise {
                                        index: raises.iter().position(|&(_, j)| j == i).unwrap() as u8,
                                        count,
                                    },
                                });
                            }
                            let street = replay.street();
                            let nb = bucketer.num_buckets(street) as usize;
                            let na = edges.len();
                            self.row.resize(na, 0.0);
                            self.sigma.clear();
                            for r in 0..nb {
                                let b = if street.index() == 0 { self.id_of_rank[r] as u64 } else { r as u64 };
                                self.bp.strategy_into(at, b, &mut self.row);
                                self.sigma.extend(self.row.iter().map(|&p| p as f32));
                            }
                            let situation = situation_of(&replay, Format::HeadsUp);
                            obs.push_decision(situation, &self.kinds, taken, &self.sigma);
                            streets_seen[street.index()] = true;
                        }
                    }
                }
            }
            replay.apply(m.action).expect("the history is legal");
        }
        // Every hand the opponent could hold, as the observer saw the cards.
        let board = state.board();
        let mut known = 0u64;
        for &c in state.hole_cards(me).iter().chain(board) {
            known |= 1 << c;
        }
        let shown_cards = {
            let showdown = state.is_terminal() && state.active_mask().count_ones() >= 2;
            (showdown && !state.is_folded(opp)).then(|| state.hole_cards(opp))
        };
        if !obs.decisions.is_empty() || shown_cards.is_some() {
            for i in 0..NUM_COMBOS {
                let cards = combo_cards(i);
                if known & (1 << cards[0] | 1 << cards[1]) != 0 {
                    continue;
                }
                let mut bucket = [0u16; 4];
                for (s, seen) in streets_seen.iter().enumerate() {
                    if *seen {
                        bucket[s] = self.bucket(cards, &board[..nlhe::Street::ALL[s].board_len()]);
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
        let we_shown = state.is_terminal() && state.active_mask().count_ones() >= 2 && !state.is_folded(me);
        obs.image = ImageObs {
            we_aggressive,
            we_shown_after_bet: (we_shown && we_aggressive).then(|| {
                let street = state.street();
                let nb = bucketer.num_buckets(street) as usize;
                let b = self.bucket(state.hole_cards(me), board) as usize;
                2 * b >= nb
            }),
        };
        obs.board.extend_from_slice(board);
        info
    }
}

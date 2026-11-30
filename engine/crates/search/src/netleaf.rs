//! Leaf values from a value network (Phase 9, `docs/research/runs/phase9/README.md`): what
//! the depth-limited flop calls at its leaves with `Settings::leaf_source` `fnet` or `tnet`
//! in place of the leaf tables.
//!
//! A query is a public belief state at a leaf: the board, the pot there, the chips behind,
//! and both players' ranges over the 1,326 combos (player 0 out of position). The answer is
//! each combo's **counterfactual value** for both players (`valuenet`'s definition): what
//! the combo wins over the rest of the hand as a share of the leaf's pot less one half,
//! summed over the other player's range normalized to 1, combos that share a card with it
//! left out of the sum. [`value_at_leaf`] turns one into the flop solver's units.
//!
//! [`NetLeaves`] answers from a network: directly when the network sits where the query
//! is (F at the end of the flop), or averaged over the next card when it sits one card
//! later (T at the end of the flop, R at the end of the turn): for each card `c` not on the
//! board, the network's values with the combos holding `c` taken out of both ranges, then
//!
//! ```text
//! cv(h) = sum over c not in h of  R_c / (N R) * cv_c(h)
//! ```
//!
//! with `R` the other player's range in all, `R_c` without the combos holding `c`, and `N`
//! the cards a pair of combos that share no card can still see (45 after a flop, 44 after a
//! turn). That is exact: each pair of combos meets each of its `N` cards with chance `1/N`.

use std::sync::Arc;

use nlhe::Card;

use crate::cards::{blocked, combo_cards, NUM_COMBOS};

/// One public belief state at a leaf.
#[derive(Clone, Debug)]
pub struct LeafQuery<'a> {
    pub board: &'a [Card],
    /// The pot at the leaf (chips) and what each player has behind there (the smaller
    /// stack).
    pub pot: f64,
    pub behind: f64,
    /// Both players' ranges over the 1,326 combos, any scale (0 the out-of-position
    /// player).
    pub ranges: [&'a [f64]; 2],
}

impl LeafQuery<'_> {
    /// The pot as a share of all the chips in play (the pot and both stacks behind).
    pub fn pot_share(&self) -> f64 {
        self.pot / (self.pot + 2.0 * self.behind)
    }
}

/// Something that values leaves: a network, or (in the tests) exact solves.
pub trait LeafNet: Send + Sync {
    /// Both players' counterfactual values (1,326 each, 0 for combos that share a board
    /// card) for each query.
    fn values(&self, queries: &[LeafQuery<'_>]) -> Vec<[Vec<f64>; 2]>;
    /// How many board cards a query has (3 at the end of the flop).
    fn board_cards(&self) -> usize;
    /// A short name for reports.
    fn name(&self) -> String;
}

/// The flop solver's value of a leaf for one combo: `met * start_pot / 2 + leaf_pot *
/// opp_total * cv`, with `met` the opposing reach the combo can meet, `start_pot` the pot
/// at the start of the street, `leaf_pot` the pot at the leaf, `opp_total` the opposing
/// reach in all and `cv` the combo's counterfactual value. (The leaf's chips in the
/// solver's units: `-x met + leaf_pot * share`, `x` what each put in on the street.)
#[inline]
pub fn value_at_leaf(met: f64, start_pot: f64, leaf_pot: f64, opp_total: f64, cv: f64) -> f64 {
    met * start_pot / 2.0 + leaf_pot * opp_total * cv
}

/// A network's answers ([`valuenet::Net::evaluate`]), directly or averaged over the next
/// card.
pub struct NetLeaves {
    pub net: Arc<valuenet::Net>,
    /// The board cards a query has: the network's, or one fewer.
    pub query_cards: usize,
}

impl NetLeaves {
    /// The network at the leaves of a street whose leaves have `query_cards` board cards:
    /// the network's own or one fewer (then averaged over the next card).
    pub fn new(net: Arc<valuenet::Net>, query_cards: usize) -> Result<NetLeaves, String> {
        let own = net.header.kind.board_cards();
        if own != query_cards && own != query_cards + 1 {
            return Err(format!(
                "a {} network has {own} board cards: it can't value leaves with {query_cards}",
                net.header.kind.name()
            ));
        }
        Ok(NetLeaves { net, query_cards })
    }

    /// Loads a network file for leaves with `query_cards` board cards.
    pub fn load(path: &std::path::Path, query_cards: usize) -> Result<NetLeaves, String> {
        let net = valuenet::Net::load(path).map_err(|e| e.to_string())?;
        NetLeaves::new(Arc::new(net), query_cards)
    }

    fn direct(&self, queries: &[LeafQuery<'_>]) -> Vec<[Vec<f64>; 2]> {
        let ranges: Vec<[Vec<f32>; 2]> = queries.iter().map(|q| q.ranges.map(scaled)).collect();
        let boards: Vec<Vec<u8>> = queries.iter().map(|q| q.board.to_vec()).collect();
        let states: Vec<valuenet::State<'_>> = queries
            .iter()
            .zip(&ranges)
            .zip(&boards)
            .map(|((q, r), b)| valuenet::State {
                board: b,
                pot_share: q.pot_share() as f32,
                ranges: [&r[0], &r[1]],
            })
            .collect();
        self.net
            .evaluate(&states)
            .into_iter()
            .map(|v| v.map(|p| p.into_iter().map(|x| x as f64).collect()))
            .collect()
    }

    fn by_next_card(&self, queries: &[LeafQuery<'_>]) -> Vec<[Vec<f64>; 2]> {
        // Every (query, card) as one state, in one batch.
        struct Item {
            board: Vec<u8>,
            ranges: [Vec<f32>; 2],
            pot_share: f32,
        }
        let mut items = Vec::new();
        let mut cards_of: Vec<Vec<u8>> = Vec::new();
        for q in queries {
            let mask = crate::cards::card_mask(q.board);
            let cards: Vec<u8> = (0..52u8).filter(|c| mask & (1 << c) == 0).collect();
            let base = q.ranges.map(scaled);
            for &c in &cards {
                let m = 1u64 << c;
                let ranges = base.clone().map(|mut r| {
                    for (h, x) in r.iter_mut().enumerate() {
                        if blocked(h, m) {
                            *x = 0.0;
                        }
                    }
                    r
                });
                let mut board = q.board.to_vec();
                board.push(c);
                items.push(Item {
                    board,
                    ranges,
                    pot_share: q.pot_share() as f32,
                });
            }
            cards_of.push(cards);
        }
        let states: Vec<valuenet::State<'_>> = items
            .iter()
            .map(|it| valuenet::State {
                board: &it.board,
                pot_share: it.pot_share,
                ranges: [&it.ranges[0], &it.ranges[1]],
            })
            .collect();
        let out = self.net.evaluate(&states);
        let mut at = 0;
        queries
            .iter()
            .zip(&cards_of)
            .map(|(q, cards)| {
                let per_card: Vec<[Vec<f64>; 2]> = out[at..at + cards.len()]
                    .iter()
                    .map(|v| v.clone().map(|p| p.into_iter().map(|x| x as f64).collect()))
                    .collect();
                at += cards.len();
                average_over_next_card(q.board.len(), q.ranges, cards, &per_card)
            })
            .collect()
    }
}

/// The counterfactual values of a state from those after each next card (the module
/// documentation's sum): `per_card[k]` are both players' values (1,326 each) with
/// `cards[k]` dealt and the combos holding it out of both ranges, `ranges` both players'
/// ranges before it (any scale), `board_len` the board cards before it. Every card not on
/// the board must be in `cards`.
pub fn average_over_next_card(
    board_len: usize,
    ranges: [&[f64]; 2],
    cards: &[Card],
    per_card: &[[Vec<f64>; 2]],
) -> [Vec<f64>; 2] {
    assert_eq!(cards.len(), 52 - board_len, "every card not on the board");
    assert_eq!(cards.len(), per_card.len());
    let seen = (52 - board_len - 4) as f64;
    let mut cv = [vec![0.0; NUM_COMBOS], vec![0.0; NUM_COMBOS]];
    for (player, acc) in cv.iter_mut().enumerate() {
        let opp = ranges[1 - player];
        let total: f64 = opp.iter().sum();
        if total <= 0.0 {
            continue;
        }
        for (&c, values) in cards.iter().zip(per_card) {
            let m = 1u64 << c;
            let without: f64 = (0..NUM_COMBOS)
                .filter(|&h| !blocked(h, m))
                .map(|h| opp[h])
                .sum();
            let w = without / (seen * total);
            for (h, a) in acc.iter_mut().enumerate() {
                if !blocked(h, m) {
                    *a += w * values[player][h];
                }
            }
        }
    }
    cv
}

/// A range scaled to a largest weight of 1, as f32 (so tiny reaches don't round to 0).
fn scaled(r: &[f64]) -> Vec<f32> {
    let max = r.iter().cloned().fold(0.0, f64::max);
    if max <= 0.0 {
        return vec![0.0; r.len()];
    }
    r.iter().map(|&x| (x / max) as f32).collect()
}

impl LeafNet for NetLeaves {
    fn values(&self, queries: &[LeafQuery<'_>]) -> Vec<[Vec<f64>; 2]> {
        if queries.is_empty() {
            return Vec::new();
        }
        for q in queries {
            assert_eq!(q.board.len(), self.query_cards, "a leaf's board");
        }
        if self.net.header.kind.board_cards() == self.query_cards {
            self.direct(queries)
        } else {
            self.by_next_card(queries)
        }
    }

    fn board_cards(&self) -> usize {
        self.query_cards
    }

    fn name(&self) -> String {
        format!(
            "{} {:?}{}",
            self.net.header.kind.name(),
            self.net.header.hidden,
            if self.net.header.kind.board_cards() == self.query_cards {
                ""
            } else {
                " over the next card"
            }
        )
    }
}

/// Each combo's counterfactual value from its chips at the root of a solve (as
/// `subgame::exploit::root_values` gives them: the starting pot counted as nobody's, summed
/// over the other player's weights `opp`): `(v - met * pot / 2) / (pot * total)`, `met` the
/// other player's weight the combo can meet and `total` its weight in all. `mine` and
/// `opp` are the two players' combos (lbr indices); the result is in `mine`'s order.
pub fn counterfactual_values(
    v: &[f64],
    mine: &[usize],
    opp: &[usize],
    opp_weights: &[f64],
    pot: f64,
) -> Vec<f64> {
    let total: f64 = opp_weights.iter().sum();
    let mut with = [0.0f64; 52];
    let mut by_combo = vec![0.0f64; NUM_COMBOS];
    for (&c, &w) in opp.iter().zip(opp_weights) {
        let [a, b] = combo_cards(c);
        with[a as usize] += w;
        with[b as usize] += w;
        by_combo[c] = w;
    }
    mine.iter()
        .zip(v)
        .map(|(&c, &x)| {
            let [a, b] = combo_cards(c);
            let met = total - with[a as usize] - with[b as usize] + by_combo[c];
            if total > 0.0 {
                (x - met * pot / 2.0) / (pot * total)
            } else {
                0.0
            }
        })
        .collect()
}

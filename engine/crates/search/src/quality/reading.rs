//! Check B: how well the searcher guesses the others' cards. The weight its ranges give a live
//! opponent's real hand at the start of a street, against a blind guess (every hand alike), in
//! bits: 0 is no better than blind, below 0 is worse.

use std::sync::Arc;

use abstract_game::Bucketer;
use blueprint::TableBlueprint;
use lbr::PublicState;
use nlhe::{Action, Card, State, Street};
use rayon::prelude::*;

use super::hands::{file_action, play, Played, Table, COPIES, HERO};
use super::Mean;
use crate::cards::{blocked, card_mask, mix, NUM_COMBOS};
use crate::grow::{self, Note};
use crate::six::Search6;
use crate::table::TableRanges;

/// The streets a guess is asked for.
pub const STREETS: [Street; 3] = [Street::Flop, Street::Turn, Street::River];

/// A hand the range gives no weight counts as this many bits under blind (the audit's rule).
const LEAST: f64 = -10.0;

/// Deals played at once; a table stops only between two of these.
const BLOCK: u64 = 8;

/// Hands a searcher that remembers players ([`crate::grow`]) sits with them before new ones come,
/// as in the exam. The deals of a table are its sessions' hands in order.
pub const SESSION: u64 = 300;

/// The bits of `weights` for `hand` on `board`: the base-2 logarithm of its weight over the mean
/// weight of the hands the board leaves.
pub fn bits(weights: &[f64], hand: [Card; 2], board: &[Card]) -> f64 {
    let mask = card_mask(board);
    let open = || (0..NUM_COMBOS).filter(|&c| !blocked(c, mask));
    let total: f64 = open().map(|c| weights[c]).sum();
    let weight = weights[lbr::combo_index(hand[0], hand[1])];
    match total > 0.0 {
        true => (weight * open().count() as f64 / total).log2().max(LEAST),
        false => 0.0,
    }
}

/// The sum of the bits, and the looks behind it, of one deal at one street.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Looks {
    pub bits: f64,
    pub looks: u32,
    /// Of them, hands the solves leave out (under the prune).
    pub out: u32,
    /// Somebody limped in the deal: just called the big blind before any raise.
    pub limped: bool,
}

/// One table: by reader (the plain file, then each searcher), by street, a deal at a time.
pub struct TableLooks {
    pub table: &'static str,
    pub deals: u64,
    /// `[reader][street]`.
    pub by_reader: Vec<[Vec<Looks>; 3]>,
    /// The limps of the others in these deals, and how many of them the file's tree has no room
    /// for and reads as the smallest open (repair 3 of the plan).
    pub limps: u64,
    pub limps_as_raises: u64,
}

/// The limps of the players other than the hero in `hand`, and those among them that the file
/// reads as a raise: its decision point there has no call.
fn limps<B: Bucketer + Sync + Send>(file: &TableBlueprint<B>, hand: &Played) -> (u64, u64) {
    let (mut all, mut raises) = (0, 0);
    for (state, action) in &hand.moves {
        let limp = state.street() == Street::Preflop
            && *action == Action::Call
            && state.max_bet() == state.big_blind();
        if limp && state.current_player() != Some(HERO) {
            all += 1;
            let menu = file.menu_actions(&PublicState::new(state));
            raises += menu.is_some_and(|m| !m.contains(&Action::Call)) as u64;
        }
    }
    (all, raises)
}

fn look(ranges: &TableRanges, state: &State, prune: f64) -> Looks {
    let mut looks = Looks::default();
    for seat in (0..state.num_players()).filter(|&s| s != HERO && !state.is_folded(s)) {
        let (weights, hand) = (ranges.seat(seat), state.hole_cards(seat));
        let most = weights.iter().copied().fold(0.0, f64::max);
        looks.bits += bits(weights, hand, state.board());
        looks.looks += 1;
        let weight = ranges.weight(seat, hand);
        looks.out += (weight <= 0.0 || weight < prune * most) as u32;
    }
    looks
}

/// The plain file's ranges at the start of `street`: every action read by the file.
fn plain<B: Bucketer + Sync + Send>(file: &TableBlueprint<B>, hand: &Played, street: Street) -> TableRanges {
    let mut ranges = TableRanges::uniform(file.game().players());
    let mut board: &[Card] = &[];
    for (state, action) in &hand.moves {
        if state.street() >= street {
            board = state.board();
            break;
        }
        ranges.update(&PublicState::new(state), *action, file);
    }
    ranges.remove_cards(board);
    ranges
}

/// What every seat's actions in the finished `hand` say about it ([`grow::evidence`]), the cards of
/// a showdown known.
fn evidence<B: Bucketer + Sync + Send>(file: &TableBlueprint<B>, hand: &Played) -> Vec<f64> {
    let (state, action) = hand.moves.last().expect("somebody acts in every hand");
    let mut end = state.clone();
    end.apply(*action).expect("it was played");
    let showdown = end.active_mask().count_ones() >= 2;
    let shown = |s: usize| (showdown && !end.is_folded(s)).then(|| end.hole_cards(s));
    grow::evidence(&PublicState::new(&end), end.history().len(), file, &shown)
}

/// Deals at `table` from the stream `seed` until `wanted[s]` of them have reached street `s` with
/// the hero in, for each of [`STREETS`] (or `most` are played), read by the file and by every
/// searcher. The file plays the hero. A street with enough isn't looked at any more: a guess on the
/// river needs the solves of a flop and a turn with three or more, one on the flop needs none
/// ([`Search6::reading_others`] leaves out the ones that only read the hero).
pub fn read_table<B: Bucketer + Sync + Send + 'static>(
    file: &Arc<TableBlueprint<B>>,
    agents: &[Search6<B>],
    table: &Table,
    seed: u64,
    wanted: [usize; 3],
    most: u64,
) -> TableLooks {
    let quick: Vec<Option<Search6<B>>> = agents.iter().map(Search6::reading_others).collect();
    let readers = agents.len() + 1;
    let stream = mix(mix(seed) ^ table.name.bytes().fold(11, |h, b| h * 31 + b as u64));
    let mut out = TableLooks {
        table: table.name,
        deals: 0,
        by_reader: (0..readers).map(|_| Default::default()).collect(),
        limps: 0,
        limps_as_raises: 0,
    };
    let remember = agents.iter().any(|a| a.settings.two.grow.is_some());
    let mut notes = vec![vec![Note::default(); file.game().players()]; agents.len()];
    loop {
        let short: [bool; 3] = std::array::from_fn(|s| out.by_reader[0][s].len() < wanted[s]);
        if !short.contains(&true) || out.deals >= most {
            return out;
        }
        let from = out.deals;
        let block = || (0..BLOCK as usize).into_par_iter().with_max_len(1);
        let deal = |k: usize| {
            let hand = play(file, table, stream, from + k as u64, &mut |s, u| file_action(file, s, u));
            let evidence = if remember { evidence(file, &hand) } else { Vec::new() };
            (hand, evidence)
        };
        let hands: Vec<_> = block().map(deal).collect();
        // What each searcher that remembers players knows of them before each of the hands.
        let known: Vec<Vec<Option<Search6<B>>>> = hands.iter().enumerate().map(|(k, (_, evidence))| {
            let mut one = |((agent, quick), notes): ((&Search6<B>, &Option<Search6<B>>), &mut Vec<Note>)| {
                let grow = agent.settings.two.grow?;
                if (from + k as u64).is_multiple_of(SESSION) {
                    notes.fill(Note::default());
                }
                let knowing = quick.as_ref().unwrap_or(agent).knowing(notes.iter().map(|n| n.base(&grow)).collect());
                notes.iter_mut().zip(evidence).for_each(|(n, &e)| n.learn(&grow, e));
                Some(knowing)
            };
            agents.iter().zip(&quick).zip(&mut notes).map(&mut one).collect()
        }).collect();
        let one = |k: usize| {
            let hand = &hands[k].0;
            let limps = limps(file, hand);
            let by_street = std::array::from_fn::<_, 3, _>(|s| {
                let street = STREETS[s];
                let state = hand.start_of(street).filter(|_| short[s])?;
                let public = PublicState::new(state);
                let hole = state.hole_cards(HERO);
                let mut looks = vec![look(&plain(file, hand, street), state, 0.001)];
                for ((agent, quick), known) in agents.iter().zip(&quick).zip(&known[k]) {
                    let agent = known.as_ref().or(quick.as_ref()).unwrap_or(agent);
                    let ranges = agent.start_ranges_for(&public, street, HERO, hole);
                    // With a blind share the ranges come cut already and are taken whole.
                    let two = &agent.settings.two;
                    let cut = if two.guesses() { 0.0 } else { two.prune };
                    looks.push(look(&ranges, state, cut));
                }
                looks.iter_mut().for_each(|l| l.limped = limps.0 > 0);
                Some(looks)
            });
            (limps, by_street)
        };
        let block: Vec<_> = block().map(one).collect();
        out.deals += BLOCK;
        for (limps, deal) in block {
            out.limps += limps.0;
            out.limps_as_raises += limps.1;
            for (s, looks) in deal.into_iter().enumerate() {
                for (r, l) in looks.into_iter().flatten().enumerate() {
                    out.by_reader[r][s].push(l);
                }
            }
        }
    }
}

impl TableLooks {
    /// The same looks in limped pots alone.
    pub fn limped(&self) -> TableLooks {
        let only = |looks: &Vec<Looks>| looks.iter().copied().filter(|l| l.limped).collect();
        TableLooks {
            by_reader: self.by_reader.iter().map(|r| std::array::from_fn(|s| only(&r[s]))).collect(),
            ..*self
        }
    }

    /// The hands of the street with the fewest.
    pub fn hands(&self) -> usize {
        self.by_reader[0].iter().map(Vec::len).min().unwrap_or(0)
    }

    /// The mean bits a look of `reader` (0 the plain file, then the searchers) at street `s`.
    pub fn mean(&self, reader: usize, s: usize) -> Mean {
        let looks = &self.by_reader[reader][s];
        Mean::ratio(looks.iter().map(|l| (l.bits, l.looks as f64)))
    }

    /// `reader`'s mean less `other`'s, on the same looks.
    pub fn gain(&self, reader: usize, other: usize, s: usize) -> Mean {
        let pairs = self.by_reader[reader][s].iter().zip(&self.by_reader[other][s]);
        Mean::ratio(pairs.map(|(a, b)| (a.bits - b.bits, a.looks as f64)))
    }

    /// The share of the real hands `reader`'s solves would leave out.
    pub fn out(&self, reader: usize, s: usize) -> f64 {
        let looks = &self.by_reader[reader][s];
        let (out, all) = looks.iter().fold((0, 0), |(o, n), l| (o + l.out, n + l.looks));
        out as f64 / all.max(1) as f64
    }

    /// Bar B at this table for `reader`, by street: not clearly worse than blind; and among
    /// copies, 80% of the plain file's score kept too.
    pub fn passes(&self, reader: usize) -> [bool; 3] {
        std::array::from_fn(|s| {
            let m = self.mean(reader, s);
            let kept = self.table != COPIES || m.mean >= KEPT * self.mean(0, s).mean;
            m.mean + 2.0 * m.se >= 0.0 && kept
        })
    }
}

/// The share of the plain reading's score to keep among copies (PLAN.md, bar B).
pub const KEPT: f64 = 0.8;

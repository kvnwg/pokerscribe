//! The range check at a table (ROADMAP 4.1 item 3, `search table-ranges`): how often a seat's
//! real hand is out of the range the blueprint's probabilities give it at a street's start,
//! without a range floor and with one ([`crate::floor`], [`RangeFloor`]), and what a floor
//! costs a two-player turn or river solve in time.
//!
//! Hands are played in the arena: one seat by a test bot (`arena::bots`, or the blueprint
//! itself as a control), the others by the blueprint, the bot's seat and the button going
//! round the table. Every seat's range is replayed from the betting with the blueprint as the
//! model for everyone ([`ranges_at_with`]), as a search reads its opponents. At the start of
//! each street someone acts on (the flop, the turn, the river), each seat still in is looked
//! at once per setting (no floor, then each floor share): is its real hand at weight 0, is it
//! out of the solve (under the prune line without a floor, `Settings::prune` of the range's
//! largest weight; at weight 0 with one, as the solve then takes the range whole), and the
//! share of the range's weight on combos lighter than it. Nothing here searches: only the
//! timing solves ([`time_spot`]) run the solver, on pots of two at the turn and the river.

use std::sync::Arc;

use abstract_game::Bucketer;
use arena::{play_hand, Agent, Player};
use blueprint::TableBlueprint;
use lbr::PublicState;
use nlhe::{Action, Chips, Config, Deal, State, Street};
use rayon::prelude::*;
use serde::Serialize;

use crate::cards::{blocked, card_mask, combo_index, NUM_COMBOS};
use crate::real::{board_at, config, rebuild, street_start};
use crate::solve::{solve_street, Inputs, Settings, SolveError};
use crate::street::{player_of, pot_seats};
use crate::table::{ranges_at_with, ActionModel, RangeFloor};

/// The streets looked at, in this order.
pub const STREETS: [Street; 3] = [Street::Flop, Street::Turn, Street::River];

/// What the check plays and looks at.
#[derive(Clone, Debug)]
pub struct Check {
    /// Hands per bot.
    pub hands: u64,
    pub seed: u64,
    /// The floor shares tried, besides no floor.
    pub floors: Vec<f64>,
    /// The solve's prune (`Settings::prune`): the line without a floor, and the prune before
    /// one.
    pub prune: f64,
    /// Pots of two kept per bot and street (the turn, the river) for [`time_spot`].
    pub spots: usize,
}

/// The looks at one kind of seat on one street under one setting.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize)]
pub struct Count {
    /// Seats looked at: still in at the street's start, the street played.
    pub looks: u64,
    /// The real hand at weight 0.
    pub zero: u64,
    /// The real hand out of the solve: under the prune line or at 0 without a floor, at 0
    /// with one.
    pub out_of_solve: u64,
    /// The sum over looks of the share of the range's weight on combos lighter than the real
    /// hand (0 at the bottom of the range).
    pub weight_below: f64,
}

impl Count {
    fn add(&mut self, other: &Count) {
        self.looks += other.looks;
        self.zero += other.zero;
        self.out_of_solve += other.out_of_solve;
        self.weight_below += other.weight_below;
    }
}

/// A pot of two at the start of the turn or the river, for [`time_spot`].
#[derive(Clone, Debug)]
pub struct Spot {
    /// The hand's final state (every card, the whole betting).
    pub state: State,
    pub street: Street,
    /// The bot's seat: the opponent when it is in the pot.
    pub bot_seat: usize,
    pub hand: u64,
}

/// One bot's check.
#[derive(Clone, Debug)]
pub struct BotCheck {
    pub bot: String,
    /// `[seat kind][street][setting]`: seat kind 0 the bot's, 1 the blueprint's; streets as
    /// [`STREETS`]; setting 0 no floor, then `Check::floors` in order.
    pub counts: Vec<[Vec<Count>; 3]>,
    /// Up to `Check::spots` pots of two per street (turn, river), by hand.
    pub spots: [Vec<Spot>; 2],
}

/// The table every hand is played at: `players` seats of `stack_bb` big blinds (blinds 50
/// and 100), the button in seat `button`.
pub fn table(players: usize, stack_bb: u32, button: usize) -> Config {
    let stacks = vec![stack_bb as Chips * 100; players];
    Config::new(&stacks, 50, 100, 0, button).expect("a table")
}

/// The check for `bot` against `bp` in the other seats ([`blueprint::seat::answering_agent`]
/// is `seated`): the same deals and seats for every bot with the same `check.seed`.
pub fn run<B>(bp: &Arc<TableBlueprint<B>>, seated: &Agent, bot: &Agent, check: &Check) -> BotCheck
where
    B: Bucketer + Send + Sync + 'static,
{
    let settings = 1 + check.floors.len();
    let empty = || -> [Vec<Count>; 3] { std::array::from_fn(|_| vec![Count::default(); settings]) };
    let hands: Vec<_> = (0..check.hands)
        .into_par_iter()
        .map(|h| one_hand(bp, seated, bot, check, h))
        .collect();
    let mut counts = vec![empty(), empty()];
    let mut spots: [Vec<Spot>; 2] = [Vec::new(), Vec::new()];
    for (c, s) in hands {
        for kind in 0..2 {
            for k in 0..3 {
                for j in 0..settings {
                    counts[kind][k][j].add(&c[kind][k][j]);
                }
            }
        }
        for spot in s {
            let k = if spot.street == Street::Turn { 0 } else { 1 };
            if spots[k].len() < check.spots {
                spots[k].push(spot);
            }
        }
    }
    BotCheck {
        bot: bot.name().to_string(),
        counts,
        spots,
    }
}

type HandCounts = [[Vec<Count>; 3]; 2];

fn one_hand<B>(
    bp: &Arc<TableBlueprint<B>>,
    seated: &Agent,
    bot: &Agent,
    check: &Check,
    h: u64,
) -> (HandCounts, Vec<Spot>)
where
    B: Bucketer + Send + Sync + 'static,
{
    let players = bp.game().players();
    let bot_seat = (h % players as u64) as usize;
    let button = ((h / players as u64) % players as u64) as usize;
    let s = check.seed.wrapping_mul(1_000_003).wrapping_add(h);
    let deal = Deal::from_seed(s, players, button);
    let seeds: Vec<u64> = (0..players as u64).map(|k| s ^ ((k + 1) << 48)).collect();
    let mut seats: Vec<Box<dyn Player>> = (0..players)
        .map(|k| {
            if k == bot_seat {
                bot.player()
            } else {
                seated.player()
            }
        })
        .collect();
    let cfg = table(players, bp.game().stack_bb(), button);
    let state = play_hand(&cfg, deal, &mut seats, &seeds)
        .expect("a deal from a seed is legal")
        .state;
    let settings = 1 + check.floors.len();
    let mut counts: HandCounts =
        std::array::from_fn(|_| std::array::from_fn(|_| vec![Count::default(); settings]));
    let mut spots = Vec::new();
    let public = PublicState::new(&state);
    let history = public.history();
    let model = |_: Street, _: usize| &**bp as &dyn ActionModel;
    for (k, street) in STREETS.into_iter().enumerate() {
        if !history.iter().any(|m| m.street == street) {
            continue;
        }
        let len = street_start(history, street);
        let mut folded = vec![false; players];
        for m in &history[..len] {
            if m.action == Action::Fold {
                folded[m.seat as usize] = true;
            }
        }
        let live: Vec<usize> = (0..players).filter(|&s| !folded[s]).collect();
        let mask = card_mask(board_at(public.board(), street));
        let floors = std::iter::once(None).chain(check.floors.iter().map(|&share| {
            Some(RangeFloor {
                share,
                prune: check.prune,
                seats: (0..players).collect(),
            })
        }));
        for (j, floor) in floors.enumerate() {
            let r = ranges_at_with(&public, street, model, floor.as_ref());
            for &seat in &live {
                let w = r.ranges.seat(seat);
                let hole = state.hole_cards(seat);
                let c = combo_index(hole[0], hole[1]);
                let max = (0..NUM_COMBOS)
                    .filter(|&x| !blocked(x, mask))
                    .map(|x| w[x])
                    .fold(0.0, f64::max);
                let total: f64 = w.iter().sum();
                let lighter: f64 = w.iter().filter(|&&x| x < w[c]).sum();
                let n = &mut counts[usize::from(seat != bot_seat)][k][j];
                n.looks += 1;
                n.zero += u64::from(w[c] == 0.0);
                let out = w[c] == 0.0 || (floor.is_none() && w[c] < check.prune * max);
                n.out_of_solve += u64::from(out);
                n.weight_below += if total > 0.0 { lighter / total } else { 0.0 };
            }
        }
        if k > 0 && live.len() == 2 {
            spots.push(Spot {
                state: state.clone(),
                street,
                bot_seat,
                hand: h,
            });
        }
    }
    (counts, spots)
}

/// One timing solve of a pot of two.
#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct SpotTime {
    pub ms: f64,
    pub iterations: u32,
    /// The combos the solve took for the searcher and for its opponent.
    pub searcher_combos: usize,
    pub opponent_combos: usize,
}

/// Solves `spot`'s street from its start as a search would, two players, no leaf tables
/// (the turn and the river need none): the searcher is the seat in the pot that is not the
/// bot's (the player out of position when the bot isn't in it), the ranges are the
/// blueprint's replay, and with `share` the opponent's range is floored ([`RangeFloor`] at
/// `settings.prune`) and the solve takes it whole (`Settings::range_floor`).
pub fn time_spot<B>(
    bp: &TableBlueprint<B>,
    spot: &Spot,
    share: Option<f64>,
    settings: &Settings,
) -> Result<SpotTime, SolveError>
where
    B: Bucketer + Sync,
{
    let public = PublicState::new(&spot.state);
    let history = public.history();
    let board = board_at(public.board(), spot.street);
    let len = street_start(history, spot.street);
    let start = rebuild(&config(&public), &history[..len], board);
    let seats = pot_seats(&start);
    let searcher = match seats.iter().position(|&s| s == spot.bot_seat) {
        Some(p) => 1 - p,
        None => 0,
    };
    debug_assert_eq!(player_of(&start, seats[searcher]), searcher);
    let floor = share.map(|f| RangeFloor {
        share: f,
        prune: settings.prune,
        seats: vec![seats[1 - searcher]],
    });
    let model = |_: Street, _: usize| bp as &dyn ActionModel;
    let r = ranges_at_with(&public, spot.street, model, floor.as_ref());
    let inputs = Inputs {
        start: &start,
        board,
        weights: [r.ranges.seat(seats[0]), r.ranges.seat(seats[1])],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher,
    };
    let settings = Settings {
        range_floor: share,
        ..settings.clone()
    };
    let solved = solve_street(bp, None, bp.game().menus(), &settings, &inputs, None)?;
    Ok(SpotTime {
        ms: solved.ms,
        iterations: solved.iterations,
        searcher_combos: solved.combos[searcher].len(),
        opponent_combos: solved.combos[1 - searcher].len(),
    })
}

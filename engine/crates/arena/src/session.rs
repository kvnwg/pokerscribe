//! Sessions: the same six players stay together for a number of hands, then a new table comes.
//!
//! A session puts one *arm* (an agent being measured) at a table of five others that
//! `table(session)` makes, and plays [`SessionConfig::hands`] hands. Every arm plays every
//! session against the same five, with the same cards and the same private random numbers, so
//! the arms differ only by their own play. The players move round the seats, one seat a hand
//! (the button is seat 0, as in a match), and keep their number ([`crate::View::player_id`]):
//! 0 for the arm, 1 to 5 for the others.
//!
//! Every session starts with new players, told so by [`crate::Player::begin_session`], so
//! nothing is carried from one session to the next and the result doesn't depend on the number
//! of threads. The session is the unit for a standard error: the hands inside one share their
//! opponents and whatever the arm has learned.
//!
//! Every hand is a fresh deck. Replaying each deck from all six seats, as a match does, was
//! tried here and gave the difference between two arms no smaller an error for the same number
//! of hands (12 pairings of test bots and tables, 450,000 hands an arm), and a player with a
//! memory would have seen the cards.

use nlhe::{Chips, Config, ConfigError, Deal, Rake, MAX_PLAYERS};
use rayon::prelude::*;

use crate::hand::{play_hand_known, Decisions, PlayedHand};
use crate::luck::{AllInEquity, HandRecord, Scorer};
use crate::mix;
use crate::player::{Agent, Player};
use crate::ranker::EvalRanker;
use crate::runner::{Stacks, DEFAULT_MAX_RUNOUTS};

/// What [`play_sessions`] plays.
#[derive(Clone, Debug, PartialEq)]
pub struct SessionConfig {
    pub seed: u64,
    /// Sessions `first` to `first + sessions - 1` of the seed's: a shard of a longer run.
    pub first: u64,
    pub sessions: u64,
    /// Hands a session.
    pub hands: u32,
    pub stack: Chips,
    /// Each seat's own stack instead of [`SessionConfig::stack`]: fixed, or drawn anew for every hand from its cards' seed, the same
    /// for every arm (`docs/research/runs/stack_sizes/README.md`). Off unless asked for: [`Stacks::Equal`].
    pub stacks: Stacks,
    pub small_blind: Chips,
    pub big_blind: Chips,
    /// What the house takes from a pot: the players see it ([`crate::View::rake`]) and the results are net of it. Off unless asked
    /// for: [`Rake::NONE`] (`docs/research/runs/house_cut/README.md`).
    pub rake: Rake,
    /// 0: every core.
    pub threads: usize,
}

impl SessionConfig {
    /// 300 hands a session at 100 big blinds, blinds 50/100, on every core.
    pub fn new(seed: u64, sessions: u64) -> SessionConfig {
        SessionConfig {
            seed,
            first: 0,
            sessions,
            hands: 300,
            stack: 10_000,
            stacks: Stacks::Equal,
            small_blind: 50,
            big_blind: 100,
            rake: Rake::NONE,
            threads: 0,
        }
    }
}

/// One session's results.
#[derive(Clone, Debug, PartialEq)]
pub struct SessionRow {
    pub session: u64,
    /// Each arm's result over the session in bb/100, all-in equity in place of the run-outs.
    pub bb_per_100: Vec<f64>,
    /// What the house took from each arm over the session, in bb/100: with it back, the same hands at a table without a rake.
    pub house: Vec<f64>,
    /// Illegal actions at the table while each arm played, its own and the others'.
    pub illegal: Vec<u64>,
}

/// A hand as it ends, for a caller that counts what happened at the tables.
pub struct SessionSeen<'a> {
    pub session: u64,
    /// Which arm was playing.
    pub arm: usize,
    /// The hand's number in the session, from 0.
    pub number: u64,
    /// The player in each seat (0: the arm).
    pub ids: &'a [u32],
    /// Each seat's private random number for the hand ([`crate::View::seed`]).
    pub seeds: &'a [u64],
    pub hand: &'a PlayedHand,
    /// What the arm won in it, in chips: the figure that [`SessionRow::bb_per_100`] adds up.
    pub won: f64,
}

/// Plays every arm through the sessions; one row a session, in order. `table(s)` makes session
/// `s`'s other players, clockwise from the arm's left (the same ones each time it is asked), and
/// `seen` is told of every hand (from many threads at once).
pub fn play_sessions(
    config: &SessionConfig,
    arms: &[Agent],
    table: &(dyn Fn(u64) -> Vec<Agent> + Sync),
    seen: &(dyn Fn(SessionSeen<'_>) + Sync),
) -> Result<Vec<SessionRow>, ConfigError> {
    let one = |s: u64| session(config, arms, table, seen, s);
    let all = config.first..config.first + config.sessions;
    let run = || all.clone().into_par_iter().map(one).collect();
    let pool = rayon::ThreadPoolBuilder::new().num_threads(config.threads);
    pool.build().expect("a thread pool").install(run)
}

fn session(
    config: &SessionConfig,
    arms: &[Agent],
    table: &(dyn Fn(u64) -> Vec<Agent> + Sync),
    seen: &(dyn Fn(SessionSeen<'_>) + Sync),
    s: u64,
) -> Result<SessionRow, ConfigError> {
    let others = table(s);
    let n = others.len() + 1;
    let table = |deal_seed| Config::new(&config.stacks.of(config.stack, n, deal_seed), config.small_blind, config.big_blind, 0, 0);
    let equal = table(0)?;
    let scorer = AllInEquity {
        max_runouts: Some(DEFAULT_MAX_RUNOUTS),
    };
    let session_seed = mix(config.seed, s);
    let mut row = SessionRow {
        session: s,
        bb_per_100: Vec::new(),
        house: Vec::new(),
        illegal: Vec::new(),
    };
    let mut decisions = Decisions::new();
    for (arm, agent) in arms.iter().enumerate() {
        let mut players: Vec<Box<dyn Player>> =
            std::iter::once(agent).chain(&others).map(Agent::player).collect();
        players.iter_mut().for_each(|p| p.begin_session(s));
        let mut ids: Vec<u32> = (0..n as u32).collect();
        let (mut chips, mut house, mut illegal) = (0.0, 0.0, 0);
        for h in 0..config.hands as u64 {
            let deal_seed = mix(session_seed, h);
            let mut seeds = [0; MAX_PLAYERS];
            for (seat, &id) in ids.iter().enumerate() {
                // A player's own number for the hand, whichever arm is at the table.
                seeds[seat] = mix(mix(deal_seed, 1), 100 + id as u64);
            }
            let deal = Deal::from_seed(deal_seed, n, 0);
            let own = if config.stacks.is_equal() { None } else { Some(table(deal_seed)?) };
            let game = own.as_ref().unwrap_or(&equal);
            let hand = play_hand_known(game, &config.rake, deal, &mut players, &seeds[..n], &ids, &mut decisions)
                .expect("a seeded deal is valid");
            let seat = ids.iter().position(|&id| id == 0).expect("the arm sits somewhere");
            // What the arm won at a table with this rake, all-in equity in place of the run-out.
            let won_at = |rake: Rake, payouts: &[i64]| {
                let mut scores = [0.0; MAX_PLAYERS];
                for (x, &p) in scores.iter_mut().zip(payouts) {
                    *x = p as f64;
                }
                let record = HandRecord {
                    deal: h,
                    replay: 0,
                    seed: mix(deal_seed, 99),
                    agents: &[0; MAX_PLAYERS][..n],
                    state: &hand.state,
                    payouts,
                    decisions: &decisions,
                    rake,
                };
                scorer.score(&record, &mut scores[..n]);
                scores[seat]
            };
            let won = won_at(config.rake, &hand.payouts[..n]);
            if hand.rake > 0 {
                let plain = hand.state.payouts(&EvalRanker).expect("the hand is over");
                house += won_at(Rake::NONE, &plain[..n]) - won;
            }
            chips += won;
            illegal += hand.illegal.iter().map(|&x| x as u64).sum::<u64>();
            seen(SessionSeen {
                session: s,
                arm,
                number: h,
                ids: &ids,
                seeds: &seeds[..n],
                hand: &hand,
                won,
            });
            players.rotate_right(1);
            ids.rotate_right(1);
        }
        let per_100 = |x: f64| 100.0 * x / config.big_blind as f64 / config.hands as f64;
        row.bb_per_100.push(per_100(chips));
        row.house.push(per_100(house));
        row.illegal.push(illegal);
    }
    Ok(row)
}

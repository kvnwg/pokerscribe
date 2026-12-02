//! Finding spots: a table blueprint plays the training set's bots at a six-max table, and
//! every decision of its on the turn or the river that G4's diagnosis names a mistake kind
//! for ([`Class`]) becomes a candidate spot, with the ranges every seat holds there and what
//! the blueprint plays with each hand of its own.
//!
//! - **The reading.** Each candidate is classed by how the blueprint's abstract game reads
//!   the hand ([`TableBlueprint::reading`]): a bet or raise that is not all in read as the
//!   menu's all-in, the blueprint off its tree facing a bet, a limp read as an open.
//! - **The ranges** are the players' real ones: every seat starts with every hand the board
//!   leaves, and each of its actions multiplies each hand's weight by the chance its own
//!   strategy plays that action with it (Bayes' rule, as LBR does). The bots are seated as
//!   the strategies LBR6 reads them through ([`lbr6::AgentStrategy`]) and their moves drawn
//!   from those strategies, so the ranges are exact for the players that played.
//! - **Only the training set** (ROADMAP 2.6): the arena's bots (`tag`, `mixed`, `raise`,
//!   `minraise`, `random`) by default. Never a held-out or development table.
//! - **Only spots a reference can solve**: two players in the hand when the turn or the river
//!   started, or two or three on the river (`crate::reference`).

use std::sync::Arc;

use abstract_game::{table_root_with_ante, Bucketer};
use blueprint::TableBlueprint;
use lbr::{card_mask, combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Config, Deal, Rng, State, Street};

use crate::spot::{
    action_token, board_string, hand_name, round_to, Class, Recorded, SeatRange, Source, Spot,
    Table,
};

/// How the harvest plays.
#[derive(Clone, Debug)]
pub struct Harvest {
    pub players: usize,
    pub stack_bb: u32,
    pub seed: u64,
    pub hands: u64,
    /// The first hand (so a harvest can be split and run again in parts).
    pub first: u64,
}

impl Default for Harvest {
    fn default() -> Harvest {
        Harvest {
            players: 6,
            stack_bb: 100,
            seed: 1,
            hands: 1000,
            first: 0,
        }
    }
}

/// What a harvest found, besides its spots.
#[derive(Clone, Debug, Default)]
pub struct Counts {
    pub hands: u64,
    /// The blueprint's decisions on the turn and the river.
    pub late_decisions: u64,
    /// Of them, by class: candidates kept, and those no reference can solve (players).
    pub kept: [u64; 3],
    pub unsolvable: [u64; 3],
    /// Candidates dropped because a range came out empty (a move no hand of the
    /// strategy plays; should not happen).
    pub empty_range: u64,
}

/// The seat of the blueprint in hand `hand`, and the button: the blueprint takes every
/// position in turn.
fn seats(players: usize, hand: u64) -> (usize, usize) {
    let n = players as u64;
    ((hand / n % n) as usize, (hand % n) as usize)
}

fn mix(mut z: u64) -> u64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// Draws one action from `probs` with the uniform draw `u`.
fn draw(probs: &ActionProbs, u: f64) -> Action {
    probs
        .sample(u)
        .expect("a strategy gives some action a chance")
}

/// How the abstract game read each real action: for each, whether it is a bet or raise that
/// is not all in read as the menu's all-in, and whether it is a limp read as an open.
pub struct Reads {
    pub all_in: Vec<bool>,
    pub limp: Vec<bool>,
}

/// [`Reads`] of the line the blueprint followed (`line`, from `reading`) against the real
/// moves before each of them (`states[i]` the real state before move `i`).
pub fn reads(
    root: &State,
    states: &[State],
    history: &[nlhe::Move],
    line: &[(usize, Action)],
) -> Reads {
    let mut abs = root.clone();
    let mut all_in = vec![false; history.len()];
    let mut limp = vec![false; history.len()];
    for (i, &(_, a)) in line.iter().enumerate() {
        let real = history[i].action;
        if let (Action::RaiseTo(x), Action::RaiseTo(y)) = (a, real) {
            let abs_max = abs.legal_actions().raise.map(|r| r.max_to);
            let real_max = states[i].legal_actions().raise.map(|r| r.max_to);
            all_in[i] = abs_max == Some(x) && real_max != Some(y);
        }
        limp[i] = real == Action::Call
            && history[i].street == Street::Preflop
            && matches!(a, Action::RaiseTo(_));
        if abs.apply(a).is_err() {
            break;
        }
    }
    Reads { all_in, limp }
}

/// Plays `config.hands` hands of `agent` (named `agent_name`) against `bots` (one for each
/// other place clockwise from it, rotated hand by hand) and hands every candidate spot to
/// `found`. Same seed, same spots.
pub fn harvest<B: Bucketer + Sync>(
    agent: &TableBlueprint<B>,
    agent_name: &str,
    bots: &[(String, Arc<dyn Strategy>)],
    config: &Harvest,
    mut found: impl FnMut(Spot),
) -> Counts {
    let n = config.players;
    assert_eq!(bots.len(), n - 1, "a bot for every other seat");
    let stack = config.stack_bb * 100;
    let root = table_root_with_ante(n, config.stack_bb, 0).expect("a table root");
    let mut counts = Counts::default();
    for hand in config.first..config.first + config.hands {
        counts.hands += 1;
        let (me, button) = seats(n, hand);
        let table = Table {
            stacks: vec![stack; n],
            small_blind: 50,
            big_blind: 100,
            ante: 0,
            button,
        };
        let cfg = Config::new(&table.stacks, 50, 100, 0, button).expect("a valid table");
        let mut names = vec![String::new(); n];
        let mut players: Vec<&dyn Strategy> = Vec::with_capacity(n);
        for seat in 0..n {
            if seat == me {
                names[seat] = "agent".into();
                players.push(agent);
            } else {
                let place = (seat + n - me) % n - 1;
                let (name, s) = &bots[(place + hand as usize) % (n - 1)];
                names[seat] = name.clone();
                players.push(s.as_ref());
            }
        }
        let hand_seed = mix(config.seed ^ mix(hand));
        let deal = Deal::from_seed(hand_seed, n, button);
        let mut state = State::new(&cfg, deal).expect("a valid deal");
        let mut rng = Rng::new(mix(hand_seed));
        let mut states: Vec<State> = Vec::new();
        let mut probs = ActionProbs::new();
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if seat == me && state.street() >= Street::Turn {
                counts.late_decisions += 1;
                if let Some(class) = classify(agent, &root, &state, &states) {
                    let spot = candidate(
                        agent,
                        agent_name,
                        &players,
                        &names,
                        &table,
                        &state,
                        &states,
                        class,
                        config.seed,
                        hand,
                    );
                    match spot {
                        Some(Ok(s)) => {
                            counts.kept[class as usize] += 1;
                            found(s);
                        }
                        Some(Err(())) => counts.empty_range += 1,
                        None => counts.unsolvable[class as usize] += 1,
                    }
                }
            }
            probs.clear();
            players[seat].action_probs(&public, state.hole_cards(seat), &mut probs);
            let u = (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
            let action = draw(&probs, u);
            states.push(state.clone());
            state.apply(action).expect("strategies play legal actions");
        }
    }
    counts
}

/// The class of the blueprint's decision at `state`, if it is one of the known mistakes.
fn classify<B: Bucketer + Sync>(
    agent: &TableBlueprint<B>,
    root: &State,
    state: &State,
    states: &[State],
) -> Option<Class> {
    let public = PublicState::new(state);
    let (node, line) = agent.reading(&public);
    let history = state.history();
    let r = reads(root, states, history, &line);
    let seat = state.current_player()?;
    let facing = state.max_bet() > state.bets()[seat];
    match node {
        None if facing => Some(Class::OffTree),
        None => None,
        Some(_) => {
            let last_raise = history.iter().rposition(|m| {
                m.street == state.street() && matches!(m.action, Action::RaiseTo(_))
            });
            if facing && last_raise.is_some_and(|i| r.all_in[i]) {
                Some(Class::AllInRead)
            } else if r.limp.iter().any(|&x| x) {
                Some(Class::LimpRead)
            } else {
                None
            }
        }
    }
}

/// Whether a reference can solve a decision at `state` (as `reference::solver_for`).
fn solvable(state: &State) -> bool {
    let street = state.street();
    let now = state.active_mask().count_ones();
    let folded_this_street = state
        .history()
        .iter()
        .filter(|m| m.street == street && m.action == Action::Fold)
        .count() as u32;
    let at_start = now + folded_this_street;
    match street {
        Street::River => at_start == 2 || now <= 3,
        Street::Turn => at_start == 2,
        _ => false,
    }
}

/// The candidate spot at `state` (`None` when no reference can solve it, `Err` when a
/// range comes out empty).
#[allow(clippy::too_many_arguments)]
fn candidate<B: Bucketer + Sync>(
    agent: &TableBlueprint<B>,
    agent_name: &str,
    players: &[&dyn Strategy],
    names: &[String],
    table: &Table,
    state: &State,
    states: &[State],
    class: Class,
    seed: u64,
    hand: u64,
) -> Option<Result<Spot, ()>> {
    if !solvable(state) {
        return None;
    }
    let me = state.current_player().expect("the agent acts");
    let board = state.board().to_vec();
    let mask = card_mask(&board);
    let history = state.history();
    let mut ranges = Vec::new();
    let mut hero_weights = Vec::new();
    for seat in 0..state.num_players() {
        if state.is_folded(seat) {
            continue;
        }
        let mut w = vec![0.0f64; NUM_COMBOS];
        for (c, x) in w.iter_mut().enumerate() {
            let [a, b] = combo_cards(c);
            if mask & ((1 << a) | (1 << b)) == 0 {
                *x = 1.0;
            }
        }
        let mut out = Vec::new();
        for (i, m) in history.iter().enumerate() {
            if m.seat as usize != seat {
                continue;
            }
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| w[c] > 0.0).collect();
            let hands: Vec<[u8; 2]> = live.iter().map(|&c| combo_cards(c)).collect();
            out.clear();
            out.resize(hands.len(), 0.0);
            players[seat].action_prob_for_range(
                &PublicState::new(&states[i]),
                m.action,
                &hands,
                &mut out,
            );
            for (&c, &p) in live.iter().zip(&out) {
                w[c] *= p;
            }
        }
        let top = w.iter().copied().fold(0.0, f64::max);
        if top <= 0.0 {
            return Some(Err(()));
        }
        let weights: Vec<(String, f64)> = (0..NUM_COMBOS)
            .filter_map(|c| {
                let x = round_to(w[c] / top, 9);
                (x > 0.0).then(|| (hand_name(c), x))
            })
            .collect();
        if seat == me {
            hero_weights = weights.iter().map(|(h, _)| h.clone()).collect();
        }
        ranges.push(SeatRange { seat, weights });
    }
    let public = PublicState::new(state);
    let mut probs = ActionProbs::new();
    let play = hero_weights
        .iter()
        .map(|h| {
            let c = crate::spot::parse_hand(h).expect("named here");
            probs.clear();
            agent.action_probs(&public, combo_cards(c), &mut probs);
            let row = probs
                .as_slice()
                .iter()
                .filter(|(_, p)| *p > 0.0)
                .map(|&(a, p)| (action_token(a), round_to(p, 6)))
                .collect();
            (h.clone(), row)
        })
        .collect();
    let street = match state.street() {
        Street::Turn => "t",
        _ => "r",
    };
    let note = note(class, state);
    Some(Ok(Spot {
        id: format!(
            "{}-{street}{}-{seed}-{hand}-{}",
            class.name(),
            ranges.len(),
            history.len()
        ),
        class,
        note,
        source: Source {
            agent: agent_name.to_string(),
            seats: names.to_vec(),
            seed,
            hand,
        },
        table: table.clone(),
        actions: history.iter().map(|m| action_token(m.action)).collect(),
        board: board_string(&board),
        hero: me,
        ranges,
        recorded: Some(Recorded {
            agent: agent_name.to_string(),
            play,
        }),
        reference: None,
    }))
}

fn note(class: Class, state: &State) -> String {
    let seat = state.current_player().expect("someone acts");
    let to_call = state.max_bet() - state.bets()[seat];
    let pot = state.pot();
    let players = state.active_mask().count_ones();
    let street = format!("{:?}", state.street()).to_lowercase();
    let what = match class {
        Class::AllInRead => "facing a bet or raise read as the menu's all-in (not all in)",
        Class::OffTree => "off its tree facing a bet",
        Class::LimpRead => "on its tree after a limp read as an open",
    };
    format!("{what}: {players} players on the {street}, {to_call} chips to call into {pot}")
}

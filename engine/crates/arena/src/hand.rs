//! Playing one hand between players.

use nlhe::{Action, Chips, Config, Deal, DealError, Rake, State, MAX_PLAYERS};

use crate::player::{Player, View};
use crate::ranker::EvalRanker;

/// A finished hand.
#[derive(Clone, Debug)]
pub struct PlayedHand {
    /// The final state: every card, the whole betting, the stacks.
    pub state: State,
    /// Chips won or lost per seat (final stack minus starting stack), after the rake.
    /// They add up to minus the rake: 0 without one.
    pub payouts: [i64; MAX_PLAYERS],
    /// Illegal actions returned per seat. Each was replaced by a check, or by a fold
    /// when checking was not allowed.
    pub illegal: [u32; MAX_PLAYERS],
    /// The house's chips from the hand (Phase 10; 0 without a rake).
    pub rake: Chips,
    /// What each seat paid of it: its payout without the rake minus its payout with it.
    /// A seat pays the rake of the pots it wins; odd chips can make a share a chip or two
    /// below 0.
    pub rake_paid: [i64; MAX_PLAYERS],
}

/// What the players reported at each decision of a hand: the chances their action was
/// drawn with ([`Player::probabilities`]), one entry per move of the history, in order.
/// Kept in one buffer that a worker reuses from hand to hand.
#[derive(Clone, Debug, Default)]
pub struct Decisions {
    /// Per move: the start and end of its chances in `chances`, or `None` when the player
    /// gave none (or its action was illegal and replaced).
    moves: Vec<Option<(u32, u32)>>,
    chances: Vec<(Action, f64)>,
}

impl Decisions {
    pub fn new() -> Decisions {
        Decisions::default()
    }

    pub fn clear(&mut self) {
        self.moves.clear();
        self.chances.clear();
    }

    /// Adds the next move's chances (`None`: not known).
    pub fn push(&mut self, chances: Option<&[(Action, f64)]>) {
        self.moves.push(chances.map(|c| {
            let start = self.chances.len() as u32;
            self.chances.extend_from_slice(c);
            (start, self.chances.len() as u32)
        }));
    }

    /// The number of moves recorded.
    pub fn len(&self) -> usize {
        self.moves.len()
    }

    pub fn is_empty(&self) -> bool {
        self.moves.is_empty()
    }

    /// The chances reported for move `index` of the history, if any.
    pub fn get(&self, index: usize) -> Option<&[(Action, f64)]> {
        self.moves
            .get(index)
            .copied()
            .flatten()
            .map(|(a, b)| &self.chances[a as usize..b as usize])
    }
}

/// Plays one hand: `players[seat]` acts for that seat and `seeds[seat]` is its private
/// random number (see [`View::seed`]). The button is the one in `config`.
pub fn play_hand(
    config: &Config,
    deal: Deal,
    players: &mut [Box<dyn Player>],
    seeds: &[u64],
) -> Result<PlayedHand, DealError> {
    play_hand_recorded(config, deal, players, seeds, &mut Decisions::new())
}

/// [`play_hand`], keeping in `decisions` the chances each player reported for its actions
/// ([`Player::probabilities`]). An action that was illegal, and so replaced, is recorded
/// as having no known chances.
pub fn play_hand_recorded(
    config: &Config,
    deal: Deal,
    players: &mut [Box<dyn Player>],
    seeds: &[u64],
    decisions: &mut Decisions,
) -> Result<PlayedHand, DealError> {
    play_hand_raked(config, &Rake::NONE, deal, players, seeds, decisions)
}

/// [`play_hand_recorded`] at a table where the house takes `rake` (Phase 10): the payouts
/// are nlhe's raked ones, and the players' views show the rake ([`View::rake`]).
pub fn play_hand_raked(
    config: &Config,
    rake: &Rake,
    deal: Deal,
    players: &mut [Box<dyn Player>],
    seeds: &[u64],
    decisions: &mut Decisions,
) -> Result<PlayedHand, DealError> {
    play_hand_known(config, rake, deal, players, seeds, &[], decisions)
}

/// [`play_hand_raked`] in a session: `ids[seat]` is who sits there ([`View::player_id`]);
/// empty when nobody is known.
pub fn play_hand_known(
    config: &Config,
    rake: &Rake,
    deal: Deal,
    players: &mut [Box<dyn Player>],
    seeds: &[u64],
    ids: &[u32],
    decisions: &mut Decisions,
) -> Result<PlayedHand, DealError> {
    let n = config.num_players();
    assert_eq!(players.len(), n, "one player per seat");
    assert_eq!(seeds.len(), n, "one seed per seat");
    decisions.clear();
    let mut state = State::new(config, deal)?;
    fn view<'s>(state: &'s State, seat: usize, seed: u64, rake: Rake, ids: &'s [u32]) -> View<'s> {
        View::new(state, seat, seed).with_rake(rake).with_ids(ids)
    }
    for seat in 0..n {
        players[seat].begin_hand(&view(&state, seat, seeds[seat], *rake, ids));
    }
    let mut illegal = [0; MAX_PLAYERS];
    while let Some(seat) = state.current_player() {
        let legal = state.legal_actions();
        let mut action = players[seat].act(&view(&state, seat, seeds[seat], *rake, ids));
        if legal.allows(action) {
            decisions.push(players[seat].probabilities());
        } else {
            illegal[seat] += 1;
            decisions.push(None);
            action = if legal.check {
                Action::Check
            } else {
                Action::Fold
            };
        }
        state
            .apply(action)
            .expect("the action was checked against the legal ones");
    }
    let payouts = state
        .raked_payouts(&EvalRanker, rake)
        .expect("the hand is over");
    let taken = state.rake(rake).expect("the hand is over");
    let mut rake_paid = [0; MAX_PLAYERS];
    if taken > 0 {
        let plain = state.payouts(&EvalRanker).expect("the hand is over");
        for seat in 0..n {
            rake_paid[seat] = plain[seat] - payouts[seat];
        }
    }
    for seat in 0..n {
        players[seat].end_hand(
            &View::finished(&state, seat, seeds[seat], payouts[seat])
                .with_rake(*rake)
                .with_ids(ids),
        );
    }
    Ok(PlayedHand {
        state,
        payouts,
        illegal,
        rake: taken,
        rake_paid,
    })
}

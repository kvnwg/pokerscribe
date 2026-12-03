//! Decision sets: the same decisions for every agent and condition.

use std::path::Path;

use nlhe::{Action, Chips, Config, State, Street};
use serde::{Deserialize, Serialize};

use crate::{mix, Player, View};

/// One decision: a table, a deal and the actions before it. The state is rebuilt with
/// [`State::from_seed`] and the actions, so a file stays small and exact.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct DecisionPoint {
    /// Unique within a set, e.g. `sample-17`.
    pub id: String,
    /// Which set it belongs to: `sample`, `hard`, `unseen` or another name.
    pub set: String,
    pub stacks: Vec<Chips>,
    pub small_blind: Chips,
    pub big_blind: Chips,
    pub ante: Chips,
    pub button: usize,
    /// The seed of [`nlhe::Deal::from_seed`].
    pub deal_seed: u64,
    /// The actions before the decision, as [`encode_action`] writes them.
    pub actions: Vec<String>,
    /// The seat to act.
    pub seat: usize,
    /// The seat's private random number ([`View::seed`]).
    pub view_seed: u64,
}

/// `f`, `x` (check), `c`, `r<total>`.
pub fn encode_action(a: Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "x".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(to) => format!("r{to}"),
    }
}

pub fn decode_action(s: &str) -> Result<Action, String> {
    match s {
        "f" => Ok(Action::Fold),
        "x" => Ok(Action::Check),
        "c" => Ok(Action::Call),
        _ => s
            .strip_prefix('r')
            .and_then(|n| n.parse::<Chips>().ok())
            .map(Action::RaiseTo)
            .ok_or_else(|| format!("not an action: {s:?}")),
    }
}

impl DecisionPoint {
    /// The point for `state`, dealt by `deal_seed`, with `seat` to act.
    pub fn at(id: String, set: &str, state: &State, deal_seed: u64, view_seed: u64) -> Self {
        let seat = state.current_player().expect("a seat to act");
        DecisionPoint {
            id,
            set: set.into(),
            stacks: state.starting_stacks().to_vec(),
            small_blind: state.small_blind(),
            big_blind: state.big_blind(),
            ante: state.ante(),
            button: state.button(),
            deal_seed,
            actions: state
                .history()
                .iter()
                .map(|m| encode_action(m.action))
                .collect(),
            seat,
            view_seed,
        }
    }

    pub fn config(&self) -> Result<Config, String> {
        Config::new(
            &self.stacks,
            self.small_blind,
            self.big_blind,
            self.ante,
            self.button,
        )
        .map_err(|e| format!("{}: {e}", self.id))
    }

    /// The hand before any action (for [`crate::Player::begin_hand`]).
    pub fn start(&self) -> Result<State, String> {
        Ok(State::from_seed(&self.config()?, self.deal_seed))
    }

    /// The state of the decision, checked: every action legal and `seat` to act.
    pub fn state(&self) -> Result<State, String> {
        let mut s = self.start()?;
        for a in &self.actions {
            let a = decode_action(a)?;
            s.apply(a).map_err(|e| format!("{}: {a}: {e}", self.id))?;
        }
        if s.current_player() != Some(self.seat) {
            return Err(format!("{}: seat {} is not to act", self.id, self.seat));
        }
        Ok(s)
    }
}

/// A file of decision points.
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct DecisionSet {
    /// How the set was made (the command, seeds, agents).
    pub description: String,
    pub points: Vec<DecisionPoint>,
}

impl DecisionSet {
    pub fn load(path: &Path) -> Result<DecisionSet, String> {
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        let set: DecisionSet =
            serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
        for p in &set.points {
            p.state()?;
        }
        Ok(set)
    }

    pub fn save(&self, path: &Path) -> std::io::Result<()> {
        std::fs::write(
            path,
            serde_json::to_string_pretty(self).expect("serializes"),
        )
    }

    /// The `top` slowest points by the latencies in `ms` (point id, milliseconds), renamed
    /// into the set `set`: the hard set, from a timing run of the agent it is for.
    pub fn heaviest(&self, ms: &[(String, f64)], top: usize, set: &str) -> DecisionSet {
        let mut by: Vec<&(String, f64)> = ms.iter().collect();
        by.sort_by(|a, b| b.1.total_cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        let mut points = Vec::new();
        for (id, _) in by.into_iter().take(top) {
            if let Some(p) = self.points.iter().find(|p| &p.id == id) {
                let mut p = p.clone();
                p.id = format!("{set}-{}", p.id);
                p.set = set.into();
                points.push(p);
            }
        }
        DecisionSet {
            description: format!("the {top} slowest of: {}", self.description),
            points,
        }
    }
}

/// Plays `deals` hands with `players` in seats 0, 1, ... (one player a seat) on `config`,
/// the deals seeded `first_seed`, `first_seed + 1`, ..., and keeps every decision for which
/// `keep(state, deal)` is true, as points of set `set`. An illegal action is replaced by a
/// check or a fold. Players are not told the hands' results ([`crate::Player::end_hand`] is
/// not called), so players that learn between hands see none.
pub fn record<F>(
    players: &mut [Box<dyn Player>],
    config: &Config,
    deals: u64,
    first_seed: u64,
    set: &str,
    mut keep: F,
) -> Vec<DecisionPoint>
where
    F: FnMut(&State, u64) -> bool,
{
    assert_eq!(players.len(), config.num_players());
    let mut points = Vec::new();
    for d in 0..deals {
        let deal_seed = first_seed + d;
        let mut state = State::from_seed(config, deal_seed);
        let seat_seed = |seat: usize| mix(deal_seed, seat as u64 + 1);
        for (seat, p) in players.iter_mut().enumerate() {
            p.begin_hand(&View::new(&state, seat, seat_seed(seat)));
        }
        while let Some(seat) = state.current_player() {
            if keep(&state, deal_seed) {
                let id = format!("{set}-{}", points.len());
                points.push(DecisionPoint::at(
                    id,
                    set,
                    &state,
                    deal_seed,
                    seat_seed(seat),
                ));
            }
            let view = View::new(&state, seat, seat_seed(seat));
            let mut a = players[seat].act(&view);
            if !view.legal().allows(a) {
                a = view.check_or_fold();
            }
            state.apply(a).expect("legal");
        }
    }
    points
}

/// Whether a decision is after the flop.
pub fn postflop(state: &State) -> bool {
    state.street() != Street::Preflop
}

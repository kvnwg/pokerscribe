//! A spot of the bank: one decision of a real hand, the ranges every seat in the hand holds
//! there, and (once solved) the reference's value of each action for every hand of the seat
//! to act. Saved as JSON, one file a spot (`data/spot_bank/`, README there).

use serde::{Deserialize, Serialize};

use lbr::{card_mask, combo_cards, combo_index, NUM_COMBOS};
use nlhe::{card_string, parse_card, Action, Card, Config, Deal, State, Street, MAX_PLAYERS};

/// Why a spot is in the bank: the kind of known mistake it was found by (G4's diagnosis,
/// `docs/research/runs/phase8/g4_diagnosis/`), or a decision on the agent's tree sampled
/// for the menu error (`crate::menu`), not a known mistake.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum Class {
    /// The agent faces a bet or raise that is not all in and reads it as the menu's all-in:
    /// it answers with its strategy against an all-in (fold or call).
    AllInRead,
    /// The agent is off its tree (after a bet or raise read as all in: the abstract hand is
    /// over, the real one goes on) and faces a bet: it calls, whatever it holds.
    OffTree,
    /// The agent is on its tree in a hand where a limp was read as an open: its tree's pot
    /// and ranges are not the real ones.
    LimpRead,
    /// A decision on the agent's tree, none of the above, sampled (the harvest's `sample`):
    /// for the menu error, not a known mistake.
    OnTree,
}

impl Class {
    pub const ALL: [Class; 4] = [
        Class::AllInRead,
        Class::OffTree,
        Class::LimpRead,
        Class::OnTree,
    ];

    pub fn name(self) -> &'static str {
        match self {
            Class::AllInRead => "all-in-read",
            Class::OffTree => "off-tree",
            Class::LimpRead => "limp-read",
            Class::OnTree => "on-tree",
        }
    }

    pub fn named(name: &str) -> Option<Class> {
        Class::ALL.into_iter().find(|c| c.name() == name)
    }
}

/// The table: stacks by seat (chips), blinds, ante and the button.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Table {
    pub stacks: Vec<u32>,
    pub small_blind: u32,
    pub big_blind: u32,
    pub ante: u32,
    pub button: usize,
}

impl Table {
    pub fn config(&self) -> Result<Config, String> {
        Config::new(
            &self.stacks,
            self.small_blind,
            self.big_blind,
            self.ante,
            self.button,
        )
        .map_err(|e| e.to_string())
    }
}

/// Where a spot was found.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Source {
    /// The agent whose decision it is.
    pub agent: String,
    /// Who sat where (the agent's own seat says "agent").
    pub seats: Vec<String>,
    pub seed: u64,
    pub hand: u64,
}

/// One seat's range at the decision: (hand, weight) with weight over 0, hands written as
/// two cards ("AsKd").
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct SeatRange {
    pub seat: usize,
    pub weights: Vec<(String, f64)>,
}

/// What the agent the spot was found with played there, by hand: real actions ("f", "x",
/// "c", "r<total>") and their chances.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Recorded {
    pub agent: String,
    pub play: Vec<(String, Vec<(String, f64)>)>,
}

/// The reference solve's answer at the decision, for each hand of the seat to act.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct HandValues {
    pub hand: String,
    /// The chance of this hand at the decision, given the others' ranges (card removal
    /// included): the hands' weights in the EV loss, summing to 1.
    pub p: f64,
    /// Each action's value (big blinds won from the decision on: chips taken from the pots
    /// less chips put in from the decision on), every later decision by the reference.
    pub q: Vec<f64>,
    /// The reference's own strategy for the hand at the decision.
    pub play: Vec<f64>,
}

/// A reference solve of a spot (`crate::reference`).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Reference {
    /// `subgame` (two players, exact CFR) or `multi` (the multiway solver, MCCFR, with an
    /// exact NashConv on the river).
    pub solver: String,
    /// The menus of the solve, in the plan's notation, and the sizes added at the decision.
    pub menu: String,
    pub iterations: u64,
    pub seconds: f64,
    /// All chips in the middle at the decision, in big blinds.
    pub pot_bb: f64,
    /// The reference's NashConv (big blinds a deal): its own distance from equilibrium.
    pub nash_conv_bb: f64,
    /// The teacher error: `nash_conv_bb / pot_bb`.
    pub teacher_error: f64,
    /// The EV-loss tolerance, a share of the pot: the larger of 0.5% and twice the teacher
    /// error (ROADMAP S0.3).
    pub tolerance: f64,
    /// How far the values at the decision moved between the solve's last two stages, a
    /// share of the pot (`reference::value_drift`): any play's EV loss measured against the
    /// two differs by at most twice it. The NashConv doesn't bound this: the value of an
    /// action a range never plays converges much more slowly.
    pub value_drift: f64,
    /// The actions at the decision ("f", "x", "c", "r<total>").
    pub actions: Vec<String>,
    /// The hands of the seat to act that the solve dealt (weights under the prune left out).
    pub hands: Vec<HandValues>,
    /// The share of the seat's range (by weight at the decision) the prune left out.
    pub pruned: f64,
}

/// A spot of the bank.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Spot {
    pub id: String,
    pub class: Class,
    /// How the decision was read, in words.
    pub note: String,
    pub source: Source,
    pub table: Table,
    /// Every action of the hand up to the decision.
    pub actions: Vec<String>,
    /// The board face up at the decision.
    pub board: String,
    /// The seat to act.
    pub hero: usize,
    /// The range of every seat still in the hand.
    pub ranges: Vec<SeatRange>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub recorded: Option<Recorded>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub reference: Option<Reference>,
    /// The agent's menu at the decision (its tree's actions in real chips, as
    /// `TableBlueprint::menu_at` gives them), when it is on its tree there.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub menu: Option<Vec<String>>,
}

pub fn action_token(a: Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "x".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(x) => format!("r{x}"),
    }
}

pub fn parse_action(s: &str) -> Result<Action, String> {
    match s {
        "f" => Ok(Action::Fold),
        "x" => Ok(Action::Check),
        "c" => Ok(Action::Call),
        _ => s
            .strip_prefix('r')
            .and_then(|x| x.parse().ok())
            .map(Action::RaiseTo)
            .ok_or_else(|| format!("not an action: {s:?}")),
    }
}

pub fn hand_name(combo: usize) -> String {
    let [a, b] = combo_cards(combo);
    format!("{}{}", card_string(b), card_string(a))
}

pub fn parse_hand(s: &str) -> Result<usize, String> {
    let bad = || format!("not a hand: {s:?}");
    if s.len() != 4 {
        return Err(bad());
    }
    let a = parse_card(&s[..2]).ok_or_else(bad)?;
    let b = parse_card(&s[2..]).ok_or_else(bad)?;
    if a == b {
        return Err(bad());
    }
    Ok(combo_index(a, b))
}

pub fn board_string(board: &[Card]) -> String {
    board
        .iter()
        .map(|&c| card_string(c))
        .collect::<Vec<_>>()
        .join(" ")
}

pub fn parse_board(s: &str) -> Result<Vec<Card>, String> {
    let cards: Vec<Card> = s
        .split_whitespace()
        .map(|x| parse_card(x).ok_or_else(|| format!("not a card: {x:?}")))
        .collect::<Result<_, _>>()?;
    if card_mask(&cards).count_ones() as usize != cards.len() {
        return Err(format!("a card twice on the board {s:?}"));
    }
    Ok(cards)
}

/// The street of the decision and the state's numbers, rebuilt from a spot.
pub struct Replay {
    pub config: Config,
    pub actions: Vec<Action>,
    pub board: Vec<Card>,
    /// The state at the decision (cards made up; the board is `board`).
    pub at: State,
    /// The state at the start of the decision's street.
    pub start: State,
    /// The street's actions before the decision.
    pub prefix: Vec<Action>,
}

impl Spot {
    /// The hand rebuilt up to the decision, checked: every action legal, someone (the hero)
    /// to act, the board as long as the street says.
    pub fn replay(&self) -> Result<Replay, String> {
        let config = self.table.config()?;
        let actions: Vec<Action> = self
            .actions
            .iter()
            .map(|s| parse_action(s))
            .collect::<Result<_, _>>()?;
        let board = parse_board(&self.board)?;
        let mut at = State::from_seed(&config, 1);
        for (i, &a) in actions.iter().enumerate() {
            at.apply(a)
                .map_err(|e| format!("{}: action {i} ({a}): {e}", self.id))?;
        }
        let street = at.street();
        let prefix: Vec<Action> = at
            .history()
            .iter()
            .filter(|m| m.street == street)
            .map(|m| m.action)
            .collect();
        let mut start = State::from_seed(&config, 1);
        let first = at.history().len() - prefix.len();
        for &a in &actions[..first] {
            start.apply(a).expect("replayed above");
        }
        if start.street() != street {
            return Err(format!(
                "{}: the street's start is not on the {street:?}",
                self.id
            ));
        }
        if at.current_player() != Some(self.hero) {
            return Err(format!(
                "{}: seat {} is not the one to act ({:?})",
                self.id,
                self.hero,
                at.current_player()
            ));
        }
        if board.len() != street.board_len() {
            return Err(format!(
                "{}: {} board cards on the {street:?}",
                self.id,
                board.len()
            ));
        }
        Ok(Replay {
            config,
            actions,
            board,
            at,
            start,
            prefix,
        })
    }

    /// Each seat's weights over the 1,326 hands (`None` for a seat not in the hand).
    pub fn weights(&self) -> Result<Vec<Option<Vec<f64>>>, String> {
        let mut out = vec![None; self.table.stacks.len()];
        for r in &self.ranges {
            let mut w = vec![0.0; NUM_COMBOS];
            for (h, x) in &r.weights {
                w[parse_hand(h)?] = *x;
            }
            *out.get_mut(r.seat)
                .ok_or_else(|| format!("{}: no seat {}", self.id, r.seat))? = Some(w);
        }
        Ok(out)
    }

    pub fn street(&self) -> Street {
        match self.board.split_whitespace().count() {
            0 => Street::Preflop,
            3 => Street::Flop,
            4 => Street::Turn,
            _ => Street::River,
        }
    }

    /// The seats still in the hand at the decision.
    pub fn players(&self) -> usize {
        self.ranges.len()
    }

    /// A state of the hand at the decision with `hole` in the hero's seat and the real
    /// board (cards not in sight made up), for asking a strategy what it plays there.
    pub fn dealt(&self, replay: &Replay, hole: [Card; 2]) -> Result<State, String> {
        let n = replay.config.num_players();
        let mut used = card_mask(&replay.board) | card_mask(&hole);
        let mut next = 0u8;
        let mut fresh = || {
            while used & (1 << next) != 0 {
                next += 1;
            }
            used |= 1 << next;
            next
        };
        let mut holes = [[0u8; 2]; MAX_PLAYERS];
        for (seat, h) in holes.iter_mut().enumerate().take(n) {
            *h = if seat == self.hero {
                hole
            } else {
                [fresh(), fresh()]
            };
        }
        let mut board = [0u8; 5];
        for (k, b) in board.iter_mut().enumerate() {
            *b = match replay.board.get(k) {
                Some(&c) => c,
                None => fresh(),
            };
        }
        let deal = Deal::new(&holes[..n], board).map_err(|e| e.to_string())?;
        let mut s = State::new(&replay.config, deal).map_err(|e| e.to_string())?;
        for &a in &replay.actions {
            s.apply(a).map_err(|e| e.to_string())?;
        }
        Ok(s)
    }
}

/// Rounds `x` to `digits` decimals (what the bank's files keep).
pub fn round_to(x: f64, digits: i32) -> f64 {
    let m = 10f64.powi(digits);
    (x * m).round() / m
}

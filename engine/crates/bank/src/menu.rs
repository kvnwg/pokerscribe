//! The menu error (ROADMAP S0.3, S0-min item 5): what the blueprint's bet menu costs at its
//! turn and river decisions, measured against a reference solved with a rich menu.
//!
//! A spot here is one of the blueprint's decisions on its tree, sampled as it played the
//! training set's bots ([`crate::Class::OnTree`], `harvest --sample`), stored with the real
//! actions of the blueprint's menu there (`Spot::menu`). Its reference values every action of
//! a rich menu at the decision, and every action of the blueprint's menu as itself
//! ([`crate::reference::spot_raises`]). For each hand `h` of the hero's range, with chance
//! `p_h` and action values `q_h`:
//!
//! ```text
//! gap_h = max over the reference's actions of q_h  -  max over the menu's actions of q_h
//! menu error = sum over h of p_h gap_h          (in big blinds, and over the pot)
//! ```
//!
//! What it measures: how much the hero would gain at this decision, against the reference's
//! play everywhere else (its own later decisions included), if its menu had the reference's
//! sizes and it played them as the reference does. Two players at a zero-sum spot: the
//! hero's value in the game where it keeps only its menu here (and the opponent adapts) is at
//! most the value with the menu's best action against the reference's unadapted play, so the
//! menu error is at most the equilibrium loss of dropping the sizes at this decision.
//! It is also more than training would deliver with the sizes added: a bigger tree converges
//! less in the same time (ROADMAP section 9, (c)(i)). Its error bar is twice the reference's
//! value drift (each hand's two maxima move by at most its largest value change).
//!
//! Each hand's gap is credited to the reference action it would take instead (labelled by
//! its size as a share of the pot after calling, [`size_label`]), which places the sizes:
//! where the missing sizes are worth most.

use std::collections::BTreeMap;

use nlhe::{Action, State, Street};
use serde::{Deserialize, Serialize};

use crate::evloss::read_action;
use crate::spot::{parse_action, Spot};

/// The menu error at one spot.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct MenuError {
    pub id: String,
    /// `turn` or `river`.
    pub street: String,
    /// Players in the hand at the decision.
    pub players: usize,
    /// Whether the hero faces a bet.
    pub facing: bool,
    pub pot_bb: f64,
    pub teacher_error: f64,
    pub value_drift: f64,
    /// The blueprint's menu at the decision ([`size_label`]s).
    pub menu: Vec<String>,
    /// The menu error, in big blinds and over the pot.
    pub gap_bb: f64,
    pub gap: f64,
    /// The gap credited to the reference action each hand would take instead, over the pot.
    pub credit: BTreeMap<String, f64>,
    /// The reference's own play at the decision: the chance it takes an action the menu
    /// lacks.
    pub off_menu_play: f64,
    /// Seconds the reference took.
    pub seconds: f64,
}

/// An action at `at` as a label: `fold`, `check`, `call`, `all-in`, or `bet 0.50`, `raise
/// 0.75` (the raise over the pot after calling, as `reference::decision_raises` sizes it).
pub fn size_label(at: &State, action: Action) -> String {
    match action {
        Action::Fold => "fold".into(),
        Action::Check => "check".into(),
        Action::Call => "call".into(),
        Action::RaiseTo(to) => {
            if at.legal_actions().raise.map(|r| r.max_to) == Some(to) {
                return "all-in".into();
            }
            let seat = at.current_player().expect("someone acts");
            let to_call = at.max_bet() - at.bets()[seat];
            let after_call = (at.pot() + to_call) as f64;
            let share = (to as f64 - at.max_bet() as f64) / after_call;
            let kind = if at.max_bet() > 0 { "raise" } else { "bet" };
            format!("{kind} {share:.2}")
        }
    }
}

/// The reference's actions at a spot's decision and which of them are the blueprint's menu
/// there: what [`menu_error`] and the bucket error ([`crate::bucket`]) read.
pub struct MenuMask {
    /// The state at the decision.
    pub at: State,
    /// The reference's actions, in its order (the order of each hand's `q` and `play`).
    pub actions: Vec<Action>,
    /// Whether each of them is one of the menu's.
    pub on_menu: Vec<bool>,
    /// The menu's actions as [`size_label`]s, in the menu's order.
    pub menu_labels: Vec<String>,
}

/// The menu at `spot` among its reference's actions (it needs its reference and the menu it
/// was found with). Every action of the menu must be one of the reference's.
pub fn menu_mask(spot: &Spot) -> Result<MenuMask, String> {
    let reference = spot.reference.as_ref().ok_or("the spot has no reference")?;
    let menu = spot
        .menu
        .as_ref()
        .ok_or("the spot has no menu (the blueprint was off its tree)")?;
    let at = spot.replay()?.at;
    let actions: Vec<Action> = reference
        .actions
        .iter()
        .map(|s| parse_action(s))
        .collect::<Result<_, _>>()?;
    let mut on_menu = vec![false; actions.len()];
    let mut menu_labels = Vec::new();
    for token in menu {
        let a = parse_action(token)?;
        let (i, far) = read_action(&at, &actions, a)
            .ok_or_else(|| format!("{}: the menu's {token} is not at the decision", spot.id))?;
        if far || (!matches!(a, Action::RaiseTo(_)) && actions[i] != a) {
            return Err(format!(
                "{}: the menu's {token} is not one of the reference's actions",
                spot.id
            ));
        }
        on_menu[i] = true;
        menu_labels.push(size_label(&at, actions[i]));
    }
    Ok(MenuMask {
        at,
        actions,
        on_menu,
        menu_labels,
    })
}

/// The menu error at `spot` (it needs its reference and the menu it was found with).
pub fn menu_error(spot: &Spot) -> Result<MenuError, String> {
    let MenuMask {
        at,
        actions,
        on_menu,
        menu_labels,
    } = menu_mask(spot)?;
    let reference = spot.reference.as_ref().expect("menu_mask checked it");
    let at = &at;
    let labels: Vec<String> = actions.iter().map(|&a| size_label(at, a)).collect();
    let mut gap_bb = 0.0;
    let mut credit: BTreeMap<String, f64> = BTreeMap::new();
    let mut off_menu_play = 0.0;
    for h in &reference.hands {
        let best = (0..actions.len())
            .max_by(|&a, &b| h.q[a].total_cmp(&h.q[b]))
            .expect("a decision has actions");
        let best_menu = (0..actions.len())
            .filter(|&a| on_menu[a])
            .map(|a| h.q[a])
            .fold(f64::NEG_INFINITY, f64::max);
        let gap = (h.q[best] - best_menu).max(0.0);
        if gap > 0.0 {
            gap_bb += h.p * gap;
            *credit.entry(labels[best].clone()).or_default() += h.p * gap / reference.pot_bb;
        }
        off_menu_play += h.p
            * (0..actions.len())
                .filter(|&a| !on_menu[a])
                .map(|a| h.play[a])
                .sum::<f64>();
    }
    let seat = at.current_player().expect("someone acts");
    Ok(MenuError {
        id: spot.id.clone(),
        street: match spot.street() {
            Street::Turn => "turn".into(),
            _ => "river".into(),
        },
        players: spot.players(),
        facing: at.max_bet() > at.bets()[seat],
        pot_bb: reference.pot_bb,
        teacher_error: reference.teacher_error,
        value_drift: reference.value_drift,
        menu: menu_labels,
        gap_bb,
        gap: gap_bb / reference.pot_bb,
        credit,
        off_menu_play,
        seconds: reference.seconds,
    })
}

/// The menu error of a group of spots.
#[derive(Clone, Debug, Default, PartialEq, Serialize)]
pub struct Group {
    pub name: String,
    pub spots: usize,
    /// The mean menu error over the pot, its standard error over the spots, and the mean
    /// of twice the value drift (the error bar of each spot's figure).
    pub mean_gap: f64,
    pub se_gap: f64,
    pub mean_drift_bar: f64,
    /// The mean menu error in big blinds a decision, and its standard error.
    pub mean_gap_bb: f64,
    pub se_gap_bb: f64,
    /// Spots whose menu error is over 0.5% of the pot.
    pub over_half_percent: usize,
    /// Spots whose error bar (twice the value drift) is over 0.5% of the pot. The drift
    /// covers every action, those far below a hand's best too (a large bet nobody makes
    /// settles slowly), so it overstates the menu error's own error there.
    pub unsettled: usize,
    /// The mean chance the reference takes an action the menu lacks.
    pub off_menu_play: f64,
    /// The gap credited to each size, in big blinds summed over the group's spots.
    pub credit_bb: BTreeMap<String, f64>,
}

/// The groups: every spot, then by street, players and whether the hero faces a bet.
pub fn summarize(results: &[MenuError]) -> Vec<Group> {
    let mut keys: Vec<(String, Box<dyn Fn(&MenuError) -> bool>)> =
        vec![("all".into(), Box::new(|_| true))];
    for street in ["turn", "river"] {
        for players in [2, 3] {
            for facing in [false, true] {
                let name = format!(
                    "{street}, {players} players, {}",
                    if facing {
                        "facing a bet"
                    } else {
                        "first to bet"
                    }
                );
                keys.push((
                    name,
                    Box::new(move |r: &MenuError| {
                        r.street == street && r.players == players && r.facing == facing
                    }),
                ));
            }
        }
    }
    keys.into_iter()
        .filter_map(|(name, keep)| {
            let rs: Vec<&MenuError> = results.iter().filter(|r| keep(r)).collect();
            (!rs.is_empty()).then(|| group(name, &rs))
        })
        .collect()
}

fn mean_se(xs: impl Iterator<Item = f64> + Clone) -> (f64, f64) {
    let n = xs.clone().count() as f64;
    let mean = xs.clone().sum::<f64>() / n;
    if n < 2.0 {
        return (mean, f64::NAN);
    }
    let var = xs.map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0);
    (mean, (var / n).sqrt())
}

fn group(name: String, rs: &[&MenuError]) -> Group {
    let (mean_gap, se_gap) = mean_se(rs.iter().map(|r| r.gap));
    let (mean_gap_bb, se_gap_bb) = mean_se(rs.iter().map(|r| r.gap_bb));
    let mut credit_bb: BTreeMap<String, f64> = BTreeMap::new();
    for r in rs {
        for (label, share) in &r.credit {
            *credit_bb.entry(label.clone()).or_default() += share * r.pot_bb;
        }
    }
    Group {
        name,
        spots: rs.len(),
        mean_gap,
        se_gap,
        mean_drift_bar: rs.iter().map(|r| 2.0 * r.value_drift).sum::<f64>() / rs.len() as f64,
        mean_gap_bb,
        se_gap_bb,
        over_half_percent: rs.iter().filter(|r| r.gap > 0.005).count(),
        unsettled: rs.iter().filter(|r| 2.0 * r.value_drift > 0.005).count(),
        off_menu_play: rs.iter().map(|r| r.off_menu_play).sum::<f64>() / rs.len() as f64,
        credit_bb,
    }
}

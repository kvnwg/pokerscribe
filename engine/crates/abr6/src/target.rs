//! The target ABR6 learns to beat: a strategy it plays against at every other seat, frozen,
//! and (for the `menu` grid) the target's own menu at the learner's decisions.

use std::path::Path;
use std::sync::Arc;

use abstract_game::{pot_fraction, Bucketer};
use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};

/// A frozen strategy ABR6 plays against, and its own menu where it has one.
pub trait Target: Strategy + Send + Sync {
    /// The actions the target's own decision point offers the player to act at `public`, as
    /// real actions; `None` where it has none (the `menu` grid then offers fold and check or
    /// call only).
    fn menu(&self, _public: &PublicState<'_>) -> Option<Vec<Action>> {
        None
    }
}

impl<B: Bucketer + Send + Sync> Target for TableBlueprint<B> {
    fn menu(&self, public: &PublicState<'_>) -> Option<Vec<Action>> {
        self.menu_actions(public)
    }
}

/// Any other strategy (`lbr6`'s chumps, arena agents): no menu.
pub struct Plain(pub lbr6::Shared);

impl Strategy for Plain {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out)
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.0.action_prob_for_range(public, action, hands, out)
    }
}

impl Target for Plain {}

/// One of our files with a patch: before the flop it plays another answer in some spots, but the menu is the file's.
struct WithPatch {
    patched: Arc<search::patch::Patched>,
    file: Arc<dyn Target>,
}

impl Strategy for WithPatch {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.patched.action_probs(public, hole, out)
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.patched.action_prob_for_range(public, action, hands, out)
    }
}

impl Target for WithPatch {
    fn menu(&self, public: &PublicState<'_>) -> Option<Vec<Action>> {
        self.file.menu(public)
    }
}

/// `patched`, with the menu of the file under it.
pub fn with_patch(patched: Arc<search::patch::Patched>, file: Arc<dyn Target>) -> SharedTarget {
    Arc::new(WithPatch { patched, file })
}

/// A shared target.
pub type SharedTarget = Arc<dyn Target>;

/// Any arena agent as a target, through its agent interface ([`lbr6::AgentStrategy`]): exact for one that says its chances and
/// whose play depends only on what it sees now. One that remembers earlier hands is asked as if it had just sat down. No menu.
pub fn agent_target(agent: arena::Agent) -> SharedTarget {
    Arc::new(Plain(Arc::new(lbr6::AgentStrategy::new(agent))))
}

/// The target `spec` names, as the `lbr6` program names opponents: `blueprint:FILE` (a real
/// table file with its bucket tables, or a lab file with its `lab.json`; `?read=` rules as
/// there), `patched:FILE|PATCH` (that file with a patch, its bucket tables named in it), or any other name `lbr6::opponent` knows (`fold`, `call`, `agent:tag`, ...), which
/// has no menu. `small:SPEC` is the target SPEC that answers small bets sensibly ([`Small`]).
pub fn target(spec: &str, tables: Option<&Path>, load: Load) -> Result<SharedTarget, String> {
    if let Some(rest) = spec.strip_prefix("small:") {
        return Ok(Arc::new(Small(target(rest, tables, load)?)));
    }
    if let Some(rest) = spec.strip_prefix("blueprint:") {
        let (path, rules) = ReadRules::split(rest)?;
        let path = Path::new(path);
        let header = blueprint::StrategyFile::read_header(path)
            .map_err(|e| format!("{}: {e}", path.display()))?;
        return Ok(if header.table.is_some() {
            Arc::new(
                TableBlueprint::open(path, tables, load)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .with_read_rules(rules),
            )
        } else {
            Arc::new(
                lbr6::lab::open(path, load)
                    .map_err(|e| format!("{}: {e}", path.display()))?
                    .with_read_rules(rules),
            )
        });
    }
    if spec.starts_with(search::patch::PREFIX) {
        let (patched, file) = search::agents::strategy(spec)?.patched.ok_or(format!("{spec}: a patch on one of our files"))?;
        return Ok(with_patch(patched, file));
    }
    let o = lbr6::opponent(spec, tables, load)?;
    Ok(Arc::new(Plain(o.strategy)))
}

/// A target whose folds after the flop fit a bet smaller than any its menu has. A file reads such a bet as its smallest one and
/// folds as often as against that. Here its folds are cut in the proportion in which the two bets should be folded to, x / (1 + x)
/// against s / (1 + s) (x the bet, s the smallest of the menu, as shares of the pot), and what is cut is called. Everything
/// else is the target's. Not right for raises, where the raiser risks the call too; `blueprint::ReadRules::small_folds` is. A measuring instrument (`docs/research/runs/adapting/PLAN.md`, step L), not a way to play.
pub struct Small(pub SharedTarget);

impl Small {
    /// What is left of the folds at `public`, 1 where nothing changes.
    fn left(&self, public: &PublicState<'_>) -> f64 {
        self.small(public).map_or(1.0, |(x, s)| x * (1.0 + s) / (s * (1.0 + x)))
    }

    /// The bet that the player to act faces and the menu's smallest there, if the bet is smaller, after the flop and not all in.
    fn small(&self, public: &PublicState<'_>) -> Option<(f64, f64)> {
        let street = public.street();
        if street == Street::Preflop {
            return None;
        }
        let history = public.history();
        let last = history.iter().rposition(|m| matches!(m.action, Action::RaiseTo(_)))?;
        let (bet, Action::RaiseTo(to)) = (history[last], history[last].action) else {
            return None;
        };
        if bet.street != street || public.is_all_in(bet.seat as usize) {
            return None;
        }
        // The hand as it stood before the bet; its cards don't matter to a menu.
        let blinds = (public.small_blind(), public.big_blind());
        let config = Config::new(public.starting_stacks(), blinds.0, blinds.1, public.ante(), public.button()).ok()?;
        let mut before = State::from_seed(&config, 0);
        for m in &history[..last] {
            before.apply(m.action).ok()?;
        }
        let x = pot_fraction(&before, to);
        let known = self.0.menu(&PublicState::new(&before))?;
        let sizes = known.iter().filter_map(|a| if let Action::RaiseTo(y) = a { Some(pot_fraction(&before, *y)) } else { None });
        let s = sizes.fold(f64::INFINITY, f64::min);
        (s.is_finite() && x < s).then_some((x, s))
    }
}

impl Strategy for Small {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out);
        let folds = out.as_slice().iter().filter(|a| a.0 == Action::Fold).map(|a| a.1).sum::<f64>();
        let left = if folds > 0.0 { self.left(public) } else { 1.0 };
        if left < 1.0 {
            let old = out.as_slice().to_vec();
            out.clear();
            for &(action, p) in &old {
                match action {
                    Action::Fold => out.push(action, p * left),
                    Action::Call => out.push(action, p + folds * (1.0 - left)),
                    _ => out.push(action, p),
                }
            }
            if !old.iter().any(|a| a.0 == Action::Call) {
                out.push(Action::Call, folds * (1.0 - left));
            }
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.0.action_prob_for_range(public, action, hands, out);
        let left = if matches!(action, Action::Fold | Action::Call) { self.left(public) } else { 1.0 };
        if left < 1.0 {
            if action == Action::Fold {
                out.iter_mut().for_each(|p| *p *= left);
            } else {
                let mut folds = vec![0.0; hands.len()];
                self.0.action_prob_for_range(public, Action::Fold, hands, &mut folds);
                out.iter_mut().zip(folds).for_each(|(p, f)| *p += f * (1.0 - left));
            }
        }
    }
}

impl Target for Small {
    fn menu(&self, public: &PublicState<'_>) -> Option<Vec<Action>> {
        self.0.menu(public)
    }
}

/// The target as the shared strategy `lbr6` seats and reads.
pub fn as_shared(t: &SharedTarget) -> lbr6::Shared {
    Arc::new(Plain2(Arc::clone(t)))
}

struct Plain2(SharedTarget);

impl Strategy for Plain2 {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out)
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.0.action_prob_for_range(public, action, hands, out)
    }
}

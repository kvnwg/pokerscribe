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
/// there), `patched:FILE|PATCH` (that file with a patch, its bucket tables named in it), the quick bot (`quick:FILE?groups=GROUPS...`), any target without its moves rarer
/// than SHARE (`cut:SHARE:SPEC`), or any other name `lbr6::opponent` knows (`fold`, `call`, `agent:tag`, ...). The last three have no menu. `small:SPEC` is the target
/// SPEC that answers small bets sensibly ([`Small`]), `big:SPEC` the one that answers raises before the flop that are bigger than its menu's ([`Big`]).
pub fn target(spec: &str, tables: Option<&Path>, load: Load) -> Result<SharedTarget, String> {
    if let Some(rest) = spec.strip_prefix("small:") {
        return Ok(Arc::new(Small(target(rest, tables, load)?)));
    }
    if let Some(rest) = spec.strip_prefix("big:") {
        return Ok(Arc::new(Big(target(rest, tables, load)?)));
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
    if let Some(rest) = spec.strip_prefix(quick::PREFIX) {
        return Ok(Arc::new(Plain(Arc::new(quick::Quick::named(rest)?))));
    }
    if let Some(rest) = spec.strip_prefix(lbr6::cut::PREFIX) {
        let (under, name) = lbr6::Cut::split(rest)?;
        let file = as_shared(&target(name, tables, load)?);
        return Ok(Arc::new(Plain(Arc::new(lbr6::Cut { file, under }))));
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
        if public.street() == Street::Preflop {
            return None;
        }
        let (before, to) = before_the_bet(public)?;
        let x = pot_fraction(&before, to);
        let known = self.0.menu(&PublicState::new(&before))?;
        let sizes = known.iter().filter_map(|a| if let Action::RaiseTo(y) = a { Some(pot_fraction(&before, *y)) } else { None });
        let s = sizes.fold(f64::INFINITY, f64::min);
        (s.is_finite() && x < s).then_some((x, s))
    }
}

/// The hand as it stood before the last bet or raise of this street, and what it was raised to; `None` without one or if it was all in.
/// Its cards aren't the hand's: they don't matter to a menu.
fn before_the_bet(public: &PublicState<'_>) -> Option<(State, u32)> {
    let history = public.history();
    let last = history.iter().rposition(|m| matches!(m.action, Action::RaiseTo(_)))?;
    let (bet, Action::RaiseTo(to)) = (history[last], history[last].action) else {
        return None;
    };
    if bet.street != public.street() || public.is_all_in(bet.seat as usize) {
        return None;
    }
    let blinds = (public.small_blind(), public.big_blind());
    let config = Config::new(public.starting_stacks(), blinds.0, blinds.1, public.ante(), public.button()).ok()?;
    let mut before = State::from_seed(&config, 0);
    for m in &history[..last] {
        before.apply(m.action).ok()?;
    }
    Some((before, to))
}

/// The mirror of [`Small`]: a target that goes on less often against a raise before the flop that is bigger than any its menu has
/// short of all in. A file reads such a raise as its biggest and goes on as often as against that. Against a raise of x (as
/// [`pot_fraction`] counts) somebody has to go on 1 / (1 + x) of the time, so here each hand goes on (1 + s) / (1 + x) times as
/// often as in the file, s the menu's biggest. What is cut comes from its calls and is folded; its raises stay as they are. Which
/// hands a file should keep it can't say: every hand's calls are cut alike. Not against a raise that commits the raiser
/// ([`blueprint::commits`]): the file reads that as all in. A measuring instrument (`docs/research/runs/adapting/PLAN.md`, step R).
pub struct Big(pub SharedTarget);

impl Big {
    /// How often the player to act should go on, against how often the file does; 1 where nothing changes.
    fn kept(&self, public: &PublicState<'_>) -> f64 {
        self.big(public).map_or(1.0, |(x, s)| (1.0 + s) / (1.0 + x))
    }

    /// The raise that the player to act faces and the menu's biggest short of all in, if the raise is bigger, before the flop.
    fn big(&self, public: &PublicState<'_>) -> Option<(f64, f64)> {
        if public.street() != Street::Preflop {
            return None;
        }
        let (before, to) = before_the_bet(public)?;
        if blueprint::commits(&before, to) {
            return None;
        }
        let all_in = before.legal_actions().raise?.max_to;
        let known = self.0.menu(&PublicState::new(&before))?;
        let sizes = known.iter().filter_map(|a| match a {
            Action::RaiseTo(y) if *y < all_in => Some(pot_fraction(&before, *y)),
            _ => None,
        });
        let s = sizes.fold(f64::NEG_INFINITY, f64::max);
        let x = pot_fraction(&before, to);
        (s.is_finite() && x > s).then_some((x, s))
    }
}

/// What is taken from the calls of a hand that calls `call` and raises `raise`, to go on `kept` times as often.
fn from_calls(call: f64, raise: f64, kept: f64) -> f64 {
    ((call + raise) * (1.0 - kept)).min(call)
}

impl Strategy for Big {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out);
        let kept = self.kept(public);
        let call = out.prob(Action::Call);
        if kept < 1.0 && call > 0.0 {
            let old = out.as_slice().to_vec();
            let raise = old.iter().filter(|a| matches!(a.0, Action::RaiseTo(_))).map(|a| a.1).sum::<f64>();
            let cut = from_calls(call, raise, kept);
            out.clear();
            for &(action, p) in &old {
                match action {
                    Action::Fold => {}
                    Action::Call => out.push(action, p - cut),
                    _ => out.push(action, p),
                }
            }
            out.push(Action::Fold, old.iter().filter(|a| a.0 == Action::Fold).map(|a| a.1).sum::<f64>() + cut);
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.action_prob_for_range(public, action, hands, out);
        let kept = if matches!(action, Action::Fold | Action::Call) { self.kept(public) } else { 1.0 };
        if kept < 1.0 {
            let (mut folds, mut calls) = (vec![0.0; hands.len()], vec![0.0; hands.len()]);
            self.0.action_prob_for_range(public, Action::Fold, hands, &mut folds);
            self.0.action_prob_for_range(public, Action::Call, hands, &mut calls);
            for (p, (fold, call)) in out.iter_mut().zip(folds.into_iter().zip(calls)) {
                let cut = from_calls(call, (1.0 - fold - call).max(0.0), kept);
                *p += if action == Action::Fold { cut } else { -cut };
            }
        }
    }
}

impl Target for Big {
    fn menu(&self, public: &PublicState<'_>) -> Option<Vec<Action>> {
        self.0.menu(public)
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

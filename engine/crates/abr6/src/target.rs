//! The target ABR6 learns to beat: a strategy it plays against at every other seat, frozen,
//! and (for the `menu` grid) the target's own menu at the learner's decisions.

use std::path::Path;
use std::sync::Arc;

use abstract_game::Bucketer;
use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};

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
/// has no menu.
pub fn target(spec: &str, tables: Option<&Path>, load: Load) -> Result<SharedTarget, String> {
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

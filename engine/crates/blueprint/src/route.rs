//! A limp patch beside a blueprint (`docs/research/runs/phase8b/s1a/limps_approx/`): two
//! strategies of one table, the base asked everywhere except in pots where a player other than
//! the small blind limped before the player to act did anything, where the patch is asked
//! (within a scope). A blueprint without limps (Mark 3's tree, which reads a limp as the
//! smallest open) keeps its own file and training; a second file with limps on its tree is
//! trained and stored apart and plays only the limped pots.
//!
//! A limp is a call of the big blind before anyone has raised by a seat other than the small
//! blind (whose complete is on every table tree). Which strategy answers depends only on the
//! public betting, so play and the range readings (LBR6's, the search's) route alike, and a
//! seat's decisions in one hand are all answered by the same strategy unless the scope splits
//! them by street.
//!
//! Off by default: nothing routes unless a `route:` name asks for it.

use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};

use crate::buckets::Buckets;
use crate::probs::Load;
use crate::table_play::{ReadRules, TableBlueprint};

/// Which of a limped pot's decisions the patch answers.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RouteScope {
    /// Every decision after a limp.
    All,
    /// Decisions before the flop only (the base plays the flop on).
    Pre,
    /// Decisions from the flop on only (the base plays before the flop).
    Post,
    /// Every decision, when exactly one player limped before the player to act.
    One,
    /// Decisions from the flop on in a pot that reached the flop with two players after a
    /// limp, nobody having raised (the domain of [`ReadRules::limp_hu`]).
    HuPost,
}

impl RouteScope {
    pub const NAMES: [&'static str; 5] = ["all", "pre", "post", "one", "hupost"];

    pub fn parse(text: &str) -> Result<RouteScope, String> {
        Ok(match text {
            "all" => RouteScope::All,
            "pre" => RouteScope::Pre,
            "post" => RouteScope::Post,
            "one" => RouteScope::One,
            "hupost" => RouteScope::HuPost,
            _ => {
                return Err(format!(
                    "route scope {text:?}: one of {}",
                    RouteScope::NAMES.join(", ")
                ))
            }
        })
    }

    pub fn name(&self) -> &'static str {
        match self {
            RouteScope::All => "all",
            RouteScope::Pre => "pre",
            RouteScope::Post => "post",
            RouteScope::One => "one",
            RouteScope::HuPost => "hupost",
        }
    }
}

/// The limps before `seat`'s first action in the hand: calls of the big blind before any
/// raise by seats other than the small blind (and other than `seat`), up to `seat`'s first
/// move or the first raise.
pub fn limps_before(public: &PublicState<'_>, seat: usize) -> usize {
    let sb = public.small_blind_seat();
    let mut limps = 0;
    for m in public.history() {
        if m.street != Street::Preflop || m.seat as usize == seat {
            break;
        }
        match m.action {
            Action::RaiseTo(_) => break,
            Action::Call if m.seat as usize != sb => limps += 1,
            _ => {}
        }
    }
    limps
}

/// Whether the hand reached the flop with two players and nobody raised before it.
pub fn unraised_heads_up_flop(public: &PublicState<'_>) -> bool {
    if public.street() == Street::Preflop {
        return false;
    }
    let mut folded = 0;
    for m in public.history() {
        if m.street != Street::Preflop {
            break;
        }
        match m.action {
            Action::RaiseTo(_) => return false,
            Action::Fold => folded += 1,
            _ => {}
        }
    }
    public.num_players() - folded == 2
}

/// Two strategies of one table: `base` everywhere, `patch` at the limped pots' decisions its
/// scope admits.
pub struct LimpRoute<B, P> {
    base: B,
    patch: P,
    scope: RouteScope,
    decisions: AtomicU64,
    routed: AtomicU64,
}

impl<B, P> LimpRoute<B, P> {
    pub fn new(base: B, patch: P, scope: RouteScope) -> LimpRoute<B, P> {
        LimpRoute {
            base,
            patch,
            scope,
            decisions: AtomicU64::new(0),
            routed: AtomicU64::new(0),
        }
    }

    pub fn base(&self) -> &B {
        &self.base
    }

    pub fn patch(&self) -> &P {
        &self.patch
    }

    pub fn scope(&self) -> RouteScope {
        self.scope
    }

    /// Whether the patch answers for the player to act at `public`.
    pub fn routes(&self, public: &PublicState<'_>) -> bool {
        let Some(seat) = public.current_player() else {
            return false;
        };
        let limps = limps_before(public, seat);
        if limps == 0 {
            return false;
        }
        let preflop = public.street() == Street::Preflop;
        match self.scope {
            RouteScope::All => true,
            RouteScope::Pre => preflop,
            RouteScope::Post => !preflop,
            RouteScope::One => limps == 1,
            RouteScope::HuPost => unraised_heads_up_flop(public),
        }
    }

    /// The share of the decisions answered through [`Strategy::action_probs`] so far that the
    /// patch answered.
    pub fn routed_share(&self) -> f64 {
        let d = self.decisions.load(Ordering::Relaxed);
        if d == 0 {
            0.0
        } else {
            self.routed.load(Ordering::Relaxed) as f64 / d as f64
        }
    }
}

impl<B: Strategy, P: Strategy> Strategy for LimpRoute<B, P> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.decisions.fetch_add(1, Ordering::Relaxed);
        if self.routes(public) {
            self.routed.fetch_add(1, Ordering::Relaxed);
            self.patch.action_probs(public, hole, out)
        } else {
            self.base.action_probs(public, hole, out)
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        if self.routes(public) {
            self.patch.action_prob_for_range(public, action, hands, out)
        } else {
            self.base.action_prob_for_range(public, action, hands, out)
        }
    }
}

/// The table blueprints of a `route:` name.
pub type FileRoute = LimpRoute<TableBlueprint<Arc<Buckets>>, TableBlueprint<Arc<Buckets>>>;

/// One part of a `route:` name: `<file>[?tables=<dir>][&read=<rules>]` (`?` for the first
/// option, `&` for the next), opened as a table blueprint.
fn open_part(text: &str, load: Load) -> Result<TableBlueprint<Arc<Buckets>>, String> {
    let (rest, rules) = ReadRules::split(text)?;
    let (path, tables) = match rest.rsplit_once("?tables=") {
        Some((path, tables)) => (path, Some(Path::new(tables))),
        None => (rest, None),
    };
    let path = Path::new(path);
    match TableBlueprint::spec_of(path).map_err(|e| format!("{}: {e}", path.display()))? {
        Some(_) => {}
        None => return Err(format!("{}: not a table strategy file", path.display())),
    }
    TableBlueprint::open(path, tables, load)
        .map(|b| b.with_read_rules(rules))
        .map_err(|e| format!("{}: {e}", path.display()))
}

/// The router a name `route:<base>;<patch>[;<scope>]` asks for (what follows `route:`): two
/// table strategy files of the same table (players and stack), each with its own options, and
/// the scope ([`RouteScope`], `all` when left out).
pub fn open_route(rest: &str, load: Load) -> Result<FileRoute, String> {
    let parts: Vec<&str> = rest.split(';').collect();
    let (base, patch, scope) = match parts.as_slice() {
        [base, patch] => (*base, *patch, RouteScope::All),
        [base, patch, scope] => (*base, *patch, RouteScope::parse(scope)?),
        _ => {
            return Err(format!(
                "route:{rest}: route:<base>;<patch>[;<scope>], the scope one of {}",
                RouteScope::NAMES.join(", ")
            ))
        }
    };
    let base = open_part(base, load)?;
    let patch = open_part(patch, load)?;
    let (gb, gp) = (base.game(), patch.game());
    if gb.players() != gp.players() || gb.stack_bb() != gp.stack_bb() {
        return Err(format!(
            "route:{rest}: the base plays {} players at {}bb, the patch {} at {}bb",
            gb.players(),
            gb.stack_bb(),
            gp.players(),
            gp.stack_bb()
        ));
    }
    if gb.rules() != gp.rules() {
        return Err(format!(
            "route:{rest}: the two files have different table rules"
        ));
    }
    Ok(LimpRoute::new(base, patch, scope))
}

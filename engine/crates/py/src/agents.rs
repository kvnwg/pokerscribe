//! The Rust agents Python can name in `run_match`, and the adapters that make one.
//!
//! Two kinds of Rust agent can play in the arena:
//!
//! - a [`Player`] (the arena's trait: it is shown a [`View`] and returns an action), made an
//!   agent with [`Agent::of`] or [`Agent::new`];
//! - a [`Strategy`] (LBR's trait: a probability for each action), made an agent with
//!   [`strategy_agent`], which draws its action with [`View::pick`].
//!
//! [`rust_agent`] is the list Python chooses from. To let Python play a new agent, add one
//! line to it. The blueprint is named by its strategy file: `blueprint:<file>`
//! ([`blueprint_agent`]), and so is the search agent on top of it: `search:<file>`
//! ([`search_agent`]); a table file with the preflop search of pots of two is
//! `pfsearch:<file>` ([`pfsearch_agent`]), and Mark 4's six-max searcher on a table file is
//! `search6:<file>[?options]` ([`search6_agent`]).

use std::path::Path;
use std::sync::Arc;

use arena::{bots, Agent, Player, View};
use lbr::{
    ActionProbs, AlwaysCall, AlwaysFold, AlwaysRaise, CallOrRaise, PublicState, RaiseSize,
    Strategy, UniformRandom,
};
use nlhe::{Action, Card, Chips, Deal, State, MAX_PLAYERS};

/// The agents [`rust_agent`] knows, in the order `agents()` lists them.
pub const RUST_AGENTS: [&str; 15] = [
    // the arena's test bots (engine/crates/arena/src/bots.rs)
    "fold",
    "call",
    "raise",
    "minraise",
    "jam",
    "random",
    "tag",
    "tag-loose",
    "mixed",
    "mixed-loose",
    // LBR's chumps (engine/crates/lbr/src/chumps.rs), played through their Strategy
    "lbr-fold",
    "lbr-call",
    "lbr-jam",
    "lbr-call-or-raise",
    "lbr-random",
];

/// A Rust agent by name (see [`RUST_AGENTS`]), or `None` for a name it doesn't know.
///
/// The hook for the agents to come: a [`Player`] goes in as `Agent::of(name, player)`, a
/// [`Strategy`] as `strategy_agent(name, strategy)`. Both are copied into every seat and
/// thread the arena needs, so share big tables through an `Arc`.
pub fn rust_agent(name: &str) -> Option<Agent> {
    if let Some(agent) = bots::builtin(name) {
        return Some(agent);
    }
    if let Some(made) = blueprint_agent(name, 0, &nlhe::Rake::NONE) {
        return made.ok();
    }
    if let Some(made) = search_agent(name, 0) {
        return made.ok();
    }
    if let Some(made) = pfsearch_agent(name, 0) {
        return made.ok();
    }
    if let Some(made) = route_agent(name, 0, &nlhe::Rake::NONE) {
        return made.ok();
    }
    if let Some(made) = search6_agent(name, 0) {
        return made.ok();
    }
    Some(match name {
        "lbr-fold" => answering_strategy_agent(name, AlwaysFold),
        "lbr-call" => answering_strategy_agent(name, AlwaysCall),
        "lbr-jam" => answering_strategy_agent(
            name,
            AlwaysRaise {
                size: RaiseSize::AllIn,
            },
        ),
        "lbr-call-or-raise" => answering_strategy_agent(name, CallOrRaise),
        "lbr-random" => answering_strategy_agent(name, UniformRandom::Kinds),
        _ => return None,
    })
}

/// The agent a name `blueprint:<file>` asks for: the blueprint in that strategy file
/// (engine/crates/blueprint), with the bucket tables it was trained with (the directory
/// the file records), played through [`answering_strategy_agent`]. `blueprint:<file>?tables=<dir>`
/// loads the tables from `dir` instead, for a file trained on another machine; they must
/// still be the same tables (the file's checksums are checked). `?map=1` (after the tables:
/// `&map=1`) memory-maps the strategy file instead of reading it, and `&read=<rules>` (before
/// `map`) plays a table file with `blueprint::ReadRules` ([`split_options`]). `None` for any
/// other name; an error when the file or its tables can't be loaded. Play it at the stacks and
/// blinds it was trained for (`blueprint info <file>` shows them).
///
/// A table strategy file (Phase 8, a header with a table spec) plays as a
/// [`blueprint::TableBlueprint`], at a table of as many seats as it was trained for.
///
/// The table has a rake of `rake` and an ante of `ante` chips: a file trained with a rake plays
/// only at that rake, and one trained with another ante is refused ([`trained_ante`],
/// [`check_ante`]). A file trained without a rake plays at any table: the arena takes the
/// table's rake from the pot when the hand ends.
pub fn blueprint_agent(
    name: &str,
    ante: Chips,
    rake: &nlhe::Rake,
) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix("blueprint:")?;
    let (path, tables, load, read) = match split_options(rest) {
        Ok(x) => x,
        Err(e) => return Some(Err(format!("{name}: {e}"))),
    };
    let path = Path::new(path);
    let table = match blueprint::TableBlueprint::spec_of(path) {
        Ok(spec) => spec.is_some(),
        Err(e) => return Some(Err(format!("{name}: {e}"))),
    };
    if let Err(e) =
        trained_ante(name, path, Some(rake)).and_then(|trained| check_ante(name, trained, ante))
    {
        return Some(Err(e));
    }
    if !table && read != blueprint::ReadRules::default() {
        return Some(Err(format!("{name}: read= is for table strategy files")));
    }
    Some(if table {
        blueprint::TableBlueprint::open(path, tables, load)
            .map(|b| answering_strategy_agent(name, b.with_read_rules(read)))
            .map_err(|e| format!("{name}: {e}"))
    } else {
        blueprint::Blueprint::open(path, tables, load)
            .map(|b| answering_strategy_agent(name, b))
            .map_err(|e| format!("{name}: {e}"))
    })
}

/// The agent a name `route:<base>;<patch>[;<scope>]` asks for: a limp patch beside a table
/// blueprint (`blueprint::open_route`), played through [`answering_strategy_agent`]. Each
/// file may carry `?tables=<dir>` and `&read=<rules>`; both are read into memory. `None` for
/// any other name; an error when a file can't be loaded, the two don't play the same table,
/// or the base was trained at another ante than `ante` or with a rake other than the table's
/// `rake` (as [`blueprint_agent`]).
pub fn route_agent(name: &str, ante: Chips, rake: &nlhe::Rake) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix("route:")?;
    let base = rest.split(';').next().unwrap_or("");
    let checked = blueprint::ReadRules::split(base).and_then(|(base, _)| {
        let base = base.rsplit_once("?tables=").map_or(base, |(p, _)| p);
        trained_ante(name, Path::new(base), Some(rake))
            .and_then(|trained| check_ante(name, trained, ante))
    });
    if let Err(e) = checked {
        return Some(Err(e));
    }
    Some(
        blueprint::open_route(rest, blueprint::Load::Read)
            .map(|r| answering_strategy_agent(name, r))
            .map_err(|e| format!("{name}: {e}")),
    )
}

/// The agent a name `search:<file>` asks for: depth-limited search (engine/crates/search)
/// on the blueprint in that strategy file, with the leaf tables `<file>.leaf` when they are
/// there (`search leaf --strategy <file>` builds them; without them the flop's leaves are
/// checked down), and the search crate's default settings. `search:<file>?tables=<dir>`
/// loads the bucket tables from `dir`, as for the blueprint, and `?map=1` (or `&map=1`)
/// memory-maps the strategy file and the leaf tables. `None` for any other name; an
/// error when the file, its bucket tables or its leaf tables can't be loaded. Like the
/// blueprint, play it at the stacks and blinds it was trained for and at the ante it was
/// trained with (`ante`, the table's, is checked as for the blueprint). It searches without a
/// rake, as its leaf tables were built: at a raked table it plays the game it was built for
/// (the arena takes the rake), and a file trained with a rake is refused.
pub fn search_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix("search:")?;
    let (path, tables, load) = match split_options(rest) {
        Ok((_, _, _, read)) if read != blueprint::ReadRules::default() => {
            return Some(Err(format!("{name}: read= is for blueprint agents")))
        }
        Ok((path, tables, load, _)) => (path, tables, load),
        Err(e) => return Some(Err(format!("{name}: {e}"))),
    };
    if let Err(e) = trained_ante(name, Path::new(path), None)
        .and_then(|trained| check_ante(name, trained, ante))
    {
        return Some(Err(e));
    }
    Some(
        search::SearchAgent::open(Path::new(path), tables, search::Settings::default(), load)
            .map(|s| strategy_agent(name, s))
            .map_err(|e| format!("{name}: {e}")),
    )
}

/// The agent a name `pfsearch:<file>` asks for: a table strategy file (Phase 8) played as
/// its blueprint, with the preflop search of pots of two on (ROADMAP 4.1 item 2c,
/// `search::table_preflop`, its default settings: Pluribus's rule of one big blind). It
/// needs the file's preflop leaf tables, `<file>.pfleaf` (`search leaf --start flop
/// --strategy <file>`). The options are the blueprint's: `?tables=<dir>`, `&read=<rules>`
/// (the blueprint's reading, `blueprint::ReadRules`) and `&map=1` ([`split_options`]). A
/// heads-up file is refused: its preflop search is the search agent's preflop option. It
/// is played through [`strategy_agent`], as the search agent is. `None` for any other name;
/// an error when the file, its tables or its preflop leaf tables can't be loaded.
pub fn pfsearch_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix(search::table_preflop::PREFIX)?;
    Some(pfsearch(name, rest, Some(ante)).map(|(agent, _)| strategy_agent(name, agent)))
}

/// The table blueprint with the preflop search on that a `pfsearch:` name asks for (`rest`,
/// the name after its prefix; the options as [`split_options`] reads them) and the ante its
/// file was trained with, refused before it is opened when `ante` is given and isn't that;
/// errors name `name`. Its default settings (`TablePreflopSettings::default`) unless the
/// name's preflop options (`pf-trigger=`, `pf-target=`, `pf-iters=`, `pf-leaf-choice=`,
/// `pf-play=`, `pf-floor=`, `pf-leaf=`, after the others: `table_preflop::split_settings`)
/// say otherwise, as in `search lbr6`.
pub(crate) fn pfsearch(
    name: &str,
    rest: &str,
    ante: Option<Chips>,
) -> Result<(search::table_preflop::TablePreflop, Chips), String> {
    let (rest, settings) =
        search::table_preflop::split_settings(rest).map_err(|e| format!("{name}: {e}"))?;
    let (path, tables, load, read) = split_options(rest).map_err(|e| format!("{name}: {e}"))?;
    let path = Path::new(path);
    match blueprint::TableBlueprint::spec_of(path) {
        Ok(Some(_)) => {}
        Ok(None) => return Err(format!("{name}: pfsearch: is for table strategy files")),
        Err(e) => return Err(format!("{name}: {e}")),
    }
    let trained = trained_ante(name, path, None)?;
    if let Some(ante) = ante {
        check_ante(name, trained, ante)?;
    }
    let agent = search::table_preflop::TablePreflop::open(path, tables, read, Some(settings), load)
        .map_err(|e| format!("{name}: {e}"))?;
    Ok((agent, trained))
}

/// The agent a name `search6:<file>[?options]` asks for: Mark 4's six-max searcher
/// (`search::six::Search6`, Phase 8b) on that table strategy file, Mark 3 before the flop and
/// in pots of three or more, Phase 7's search in pots of two. It needs the leaf tables of the
/// file's two-player turn starts (`<file>.leaf`, `search leaf --strategy <file> --lanes 16`,
/// or `leaf=<file>`). The options are `search::seat6`'s, in any order: `tables=<dir>`,
/// `leaf=<file>`, `read=<rules>` (R0 is `read=never-all-in`), `map=1`, `iters=F/T/R`,
/// `work=F/T/R`, `min=N` and the others there (`preflop=two`: the table's preflop search of pots
/// of two before the flop, its leaf tables `<file>.pfleaf`). A heads-up file is refused.
/// Played through [`strategy_agent`], as the search agent is. `None` for any other name; an
/// error when the name can't be read or the file, its tables or its leaf tables can't be
/// loaded.
pub fn search6_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix(search::seat6::PREFIX)?;
    Some(search6(name, rest).and_then(|(agent, trained)| {
        check_ante(name, trained, ante)?;
        Ok(strategy_agent(name, agent))
    }))
}

/// The searcher a `search6:` name asks for (`rest`, the name after its prefix) and the ante
/// its file was trained with; errors name `name`.
pub(crate) fn search6(name: &str, rest: &str) -> Result<(search::six::Search6, Chips), String> {
    let named = search::seat6::Named::parse(rest).map_err(|e| format!("{name}: {e}"))?;
    named.not_x().map_err(|e| format!("{name}: {e}"))?;
    match blueprint::TableBlueprint::spec_of(&named.strategy) {
        Ok(Some(_)) => {}
        Ok(None) => return Err(format!("{name}: search6: is for table strategy files")),
        Err(e) => return Err(format!("{name}: {e}")),
    }
    let trained = trained_ante(name, &named.strategy, None)?;
    let agent = named
        .open(None, blueprint::Load::Read)
        .map_err(|e| format!("{name}: {e}"))?;
    Ok((agent, trained))
}

/// L3's X for an `adapt=on` `search6:` name (`rest`, the name after its prefix), in the
/// simulator's environment (`search::adapt_host::simulator_x`), and the ante its file was
/// trained with; errors name `name`. Only [`crate::strategy::Strategy`] opens one, after its
/// tripwire; `run_match` refuses the name ([`search6`]).
pub(crate) fn search6_x(name: &str, rest: &str) -> Result<(search::adapt::Adapt, Chips), String> {
    let named = search::seat6::Named::parse(rest).map_err(|e| format!("{name}: {e}"))?;
    if named.adapt.is_none() {
        return Err(format!("{name}: not an adapt=on name"));
    }
    search::adapt_host::for_simulator(&named).map_err(|e| format!("{name}: {e}"))?;
    match blueprint::TableBlueprint::spec_of(&named.strategy) {
        Ok(Some(_)) => {}
        Ok(None) => return Err(format!("{name}: search6: is for table strategy files")),
        Err(e) => return Err(format!("{name}: {e}")),
    }
    let trained = trained_ante(name, &named.strategy, None)?;
    let x = search::adapt_host::simulator_x(&named, blueprint::Load::Read)
        .map_err(|e| format!("{name}: {e}"))?;
    Ok((x, trained))
}

/// The ante a strategy file was trained with, read from its header alone, or an error naming
/// `name` when it was trained with a rake it can't play here (Phase 10): a blueprint plays a
/// raked strategy only at a table with the same rake (`table`); the searchers and
/// [`crate::strategy`]'s strategies (`table` None) play without one, so they refuse it. A
/// strategy trained without a rake plays at any table.
pub(crate) fn trained_ante(
    name: &str,
    path: &Path,
    table: Option<&nlhe::Rake>,
) -> Result<Chips, String> {
    let game = blueprint::StrategyFile::read_header(path)
        .map_err(|e| format!("{name}: {e}"))?
        .game;
    let rake = game.rake();
    if rake.is_none() || table == Some(&rake) {
        return Ok(game.ante);
    }
    Err(match table {
        Some(table) => format!(
            "{name}: the strategy was trained with a rake of {} and the table's is {}",
            rake_text(&rake),
            rake_text(table)
        ),
        None => format!(
            "{name}: the strategy was trained with a rake of {} and this agent plays without one \
             in the Python bindings",
            rake_text(&rake)
        ),
    })
}

/// A rake in chips as the errors write it.
fn rake_text(rake: &nlhe::Rake) -> String {
    if rake.is_none() {
        return "none".into();
    }
    format!(
        "{} basis points, cap {:?} chips, no flop no drop {}",
        rake.basis_points, rake.cap, rake.no_flop_no_drop
    )
}

/// [`blueprint::check_ante`] for a strategy trained with an ante of `trained` chips at a
/// table whose ante is `table`, nothing asked (Python can't ask), the error naming `name`.
pub(crate) fn check_ante(name: &str, trained: Chips, table: Chips) -> Result<(), String> {
    match blueprint::check_ante(trained, table, false) {
        Ok(()) => Ok(()),
        Err(_) => Err(format!(
            "{name}: the strategy was trained with an ante of {trained} chips and the table's \
             is {table}"
        )),
    }
}

/// `<file>?tables=<dir>` as the file and the tables' directory (`None` without one).
pub(crate) fn split_tables(rest: &str) -> (&str, Option<&Path>) {
    match rest.rsplit_once("?tables=") {
        Some((path, tables)) => (path, Some(Path::new(tables))),
        None => (rest, None),
    }
}

/// `<file>[?tables=<dir>][?read=<rules>][?map=1]` (each option after the first with `&`
/// instead of `?`, in this order: `<file>?tables=<dir>&read=never-all-in&map=1`) as the file,
/// the tables' directory, how the files are opened and the blueprint's read rules: `map=1`
/// (or `map=on`) memory-maps the strategy file and the leaf tables rather than reading them
/// into memory (`blueprint::Load`; the same play, bit for bit, in a fraction of the memory),
/// `map=0` (or `map=off`, the default) reads them; another `map=` value is an error. `read=`
/// is `blueprint::ReadRules` (ROADMAP 4.1 item 2), the default without it.
pub(crate) fn split_options(
    rest: &str,
) -> Result<(&str, Option<&Path>, blueprint::Load, blueprint::ReadRules), String> {
    let (rest, load) = match rest.rsplit_once(['?', '&']) {
        Some((head, last)) => match last.strip_prefix("map=") {
            Some("1" | "on") => (head, blueprint::Load::Map),
            Some("0" | "off") => (head, blueprint::Load::Read),
            Some(other) => return Err(format!("map={other}: map=1 or map=0")),
            None => (rest, blueprint::Load::Read),
        },
        None => (rest, blueprint::Load::Read),
    };
    let (rest, read) = blueprint::ReadRules::split(rest)?;
    let (path, tables) = split_tables(rest);
    Ok((path, tables, load, read))
}

/// An agent that plays a [`Strategy`]: at each decision it asks the strategy for its action
/// probabilities and draws one with [`View::pick`], so a match repeats exactly. It reports
/// the probabilities ([`Player::probabilities`]), so AIVAT corrects its choices. It doesn't
/// say what it would play at situations the hand didn't reach: for the search agent each
/// answer would be a search.
pub fn strategy_agent<S>(name: &str, strategy: S) -> Agent
where
    S: Strategy + Send + 'static,
{
    seat_strategy(name, strategy, false)
}

/// [`strategy_agent`] that also says what the strategy would play at any situation
/// ([`Player::chances_at`]), so AIVAT values the other players' actions by its answers. For
/// a strategy that is cheap to ask and depends only on the public state and the cards, as a
/// blueprint and LBR's chumps do.
pub fn answering_strategy_agent<S>(name: &str, strategy: S) -> Agent
where
    S: Strategy + Send + 'static,
{
    seat_strategy(name, strategy, true)
}

fn seat_strategy<S>(name: &str, strategy: S, answers: bool) -> Agent
where
    S: Strategy + Send + 'static,
{
    let strategy = Arc::new(strategy);
    Agent::new(name, move || {
        Box::new(StrategyPlayer {
            strategy: Arc::clone(&strategy),
            probs: ActionProbs::new(),
            weights: Vec::new(),
            answers,
        })
    })
}

/// A [`Strategy`] seated at the table.
pub struct StrategyPlayer<S> {
    strategy: Arc<S>,
    probs: ActionProbs,
    weights: Vec<f64>,
    answers: bool,
}

impl<S: Strategy + Send> Player for StrategyPlayer<S> {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        self.probs.clear();
        self.strategy
            .action_probs(&PublicState::new(&state), view.hole(), &mut self.probs);
        self.weights.clear();
        self.weights
            .extend(self.probs.as_slice().iter().map(|&(_, p)| p.max(0.0)));
        if self.weights.iter().sum::<f64>() <= 0.0 {
            // An empty distribution breaks the Strategy contract: hand back an action that
            // is never legal, so the arena counts it (as an illegal action) and replaces it.
            return Action::RaiseTo(0);
        }
        self.probs.as_slice()[view.pick(&self.weights)].0
    }

    /// The strategy's probabilities: the action was drawn from them with `View::pick`, so
    /// AIVAT can take the luck of this agent's choices out of its result.
    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(self.probs.as_slice())
    }

    /// What the strategy plays at any view: AIVAT values an action by these answers.
    fn chances_at(&self, view: &View<'_>, out: &mut Vec<(Action, f64)>) -> bool {
        if !self.answers {
            return false;
        }
        let state = visible_state(view);
        let mut probs = ActionProbs::new();
        self.strategy
            .action_probs(&PublicState::new(&state), view.hole(), &mut probs);
        out.extend_from_slice(probs.as_slice());
        true
    }
}

/// What `view` shows, as an nlhe [`State`]: the same table, the same betting and the same
/// board cards face up, this seat's own cards, and at a showdown the cards turned up
/// ([`View::shown`]). Every other card (the other seats' hole cards, the board still to
/// come) is made up: the lowest cards not in sight. A [`PublicState`] of it is the public
/// situation for a [`Strategy`]; the Python `View` is built on it, so the real hidden cards
/// never reach Python.
pub fn visible_state(view: &View<'_>) -> State {
    let n = view.num_players();
    let shown: Vec<Option<[Card; 2]>> = (0..n).map(|seat| view.shown(seat)).collect();
    let mut used = 0u64;
    for &c in shown.iter().flatten().flatten().chain(view.board()) {
        used |= 1 << c;
    }
    let mut spare = (0..52 as Card).filter(move |&c| used & (1 << c) == 0);
    let mut hole = [[0 as Card; 2]; MAX_PLAYERS];
    for (pair, seen) in hole.iter_mut().zip(&shown) {
        *pair = match seen {
            Some(cards) => *cards,
            None => [spare.next().unwrap(), spare.next().unwrap()],
        };
    }
    let mut board = [0 as Card; 5];
    for (k, slot) in board.iter_mut().enumerate() {
        *slot = match view.board().get(k) {
            Some(&c) => c,
            None => spare.next().unwrap(),
        };
    }
    let deal = Deal::new(&hole[..n], board).expect("distinct cards");
    let mut state = State::new(&view.config(), deal).expect("a valid deal");
    for m in view.history() {
        state.apply(m.action).expect("the history was legal");
    }
    state
}

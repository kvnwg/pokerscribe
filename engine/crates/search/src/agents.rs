//! Every agent by name: the one opener behind the one list of names (`arena::names`,
//! `engine/crates/arena/agents.json`). The Python bindings, the spot bank and the exam open their
//! agents here; `lbr6` and `search lbr6` read the same names, with `lbr6`'s old short names kept.
//!
//! Two kinds of agent can play in the arena:
//!
//! - a [`Player`] (the arena's trait: it is shown a [`View`] and returns an action), made an
//!   agent with [`Agent::of`] or [`Agent::new`];
//! - a [`Strategy`] (LBR's trait: a probability for each action), made an agent with
//!   [`strategy_agent`], which draws its action with [`View::pick`].
//!
//! To add an agent: an entry in `agents.json` and an arm in [`agent`] (and in [`strategy`] when
//! it can say its chances). An agent that remembers players does it in its [`Player`]
//! ([`Player::begin_session`], [`View::player_id`], [`Player::end_hand`]).

use std::collections::HashMap;
use std::path::Path;
use std::sync::{Arc, Mutex};

use abstract_game::Bucketer;
use arena::{bots, names, simbots, Agent, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Deal, State, MAX_PLAYERS};

use crate::grow::{self, Grow, Note};
use crate::over::Over;
use crate::six::{Limit, Search6};

/// A strategy every seat and thread shares.
pub type Shared = Arc<dyn Strategy + Send + Sync>;
/// A table strategy file with its bucket tables.
pub type Table = Arc<blueprint::TableBlueprint<Arc<blueprint::Buckets>>>;

/// The names of the list that take nothing after them and play in the engine.
pub fn plain_names() -> Vec<&'static str> {
    let plain = names::all().iter().filter(|e| !e.is_prefix() && e.seated_by == "engine");
    plain.map(|e| e.name.as_str()).collect()
}

/// The agent `name` asks for, at a table with this ante and rake; an error for a name that isn't
/// on the list, one that plays in Python, or a file that can't be opened or was trained for
/// another table. Load big files once: an [`Agent`] can seat any number of players.
///
/// With fewer players than its files were made for, it is shown the hand with empty chairs ([`crate::chairs`]).
pub fn agent(name: &str, ante: Chips, rake: &nlhe::Rake) -> Result<Agent, String> {
    let made = agent_as_it_is(name, ante, rake)?;
    Ok(match crate::chairs::chairs_of(name)? {
        Some(chairs) => arena::filled(made, chairs),
        None => made,
    })
}

/// [`agent`] for the one table its files were made for.
fn agent_as_it_is(name: &str, ante: Chips, rake: &nlhe::Rake) -> Result<Agent, String> {
    let entry = names::known(name)?;
    if entry.seated_by != "engine" {
        return Err(format!("{name}: plays in Python, not in the engine"));
    }
    if let Some(made) = blueprint_agent(name, ante, rake)
        .or_else(|| search_agent(name, ante))
        .or_else(|| pfsearch_agent(name, ante))
        .or_else(|| route_agent(name, ante, rake))
        .or_else(|| search6_agent(name, ante))
        .or_else(|| council_agent(name, ante))
        .or_else(|| both_agent(name, ante))
        .or_else(|| ask_agent(name, ante))
        .or_else(|| think_agent(name, ante, rake))
        .or_else(|| outside_agent(name, ante))
        .or_else(|| shelf_agent(name, ante))
        .or_else(|| over_agent(name, ante))
        .or_else(|| borrow_agent(name, ante))
        .or_else(|| nearer_agent(name, ante))
        .or_else(|| depth_agent(name, ante))
        .or_else(|| patched_agent(name, ante))
        .or_else(|| yardstick_agent(name, ante))
    {
        return made;
    }
    if name.starts_with(simbots::PREFIX) {
        return simbots::agent(name);
    }
    if let Some(agent) = bots::builtin(name) {
        return Ok(agent);
    }
    Ok(shared_agent(name, strategy_as_it_is(name)?.strategy, true))
}

/// A strategy opened by name.
pub struct Opened {
    pub strategy: Shared,
    /// The ante it was trained with (0 for the test players).
    pub ante: Chips,
    /// The strategy file itself, when that is all it is.
    pub table: Option<Table>,
    /// What works a flop's leaf values out on the spot, for a strategy that can ([`crate::live`]).
    pub leaves: Option<Arc<dyn crate::live::LeafWorker + Send + Sync>>,
    /// A strategy file with a patch, and the file under it.
    pub patched: Option<(Arc<crate::patch::Patched>, Table)>,
    /// What reads the moves for a searcher on a file that borrows another one's play before the flop, and the file itself.
    pub borrowed: Option<(Arc<crate::borrow::Reader>, Table)>,
}

/// The strategy `name` asks for, for whoever reads its chances (the attackers, the spot bank, the
/// app's seat in the simulator). An error for a name that isn't on the list or can't say its
/// chances, and for a file trained with a rake.
///
/// Its chances are also right with fewer players than its files were made for ([`crate::chairs`]). Whoever takes the file itself ([`Opened::table`] and the
/// others) has to see to that himself.
pub fn strategy(name: &str) -> Result<Opened, String> {
    let opened = strategy_as_it_is(name)?;
    Ok(match crate::chairs::chairs_of(name)? {
        Some(chairs) => Opened { strategy: Arc::new(crate::chairs::Filled::new(name, opened.strategy, chairs)), ..opened },
        None => opened,
    })
}

/// [`strategy`] for the one table its files were made for.
fn strategy_as_it_is(name: &str) -> Result<Opened, String> {
    let entry = names::known(name)?;
    if !entry.strategy {
        return Err(format!("{name}: it plays, but can't say its chances for a hand"));
    }
    let opened = |strategy: Shared, ante| Opened {
        strategy,
        ante,
        table: None,
        leaves: None,
        patched: None,
        borrowed: None,
    };
    if let Some(rest) = name.strip_prefix("route:") {
        let route = blueprint::open_route(rest, blueprint::Load::Read)?;
        let base = rest.split(';').next().unwrap_or("");
        let (base, _) = blueprint::ReadRules::split(base)?;
        let ante = trained_ante(name, Path::new(split_tables(base).0), None)?;
        return Ok(opened(Arc::new(route), ante));
    }
    if let Some(rest) = name.strip_prefix(outside::plcp::reader::PREFIX) {
        let reader = Arc::new(outside::plcp::reader::Reader::named(rest)?);
        return Ok(Opened { leaves: Some(reader.clone()), ..opened(reader, 0) });
    }
    if let Some(rest) = name.strip_prefix(lbr6::cut::PREFIX) {
        let (under, name) = lbr6::Cut::split(rest)?;
        let of = strategy_as_it_is(name)?;
        return Ok(opened(Arc::new(lbr6::Cut { file: of.strategy, under }), of.ante));
    }
    if let Some(rest) = name.strip_prefix(quick::PREFIX) {
        return Ok(opened(Arc::new(quick::Quick::named(rest)?), 0));
    }
    if let Some(rest) = name.strip_prefix("blueprint:") {
        let (path, tables, load, read) = split_options(rest).map_err(|e| format!("{name}: {e}"))?;
        let path = Path::new(path);
        let table = blueprint::TableBlueprint::spec_of(path)
            .map_err(|e| format!("{name}: {e}"))?
            .is_some();
        let ante = trained_ante(name, path, None)?;
        if !table && read != blueprint::ReadRules::default() {
            return Err(format!("{name}: read= is for table strategy files"));
        }
        if table {
            let b: Table = blueprint::TableBlueprint::shared(path, tables, load, read).map_err(|e| format!("{name}: {e}"))?;
            return Ok(Opened {
                table: Some(b.clone()),
                leaves: Some(b.clone()),
                ..opened(b, ante)
            });
        }
        return blueprint::Blueprint::open(path, tables, load)
            .map(|b| opened(Arc::new(b), ante))
            .map_err(|e| format!("{name}: {e}"));
    }
    if let Some(rest) = name.strip_prefix(crate::seat6::PREFIX) {
        return search6(name, rest).map(|(agent, ante)| opened(Arc::new(agent), ante));
    }
    if let Some(rest) = name.strip_prefix(crate::table_preflop::PREFIX) {
        return pfsearch(name, rest, None).map(|(agent, ante)| opened(Arc::new(agent), ante));
    }
    if let Some(read) = council_reader(name, None) {
        return read.map(|council| opened(council, 0));
    }
    if let Some(both) = both_named(name, 0) {
        return both.map(|both| opened(Arc::new(crate::both::Read::new(both)), 0));
    }
    if let Some(rest) = name.strip_prefix(crate::ask::PREFIX) {
        let (words, under) = crate::ask::split(rest)?;
        let under = strategy_as_it_is(under)?;
        return Ok(opened(Arc::new(crate::ask::Laid::to_strangers(words, under.strategy)), under.ante));
    }
    if let Some(shelf) = shelf_reader(name) {
        return shelf.map(|(shelf, ante)| opened(shelf, ante));
    }
    if let Some(over) = over_reader(name) {
        needs_no_council(name)?;
        return over.map(|(agent, ante)| opened(agent, ante));
    }
    if let Some(borrow) = borrow_files(name) {
        return borrow.map(|(borrow, files, ante)| Opened {
            leaves: files.as_ref().map(|f| f.1.clone() as _),
            borrowed: files,
            ..opened(borrow, ante)
        });
    }
    if let Some(nearer) = nearer_reader(name) {
        return nearer.map(|(nearer, ante)| opened(nearer, ante));
    }
    if let Some(depth) = depth_reader(name) {
        return depth.map(|(depth, ante)| opened(depth, ante));
    }
    if let Some(yardstick) = yardstick_reader(name) {
        return yardstick.map(|(yardstick, ante)| opened(yardstick, ante));
    }
    if let Some(patched) = patched_file(name) {
        // From the flop on a patched file plays as the file, so the file works its leaf values out.
        return patched.map(|(patched, file, ante)| Opened {
            leaves: file.clone().map(|f| f as _),
            patched: file.map(|f| (patched.clone(), f)),
            ..opened(patched, ante)
        });
    }
    // LBR's test players and the wrappers around another name: LBR6 opens them.
    lbr6::opponent(name, None, blueprint::Load::Read).map(|o| opened(o.strategy, 0))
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
        blueprint::TableBlueprint::shared(path, tables, load, read)
            .map(|b| shared_agent(name, b, true))
            .map_err(|e| format!("{name}: {e}"))
    } else {
        blueprint::Blueprint::open(path, tables, load)
            .map(|b| answering_strategy_agent(name, b))
            .map_err(|e| format!("{name}: {e}"))
    })
}

/// The agent a name `think:<file>` asks for: a known bad version ([`crate::think`]) on a table
/// strategy file, the options as [`split_options`] reads them, then `&n=` and `&heat=`.
pub fn think_agent(name: &str, ante: Chips, rake: &nlhe::Rake) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix(crate::think::PREFIX)?;
    let open = || {
        let (rest, n, heat) = crate::think::split(rest)?;
        let (path, tables, load, read) = split_options(rest)?;
        let path = Path::new(path);
        check_ante(name, trained_ante(name, path, Some(rake))?, ante)?;
        let base = blueprint::TableBlueprint::open(path, tables, load).map_err(|e| e.to_string())?;
        Ok(crate::think::agent(name, Arc::new(base.with_read_rules(read)), n, heat))
    };
    Some(open().map_err(|e: String| format!("{name}: {e}")))
}

/// Our own play before the flop from the book at `path`, for a searcher on `base`: the same file with its answers, under the same patch. What is large is shared.
fn booked(path: &str, base: &Opened) -> Result<crate::over::Mine, String> {
    let file = base.table.as_ref().or(base.patched.as_ref().map(|x| &x.1)).ok_or("book= goes with one of our own files, blueprint:FILE")?;
    let mut rules = file.read_rules();
    if rules.book.is_some() {
        return Err("book= or read=book:, one of them: with read= everybody is read by it".into());
    }
    let id = blueprint::BookId::open(Path::new(path)).map_err(|e| format!("book={e}"))?;
    if !id.book().fits(file.game().tree(), file.game().buckets()[0]) {
        return Err(format!("book={path}: a book of another file"));
    }
    rules.book = Some(id);
    let twin: Table = Arc::new(file.read_otherwise(rules));
    Ok(match &base.patched {
        None => crate::over::Mine { play: twin.clone(), read: twin },
        Some((patched, _)) => {
            let patched = Arc::new(crate::patch::Patched { file: twin.clone() as Shared, patch: patched.patch.clone() });
            crate::over::Mine { play: patched.clone(), read: Arc::new(crate::patch::Reader { patched, file: twin }) }
        }
    })
}

/// The searcher a name `over:OPTIONS@NAME` asks for ([`crate::over`]), and the ante its strategy was trained with. On
/// one of our own files, with a patch or without, it takes that file's menu and its reading of moves. `None` for any other name.
#[allow(clippy::type_complexity)]
pub fn over_reader(name: &str) -> Option<Result<(Arc<Over<dyn Strategy + Send + Sync>>, Chips), String>> {
    let rest = name.strip_prefix(crate::over::PREFIX)?;
    let open = || {
        if crate::shelf::under(name).is_some() {
            return Err("a shelf has a searcher for each book, not one: it can't be opened as a single one".into());
        }
        let named = crate::over::Named::parse(rest)?;
        let live = named.settings.live.is_some() || named.settings.live_turn.is_some();
        let base = strategy_as_it_is(&named.base)?;
        // A patch changes neither the file's menu nor its reading of moves, but for the spots that it answers.
        let file = base.table.as_ref().or(base.patched.as_ref().map(|x| &x.1)).or(base.borrowed.as_ref().map(|x| &x.1));
        let menus = match (&named.menu, file) {
            (None, Some(file)) => file.game().menus().clone(),
            (menu, _) => {
                let menu = menu.as_deref().unwrap_or("six-lean");
                abstract_game::TableMenus::by_name(menu).ok_or_else(|| format!("menu={menu}: no such menu"))?
            }
        };
        let adviser = named.adviser.map(|words| adviser_on(words, &named.base, &base)).transpose()?;
        let lean = named.lean.map(|words| lean_on(words, &named.base, &base)).transpose()?;
        let mine = named.book.as_deref().map(|book| booked(book, &base)).transpose()?;
        let over = Over::new(base.strategy, Arc::new(menus), named.settings, Limit::default(), named.turn)?.guessing(named.guess)?.staying(named.near).staying_on_the_river(named.near_river).offering(named.more);
        let crowd = named.many.map(|rounds| {
            let file = base.table.as_ref().or(base.patched.as_ref().map(|x| &x.1)).ok_or("many= thinks on one of our own files, blueprint:FILE")?;
            let near = named.near.expect("the name was checked");
            let crowd = crate::yardstick::Yardstick::new(Arc::clone(file), crate::yardstick::Settings::crowd(rounds, near.floor, near.rule.unless_lost));
            Ok::<_, String>(match &base.patched {
                Some((patched, file)) => crowd.reading(Arc::new(crate::patch::Reader { patched: Arc::clone(patched), file: Arc::clone(file) as _ })),
                None => crowd,
            })
        });
        let over = match crowd {
            Some(crowd) => over.with_a_crowd(Arc::new(crowd?)),
            None => over,
        };
        let over = match (base.table, base.patched, base.borrowed) {
            (Some(file), ..) => over.read_by(file),
            (None, Some((patched, file)), _) => over.read_by(Arc::new(crate::patch::Reader { patched, file })),
            (None, None, Some((reader, _))) => over.read_by(reader),
            (None, None, None) => over,
        };
        let over = match mine {
            Some(mine) => over.by_a_book(mine),
            None => over,
        };
        let over = match adviser {
            Some(adviser) => over.advised_by(Arc::new(adviser)),
            None => over,
        };
        let over = match lean {
            Some(lean) => over.leaning(Arc::new(lean)),
            None => over,
        };
        let over = match &named.told {
            Some(them) => over.told(strategy_as_it_is(them)?.strategy),
            None => over,
        };
        let over = match (live, base.leaves) {
            (false, _) => over,
            (true, Some(leaves)) => over.looking_on(leaves),
            (true, None) => return Err("live= and live-turn= need one of our files or the outside bot's".into()),
        };
        Ok((Arc::new(over), base.ante))
    };
    Some(open().map_err(|e: String| format!("{name}: {e}")))
}

/// The adviser of a searcher on `opened`, which `base` names: our own file and those that `words` name, all read as `base` is, and our own
/// file's bets.
fn adviser_on(words: crate::adviser::Words, base: &str, opened: &Opened) -> Result<crate::adviser::Adviser, String> {
    let others: Vec<_> = std::iter::once((words.file.clone(), words.cards.clone())).chain(words.and.iter().cloned()).collect();
    let (ours, others, menus) = files_beside(&others, base, opened).map_err(|e| format!("adviser= {e}"))?;
    Ok(crate::adviser::Adviser::new(words, ours, others.into_iter().map(|x| x.0).collect(), Arc::new(menus)))
}

/// The same for the files that its solves lean on ([`crate::lean`]).
fn lean_on(words: crate::lean::Words, base: &str, opened: &Opened) -> Result<crate::lean::Lean, String> {
    let (ours, others, _) = files_beside(&words.on, base, opened).map_err(|e| format!("lean= {e}"))?;
    let (by_files, (others, tables)) = (words.ends.iter().any(|x| matches!(x, crate::lean::Later::Files | crate::lean::Later::Hand)), others.into_iter().unzip::<_, _, Vec<_>, Vec<Table>>());
    if by_files && !(1..=crate::leaf::CHOICES).contains(&tables.len()) {
        return Err(format!("lean-ends=files and lean-ends=hand need lean-on= beside them, and have room for {} files", crate::leaf::CHOICES));
    }
    let lean = crate::lean::Lean::new(words, ours, others);
    Ok(if by_files { lean.going_on_by(tables.into_iter().map(|t| t as _).collect()) } else { lean })
}

/// Our own file, `others` read as it is, and our own file's bets, for a searcher on `opened`, which `base` names.
#[allow(clippy::type_complexity)]
fn files_beside(others: &[(String, String)], base: &str, opened: &Opened) -> Result<(crate::adviser::Them, Vec<(crate::adviser::Them, Table)>, abstract_game::TableMenus), String> {
    let under = base.strip_prefix(crate::patch::PREFIX).map_or(base, |x| x.rsplit_once('|').map_or(x, |y| y.0));
    let how = under.strip_prefix("blueprint:").ok_or("is for a searcher on one of our own files, blueprint:FILE?tables=DIR, with a patch or without")?;
    let how = how.split_once("?tables=").and_then(|(_, x)| x.find('&').map(|at| &x[at..])).unwrap_or("");
    let (ours, file): (Arc<dyn crate::table::ActionModel + Send + Sync>, _) = match (&opened.table, &opened.patched) {
        (Some(file), _) => (file.clone(), file),
        (None, Some((patched, file))) => (Arc::new(crate::patch::Reader { patched: Arc::clone(patched), file: Arc::clone(file) as _ }), file),
        (None, None) => return Err("is for a searcher on a table strategy file of ours".into()),
    };
    let them = |plays: &Shared, reads| crate::adviser::Them { plays: Arc::clone(plays), reads: Some(reads) };
    let open = |file: &str, cards: &str| {
        let name = format!("blueprint:{file}?tables={cards}{how}");
        let other = strategy_as_it_is(&name)?;
        check_ante(&name, other.ante, opened.ante)?;
        let table = other.table.clone().ok_or(format!("{name}: a table strategy file is needed"))?;
        Ok::<_, String>((them(&other.strategy, table.clone()), table))
    };
    let others = others.iter().map(|(f, c)| open(f, c)).collect::<Result<Vec<_>, _>>()?;
    Ok((them(&opened.strategy, ours), others, file.game().menus().clone()))
}

/// Whether the searcher `name` asks its second file, or leans on files, only while a council is shut.
fn waits_for_a_council(name: &str) -> Result<bool, String> {
    let Some(rest) = name.strip_prefix(crate::over::PREFIX).filter(|_| crate::shelf::under(name).is_none()) else { return Ok(false) };
    let named = crate::over::Named::parse(rest)?;
    Ok(named.adviser.is_some_and(|words| words.shut_only) || named.lean.is_some_and(|words| words.shut_only))
}

/// An error for a searcher that waits for a council, where it is to play without one.
pub fn needs_no_council(name: &str) -> Result<(), String> {
    match waits_for_a_council(name)? {
        true => Err(format!("{name}: adviser-when=shut and lean-when=shut are for both:COUNCIL|SEARCHER, there is no council here that could be open")),
        false => Ok(()),
    }
}

/// A searcher's words without those of its adviser. One that thinks nowhere (`streets=none`) is nothing without them: then the river's thinker stands for it, and the
/// adviser, once it is put back in, says that it doesn't think.
fn without_the_adviser(options: &str) -> String {
    let left = options.split('&').filter(|o| !o.starts_with("adviser=") && !o.starts_with("adviser-"));
    left.map(|o| if o == "streets=none" { "streets=river" } else { o }).collect::<Vec<_>>().join("&")
}

/// The name of the searcher that `name` is but for its `adviser=` and the words beside it, and that adviser, if it has them: [`crate::over::Over::advised_by`] makes the
/// one of the other, and the two think only once.
pub fn over_without_adviser(name: &str) -> Option<Result<(String, Arc<crate::adviser::Adviser>), String>> {
    let rest = name.strip_prefix(crate::over::PREFIX)?;
    let (options, base) = rest.split_once('@')?;
    let open = || {
        let words = crate::over::Named::parse(rest)?.adviser.ok_or("adviser= is missing")?;
        Ok((format!("{}{}@{base}", crate::over::PREFIX, without_the_adviser(options)), Arc::new(adviser_on(words, base, &strategy_as_it_is(base)?)?)))
    };
    options.split('&').any(|o| o.starts_with("adviser=") || o.starts_with("adviser-")).then(|| open().map_err(|e: String| format!("{name}: {e}")))
}

/// The name of the searcher that `name` is but for its `unless=odd`, if it has that word: [`crate::over::Over::resting`] makes the one of the other, and
/// the two think only once where they think alike.
pub fn over_without_rest(name: &str) -> Option<String> {
    let (options, base) = name.strip_prefix(crate::over::PREFIX)?.split_once('@')?;
    let left: Vec<&str> = options.split('&').filter(|o| *o != "unless=odd").collect();
    (left.len() < options.split('&').count()).then(|| format!("{}{}@{base}", crate::over::PREFIX, left.join("&")))
}

/// The name of the searcher that `name` is but for its `more-turn=` and `more-river=`, and those, if it has them: [`crate::over::Over::weighing`] makes the one of
/// the other, and the two think only once on the streets before.
pub fn over_without_sizes(name: &str) -> Option<Result<(String, [crate::sizes::Sizes; 2]), String>> {
    let rest = name.strip_prefix(crate::over::PREFIX)?;
    let (options, base) = rest.split_once('@')?;
    let left: Vec<&str> = options.split('&').filter(|o| !o.starts_with("more-turn=") && !o.starts_with("more-river=")).collect();
    (left.len() < options.split('&').count()).then(|| Ok((format!("{}{}@{base}", crate::over::PREFIX, left.join("&")), crate::over::Named::parse(rest)?.more)))
}

/// [`over_reader`]'s searcher at the table, at this ante.
pub fn over_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    over_reader(name).map(|r| {
        needs_no_council(name)?;
        let (over, trained) = r?;
        check_ante(name, trained, ante)?;
        // On the outside bot's file it draws its moves as the bot does (`plcp:`), so that the two play the same hands
        // up to the first searched decision.
        let base = name.split_once('@').map_or("", |(_, base)| base);
        Ok(match base.starts_with(outside::plcp::reader::PREFIX) {
            true => outside::plcp::reader::agent_beside(name, over),
            false => crate::play::strategy_agent(name, over),
        })
    })
}

/// The agent a name `borrow:OURS|OTHER&when=KIND` asks for ([`crate::borrow`]), and the ante its files were trained with. `None` for
/// any other name.
pub fn borrow_reader(name: &str) -> Option<Result<(Arc<crate::borrow::Borrow>, Chips), String>> {
    borrow_files(name).map(|r| r.map(|(borrow, _, ante)| (borrow, ante)))
}

/// [`borrow_reader`]'s, and what a searcher on it needs: only where the loan ends at the flop and both are table strategy files.
#[allow(clippy::type_complexity)]
fn borrow_files(name: &str) -> Option<Result<(Arc<crate::borrow::Borrow>, Option<(Arc<crate::borrow::Reader>, Table)>, Chips), String>> {
    let rest = name.strip_prefix(crate::borrow::PREFIX)?;
    let open = || {
        let (ours, other, kind, our_sizes) = crate::borrow::split(rest)?;
        let (ours, other) = (strategy_as_it_is(ours)?, strategy_as_it_is(other)?);
        let file = ours.table.ok_or("OURS is a table strategy file, blueprint:FILE")?;
        let lender = other.table.filter(|_| kind.only_preflop());
        if ours.ante != other.ante {
            return Err("the two were trained with different antes".into());
        }
        let menus = Arc::new(file.game().menus().clone());
        let borrow = Arc::new(crate::borrow::Borrow::new(ours.strategy, other.strategy, menus, kind, our_sizes));
        let reader = |other| (Arc::new(crate::borrow::Reader { borrow: Arc::clone(&borrow), ours: file.clone(), other }), file.clone());
        let files = lender.map(|other| reader(other));
        Ok((borrow, files, ours.ante))
    };
    Some(open().map_err(|e: String| format!("{name}: {e}")))
}

/// [`borrow_reader`]'s agent at the table, at this ante.
pub fn borrow_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    borrow_reader(name).map(|r| {
        let (borrow, trained) = r?;
        check_ante(name, trained, ante)?;
        Ok(crate::borrow::agent(name, borrow))
    })
}

/// The agent a name `nearer:FIRST|SECOND` asks for ([`crate::nearer`]), and the ante its files were trained with. `None` for any
/// other name.
pub fn nearer_reader(name: &str) -> Option<Result<(Arc<crate::nearer::Nearer>, Chips), String>> {
    let rest = name.strip_prefix(crate::nearer::PREFIX)?;
    let open = || {
        let (first, second) = rest.split_once('|').ok_or("nearer:FIRST|SECOND")?;
        let (first, second) = (strategy_as_it_is(first)?, strategy_as_it_is(second)?);
        if first.ante != second.ante {
            return Err("the two were trained with different antes".into());
        }
        let ante = first.ante;
        let file = |o: Opened| {
            let table = o.table.ok_or("both are table strategy files, blueprint:FILE")?;
            let menus = Arc::new(table.game().menus().clone());
            Ok::<_, String>(crate::nearer::File { strategy: o.strategy, menus, table: Some(table) })
        };
        Ok((Arc::new(crate::nearer::Nearer::new([file(first)?, file(second)?])), ante))
    };
    Some(open().map_err(|e: String| format!("{name}: {e}")))
}

/// [`nearer_reader`]'s agent at the table, at this ante.
pub fn nearer_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    nearer_reader(name).map(|r| {
        let (nearer, trained) = r?;
        check_ante(name, trained, ante)?;
        Ok(shared_agent(name, nearer, true))
    })
}

/// The agent a name `depth:50+100+200@NAME|NAME|NAME` asks for ([`crate::depth`]), and the ante its files were trained with. `None` for any other name.
pub fn depth_reader(name: &str) -> Option<Result<(Arc<crate::depth::Depths>, Chips), String>> {
    let rest = name.strip_prefix(crate::depth::PREFIX)?;
    let open = || {
        let mut files = Vec::new();
        let mut antes = Vec::new();
        for (depth, name) in crate::depth::split(rest)? {
            let one = strategy_as_it_is(name)?;
            antes.push(one.ante);
            files.push((depth, one.strategy));
        }
        if antes.iter().any(|a| *a != antes[0]) {
            return Err("they were trained with different antes".into());
        }
        Ok((Arc::new(crate::depth::Depths::new(files)), antes[0]))
    };
    Some(open().map_err(|e: String| format!("{name}: {e}")))
}

/// [`depth_reader`]'s agent at the table, at this ante. Its files may think, so it isn't asked what it would do elsewhere.
pub fn depth_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    depth_reader(name).map(|r| {
        let (depth, trained) = r?;
        check_ante(name, trained, ante)?;
        Ok(shared_agent(name, depth, false))
    })
}

/// The books of the list `path`, each opened by `open`, and the ante they were trained with.
fn shelved<F: ?Sized>(path: &str, open: impl Fn(&crate::shelf::Book) -> Result<Arc<F>, String>) -> Result<(crate::depth::Depths<F>, Chips), String> {
    let books = crate::shelf::read(path)?;
    let ante = books[0].ante;
    let books = books.iter().map(|b| Ok((b.table, open(b)?))).collect::<Result<Vec<_>, String>>()?;
    Ok((crate::depth::Depths::at_tables(books), ante))
}

/// The strategy a name `shelf:FILE` or `over:WORDS@shelf:FILE` asks for ([`crate::shelf`]), a searcher for each book there (with the book's own words, if it
/// has any), and the ante the books were trained with. `None` for any other name.
pub fn shelf_reader(name: &str) -> Option<Result<(Arc<crate::depth::Depths>, Chips), String>> {
    let (words, path) = match name.strip_prefix(crate::shelf::PREFIX) {
        Some(path) => (None, path),
        None => crate::shelf::under(name).map(|(words, path)| (Some(words), path))?,
    };
    let named = |book: &crate::shelf::Book| words.map_or(Ok(book.name.clone()), |words| book.searcher(words));
    let shelf = shelved(path, |book| strategy_as_it_is(&named(book)?).map(|x| x.strategy));
    Some(shelf.map(|(shelf, ante)| (Arc::new(shelf), ante)).map_err(|e| format!("{name}: {e}")))
}

/// [`shelf_reader`]'s agent at the table, at this ante.
pub fn shelf_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    shelf_reader(name).map(|r| {
        let (shelf, trained) = r?;
        check_ante(name, trained, ante)?;
        Ok(match crate::shelf::under(name) {
            // As a searcher sits: nobody asks it what it would do elsewhere.
            Some(_) => crate::play::strategy_agent(name, shelf),
            None => shared_agent(name, shelf, true),
        })
    })
}

/// The agent a name `patched:FILE|PATCH[?from=1.6]` asks for ([`crate::patch`]), and the ante its file was trained with. `None` for any other name.
pub fn patched_reader(name: &str) -> Option<Result<(Arc<crate::patch::Patched>, Chips), String>> {
    patched_file(name).map(|r| r.map(|(patched, _, ante)| (patched, ante)))
}

/// [`patched_reader`]'s, and the strategy file under the patch.
#[allow(clippy::type_complexity)]
fn patched_file(name: &str) -> Option<Result<(Arc<crate::patch::Patched>, Option<Table>, Chips), String>> {
    let rest = name.strip_prefix(crate::patch::PREFIX)?;
    let open = || {
        let (file, patch) = rest.rsplit_once('|').ok_or("patched:FILE|PATCH")?;
        let patch = crate::patch::Patch::open(patch)?;
        let file = strategy_as_it_is(file)?;
        file.table.as_ref().map_or(Ok(()), |f| patch.fits(f.game().menus()))?;
        Ok((Arc::new(crate::patch::Patched { file: file.strategy, patch }), file.table, file.ante))
    };
    Some(open().map_err(|e: String| format!("{name}: {e}")))
}

/// [`patched_reader`]'s agent at the table, at this ante.
pub fn patched_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    patched_reader(name).map(|r| {
        let (patched, trained) = r?;
        check_ante(name, trained, ante)?;
        Ok(shared_agent(name, patched, true))
    })
}

/// The bot a name `yardstick:OPTIONS@blueprint:FILE` asks for ([`crate::yardstick`]), and the ante its file was trained with. `None` for
/// any other name.
#[allow(clippy::type_complexity)]
pub fn yardstick_reader(name: &str) -> Option<Result<(Arc<crate::yardstick::Yardstick>, Chips), String>> {
    let rest = name.strip_prefix(crate::yardstick::PREFIX)?;
    let open = || {
        let (options, base) = rest.split_once('@').ok_or("yardstick:OPTIONS@blueprint:FILE")?;
        let settings = crate::yardstick::Settings::parse(options)?;
        // Names that differ only in the brake think each round through once.
        static KEPT: Mutex<Vec<(String, std::sync::Weak<crate::yardstick::Kept>)>> = Mutex::new(Vec::new());
        let same = format!("{base} {:?}", crate::yardstick::Settings { known: 0.0, ..settings.clone() });
        let kept = {
            let mut all = KEPT.lock().expect("no panics");
            all.retain(|k| k.1.strong_count() > 0);
            all.iter().find(|k| k.0 == same).and_then(|k| k.1.upgrade()).unwrap_or_else(|| {
                let new = Arc::new(crate::yardstick::Kept::default());
                all.push((same, Arc::downgrade(&new)));
                new
            })
        };
        let base = strategy_as_it_is(base)?;
        let file = base.table.ok_or("it thinks on a table strategy file, blueprint:FILE")?;
        Ok((Arc::new(crate::yardstick::Yardstick::sharing(file, settings, kept)), base.ante))
    };
    Some(open().map_err(|e: String| format!("{name}: {e}")))
}

/// [`yardstick_reader`]'s bot at the table, at this ante.
pub fn yardstick_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    yardstick_reader(name).map(|r| {
        let (yardstick, trained) = r?;
        check_ante(name, trained, ante)?;
        Ok(crate::play::strategy_agent(name, yardstick))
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
        crate::SearchAgent::open(Path::new(path), tables, crate::Settings::default(), load)
            .map(|s| strategy_agent(name, s))
            .map_err(|e| format!("{name}: {e}")),
    )
}

/// The agent a name `pfsearch:<file>` asks for: a table strategy file (Phase 8) played as
/// its blueprint, with the preflop search of pots of two on (ROADMAP 4.1 item 2c,
/// `crate::table_preflop`, its default settings: Pluribus's rule of one big blind). It
/// needs the file's preflop leaf tables, `<file>.pfleaf` (`search leaf --start flop
/// --strategy <file>`). The options are the blueprint's: `?tables=<dir>`, `&read=<rules>`
/// (the blueprint's reading, `blueprint::ReadRules`) and `&map=1` ([`split_options`]). A
/// heads-up file is refused: its preflop search is the search agent's preflop option. It
/// is played through [`strategy_agent`], as the search agent is. `None` for any other name;
/// an error when the file, its tables or its preflop leaf tables can't be loaded.
pub fn pfsearch_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix(crate::table_preflop::PREFIX)?;
    Some(pfsearch(name, rest, Some(ante)).map(|(agent, _)| strategy_agent(name, agent)))
}

/// The table blueprint with the preflop search on that a `pfsearch:` name asks for (`rest`,
/// the name after its prefix; the options as [`split_options`] reads them) and the ante its
/// file was trained with, refused before it is opened when `ante` is given and isn't that;
/// errors name `name`. Its default settings (`TablePreflopSettings::default`) unless the
/// name's preflop options (`pf-trigger=`, `pf-target=`, `pf-iters=`, `pf-leaf-choice=`,
/// `pf-play=`, `pf-floor=`, `pf-leaf=`, after the others: `table_preflop::split_settings`)
/// say otherwise, as in `search lbr6`.
pub fn pfsearch(
    name: &str,
    rest: &str,
    ante: Option<Chips>,
) -> Result<(crate::table_preflop::TablePreflop, Chips), String> {
    let (rest, settings) =
        crate::table_preflop::split_settings(rest).map_err(|e| format!("{name}: {e}"))?;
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
    let agent = crate::table_preflop::TablePreflop::open(path, tables, read, Some(settings), load)
        .map_err(|e| format!("{name}: {e}"))?;
    Ok((agent, trained))
}

/// The agent a name `search6:<file>[?options]` asks for: Mark 4's six-max searcher
/// (`crate::six::Search6`, Phase 8b) on that table strategy file, Mark 3 before the flop and
/// in pots of three or more, Phase 7's search in pots of two. It needs the leaf tables of the
/// file's two-player turn starts (`<file>.leaf`, `search leaf --strategy <file> --lanes 16`,
/// or `leaf=<file>`). The options are `crate::seat6`'s, in any order: `tables=<dir>`,
/// `leaf=<file>`, `read=<rules>` (R0 is `read=never-all-in`), `map=1`, `iters=F/T/R`,
/// `work=F/T/R`, `min=N` and the others there (`preflop=two`: the table's preflop search of pots
/// of two before the flop, its leaf tables `<file>.pfleaf`). A heads-up file is refused.
/// Played through [`strategy_agent`], as the search agent is. `None` for any other name; an
/// error when the name can't be read or the file, its tables or its leaf tables can't be
/// loaded.
pub fn search6_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix(crate::seat6::PREFIX)?;
    Some(search6(name, rest).and_then(|(agent, trained)| {
        check_ante(name, trained, ante)?;
        Ok(match agent.settings.two.grow {
            Some(_) => knowing_agent(name, agent),
            None => strategy_agent(name, agent),
        })
    }))
}

/// The searcher a `search6:` name asks for (`rest`, the name after its prefix) and the ante
/// its file was trained with; errors name `name`.
pub fn search6(name: &str, rest: &str) -> Result<(crate::six::Search6, Chips), String> {
    let named = crate::seat6::Named::parse(rest).map_err(|e| format!("{name}: {e}"))?;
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
/// simulator's environment (`crate::adapt_host::simulator_x`), and the ante its file was
/// trained with; errors name `name`. Only [`crate::strategy::Strategy`] opens one, after its
/// tripwire; `run_match` refuses the name ([`search6`]).
pub fn search6_x(name: &str, rest: &str) -> Result<(crate::adapt::Adapt, Chips), String> {
    let named = crate::seat6::Named::parse(rest).map_err(|e| format!("{name}: {e}"))?;
    if named.adapt.is_none() {
        return Err(format!("{name}: not an adapt=on name"));
    }
    crate::adapt_host::for_simulator(&named).map_err(|e| format!("{name}: {e}"))?;
    match blueprint::TableBlueprint::spec_of(&named.strategy) {
        Ok(Some(_)) => {}
        Ok(None) => return Err(format!("{name}: search6: is for table strategy files")),
        Err(e) => return Err(format!("{name}: {e}")),
    }
    let trained = trained_ante(name, &named.strategy, None)?;
    let x = crate::adapt_host::simulator_x(&named, blueprint::Load::Read)
        .map_err(|e| format!("{name}: {e}"))?;
    Ok((x, trained))
}

/// The agent a name `council:<file>[?<option>=<value>&...]` asks for: the council on a table
/// strategy file of six (`council::agent::Named` has the options). `None` for any other name; an
/// error when the file can't be loaded or was trained with another ante or with a rake, which its
/// play-outs don't take. One option more than the council's own: `patch=PATCH` or `patch=PATCH?from=1.6`, and
/// it stands on the file with that patch ([`crate::patch`]), as `patched:` plays it.
pub fn council_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    Some(council_named(name, ante)?.map(|council| council::agent::agent(name, council)))
}

/// The council itself behind [`council_agent`]'s name, for whoever also wants to ask it something.
pub fn council_named(name: &str, ante: Chips) -> Option<Result<Arc<council::agent::Council>, String>> {
    let rest = name.strip_prefix(council::agent::PREFIX)?;
    let open = || {
        let (rest, patch) = without_patch(rest);
        let named = council::agent::Named::parse(&rest).map_err(|e| format!("{name}: {e}"))?;
        check_council_ante(name, named.file, ante)?;
        council_on(&named, patch).map(Arc::new).map_err(|e| format!("{name}: {e}"))
    };
    Some(open())
}

/// The bot a name `both:COUNCIL|SEARCHER` asks for, with or without `rest=open:`, `rest=late:` or `hands=posterior:` before the two names ([`crate::both`]), at a table with this ante. `None` for any other name.
pub fn both_named(name: &str, ante: Chips) -> Option<Result<Arc<crate::both::Both>, String>> {
    both_on(name, ante, |searcher| strategy_as_it_is(searcher).map(|x| (x.strategy, x.ante)))
}

/// [`both_named`] with a searcher that `open` gives, and the ante it was trained with: so several bots may think with one and the same searcher, which
/// remembers the spots it has solved.
pub fn both_on(name: &str, ante: Chips, open: impl Fn(&str) -> Result<(Shared, Chips), String>) -> Option<Result<Arc<crate::both::Both>, String>> {
    both_over(name, ante, open, |searcher| over_reader(searcher).ok_or("both:hands= and gear= need a searcher by an over: name")?)
}

/// [`both_on`], with `over` for the searcher of a bot whose council tells it what the others hold (`hands=`). On a shelf it is asked for each book's.
pub fn both_over(
    name: &str,
    ante: Chips,
    open: impl Fn(&str) -> Result<(Shared, Chips), String>,
    over: impl Fn(&str) -> Result<(Arc<crate::both::Searcher>, Chips), String>,
) -> Option<Result<Arc<crate::both::Both>, String>> {
    let rest = name.strip_prefix(crate::both::PREFIX)?;
    let made = || {
        let (words, council, searcher) = crate::both::split(rest)?;
        let council = council_named(council, ante).ok_or("both:COUNCIL|SEARCHER, the first a council: name")??;
        let waits = waits_for_a_council(searcher)?;
        if words.hands.is_some() || words.gear.is_some() || waits {
            // A searcher in its usual gear and in the high one, if there is one; on a shelf two for each book.
            let two = |searcher: &str| {
                let (usual, trained) = over(searcher)?;
                let high = words.gear.map(|gear| usual.in_another_gear(searcher, gear.words).map(Arc::new)).transpose()?;
                Ok::<_, String>((Arc::new((usual, high)), trained))
            };
            let (searchers, trained) = match crate::shelf::under(searcher) {
                Some((words, shelf)) => shelved(shelf, |book| two(&book.searcher(words)?).map(|x| x.0))?,
                None => two(searcher).map(|(one, trained)| (crate::depth::Depths::new(vec![(1, one)]), trained))?,
            };
            check_ante(name, trained, ante)?;
            let gears = words.gear.map(|gear| crate::gears::Gears { high: Arc::new(searchers.take(|x| x.1.clone().expect("made above"))), sign: gear.sign });
            let usual = searchers.take(|x| Arc::clone(&x.0));
            let both = match words.hands {
                Some(how) => crate::both::Both::telling_each(council, usual, how)?,
                None if waits => crate::both::Both::watched(council, usual)?,
                None => crate::both::Both::new(council, Arc::new(usual))?,
            };
            return Ok(Arc::new(both.with_gears(gears)?.resting(words.rests)));
        }
        let (searcher, trained) = open(searcher)?;
        check_ante(name, trained, ante)?;
        Ok(Arc::new(crate::both::Both::new(council, searcher)?.resting(words.rests)))
    };
    Some(made().map_err(|e: String| format!("{name}: {e}")))
}

/// [`both_named`]'s bot at the table.
pub fn both_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    Some(both_named(name, ante)?.map(|both| crate::both::agent(name, both)))
}

/// What a name `ask:WORDS:NAME` asks for ([`crate::ask`]): how it asks, and the bot underneath, NAME. `None` for any other name.
pub fn ask_named(name: &str, ante: Chips) -> Option<Result<(crate::ask::Words, crate::ask::Under), String>> {
    let on = |searcher: &str| strategy_as_it_is(searcher).map(|x| (x.strategy, x.ante));
    ask_over(name, ante, on, |searcher| over_reader(searcher).ok_or("both:hands= and gear= need a searcher by an over: name")?)
}

/// [`ask_named`] with a file or a searcher that `open` gives, and `over` as for [`both_over`].
pub fn ask_over(
    name: &str,
    ante: Chips,
    open: impl Fn(&str) -> Result<(Shared, Chips), String>,
    over: impl Fn(&str) -> Result<(Arc<crate::both::Searcher>, Chips), String>,
) -> Option<Result<(crate::ask::Words, crate::ask::Under), String>> {
    use crate::ask::Under;
    let rest = name.strip_prefix(crate::ask::PREFIX)?;
    let made = || {
        let (words, under) = crate::ask::split(rest)?;
        if let Some(both) = both_over(under, ante, &open, over) {
            return Ok((words, Under::Both(both?)));
        }
        if let Some(council) = council_named(under, ante) {
            return Ok((words, Under::Council(council?)));
        }
        let (file, trained) = open(under)?;
        check_ante(under, trained, ante)?;
        Ok((words, Under::File(file)))
    };
    Some(made().map_err(|e: String| format!("{name}: {e}")))
}

/// [`ask_named`]'s bot at the table.
pub fn ask_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    Some(ask_named(name, ante)?.map(|(words, under)| crate::ask::agent(name, words, under)))
}

/// What follows `council:` without its option `patch=`, and what that said.
pub(crate) fn without_patch(rest: &str) -> (String, Option<&str>) {
    let Some((file, options)) = rest.split_once('?') else { return (rest.into(), None) };
    let (patch, others): (Vec<&str>, Vec<&str>) = options.split('&').partition(|x| x.starts_with("patch="));
    (format!("{file}?{}", others.join("&")), patch.first().map(|x| &x["patch=".len()..]))
}

/// The list of books behind the name of a council's file, if that is a shelf ([`crate::shelf`]).
fn shelf_of(file: &Path) -> Option<&str> {
    file.to_str()?.strip_prefix(crate::shelf::PREFIX)
}

/// The council that is named, on its file, on its file with a patch, or on a shelf of them.
fn council_on(named: &council::agent::Named<'_>, patch: Option<&str>) -> Result<council::agent::Council, String> {
    let Some(shelf) = shelf_of(named.file) else { return named.open_on(patched_by(patch, named.file, named.open_file()?)?) };
    if patch.is_some() || named.tables.is_some() || named.read != blueprint::ReadRules::default() || named.load != blueprint::Load::Read {
        return Err("tables=, read=, map= and patch= stand beside each book of a shelf, not here".into());
    }
    if named.second.is_some() {
        return Err("second= is a file for one table, and doesn't go with a shelf".into());
    }
    let book = |book: &crate::shelf::Book| {
        let (file, patch) = crate::shelf::parts(&book.name)?;
        let book = council::agent::Named::parse(file)?;
        patched_by(patch, book.file, book.open_book()?)
    };
    named.open_on(Arc::new(shelved(shelf, book)?.0))
}

/// A council's file at `path` with this patch over it, if there is one.
fn patched_by(patch: Option<&str>, path: &Path, file: Arc<dyn council::File>) -> Result<Arc<dyn council::File>, String> {
    let Some(patch) = patch else { return Ok(file) };
    let patch = crate::patch::Patch::open(patch)?;
    // The outside bot's file has no such header.
    if let Some(spec) = blueprint::TableBlueprint::spec_of(path).ok().flatten() {
        patch.fits(&spec.menus()?)?;
    }
    Ok(Arc::new(crate::patch::Patched::<dyn council::File> { file, patch }))
}

/// Whether the file under a council may play at a table with this ante.
fn check_council_ante(name: &str, file: &Path, table: Chips) -> Result<(), String> {
    if let Some(shelf) = shelf_of(file) {
        // The books of a shelf were all trained with the same one.
        let books = crate::shelf::read(shelf).map_err(|e| format!("{name}: {e}"))?;
        return check_ante(name, books[0].ante, table);
    }
    if file.to_str().is_some_and(|f| f.starts_with(council::gaps::PLCP)) {
        return check_outside_ante(name, table);
    }
    check_ante(name, trained_ante(name, file, None)?, table)
}

/// The outside bot's file has no header of ours, and its reader knows no table with an ante. ([`check_ante`]
/// would let a file trained without one play anywhere.)
fn check_outside_ante(name: &str, table: Chips) -> Result<(), String> {
    match table {
        0 => Ok(()),
        _ => Err(format!("{name}: the outside bot's file plays without an ante, the table's is {table}")),
    }
}

/// The same council as a strategy that LBR6 reads (`search lbr6`), for a name with `salt=N`; at a table
/// without an ante. `place` is its seat, counted from LBR6's, where it has one of its own.
pub fn council_reader(
    name: &str,
    place: Option<usize>,
) -> Option<Result<Arc<council::strategy::Readable>, String>> {
    let rest = name.strip_prefix(council::agent::PREFIX)?;
    let open = || {
        let (rest, patch) = without_patch(rest);
        check_council_ante(name, Path::new(rest.split('?').next().unwrap_or(&rest)), 0)?;
        let council = council::strategy::Readable::named_on(&rest, place, &|named| council_on(named, patch));
        Ok(Arc::new(council.map_err(|e| format!("{name}: {e}"))?))
    };
    Some(open())
}

/// The agent a name `plcp:<file>?tables=<dir>` asks for: an outside bot's strategy file and its card
/// groups, read by us (`outside::plcp`). It draws its moves as the bot's own server does. `None` for any
/// other name; an error when a file can't be opened, or at a table with an ante.
pub fn outside_agent(name: &str, ante: Chips) -> Option<Result<Agent, String>> {
    let rest = name.strip_prefix(outside::plcp::reader::PREFIX)?;
    Some(check_outside_ante(name, ante).and_then(|()| {
        outside::plcp::reader::Reader::named(rest)
            .map(|r| outside::plcp::reader::agent(name, Arc::new(r)))
    }))
}

/// The ante a strategy file was trained with, read from its header alone, or an error naming
/// `name` when it was trained with a rake it can't play here (Phase 10): a blueprint plays a
/// raked strategy only at a table with the same rake (`table`); the searchers and
/// [`crate::strategy`]'s strategies (`table` None) play without one, so they refuse it. A
/// strategy trained without a rake plays at any table.
pub fn trained_ante(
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
pub fn check_ante(name: &str, trained: Chips, table: Chips) -> Result<(), String> {
    match blueprint::check_ante(trained, table, false) {
        Ok(()) => Ok(()),
        Err(_) => Err(format!(
            "{name}: the strategy was trained with an ante of {trained} chips and the table's \
             is {table}"
        )),
    }
}

/// `<file>?tables=<dir>` as the file and the tables' directory (`None` without one).
pub fn split_tables(rest: &str) -> (&str, Option<&Path>) {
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
pub fn split_options(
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
    shared_agent(name, Arc::new(strategy), false)
}

/// [`strategy_agent`] that also says what the strategy would play at any situation
/// ([`Player::chances_at`]), so AIVAT values the other players' actions by its answers. For
/// a strategy that is cheap to ask and depends only on the public state and the cards, as a
/// blueprint and LBR's chumps do.
pub fn answering_strategy_agent<S>(name: &str, strategy: S) -> Agent
where
    S: Strategy + Send + 'static,
{
    shared_agent(name, Arc::new(strategy), true)
}

/// A strategy seated in the arena, every seat and thread sharing it; `answers`: it also tells
/// AIVAT what it would play anywhere ([`answering_strategy_agent`]).
pub fn shared_agent<S>(name: &str, strategy: Arc<S>, answers: bool) -> Agent
where
    S: Strategy + Send + ?Sized + 'static,
{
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
pub struct StrategyPlayer<S: ?Sized> {
    strategy: Arc<S>,
    probs: ActionProbs,
    weights: Vec<f64>,
    answers: bool,
}

impl<S: Strategy + Send + ?Sized> Player for StrategyPlayer<S> {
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

/// A searcher whose blind share grows ([`crate::grow`]), seated with its own notes in every seat.
pub fn knowing_agent<B>(name: &str, searcher: Search6<B>) -> Agent
where
    B: Bucketer + Sync + Send + 'static,
{
    let searcher = Arc::new(searcher);
    Agent::new(name, move || Box::new(KnowingPlayer::new(Arc::clone(&searcher))))
}

/// A searcher that keeps a note on every player it sits with ([`crate::grow::Note`]) until the
/// session ends. In a match nobody is known ([`View::player_id`]), so everybody is always new.
pub struct KnowingPlayer<B: Bucketer + Sync + Send + 'static> {
    searcher: Arc<Search6<B>>,
    grow: Grow,
    notes: HashMap<u32, Note>,
    /// The searcher for this hand, knowing who sits where.
    hand: Option<StrategyPlayer<Search6<B>>>,
}

impl<B: Bucketer + Sync + Send + 'static> KnowingPlayer<B> {
    /// The searcher's name must ask for the share that grows.
    pub fn new(searcher: Arc<Search6<B>>) -> KnowingPlayer<B> {
        let grow = searcher.settings.two.grow.expect("blind=grow:START:WEIGHT");
        KnowingPlayer { searcher, grow, notes: HashMap::new(), hand: None }
    }

    /// The base share of player `id`: the start share for one it has never met.
    pub fn base(&self, id: Option<u32>) -> f64 {
        let note = id.and_then(|id| self.notes.get(&id)).copied().unwrap_or_default();
        note.base(&self.grow)
    }

    fn seated(&self, view: &View<'_>) -> StrategyPlayer<Search6<B>> {
        let bases = (0..view.num_players()).map(|s| self.base(view.player_id(s))).collect();
        StrategyPlayer {
            strategy: Arc::new(self.searcher.knowing(bases)),
            probs: ActionProbs::new(),
            weights: Vec::new(),
            answers: false,
        }
    }
}

impl<B: Bucketer + Sync + Send + 'static> Player for KnowingPlayer<B> {
    fn begin_session(&mut self, _session: u64) {
        self.notes.clear();
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.hand = Some(self.seated(view));
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        if self.hand.is_none() {
            self.hand = Some(self.seated(view));
        }
        self.hand.as_mut().expect("seated above").act(view)
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.hand = None;
        let end = visible_state(view);
        let evidence = grow::evidence(&PublicState::new(&end), end.history().len(), &*self.searcher.bp, &|s| view.shown(s));
        for seat in (0..view.num_players()).filter(|&s| s != view.seat()) {
            if let Some(id) = view.player_id(seat) {
                self.notes.entry(id).or_default().learn(&self.grow, evidence[seat]);
            }
        }
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        self.hand.as_ref()?.probabilities()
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

#[cfg(test)]
mod tests {
    use super::without_the_adviser;
    use crate::over::Named;

    /// The program that plays forks opens a searcher without its adviser first and puts the adviser on afterwards: what is left has to be a name.
    #[test]
    fn what_is_left_without_the_adviser_is_a_searchers_name() {
        for (whole, left) in [
            ("streets=river&iters=5/5&adviser=a?tables=b&adviser-form=mean", "streets=river&iters=5/5"),
            ("streets=none&adviser=a?tables=b&adviser-and=c?tables=d&adviser-streets=none&adviser-before=on", "streets=river"),
            ("streets=turn+river&stop=0.01", "streets=turn+river&stop=0.01"),
        ] {
            assert_eq!(without_the_adviser(whole), left);
            for name in [whole, left] {
                assert!(Named::parse(&format!("{name}@blueprint:x?tables=y")).is_ok(), "{name}");
            }
        }
    }
}

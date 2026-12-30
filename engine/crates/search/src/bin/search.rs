//! The search agent's command line: leaf tables, matches, LBR, timing and the range check.
//!
//! ```text
//! search leaf    --strategy F [--deals N] [--seed S] [--lanes 7|16] [--start turn|flop] [--part-nodes K] [--work DIR] [--threads T]
//!                [--cells DIR]
//! search match   --strategy F --deals N --seed S [--threads T] [--against blueprint|search]
//!                [--shared-randomness 0|1] [--aivat on|off] [--out FILE]
//!                [--b-NAME V ...]      (side B's settings and --leaf, against search)
//! search lbr     --strategy F --agent search|blueprint --setting fcpa14|b56_14 --hands N --seed S --out FILE
//! search compare FILE_A FILE_B
//! search pair    --strategy F --deals N --seed S [--rescale K] [--threads T] [--out FILE]
//! search bench   --strategy F --hands N --seed S [--threads T] [--rescale K] [--out FILE]
//! search ranges  --strategy F --hands N --seed S [--out FILE]
//! search table-ranges --strategy F [--hands N] [--seed S] [--bots B1,B2,...] [--floors F1,F2,...]
//!                [--prune P] [--spots K] [--threads T] [--out FILE]   (a table blueprint's range check)
//! search trees   [--stack-bb B] [--menu standard]     (tree sizes, for the 200bb estimate)
//! search scale   --strategy F --hands N --seed S [--spots K] (the same solves on 1, 2, 4 threads)
//! search quality --agent NAME[,NAME...] [--checks abc] [--kinds river2,river3,turn2,flop2,river4] [--table NAME] [--spots N] [--passes N]
//!                [--hands F/T/R] [--decisions N] [--seeds A,B,C] [--tables DIR] [--threads T] [--out FILE]
//!                (is a searcher any good: docs/research/runs/search_next/)
//! search turn-judge --agent NAME [--spots N] [--hands N] [--scored N] [--passes N] [--seed S] [--tables DIR]
//!                [--threads T] [--out FILE]   (turns of three: to the end, or cut at the river card)
//! search serve   --strategy F [--agent search|blueprint] [--leaf FILE] [--threads T]
//! search netfile --kind flop_end|turn|river --hidden 1024,1024,1024 --seed S --out FILE
//! search valuedata --config FILE --work DIR [--threads T]   (Phase 9's data job)
//! search netdata --work DIR --out DIR                      (T's training arrays)
//! search netvalues --net FILE --states A.pbs[,B.pbs...] --prune P --out DIR --name NAME [--chunk K]
//!                  [--best-response on|off]   (F's labels; on: label 2 where the range is 0)
//! search o1      --work DIR --net F.psvnet --out DIR       (the offline check O1)
//! search table-match --strategies A,B[,...] ...   (blueprint table-match's options)
//! search lbr6    --against SPEC[,...] ...         (lbr6's options)
//! search table-latency record|run|hardest ...     (blueprint latency's options, and
//!                [--threads T] [--clock-ms N])
//! search --config FILE --checkpoint-dir DIR [--resume] [--threads T]
//! ```
//!
//! `table-match` and `lbr6` are `blueprint table-match` and the `lbr6` binary, with the same
//! flags, report and line (`blueprint::table_match`, `lbr6::cli`), where an agent may also be
//! Mark 4's six-max searcher, `search6:FILE[?OPTIONS]` (`search::seat6`: `tables=`, `leaf=`,
//! `leaf-cells=` the cells the leaf tables were built with (design B), `read=`, `map=`,
//! `iters=F/T/R`, `work=F/T/R`, `min=`, and the others there, `preflop=two` the table's preflop
//! search before the flop). In `table-match` it plays beside
//! table strategy files and its counts are in the line's `other_seats`; in `lbr6` it is an
//! opponent (`--against`) or LBR6's own play before the flop (`--play`). After `lbr6`, each
//! `search6:` opponent's counts (`search::seat6::report`: its decisions, solves and
//! fallbacks by cause) are added to the `--out` report as `search6`, or printed to stderr
//! without one. `lbr6` also takes `pfsearch:FILE[?OPTIONS]`, a table strategy file with
//! the preflop search of pots of two on (`search::table_preflop`, its default settings), the
//! options as the Python bindings read them (`tables=`, `read=`, `map=`), the command's
//! `--tables` and `--load` for those not given; its counts (`search::table_preflop::report`: its preflop decisions, those after an action off
//! the menu, in a pot of two, searched, and its solves) are added as `pfsearch`.
//!
//! `table-latency` is `blueprint latency` (`blueprint::latency`, the arena's README,
//! "Latency") where an agent may also be a `search6:` name (`search::seat6::latency_seat`):
//! `--threads T` (1 by default) are its solves' threads and the size of rayon's pool,
//! `--clock-ms N` turns its clock guard on at N ms in `run`, and `run`'s report has its counts
//! under `seats`.
//!
//! `serve` answers one decision a line on stdin, for a program outside the arena (the Slumbot
//! client, `tools/slumbot`): the requests and answers are in `search::serve`. The search
//! agent's leaf tables are `--leaf FILE` (by default `<strategy file>.leaf`, which must be
//! there: it never plays without them), and its turn solves use the `--threads` threads.
//!
//! The commands that play the search agent take its settings: `--flop-target`,
//! `--flop-iterations` (and the same for the turn and river), `--prune`, `--turn-river-menu
//! allin|075|standard`, `--leaf-choice opponent|both` (who picks at the flop's leaves; both
//! needs 16-lane tables), `--play average|final` (the strategy a solve plays) and
//! `--leaf-values f32|f16` (how the leaf tables are held: as the file holds them, or rounded
//! to 16-bit floats, half the memory; f32 by default), `--range-floor F|off` (a floor on the
//! opponent's range, `search::floor`: F a share such as 0.005, off by default); and
//! `--preflop on` (search the rest of
//! the preflop after an opponent's off-menu raise, off by default; it needs the preflop leaf
//! tables, `<strategy file>.pfleaf`) with `--preflop-trigger`, `--preflop-target` and
//! `--preflop-iterations`. They also take `--leaf FILE`, the turn leaf tables (by default
//! `<strategy file>.leaf`, when there; the preflop tables are always `<strategy file>.pfleaf`).
//! `--leaf-source fnet|tnet --value-net FILE` values the flop's leaves with a value network
//! (Phase 9: F, or T averaged over the turn card) instead of the leaf tables, which are then
//! not loaded; `tables` (the default) is the leaf tables.
//! `match --against search` plays two search agents: side B (`search-b` in the report) has
//! these settings, each `--b-NAME V` replacing `--NAME` (`--b-leaf FILE` its own tables,
//! `--b-leaf-values f16` its own values). In `match`, `--shared-randomness 1` gives both seats
//! the same random numbers in a deal's two plays, so two close versions of an agent are
//! compared on the same draws. `match --aivat off` leaves AIVAT out (on by default): the
//! report's other figures are the same to the bit, and it takes less time.
//!
//! `leaf`, `match` and `lbr` take `--rake none|PERCENT,CAP[,nfnd]` (Phase 10), the table's
//! rake in big blinds (`5,3,nfnd` is K1: 5%, at most 3 big blinds, no flop no drop; none by
//! default). `leaf` then builds the tables with raked payoffs (the header records the rake);
//! `match` and `lbr` play at that table (results after the rake), and the search agent
//! searches at it, with leaf tables built at the same rake (others are refused) and the
//! preflop search and the value networks off. In `match --against search`, `--b-rake` is
//! the rake side B searches at (by default the table's). A strategy file trained with a rake
//! is refused at a table with another rake (none included) unless `--any-rake 1` asks for it.
//!
//! Every command that loads a strategy file takes `--tables DIR`: the bucket tables, for a
//! file trained on another machine (by default the folder the file names). They must be the
//! tables it was trained with; the file's checksums are checked. They also take `--map
//! on|off` (off by default): `on` memory-maps the strategy file and the leaf tables instead of
//! reading them into memory (`blueprint::Load`, `LeafTables::map_as`; IDEAS.md A4), the same
//! play bit for bit in a fraction of the memory; `bench` and `serve` then report the memory
//! split into private memory and mapped pages (`resident_now`). The cloud jobs (the last form)
//! read their files as before.
//!
//! `pair` is the preflop search's paired match (`search::paired`): the search agent with
//! the preflop search on (`--preflop on` is implied) and the same agent with it off each
//! play the same deals, with the same draws, against the blueprint whose preflop raises are
//! made `--rescale` times larger (default 4); the result is the difference, deal by deal.
//!
//! `leaf` builds the leaf tables in parts (`search::leaf_job`) in a work folder (default
//! `<strategy file>.leaf-parts`), and when every part is there writes `<strategy file>.leaf`
//! and deletes the folder. With `--start flop` it builds the preflop leaf tables instead
//! (`<strategy file>.pfleaf`, work folder `<strategy file>.pfleaf-parts`). Stopped
//! (Ctrl-C), the same command goes on from the parts done. A table blueprint with shared
//! storage (design B) gets a table per group of its two-seat starts, solved at the member
//! with the median stack-to-pot ratio (`search::table_leaf`). `--cells DIR` (turn starts of a
//! table blueprint) indexes the tables by the flop buckets of the bucket tables in DIR
//! (`search::cells`), which must be built over the blueprint's own turn table.
//! The last form is the same job under the `tools/cloud` trainer contract (its README, "The
//! trainer"): the config is a `search::leaf_job::JobConfig` in JSON, the parts and the
//! table file are written in the checkpoint directory, SIGTERM stops it with exit code 75,
//! and it exits with 0 once the table file is written.
//!
//! `table-ranges` is the range check on a table blueprint (`search::range_check`; ROADMAP 4.1
//! item 3): `--hands` hands (default 1,000) per bot, one seat each of the `--bots` (arena
//! bots, or `blueprint` as a control; by default random, minraise, raise, call, tag, mixed
//! and blueprint) against the blueprint in the others, the same deals for each bot. It
//! reports, by street and for the bot's seat and the blueprint's, how often a seat's real
//! hand is at weight 0 or out of the solve in the ranges replayed from the betting, with no
//! floor and with each of `--floors` (default 0.005,0.02,0.05) at `--prune` (default the
//! search's, 0.001). With `--spots K` (0 by default) it also times two-player turn and river
//! solves on up to K pots of two per bot and street, with each setting (the search's
//! defaults, the turn on `--threads` threads; no leaf tables).
//!
//! `netfile` writes an untrained value network (random weights, `valuenet::Net::random`) for
//! timing the agent with a network before one is trained. `valuedata` is Phase 9's data job
//! (`search::valuedata`) in a work folder; the same job runs under the trainer contract when
//! the config has a `valuedata` key.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::Arc;
use std::time::Instant;

use blueprint::{Blueprint, Deals};
use lbr::{PublicState, Strategy};
use nlhe::{Card, Config, Deal, State, Street};
use search::cards::combo_index;
use search::runs::{self, play_hands, street_name};
use search::solve::{LeafChoice, LeafValues};
use search::{leaf_path, SearchAgent, Settings};
use serde_json::json;

fn args() -> (String, HashMap<String, String>, Vec<String>) {
    let mut it = std::env::args().skip(1);
    let cmd = it.next().unwrap_or_default();
    let mut opts = HashMap::new();
    let mut rest = Vec::new();
    let all: Vec<String> = it.collect();
    let mut i = 0;
    while i < all.len() {
        if let Some(k) = all[i].strip_prefix("--") {
            let v = all.get(i + 1).cloned().unwrap_or_default();
            opts.insert(k.to_string(), v);
            i += 2;
        } else {
            rest.push(all[i].clone());
            i += 1;
        }
    }
    (cmd, opts, rest)
}

fn get<T: std::str::FromStr>(opts: &HashMap<String, String>, k: &str, default: T) -> T {
    opts.get(k).and_then(|v| v.parse().ok()).unwrap_or(default)
}

fn need(opts: &HashMap<String, String>, k: &str) -> String {
    opts.get(k)
        .cloned()
        .unwrap_or_else(|| panic!("--{k} is needed"))
}

/// The census of a table strategy file (ROADMAP 4.2 and 4.5, (b)'s cost; `search::census`):
/// `--strategy FILE[?read=RULES]` in every seat, `--deals` (20,000), `--seed` (1), `--threads`
/// (0: every core), `--tables DIR`, `--map on|off` (off), `--out FILE` (the line, also
/// printed).
fn census(opts: &HashMap<String, String>) {
    let run = search::census::CensusRun {
        strategy: need(opts, "strategy"),
        tables: opts.get("tables").map(PathBuf::from),
        deals: get(opts, "deals", 20_000),
        seed: get(opts, "seed", 1),
        threads: get(opts, "threads", 0),
        load: match opts.get("map").map(String::as_str) {
            None | Some("off") => search::Load::Read,
            Some("on") => search::Load::Map,
            Some(other) => {
                eprintln!("search census: --map on or off, not {other:?}");
                std::process::exit(2);
            }
        },
    };
    let line = match search::census::run(&run) {
        Ok(line) => line,
        Err(e) => {
            eprintln!("search census: {e}");
            std::process::exit(1);
        }
    };
    println!("{line}");
    if let Some(out) = opts.get("out") {
        if let Err(e) = std::fs::write(out, format!("{line}\n")) {
            eprintln!("search census: {out}: {e}");
            std::process::exit(1);
        }
    }
}

/// `--tables`, when given.
fn tables(opts: &HashMap<String, String>) -> Option<PathBuf> {
    opts.get("tables").map(PathBuf::from)
}

/// `--map on|off`: the strategy file and the leaf tables memory-mapped rather than read
/// into memory (`blueprint::Load`, IDEAS.md A4). Off by default. The same play either way.
fn load_option(opts: &HashMap<String, String>) -> search::Load {
    match opts.get("map").map(String::as_str) {
        None | Some("off") => search::Load::Read,
        Some("on") => search::Load::Map,
        Some(x) => panic!("--map on or off, not {x:?}"),
    }
}

/// The blueprint in `strategy`. A strategy trained with a rake plays only at a table with
/// the same rake (`--rake`) unless `--any-rake 1` asks for it (Phase 10, section 3.2); one
/// trained with an ante only if `--any-ante 1` asks, as every table here has none.
fn load_blueprint(
    opts: &HashMap<String, String>,
    strategy: &Path,
) -> Blueprint<Arc<blueprint::Buckets>> {
    let bp = Blueprint::open(strategy, tables(opts).as_deref(), load_option(opts))
        .expect("the blueprint loads");
    let table = rake_chips(&table_rake(opts), &bp);
    let asked = get(opts, "any-rake", 0u32) != 0;
    if let Err(e) = blueprint::check_rake(&bp.game().config().rake, &table, asked) {
        panic!("{}: {e} (--any-rake 1)", strategy.display());
    }
    let asked = get(opts, "any-ante", 0u32) != 0;
    if let Err(e) = blueprint::check_ante(bp.game().config().ante, 0, asked) {
        panic!("{}: {e} (--any-ante 1)", strategy.display());
    }
    bp
}

/// `bench` and `pair` play their hands without a rake (`runs::play_hands`,
/// `paired::paired_deals`), so they refuse `--rake` rather than search at one rake and play
/// at another: `match` and `lbr` take it.
fn refuse_rake(opts: &HashMap<String, String>, command: &str) {
    if !table_rake(opts).is_none() {
        panic!("search {command} plays its hands without a rake: --rake is refused (match and lbr take it)");
    }
}

fn load_search(opts: &HashMap<String, String>, strategy: &Path, settings: Settings) -> SearchAgent {
    let bp = Arc::new(load_blueprint(opts, strategy));
    search_on(opts, bp, strategy, settings)
}

/// The search agent on a loaded blueprint, with the leaf tables `--leaf FILE` (which must be
/// there) or else `<strategy file>.leaf` when there.
fn search_on(
    opts: &HashMap<String, String>,
    bp: Arc<Blueprint<Arc<blueprint::Buckets>>>,
    strategy: &Path,
    settings: Settings,
) -> SearchAgent {
    let settings = Settings {
        rake: rake_chips(&table_rake(opts), &bp),
        ..settings
    };
    let net_kind = settings.leaf_source.net_kind();
    let load = load_option(opts);
    let agent = match opts.get("leaf") {
        Some(leaf) => SearchAgent::with_leaf_file_as(bp, strategy, Path::new(leaf), settings, load),
        None => SearchAgent::with_leaf_tables_as(bp, strategy, settings, load),
    }
    .expect("the search agent loads");
    match (net_kind, opts.get("value-net")) {
        (None, None) => agent,
        (None, Some(_)) => panic!("--value-net needs --leaf-source fnet or tnet"),
        (Some(_), None) => panic!("--leaf-source fnet and tnet need --value-net FILE"),
        (Some(_), Some(file)) => {
            let net = valuenet::Net::load(Path::new(file))
                .unwrap_or_else(|e| panic!("--value-net {file}: {e}"));
            agent
                .with_value_net(Arc::new(net))
                .unwrap_or_else(|e| panic!("--value-net {file}: {e}"))
        }
    }
}

/// The options of side B in `match --against search`: these options, with each `--b-NAME`
/// in place of `--NAME` (its settings and `--leaf`).
fn side_b(opts: &HashMap<String, String>) -> HashMap<String, String> {
    let mut b: HashMap<String, String> = opts
        .iter()
        .filter(|(k, _)| !k.starts_with("b-"))
        .map(|(k, v)| (k.clone(), v.clone()))
        .collect();
    for (k, v) in opts {
        if let Some(name) = k.strip_prefix("b-") {
            b.insert(name.to_string(), v.clone());
        }
    }
    b
}

/// `--rake none|PERCENT,CAP[,nfnd]` (Phase 10): the table's rake, in big blinds (`5,3,nfnd`
/// is K1). None by default.
fn table_rake(opts: &HashMap<String, String>) -> format::Rake {
    match opts.get("rake") {
        None => format::Rake::NONE,
        Some(r) => format::Rake::parse(r).unwrap_or_else(|e| panic!("--rake {r}: {e}")),
    }
}

/// `rake` in the blueprint's chips.
fn rake_chips(rake: &format::Rake, bp: &Blueprint<Arc<blueprint::Buckets>>) -> nlhe::Rake {
    rake.at(bp.game().config().big_blind)
        .unwrap_or_else(|e| panic!("--rake: {e}"))
}

/// The table every 20 big blind game here is played at: 2,000 chips, blinds 50 and 100.
fn stack_of(bp: &Blueprint<Arc<blueprint::Buckets>>) -> u32 {
    bp.game().config().stack
}

/// Settings from the command line (each one optional).
fn settings(opts: &HashMap<String, String>) -> Settings {
    let d = Settings::default();
    let mut s = Settings {
        flop_target: get(opts, "flop-target", d.flop_target),
        flop_iterations: get(opts, "flop-iterations", d.flop_iterations),
        turn_target: get(opts, "turn-target", d.turn_target),
        turn_iterations: get(opts, "turn-iterations", d.turn_iterations),
        river_target: get(opts, "river-target", d.river_target),
        river_iterations: get(opts, "river-iterations", d.river_iterations),
        prune: get(opts, "prune", d.prune),
        ..d
    };
    if let Some(m) = opts.get("turn-river-menu") {
        s.turn_river_menu = search::solve::river_menu_named(m).expect("a known river menu");
    }
    if let Some(c) = opts.get("leaf-choice") {
        s.leaf_choice = LeafChoice::named(c).expect("--leaf-choice opponent or both");
    }
    if let Some(p) = opts.get("play") {
        s.play = search::solve::play_named(p).expect("--play average or final");
    }
    if let Some(v) = opts.get("leaf-values") {
        s.leaf_values = LeafValues::named(v).expect("--leaf-values f32 or f16");
    }
    if let Some(p) = opts.get("precision") {
        s.precision = subgame::Precision::named(p).expect("--precision f64 or f32");
    }
    if let Some(m) = opts.get("method") {
        s.method = subgame::Method::named(m).unwrap_or_else(|e| panic!("--method: {e}"));
    }
    if let Some(v) = opts.get("leaf-source") {
        s.leaf_source = search::LeafSource::named(v).expect("--leaf-source tables, fnet or tnet");
    }
    match opts.get("range-floor").map(String::as_str) {
        None | Some("off") => {}
        Some(f) => {
            let share: f64 = f.parse().unwrap_or_else(|_| {
                panic!("--range-floor {f}: a share of the range (0.005 for 0.5%) or off")
            });
            if let Err(e) = search::floor::check(share) {
                panic!("--range-floor {f}: {e}");
            }
            s.range_floor = Some(share);
        }
    }
    // Unknown options are not refused, so a misspelt preflop switch would leave the preflop
    // search off without a word: those are refused here.
    const PREFLOP: [&str; 4] = [
        "preflop",
        "preflop-trigger",
        "preflop-target",
        "preflop-iterations",
    ];
    if let Some(k) = opts
        .keys()
        .find(|k| k.starts_with("preflop") && !PREFLOP.contains(&k.as_str()))
    {
        panic!("--{k}: the preflop search's options are --preflop on|off, --preflop-trigger, --preflop-target and --preflop-iterations");
    }
    match opts.get("preflop").map(String::as_str) {
        None | Some("off") => {}
        Some("on") => {
            let d = search::PreflopSettings::default();
            s.preflop = Some(search::PreflopSettings {
                trigger: get(opts, "preflop-trigger", d.trigger),
                target: get(opts, "preflop-target", d.target),
                iterations: get(opts, "preflop-iterations", d.iterations),
            });
        }
        Some(x) => panic!("--preflop on or off, not {x:?}"),
    }
    s
}

/// `search lbr6`: LBR6 with `search6:`, `over:`, `borrow:`, `nearer:`, `pfsearch:`, `council:` and `both:` opponents, and L3's X (`search6:`
/// names with `adapt=on`, one instance a place), whose counts are added to the report after
/// the run, each kind under its own key (`search6`, `pfsearch`, `l3`; the module notes).
fn lbr6_with_counts(args: &[String]) -> ExitCode {
    type Report = Box<dyn Fn() -> serde_json::Value>;
    // The searchers by kind ("search6", "pfsearch"), each with its name and its report.
    let kept: std::cell::RefCell<Vec<(&str, String, Report)>> =
        std::cell::RefCell::new(Vec::new());
    let xs = search::adapt_host::LbrX::new();
    let hook = |ask: &lbr6::cli::Ask<'_>| {
        let (spec, tables, load) = (ask.spec, ask.tables, ask.load);
        // L3's X (adapt=on): one instance a place, each with its report.
        if let Some(r) = xs.opponent(ask) {
            return Some(r.map(|(x, opponent)| {
                let report: Report = Box::new(move || search::adapt_host::x_report(&x));
                kept.borrow_mut().push(("l3", opponent.name.clone(), report));
                opponent
            }));
        }
        // The council, read as the fixed strategy it is.
        if let Some(r) = search::agents::council_reader(spec, ask.place) {
            return Some(r.map(|strategy| {
                let counted = Arc::clone(&strategy);
                let report: Report = Box::new(move || counted.report().into_iter().collect());
                kept.borrow_mut().push(("council", spec.to_string(), report));
                lbr6::Opponent::new(spec, strategy)
            }));
        }
        // The council with a searcher under it: a stranger to it, so the searcher.
        if let Some(r) = search::agents::both_named(spec, 0) {
            return Some(r.map(|both| lbr6::Opponent::new(spec, Arc::new(search::both::Read::new(both)))));
        }
        // Our file, asking another one at some decisions.
        if let Some(r) = search::agents::borrow_reader(spec) {
            return Some(r.map(|(borrow, _)| lbr6::Opponent::new(spec, borrow)));
        }
        // Two of our files, the nearer one answering.
        if let Some(r) = search::agents::nearer_reader(spec) {
            return Some(r.map(|(nearer, _)| lbr6::Opponent::new(spec, nearer)));
        }
        // A shelf of files, one for each table, or the thinking on them.
        if let Some(r) = search::agents::shelf_reader(spec) {
            return Some(r.map(|(shelf, _)| lbr6::Opponent::new(spec, shelf)));
        }
        // A file for each depth of the stacks.
        if let Some(r) = search::agents::depth_reader(spec) {
            return Some(r.map(|(depth, _)| lbr6::Opponent::new(spec, depth)));
        }
        // Our file with learned answers to foreign raises before the flop.
        if let Some(r) = search::agents::patched_reader(spec) {
            return Some(r.map(|(patched, _)| lbr6::Opponent::new(spec, patched)));
        }
        // The quick bot, and without its rare moves any strategy that `lbr6` can't open by itself.
        let inner = spec.strip_prefix(lbr6::cut::PREFIX).and_then(|rest| lbr6::Cut::split(rest).ok()).map_or(spec, |x| x.1);
        let ours = arena::names::known(inner).is_ok_and(|e| e.lbr6.as_deref() == Some("search lbr6"));
        if spec.starts_with(quick::PREFIX) || inner != spec && ours {
            return Some(search::agents::strategy(spec).map(|o| lbr6::Opponent::new(spec, o.strategy)));
        }
        // Search over any strategy: its base opens by its own name.
        if let Some(r) = search::agents::over_reader(spec) {
            return Some(r.map(|(over, _)| {
                let counted = Arc::clone(&over);
                let report: Report = Box::new(move || {
                    let c = counted.counts();
                    serde_json::json!({"decisions": c.decisions, "searched": c.searched, "solves": c.solves, "left": c.left})
                });
                kept.borrow_mut().push(("over", spec.to_string(), report));
                lbr6::Opponent::new(spec, over)
            }));
        }
        if let Some(r) = search::seat6::lbr6_searcher(spec, tables, load) {
            return Some(r.map(|(name, agent)| {
                let counted = Arc::clone(&agent);
                let report: Report = Box::new(move || {
                    let mut r = search::seat6::report(&counted);
                    // With the preflop search on, its solves' times (clock times).
                    if let Some(ms) = search::seat6::take_preflop_solve_ms(&counted) {
                        r["preflop_solve_ms"] = serde_json::json!(ms);
                    }
                    r
                });
                kept.borrow_mut().push(("search6", name.clone(), report));
                lbr6::Opponent::new(name, agent)
            }));
        }
        search::table_preflop::lbr6_searcher(spec, tables, load).map(|r| {
            r.map(|(name, agent)| {
                let counted = Arc::clone(&agent);
                let report: Report = Box::new(move || search::table_preflop::report(&counted));
                kept.borrow_mut().push(("pfsearch", name.clone(), report));
                lbr6::Opponent::new(name, agent)
            })
        })
    };
    let code = lbr6::cli::main_with(args.iter().cloned(), &hook);
    let kept = kept.borrow();
    if kept.is_empty() {
        return code;
    }
    let mut counts: serde_json::Map<String, serde_json::Value> = serde_json::Map::new();
    for (kind, name, report) in kept.iter() {
        let by_name = counts
            .entry(kind.to_string())
            .or_insert_with(|| serde_json::json!({}));
        by_name[name.as_str()] = report();
    }
    let out = args.windows(2).find(|w| w[0] == "--out").map(|w| &w[1]);
    let added = out.and_then(|path| {
        let mut report: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(path).ok()?).ok()?;
        for (kind, by_name) in &counts {
            report[kind.as_str()] = by_name.clone();
        }
        let text = serde_json::to_string_pretty(&report).ok()? + "\n";
        std::fs::write(path, text).ok()
    });
    if added.is_none() {
        for (kind, by_name) in &counts {
            eprintln!("{kind}: {by_name}");
        }
    }
    code
}

fn main() -> ExitCode {
    let raw: Vec<String> = std::env::args().skip(1).collect();
    // The tools/cloud trainer has no command word: its first argument is an option.
    if raw.first().is_some_and(|s| s.starts_with("--")) {
        std::process::exit(cloud_job(&raw));
    }
    // The six-max commands are the blueprint's and LBR6's, with `search6:` names as well
    // (`search::seat6`).
    match raw.first().map(String::as_str) {
        Some("table-match") => {
            return match blueprint::table_match::command(&raw[1..], &search::seat6::table_seat)
            {
                Ok(()) => ExitCode::SUCCESS,
                Err(e) => {
                    eprintln!("search table-match: {e}");
                    ExitCode::FAILURE
                }
            };
        }
        Some("lbr6") => return lbr6_with_counts(&raw[1..]),
        Some("table-latency") => {
            let threads = raw[1..]
                .windows(2)
                .find(|w| w[0] == "--threads")
                .and_then(|w| w[1].parse::<usize>().ok())
                .unwrap_or(1);
            rayon::ThreadPoolBuilder::new()
                .num_threads(threads)
                .build_global()
                .ok();
            return match blueprint::latency::command(&raw[1..], &search::seat6::latency_seat) {
                Ok(()) => ExitCode::SUCCESS,
                Err(e) => {
                    eprintln!("search table-latency: {e}");
                    ExitCode::FAILURE
                }
            };
        }
        _ => {}
    }
    let (cmd, opts, rest) = args();
    match cmd.as_str() {
        "leaf" => leaf(&opts),
        "match" => head_to_head(&opts),
        "pair" => pair(&opts),
        "lbr" => lbr(&opts),
        "compare" => compare(&rest),
        "bench" => bench(&opts),
        "ranges" => ranges(&opts),
        "table-ranges" => table_ranges(&opts),
        "trees" => trees(&opts),
        "scale" => scale(&opts),
        "quality" => quality(&opts),
        "turn-judge" => turn_judge(&opts),
        "serve" => serve(&opts),
        "netfile" => netfile(&opts),
        "valuedata" => valuedata(&opts),
        "netdata" => netdata(&opts),
        "netvalues" => netvalues(&opts),
        "o1" => o1(&opts),
        "latency" => latency(&rest, &opts),
        "census" => census(&opts),
        _ => {
            eprintln!(
                "search leaf|match|lbr|compare|bench|ranges|serve|table-match|lbr6|census (see the source for options)"
            );
            std::process::exit(2);
        }
    }
    ExitCode::SUCCESS
}

/// `search quality`: one page on each searcher (`search::quality`), the figures in `--out`.
fn quality(opts: &HashMap<String, String>) {
    use search::quality::{page, spots::SpotKind};
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let split = |key: &str| -> Option<Vec<String>> {
        Some(opts.get(key)?.split(',').map(|x| x.trim().to_string()).collect())
    };
    let mut plan = page::Plan::default();
    plan.agents = split("agent").expect("--agent NAME[,NAME...]");
    plan.checks = get(opts, "checks", plan.checks);
    if let Some(kinds) = split("kinds") {
        let kind = |k: &String| SpotKind::NAMED.into_iter().find(|s| s.key() == k);
        plan.kinds = kinds.iter().map(|k| kind(k).expect("--kinds river2,river3,river4,turn2,flop2")).collect();
    }
    plan.spots = get(opts, "spots", plan.spots);
    plan.table = opts.get("table").cloned();
    plan.reference.passes = get(opts, "passes", plan.reference.passes);
    if let Some(hands) = opts.get("hands") {
        let hands: Vec<usize> = hands.split('/').map(|n| n.parse().expect("--hands F/T/R")).collect();
        plan.hands = hands.try_into().expect("--hands F/T/R: hands a table on each street");
    }
    plan.deals = get(opts, "deals", plan.deals);
    plan.decisions = get(opts, "decisions", plan.decisions);
    if let Some(seeds) = split("seeds") {
        let seeds: Vec<u64> = seeds.iter().map(|s| s.parse().expect("--seeds A,B,C")).collect();
        plan.seeds = seeds.try_into().expect("--seeds A,B,C: one for each check");
    }
    let found = page::run(&plan, tables(opts).as_deref(), &|line| eprintln!("{line}"));
    let found = found.unwrap_or_else(|e| {
        eprintln!("search quality: {e}");
        std::process::exit(1)
    });
    for i in 0..found.names.len() {
        println!("{}", found.page(i));
        if i > 0 {
            println!("{}", found.against_first(i));
        }
    }
    if let Some(out) = opts.get("out") {
        std::fs::write(out, format!("{}\n", found.json(&plan))).expect("--out is written");
    }
}

/// `search turn-judge`: repair 4's judge (`search::quality::turns`), one searcher's turns with
/// three players solved to the end of the hand and cut at the river card.
fn turn_judge(opts: &HashMap<String, String>) {
    use search::quality::turns::{judge, page, Judge};
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let name = need(opts, "agent");
    let work = Judge {
        spots: get(opts, "spots", 20),
        hands: get(opts, "hands", 150),
        scored: get(opts, "scored", 6),
        passes: get(opts, "passes", 128),
        seed: get(opts, "seed", 1_317_303),
    };
    let named = search::seat6::Named::parse(name.strip_prefix(search::seat6::PREFIX).unwrap_or(&name));
    let scores = named
        .and_then(|n| n.open(tables(opts).as_deref(), blueprint::Load::Map))
        .and_then(|agent| judge(&agent, &work))
        .unwrap_or_else(|e| {
            eprintln!("search turn-judge: {e}");
            std::process::exit(1)
        });
    println!("{}", page(&name, &scores));
    if let Some(out) = opts.get("out") {
        let row = |s: &search::quality::turns::TurnScore| {
            json!({"deal": s.deal, "pot": s.pot, "reference": s.reference, "file": s.file,
                   "end": s.end, "cut": s.cut, "seconds": s.seconds})
        };
        let rows: Vec<serde_json::Value> = scores.iter().map(row).collect();
        let all = json!({"agent": name, "work": format!("{work:?}"), "turns": rows});
        std::fs::write(out, format!("{all}\n")).expect("--out is written");
    }
}

/// `search netfile`: an untrained network (random weights) for timing.
fn netfile(opts: &HashMap<String, String>) {
    let kind = valuenet::Kind::named(&need(opts, "kind")).expect("--kind flop_end, turn or river");
    let hidden: Vec<usize> = need(opts, "hidden")
        .split(',')
        .map(|x| x.trim().parse().expect("--hidden: sizes like 1024,1024,1024"))
        .collect();
    let net = valuenet::Net::random(kind, &hidden, get(opts, "seed", 1));
    let out = PathBuf::from(need(opts, "out"));
    net.save(&out).expect("the network file is written");
    eprintln!(
        "wrote {}: {} {:?}, {} parameters",
        out.display(),
        kind.name(),
        hidden,
        net.parameters()
    );
}

/// Exit code after a stop asked for by a signal: the parts done are saved, start again
/// (with `--resume` under the trainer contract) to go on.
const STOPPED: i32 = 75;

fn say_line(v: serde_json::Value) {
    use std::io::Write;
    let mut out = std::io::stdout().lock();
    let _ = writeln!(out, "{v}");
    let _ = out.flush();
}

fn global_threads(threads: Option<usize>) {
    if let Some(t) = threads {
        rayon::ThreadPoolBuilder::new()
            .num_threads(t)
            .build_global()
            .ok();
    }
}

/// `search leaf`: the leaf tables of a strategy file (heads-up, or a table blueprint's pots
/// of two), in parts in a work folder, then `<file>.leaf`.
fn leaf(opts: &HashMap<String, String>) {
    use search::leaf_job::{self, JobConfig, JobEnd, CHECKPOINT};
    let strategy = PathBuf::from(need(opts, "strategy"));
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let config = JobConfig {
        strategy: strategy.clone(),
        tables: tables(opts),
        deals: get(opts, "deals", 4_000_000),
        seed: get(opts, "seed", 7),
        part_nodes: get(opts, "part-nodes", leaf_job::PART_NODES),
        lanes: get(opts, "lanes", search::leaf::MODICUM_LANES),
        out: None,
        rake: table_rake(opts),
        // `--start flop`: the preflop search's tables (flop starts by starting hands).
        start: match opts.get("start").map(String::as_str) {
            None | Some("turn") => search::leaf::Start::Turn,
            Some("flop") => search::leaf::Start::Flop,
            Some(s) => panic!("--start {s}: turn or flop"),
        },
        // `--cells DIR`: a table blueprint's turn tables indexed by the flop buckets of the
        // bucket tables in DIR (built over the blueprint's own turn table), not its own.
        cells: opts.get("cells").map(PathBuf::from),
    };
    let work = opts.get("work").map(PathBuf::from).unwrap_or_else(|| {
        let mut w = strategy.as_os_str().to_owned();
        w.push(format!(".{}-parts", config.start.extension()));
        w.into()
    });
    cfr::signal::watch_sigterm().ok();
    cfr::signal::watch_sigint().ok();
    let resume = work.join(CHECKPOINT).exists();
    // A heads-up strategy file, or a table blueprint's (its pots of two).
    let end = leaf_job::run_file(
        &config,
        &work,
        resume,
        &cfr::signal::stop_requested,
        &mut |v| eprintln!("{v}"),
    )
    .unwrap_or_else(|e| {
        eprintln!("search leaf: {e}");
        std::process::exit(1)
    });
    match end {
        JobEnd::Stopped => {
            eprintln!(
                "stopped; the parts done are in {}: run the same command again to go on",
                work.display()
            );
            std::process::exit(STOPPED);
        }
        JobEnd::Done(built) => {
            let out = match config.start {
                search::leaf::Start::Turn => leaf_path(&strategy),
                search::leaf::Start::Flop => search::agent::preflop_leaf_path(&strategy),
            };
            if std::fs::rename(&built, &out).is_err() {
                std::fs::copy(&built, &out)
                    .expect("the tables are copied next to the strategy file");
            }
            std::fs::remove_dir_all(&work).ok();
            let header =
                search::leaf::LeafTables::read_header(&out).expect("the tables were written");
            println!("{}", serde_json::to_string(&header).unwrap());
            eprintln!("wrote {}", out.display());
        }
    }
}

/// The leaf table job under the `tools/cloud` trainer contract (see the module
/// documentation). Returns the exit code.
fn cloud_job(items: &[String]) -> i32 {
    use search::leaf_job::{self, JobConfig, JobEnd};
    use search::plan_job::{self, PlanConfig, PlanEnd};
    let fail = |e: String| {
        eprintln!("search: {e}");
        1
    };
    let resume = items.iter().any(|s| s == "--resume");
    let mut map = HashMap::new();
    let rest: Vec<&String> = items.iter().filter(|s| *s != "--resume").collect();
    let mut i = 0;
    while i < rest.len() {
        let Some(k) = rest[i].strip_prefix("--") else {
            return fail(format!("unexpected argument {:?}", rest[i]));
        };
        if !["config", "checkpoint-dir", "threads"].contains(&k) {
            return fail(format!("the job takes no --{k}"));
        }
        let Some(v) = rest.get(i + 1) else {
            return fail(format!("--{k} needs a value"));
        };
        map.insert(k.to_string(), v.to_string());
        i += 2;
    }
    let (Some(config), Some(dir)) = (map.get("config"), map.get("checkpoint-dir")) else {
        return fail("--config and --checkpoint-dir are needed".into());
    };
    let threads = match map.get("threads").map(|t| t.parse::<usize>()) {
        Some(Ok(t)) if t > 0 => Some(t),
        Some(_) => return fail("--threads: a number above 0".into()),
        None => None,
    };
    let text = match std::fs::read_to_string(config) {
        Ok(t) => t,
        Err(e) => return fail(format!("--config: {e}")),
    };
    // A plan has a gate, Phase 9's data job a `valuedata` key; anything else is the leaf
    // table job alone.
    let parsed = serde_json::from_str::<serde_json::Value>(&text).ok();
    let is_plan = parsed.as_ref().is_some_and(|v| v.get("gate").is_some());
    let is_data = parsed.as_ref().is_some_and(|v| v.get("valuedata").is_some());
    global_threads(threads);
    if let Err(e) = cfr::signal::watch_sigterm() {
        return fail(e.to_string());
    }
    let dir = Path::new(dir);
    if is_data {
        use search::valuedata::{self, DataConfig, DataEnd};
        let config = match DataConfig::from_json(&text) {
            Ok(c) => c,
            Err(e) => return fail(format!("--config: {e}")),
        };
        let bp = match Blueprint::load(&config.strategy, config.tables.as_deref()) {
            Ok(bp) => Arc::new(bp),
            Err(e) => return fail(format!("{}: {e}", config.strategy.display())),
        };
        return match valuedata::run(
            bp,
            &config,
            dir,
            resume,
            &cfr::signal::stop_requested,
            &mut say_line,
        ) {
            Ok(DataEnd::Done(_)) => 0,
            Ok(DataEnd::Stopped) => STOPPED,
            Err(e) => fail(e),
        };
    }
    if is_plan {
        let config = match PlanConfig::from_json(&text) {
            Ok(c) => c,
            Err(e) => return fail(format!("--config: {e}")),
        };
        let bp = match Blueprint::load(&config.strategy, config.tables.as_deref()) {
            Ok(bp) => Arc::new(bp),
            Err(e) => return fail(format!("{}: {e}", config.strategy.display())),
        };
        return match plan_job::run(
            bp,
            &config,
            dir,
            resume,
            &cfr::signal::stop_requested,
            &mut say_line,
        ) {
            Ok(PlanEnd::Done(_)) => 0,
            // The run being played is given up: leave at once, before the machine goes.
            Ok(PlanEnd::Stopped) => STOPPED,
            Err(e) => fail(e),
        };
    }
    let config: JobConfig = match serde_json::from_str(&text) {
        Ok(c) => c,
        Err(e) => return fail(format!("--config: {e}")),
    };
    if let Err(e) = config.check() {
        return fail(format!("--config: {e}"));
    }
    match leaf_job::run_file(
        &config,
        dir,
        resume,
        &cfr::signal::stop_requested,
        &mut say_line,
    ) {
        Ok(JobEnd::Done(_)) => 0,
        Ok(JobEnd::Stopped) => STOPPED,
        Err(e) => fail(e),
    }
}

fn agent_named(
    opts: &HashMap<String, String>,
    name: &str,
    strategy: &Path,
    settings: Settings,
) -> Arc<dyn Strategy + Send + Sync> {
    match name {
        "search" => Arc::new(load_search(opts, strategy, settings)),
        "blueprint" => Arc::new(load_blueprint(opts, strategy)),
        _ => panic!("unknown agent {name}"),
    }
}

fn head_to_head(opts: &HashMap<String, String>) {
    let strategy = PathBuf::from(need(opts, "strategy"));
    let deals: u64 = get(opts, "deals", 1000);
    let seed: u64 = get(opts, "seed", 1);
    let threads: usize = get(opts, "threads", 4);
    let against = opts
        .get("against")
        .cloned()
        .unwrap_or_else(|| "blueprint".into());
    let shared_randomness = get(opts, "shared-randomness", 0u32) != 0;
    let aivat = match opts.get("aivat").map(String::as_str) {
        None | Some("on") => true,
        Some("off") => false,
        Some(other) => panic!("--aivat: on or off, not {other:?}"),
    };
    // One blueprint, shared by the search agent and the opponent (a 200bb file is 0.5 GB).
    let bp = Arc::new(load_blueprint(opts, &strategy));
    let stack = stack_of(&bp);
    let searcher = search_on(opts, Arc::clone(&bp), &strategy, settings(opts));
    let other: Arc<dyn Strategy + Send + Sync> = match against.as_str() {
        "blueprint" => Arc::clone(&bp) as Arc<dyn Strategy + Send + Sync>,
        "search" => {
            let b = side_b(opts);
            Arc::new(search_on(&b, Arc::clone(&bp), &strategy, settings(&b)))
        }
        _ => panic!("unknown agent {against}"),
    };
    // Search against search: side B is named search-b in the report.
    let b_name = if against == "search" {
        "search-b".to_string()
    } else {
        against.clone()
    };
    let t0 = Instant::now();
    let report = runs::head_to_head_scored(
        runs::Side {
            name: "search",
            strategy: Arc::new(searcher),
            answers: false,
        },
        runs::Side {
            name: &b_name,
            strategy: other,
            answers: against == "blueprint",
        },
        stack,
        deals,
        seed,
        threads,
        shared_randomness,
        table_rake(opts),
        aivat,
    )
    .expect("the match runs");
    eprintln!("{} s", t0.elapsed().as_secs_f64());
    println!("{}", report.summary());
    if let Some(out) = opts.get("out") {
        report.save(Path::new(out)).expect("the report saves");
    }
}

fn pair(opts: &HashMap<String, String>) {
    refuse_rake(opts, "pair");
    let strategy = PathBuf::from(need(opts, "strategy"));
    let deals: u64 = get(opts, "deals", 1000);
    let seed: u64 = get(opts, "seed", 1);
    let scale: f64 = get(opts, "rescale", 4.0);
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let bp = Arc::new(load_blueprint(opts, &strategy));
    let c = bp.game().config();
    let table = (c.stack, c.small_blind, c.big_blind);
    let mut with = opts.clone();
    with.insert("preflop".into(), "on".into());
    let mut without = opts.clone();
    without.insert("preflop".into(), "off".into());
    // With the preflop search on, the agent doesn't load without its preflop leaf tables.
    let mut a = SearchAgent::with_leaf_tables(Arc::clone(&bp), &strategy, settings(&with))
        .expect("the search agent loads");
    a.keep_records = true;
    let b = SearchAgent::with_leaf_tables(Arc::clone(&bp), &strategy, settings(&without))
        .expect("the search agent loads");
    let opponent = search::paired::Rescaled {
        bp: Arc::clone(&bp),
        scale,
    };
    let t0 = Instant::now();
    let per_deal = search::paired::paired_deals(&a, &b, &opponent, table, deals, seed);
    let mut summary = search::paired::summary(&per_deal);
    summary["seed"] = json!(seed);
    summary["rescale"] = json!(scale);
    summary["seconds"] = json!(t0.elapsed().as_secs_f64());
    // The agent with the preflop search: its solves by street, the preflop's among them.
    summary["a_solves"] = json!(runs::solves_by_street(&a.take_records()));
    say_line(summary.clone());
    if let Some(out) = opts.get("out") {
        let v = json!({"summary": summary, "per_deal": per_deal});
        std::fs::write(out, serde_json::to_string(&v).unwrap()).expect("the result saves");
    }
}

fn lbr(opts: &HashMap<String, String>) {
    let strategy = PathBuf::from(need(opts, "strategy"));
    let name = need(opts, "agent");
    let setting = need(opts, "setting");
    let hands: u64 = get(opts, "hands", 1000);
    let seed: u64 = get(opts, "seed", 1);
    let bp = Arc::new(load_blueprint(opts, &strategy));
    // The search agent keeps a record of its solves, to count the re-solves LBR's bets cause.
    let searcher = (name == "search").then(|| {
        let mut a = search_on(opts, Arc::clone(&bp), &strategy, settings(opts));
        a.keep_records = true;
        Arc::new(a)
    });
    let agent: Arc<dyn Strategy + Send + Sync> = match &searcher {
        Some(a) => Arc::clone(a) as Arc<dyn Strategy + Send + Sync>,
        None if name == "blueprint" => Arc::clone(&bp) as Arc<dyn Strategy + Send + Sync>,
        None => agent_named(opts, &name, &strategy, settings(opts)),
    };
    let (deals, summary) = runs::lbr_run_raked(
        &name,
        agent,
        searcher.as_deref(),
        &setting,
        stack_of(&bp),
        hands,
        seed,
        rake_chips(&table_rake(opts), &bp),
    )
    .expect("LBR runs");
    println!("{summary}");
    let out = need(opts, "out");
    deals.save(Path::new(&out)).expect("the deals save");
}

/// `search serve`: one decision a line (`search::serve`), until stdin ends.
fn serve(opts: &HashMap<String, String>) {
    use search::leaf::LeafTables;
    use search::serve::{Server, Table};
    let strategy = PathBuf::from(need(opts, "strategy"));
    let threads: usize = get(opts, "threads", 4);
    global_threads(Some(threads));
    let name = opts
        .get("agent")
        .cloned()
        .unwrap_or_else(|| "search".into());
    let bp = Arc::new(load_blueprint(opts, &strategy));
    let stack = stack_of(&bp);
    let mut info = json!({"agent": name, "strategy": strategy, "threads": threads,
                          "strategy_hash": search::leaf::file_hash(&strategy).expect("hashed"),
                          "stack": stack});
    let searcher = if name == "search" {
        let settings = Settings {
            turn_threads: threads,
            ..settings(opts)
        };
        let leaf = opts
            .get("leaf")
            .map(PathBuf::from)
            .unwrap_or_else(|| leaf_path(&strategy));
        let header = LeafTables::read_header(&leaf).unwrap_or_else(|e| {
            eprintln!("search serve: the leaf tables {}: {e}", leaf.display());
            std::process::exit(1)
        });
        if header.strategy_hash != info["strategy_hash"] {
            eprintln!(
                "search serve: {} was built from another strategy file",
                leaf.display()
            );
            std::process::exit(1);
        }
        if let Err(e) = search::solve::check_lanes(header.lanes, settings.leaf_choice) {
            eprintln!("search serve: {}: {e}", leaf.display());
            std::process::exit(1);
        }
        let tables = LeafTables::open_as(&leaf, LeafValues::F32, load_option(opts))
            .expect("the leaf tables load");
        info["leaf"] = json!({"file": leaf, "header": header});
        info["settings"] = json!({
            "flop_target": settings.flop_target, "flop_iterations": settings.flop_iterations,
            "turn_target": settings.turn_target, "turn_iterations": settings.turn_iterations,
            "river_target": settings.river_target,
            "river_iterations": settings.river_iterations, "prune": settings.prune,
            "turn_threads": settings.turn_threads, "flop_parallel": settings.flop_parallel,
            "leaf_choice": settings.leaf_choice.name(),
            "method": search::runs::method_json(settings.method),
            "precision": settings.precision.name(),
            "range_floor": settings.range_floor,
            "play": format!("{:?}", settings.play).to_lowercase()});
        let mut a = SearchAgent::new(Arc::clone(&bp), Some(Arc::new(tables)), settings);
        a.keep_records = true;
        Some(a)
    } else if name == "blueprint" {
        None
    } else {
        eprintln!("search serve: --agent search or blueprint");
        std::process::exit(2);
    };
    info["resident_bytes"] = json!(blueprint::resident_bytes());
    if load_option(opts).is_map() {
        info["load"] = json!("map");
        info["resident_now"] = json!(blueprint::resident_split());
    }
    let strategy_ref: &dyn Strategy = match &searcher {
        Some(a) => a,
        None => bp.as_ref(),
    };
    let server = Server {
        strategy: strategy_ref,
        searcher: searcher.as_ref().map(|a| a as &dyn search::serve::Searcher),
        table: Table {
            stack,
            ..Table::slumbot(1)
        },
        info,
    };
    eprintln!("search serve: ready ({name})");
    let stdin = std::io::stdin();
    let stdout = std::io::stdout();
    server
        .run(stdin.lock(), stdout.lock())
        .expect("stdin and stdout work");
}

fn compare(rest: &[String]) {
    let a = Deals::load(Path::new(&rest[0])).expect("deals A");
    let b = Deals::load(Path::new(&rest[1])).expect("deals B");
    let mut v = runs::compare(&a, &b).expect("the same deals");
    v["a"] = json!(rest[0]);
    v["b"] = json!(rest[1]);
    println!("{v}");
}

fn bench(opts: &HashMap<String, String>) {
    refuse_rake(opts, "bench");
    let strategy = PathBuf::from(need(opts, "strategy"));
    let hands: u64 = get(opts, "hands", 100);
    let seed: u64 = get(opts, "seed", 1);
    let threads: usize = get(opts, "threads", 4);
    rayon::ThreadPoolBuilder::new()
        .num_threads(threads)
        .build_global()
        .ok();
    let settings = Settings {
        turn_threads: threads,
        ..settings(opts)
    };
    let mut agent = load_search(opts, &strategy, settings);
    // `--rescale x`: against the blueprint with its preflop raises x times as large
    // (`paired::Rescaled`), so the preflop search has off-menu raises to answer.
    let report = match opts.get("rescale") {
        None => runs::bench(&mut agent, hands, seed),
        Some(x) => {
            let opponent = search::paired::Rescaled {
                bp: Arc::clone(&agent.bp),
                scale: x.parse().expect("--rescale takes a number"),
            };
            let mut report = runs::bench_against(&mut agent, Some(&opponent), hands, seed);
            report["opponent_rescale"] = json!(opponent.scale);
            report
        }
    };
    let mut report = report;
    if load_option(opts).is_map() {
        // Mapped: say so, with the memory at the end split into private memory and the
        // mapped files' pages (resident now; the system can drop those).
        report["load"] = json!("map");
        report["resident_now"] = json!(blueprint::resident_split());
    }
    let text = serde_json::to_string_pretty(&report).unwrap();
    println!("{text}");
    if let Some(path) = opts.get("out") {
        std::fs::write(path, text).expect("the report saves");
    }
}

/// `search latency record|run|hardest --strategy FILE ...`: the arena's latency commands
/// (`arena::latency::cli`) with two more agents, `search` (with `settings`, `--threads`) and
/// `blueprint`, loaded once on first use, so the loading time is the run's initialization.
/// `record` takes the blueprint's stack unless `--stack` (big blinds) is given.
fn latency(rest: &[String], opts: &HashMap<String, String>) {
    let Some(cmd) = rest.first() else {
        eprintln!("search latency record|run|hardest --strategy FILE ...");
        std::process::exit(2);
    };
    let threads: usize = get(opts, "threads", 16);
    rayon::ThreadPoolBuilder::new()
        .num_threads(threads)
        .build_global()
        .ok();
    let strategy = PathBuf::from(need(opts, "strategy"));
    let bp: std::cell::RefCell<Option<Arc<Blueprint<Arc<blueprint::Buckets>>>>> =
        std::cell::RefCell::new(None);
    let blueprint = || {
        bp.borrow_mut()
            .get_or_insert_with(|| Arc::new(load_blueprint(opts, &strategy)))
            .clone()
    };
    let mut opts = opts.clone();
    opts.insert("threads".into(), threads.to_string());
    if cmd == "record" && !opts.contains_key("stack") {
        opts.insert("stack".into(), (stack_of(&blueprint()) / 100).to_string());
    }
    let resolve = |name: &str| -> Result<(arena::Agent, f64), String> {
        let t0 = Instant::now();
        let agent = match name {
            "blueprint" => search::play::strategy_agent("blueprint", blueprint()),
            "search" => {
                let s = Settings {
                    turn_threads: threads,
                    ..settings(&opts)
                };
                search::play::strategy_agent(
                    "search",
                    Arc::new(search_on(&opts, blueprint(), &strategy, s)),
                )
            }
            _ => match arena::latency::testbots::by_name(name) {
                Some(agent) => agent,
                None => search::agents::agent(name, 0, &nlhe::Rake::NONE)?,
            },
        };
        Ok((agent, t0.elapsed().as_secs_f64() * 1000.0))
    };
    if let Err(e) = arena::latency::cli::main(cmd, &opts, &resolve) {
        eprintln!("search latency: {e}");
        std::process::exit(1);
    }
}

fn ranges(opts: &HashMap<String, String>) {
    let strategy = PathBuf::from(need(opts, "strategy"));
    let hands: u64 = get(opts, "hands", 200);
    let seed: u64 = get(opts, "seed", 1);
    let agent = load_search(opts, &strategy, settings(opts));
    // [street][own, opponent]: (decisions, in the range, in the solve, sum of percentile)
    let mut tally: HashMap<&'static str, [[f64; 4]; 2]> = HashMap::new();
    play_hands(&agent, hands, seed, |state, me, _| {
        let street = state.street();
        if street == Street::Preflop {
            return;
        }
        let public = PublicState::new(state);
        let r = agent.street_ranges(&public, street, me);
        let plan = agent.plan(&public);
        let bb = state.big_blind_seat();
        let t = tally.entry(street_name(street)).or_default();
        for (k, seat) in [me, 1 - me].into_iter().enumerate() {
            let hole = state.hole_cards(seat);
            let c = combo_index(hole[0], hole[1]);
            let w = &r[seat];
            let in_range = w[c] > 0.0;
            let player = if seat == bb { 0 } else { 1 };
            let in_solve = plan
                .as_ref()
                .is_some_and(|p| p.solve.combos[player].binary_search(&c).is_ok());
            // The share of the range's weight on combos lighter than the real one.
            let total: f64 = w.iter().sum();
            let lighter: f64 = w.iter().filter(|&&x| x < w[c]).sum();
            let x = &mut t[k];
            x[0] += 1.0;
            x[1] += in_range as u8 as f64;
            x[2] += in_solve as u8 as f64;
            x[3] += if total > 0.0 { lighter / total } else { 0.0 };
        }
    });
    let mut out = serde_json::Map::new();
    for s in ["flop", "turn", "river"] {
        if let Some(t) = tally.get(s) {
            let one = |x: &[f64; 4]| {
                json!({"decisions": x[0], "in_range": x[1] / x[0], "in_solve": x[2] / x[0],
                       "mean_weight_below": x[3] / x[0]})
            };
            out.insert(s.into(), json!({"own": one(&t[0]), "opponent": one(&t[1])}));
        }
    }
    out.insert("hands".into(), json!(hands));
    out.insert("seed".into(), json!(seed));
    let text = serde_json::to_string_pretty(&out).unwrap();
    println!("{text}");
    if let Some(path) = opts.get("out") {
        std::fs::write(path, text).expect("the report saves");
    }
}

/// `search table-ranges`: the range check on a table blueprint (`search::range_check`).
fn table_ranges(opts: &HashMap<String, String>) {
    use search::range_check::{self, Check, Count, STREETS};
    let strategy = PathBuf::from(need(opts, "strategy"));
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let list = |k: &str, default: &str| -> Vec<String> {
        opts.get(k)
            .map(String::as_str)
            .unwrap_or(default)
            .split(',')
            .map(str::to_string)
            .collect()
    };
    let floors: Vec<f64> = list("floors", "0.005,0.02,0.05")
        .iter()
        .map(|x| {
            let f: f64 = x.parse().unwrap_or(f64::NAN);
            search::floor::check(f).unwrap_or_else(|e| panic!("--floors: {e}"));
            f
        })
        .collect();
    let check = Check {
        hands: get(opts, "hands", 1_000),
        seed: get(opts, "seed", 1),
        floors,
        prune: get(opts, "prune", Settings::default().prune),
        spots: get(opts, "spots", 0),
    };
    let bp = Arc::new(
        blueprint::TableBlueprint::open(&strategy, tables(opts).as_deref(), load_option(opts))
            .unwrap_or_else(|e| panic!("{}: {e}", strategy.display())),
    );
    let seated = blueprint::seat::answering_agent("blueprint", Arc::clone(&bp));
    let bots = list("bots", "random,minraise,raise,call,tag,mixed,blueprint");
    let settings_names: Vec<String> = std::iter::once("none".to_string())
        .chain(check.floors.iter().map(|f| f.to_string()))
        .collect();
    let one = |n: &Count| {
        let looks = n.looks.max(1) as f64;
        json!({"looks": n.looks, "zero": n.zero as f64 / looks,
               "out_of_solve": n.out_of_solve as f64 / looks,
               "mean_weight_below": n.weight_below / looks})
    };
    let mut report = Vec::new();
    for name in &bots {
        let bot = if name == "blueprint" {
            seated.clone()
        } else {
            arena::bots::builtin(name).unwrap_or_else(|| panic!("--bots: no bot {name:?}"))
        };
        let t0 = Instant::now();
        let r = range_check::run(&bp, &seated, &bot, &check);
        let mut kinds = serde_json::Map::new();
        for (kind, label) in ["bot_seat", "blueprint_seats"].into_iter().enumerate() {
            let mut streets = serde_json::Map::new();
            for (k, street) in STREETS.into_iter().enumerate() {
                let mut by = serde_json::Map::new();
                for (j, s) in settings_names.iter().enumerate() {
                    by.insert(s.clone(), one(&r.counts[kind][k][j]));
                }
                streets.insert(street_name(street).into(), by.into());
            }
            kinds.insert(label.into(), streets.into());
        }
        let mut timings = serde_json::Map::new();
        for (k, spots) in r.spots.iter().enumerate() {
            let mut rows = Vec::new();
            for spot in spots {
                let mut row = serde_json::Map::new();
                row.insert("hand".into(), json!(spot.hand));
                for (j, s) in settings_names.iter().enumerate() {
                    let share = (j > 0).then(|| check.floors[j - 1]);
                    let settings = Settings {
                        prune: check.prune,
                        turn_threads: rayon::current_num_threads(),
                        ..Settings::default()
                    };
                    let t = range_check::time_spot(&*bp, spot, share, &settings)
                        .unwrap_or_else(|e| panic!("hand {}: {}", spot.hand, e.0));
                    row.insert(s.clone(), json!(t));
                }
                rows.push(serde_json::Value::Object(row));
            }
            timings.insert(["turn", "river"][k].into(), rows.into());
        }
        let line = json!({"bot": r.bot, "hands": check.hands, "seed": check.seed,
                          "prune": check.prune, "seats": kinds, "timings": timings,
                          "seconds": t0.elapsed().as_secs_f64()});
        eprintln!("{}: {:.1} s", r.bot, t0.elapsed().as_secs_f64());
        report.push(line);
    }
    let text = serde_json::to_string_pretty(&json!({"strategy": strategy, "bots": report}))
        .expect("the report is JSON");
    println!("{text}");
    if let Some(path) = opts.get("out") {
        write_text(Path::new(path), &text);
    }
}

/// Sizes of the trees the search solves, on a few common lines, at a stack depth: the
/// flop's street tree, the turn's subgame tree (every river, the river menu of a turn solve)
/// and the river's subgame tree.
fn trees(opts: &HashMap<String, String>) {
    use nlhe::Action::{Call, Check, RaiseTo};
    use search::street::{to_subgame, Kind, StreetTree};
    let bb: u32 = get(opts, "stack-bb", 20);
    let menus = blueprint::menu(
        &opts
            .get("menu")
            .cloned()
            .unwrap_or_else(|| "standard".into()),
    )
    .expect("a known menu");
    let settings = settings(opts);
    let config = Config::new(&[bb * 100, bb * 100], 50, 100, 0, 0).unwrap();
    let deal = Deal::new(&[[0, 1], [2, 3]], [12, 25, 38, 47, 51]).unwrap();
    let board: Vec<Card> = vec![12, 25, 38, 47, 51];
    let preflops: [(&str, Vec<nlhe::Action>); 3] = [
        ("limped", vec![Call, Check]),
        ("raised 2.5", vec![RaiseTo(250), Call]),
        ("3-bet to 7.5", vec![RaiseTo(250), RaiseTo(750), Call]),
    ];
    let mut out = Vec::new();
    for (name, pre) in preflops {
        let mut s = State::new(&config, deal).unwrap();
        for &a in &pre {
            s.apply(a).unwrap();
        }
        let flop = StreetTree::build(&s, &menus, &[]);
        let decisions = flop.decisions();
        let leaves = flop
            .nodes
            .iter()
            .filter(|n| matches!(n.kind, Kind::End))
            .count();
        // The turn after the flop checks through, and after a bet of three quarters called.
        let mut turns = Vec::new();
        for line in [
            vec![Check, Check],
            vec![Check, RaiseTo(s.pot() * 3 / 4), Call],
        ] {
            let mut t = s.clone();
            let mut ok = true;
            for &a in &line {
                ok &= t.apply(search::street::legalize(&t, a)).is_ok();
            }
            if !ok || t.street() != Street::Turn {
                continue;
            }
            let tree = StreetTree::build(&t, &menus, &[]);
            let rivers: Vec<Option<StreetTree>> = tree
                .nodes
                .iter()
                .map(|n| {
                    matches!(n.kind, Kind::End)
                        .then(|| StreetTree::build(&n.state, &settings.turn_river_menu, &[]))
                })
                .collect();
            let conv = to_subgame(&tree, &rivers, &board[..4]);
            let mut r = t.clone();
            r.apply(Check).unwrap();
            r.apply(Check).unwrap();
            let river = StreetTree::build(&r, &menus, &[]);
            let rconv = to_subgame(&river, &[], &board);
            turns.push(json!({"turn_pot": t.pot(), "turn_street_nodes": tree.nodes.len(),
                              "turn_ends": tree.nodes.iter().filter(|n| matches!(n.kind, Kind::End)).count(),
                              "turn_subgame_nodes": conv.tree.nodes.len(),
                              "river_subgame_nodes": rconv.tree.nodes.len()}));
        }
        out.push(
            json!({"line": name, "flop_pot": s.pot(), "flop_nodes": flop.nodes.len(),
                        "flop_decisions": decisions, "flop_leaves": leaves, "turns": turns}),
        );
    }
    // The whole abstract game's turn starts: one leaf table per start, 7 or 16 lanes of
    // 200 x 200 flop buckets in f32.
    let root = State::new(&config, deal).unwrap();
    let abstract_tree = abstract_game::tree::BettingTree::build(&root, &menus);
    let starts = search::leaf::turn_starts_in(&abstract_tree).len();
    // Decision points by street: the turn's and river's are what a leaf table build walks.
    let mut by_street = [0usize; 4];
    for id in 0..abstract_tree.len() as u32 {
        by_street[abstract_tree.node(id).street as usize] += 1;
    }
    let table_bytes = |lanes: usize| starts as u64 * lanes as u64 * 200 * 200 * 4;
    println!(
        "{}",
        serde_json::to_string_pretty(&json!({"stack_bb": bb, "lines": out,
            "abstract_nodes": abstract_tree.len(), "abstract_nodes_by_street": by_street,
            "turn_starts": starts,
            "leaf_table_bytes_at_200_buckets": table_bytes(search::leaf::MODICUM_LANES),
            "leaf_table_bytes_at_200_buckets_16_lanes": table_bytes(search::leaf::BOTH_LANES)}))
        .unwrap()
    );
}

/// Collects flop and turn decisions from hands against the blueprint, then times the solve
/// of each again from scratch on 1, 2 and 4 threads.
fn scale(opts: &HashMap<String, String>) {
    let strategy = PathBuf::from(need(opts, "strategy"));
    let hands: u64 = get(opts, "hands", 40);
    let seed: u64 = get(opts, "seed", 1);
    let spots: usize = get(opts, "spots", 6);
    let base = load_search(opts, &strategy, settings(opts));
    let mut saved: Vec<State> = Vec::new();
    play_hands(&base, hands, seed, |state, _, _| {
        let street = state.street();
        let n = saved.iter().filter(|s| s.street() == street).count();
        if matches!(street, Street::Flop | Street::Turn) && n < spots {
            saved.push(state.clone());
        }
    });
    let mut rows = Vec::new();
    for state in &saved {
        let public = PublicState::new(state);
        let mut row = serde_json::Map::new();
        row.insert("street".into(), json!(street_name(state.street())));
        for t in [1usize, 2, 4] {
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(t)
                .build()
                .unwrap();
            let ms = pool.install(|| {
                let mut agent = SearchAgent::new(
                    Arc::clone(&base.bp),
                    base.leaf.clone(),
                    Settings {
                        turn_threads: t,
                        flop_parallel: t > 1,
                        ..settings(opts)
                    },
                );
                agent.keep_records = true;
                agent.plan(&public);
                agent
                    .take_records()
                    .into_iter()
                    .rev()
                    .find(|r| r.street == state.street())
                    .map(|r| (r.ms, r.solver_nodes, r.combos, r.iterations))
            });
            if let Some((ms, nodes, combos, it)) = ms {
                row.insert(format!("ms_{t}"), json!(ms));
                row.insert("nodes".into(), json!(nodes));
                row.insert("combos".into(), json!(combos));
                row.insert("iterations".into(), json!(it));
            }
        }
        rows.push(serde_json::Value::Object(row));
    }
    let text = serde_json::to_string_pretty(&rows).unwrap();
    println!("{text}");
    if let Some(path) = opts.get("out") {
        std::fs::write(path, text).expect("the report saves");
    }
}

/// `search valuedata`: Phase 9's data job in a work folder, going on from what is there
/// (Ctrl-C stops it; the same command goes on).
fn valuedata(opts: &HashMap<String, String>) {
    use search::valuedata::{self, DataConfig, DataEnd};
    let path = need(opts, "config");
    let text = std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("--config {path}: {e}"));
    let config = DataConfig::from_json(&text).unwrap_or_else(|e| panic!("--config {path}: {e}"));
    let work = PathBuf::from(need(opts, "work"));
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let bp = Arc::new(
        Blueprint::load(&config.strategy, config.tables.as_deref()).expect("the blueprint loads"),
    );
    cfr::signal::watch_sigterm().ok();
    cfr::signal::watch_sigint().ok();
    let resume = work.join(valuedata::CHECKPOINT).exists();
    let end = valuedata::run(
        bp,
        &config,
        &work,
        resume,
        &cfr::signal::stop_requested,
        &mut |v| eprintln!("{v}"),
    )
    .unwrap_or_else(|e| {
        eprintln!("search valuedata: {e}");
        std::process::exit(1)
    });
    match end {
        DataEnd::Stopped => {
            eprintln!("stopped; run the same command again to go on");
            std::process::exit(STOPPED);
        }
        DataEnd::Done(m) => println!("{}", m["counts"]),
    }
}

fn fail_with(cmd: &str, e: impl std::fmt::Display) -> ! {
    eprintln!("search {cmd}: {e}");
    std::process::exit(1)
}

fn write_text(path: &Path, text: &str) {
    std::fs::write(path, text).unwrap_or_else(|e| fail_with("", format!("{}: {e}", path.display())));
}

/// `search netdata`: T's training arrays from a finished data job (`search::netdata`):
/// `t-train`, `t-test` and `t-noise` in `--out`, and `t.json`.
fn netdata(opts: &HashMap<String, String>) {
    use search::netdata::{turn_rows, Work, META};
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let work = Work::open(Path::new(&need(opts, "work"))).unwrap_or_else(|e| fail_with("netdata", e));
    let out = PathBuf::from(need(opts, "out"));
    std::fs::create_dir_all(&out).unwrap_or_else(|e| fail_with("netdata", e));
    let ([train, test, noise], empty) = turn_rows(&work).unwrap_or_else(|e| fail_with("netdata", e));
    for (rows, name) in [(&train, "t-train"), (&test, "t-test"), (&noise, "t-noise")] {
        rows.write(&out, name).unwrap_or_else(|e| fail_with("netdata", e));
    }
    let info = json!({
        "kind": "turn", "data_sha256": work.manifest_sha256, "prune": work.prune,
        "rows": {"train": train.n, "test": test.n, "noise": noise.n}, "without_labels": empty,
        "meta": META, "naming": "standard (valuenet::standard_row)",
    });
    write_text(&out.join("t.json"), &serde_json::to_string_pretty(&info).unwrap());
    println!("{info}");
}

/// `search netvalues`: a network's values at flop-end states, as the flop search asks for
/// them (an F network directly, a T network averaged over the turn card: F's labels), in the
/// states' own naming (`NAME-v.npy`) and as training rows (`NAME-{x,y,m,meta}.npy`).
fn netvalues(opts: &HashMap<String, String>) {
    use search::netdata::{net_rows, META};
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let net_path = need(opts, "net");
    let net = Arc::new(valuenet::Net::load(Path::new(&net_path)).unwrap_or_else(|e| fail_with("netvalues", e)));
    let prune: f64 = need(opts, "prune").parse().unwrap_or_else(|_| fail_with("netvalues", "--prune takes a number"));
    let mut states = Vec::new();
    let mut files = serde_json::Map::new();
    for f in need(opts, "states").split(',').filter(|f| !f.is_empty()) {
        let path = Path::new(f);
        let sum = search::harvest::file_sha256(path).unwrap_or_else(|e| fail_with("netvalues", e));
        states.extend(search::harvest::read_file(path).unwrap_or_else(|e| fail_with("netvalues", e)));
        files.insert(f.to_string(), json!(sum));
    }
    let best_response = match opts.get("best-response").map(String::as_str) {
        None | Some("on") => true,
        Some("off") => false,
        Some(x) => fail_with("netvalues", format!("--best-response takes on or off, not {x}")),
    };
    let (values, rows) = net_rows(Arc::clone(&net), &states, prune, get(opts, "chunk", 16), best_response)
        .unwrap_or_else(|e| fail_with("netvalues", e));
    let out = PathBuf::from(need(opts, "out"));
    let name = need(opts, "name");
    std::fs::create_dir_all(&out).unwrap_or_else(|e| fail_with("netvalues", e));
    let flat: Vec<f32> = values.iter().flat_map(|v| v[0].iter().chain(&v[1]).copied()).collect();
    valuenet::npy::write(&out.join(format!("{name}-v.npy")), values.len(), valuenet::OUTPUTS, &flat)
        .unwrap_or_else(|e| fail_with("netvalues", e));
    rows.write(&out, &name).unwrap_or_else(|e| fail_with("netvalues", e));
    let info = json!({
        "net": net.header, "net_file": net_path, "states": files, "prune": prune,
        "best_response": best_response, "rows": rows.n,
        "meta": META, "naming": "NAME-v: the states' own; NAME-x/y/m: standard",
    });
    write_text(&out.join(format!("{name}.json")), &serde_json::to_string_pretty(&info).unwrap());
    println!("{}", json!({"rows": rows.n, "name": name}));
}

/// `search o1`: the offline check O1 on a finished data job with an F network: `o1.jsonl`
/// (one line a state) and `o1.json` (the reading).
fn o1(opts: &HashMap<String, String>) {
    use search::netdata::{o1, Work};
    global_threads(opts.get("threads").and_then(|t| t.parse().ok()));
    let work = Work::open(Path::new(&need(opts, "work"))).unwrap_or_else(|e| fail_with("o1", e));
    let net_path = need(opts, "net");
    let net = Arc::new(valuenet::Net::load(Path::new(&net_path)).unwrap_or_else(|e| fail_with("o1", e)));
    let (lines, mut summary) = o1(&work, Arc::clone(&net)).unwrap_or_else(|e| fail_with("o1", e));
    summary["net"] = serde_json::to_value(&net.header).unwrap();
    summary["data_sha256"] = json!(work.manifest_sha256);
    let out = PathBuf::from(need(opts, "out"));
    std::fs::create_dir_all(&out).unwrap_or_else(|e| fail_with("o1", e));
    let text: String = lines.iter().map(|l| format!("{l}\n")).collect();
    write_text(&out.join("o1.jsonl"), &text);
    write_text(&out.join("o1.json"), &serde_json::to_string_pretty(&summary).unwrap());
    println!("{summary}");
}

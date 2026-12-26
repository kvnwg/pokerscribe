//! The hole finder (`exam::holes`; `docs/research/runs/exam/thinker/holes/README.md`): what a perfect opponent wins from a bot, and from its file, at real spots.
//!
//! ```text
//! holes look BOT FILE turn|river SEED FIRST COUNT DEALS THREADS [odd=1/3,0.6,1.25,2] [each=yes] [rare=0.002] [rivers=0] [step=1] [but=ROWS]
//! holes cut FILE OUT T
//! ```
//!
//! `look`: COUNT table numbers from FIRST on, DEALS deals each, a JSON line per number. FILE: `blueprint:...`. BOT: anybody who can say his chances for a
//! hand, `over:...` among them, or `shy:SHARE`: the file, folding SHARE of its calls against sizes that aren't on its menu (a hole made on purpose), or
//! `cut2:SHARE:NAME`: NAME without its moves under SHARE after the flop in pots of two, decided at the table (the bot that `cut` makes as a file), or
//! `fair:NAME`: NAME, folding less to bets smaller than any it knows, and `even:NAME` with the bluff's break-even for raises too (`exam::tricks::Fair`).
//! `odd`: sizes on nobody's menu, in shares of the pot; `1bb` is a bet of one big blind, `min` the least raise after a bet. `odd=none`: the menu's sizes alone.
//! `each=yes`: also what each of them wins alone, beside the menu's; a row's figures then go on in the order of its `odd`: each
//! beside the menu's, then as tricks, betting it instead of checking, folding, calling and betting otherwise (`exam::holes::HOW`).
//! `rivers=N`: from a turn on, only two times N rivers of the 48 are played; on the one half he makes up his mind, on the other he is paid. `rare=X`:
//! places the bot gets to more rarely are played on by the file.
//!
//! `step=10`: every tenth table number, COUNT of them. `but=ROWS`: not those that a file of such lines holds already.
//!
//! `cut`: FILE with moves under T dropped after the flop in pots of two alone (two at the street's start), as `blueprint post-process` drops them everywhere.

use std::path::Path;
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{Street as At, TableNext};
use blueprint::PostProcess;
use exam::holes::{Bot, Cut2, Job, Seen, Shy, Size, ODD};
use exam::forks::Shared;
use exam::tricks::{size, Fair};
use nlhe::{Action, Street};
use rayon::prelude::*;
use serde_json::{json, Value};

fn seen(s: &Seen) -> Value {
    let short = |x: f64| (x * 1e3).round() / 1e3;
    json!([s.deal, s.by_bot as u8, s.pot, s.share.map(|x| (x * 1e5).round() / 1e5), s.wins.each_ref().map(|w| w.iter().copied().map(short).collect::<Vec<_>>()), s.place])
}

fn look(args: &[String]) -> Result<(), String> {
    let (options, args): (Vec<String>, Vec<String>) = args.iter().cloned().partition(|a| ["odd=", "each=", "rare=", "rivers=", "step=", "but="].iter().any(|k| a.starts_with(k)));
    let [bot, file, street, numbers @ ..] = args.as_slice() else { return Err("look BOT FILE turn|river SEED FIRST COUNT DEALS THREADS".into()) };
    let [seed, first, count, deals, threads] = numbers else { return Err("five numbers: SEED FIRST COUNT DEALS THREADS".into()) };
    let number = |x: &String| x.parse::<u64>().map_err(|_| format!("{x}: not a number"));
    let (seed, first, count, deals, threads) = (number(seed)?, number(first)?, number(count)?, number(deals)?, number(threads)?);
    let share = |x: &str| -> Result<f64, String> {
        let one = |x: &str| x.parse::<f64>().map_err(|_| format!("{x}: not a share"));
        x.split_once('/').map_or_else(|| one(x), |(a, b)| Ok(one(a)? / one(b)?))
    };
    let (mut odd, mut each, mut rare, mut rivers, mut step, mut had) = (ODD.to_vec(), false, 0.002, 0, 1, Vec::new());
    for o in &options {
        match o.split_once('=').expect("filtered") {
            ("odd", "none") => odd.clear(),
            ("odd", list) => odd = list.split(',').map(size).collect::<Result<_, _>>()?,
            ("each", x) => each = x == "yes",
            ("rivers", x) => rivers = x.parse().ok().filter(|&n| n <= 24).ok_or("rivers=N, at most 24")?,
            ("step", x) => step = x.parse().map_err(|_| "step=N")?,
            ("but", x) => {
                let rows = std::fs::read_to_string(x).map_err(|e| format!("{x}: {e}"))?;
                had = rows.lines().map(|l| serde_json::from_str::<Value>(l).ok()?["number"].as_u64()).collect::<Option<Vec<u64>>>().ok_or(format!("{x}: a line that isn't a row"))?;
            }
            (_, x) => rare = share(x)?,
        }
    }
    let street = match street.as_str() {
        "turn" => Street::Turn,
        "river" => Street::River,
        _ => return Err("turn or river".into()),
    };
    let named = |name: &str| -> Result<Shared, String> {
        let even = name.starts_with("even:");
        let Some(name) = name.strip_prefix("fair:").or(name.strip_prefix("even:")) else { return Ok(search::agents::strategy(name)?.strategy) };
        let of = search::agents::strategy(name)?;
        Ok(Arc::new(Fair { file: of.strategy, even, menu: Arc::new(of.table.ok_or("fair:blueprint:FILE")?.game().menus().clone()) }))
    };
    let opened = search::agents::strategy(file)?;
    let menu = Arc::new(opened.table.ok_or("FILE is a table strategy file, blueprint:FILE")?.game().menus().clone());
    let plain = opened.strategy;
    let bot: Box<dyn Fn() -> Bot + Send + Sync> = if let Some(rest) = bot.strip_prefix("cut2:") {
        let (under, name) = rest.split_once(':').ok_or("cut2:SHARE:NAME")?;
        let cut = Arc::new(Cut2 { file: search::agents::strategy(name)?.strategy, under: under.parse().map_err(|_| "cut2:SHARE:NAME")? });
        Box::new(move || Bot { strategy: cut.clone(), moves: cut.clone() })
    } else if let Some(share) = bot.strip_prefix("shy:") {
        let shy = Arc::new(Shy { file: Arc::clone(&plain), menu: menu.clone(), share: share.parse().map_err(|_| "shy:SHARE")? });
        Box::new(move || Bot::plain(shy.clone()))
    } else if let Some(over) = search::agents::over_reader(bot) {
        let (over, _) = over?;
        Box::new(move || {
            // Nothing remembered from another deal, so a line depends on its own deals alone.
            let one = Arc::new(over.beside(None));
            Bot { strategy: one.clone(), moves: one }
        })
    } else {
        let s = named(bot)?;
        Box::new(move || Bot::plain(Arc::clone(&s)))
    };
    let job = Job { file: plain, bot, menu, street, odd: odd.clone(), each, rivers, rare, seed };
    let names: Vec<String> = odd.iter().map(|s| match s { Size::Pot(x) => format!("{x:.2}"), Size::Blinds(n) => format!("{n}bb"), Size::Least => "min".into() }).collect();
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        let numbers: Vec<u64> = (0..count).map(|i| first + i * step).filter(|n| !had.contains(n)).collect();
        numbers.into_par_iter().with_max_len(1).for_each(|n| {
            let started = Instant::now();
            let spots: Vec<Value> = (n * deals..(n + 1) * deals).filter_map(|d| job.deal(d)).map(|s| seen(&s)).collect();
            println!("{}", json!({"number": n, "deals": deals, "odd": names, "seconds": (started.elapsed().as_secs_f64() * 10.0).round() / 10.0, "spots": spots}));
        });
    });
    Ok(())
}

/// The decision points after the flop whose street began with two players.
fn pots_of_two(tree: &abstract_game::TableTree, players: usize) -> Vec<bool> {
    let mut two = vec![false; tree.len()];
    let mut seen = vec![false; tree.len()];
    // A decision point, how many are left there, and how many there were at its street's start.
    let mut open = vec![(0u32, players, players)];
    while let Some((id, left, began)) = open.pop() {
        if std::mem::replace(&mut seen[id as usize], true) {
            continue;
        }
        let street = tree.node(id).street;
        two[id as usize] = street != At::Preflop && began == 2;
        for (i, action) in tree.actions(id).enumerate() {
            let left = left - matches!(action, Action::Fold) as usize;
            if let TableNext::Node(next) = tree.next(id, i) {
                open.push((next, left, if tree.node(next).street == street { began } else { left }));
            }
        }
    }
    two
}

fn cut(args: &[String]) -> Result<(), String> {
    let [file, out, at] = args else { return Err("cut FILE OUT T".into()) };
    let how = PostProcess::parse(&format!("threshold:{at}"))?;
    let (spec, game, mut strategy) = blueprint::load_table_file(Path::new(file), None).map_err(|e| e.to_string())?;
    let layout = strategy.check_game(&game)?;
    if layout.is_shared() {
        return Err("a file that shares its storage: some rows belong to pots of two and others at once".into());
    }
    let two = pots_of_two(game.tree(), spec.players);
    let (mut weights, mut scratch, mut sets, mut changed) = (Vec::new(), Vec::new(), 0u64, 0u64);
    for node in (0..two.len() as u32).filter(|&n| two[n as usize]) {
        let (n, start) = (layout.node_actions(node), layout.node_start(node, 0));
        for set in strategy.probs[start..start + n * layout.node_buckets(node) as usize].chunks_exact_mut(n) {
            sets += set.iter().any(|&x| x > 0) as u64;
            changed += (how.apply(set, &mut weights, &mut scratch) > 0.0) as u64;
        }
    }
    strategy.header.post = Some(how);
    strategy.save(Path::new(out)).map_err(|e| e.to_string())?;
    println!("{}", json!({"decision_points": two.len(), "of_two": two.iter().filter(|&&x| x).count(), "sets": sets, "changed": changed}));
    Ok(())
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.split_first() {
        Some((what, rest)) if what == "look" => look(rest),
        Some((what, rest)) if what == "cut" => cut(rest),
        _ => Err("holes look ... | holes cut ...".into()),
    }
}

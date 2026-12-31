//! What a wrong guess of the others' hands costs search on the river: `exam::truth` for some table numbers, a JSON line each.
//!
//! ```text
//! truth [attack|sizes] OVER_NAME TABLE SEED FIRST COUNT HANDS THREADS [RARE] [also OPTIONS...] [told OPTIONS...] [library FILE...] [solver OPTIONS] [reads READS...]
//! ```
//!
//! `attack` first: what an attacker who knows the seat's play wins from each way too (`exam::truth::River::attack`).
//!
//! `sizes` first: with which bet sizes he wins it (`exam::truth::River::sizes`).
//!
//! OVER_NAME: `over:OPTIONS@NAME`, the seat's searcher and its file. TABLE: a weak kind (`learned:1316700`: its players by that seed, not by SEED), or `strong:NAME`, `strong:same` for the
//! seat's own file. OPTIONS: other searchers on the same file, played on the same rivers, each by what an `over:` name has before the
//! `@` (`streets=river&safe=0.5`), or by a whole name `over:...` on the same file where it asks files of its own (`lean=`, `adviser=`). Those after `told` are given the other player's real chances of every hand. READS: today's search with other guesses of the others' hands, `exam::reads::Reads` (`truth=flop+raise`), which may use the FILEs of the library and a solver of the flop and the turn (OPTIONS as above). Read with `docs/research/runs/search_next/river/truth.py`.

use std::sync::Arc;
use std::time::Instant;

use exam::reads::{Reads, NAMES};
use exam::truth::{Five, Job, River, Row};
use exam::Kind;
use rayon::prelude::*;
use search::quality::rest::ODDS;
use serde_json::{json, Value};

fn river(r: &River) -> Value {
    // Ten thousandths of a chip, or of a chance: the lines go into the repository.
    let short = |x: f64| (x * 1e4).round() / 1e4;
    let rows = |x: &[[f64; ODDS]]| x.iter().map(|r| r.map(short)).collect::<Vec<_>>();
    json!({
        "deal": r.deal, "pot": r.pot, "before": r.before, "values": r.worked.values.iter().map(|&x| short(x)).collect::<Vec<_>>(),
        "parts": rows(&r.worked.parts), "odd": rows(&r.worked.odd), "rare": short(r.worked.rare), "solves": r.solves, "silent": r.silent,
        "moves": r.moves.iter().map(|m| m.map(|n| NAMES[n])).collect::<Vec<_>>(), "bits": r.bits.iter().map(|&x| short(x)).collect::<Vec<_>>(),
        "sums": r.sums.iter().map(|&x| short(x)).collect::<Vec<_>>(), "streets": r.streets,
        "sizes": r.sizes.iter().map(|(name, x)| (name.clone(), json!(x.map(short)))).collect::<serde_json::Map<_, _>>(),
        "attack": r.attack.iter().map(|x| x.map(short)).collect::<Vec<_>>(),
    })
}

fn main() -> Result<(), String> {
    let mut args: Vec<String> = std::env::args().skip(1).collect();
    let [attack, sizes] = ["attack", "sizes"].map(|word| args.first().is_some_and(|a| a == word));
    args.drain(..(attack || sizes) as usize);
    let mut after = |word: &str| args.iter().position(|a| a == word).map_or(Vec::new(), |at| args.split_off(at).split_off(1));
    let [reads, solver, library, told, also] = ["reads", "solver", "library", "told", "also"].map(&mut after);
    let reads = reads.iter().map(|r| Reads::parse(r, library.len())).collect::<Result<Vec<_>, String>>()?;
    let open = |name: &String| search::agents::over_reader(name).ok_or(format!("{name}: not a searcher's name"))?.map(|o| o.0);
    let library = library.iter().map(|f| open(&format!("over:streets=river@{f}")).map(|o| o.beside(None))).collect::<Result<Vec<_>, String>>()?;
    let [name, table, numbers @ ..] = args.as_slice() else {
        return Err("truth [attack|sizes] OVER_NAME TABLE SEED FIRST COUNT HANDS THREADS [RARE] [also OPTIONS...] [told OPTIONS...] [library FILE...] [solver OPTIONS] [reads READS...]".into());
    };
    let number = |i: usize| -> Result<u64, String> {
        numbers.get(i).ok_or("too few arguments")?.parse().map_err(|_| "not a number".to_string())
    };
    let (seed, first, count, hands, threads) = (number(0)?, number(1)?, number(2)?, number(3)?, number(4)?);
    let rare = numbers.get(5).map_or(Ok(0.002), |x| x.parse().map_err(|_| "RARE is a share"))?;
    let (over, _) = search::agents::over_reader(name).ok_or("not a searcher's name")??;
    let (kind, players) = match table.split_once(':') {
        Some((kind, players)) if kind != "strong" => (kind, players.parse().map_err(|_| "KIND:SEED: not a number")?),
        _ => (table.as_str(), seed),
    };
    let five = match table.strip_prefix("strong:") {
        Some("same") => Five::Strong(Arc::clone(over.base())),
        Some(name) => Five::Strong(search::agents::strategy(name)?.strategy),
        None => Five::Weak(Kind::named(kind).ok_or(format!("no kind is called {kind}"))?),
    };
    let other = |o: &String| over.other(&search::over::Named::parse(&format!("{o}@"))?).map_err(|e| format!("{o}: {e}"));
    let all = |x: &[String]| x.iter().map(other).collect::<Result<Vec<_>, String>>();
    let whole = |o: &String| open(o).map(|o| o.beside(None));
    let others = also.iter().map(|o| if o.starts_with("over:") { whole(o) } else { other(o) }).collect::<Result<Vec<_>, String>>()?;
    let told = all(&told)?;
    let solver = solver.first().map(|o| open(&format!("over:{o}@{}", name.split_once('@').expect("a searcher's name has a file").1))).transpose()?.map(|o| o.beside(None));
    let job = Job { over, others, told, reads, library, solver, five, players, seed, hands, draws: 64, rare, attack, sizes };
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            let started = Instant::now();
            let Row { number, hands, rivers, failed } = job.row(n)?;
            let line = json!({
                "number": number, "hands": hands, "failed": failed, "seconds": started.elapsed().as_secs_f64(),
                "rivers": rivers.iter().map(river).collect::<Vec<_>>(),
            });
            println!("{line}");
            Ok(())
        })
    })
}

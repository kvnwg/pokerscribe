//! What somebody who knows how we play a flop or a turn wins from it ([`exam::known`]):
//! `known flop|turn OVER_NAME OTHERS_NAME SEED FIRST COUNT HANDS ONE_IN THREADS RARE also OVER_NAMES...`
//!
//! Plays the table numbers FIRST to FIRST+COUNT-1 of HANDS hands each, works one spot of ONE_IN out, and prints a line for each number. The ways are OVER_NAME itself and the others, in that order; the game of the round is OVER_NAME's.

use std::sync::Arc;
use std::time::Instant;

use exam::known::Job;
use nlhe::Street;
use rayon::prelude::*;
use search::adviser::PlayOuts;
use serde_json::json;

fn main() -> Result<(), String> {
    let mut args: Vec<String> = std::env::args().skip(1).collect();
    let also = args.iter().position(|a| a == "also").map_or(Vec::new(), |at| args.split_off(at).split_off(1));
    let [street, name, other, numbers @ ..] = args.as_slice() else {
        return Err("known flop|turn OVER_NAME OTHERS_NAME SEED FIRST COUNT HANDS ONE_IN THREADS RARE also OVER_NAMES...".into());
    };
    let street = match street.as_str() {
        "flop" => Street::Flop,
        "turn" => Street::Turn,
        x => return Err(format!("{x}: flop or turn")),
    };
    let number = |i: usize| -> Result<u64, String> { numbers.get(i).ok_or("too few arguments")?.parse().map_err(|_| "not a number".to_string()) };
    let (seed, first, count, hands, one_in, threads) = (number(0)?, number(1)?, number(2)?, number(3)?, number(4)?, number(5)?);
    let rare = numbers.get(6).ok_or("too few arguments")?.parse().map_err(|_| "RARE is a share")?;
    // The play-outs of all ways that ask advisers are kept in one place: two ways that weigh the same moves play them out once.
    let shared = Arc::new(PlayOuts::default());
    let open = |name: &String| -> Result<_, String> {
        let (plain, adviser) = search::agents::over_without_adviser(name).transpose()?.map_or((name.clone(), None), |(name, adviser)| (name, Some(adviser)));
        let over = search::agents::over_reader(&plain).ok_or(format!("{plain}: not a searcher's name"))??.0;
        Ok(match adviser {
            Some(adviser) => over.advised_by(Arc::new(Arc::into_inner(adviser).expect("nobody else has it").sharing(Arc::clone(&shared)))),
            None => over.beside(None),
        })
    };
    let ways = std::iter::once(name).chain(&also).map(open).collect::<Result<Vec<_>, String>>()?;
    let over = search::agents::over_reader(name).ok_or("not a searcher's name")??.0;
    let job = Job { street, over, ways, other: search::agents::strategy(other)?.strategy, seed, hands, one_in, rare };
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).for_each(|n| {
            let began = Instant::now();
            let (spots, failed) = job.row(n);
            let digits = |x: &[f64]| x.iter().map(|x| (x * 1e4).round() / 1e4).collect::<Vec<_>>();
            let spots: Vec<_> = spots.iter().map(|s| {
                json!({"deal": s.deal, "pot": s.pot, "first": s.first, "level": digits(&[s.open.level])[0], "knows": digits(&s.open.knows), "costs": digits(&s.open.costs), "other": digits(&s.open.other)})
            }).collect();
            println!("{}", json!({"number": n, "hands": hands, "one_in": one_in, "failed": failed, "seconds": began.elapsed().as_secs_f64(), "spots": spots}));
        })
    });
    Ok(())
}

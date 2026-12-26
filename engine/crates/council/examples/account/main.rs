//! The council's prices on paper, for a machine without numpy: what somebody wins who knows everything and plans a whole session around the accounts, and the lowest
//! prices that keep it under a bar (`docs/research/runs/council/next_version/council_3/README.md`, "How the prices are made"; the sums are in `sums.rs`).
//!
//! ```text
//! account --payers FOLDER --credit 7.5 --open S:E[:B:D][,...] [--second T:E[:B:D],...] (--at P[:c],... | --bar X | --bars M:X,...) [--from 1] [--step 0.025]
//! ```
//!
//! `FOLDER`: rows of `planner` with `--books 0`, `trap6.csv`, `books_trap6_0.5.csv` and `books_trap6_1.csv`, the same sessions in each. `--open`: what a strike wins a hand at five open
//! councils more than at five plain files, big blinds, with its error; `B:D` is what the strike itself books more, with its error. `--second`: the same for the second file
//! alone. Any number of attackers in both; the worst two together count. Prices are blinds a hand for each of five councils. With `--at` the bounds at those prices, also by
//! attacker of the open councils (`by`, in the order of `--open`). With `--bar` the lowest pair whose upper 95% bound isn't above X bb/100: first the lowest P in whole cents for
//! which any c up to P holds, then the lowest c in whole cents. With `--bars` each attacker of `--open` has its own bars: his best plan in the middle not above M, its bound not above X.
//! One line of JSON on the way out.

use std::collections::HashMap;

use serde_json::{json, Value};

mod sums;
use sums::{worst, Account, Bar, Bound, Strike};

const PAYERS: [&str; 3] = ["trap6", "books_trap6_0.5", "books_trap6_1"];

fn strike(text: &str) -> Strike {
    let x: Vec<f64> = text.split(':').map(|x| x.parse().unwrap_or_else(|_| panic!("{text}: WINS:ERROR or WINS:ERROR:BOOKS:ERROR"))).collect();
    match x[..] {
        [wins, error] => Strike { wins, error, ..Strike::default() },
        [wins, error, books, doubt] => Strike { wins, error, books, doubt },
        _ => panic!("{text}: WINS:ERROR or WINS:ERROR:BOOKS:ERROR"),
    }
}

/// A payer's sessions: by hand what it won and what it was booked.
fn sessions(path: &str) -> Vec<Vec<(f64, f64)>> {
    let text = std::fs::read_to_string(path).unwrap_or_else(|e| panic!("{path}: {e}"));
    let mut lines = text.lines().map(|x| x.split(',').collect::<Vec<_>>());
    let head = lines.next().expect("a first line");
    let at = |name: &str| head.iter().position(|x| *x == name).unwrap_or_else(|| panic!("{path}: no column {name}"));
    let (session, won, booked) = (at("session"), at("won"), at("booked"));
    let mut by: Vec<(u64, Vec<(f64, f64)>)> = Vec::new();
    for x in lines {
        let number = |k: usize| x[k].parse::<f64>().unwrap_or_else(|_| panic!("{path}: {}", x[k]));
        let s = number(session) as u64;
        match by.last_mut() {
            Some(last) if last.0 == s => last.1.push((number(won), number(booked))),
            _ => by.push((s, vec![(number(won), number(booked))])),
        }
    }
    by.sort_by_key(|x| x.0);
    assert!(by.windows(2).all(|x| x[0].0 < x[1].0), "{path}: a session in two places");
    by.into_iter().map(|x| x.1).collect()
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let need = |key: &str| *args.get(key).unwrap_or_else(|| panic!("--{key}"));
    let number = |key: &str, usual: f64| args.get(key).map_or(usual, |x| x.parse().unwrap_or_else(|_| panic!("--{key}: a number")));
    let folder = need("payers");
    let payers = PAYERS.iter().map(|x| sessions(&format!("{folder}/{x}.csv"))).collect();
    let account = Account::new(payers, number("credit", 7.5), number("step", 0.025));
    let strikes = |text: &str| text.split(',').map(strike).collect::<Vec<_>>();
    let opens = strikes(need("open"));
    let seconds: Vec<Strike> = args.get("second").map_or(Vec::new(), |x| worst(&strikes(x)));
    let show = |whole: f64, small: Option<f64>| -> Value {
        assert!(small.is_none() || !seconds.is_empty(), "--second: who strikes at the second file?");
        let none = [Strike::default()];
        let theirs = if small.is_some() { &seconds[..] } else { &none[..] };
        let by: Vec<Vec<Bound>> = opens.iter().map(|&o| theirs.iter().map(|&s| account.bound(whole, small, o, s)).collect()).collect();
        fn top<'a>(some: impl Iterator<Item = &'a Bound>, f: fn(&Bound) -> f64) -> f64 {
            some.map(f).fold(f64::NEG_INFINITY, f64::max)
        }
        let each: Vec<Value> = by.iter().map(|x| json!({"middle": top(x.iter(), |x| x.middle), "bound": top(x.iter(), |x| x.bound)})).collect();
        let all = || by.iter().flatten();
        json!({"P": whole, "c": small, "bound": top(all(), |x| x.bound), "middle": top(all(), |x| x.middle), "worst fixed plan": top(all(), |x| x.fixed), "by": each})
    };
    let from = number("from", 1.0) as u32;
    let lowest = |held: &[(Strike, Bar)]| account.lowest(from, held, &seconds).map(|(p, c)| show(p, c));
    let said = match (args.get("at"), args.get("bar"), args.get("bars")) {
        (Some(pairs), None, None) => {
            let one = |x: &str| x.parse::<f64>().unwrap_or_else(|_| panic!("--at P:c, or P alone"));
            json!({"at": pairs.split(',').map(|x| x.split_once(':').map_or_else(|| show(one(x), None), |(p, c)| show(one(p), Some(one(c))))).collect::<Vec<_>>()})
        }
        (None, Some(_), None) => {
            let bound = number("bar", 0.0);
            let held: Vec<(Strike, Bar)> = worst(&opens).into_iter().map(|x| (x, Bar { middle: f64::INFINITY, bound })).collect();
            json!({"bar": bound, "lowest": lowest(&held)})
        }
        (None, None, Some(bars)) => {
            let one = |x: &str| x.parse::<f64>().unwrap_or_else(|_| panic!("--bars M:X, one for each attacker of --open"));
            let bars: Vec<Bar> = bars.split(',').map(|x| x.split_once(':').expect("--bars M:X")).map(|(m, x)| Bar { middle: one(m), bound: one(x) }).collect();
            assert_eq!(bars.len(), opens.len(), "--bars: one for each attacker of --open");
            json!({"lowest": lowest(&opens.iter().copied().zip(bars).collect::<Vec<_>>())})
        }
        _ => panic!("either --at, --bar or --bars"),
    };
    println!("{said}");
}

//! The council's prices on paper, for a machine without numpy: what somebody wins who knows everything and plans a whole session around the accounts, and the lowest
//! prices that keep it under a bar (`docs/research/runs/council/next_version/council_3/README.md`, "How the prices are made"; the sums are in `sums.rs`).
//!
//! ```text
//! account --payers FOLDER --credit 7.5 --open S:E[:B:D][,...] [--second T:E[:B:D],...] (--at P[:c],... | --bar X [--from 1]) [--step 0.025]
//! ```
//!
//! `FOLDER`: rows of `planner` with `--books 0`, `trap6.csv`, `books_trap6_0.5.csv` and `books_trap6_1.csv`, the same sessions in each. `--open`: what a strike wins a hand at five open
//! councils more than at five plain files, big blinds, with its error; `B:D` is what the strike itself books more, with its error. `--second`: the same for the second file
//! alone. Any number of attackers in both; the worst two together count. Prices are blinds a hand for each of five councils. With `--at` the bounds at those prices, with
//! `--bar` the lowest pair whose upper 95% bound isn't above X bb/100: first the lowest P in whole cents for which any c up to P holds, then the lowest c in whole cents.
//! One line of JSON on the way out.

use std::collections::HashMap;

use serde_json::{json, Value};

mod sums;
use sums::{worst, Account, Bound, Strike};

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
    let strikes = |text: &str| worst(&text.split(',').map(strike).collect::<Vec<_>>());
    let opens = strikes(need("open"));
    let seconds: Vec<Strike> = args.get("second").map_or(Vec::new(), |x| strikes(x));
    let show = |whole: f64, small: Option<f64>| -> Value {
        assert!(small.is_none() || !seconds.is_empty(), "--second: who strikes at the second file?");
        let none = [Strike::default()];
        let every: Vec<Bound> = opens.iter().flat_map(|&o| if small.is_some() { &seconds[..] } else { &none[..] }.iter().map(move |&s| (o, s))).map(|(o, s)| account.bound(whole, small, o, s)).collect();
        let top = |f: fn(&Bound) -> f64| every.iter().map(f).fold(f64::NEG_INFINITY, f64::max);
        json!({"P": whole, "c": small, "bound": top(|x| x.bound), "middle": top(|x| x.middle), "worst fixed plan": top(|x| x.fixed)})
    };
    let said = match (args.get("at"), args.get("bar")) {
        (Some(pairs), None) => {
            let one = |x: &str| x.parse::<f64>().unwrap_or_else(|_| panic!("--at P:c, or P alone"));
            json!({"at": pairs.split(',').map(|x| x.split_once(':').map_or_else(|| show(one(x), None), |(p, c)| show(one(p), Some(one(c))))).collect::<Vec<_>>()})
        }
        (None, Some(_)) => {
            let bar = number("bar", 0.0);
            json!({"bar": bar, "lowest": account.lowest(number("from", 1.0) as u32, &opens, &seconds, bar).map(|(p, c)| show(p, c))})
        }
        _ => panic!("either --at or --bar"),
    };
    println!("{said}");
}

//! The council's prices on paper (`examples/account`) give the figures of the lab's own program, `docs/research/runs/council/planner/read.py modes`, on the same rows.
//!
//! `tests/account/*.csv` are made-up payers: 8 sessions of 60 hands. The figures below were worked out by read.py (commit 5b880da14), once with its account in steps of 0.05
//! blinds, once with steps of 0.025.

#[allow(dead_code)]
#[path = "../examples/account/sums.rs"]
mod sums;
use sums::{worst, Account, Bar, Strike};

fn payers() -> Vec<Vec<Vec<(f64, f64)>>> {
    let read = |name: &str| {
        let text = std::fs::read_to_string(format!("{}/tests/account/{name}.csv", env!("CARGO_MANIFEST_DIR"))).expect("the payers' rows");
        let mut by = vec![Vec::new(); 8];
        for line in text.lines().skip(1) {
            let x: Vec<f64> = line.split(',').map(|x| x.parse().expect("a number")).collect();
            by[x[0] as usize - 3].push((x[2], x[3]));
        }
        by
    };
    ["trap6", "books_trap6_0.5", "books_trap6_1"].map(read).into_iter().collect()
}

fn strike(wins: f64, error: f64, books: f64, doubt: f64) -> Strike {
    Strike { wins, error, books, doubt }
}

#[test]
fn the_bounds_are_the_labs() {
    let none = strike(0.0, 0.0, 0.0, 0.0);
    let (open, second) = (strike(0.3, 0.05, 0.0, 0.0), strike(0.137, 0.02, 0.0, 0.0));
    let (dear, loose) = (strike(0.62, 0.08, 0.02, 0.01), strike(0.2, 0.03, 0.05, 0.02));
    for (step, credit, p, c, open, second, middle, bound) in [
        (0.05, 7.5, 0.06, None, open, none, 23.247356, 32.432567),
        (0.05, 7.5, 0.12, None, open, none, 11.532535, 16.38262),
        (0.05, 7.5, 0.12, Some(0.04), open, second, 13.575746, 17.4254),
        (0.025, 5.0, 0.13, Some(0.015), dear, loose, 31.038197, 39.685832),
        (0.025, 5.0, 0.2, Some(0.035), dear, loose, 21.883057, 27.864053),
        (0.025, 5.0, 0.1, Some(0.095), dear, loose, 32.922952, 43.969036),
    ] {
        let x = Account::new(payers(), credit, step).bound(p, c, open, second);
        assert!((x.middle - middle).abs() < 2e-6 && (x.bound - bound).abs() < 2e-6, "P {p}, c {c:?}: {x:?}, not {middle} and {bound}");
    }
}

#[test]
fn full_freedom_is_the_exact_sum() {
    // Everything in half blinds, so that a plain recursion can follow every hand.
    let booked = [[-0.5, 0.0, 0.5, 2.0], [0.5, 1.0, 0.0, 0.0], [1.5, 0.5, 0.0, -1.0]];
    let gave = [0.0, 0.1, 0.25];
    let rows = |k: usize| (0..2).map(|_| booked[k].iter().map(|b| (-gave[k], *b)).collect::<Vec<_>>()).collect::<Vec<_>>();
    let account = Account::new((0..3).map(rows).collect(), 1.5, 0.5);
    fn worth(account: f64, left: usize, booked: &[[f64; 4]; 3], gave: &[f64; 3]) -> f64 {
        if left == 0 {
            return 0.0;
        }
        let mut best = f64::NEG_INFINITY;
        for k in 0..3 {
            for (price, wins, books) in [(1.0, 0.6, 0.5), (0.5, 0.2, 0.0), (0.0, 0.0, 0.0)] {
                if account >= price {
                    let then = booked[k].iter().map(|b| worth((account - price + books + b).max(0.0), left - 1, booked, gave)).sum::<f64>() / 4.0;
                    best = best.max(wins - gave[k] + then);
                }
            }
        }
        best
    }
    let got = account.free((1.0, 0.5), strike(0.6, 0.0, 0.5, 0.0), strike(0.2, 0.0, 0.0, 0.0), [0.0; 4]);
    let exact = 100.0 * worth(1.5, 4, &booked, &gave) / 4.0;
    assert!((got - exact).abs() < 1e-9, "{got} and {exact}");
}

#[test]
fn the_lowest_pair_holds_and_the_next_lower_ones_dont() {
    let account = Account::new(payers(), 7.5, 0.025);
    let held = |x: Strike, bound: f64| (x, Bar { middle: f64::INFINITY, bound });
    let open = strike(0.3, 0.05, 0.0, 0.0);
    let seconds = [strike(0.137, 0.02, 0.0, 0.0), strike(0.1, 0.02, 0.0, 0.0)];
    let opens = [held(open, 25.0)];
    let (p, c) = account.lowest(1, &opens, &seconds).expect("a pair");
    let c = c.expect("a price of the second file");
    // First the lowest P for which any c up to P holds (P itself is the dearest of them), then the lowest c.
    assert!(p > 0.06 && c < p && !account.holds(p - 0.01, Some(p - 0.01), &opens, &seconds), "P {p} c {c}");
    assert!(account.holds(p, Some(c), &opens, &seconds) && !account.holds(p, Some(c - 0.01), &opens, &seconds), "P {p} c {c}");
    // By hand, one cent after the other, it is the same pair.
    let cents = |n: u32| f64::from(n) / 100.0;
    let slow = (1..=50).find(|&x| account.holds(cents(x), Some(cents(x.min(15))), &opens, &seconds)).map(cents);
    assert_eq!(slow, Some(p));
    // The worst attacker sets the pair, in both places, and a bar that nobody can reach gives none.
    assert_eq!(account.lowest(1, &opens, &seconds[..1]), Some((p, Some(c))));
    assert_eq!(account.lowest(1, &[opens[0], held(strike(0.2, 0.05, 0.0, 0.0), 25.0)], &seconds), Some((p, Some(c))));
    assert!(account.lowest(1, &[opens[0], held(strike(0.4, 0.05, 0.0, 0.0), 25.0)], &seconds).expect("a pair").0 > p);
    assert_eq!(account.lowest(48, &[held(open, -100.0)], &seconds), None);
    // Without a second file only P is looked for.
    let alone = account.lowest(1, &opens, &[]).expect("a price");
    assert!(alone.1.is_none() && alone.0 <= p && account.holds(alone.0, None, &opens, &[strike(0.0, 0.0, 0.0, 0.0)]));
}

#[test]
fn safe_in_the_middle_too_and_each_attacker_by_its_own_bar() {
    // Few strikes make a yardstick look worse than it is: its upper bound is high only because its error is wide. By the bounds alone a form that truly gives more away would pass.
    let account = Account::new(payers(), 7.5, 0.025);
    let (yardstick, form) = (strike(0.2, 0.15, 0.0, 0.0), strike(0.4, 0.02, 0.0, 0.0));
    let none = strike(0.0, 0.0, 0.0, 0.0);
    let its = account.bound(0.06, None, yardstick, none);
    let at = |middle: f64| account.lowest(1, &[(form, Bar { middle, bound: its.bound })], &[]).expect("a price").0;
    assert!(at(f64::INFINITY) < at(its.middle), "{} and {}", at(f64::INFINITY), at(its.middle));
    assert!(account.bound(at(its.middle), None, form, none).middle <= its.middle && account.bound(at(its.middle) - 0.01, None, form, none).middle > its.middle);
    // One whose strikes are hardly known has a wide bound on both sides. Held to its own bar it doesn't make the others' prices dear.
    let (sure, wide) = ((strike(0.2, 0.02, 0.0, 0.0), Bar { middle: 20.0, bound: 25.0 }), strike(0.2, 0.3, 0.0, 0.0));
    let price = |bound: f64| account.lowest(1, &[sure, (wide, Bar { middle: 20.0, bound })], &[]).expect("a price").0;
    assert!(price(60.0) < price(25.0) && price(1000.0) == account.lowest(1, &[sure, (strike(0.2, 0.0, 0.0, 0.0), sure.1)], &[]).expect("a price").0);
}

#[test]
fn whoever_is_beaten_in_everything_is_left_out() {
    let (best, less, other) = (strike(0.3, 0.05, 0.02, 0.01), strike(0.3, 0.04, 0.02, 0.01), strike(0.1, 0.02, 0.05, 0.01));
    let left = worst(&[less, best, other, best]);
    assert_eq!(left.iter().map(|x| (x.wins, x.error, x.books)).collect::<Vec<_>>(), [(0.3, 0.05, 0.02), (0.1, 0.02, 0.05)]);
}

#[test]
#[should_panic(expected = "whole number of steps")]
fn a_price_between_two_steps_is_refused() {
    // 0.015 for each of five is 0.075, one and a half steps of 0.05. Rounded without a word it would be charged like 0.01.
    Account::new(payers(), 7.5, 0.05).bound(0.12, Some(0.015), strike(0.3, 0.05, 0.0, 0.0), strike(0.137, 0.02, 0.0, 0.0));
}

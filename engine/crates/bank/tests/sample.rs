//! The menu error's sample and its shards (`bank::sample`, `bank menu --shard`): the shards'
//! outputs, merged by a run without a shard, are the unsharded run's, with failures among the
//! spots and with strata short of candidates; first with a stand-in solve, then through the
//! `bank` command on solved river spots, figures compared to the bit.

use std::collections::{BTreeMap, BTreeSet, HashSet};
use std::path::{Path, PathBuf};
use std::process::Command;

use bank::menu::MenuError;
use bank::sample::{sample_order, stratum, walk, Shard};
use bank::spot::{hand_name, SeatRange, Source, Table};
use bank::{Class, Spot};
use lbr::{card_mask, combo_cards, NUM_COMBOS};
use nlhe::{parse_card, Card, Rng};

fn spot(id: &str, board: &str, players: usize) -> Spot {
    Spot {
        id: id.into(),
        class: Class::OnTree,
        note: String::new(),
        source: Source {
            agent: "test".into(),
            seats: vec![],
            seed: 0,
            hand: 0,
        },
        table: Table {
            stacks: vec![10_000; 6],
            small_blind: 50,
            big_blind: 100,
            ante: 0,
            button: 0,
        },
        actions: vec![],
        board: board.into(),
        hero: 0,
        ranges: (0..players)
            .map(|seat| SeatRange {
                seat,
                weights: vec![],
            })
            .collect(),
        recorded: None,
        reference: None,
        menu: Some(vec![]),
    }
}

/// 40 spots in each of three strata, and spots no sample takes (off the tree, or without
/// their menu).
fn candidates() -> Vec<Spot> {
    let mut out = Vec::new();
    for i in 0..40 {
        out.push(spot(&format!("t2-{i}"), "Kh 8d 5c Qs", 2));
        out.push(spot(&format!("r2-{i}"), "Kh 8d 5c Qs 2h", 2));
        out.push(spot(&format!("r3-{i}"), "Kh 8d 5c Qs 2h", 3));
    }
    for i in 0..10 {
        let mut s = spot(&format!("off-{i}"), "Kh 8d 5c Qs 2h", 2);
        s.class = Class::OffTree;
        out.push(s);
        let mut s = spot(&format!("nomenu-{i}"), "Kh 8d 5c Qs 2h", 2);
        s.menu = None;
        out.push(s);
    }
    out
}

/// A stand-in solve: fails on the ids in `fails`, records every id it is asked.
struct Solver {
    fails: HashSet<String>,
    asked: Vec<String>,
}

impl Solver {
    fn new(fails: &HashSet<String>) -> Solver {
        Solver {
            fails: fails.clone(),
            asked: Vec::new(),
        }
    }

    fn run(
        &mut self,
        cands: &[Spot],
        per: &BTreeMap<String, usize>,
        seed: u64,
        shard: Option<Shard>,
        done: &HashSet<String>,
    ) -> (BTreeSet<String>, BTreeMap<String, bank::sample::Count>) {
        let mut solved = BTreeSet::new();
        let counts = walk(cands, per, seed, shard, done, |s| {
            self.asked.push(s.id.clone());
            if self.fails.contains(&s.id) {
                false
            } else {
                solved.insert(s.id.clone());
                true
            }
        });
        (solved, counts)
    }
}

fn per(items: &[(&str, usize)]) -> BTreeMap<String, usize> {
    items.iter().map(|&(k, v)| (k.to_string(), v)).collect()
}

#[test]
fn merged_shards_are_the_unsharded_sample() {
    let cands = candidates();
    // t2 and r2 with places to spare after the failures, r3 asking more than there are.
    let per = per(&[("t2", 10), ("r2", 25), ("r3", 50)]);
    let seed = 1_302_686;
    let order: Vec<&Spot> = sample_order(&cands, seed);
    assert_eq!(order.len(), 120, "off-tree and menu-less spots left out");
    // Failures: one in four of the first places of each stratum, and one past them.
    let mut fails = HashSet::new();
    let mut place: BTreeMap<String, usize> = BTreeMap::new();
    for s in &order {
        let p = place.entry(stratum(s)).or_default();
        if *p % 4 == 1 || *p == 11 {
            fails.insert(s.id.clone());
        }
        *p += 1;
    }
    for no_failures in [false, true] {
        let fails = if no_failures {
            HashSet::new()
        } else {
            fails.clone()
        };
        let mut whole = Solver::new(&fails);
        let (want, counts) = whole.run(&cands, &per, seed, None, &HashSet::new());
        assert_eq!(counts["t2"].have, 10);
        assert_eq!(counts["r2"].have, 25);
        // Places 1, 5, 9, ..., 37 and 11 fail: 29 of the 40 solve.
        assert_eq!(counts["r3"].have, if no_failures { 40 } else { 29 });
        for n in [1, 2, 3, 7, 13, 60] {
            let mut merged: BTreeSet<String> = BTreeSet::new();
            let mut wanted = BTreeMap::<String, usize>::new();
            for k in 0..n {
                let shard = Shard { index: k, count: n };
                let mut part = Solver::new(&fails);
                let (got, counts) = part.run(&cands, &per, seed, Some(shard), &HashSet::new());
                for (key, c) in &counts {
                    *wanted.entry(key.clone()).or_default() += c.want;
                }
                assert!(
                    merged.is_disjoint(&got),
                    "{k}/{n}: a spot two shards solved"
                );
                assert!(
                    got.is_subset(&want),
                    "{k}/{n}: a spot the sample doesn't take"
                );
                // A shard started again on its own output solves nothing more.
                let mut again = Solver::new(&fails);
                let (more, _) = again.run(
                    &cands,
                    &per,
                    seed,
                    Some(shard),
                    &got.iter().cloned().collect(),
                );
                let failed: Vec<&String> =
                    again.asked.iter().filter(|i| fails.contains(*i)).collect();
                assert!(more.is_empty() && again.asked.len() == failed.len());
                merged.extend(got);
            }
            assert_eq!(wanted, per, "the shards' shares add up to the sample");
            // The merge run: the unsharded walk over the shards' output.
            let mut merge = Solver::new(&fails);
            let done: HashSet<String> = merged.iter().cloned().collect();
            let (filled, counts) = merge.run(&cands, &per, seed, None, &done);
            merged.extend(filled.iter().cloned());
            assert_eq!(merged, want, "{n} shards merged");
            assert_eq!(counts.values().map(|c| c.have).sum::<usize>(), want.len());
            if no_failures {
                assert!(filled.is_empty(), "nothing to fill without a failure");
                assert!(merge.asked.is_empty());
            } else {
                // It solves the places after the shards', one for each failure there (and
                // asks the failed spots again).
                assert!(!filled.is_empty());
                assert!(merge.asked.iter().all(|i| !done.contains(i)));
            }
        }
    }
}

#[test]
fn a_shard_takes_its_places() {
    let s = Shard::parse("2/5").unwrap();
    assert_eq!(s, Shard { index: 2, count: 5 });
    let taken: Vec<usize> = (0..20).filter(|&i| s.takes(i, 13)).collect();
    assert_eq!(taken, vec![2, 7, 12]);
    assert_eq!(s.share(13), 3);
    assert_eq!(s.share(2), 0);
    assert_eq!(s.share(3), 1);
    for want in 0..30 {
        assert_eq!(
            (0..7)
                .map(|k| Shard { index: k, count: 7 }.share(want))
                .sum::<usize>(),
            want
        );
    }
    for bad in ["5/5", "a/2", "1", "0/0", "-1/3", ""] {
        assert!(Shard::parse(bad).is_err(), "{bad:?}");
    }
}

// Through the command, on solved river spots.

fn board(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap())
        .collect()
}

/// About `n` hands the board leaves, weights 0.05 to 1.05 (seeded).
fn random_range(seed: u64, n: usize, dead: u64) -> Vec<(String, f64)> {
    let mut rng = Rng::new(seed);
    let mut w = vec![0.0; NUM_COMBOS];
    let mut placed = 0;
    while placed < n {
        let c = rng.below(NUM_COMBOS as u64) as usize;
        let [a, b] = combo_cards(c);
        if w[c] == 0.0 && dead & ((1 << a) | (1 << b)) == 0 {
            w[c] = 0.05 + (rng.below(1001) as f64) / 1000.0;
            placed += 1;
        }
    }
    let top = w.iter().copied().fold(0.0, f64::max);
    (0..NUM_COMBOS)
        .filter(|&c| w[c] > 0.0)
        .map(|c| (hand_name(c), w[c] / top))
        .collect()
}

/// Seat 0 faces a bet of 300 into 550 on the river, against seat 2.
fn river_spot(i: u64) -> Spot {
    let b = "Kh 8d 5c Qs 2h";
    let dead = card_mask(&board(b));
    let mut s = spot(&format!("{i}-river"), b, 2);
    s.actions = "f f f r250 f c x x x x r300"
        .split_whitespace()
        .map(String::from)
        .collect();
    s.ranges = vec![
        SeatRange {
            seat: 0,
            weights: random_range(100 + 2 * i, 30, dead),
        },
        SeatRange {
            seat: 2,
            weights: random_range(101 + 2 * i, 30, dead),
        },
    ];
    s.menu = Some(["f", "c", "r990"].map(String::from).to_vec());
    s
}

/// A spot whose solve fails: seat 2 holds only hands with a card of the board.
fn failing_spot() -> Spot {
    let mut s = river_spot(99);
    s.id = "fails".into();
    let dead = card_mask(&board("Kh 8d 5c Qs 2h"));
    s.ranges[1].weights = (0..NUM_COMBOS)
        .filter(|&c| {
            let [a, b] = combo_cards(c);
            dead & ((1 << a) | (1 << b)) != 0
        })
        .take(20)
        .map(|c| (hand_name(c), 1.0))
        .collect();
    s
}

fn write_lines<T: serde::Serialize>(path: &Path, items: &[T]) {
    let text: String = items
        .iter()
        .map(|x| serde_json::to_string(x).unwrap() + "\n")
        .collect();
    std::fs::write(path, text).unwrap();
}

fn bank(args: &[&str]) {
    let out = Command::new(env!("CARGO_BIN_EXE_bank"))
        .args(args)
        .output()
        .expect("bank runs");
    assert!(
        out.status.success(),
        "bank {args:?}: {}",
        String::from_utf8_lossy(&out.stderr)
    );
}

/// The results of a run by id, the solve's seconds left out (the only figure that differs).
fn results(path: &Path) -> BTreeMap<String, MenuError> {
    std::fs::read_to_string(path)
        .unwrap()
        .lines()
        .map(|l| {
            let mut m: MenuError = serde_json::from_str(l).unwrap();
            m.seconds = 0.0;
            (m.id.clone(), m)
        })
        .collect()
}

fn solved(path: &Path) -> BTreeMap<String, String> {
    std::fs::read_to_string(path)
        .unwrap()
        .lines()
        .map(|l| {
            let mut s: Spot = serde_json::from_str(l).unwrap();
            s.reference.as_mut().unwrap().seconds = 0.0;
            (s.id.clone(), serde_json::to_string(&s).unwrap())
        })
        .collect()
}

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("bank-sample-{name}-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    dir
}

#[test]
fn the_command_merges_shards_to_the_unsharded_run() {
    let mut cands: Vec<Spot> = (0..8).map(river_spot).collect();
    // The failing spot named so that the sample's order puts it among the first five
    // places, not first. (Names differ at their start: the order's key keeps names that
    // differ only in their last character next to each other, `bank::sample`.)
    let seed = 1_302_686u64;
    let mut failing = failing_spot();
    failing.id = (0..500)
        .map(|j| format!("{j}-fails"))
        .find(|id| {
            let mut all = cands.clone();
            let mut f = failing_spot();
            f.id = id.clone();
            all.push(f);
            let p = sample_order(&all, seed)
                .iter()
                .position(|x| &x.id == id)
                .unwrap();
            (1..5).contains(&p)
        })
        .expect("a name");
    let failing_id = failing.id.clone();
    cands.push(failing);
    let seed = seed.to_string();
    let dir = scratch("cli");
    let c = dir.join("candidates.jsonl");
    write_lines(&c, &cands);
    let c = c.to_str().unwrap();
    let path = |n: &str| dir.join(n);
    let p = |n: &str| path(n).to_str().unwrap().to_string();
    let common = |out: &str, solved: &str| -> Vec<String> {
        [
            "menu",
            "--candidates",
            c,
            "--per",
            "r2=5",
            "--seed",
            &seed,
            "--threads",
            "1",
            "--out",
            out,
            "--solved",
            solved,
        ]
        .iter()
        .map(|s| s.to_string())
        .collect()
    };
    let run = |args: Vec<String>| bank(&args.iter().map(|s| s.as_str()).collect::<Vec<_>>());

    // Unsharded.
    run(common(&p("whole.jsonl"), &p("whole-solved.jsonl")));
    let whole = results(&path("whole.jsonl"));
    assert_eq!(whole.len(), 5);
    assert!(!whole.contains_key(&failing_id));

    // The list: the first five places, the failing spot among them, nothing solved.
    let list = p("list.jsonl");
    bank(&[
        "menu",
        "--candidates",
        c,
        "--per",
        "r2=5",
        "--seed",
        &seed,
        "--list",
        &list,
    ]);
    let listed: Vec<serde_json::Value> = std::fs::read_to_string(&list)
        .unwrap()
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    assert_eq!(listed.len(), 5);
    for (k, x) in listed.iter().enumerate() {
        assert_eq!(
            (x["stratum"].as_str(), x["place"].as_u64()),
            (Some("r2"), Some(k as u64))
        );
        if x["id"] != failing_id.as_str() {
            assert_eq!(x["hands"], serde_json::json!([30, 30]));
        }
        let id = x["id"].as_str().unwrap();
        assert!(id == failing_id || whole.contains_key(id), "{id}");
    }
    assert!(listed.iter().any(|x| x["id"] == failing_id.as_str()));
    let refused = Command::new(env!("CARGO_BIN_EXE_bank"))
        .args([
            "menu",
            "--candidates",
            c,
            "--per",
            "r2=5",
            "--shard",
            "0/2",
            "--list",
            &list,
        ])
        .output()
        .unwrap();
    assert!(!refused.status.success(), "--list with --shard is refused");

    // Three shards, then their outputs in one file and the run without a shard on it.
    let mut out = String::new();
    let mut sol = String::new();
    for k in 0..3 {
        let mut args = common(
            &p(&format!("s{k}.jsonl")),
            &p(&format!("s{k}-solved.jsonl")),
        );
        args.extend(["--shard".to_string(), format!("{k}/3")]);
        run(args);
        out += &std::fs::read_to_string(path(&format!("s{k}.jsonl"))).unwrap();
        sol += &std::fs::read_to_string(path(&format!("s{k}-solved.jsonl"))).unwrap();
    }
    assert_eq!(
        out.lines().count(),
        4,
        "the failed place isn't replaced in a shard"
    );
    std::fs::write(path("merged.jsonl"), &out).unwrap();
    std::fs::write(path("merged-solved.jsonl"), &sol).unwrap();
    run(common(&p("merged.jsonl"), &p("merged-solved.jsonl")));
    let merged = results(&path("merged.jsonl"));
    assert_eq!(
        std::fs::read_to_string(path("merged.jsonl"))
            .unwrap()
            .lines()
            .count(),
        5,
        "the merge run solves one spot, in the failed one's place"
    );
    assert_eq!(merged, whole, "the figures, to the bit");
    assert_eq!(
        solved(&path("merged-solved.jsonl")),
        solved(&path("whole-solved.jsonl")),
        "the solved spots, references and all"
    );
    let _ = std::fs::remove_dir_all(&dir);
}

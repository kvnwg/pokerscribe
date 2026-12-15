//! The representative's error (part 6 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`,
//! "Measurement for Kevin"): on a table blueprint with shared storage, a group's leaf table
//! is solved at one member (its median stack-to-pot ratio, [`Representative::MedianSpr`]) and
//! read at every member. This example makes the reference and measures the difference.
//!
//! - `build`: the tables at every member ([`TableLeaves::every_member`]), one per two-seat
//!   start, keyed by decision point and solved there. Built as `search leaf` builds (the same
//!   deals for the same seed), so a group's table from `search leaf` is, bit for bit, the
//!   table at its representative here.
//! - `report`: checks a representative file (`search leaf`) against the every-member file
//!   (`build`) of the same blueprint, deals and seed: the plan, the header, and every group's
//!   table equal to its representative's table at every member, bit for bit. Then, by start
//!   (turn or flop) and by stack-to-pot band (the 13 bands of `spr13`, a member's own band at
//!   its start: the number of edges `h` with `2 * behind > h * pot`, `behind` the smaller
//!   stack behind of the two seats), the mean and the largest difference between a member's
//!   own table and its representative's, over every cell and lane, in shares of the pot and
//!   in big blinds at the member's pot. A JSON report with `--json FILE`. With `--noise FILE`
//!   (another `build` on another seed), the same figures for each member's table against
//!   itself built on that seed: the tables' own Monte Carlo noise, for scale.
//! - `report --expand OUT`: also writes the representative tables keyed by decision point:
//!   every member holds its group's table. Today's search reads tables by decision point
//!   (part 7 reads by group), so the paired match plays the representative's values through
//!   this file. Its header records [`Representative::EveryMember`] (keyed by decision point)
//!   with `representatives` each member's representative, where a build at every member has
//!   the members themselves: that is how the expansion is told from a build. It is read back
//!   and checked against the representative file, every member, bit for bit.
//!
//! ```text
//! cargo run --release -p search --example leaf_rep -- build --strategy FILE [--tables DIR]
//!     [--start turn|flop] [--deals 20000] [--seed S] [--lanes 7|16] [--threads N] --out FILE
//! cargo run --release -p search --example leaf_rep -- report --strategy FILE [--tables DIR]
//!     [--start turn|flop] --rep FILE --every FILE [--noise FILE] [--expand FILE] [--json FILE]
//! ```

use std::collections::{BTreeMap, HashMap};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use blueprint::{Buckets, TableBlueprint};
use search::leaf::{
    build, file_hash, write_f32s, write_header, BuildConfig, LeafGame, LeafTables, LeafValues,
    Start,
};
use search::table_leaf::{PotLeaf, TableLeaves};
use search::{check_groups, LeafGroups, Load, Representative};
use serde_json::json;

/// spr13's band edges, twice the ratio ([`abstract_game::share::ShareSpec::SPR13_HALVES`]).
const SPR13: [u32; 12] = abstract_game::share::ShareSpec::SPR13_HALVES;

fn fail(m: impl std::fmt::Display) -> ! {
    eprintln!("leaf_rep: {m}");
    std::process::exit(1)
}

fn options(args: &[String]) -> HashMap<String, String> {
    let mut opts = HashMap::new();
    let mut it = args.iter();
    while let Some(k) = it.next() {
        let Some(k) = k.strip_prefix("--") else {
            fail(format!("{k}: options are --KEY VALUE"))
        };
        let v = it
            .next()
            .unwrap_or_else(|| fail(format!("--{k} needs a value")));
        opts.insert(k.to_string(), v.clone());
    }
    opts
}

fn need<'a>(opts: &'a HashMap<String, String>, k: &str) -> &'a str {
    opts.get(k)
        .map(String::as_str)
        .unwrap_or_else(|| fail(format!("--{k} is needed")))
}

fn get<T: std::str::FromStr>(opts: &HashMap<String, String>, k: &str, d: T) -> T {
    match opts.get(k) {
        None => d,
        Some(v) => v
            .parse()
            .unwrap_or_else(|_| fail(format!("--{k} {v}: not a valid value"))),
    }
}

fn start_of(opts: &HashMap<String, String>) -> Start {
    match opts.get("start").map(String::as_str) {
        None | Some("turn") => Start::Turn,
        Some("flop") => Start::Flop,
        Some(s) => fail(format!("--start {s}: turn or flop")),
    }
}

fn open_blueprint(opts: &HashMap<String, String>) -> (PathBuf, TableBlueprint<Arc<Buckets>>) {
    let strategy = PathBuf::from(need(opts, "strategy"));
    let tables = opts.get("tables").map(PathBuf::from);
    let bp = TableBlueprint::open(&strategy, tables.as_deref(), Load::Map)
        .unwrap_or_else(|e| fail(format!("{}: {e}", strategy.display())));
    match bp.game().group_map() {
        Some(m) if !m.is_identity() => {}
        _ => fail(format!(
            "{}: not a blueprint with shared storage",
            strategy.display()
        )),
    }
    (strategy, bp)
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let Some((command, rest)) = args.split_first() else {
        fail("build or report")
    };
    let opts = options(rest);
    match command.as_str() {
        "build" => build_every(&opts),
        "report" => report(&opts),
        c => fail(format!("{c}: build or report")),
    }
}

/// The tables at every member.
fn build_every(opts: &HashMap<String, String>) {
    // Before anything else: opening the blueprint starts the global thread pool.
    if let Some(t) = opts.get("threads") {
        let t: usize = t
            .parse()
            .unwrap_or_else(|_| fail(format!("--threads {t}: a number")));
        rayon::ThreadPoolBuilder::new()
            .num_threads(t)
            .build_global()
            .unwrap_or_else(|e| fail(e));
    }
    let (strategy, bp) = open_blueprint(opts);
    let start = start_of(opts);
    let out = PathBuf::from(need(opts, "out"));
    let config = BuildConfig {
        deals: get(opts, "deals", 20_000),
        seed: get(opts, "seed", 7),
        lanes: get(opts, "lanes", search::leaf::MODICUM_LANES),
        start,
        ..Default::default()
    };
    let leaves = TableLeaves::new(&bp, start).every_member();
    eprintln!(
        "{} starts of two seats, {} groups",
        leaves.leaves().len(),
        leaves.groups().map_or(0, |g| g.len())
    );
    let t0 = Instant::now();
    let built = build(&leaves, &strategy, &config, |_| {})
        .unwrap_or_else(|e| fail(format!("the build: {e}")));
    built
        .save(&out)
        .unwrap_or_else(|e| fail(format!("{}: {e}", out.display())));
    eprintln!(
        "wrote {} ({} tables, {:.0} s)",
        out.display(),
        built.header.nodes.len(),
        t0.elapsed().as_secs_f64()
    );
    println!("{}", serde_json::to_string(&built.header).unwrap());
}

/// A node's values in the file's order: its shares, then its rake's shares (when raked), each
/// lane by lane, `[bb][sb]` within a lane.
fn values(t: &LeafTables, node: u32) -> Vec<f32> {
    let b = t.header.buckets;
    let lanes = t.header.lanes;
    let shares = t
        .node(node)
        .unwrap_or_else(|| fail(format!("no table at {node}")));
    let mut out = Vec::with_capacity(2 * lanes * b * b);
    for table in std::iter::once(shares).chain(t.node_rake(node)) {
        for lane in 0..lanes {
            out.extend((0..b * b).map(|cell| table.get(cell / b, cell % b, lane)));
        }
    }
    out
}

fn same_bits(a: &[f32], b: &[f32]) -> bool {
    a.len() == b.len() && a.iter().zip(b).all(|(x, y)| x.to_bits() == y.to_bits())
}

/// A member's band: the number of spr13 edges its stack-to-pot ratio is above (integer
/// arithmetic, as `ShareSpec::band`).
fn band(l: &PotLeaf) -> usize {
    let behind = l.behind.round() as u64;
    let pot = l.pot.round() as u64;
    SPR13
        .iter()
        .filter(|&&h| 2 * behind > h as u64 * pot)
        .count()
}

/// The bands' names: `< 0.5`, `0.5 to 1`, ..., `> 32` (behind over pot).
fn band_name(b: usize) -> String {
    let edge = |i: usize| {
        let h = SPR13[i];
        if h % 2 == 0 {
            format!("{}", h / 2)
        } else {
            format!("{}", h as f64 / 2.0)
        }
    };
    if b == 0 {
        format!("<= {}", edge(0))
    } else if b == SPR13.len() {
        format!("> {}", edge(b - 1))
    } else {
        format!("{} to {}", edge(b - 1), edge(b))
    }
}

#[derive(Default, Clone)]
struct Tally {
    groups: usize,
    members: usize,
    /// Members compared: other than their group's representative (or, for the noise, every
    /// member).
    others: usize,
    /// Over every cell and lane of the members compared: the sum and the largest difference,
    /// in pot shares and in big blinds at the member's pot, and the values counted.
    sum: f64,
    sum_bb: f64,
    max: f64,
    max_bb: f64,
    values: u64,
    /// The member with the largest difference, and what it was compared with.
    worst: Option<(u32, u32)>,
}

impl Tally {
    /// A member's table `own` against `other` (`against` names where `other` is from).
    fn add(&mut self, m: &PotLeaf, against: u32, own: &[f32], other: &[f32]) {
        let bb = m.pot / 100.0;
        let (mut sum, mut max) = (0.0f64, 0.0f64);
        for (x, y) in own.iter().zip(other) {
            let d = (*x as f64 - *y as f64).abs();
            sum += d;
            max = max.max(d);
        }
        self.others += 1;
        self.sum += sum;
        self.sum_bb += sum * bb;
        self.values += own.len() as u64;
        if max > self.max || self.worst.is_none() {
            self.worst = Some((m.node, against));
        }
        self.max = self.max.max(max);
        self.max_bb = self.max_bb.max(max * bb);
    }

    fn json(&self) -> serde_json::Value {
        let mean = |s: f64| {
            if self.values == 0 {
                0.0
            } else {
                s / self.values as f64
            }
        };
        json!({
            "groups": self.groups,
            "members": self.members,
            "members_compared": self.others,
            "mean_pot_share": mean(self.sum),
            "max_pot_share": self.max,
            "mean_bb": mean(self.sum_bb),
            "max_bb": self.max_bb,
            "values": self.values,
            "worst_member_and_representative": self.worst,
        })
    }
}

fn band_json(by_band: &[Tally]) -> Vec<serde_json::Value> {
    by_band
        .iter()
        .enumerate()
        .filter(|(_, t)| t.members > 0)
        .map(|(b, t)| {
            let mut v = t.json();
            v["band"] = json!(b);
            v["name"] = json!(band_name(b));
            v
        })
        .collect()
}

fn print_tallies(by_band: &[Tally], all: &Tally) {
    println!(
        "{:<10} {:>7} {:>8} {:>8} {:>12} {:>10} {:>10} {:>10}",
        "band", "groups", "members", "compared", "mean share", "max share", "mean bb", "max bb"
    );
    let row = |name: &str, t: &Tally| {
        let mean = |s: f64| {
            if t.values == 0 {
                0.0
            } else {
                s / t.values as f64
            }
        };
        println!(
            "{:<10} {:>7} {:>8} {:>8} {:>12.6} {:>10.4} {:>10.4} {:>10.2}",
            name,
            t.groups,
            t.members,
            t.others,
            mean(t.sum),
            t.max,
            mean(t.sum_bb),
            t.max_bb
        );
    };
    for (b, t) in by_band.iter().enumerate() {
        if t.members > 0 {
            row(&band_name(b), t);
        }
    }
    row("all", all);
}

fn report(opts: &HashMap<String, String>) {
    let (strategy, bp) = open_blueprint(opts);
    let start = start_of(opts);
    let map = bp.game().group_map().expect("a shared blueprint");
    let rep_path = PathBuf::from(need(opts, "rep"));
    let every_path = PathBuf::from(need(opts, "every"));
    let open = |p: &Path| {
        LeafTables::open_as(p, LeafValues::F32, Load::Map)
            .unwrap_or_else(|e| fail(format!("{}: {e}", p.display())))
    };
    let rep = open(&rep_path);
    let every = open(&every_path);

    // The plans, and the files against them.
    let leaves = TableLeaves::new(&bp, start);
    let plan = leaves.leaf_plan(start);
    let plan_every = TableLeaves::new(&bp, start).every_member().leaf_plan(start);
    for (name, t) in [("--rep", &rep), ("--every", &every)] {
        check_groups(&t.header, Some(map)).unwrap_or_else(|e| fail(format!("{name}: {e}")));
        if t.header.start != start {
            fail(format!("{name}: {} tables", t.header.start.name()));
        }
    }
    let hash = file_hash(&strategy).unwrap_or_else(|e| fail(e));
    let (r, e) = (&rep.header, &every.header);
    if r.strategy_hash != hash || e.strategy_hash != hash {
        fail("the tables were built from another strategy file");
    }
    if r.groups != plan.groups || r.nodes != plan.keys {
        fail("--rep is not this blueprint's plan by group (`search leaf`)");
    }
    if e.groups != plan_every.groups || e.nodes != plan_every.keys {
        fail("--every is not this blueprint's tables at every member (`build`)");
    }
    let same = (r.buckets, r.lanes, r.deals, r.seed, r.bias, r.prior_deals)
        == (e.buckets, e.lanes, e.deals, e.seed, e.bias, e.prior_deals)
        && r.rake == e.rake
        && r.cells == e.cells;
    if !same {
        fail("the two files were built with other cells, lanes, deals, seed or rake");
    }

    // Each group's table is its representative's at every member, bit for bit.
    let groups = leaves.groups().expect("a shared blueprint");
    let rep_of: BTreeMap<u32, u32> = plan.keys.iter().copied().zip(plan.solve_at).collect();
    let mut unequal = 0;
    for (&g, &at) in &rep_of {
        if !same_bits(&values(&rep, g), &values(&every, at)) {
            unequal += 1;
        }
    }
    if unequal > 0 {
        fail(format!(
            "{unequal} of {} groups' tables differ from their representative's table at every \
             member",
            rep_of.len()
        ));
    }
    eprintln!(
        "{} groups' tables equal their representatives' at every member, bit for bit",
        rep_of.len()
    );

    // The noise build: tables at every member on another seed, for scale.
    let noise = opts.get("noise").map(|p| {
        let n = open(Path::new(p));
        let h = &n.header;
        let like = h.strategy_hash == hash
            && h.groups == plan_every.groups
            && h.nodes == plan_every.keys
            && (h.buckets, h.lanes, h.deals, h.bias, h.prior_deals)
                == (e.buckets, e.lanes, e.deals, e.bias, e.prior_deals)
            && h.rake == e.rake
            && h.cells == e.cells;
        if !like || h.seed == e.seed {
            fail("--noise is not a build at every member like --every's on another seed");
        }
        n
    });

    // The differences, by band of the member: its table against its representative's, and
    // (with --noise) against its own table built on another seed.
    let bands = SPR13.len() + 1;
    let mut by_band = vec![Tally::default(); bands];
    let mut all = Tally::default();
    let mut noise_band = vec![Tally::default(); bands];
    let mut noise_all = Tally::default();
    let mut sizes: BTreeMap<usize, usize> = BTreeMap::new();
    for (&g, members) in &groups {
        let at = rep_of[&g];
        *sizes.entry(members.len()).or_default() += 1;
        let base = values(&every, at);
        let at_band = band(leaves.leaf_at(at).expect("a two-seat start"));
        by_band[at_band].groups += 1;
        all.groups += 1;
        for m in members {
            let b = band(m);
            let own = values(&every, m.node);
            if let Some(n) = &noise {
                let other = values(n, m.node);
                for t in [&mut noise_band[b], &mut noise_all] {
                    t.members += 1;
                    t.add(m, m.node, &own, &other);
                }
            }
            for t in [&mut by_band[b], &mut all] {
                t.members += 1;
                if m.node != at {
                    t.add(m, at, &own, &base);
                }
            }
        }
    }

    println!(
        "{} starts: {} groups, {} members; mean and largest |member - representative| over every \
         cell and lane",
        start.name(),
        all.groups,
        all.members
    );
    print_tallies(&by_band, &all);
    if noise.is_some() {
        println!("the build's noise: |member - the member built on --noise's seed|");
        print_tallies(&noise_band, &noise_all);
    }

    let mut out = json!({
        "strategy": strategy.display().to_string(),
        "strategy_hash": hash,
        "start": start.name(),
        "rep": rep_path.display().to_string(),
        "every": every_path.display().to_string(),
        "deals": r.deals,
        "seed": r.seed,
        "lanes": r.lanes,
        "cells": r.buckets,
        "groups_equal_their_representative": rep_of.len(),
        "group_sizes": sizes,
        "bands": band_json(&by_band),
        "all": all.json(),
    });
    if let Some(n) = &noise {
        out["noise"] = json!({
            "file": opts["noise"],
            "seed": n.header.seed,
            "bands": band_json(&noise_band),
            "all": noise_all.json(),
        });
    }

    if let Some(path) = opts.get("expand") {
        let path = PathBuf::from(path);
        expand(&rep, &every, map, &rep_of, &path);
        out["expanded"] = json!(path.display().to_string());
    }
    if let Some(path) = opts.get("json") {
        std::fs::write(path, serde_json::to_string_pretty(&out).unwrap() + "\n")
            .unwrap_or_else(|e| fail(format!("{path}: {e}")));
    }
}

/// The representative tables keyed by decision point: each member of `every`'s nodes holds
/// its group's table from `rep`. Written, read back and checked, every member, bit for bit.
fn expand(
    rep: &LeafTables,
    every: &LeafTables,
    map: &abstract_game::GroupMap,
    rep_of: &BTreeMap<u32, u32>,
    path: &Path,
) {
    let nodes = every.header.nodes.clone();
    let mut header = rep.header.clone();
    header.groups = Some(LeafGroups {
        fingerprint: map.fingerprint(),
        representative: Representative::EveryMember,
        representatives: nodes.iter().map(|&n| rep_of[&map.group_of(n)]).collect(),
    });
    header.nodes = nodes.clone();
    let f =
        std::fs::File::create(path).unwrap_or_else(|e| fail(format!("{}: {e}", path.display())));
    let mut f = std::io::BufWriter::new(f);
    write_header(&mut f, &header).unwrap_or_else(|e| fail(e));
    for &n in &nodes {
        write_f32s(&mut f, &values(rep, map.group_of(n))).unwrap_or_else(|e| fail(e));
    }
    f.flush().unwrap_or_else(|e| fail(e));
    drop(f);
    let back = LeafTables::open_as(path, LeafValues::F32, Load::Map)
        .unwrap_or_else(|e| fail(format!("{}: {e}", path.display())));
    check_groups(&back.header, Some(map)).unwrap_or_else(|e| fail(format!("expanded: {e}")));
    let bad = nodes
        .iter()
        .filter(|&&n| !same_bits(&values(&back, n), &values(rep, map.group_of(n))))
        .count();
    let as_json = |h: &search::leaf::Header| serde_json::to_value(h).unwrap();
    if as_json(&back.header) != as_json(&header) || bad > 0 {
        fail(format!(
            "{}: read back, {bad} members differ from their group's table",
            path.display()
        ));
    }
    eprintln!(
        "wrote {}: {} members, each its group's table (checked)",
        path.display(),
        nodes.len()
    );
}

//! The run of `search quality` and its page.

use std::fmt::Write;
use std::path::Path;
use std::time::Instant;

use blueprint::Load;
use rayon::prelude::*;
use serde_json::{json, Value};

use super::decisions::{count, DecisionCounts, Pots};
use super::hands::{tables, Table, COPIES};
use super::reading::{read_table, TableLooks, STREETS};
use super::spots::{collect, score, score_two, KindReading, OnAny, Reference, Scored, Spot, SpotKind};
use super::{Mean, FEWEST, FEWEST_DECISIONS};
use crate::agents::over_reader;
use crate::over::PREFIX as OVER;
use crate::seat6::{Named, PREFIX};
use crate::six::Search6;

/// What to check, and how much of it.
#[derive(Clone, Debug)]
pub struct Plan {
    /// Searchers by name, all on one strategy file; the second and later ones are also
    /// compared with the first.
    pub agents: Vec<String>,
    /// Which of the checks: `a`, `b`, `c`.
    pub checks: String,
    pub kinds: Vec<SpotKind>,
    /// Spots of each kind.
    pub spots: usize,
    /// The one table every spot comes from ([`collect`]'s `only`); `None`: as each kind says.
    pub table: Option<String>,
    /// Hands with a flop, a turn and a river, a table, for the card reading.
    pub hands: [usize; 3],
    /// The most deals a table; 0: as many as it takes.
    pub deals: u64,
    /// Decisions in pots of two, and as many in bigger ones.
    pub decisions: u64,
    /// The seeds of the three checks (`docs/research/seeds.json`, `audit-search-next`).
    pub seeds: [u64; 3],
    pub reference: Reference,
}

impl Default for Plan {
    fn default() -> Plan {
        Plan {
            agents: Vec::new(),
            checks: "abc".into(),
            kinds: SpotKind::ALL.to_vec(),
            spots: 20,
            table: None,
            hands: [200, 60, 16],
            deals: 0,
            decisions: 100,
            seeds: [1_317_291, 1_317_295, 1_317_299],
            reference: Reference::default(),
        }
    }
}

/// What the checks found.
pub struct Findings {
    pub names: Vec<String>,
    pub spots: Vec<(SpotKind, Vec<Scored>)>,
    pub tables: Vec<TableLooks>,
    pub decisions: Vec<DecisionCounts>,
    pub seconds: [f64; 3],
}

/// Check A for searchers over any strategy: pots of two on the river and the turn, which is all they search.
fn run_over(plan: &Plan, say: &(dyn Fn(&str) + Sync)) -> Result<Findings, String> {
    if plan.checks != "a" || plan.kinds.iter().any(|k| !matches!(k, SpotKind::River2 | SpotKind::Turn2)) {
        return Err("search over any strategy (over:) has check A only, on pots of two: --checks a --kinds river2,turn2".into());
    }
    let base = |name: &str| name.split_once('@').map(|x| x.1.to_string());
    if plan.agents.iter().any(|a| !a.starts_with(OVER) || base(a) != base(&plan.agents[0])) {
        return Err("searchers checked together search on one strategy".into());
    }
    let open = |name: &String| over_reader(name).expect("an over: name").map(|o| OnAny { over: o.over, table: o.table });
    let agents: Vec<OnAny<_>> = plan.agents.iter().map(open).collect::<Result<_, _>>()?;
    let t0 = Instant::now();
    let spots: Vec<Spot> = plan
        .kinds
        .iter()
        .flat_map(|&k| collect(&agents[0], k, plan.spots, plan.seeds[0], 400_000, plan.table.as_deref()))
        .collect();
    let scored = score_two(&agents, &spots, &plan.reference);
    let spots = by_kind(plan, scored, say);
    Ok(Findings { names: plan.agents.clone(), spots, tables: Vec::new(), decisions: Vec::new(), seconds: [t0.elapsed().as_secs_f64(), 0.0, 0.0] })
}

fn by_kind(plan: &Plan, mut scored: Vec<Scored>, say: &(dyn Fn(&str) + Sync)) -> Vec<(SpotKind, Vec<Scored>)> {
    let mut out = Vec::new();
    for &kind in &plan.kinds {
        let (of_kind, others) = scored.into_iter().partition(|s| s.kind == kind);
        say(&format!("{}: {} spots", kind.name(), Vec::len(&of_kind)));
        out.push((kind, of_kind));
        scored = others;
    }
    out
}

/// Opens the searchers of `plan` (files mapped unless a name says otherwise) and runs its checks.
pub fn run(plan: &Plan, bucket_tables: Option<&Path>, say: &(dyn Fn(&str) + Sync)) -> Result<Findings, String> {
    if plan.agents.iter().any(|a| a.starts_with(OVER)) {
        return run_over(plan, say);
    }
    let named = |name: &String| Named::parse(name.strip_prefix(PREFIX).unwrap_or(name));
    let named: Vec<Named> = plan.agents.iter().map(named).collect::<Result<_, _>>()?;
    let first = named.first().ok_or("a searcher to check (--agent)")?;
    if named.iter().any(|n| n.strategy != first.strategy || n.read != first.read) {
        return Err("searchers checked together play one file, read by the same rules".into());
    }
    let open = |n: &Named| n.open(bucket_tables, Load::Map);
    let agents: Vec<Search6> = named.iter().map(open).collect::<Result<_, _>>()?;
    let file = &agents[0].bp;
    let mut found = Findings {
        names: named.iter().map(Named::label).collect(),
        spots: Vec::new(),
        tables: Vec::new(),
        decisions: Vec::new(),
        seconds: [0.0; 3],
    };
    let clear = || agents.iter().for_each(|a| a.clear());
    if plan.checks.contains('a') {
        let t0 = Instant::now();
        // Every kind's spots in one go, so that the last slow one of a kind holds nobody up.
        let spots: Vec<Spot> =
            plan.kinds.iter().flat_map(|&k| collect(file, k, plan.spots, plan.seeds[0], 400_000, plan.table.as_deref())).collect();
        found.spots = by_kind(plan, score(&agents, &spots, &plan.reference), say);
        clear();
        found.seconds[0] = t0.elapsed().as_secs_f64();
    }
    if plan.checks.contains('b') {
        let t0 = Instant::now();
        let read = |table: &Table| {
            let most = if plan.deals == 0 { 100_000 } else { plan.deals };
            let looks = read_table(file, &agents, table, plan.seeds[1], plan.hands, most);
            say(&format!("{}: {} deals, {:.0} s", table.name, looks.deals, t0.elapsed().as_secs_f64()));
            looks
        };
        found.tables = tables().par_iter().with_max_len(1).map(read).collect();
        clear();
        found.seconds[1] = t0.elapsed().as_secs_f64();
    }
    if plan.checks.contains('c') {
        let t0 = Instant::now();
        for agent in &agents {
            let c = count(agent, plan.seeds[2], plan.decisions, 2_000);
            say(&format!("decisions: {} deals, {:.0} s", c.deals, t0.elapsed().as_secs_f64()));
            found.decisions.push(c);
            clear();
        }
        found.seconds[2] = t0.elapsed().as_secs_f64();
    }
    Ok(found)
}

fn mark(pass: Option<bool>) -> &'static str {
    match pass {
        Some(true) => "passes",
        Some(false) => "**FAILS**",
        None => "the file plays it",
    }
}

/// The bar's cell: not judged on fewer than `fewest`, however good it looks.
fn judged(pass: Option<bool>, found: u64, fewest: u64) -> &'static str {
    if pass.is_some() && found < fewest {
        return "not judged: too few";
    }
    mark(pass)
}

fn percent(m: Mean) -> String {
    format!("{:.1} ± {:.1}", 100.0 * m.mean, 100.0 * m.se)
}

fn signed(m: Mean) -> String {
    format!("{:+.2} ± {:.2}", m.mean, m.se)
}

impl Findings {
    /// Searcher `i`'s readings of check A.
    pub fn kinds(&self, i: usize) -> Vec<KindReading> {
        self.spots.iter().map(|(kind, s)| KindReading::of(*kind, s, i)).collect()
    }

    /// The page for searcher `i`, in Markdown.
    pub fn page(&self, i: usize) -> String {
        let mut p = String::new();
        let _ = writeln!(p, "# Is this searcher any good?\n\n`{}`\n", self.names[i]);
        if !self.spots.is_empty() {
            self.page_a(&mut p, i);
        }
        if !self.tables.is_empty() {
            self.page_b(&mut p, i);
        }
        if let Some(c) = self.decisions.get(i) {
            page_c(&mut p, c, self.seconds[2]);
        }
        p
    }

    fn page_a(&self, p: &mut String, i: usize) {
        let _ = writeln!(
            p,
            "## A. What the played move gives up\n\n\
             One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than\n\
             the file by 2 errors, and at most 5%. {:.0} seconds.\n\n\
             | Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |\n\
             | --- | --- | --- | --- | --- | --- | --- |",
            self.seconds[0]
        );
        for r in self.kinds(i) {
            let _ = writeln!(
                p,
                "| {} {} | {} | {} | {} | {:.2} -> {:.2} | {:.2} s | {} |",
                r.spots,
                r.kind.name(),
                percent(r.file),
                percent(r.searcher),
                percent(r.gain),
                r.file_bb.mean,
                r.searcher_bb.mean,
                r.seconds,
                judged(r.passes(), r.spots as u64, FEWEST as u64)
            );
        }
        let _ = writeln!(
            p,
            "\nNo cheap reference, so not checked: rivers with four or more, turns and flops with three or more. The flop's says\n\
             nothing about the leaf tables.\n"
        );
    }

    fn page_b(&self, p: &mut String, i: usize) {
        let _ = writeln!(
            p,
            "## B. How well it guesses the others' cards\n\n\
             Bits over a blind guess; below 0 is worse than blind. Bar: not below 0 by more than 2 errors, and among copies at least\n\
             80% of the plain file's guess. {:.0} seconds.\n\n\
             | Table | Flop | Turn | River | Left out of the solve | Bar B |\n\
             | --- | --- | --- | --- | --- | --- |",
            self.seconds[1]
        );
        for t in &self.tables {
            let cell = |s: usize| signed(t.mean(i + 1, s));
            let out: Vec<String> = (0..3).map(|s| format!("{:.0}%", 100.0 * t.out(i + 1, s))).collect();
            let failed: Vec<&str> =
                (0..3).filter(|&s| !t.passes(i + 1)[s]).map(|s| ["flop", "turn", "river"][s]).collect();
            let bar = if t.hands() < FEWEST {
                "not judged: too few".into()
            } else if failed.is_empty() {
                "passes".into()
            } else {
                format!("**FAILS**: {}", failed.join(", "))
            };
            let _ = writeln!(p, "| {} | {} | {} | {} | {} | {bar} |", t.table, cell(0), cell(1), cell(2), out.join(", "));
            if t.table == COPIES {
                let plain: Vec<String> = (0..3).map(|s| signed(t.mean(0, s))).collect();
                let _ = writeln!(p, "| copies, read by the plain file | {} | | |", plain.join(" | "));
            }
        }
        let limps = self.tables.iter().fold((0, 0), |a, t| (a.0 + t.limps, a.1 + t.limps_as_raises));
        let _ = writeln!(p, "\nLimps by the others in these hands: {}, of which the file's tree reads {} as a raise.\n", limps.0, limps.1);
    }

    /// Every figure, for a reader that compares runs.
    pub fn json(&self, plan: &Plan) -> Value {
        let mean = |m: Mean| json!([m.mean, m.se]);
        let kind = |r: &KindReading| {
            json!({
                "kind": r.kind.key(), "spots": r.spots, "left_to_file": r.left,
                "file": mean(r.file), "searcher": mean(r.searcher), "gain": mean(r.gain),
                "file_bb": mean(r.file_bb), "searcher_bb": mean(r.searcher_bb), "gain_bb": mean(r.gain_bb),
                "reference": r.reference, "seconds": r.seconds, "passes": r.passes(), "enough": r.spots >= FEWEST,
            })
        };
        let spots: Vec<Value> = self
            .spots
            .iter()
            .map(|(k, scored)| {
                let rows = scored.iter().map(|s| {
                    let o = s.outcomes.iter();
                    json!({"table": s.table, "deal": s.deal, "pot": s.pot,
                           "file": o.clone().map(|o| o.file).collect::<Vec<_>>(),
                           "searcher": o.clone().map(|o| o.searcher).collect::<Vec<_>>(),
                           "reference": o.clone().map(|o| o.reference).collect::<Vec<_>>(),
                           "reference_seconds": o.clone().map(|o| o.reference_seconds).collect::<Vec<_>>(),
                           "seconds": o.map(|o| o.seconds).collect::<Vec<_>>()})
                });
                json!({"kind": k.key(), "spots": rows.collect::<Vec<_>>()})
            })
            .collect();
        let tables: Vec<Value> = self
            .tables
            .iter()
            .map(|t| {
                let reader = |r: usize| {
                    json!({
                        "bits": (0..3).map(|s| mean(t.mean(r, s))).collect::<Vec<_>>(),
                        "over_plain": (0..3).map(|s| mean(t.gain(r, 0, s))).collect::<Vec<_>>(),
                        "over_first": (0..3).map(|s| mean(t.gain(r, 1.min(r), s))).collect::<Vec<_>>(),
                        "left_out": (0..3).map(|s| t.out(r, s)).collect::<Vec<_>>(),
                        // Every hand's bits, added up over its looks: runs on the same seed have the same hands.
                        "hands": (0..3).map(|s| t.by_reader[r][s].iter().map(|l| l.bits).collect::<Vec<_>>()).collect::<Vec<_>>(),
                        "passes": t.passes(r), "enough": t.hands() >= FEWEST,
                    })
                };
                let limped = t.limped();
                let in_limped = |r: usize| {
                    json!({"bits": (0..3).map(|s| mean(limped.mean(r, s))).collect::<Vec<_>>(),
                           "over_first": (0..3).map(|s| mean(limped.gain(r, 1.min(r), s))).collect::<Vec<_>>()})
                };
                json!({"table": t.table, "deals": t.deals,
                       "limps": [t.limps, t.limps_as_raises],
                       "limped_pots": (0..t.by_reader.len()).map(in_limped).collect::<Vec<_>>(),
                       "looks": (0..STREETS.len()).map(|s| t.by_reader[0][s].iter().map(|l| l.looks).sum::<u32>()).collect::<Vec<_>>(),
                       "hand_looks": (0..STREETS.len()).map(|s| t.by_reader[0][s].iter().map(|l| l.looks).collect::<Vec<_>>()).collect::<Vec<_>>(),
                       "readers": (0..t.by_reader.len()).map(reader).collect::<Vec<_>>()})
            })
            .collect();
        let pots = |p: &Pots| json!({"decisions": p.decisions, "all_in": p.rates()[0], "error": p.error(), "file_all_in": p.rates()[1], "passes": p.passes(), "enough": p.decisions >= FEWEST_DECISIONS});
        let decisions: Vec<Value> = self
            .decisions
            .iter()
            .map(|c| {
                json!({"deals": c.deals, "two": pots(&c.two), "bigger": pots(&c.bigger),
                       "rows": c.rows, "thin": c.thin_share(), "rows_pass": c.rows_pass(), "enough_rows": c.rows >= FEWEST_DECISIONS})
            })
            .collect();
        json!({
            "agents": self.names, "seeds": plan.seeds, "seconds": self.seconds,
            "a": (0..self.names.len()).map(|i| self.kinds(i).iter().map(kind).collect::<Vec<_>>()).collect::<Vec<_>>(),
            "a_spots": spots, "b": tables, "c": decisions,
        })
    }

    /// How searcher `i` compares with the first, on the same spots and looks.
    pub fn against_first(&self, i: usize) -> String {
        let mut p = String::new();
        let _ = writeln!(p, "# Compared with the first\n\n`{}`\n", self.names[i]);
        for (kind, scored) in &self.spots {
            let gain = |unit: &dyn Fn(&Scored) -> f64| {
                let lost = |s: &Scored, i: usize| s.outcomes[i].searcher.unwrap_or(s.outcomes[i].file);
                Mean::of(&scored.iter().map(|s| (lost(s, 0) - lost(s, i)) / unit(s)).collect::<Vec<_>>())
            };
            let (pot, bb) = (gain(&|s| s.pot), gain(&|_| 100.0));
            let _ = writeln!(p, "- {}: {} % of the pot less given up, {} big blinds", kind.name(), percent(pot), signed(bb));
        }
        for t in &self.tables {
            let cells: Vec<String> = (0..3).map(|s| signed(t.gain(i + 1, 1, s))).collect();
            let _ = writeln!(p, "- {}: {} bits (flop, turn, river)", t.table, cells.join(", "));
        }
        p
    }
}

fn page_c(p: &mut String, c: &DecisionCounts, seconds: f64) {
    let rows = match c.rows_pass() {
        Some(pass) => format!(
            "{:.1}% of {} | under 10% | {}",
            100.0 * c.thin_share(),
            c.rows,
            judged(Some(pass), c.rows, FEWEST_DECISIONS)
        ),
        None => "none asked for | under 10% | the file plays them".into(),
    };
    let _ = writeln!(
        p,
        "## C. Thin rows and all-ins\n\n\
         Over its own decisions after the flop, in hands it plays at the eight tables. {seconds:.0} seconds.\n\n\
         | | Found | Bar C | |\n| --- | --- | --- | --- |\n\
         | Rows with under 50 updates, three or more players | {rows} |"
    );
    for (name, pots) in [("two", &c.two), ("three or more", &c.bigger)] {
        let [mine, file] = pots.rates().map(|x| 100.0 * x);
        let _ = writeln!(
            p,
            "| All in, pots of {name} | {mine:.1} ± {:.1}% of {}, the file {file:.1}% | at most {:.1}% | {} |",
            100.0 * pots.error(),
            pots.decisions,
            2.0 * file + 1.0,
            judged(pots.passes(), pots.decisions, FEWEST_DECISIONS)
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_bar_is_not_read_on_a_handful() {
        assert_eq!(judged(Some(true), 9, 10), "not judged: too few");
        assert_eq!(judged(Some(false), 9, 10), "not judged: too few");
        assert_eq!(judged(Some(true), 10, 10), "passes");
        assert_eq!(judged(Some(false), 10, 10), "**FAILS**");
        assert_eq!(judged(None, 0, 10), "the file plays it");
    }
}

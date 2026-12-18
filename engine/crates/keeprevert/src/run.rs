//! One root of the registered run: its updates (every arm, every resolver), each judged by the
//! exact truth and given its exact certificate (and, for the depth-limited arms, its local
//! one). Pre-registration, sections 4 to 6.

use std::sync::Arc;
use std::time::Instant;

use cfr::{Policy, TabularPolicy};
use serde_json::{json, Value};

use crate::cert::{activation, certificate, rho, start_values, theta, Cert, Start};
use crate::exact::Gains;
use crate::policy::{Patched, WithPicks};
use crate::resolve::{best_response_update, largest_change, root_weights, unsafe_solve, Overrides};
use crate::roots::RootKind;
use crate::sub::{inner_keys, Choosers, LeafRule, LeafTable, Limited, SubGame, SubState};
use crate::toy::{PubSeq, Toy};
use crate::walk::{entries, Entry};

/// How a game's depth-limited arms cut round 1 and who picks at the leaves.
#[derive(Clone, Copy, Debug)]
pub struct DlSpec {
    pub rule: LeafRule,
    /// Every player in the hand picks (multiway); otherwise only the resolver's opponents do
    /// (Phase 7's heads-up leaves, the opponent choosing).
    pub all_pick: bool,
}

/// A game's settings for the run.
#[derive(Clone, Copy, Debug)]
pub struct Setup<'a> {
    pub label: &'a str,
    /// Linear CFR iterations of each re-solve.
    pub iterations: u64,
    pub dl: Option<DlSpec>,
}

/// A blueprint with what every root of it shares.
pub struct Prepared {
    pub name: &'static str,
    pub policy: TabularPolicy,
    /// Its full-game values and best-response gains (A0, Corollary 3's cache).
    pub base: Gains,
    /// Its depth-limited leaves' values, if the game has depth-limited arms.
    pub table: Option<Arc<LeafTable>>,
}

impl Prepared {
    pub fn new<G: Toy>(
        game: &G,
        name: &'static str,
        policy: TabularPolicy,
        dl: Option<DlSpec>,
    ) -> Self
    where
        G::State: Copy + Send + Sync,
    {
        let base = Gains::of(game, &policy);
        let table = dl.map(|d| {
            let start = entries(game, &policy, &PubSeq::EMPTY);
            let states: Vec<G::State> = start.iter().map(|e| e.state).collect();
            Arc::new(LeafTable::build(game, &policy, d.rule, &states))
        });
        Prepared {
            name,
            policy,
            base,
            table,
        }
    }
}

pub fn starts_of<G: Toy>(game: &G, entries: &[Entry<G::State>]) -> Vec<Start<G::State>>
where
    G::State: Copy + Send + Sync,
{
    let n = game.num_players();
    entries
        .iter()
        .map(|e| Start {
            state: e.state,
            chance: e.chance,
            reach: e.reach.clone(),
            private: (0..n).map(|p| game.private(&e.state, p)).collect(),
        })
        .collect()
}

/// The same starts as states of a subgame game.
pub fn sub_starts<G: Toy>(
    sub: &SubGame<'_, G>,
    starts: &[Start<G::State>],
) -> Vec<Start<SubState<G::State>>>
where
    G::State: Copy + Send + Sync,
{
    starts
        .iter()
        .enumerate()
        .map(|(i, s)| Start {
            state: sub.entry(i),
            chance: s.chance,
            reach: s.reach.clone(),
            private: s.private.clone(),
        })
        .collect()
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Arm {
    FdBr,
    FdU,
    DlU,
    DlBr,
}

impl Arm {
    pub fn name(&self) -> &'static str {
        match self {
            Arm::FdBr => "FD-BR",
            Arm::FdU => "FD-U",
            Arm::DlU => "DL-U",
            Arm::DlBr => "DL-BR",
        }
    }
}

fn opt(x: f64) -> Value {
    if x.is_finite() {
        json!(x)
    } else {
        Value::Null
    }
}

fn cert_json(c: &Cert) -> Value {
    json!({
        "g": c.g, "lambda": c.lambda, "theta": c.theta, "a_s": c.a_s, "eps": c.eps, "m": c.m,
        "min_margin": opt(c.min_margin), "b_nc": c.b_nc, "b_nc_theta": c.b_nc_theta,
        "b_thm": c.b_thm, "b_thm_lambda": c.b_thm_lambda, "b_dir": c.b_dir, "b_cache": c.b_cache,
    })
}

fn max_diff(a: &[Vec<f64>], b: &[Vec<f64>]) -> f64 {
    a.iter()
        .zip(b)
        .flat_map(|(x, y)| x.iter().zip(y).map(|(p, q)| (p - q).abs()))
        .fold(0.0, f64::max)
}

/// The depth-limited game of one (root, resolver) with its starts and the blueprint's values
/// and activation term in it.
struct Limits<'a, 'g, G: Toy>
where
    G::State: Copy + Send + Sync,
{
    sub: &'a SubGame<'g, G>,
    starts: Vec<Start<SubState<G::State>>>,
    ev0: Vec<Vec<f64>>,
    a_s: f64,
}

/// Runs one (blueprint, root): returns the root's summary line and one line an update.
pub fn root_task<G: Toy>(
    game: &G,
    setup: &Setup<'_>,
    bp: &Prepared,
    root: PubSeq,
    kind: RootKind,
) -> (Value, Vec<Value>)
where
    G::State: Copy + Send + Sync,
{
    let n = game.num_players();
    let sigma0 = &bp.policy;
    let ents = entries(game, sigma0, &root);
    let starts = starts_of(game, &ents);
    let r = rho(&starts);
    let name = game.name(&root);
    let mut summary = json!({
        "type": "root", "game": setup.label, "blueprint": bp.name, "root": name,
        "kind": kind.name(), "start": root.is_empty(), "entries": starts.len(), "rho": r,
    });
    if r <= 0.0 {
        summary["used"] = json!(false);
        return (summary, Vec::new());
    }
    let tax = theta(game, &starts);
    let ev0 = start_values(game, sigma0, &starts);
    let weights = root_weights(&starts);
    let states: Vec<G::State> = ents.iter().map(|e| e.state).collect();
    let full = SubGame::new(game, states.clone(), &weights, None);

    let t = Instant::now();
    let fd_u = unsafe_solve(&full, setup.iterations);
    let fd_u_ms = t.elapsed().as_secs_f64() * 1e3;

    // The depth-limited games (round 1 only): one for every player picking, or one per
    // resolver with that resolver on the blueprint.
    let dl = if kind == RootKind::R1 {
        let spec = setup.dl.expect("round 1 roots need a depth limit");
        let table = bp.table.clone().expect("a leaf table");
        let make = |choosers| {
            SubGame::new(
                game,
                states.clone(),
                &weights,
                Some(Limited {
                    rule: spec.rule,
                    choosers,
                    table: table.clone(),
                }),
            )
        };
        let all = make(Choosers::InHand);
        let per: Vec<SubGame<'_, G>> = if spec.all_pick {
            Vec::new()
        } else {
            (0..n).map(|i| make(Choosers::InHandBut(i))).collect()
        };
        Some((all, per, spec.all_pick))
    } else {
        None
    };

    let resolvers: Vec<usize> = (0..n)
        .filter(|&p| match &dl {
            Some((all, _, _)) => !inner_keys(all, p).is_empty(),
            None => !inner_keys(&full, p).is_empty(),
        })
        .collect();
    summary["used"] = json!(true);
    summary["resolvers"] = json!(resolvers);
    summary["theta"] = json!(tax);
    summary["fd_u_ms"] = json!(fd_u_ms);

    let mut lines = Vec::new();
    let mut dl_u_all: Option<(Vec<Overrides>, f64)> = None;
    for &i in &resolvers {
        let a_s = activation(game, sigma0, &starts, &ev0, i);
        let mut updates: Vec<(Arm, Overrides, f64)> = Vec::new();
        let t = Instant::now();
        let br = best_response_update(game, sigma0, &starts, i, |_| true);
        updates.push((Arm::FdBr, br, t.elapsed().as_secs_f64() * 1e3));
        updates.push((Arm::FdU, fd_u[i].clone(), fd_u_ms));
        let mut limits = None;
        if let Some((all, per, all_pick)) = &dl {
            let sub = if *all_pick { all } else { &per[i] };
            let sub_st = sub_starts(sub, &starts);
            let bp_picks = WithPicks::blueprint_picks(sigma0);
            let ev0_dl = start_values(sub, &bp_picks, &sub_st);
            let a_s_dl = activation(sub, &bp_picks, &sub_st, &ev0_dl, i);
            let (dl_u, ms) = if *all_pick {
                dl_u_all
                    .get_or_insert_with(|| {
                        let t = Instant::now();
                        let o = unsafe_solve(all, setup.iterations);
                        (o, t.elapsed().as_secs_f64() * 1e3)
                    })
                    .clone()
            } else {
                let t = Instant::now();
                let o = unsafe_solve(sub, setup.iterations);
                (o, t.elapsed().as_secs_f64() * 1e3)
            };
            updates.push((Arm::DlU, dl_u[i].clone(), ms));
            let t = Instant::now();
            let dl_br = best_response_update(sub, &bp_picks, &sub_st, i, SubGame::<G>::is_inner);
            updates.push((Arm::DlBr, dl_br, t.elapsed().as_secs_f64() * 1e3));
            limits = Some(Limits {
                sub,
                starts: sub_st,
                ev0: ev0_dl,
                a_s: a_s_dl,
            });
        }
        for (arm, overrides, solve_ms) in updates {
            let line = evaluate(
                game, setup, bp, &starts, &ev0, i, a_s, tax, arm, overrides, solve_ms, &limits,
                &summary,
            );
            lines.push(line);
        }
    }
    summary["updates"] = json!(lines.len());
    (summary, lines)
}

#[allow(clippy::too_many_arguments)]
fn evaluate<G: Toy>(
    game: &G,
    setup: &Setup<'_>,
    bp: &Prepared,
    starts: &[Start<G::State>],
    ev0: &[Vec<f64>],
    i: usize,
    a_s: f64,
    tax: f64,
    arm: Arm,
    overrides: Overrides,
    solve_ms: f64,
    limits: &Option<Limits<'_, '_, G>>,
    summary: &Value,
) -> Value
where
    G::State: Copy + Send + Sync,
{
    let sigma0 = &bp.policy;
    let change = largest_change(sigma0, &overrides);
    let keys = overrides.len();
    let sigma1 = Patched::new(sigma0, overrides);
    let t = Instant::now();
    let truth = Gains::of(game, &sigma1);
    let truth_ms = t.elapsed().as_secs_f64() * 1e3;
    let t = Instant::now();
    let c = certificate(game, &sigma1, starts, ev0, i, a_s, &bp.base.a, tax);
    let cert_ms = t.elapsed().as_secs_f64() * 1e3;
    let g_full: Vec<f64> = truth
        .ev
        .iter()
        .zip(&bp.base.ev)
        .map(|(a, b)| a - b)
        .collect();
    let check_g =
        c.g.iter()
            .zip(&g_full)
            .map(|(a, b)| (a - b).abs())
            .fold(0.0, f64::max);
    let mut line = json!({
        "type": "update", "game": setup.label, "blueprint": bp.name, "root": summary["root"],
        "kind": summary["kind"], "start": summary["start"], "entries": summary["entries"],
        "rho": summary["rho"], "resolver": i, "arm": arm.name(), "keys": keys, "change": change,
        "solve_ms": solve_ms, "truth_ms": truth_ms, "cert_ms": cert_ms,
        "nc0": bp.base.nash_conv(), "nc1": truth.nash_conv(), "gap0": bp.base.gap(),
        "gap1": truth.gap(), "a0": bp.base.a, "a1": truth.a, "g_full": g_full,
        "check_g": check_g, "exact": cert_json(&c),
    });
    if matches!(arm, Arm::DlU | Arm::DlBr) {
        let l = limits.as_ref().expect("a depth-limited game");
        let picks = WithPicks::blueprint_picks(&sigma1);
        let t = Instant::now();
        let local = certificate(l.sub, &picks, &l.starts, &l.ev0, i, l.a_s, &bp.base.a, tax);
        let local_ms = t.elapsed().as_secs_f64() * 1e3;
        let mut v = cert_json(&local);
        v["ms"] = json!(local_ms);
        v["check_ev0"] = json!(max_diff(&l.ev0, ev0));
        v["check_g"] = json!(local
            .g
            .iter()
            .zip(&c.g)
            .map(|(a, b)| (a - b).abs())
            .fold(0.0, f64::max));
        line["local"] = v;
    }
    line
}

/// The policy an update makes, for callers outside this module.
pub fn patched<'a, P: Policy + ?Sized>(base: &'a P, o: Overrides) -> Patched<'a, P> {
    Patched::new(base, o)
}

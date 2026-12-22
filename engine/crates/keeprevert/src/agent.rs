//! The exploratory search agent at lab scale (pre-registration, section 10; no verdict).
//!
//! One seat plays a search agent, the others the blueprint. Round 1 is re-solved by the
//! depth-limited unsafe re-solve (DL-U) from the round's start; every round-2 start the agent
//! reaches is re-solved by the full-depth unsafe re-solve (FD-U) with the ranges round 1 as
//! played gives. Each step is an update of the profile before it, so its certificate bounds the
//! step's rise of NashConv and the sum of the steps' certificates bounds the agent's
//! (Corollary 4 telescopes). The gated agent keeps a step only if its certificate is within tau.

use std::time::Instant;

use cfr::Policy;
use serde_json::{json, Value};

use crate::cert::{activation, certificate, rho, start_values, theta, Cert};
use crate::exact::Gains;
use crate::policy::{Patched, WithPicks};
use crate::resolve::{root_weights, unsafe_solve, Overrides};
use crate::run::{starts_of, sub_starts, Prepared, Setup};
use crate::sub::{inner_keys, Choosers, Limited, SubGame};
use crate::toy::{PubSeq, Toy};
use crate::walk::entries;

/// The gate's tolerance (the registered tau).
pub const TAU: f64 = 0.02;
const EPS: f64 = 1e-9;

/// A round-2 step: the root, the agent's new strategy there and its exact certificate.
pub struct Step {
    pub root: String,
    pub update: Overrides,
    pub cert: Cert,
    pub solve_ms: f64,
}

/// The round-2 steps with round 1 played by `profile` (the blueprint with the agent's round-1
/// update, or without it).
pub fn round2<G: Toy, P: Policy + ?Sized>(
    game: &G,
    setup: &Setup<'_>,
    profile: &P,
    seat: usize,
    roots: &[PubSeq],
) -> Vec<Step>
where
    G::State: Copy + Send + Sync,
{
    let zeros = vec![0.0; game.num_players()];
    let mut out = Vec::new();
    for root in roots {
        let ents = entries(game, profile, root);
        let starts = starts_of(game, &ents);
        if rho(&starts) <= 0.0 {
            continue;
        }
        let states: Vec<G::State> = ents.iter().map(|e| e.state).collect();
        let full = SubGame::new(game, states, &root_weights(&starts), None);
        if inner_keys(&full, seat).is_empty() {
            continue;
        }
        let t = Instant::now();
        let update = unsafe_solve(&full, setup.iterations).swap_remove(seat);
        let solve_ms = t.elapsed().as_secs_f64() * 1e3;
        let ev0 = start_values(game, profile, &starts);
        let a_s = activation(game, profile, &starts, &ev0, seat);
        let tax = theta(game, &starts);
        let next = Patched::new(profile, update.clone());
        // No cached gains of the current profile: B_cache is not used here.
        let cert = certificate(game, &next, &starts, &ev0, seat, a_s, &zeros, tax);
        out.push(Step {
            root: game.name(root),
            update,
            cert,
            solve_ms,
        });
    }
    out
}

fn merged<'a>(parts: impl Iterator<Item = &'a Overrides>) -> Overrides {
    let mut o = Overrides::default();
    for p in parts {
        o.extend(p.iter().map(|(k, v)| (*k, v.clone())));
    }
    o
}

fn gains_json(g: &Gains) -> Value {
    json!({"nc": g.nash_conv(), "gap": g.gap(), "a": g.a, "ev": g.ev})
}

/// The agent of `seat` on blueprint `bp`, ungated and gated. `round2_roots`: round 2's starts.
pub fn run_agent<G: Toy>(
    game: &G,
    setup: &Setup<'_>,
    bp: &Prepared,
    seat: usize,
    round2_roots: &[PubSeq],
) -> Value
where
    G::State: Copy + Send + Sync,
{
    let t0 = Instant::now();
    let sigma0 = &bp.policy;
    let spec = setup.dl.expect("a depth limit");
    // Step 1: round 1 from its start, depth-limited.
    let ents = entries(game, sigma0, &PubSeq::EMPTY);
    let starts = starts_of(game, &ents);
    let states: Vec<G::State> = ents.iter().map(|e| e.state).collect();
    let weights = root_weights(&starts);
    let choosers = if spec.all_pick {
        Choosers::InHand
    } else {
        Choosers::InHandBut(seat)
    };
    let sub = SubGame::new(
        game,
        states,
        &weights,
        Some(Limited {
            rule: spec.rule,
            choosers,
            table: bp.table.clone().expect("a leaf table"),
        }),
    );
    let t = Instant::now();
    let r1 = unsafe_solve(&sub, setup.iterations).swap_remove(seat);
    let r1_ms = t.elapsed().as_secs_f64() * 1e3;
    let sigma1 = Patched::new(sigma0, r1.clone());
    let ev0 = start_values(game, sigma0, &starts);
    let a_s = activation(game, sigma0, &starts, &ev0, seat);
    let tax = theta(game, &starts);
    let exact1 = certificate(game, &sigma1, &starts, &ev0, seat, a_s, &bp.base.a, tax);
    let sub_st = sub_starts(&sub, &starts);
    let bp_picks = WithPicks::blueprint_picks(sigma0);
    let ev0_dl = start_values(&sub, &bp_picks, &sub_st);
    let a_s_dl = activation(&sub, &bp_picks, &sub_st, &ev0_dl, seat);
    let local1 = certificate(
        &sub,
        &WithPicks::blueprint_picks(&sigma1),
        &sub_st,
        &ev0_dl,
        seat,
        a_s_dl,
        &bp.base.a,
        tax,
    );
    let keep1 = local1.b_nc <= TAU + EPS;

    // Round 2, ungated: every start re-solved on round 1 as the agent plays it.
    let steps = round2(game, setup, &sigma1, seat, round2_roots);
    let all = merged(std::iter::once(&r1).chain(steps.iter().map(|s| &s.update)));
    let agent = Gains::of(game, &Patched::new(sigma0, all));

    // Gated: round 1 kept only if its local certificate is within tau; round 2 then re-solved
    // on round 1 as the gated agent plays it, each start kept only if its certificate is.
    let gated_steps = if keep1 {
        None
    } else {
        Some(round2(game, setup, sigma0, seat, round2_roots))
    };
    let g_steps = gated_steps.as_ref().unwrap_or(&steps);
    let kept: Vec<&Step> = g_steps
        .iter()
        .filter(|s| s.cert.b_nc <= TAU + EPS)
        .collect();
    let empty = Overrides::default();
    let gated_all = merged(
        std::iter::once(if keep1 { &r1 } else { &empty }).chain(kept.iter().map(|s| &s.update)),
    );
    let gated = Gains::of(game, &Patched::new(sigma0, gated_all));

    let sum_r2: f64 = steps.iter().map(|s| s.cert.b_nc).sum();
    let largest = steps
        .iter()
        .map(|s| s.cert.b_nc)
        .fold(f64::NEG_INFINITY, f64::max);
    json!({
        "game": setup.label, "blueprint": bp.name, "seat": seat,
        "blueprint_gains": gains_json(&bp.base),
        "agent": gains_json(&agent),
        "gated": gains_json(&gated),
        "round1": {
            "keys": r1.len(), "solve_ms": r1_ms,
            "local_b_nc": local1.b_nc, "exact_b_nc": exact1.b_nc,
            "local_m": local1.m, "exact_m": exact1.m,
            "g": exact1.g, "kept": keep1,
        },
        "round2": {
            "steps": steps.len(),
            "sum_b_nc": sum_r2,
            "largest_b_nc": if steps.is_empty() { Value::Null } else { json!(largest) },
            "sum_g_seat": steps.iter().map(|s| s.cert.g[seat]).sum::<f64>(),
            "solve_ms": steps.iter().map(|s| s.solve_ms).sum::<f64>(),
            "gated_steps": g_steps.len(),
            "gated_kept": kept.len(),
            "gated_resolved": gated_steps.is_some(),
        },
        "bound_local": local1.b_nc + sum_r2,
        "bound_exact": exact1.b_nc + sum_r2,
        "seconds": t0.elapsed().as_secs_f64(),
    })
}

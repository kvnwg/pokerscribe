//! The runs Phase 7 is made of, shared by the `search` commands and the plan job
//! ([`crate::plan_job`]): a match of the search agent in the arena, LBR against an agent,
//! and the decision-time bench.

use std::sync::Arc;
use std::time::Instant;

use abstract_game::Bucketer;
use arena::{run_match, MatchConfig, MatchReport};
use blueprint::play::Blueprint;
use blueprint::{lbr_match, Deals};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Card, Config, Deal, Rake, State, Street};
use serde_json::{json, Map, Value};

use crate::cards::mix;
use crate::play::{answering_strategy_agent, strategy_agent};
use crate::SearchAgent;

/// A shared strategy, as the arena and LBR take one.
pub struct Dyn(pub Arc<dyn Strategy + Send + Sync>);

impl Strategy for Dyn {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out)
    }
    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: nlhe::Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        self.0.action_prob_for_range(public, action, hands, out)
    }
}

/// One side of a match: its name, its strategy, and whether it answers AIVAT (what it would
/// play at situations the hand didn't reach, [`answering_strategy_agent`]). The blueprint
/// does; the search agent doesn't, as each answer would be a search.
pub struct Side<'a> {
    pub name: &'a str,
    pub strategy: Arc<dyn Strategy + Send + Sync>,
    pub answers: bool,
}

/// `deals` duplicate deals (each played twice, the seats swapped) scored by all-in equity,
/// and by AIVAT at the arena's defaults beside it (each result's `aivat`), between `a` and
/// `b` under their names, at `stack` chips (blinds 50 and 100). `threads` 0 plays on every
/// thread of the current pool.
pub fn head_to_head(
    a: Side<'_>,
    b: Side<'_>,
    stack: u32,
    deals: u64,
    seed: u64,
    threads: usize,
) -> Result<MatchReport, String> {
    head_to_head_with(a, b, stack, deals, seed, threads, false)
}

/// [`head_to_head`], with `shared_randomness` the arena's option: both plays of a deal draw
/// the same random numbers seat by seat, so two agents that play alike make the same draws
/// in the same spot and the duplicate pair cancels where they agree (for two close
/// versions of one agent).
pub fn head_to_head_with(
    a: Side<'_>,
    b: Side<'_>,
    stack: u32,
    deals: u64,
    seed: u64,
    threads: usize,
    shared_randomness: bool,
) -> Result<MatchReport, String> {
    head_to_head_raked(
        a,
        b,
        stack,
        deals,
        seed,
        threads,
        shared_randomness,
        format::Rake::NONE,
    )
}

/// [`head_to_head_with`] at a raked table (Phase 10): the house takes `rake` from each hand,
/// and the report has the rake paid beside the results, which are after it. With
/// [`format::Rake::NONE`] it is [`head_to_head_with`].
#[allow(clippy::too_many_arguments)]
pub fn head_to_head_raked(
    a: Side<'_>,
    b: Side<'_>,
    stack: u32,
    deals: u64,
    seed: u64,
    threads: usize,
    shared_randomness: bool,
    rake: format::Rake,
) -> Result<MatchReport, String> {
    head_to_head_scored(
        a,
        b,
        stack,
        deals,
        seed,
        threads,
        shared_randomness,
        rake,
        true,
    )
}

/// [`head_to_head_raked`], with AIVAT beside the main figure only when `aivat` (`search
/// match --aivat off`): without it the report's `aivat` entries are `null`, every other
/// figure is the same to the bit, and the match takes less time (docs/research/runs/speed/).
#[allow(clippy::too_many_arguments)]
pub fn head_to_head_scored(
    a: Side<'_>,
    b: Side<'_>,
    stack: u32,
    deals: u64,
    seed: u64,
    threads: usize,
    shared_randomness: bool,
    rake: format::Rake,
    aivat: bool,
) -> Result<MatchReport, String> {
    let mut config = heads_up(stack, deals, seed, threads);
    config.shared_randomness = shared_randomness;
    config.rake = rake;
    if !aivat {
        config.aivat = None;
    }
    play(a, b, &config)
}

/// [`head_to_head`] with `block` deals a block (the arena's [`MatchConfig::block`];
/// [`head_to_head`] plays 32). A thread plays one block at a time, so `deals` keep at most
/// `deals / block` threads busy: with agents that each search on one thread, as the
/// harvest's does (`flop_parallel` off, `crate::valuedata`), a chunk of 250 deals in blocks
/// of 32 uses 8 threads. Every hand and decision is the same whatever the block; the
/// report's sums differ in their last bits.
pub fn head_to_head_in_blocks(
    a: Side<'_>,
    b: Side<'_>,
    stack: u32,
    deals: u64,
    seed: u64,
    threads: usize,
    block: u64,
) -> Result<MatchReport, String> {
    let config = heads_up(stack, deals, seed, threads).with_block(block);
    play(a, b, &config)
}

/// [`head_to_head`]'s match: duplicate, all-in equity, AIVAT beside it.
fn heads_up(stack: u32, deals: u64, seed: u64, threads: usize) -> MatchConfig {
    let mut config = MatchConfig::heads_up(deals, seed).with_aivat();
    config.stack = stack;
    config.threads = threads;
    config
}

fn play(a: Side<'_>, b: Side<'_>, config: &MatchConfig) -> Result<MatchReport, String> {
    let seat = |s: Side<'_>| {
        let strategy = Arc::new(Dyn(s.strategy));
        if s.answers {
            answering_strategy_agent(s.name, strategy)
        } else {
            strategy_agent(s.name, strategy)
        }
    };
    let agents = [seat(a), seat(b)];
    run_match(config, &agents).map_err(|e| e.to_string())
}

/// LBR (`setting`, such as `fcpa14` or `b56_14`) against `agent` for `hands` hands from
/// `seed`, on every thread of the current pool: the deals (both seats of each) and a
/// summary. With `searcher` (the same agent, its records kept) the summary counts its
/// solves and re-solves by street.
pub fn lbr_run<B: Bucketer + Sync + Send>(
    name: &str,
    agent: Arc<dyn Strategy + Send + Sync>,
    searcher: Option<&SearchAgent<B>>,
    setting: &str,
    stack: u32,
    hands: u64,
    seed: u64,
) -> Result<(Deals, Value), String> {
    lbr_run_raked(
        name,
        agent,
        searcher,
        setting,
        stack,
        hands,
        seed,
        Rake::NONE,
    )
}

/// [`lbr_run`] at a raked table (Phase 10): the house takes `rake` (in chips, at blinds 50
/// and 100) from each hand, what LBR wins is after it, and LBR's values count it. The
/// summary then names the rake. With [`Rake::NONE`] it is [`lbr_run`].
#[allow(clippy::too_many_arguments)]
pub fn lbr_run_raked<B: Bucketer + Sync + Send>(
    name: &str,
    agent: Arc<dyn Strategy + Send + Sync>,
    searcher: Option<&SearchAgent<B>>,
    setting: &str,
    stack: u32,
    hands: u64,
    seed: u64,
    rake: Rake,
) -> Result<(Deals, Value), String> {
    let (paper, lbr_config) = blueprint::gate::lbr_setting(setting)
        .ok_or_else(|| format!("no LBR setting {setting:?}"))?;
    if !rake.is_valid() {
        return Err(format!("the rake {rake:?} is not a share of the pot"));
    }
    let table = lbr::MatchConfig {
        stack,
        rake,
        ..lbr::MatchConfig::acpc(hands, seed)
    };
    let t0 = Instant::now();
    let deals = lbr_match(&Dyn(agent), &lbr_config, &table);
    let seconds = t0.elapsed().as_secs_f64();
    let r = deals.result();
    let solves = match searcher {
        Some(a) => solves_by_street(&a.take_records()),
        None => Map::new(),
    };
    let mut summary = json!({"agent": name, "setting": setting, "paper": paper, "hands": r.hands,
                         "seed": seed, "lbr_bb_per_100": r.bb_per_100, "se": r.std_err,
                         "seconds": seconds, "solves": solves});
    if !rake.is_none() {
        summary["rake"] = json!({"basis_points": rake.basis_points, "cap": rake.cap,
                                 "no_flop_no_drop": rake.no_flop_no_drop});
    }
    Ok((deals, summary))
}

/// Solves and re-solves by street, with their times: the flop, turn and river always, the
/// preflop when there was a preflop solve (the preflop search on).
pub fn solves_by_street(records: &[crate::SolveRecord]) -> Map<String, Value> {
    let mut solves = Map::new();
    for street in [Street::Preflop, Street::Flop, Street::Turn, Street::River] {
        let of: Vec<_> = records.iter().filter(|r| r.street == street).collect();
        if street == Street::Preflop && of.is_empty() {
            continue;
        }
        let mut ms: Vec<f64> = of.iter().map(|r| r.ms).collect();
        let mut entry = json!({"solves": of.len(), "resolves": of.iter().filter(|r| r.resolve).count(),
               "solve_ms_p50": percentile(&mut ms, 0.5), "solve_ms_p95": percentile(&mut ms, 0.95),
               "solve_ms_max": percentile(&mut ms, 1.0)});
        if street == Street::Preflop {
            let n = of.len() as f64;
            entry["mean_iterations"] =
                json!(of.iter().map(|r| r.iterations as f64).sum::<f64>() / n);
            entry["mean_exploitability"] =
                json!(of.iter().map(|r| r.exploitability).sum::<f64>() / n);
        }
        // At a raked table (Phase 10) every street reports the solves' stop, NashConv / 2,
        // and the raw NashConv beside it, both as shares of the pot. Without a rake the
        // entries are as before.
        if !of.is_empty() && of.iter().any(|r| r.raked) {
            let n = of.len() as f64;
            entry["mean_exploitability"] =
                json!(of.iter().map(|r| r.exploitability).sum::<f64>() / n);
            entry["mean_nash_conv"] = json!(of.iter().map(|r| r.nash_conv).sum::<f64>() / n);
        }
        solves.insert(street_name(street).into(), entry);
    }
    solves
}

/// LBR's result against `a` minus its result against `b`, deal by deal (the same deals).
pub fn compare(a: &Deals, b: &Deals) -> Result<Value, String> {
    let (diff, se) = a.minus(b)?;
    let (ra, rb) = (a.result(), b.result());
    Ok(json!({"a_bb_per_100": ra.bb_per_100, "a_se": ra.std_err,
              "b_bb_per_100": rb.bb_per_100, "b_se": rb.std_err, "a_minus_b": diff, "se": se,
              "z": if se > 0.0 { diff / se } else { 0.0 }}))
}

/// Whether `bp` may play a job's hands, which are played without a rake or an ante (the
/// plan job's matches and LBR, the value data job's searches and matches): a blueprint
/// trained with either is refused, with the reason (Phase 10, `blueprint::check_rake` and
/// `blueprint::check_ante`, never asked).
pub fn check_plain_table<B: Bucketer>(bp: &Blueprint<B>) -> Result<(), String> {
    let config = bp.game().config();
    blueprint::check_rake(&config.rake, &Rake::NONE, false)
        .and_then(|()| blueprint::check_ante(config.ante, 0, false))
        .map_err(|e| format!("its hands are played without a rake or an ante: {e}"))
}

/// Plays `hands` hands of the search agent (seat 0) against its blueprint, the button
/// alternating, calling `look` after every decision of the search agent with its time in
/// ms. Returns the search agent's chips won and its decisions.
pub fn play_hands<B: Bucketer + Sync + Send>(
    agent: &SearchAgent<B>,
    hands: u64,
    seed: u64,
    look: impl FnMut(&State, usize, f64),
) -> (f64, u64) {
    play_hands_against(agent, &*agent.bp, hands, seed, look)
}

/// [`play_hands`] with `opponent` in the other seat instead of the blueprint (the same
/// cards and draws). The hands are played without a rake or an ante, so an agent that
/// searches at a rake is refused (Phase 10): [`head_to_head_raked`] plays at one.
pub fn play_hands_against<B: Bucketer + Sync + Send>(
    agent: &SearchAgent<B>,
    opponent: &dyn Strategy,
    hands: u64,
    seed: u64,
    mut look: impl FnMut(&State, usize, f64),
) -> (f64, u64) {
    assert!(
        agent.settings.rake.is_none(),
        "these hands are played without a rake, and the agent searches at one: \
         head_to_head_raked plays at a rake"
    );
    let bp: &Blueprint<B> = &agent.bp;
    let c = bp.game().config();
    let mut won = 0.0;
    let mut decisions = 0;
    for h in 0..hands {
        let s = mix(seed ^ mix(h));
        let config = Config::new(
            &[c.stack, c.stack],
            c.small_blind,
            c.big_blind,
            0,
            (h % 2) as usize,
        )
        .unwrap();
        let mut cards: Vec<Card> = (0..52).collect();
        let mut x = s;
        for i in 0..9 {
            x = mix(x.wrapping_add(i as u64 + 1));
            let j = i + (x % (52 - i as u64)) as usize;
            cards.swap(i, j);
        }
        let deal = Deal::new(
            &[[cards[0], cards[1]], [cards[2], cards[3]]],
            [cards[4], cards[5], cards[6], cards[7], cards[8]],
        )
        .unwrap();
        let mut state = State::new(&config, deal).unwrap();
        let mut probs = ActionProbs::new();
        let mut step = 0u64;
        while !state.is_terminal() {
            let seat = state.current_player().unwrap();
            let public = PublicState::new(&state);
            let hole = state.hole_cards(seat);
            probs.clear();
            if seat == 0 {
                let t0 = Instant::now();
                agent.action_probs(&public, hole, &mut probs);
                let ms = t0.elapsed().as_secs_f64() * 1000.0;
                look(&state, seat, ms);
                decisions += 1;
            } else {
                opponent.action_probs(&public, hole, &mut probs);
            }
            step += 1;
            let u = (mix(s ^ (step << 8)) >> 11) as f64 / (1u64 << 53) as f64;
            let a = probs.sample(u).expect("some action");
            state.apply(a).expect("a legal action");
        }
        let payouts = state.payouts(&lbr::EvalRanker).expect("the hand is over");
        won += payouts[0] as f64;
    }
    (won, decisions)
}

/// The value at share `p` of the sorted values (`p` 1 the largest); NaN for none.
pub fn percentile(v: &mut [f64], p: f64) -> f64 {
    if v.is_empty() {
        return f64::NAN;
    }
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let i = ((v.len() as f64 - 1.0) * p).round() as usize;
    v[i]
}

pub fn street_name(s: Street) -> &'static str {
    match s {
        Street::Preflop => "preflop",
        Street::Flop => "flop",
        Street::Turn => "turn",
        Street::River => "river",
    }
}

/// Decision time per street: `hands` hands of `agent` against its blueprint
/// ([`play_hands`]), one decision at a time, on the current pool. The agent's records are
/// kept for the run (its solves' times, iterations and sizes).
pub fn bench<B: Bucketer + Sync + Send>(
    agent: &mut SearchAgent<B>,
    hands: u64,
    seed: u64,
) -> Value {
    bench_against(agent, None, hands, seed)
}

/// [`bench`] against `opponent` instead of the blueprint (`None`: the blueprint): an opponent
/// that raises off the menu before the flop, to time the preflop search.
pub fn bench_against<B: Bucketer + Sync + Send>(
    agent: &mut SearchAgent<B>,
    opponent: Option<&dyn Strategy>,
    hands: u64,
    seed: u64,
) -> Value {
    agent.keep_records = true;
    let mut by_street: std::collections::HashMap<&'static str, Vec<f64>> = Default::default();
    let t0 = Instant::now();
    let bp = Arc::clone(&agent.bp);
    let opponent: &dyn Strategy = opponent.unwrap_or(&*bp);
    let (_, decisions) = play_hands_against(agent, opponent, hands, seed, |state, _, ms| {
        by_street
            .entry(street_name(state.street()))
            .or_default()
            .push(ms);
    });
    let records = agent.take_records();
    let mut out = Map::new();
    for s in ["preflop", "flop", "turn", "river"] {
        let mut v = by_street.remove(s).unwrap_or_default();
        let n = v.len();
        let (p50, p95, max) = (
            percentile(&mut v, 0.5),
            percentile(&mut v, 0.95),
            percentile(&mut v, 1.0),
        );
        let of: Vec<_> = records
            .iter()
            .filter(|r| street_name(r.street) == s)
            .collect();
        let mut solves: Vec<f64> = of.iter().map(|r| r.ms).collect();
        let (s50, s95, smax) = (
            percentile(&mut solves, 0.5),
            percentile(&mut solves, 0.95),
            percentile(&mut solves, 1.0),
        );
        let mean = |f: &dyn Fn(&crate::SolveRecord) -> f64| {
            if of.is_empty() {
                f64::NAN
            } else {
                of.iter().map(|r| f(r)).sum::<f64>() / of.len() as f64
            }
        };
        out.insert(
            s.into(),
            json!({"decisions": n, "decision_ms_p50": p50, "decision_ms_p95": p95, "decision_ms_max": max,
                   "solves": of.len(), "resolves": of.iter().filter(|r| r.resolve).count(),
                   "solve_ms_p50": s50, "solve_ms_p95": s95, "solve_ms_max": smax,
                   "mean_iterations": mean(&|r| r.iterations as f64),
                   "mean_exploitability": mean(&|r| r.exploitability),
                   "mean_combos": mean(&|r| (r.combos[0] + r.combos[1]) as f64 / 2.0),
                   "mean_solver_nodes": mean(&|r| r.solver_nodes as f64)}),
        );
    }
    out.insert("hands".into(), json!(hands));
    out.insert("seed".into(), json!(seed));
    out.insert("decisions".into(), json!(decisions));
    out.insert("threads".into(), json!(rayon::current_num_threads()));
    out.insert("seconds".into(), json!(t0.elapsed().as_secs_f64()));
    // How the leaf tables are held and what they take, and the process's peak memory.
    out.insert(
        "leaf_values".into(),
        json!(agent.settings.leaf_values.name()),
    );
    out.insert("method".into(), method_json(agent.settings.method));
    out.insert("precision".into(), json!(agent.settings.precision.name()));
    out.insert(
        "leaf_value_bytes".into(),
        json!(agent.leaf.as_ref().map(|t| t.value_bytes())),
    );
    out.insert(
        "peak_resident_bytes".into(),
        json!(blueprint::peak_resident_bytes()),
    );
    Value::Object(out)
}

/// The turn and river solves' update rule, as the reports give it.
pub fn method_json(m: subgame::Method) -> Value {
    json!({"family": m.family(), "alpha": m.alpha, "beta": m.beta, "gamma": m.gamma})
}

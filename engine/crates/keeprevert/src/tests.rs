//! The crate's checks (pre-registration, section 9, step 2): the paper's hand-worked examples,
//! Theorem 1 and Corollaries 1 to 4 on random small three-player games, the exact walks
//! against `cfr::eval`, and the depth-limited game's leaf values.

use std::collections::HashMap;

use cfr::table::KeyMap;
use cfr::{
    best_response_value, child, expected_values, nash_conv, Cfr, Game, InfoKey, Node, Policy, Rng,
    Solver, TabularPolicy, Variant,
};
use toygames::{Kuhn, Leduc};

use crate::blueprint::{kuhn_abstraction, leduc_abstraction, lift, train, Abstracted, NAMES};
use crate::cert::{activation, certificate, entry_sets, rho, start_values, theta, Cert, Start};
use crate::exact::Gains;
use crate::policy::{biased, mix_uniform, Patched, WithPicks};
use crate::resolve::{best_response_update, root_weights, unsafe_solve, Overrides, PRUNE};
use crate::roots::{kuhn_roots, leduc_roots, RootKind};
use crate::run::{root_task, starts_of, sub_starts, DlSpec, Prepared, Setup};
use crate::sub::{
    inner_keys, Choosers, LeafRule, LeafTable, Limited, SubGame, BIAS, CONTINUATIONS,
};
use crate::toy::{PubSeq, Toy};
use crate::tree::{
    example1, example2, example3_leak, example3_self_harm, random_game, Kind, TreeGame,
};
use crate::walk::{entries, restricted_br, values};

const TOL: f64 = 1e-9;

fn policy(sets: &[(InfoKey, usize, &[f64])]) -> TabularPolicy {
    let mut p = TabularPolicy::new();
    for (k, player, probs) in sets {
        p.insert(*k, *player, probs);
    }
    p
}

fn update(sets: &[(InfoKey, &[f64])]) -> Overrides {
    sets.iter().map(|(k, p)| (*k, p.to_vec())).collect()
}

/// Everything about one update: the truth before and after and the certificate.
struct Case {
    starts: Vec<Start<usize>>,
    ev0: Vec<Vec<f64>>,
    before: Gains,
    after: Gains,
    cert: Cert,
}

fn case(game: &TreeGame, sigma0: &TabularPolicy, root: PubSeq, i: usize, o: Overrides) -> Case {
    let starts = starts_of(game, &entries(game, sigma0, &root));
    let ev0 = start_values(game, sigma0, &starts);
    let before = Gains::of(game, sigma0);
    let a_s = activation(game, sigma0, &starts, &ev0, i);
    let tax = theta(game, &starts);
    let sigma1 = Patched::new(sigma0, o);
    let after = Gains::of(game, &sigma1);
    let cert = certificate(game, &sigma1, &starts, &ev0, i, a_s, &before.a, tax);
    Case {
        starts,
        ev0,
        before,
        after,
        cert,
    }
}

fn close(a: f64, b: f64) -> bool {
    (a - b).abs() < TOL
}

#[test]
fn example1_activation() {
    // i = 0, j = 1. Blueprint (a', enter); the resolver delivers a.
    let g = example1();
    let s0 = policy(&[(1, 1, &[0.0, 1.0]), (2, 0, &[1.0, 0.0])]);
    let c = case(
        &g,
        &s0,
        PubSeq::from_tokens(&[1]),
        0,
        update(&[(2, &[0.0, 1.0])]),
    );
    let sets = entry_sets(
        &g,
        &Patched::new(&s0, update(&[(2, &[0.0, 1.0])])),
        &c.starts,
        &c.ev0,
        1,
    );
    let j = &sets[&0];
    assert!(close(j.mass, 1.0));
    assert!(close(j.base / j.mass, 0.0), "CFV_j = 0");
    assert!(close(j.sbv, -1.0), "SBV_j = -1");
    assert!(close(j.margin(), 1.0), "margin +1");
    assert!(close(c.cert.a_s, 1.0) && close(c.cert.eps, 0.0));
    assert!(close(c.before.gap(), 1.0) && close(c.after.gap(), 2.0));
    assert!(close(c.before.a[0], 1.0) && close(c.after.a[0], 0.0));
    assert!(close(c.before.a[1], 1.0) && close(c.after.a[1], 2.0));
    assert!(close(c.before.nash_conv(), 2.0) && close(c.after.nash_conv(), 2.0));
    assert!(close(c.cert.m.iter().sum(), 0.0));
    // Delta Gap = A_S_i = 1, attained by Theorem 1 (iii); NashConv unchanged, B_NC = 0.
    assert!(close(c.cert.b_thm, 1.0));
    assert!(close(c.cert.b_nc, 0.0));
}

#[test]
fn example2_cross_opponent_transfer() {
    // i = 0, j = 1, k = 2. Blueprint (a', stay); the resolver delivers a.
    let g = example2();
    let s0 = policy(&[(1, 0, &[1.0, 0.0]), (2, 1, &[1.0, 0.0])]);
    let o = update(&[(1, &[0.0, 1.0])]);
    let c = case(&g, &s0, PubSeq::EMPTY, 0, o.clone());
    let s1 = Patched::new(&s0, o);
    let j = &entry_sets(&g, &s1, &c.starts, &c.ev0, 1)[&0];
    let k = &entry_sets(&g, &s1, &c.starts, &c.ev0, 2)[&0];
    assert!(close(j.margin(), 0.0), "the victim's margin is silent");
    assert!(close(k.margin(), -1.0), "the beneficiary's margin is -1");
    assert!(close(c.cert.m[1], 0.0) && close(c.cert.m[2], 1.0));
    assert!(close(c.cert.eps, 0.0) && close(c.cert.a_s, 0.0));
    assert!(close(c.before.gap(), 0.0) && close(c.after.gap(), 1.0));
    assert!(close(c.after.a[1], 1.0));
    // Delta Gap = 1 = sum_q M_q.
    assert!(close(c.cert.b_thm, 1.0));
    assert!(close(c.cert.b_nc, 1.0));
    assert!(close(c.after.nash_conv() - c.before.nash_conv(), 1.0));
}

#[test]
fn example3_leak_case() {
    let g = example3_leak();
    let s0 = policy(&[(1, 1, &[0.0, 1.0]), (2, 0, &[1.0, 0.0])]);
    let c = case(
        &g,
        &s0,
        PubSeq::from_tokens(&[1]),
        0,
        update(&[(2, &[0.0, 1.0])]),
    );
    assert!(close(c.cert.a_s, 0.0) && close(c.cert.eps, 0.0));
    assert!(close(c.cert.min_margin, 1.0), "margin +1");
    assert!(close(c.cert.m[1], 0.0));
    assert!(close(c.after.gap() - c.before.gap(), 1.0));
    assert!(close(c.after.a[1], 1.0));
    // zeta_S = 1/2, rho_S = 1: Theta = 1; the realized leak is 1.
    assert!(close(rho(&c.starts), 1.0));
    assert!(close(c.cert.theta, 1.0));
    assert!(close(c.cert.lambda, 1.0));
    assert!(close(c.cert.b_thm, 1.0) && close(c.cert.b_thm_lambda, 1.0));
    assert!(close(c.cert.b_nc, 1.0));
    assert!(close(c.after.nash_conv() - c.before.nash_conv(), 1.0));
}

#[test]
fn example3_self_harm_case() {
    let g = example3_self_harm();
    let s0 = policy(&[(1, 0, &[1.0, 0.0])]);
    let c = case(&g, &s0, PubSeq::EMPTY, 0, update(&[(1, &[0.0, 1.0])]));
    assert!(close(c.cert.a_s, 0.0));
    assert!(close(c.cert.eps, 1.0));
    assert!(close(c.cert.m[1], 1.0), "M_j = 1 (W 1, CFV -1, SBV 0)");
    assert!(close(c.after.gap() - c.before.gap(), 1.0));
    assert!(close(c.after.a[0], 1.0));
    // Delta Gap = eps_i: the other branch of Theorem 1 (iii)'s maximum.
    assert!(close(c.cert.b_thm, 1.0));
    assert!(close(c.cert.theta, 0.0) && close(c.cert.lambda, 0.0));
}

fn tree_sizes(g: &TreeGame) -> HashMap<InfoKey, (usize, usize)> {
    let mut out = HashMap::new();
    for n in &g.nodes {
        if let Kind::Player {
            player,
            key,
            children,
        } = &n.kind
        {
            out.insert(*key, (*player, children.len()));
        }
    }
    out
}

fn random_probs(rng: &mut Rng, k: usize) -> Vec<f64> {
    let mut p = vec![0.0; k];
    if rng.next_f64() < 0.3 {
        p[rng.below(k)] = 1.0;
    } else {
        for x in p.iter_mut() {
            *x = if rng.next_f64() < 0.15 {
                0.0
            } else {
                rng.next_f64()
            };
        }
        let t: f64 = p.iter().sum();
        if t == 0.0 {
            p[0] = 1.0;
        } else {
            p.iter_mut().for_each(|x| *x /= t);
        }
    }
    p
}

/// Theorem 1 (i) to (iii) and Corollaries 1 to 4 on random three-player games, zero-sum and
/// general-sum, for random updates and for the best-response resolver's.
#[test]
fn theorem_on_random_games() {
    let mut rng = Rng::new(20261218);
    let (mut checked, mut rises, mut taxed) = (0, 0, 0);
    for round in 0..160 {
        let zero_sum = round % 2 == 0;
        let g = random_game(&mut rng, 3, 2, 4, zero_sum);
        let sizes = tree_sizes(&g);
        let mut s0 = TabularPolicy::new();
        let mut keys: Vec<_> = sizes.iter().collect();
        keys.sort();
        for (k, (p, n)) in keys {
            s0.insert(*k, *p, &random_probs(&mut rng, *n));
        }
        let before = Gains::of(&g, &s0);
        for (root, _) in crate::roots::decision_states(&g) {
            let ents = entries(&g, &s0, &root);
            let starts = starts_of(&g, &ents);
            if rho(&starts) <= 0.0 {
                continue;
            }
            let states: Vec<usize> = ents.iter().map(|e| e.state).collect();
            let w = vec![1.0; states.len()];
            let full = SubGame::new(&g, states, &w, None);
            let ev0 = start_values(&g, &s0, &starts);
            let tax = theta(&g, &starts);
            if zero_sum {
                assert!(tax.abs() < TOL);
            }
            for i in 0..3 {
                let own = inner_keys(&full, i);
                if own.is_empty() {
                    continue;
                }
                let a_s = activation(&g, &s0, &starts, &ev0, i);
                let mut own: Vec<_> = own.keys().copied().collect();
                own.sort();
                let random: Overrides = own
                    .iter()
                    .map(|k| (*k, random_probs(&mut rng, sizes[k].1)))
                    .collect();
                let br = best_response_update(&g, &s0, &starts, i, |_| true);
                for (which, o) in [("random", random), ("br", br)] {
                    let s1 = Patched::new(&s0, o);
                    let after = Gains::of(&g, &s1);
                    let c = certificate(&g, &s1, &starts, &ev0, i, a_s, &before.a, tax);
                    let ctx = format!(
                        "round {round} root {:?} resolver {i} {which}",
                        root.tokens()
                    );
                    // The realized gains match the full game's.
                    for p in 0..3 {
                        assert!((c.g[p] - (after.ev[p] - before.ev[p])).abs() < TOL, "{ctx}");
                    }
                    if which == "br" {
                        assert!(
                            c.eps.abs() < TOL,
                            "the BR resolver has no solve error: {ctx}"
                        );
                    }
                    let sum_m: f64 = c.m.iter().sum();
                    // (i) an identity.
                    let di = after.a[i] - before.a[i];
                    assert!((di - (c.eps - c.a_s)).abs() < TOL, "(i): {ctx}");
                    // (ii) for every opponent, with Theta and with Lambda.
                    for j in (0..3).filter(|&j| j != i) {
                        let dj = after.a[j] - before.a[j];
                        assert!(dj <= c.a_s - c.eps + sum_m + c.theta + TOL, "(ii): {ctx}");
                        assert!(
                            dj <= c.a_s - c.eps + sum_m + c.lambda + TOL,
                            "(ii) Lambda: {ctx}"
                        );
                    }
                    let dgap = after.gap() - before.gap();
                    let dnc = after.nash_conv() - before.nash_conv();
                    assert!(dgap <= c.b_thm + TOL, "(iii): {ctx}");
                    assert!(dgap <= c.b_thm_lambda + TOL, "Corollary 1: {ctx}");
                    assert!(c.lambda.abs() <= c.theta + TOL, "Lemma 2: {ctx}");
                    assert!(dgap <= c.b_dir + TOL, "Corollary 2: {ctx}");
                    assert!(
                        c.b_dir <= c.b_thm_lambda + TOL,
                        "B_dir under Corollary 1: {ctx}"
                    );
                    assert!(dgap <= c.b_cache + TOL, "Corollary 3: {ctx}");
                    assert!(c.b_cache <= c.b_dir + TOL, "B_cache under B_dir: {ctx}");
                    assert!(dnc <= c.b_nc + TOL, "Corollary 4: {ctx}");
                    assert!(
                        c.b_nc <= c.b_nc_theta + TOL,
                        "Corollary 4 with Theta: {ctx}"
                    );
                    checked += 1;
                    if dgap > 1e-6 {
                        rises += 1;
                    }
                    if c.theta > 1e-6 {
                        taxed += 1;
                    }
                }
            }
        }
    }
    // The checks had something to check.
    assert!(checked > 1000, "{checked} updates");
    assert!(rises > 100, "{rises} rises of Gap");
    assert!(taxed > 300, "{taxed} updates with a tax");
}

fn blueprint<G: Game>(game: G, iterations: u64) -> TabularPolicy {
    let mut cfr = Cfr::new(game, Variant::Vanilla);
    cfr.run(iterations);
    cfr.average_policy()
}

/// The exact walks agree with `cfr::eval`.
#[test]
fn walks_match_cfr_eval() {
    fn check<G: Toy>(game: &G, p: &TabularPolicy)
    where
        G::State: Copy + Send + Sync,
    {
        let root = game.root();
        let v = values(game, p, &root);
        let e = expected_values(game, p);
        for q in 0..game.num_players() {
            assert!((v[q] - e[q]).abs() < TOL);
            let br = restricted_br(game, p, q, &[(root, 1.0)], |_| true);
            assert!((br.values[0] - best_response_value(game, p, q)).abs() < 1e-9);
        }
        // Every hand passes through exactly one public state of the first decision.
        let first = PubSeq::EMPTY;
        let starts = starts_of(game, &entries(game, p, &first));
        assert!((rho(&starts) - 1.0).abs() < TOL);
        // The blueprint's values at the entries average to its expected values.
        let ev0 = start_values(game, p, &starts);
        for q in 0..game.num_players() {
            let x: f64 = starts
                .iter()
                .zip(&ev0)
                .map(|(s, v)| s.weight(None) * v[q])
                .sum();
            assert!((x - e[q]).abs() < 1e-9);
        }
    }
    check(&Kuhn::new(3), &blueprint(Kuhn::new(3), 20));
    check(&Leduc::new(2), &blueprint(Leduc::new(2), 20));
    // The mass of all public states one action deep sums to one in Kuhn.
    let k = Kuhn::new(3);
    let p = blueprint(Kuhn::new(3), 20);
    let total: f64 = [0u8, 1]
        .iter()
        .map(|&t| rho(&starts_of(&k, &entries(&k, &p, &PubSeq::from_tokens(&[t])))))
        .sum();
    assert!((total - 1.0).abs() < TOL);
}

#[test]
fn roots_are_the_registered_ones() {
    let kuhn2: Vec<String> = kuhn_roots(&Kuhn::new(2))
        .iter()
        .map(|(p, _)| Kuhn::new(2).name(p))
        .collect();
    assert_eq!(kuhn2.len(), 4);
    for r in ["-", "p", "b", "pb"] {
        assert!(kuhn2.contains(&r.to_string()), "{r}");
    }
    let l3 = Leduc::new(3);
    let roots = leduc_roots(&l3, Some(2));
    assert!(roots
        .iter()
        .any(|(p, k)| p.is_empty() && *k == RootKind::R1));
    for (p, k) in &roots {
        let toks = p.tokens();
        match k {
            RootKind::R1 => {
                assert!(!toks.contains(&3));
                assert!(
                    toks.iter().filter(|&&t| t == 2).count() < 2,
                    "{}",
                    l3.name(p)
                );
            }
            RootKind::R2 => assert!(toks.contains(&3) && *toks.last().unwrap() >= 4),
            RootKind::Kuhn => unreachable!(),
        }
    }
}

#[test]
fn abstractions_merge_the_registered_cards() {
    // Kuhn: card 0 (bits 4..8) seen as card 1.
    let key = 2 | 3 << 8; // card 0
    assert_eq!(kuhn_abstraction(key), 2 | 1 << 4 | 3 << 8);
    assert_eq!(kuhn_abstraction(2 | 2 << 4), 2 | 2 << 4);
    // Leduc with 4 ranks: cards 6, 7 seen as 4, 5; no public card (15) kept.
    let m = leduc_abstraction(4);
    let k = |p: u64, private: u64, public: u64, h: u64| p | private << 2 | public << 6 | h << 10;
    assert_eq!(m(k(1, 7, 15, 9)), k(1, 5, 15, 9));
    assert_eq!(m(k(1, 6, 7, 9)), k(1, 4, 5, 9));
    assert_eq!(m(k(2, 3, 4, 9)), k(2, 3, 4, 9));
    // The lifted policy plays the bucket's probabilities.
    let game = Kuhn::new(2);
    let abs = Abstracted {
        inner: Kuhn::new(2),
        map: Box::new(kuhn_abstraction),
    };
    let mut cfr = Cfr::new(abs, Variant::Vanilla);
    cfr.run(50);
    let ap = cfr.average_policy();
    let lifted = lift(&game, &kuhn_abstraction, &ap);
    let (mut a, mut b) = (vec![0.0; 2], vec![0.0; 2]);
    lifted.action_probs(0, &mut a);
    lifted.action_probs(1 << 4, &mut b);
    assert_eq!(a, b, "cards 0 and 1 play alike");
}

#[test]
fn blueprints_train() {
    let bps = train(|| Kuhn::new(2), Box::new(kuhn_abstraction), [1, 2], None);
    let names: Vec<_> = bps.iter().map(|b| b.name).collect();
    assert_eq!(names, NAMES.to_vec());
    let nc: HashMap<_, _> = bps
        .iter()
        .map(|b| (b.name, nash_conv(&Kuhn::new(2), &b.policy)))
        .collect();
    assert!(nc["cfr1000"] < nc["cfr10"]);
    assert!(nc["mix20"] > nc["cfr1000"]);
    let mixed = mix_uniform(&bps[2].policy, 0.2);
    let mut p = vec![0.0; 2];
    mixed.action_probs(0, &mut p);
    assert!(p.iter().all(|&x| x >= 0.1 - TOL));
}

/// Our unsafe re-solve of the whole game is a near-equilibrium, and its pruning drops a start
/// whose card some player holds with under 0.1% of its largest range weight.
#[test]
fn unsafe_solve_converges_and_prunes() {
    let game = Kuhn::new(2);
    let s0 = blueprint(Kuhn::new(2), 10);
    let ents = entries(&game, &s0, &PubSeq::EMPTY);
    let starts = starts_of(&game, &ents);
    let states: Vec<_> = ents.iter().map(|e| e.state).collect();
    let sub = SubGame::new(&game, states, &root_weights(&starts), None);
    let solved = unsafe_solve(&sub, 2000);
    let mut all = Overrides::default();
    for o in &solved {
        all.extend(o.iter().map(|(k, v)| (*k, v.clone())));
    }
    let nc = nash_conv(&game, &Patched::new(&s0, all));
    assert!(nc < 0.01, "NashConv {nc}");
    // Pruning.
    let mk = |reach: Vec<f64>| Start {
        state: (),
        chance: 1.0,
        reach,
        private: vec![0, 0],
    };
    let w = root_weights(&[
        mk(vec![1.0, 1.0]),
        mk(vec![PRUNE * 0.5, 1.0]),
        mk(vec![PRUNE * 2.0, 0.5]),
    ]);
    assert_eq!(w, vec![1.0, 0.0, PRUNE]);
}

/// A continuation's value from a leaf, by a plain walk: every player in `cont` plays the
/// blueprint biased by its continuation, everyone else the blueprint.
fn continuation_value<G: Toy, P: Policy>(
    game: &G,
    p: &P,
    s: &G::State,
    cont: &[usize],
    out_player: usize,
) -> f64
where
    G::State: Copy + Send + Sync,
{
    match game.node(s) {
        Node::Terminal => game.utility(s, out_player),
        Node::Chance => {
            let mut o = Vec::new();
            game.chance_outcomes(s, &mut o);
            o.iter()
                .map(|&(a, q)| {
                    q * continuation_value(game, p, &child(game, s, a), cont, out_player)
                })
                .sum()
        }
        Node::Player(q) => {
            let mut actions = Vec::new();
            game.legal_actions(s, &mut actions);
            let mut base = vec![0.0; actions.len()];
            p.action_probs(game.info_key(s), &mut base);
            let kinds: Vec<usize> = actions.iter().map(|&a| game.kind(s, a)).collect();
            let mut probs = vec![0.0; actions.len()];
            let fav = if cont[q] == 0 {
                None
            } else {
                Some(cont[q] - 1)
            };
            biased(&base, &kinds, fav, BIAS, &mut probs);
            actions
                .iter()
                .zip(&probs)
                .map(|(&a, &x)| {
                    x * continuation_value(game, p, &child(game, s, a), cont, out_player)
                })
                .sum()
        }
    }
}

/// The depth-limited game: its leaf table matches a plain walk of each continuation, and with
/// every pick on the blueprint it values the entries exactly as the real game does.
#[test]
fn depth_limited_game_is_exact_on_the_blueprint() {
    for (players, raises) in [(2usize, None), (3, Some(2))] {
        let game = Leduc::new(players);
        let s0 = blueprint(Leduc::new(players), 3);
        let rule = LeafRule {
            next_card: true,
            raises,
        };
        let ents = entries(&game, &s0, &PubSeq::EMPTY);
        // A third of the deals, to keep the test quick.
        let ents: Vec<_> = ents.into_iter().step_by(3).collect();
        let states: Vec<_> = ents.iter().map(|e| e.state).collect();
        let table = std::sync::Arc::new(LeafTable::build(&game, &s0, rule, &states));
        assert!(!table.values.is_empty());
        // Leaf values against the plain walk, on a sample of leaves and combinations.
        let mut leaves = HashMap::new();
        fn find<G: Toy>(game: &G, rule: LeafRule, s: &G::State, out: &mut HashMap<u128, G::State>)
        where
            G::State: Copy + Send + Sync,
        {
            if rule.is_leaf(game, s) {
                out.insert(game.history_id(s), *s);
                return;
            }
            match game.node(s) {
                Node::Terminal => {}
                Node::Chance => {
                    let mut o = Vec::new();
                    game.chance_outcomes(s, &mut o);
                    for (a, _) in o {
                        find(game, rule, &child(game, s, a), out);
                    }
                }
                Node::Player(_) => {
                    let mut actions = Vec::new();
                    game.legal_actions(s, &mut actions);
                    for a in actions {
                        find(game, rule, &child(game, s, a), out);
                    }
                }
            }
        }
        for s in &states {
            find(&game, rule, s, &mut leaves);
        }
        assert_eq!(leaves.len(), table.values.len());
        let mut ids: Vec<_> = leaves.keys().copied().collect();
        ids.sort();
        let mut rng = Rng::new(7);
        for id in ids.iter().step_by(37) {
            let s = &leaves[id];
            let inhand: Vec<usize> = (0..players).filter(|&p| game.in_hand(s, p)).collect();
            let combos = table.values[id].len();
            assert_eq!(combos, CONTINUATIONS.pow(inhand.len() as u32));
            let combo = rng.below(combos);
            let mut cont = vec![0; players];
            for (d, &p) in inhand.iter().enumerate() {
                cont[p] = (combo / CONTINUATIONS.pow(d as u32)) % CONTINUATIONS;
            }
            for q in 0..players {
                let v = continuation_value(&game, &s0, s, &cont, q);
                assert!((v - table.values[id][combo][q]).abs() < 1e-9);
            }
        }
        // The blueprint's values in the depth-limited game.
        let starts = starts_of(&game, &ents);
        let w = root_weights(&starts);
        for choosers in [Choosers::InHand, Choosers::InHandBut(0)] {
            let sub = SubGame::new(
                &game,
                states.clone(),
                &w,
                Some(Limited {
                    rule,
                    choosers,
                    table: table.clone(),
                }),
            );
            let sub_st = sub_starts(&sub, &starts);
            let exact = start_values(&game, &s0, &starts);
            let dl = start_values(&sub, &WithPicks::blueprint_picks(&s0), &sub_st);
            for (a, b) in exact.iter().zip(&dl) {
                for q in 0..players {
                    assert!((a[q] - b[q]).abs() < 1e-9);
                }
            }
            // The depth-limited game has decisions only before the leaves.
            for p in 0..players {
                for k in inner_keys(&sub, p).keys() {
                    assert_eq!(k & crate::sub::PICK_BIT, 0);
                }
            }
            // A best response in it changes only decisions before the leaves.
            let br = best_response_update(
                &sub,
                &WithPicks::blueprint_picks(&s0),
                &sub_st,
                1,
                SubGame::<Leduc>::is_inner,
            );
            assert!(br.keys().all(|k| k & crate::sub::PICK_BIT == 0));
            // And it solves.
            let o = unsafe_solve(&sub, 5);
            assert!(!o[0].is_empty());
        }
    }
}

/// One root of the run end to end on a control game with a blueprint outside the registered
/// ones: the realized gains match the full game's, and the exact certificate's bounds hold
/// (Theorem 1 and its corollaries are proved for any update confined to the subgame).
#[test]
fn root_task_end_to_end() {
    let game = Leduc::new(2);
    let dl = Some(DlSpec {
        rule: LeafRule {
            next_card: true,
            raises: None,
        },
        all_pick: false,
    });
    let bp = Prepared::new(&game, "test", blueprint(Leduc::new(2), 7), dl);
    let setup = Setup {
        label: "leduc2",
        iterations: 20,
        dl,
    };
    let roots = leduc_roots(&game, None);
    let mut lines = Vec::new();
    for (root, kind) in roots.iter().filter(|(p, _)| p.len() <= 1).take(3) {
        let (summary, l) = root_task(&game, &setup, &bp, *root, *kind);
        assert_eq!(summary["used"], true);
        lines.extend(l);
    }
    let r2 = roots.iter().find(|(_, k)| *k == RootKind::R2).unwrap();
    lines.extend(root_task(&game, &setup, &bp, r2.0, r2.1).1);
    assert!(lines.len() >= 8);
    let mut arms = std::collections::BTreeSet::new();
    for l in &lines {
        arms.insert(l["arm"].as_str().unwrap().to_string());
        assert!(l["check_g"].as_f64().unwrap() < 1e-9);
        let f = |k: &str| l["exact"][k].as_f64().unwrap();
        let dnc = l["nc1"].as_f64().unwrap() - l["nc0"].as_f64().unwrap();
        let dgap = l["gap1"].as_f64().unwrap() - l["gap0"].as_f64().unwrap();
        assert!(dnc <= f("b_nc") + TOL);
        for b in ["b_thm", "b_dir", "b_cache"] {
            assert!(dgap <= f(b) + TOL, "{b}");
        }
        if l.get("local").is_some() {
            assert!(l["local"]["check_ev0"].as_f64().unwrap() < 1e-9);
            assert!(l["local"]["check_g"].as_f64().unwrap() < 1e-9);
        }
    }
    assert_eq!(arms.len(), 4, "{arms:?}");
    let _ = KeyMap::<()>::default();
}

/// The search agent's steps telescope (Corollary 7 with Corollary 4): the rise of NashConv
/// from the blueprint to the agent is at most the sum of its steps' exact certificates.
#[test]
fn agent_steps_telescope() {
    let game = Leduc::new(2);
    let dl = Some(DlSpec {
        rule: LeafRule {
            next_card: true,
            raises: None,
        },
        all_pick: false,
    });
    let bp = Prepared::new(&game, "test", blueprint(Leduc::new(2), 5), dl);
    let setup = Setup {
        label: "leduc2",
        iterations: 10,
        dl,
    };
    let r2: Vec<PubSeq> = leduc_roots(&game, None)
        .into_iter()
        .filter(|(_, k)| *k == RootKind::R2)
        .map(|(p, _)| p)
        .collect();
    for seat in 0..2 {
        let v = crate::agent::run_agent(&game, &setup, &bp, seat, &r2);
        let dnc = v["agent"]["nc"].as_f64().unwrap() - v["blueprint_gains"]["nc"].as_f64().unwrap();
        assert!(dnc <= v["bound_exact"].as_f64().unwrap() + 1e-9);
        assert!(v["round2"]["steps"].as_u64().unwrap() > 0);
    }
}

//! Phase 9's search changes (`docs/research/runs/phase9/README.md`, section 9, item 2) on the
//! small trained blueprint of `tests/agent.rs`: with the default settings every decision is
//! main's bit for bit; a depth-limited solve with exact values at its leaves reaches the
//! full solve's value; the agent with a value network at the flop's leaves plays legal
//! actions; and the harvest is the same on any number of threads, changes no decision, and
//! its states rebuild.

use std::sync::{Arc, Mutex};

use abstract_game::{preflop_class, AbstractGame, Bucketer, Card, GameConfig, Menus, Size, Street};
use blueprint::{Blueprint, StrategyFile};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal, State};
use rayon::prelude::*;
use search::cards::{blocked, card_mask, combo_cards, eval_card, mix, NUM_COMBOS};
use search::equity::Equity;
use search::flop::{self, Leaf, NetSource, Problem};
use search::harvest::{self, HarvestSink, Pbs};
use search::leaf::{build, BuildConfig, LeafTables, MODICUM_LANES};
use search::netleaf::{average_over_next_card, counterfactual_values, LeafNet, LeafQuery};
use search::real::rebuild;
use search::runs::{head_to_head, Side};
use search::solve::{live_combos, solve_street_values, solve_street_values_with, Inputs};
use search::street::{Kind, StreetTree};
use search::{valuedata, LeafSource, SearchAgent, Settings};

/// The 169 starting hands, then the category of the best hand (9 buckets a street).
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            9
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).category() as u64
    }
}

fn blueprint() -> Arc<Blueprint<Category>> {
    let game = AbstractGame::new(GameConfig::new(20, Menus::standard()), Category).unwrap();
    let mut solver = Mccfr::new(game, MccfrConfig::new(Sampling::External, 7));
    solver.run(3_000);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    Arc::new(Blueprint::new(AbstractGame::new(config, Category).unwrap(), file).unwrap())
}

fn tables(bp: &Blueprint<Category>, deals: u64) -> LeafTables {
    let strategy = std::env::current_exe().unwrap(); // any file: only hashed
    let config = BuildConfig {
        deals,
        seed: 3,
        block: 4096,
        lanes: MODICUM_LANES,
        start: Default::default(),
        rake: Default::default(),
    };
    build(bp, &strategy, &config, |_| {}).unwrap()
}

fn fast() -> Settings {
    Settings {
        flop_iterations: 40,
        turn_iterations: 16,
        river_iterations: 60,
        prune: 0.02,
        ..Settings::default()
    }
}

/// A hand at 2,000 chips, blinds 50 and 100, the button in seat 0, after `actions`.
fn hand(seed: u64, actions: &[Action]) -> State {
    let config = Config::new(&[2_000, 2_000], 50, 100, 0, 0).unwrap();
    let mut cards: Vec<u8> = (0..52).collect();
    let mut x = seed;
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
    let mut s = State::new(&config, deal).unwrap();
    for &a in actions {
        s.apply(a).unwrap();
    }
    s
}

/// FNV-1a over 64-bit words.
struct Fnv(u64);

impl Fnv {
    fn eat(&mut self, x: u64) {
        for b in x.to_le_bytes() {
            self.0 = (self.0 ^ b as u64).wrapping_mul(0x100_0000_01b3);
        }
    }
}

fn action_code(a: Action) -> u64 {
    match a {
        Action::Fold => 1,
        Action::Check => 2,
        Action::Call => 3,
        Action::RaiseTo(x) => 1_000 + x as u64,
    }
}

/// Every decision of the search agent at `settings` in 8 hands against the blueprint (its
/// chances for the hand held, and at each street's decision the solve's iterations,
/// exploitability and whole strategy there), and after two off-tree flop bets (solved
/// again), as raw bits. The hands are played by sampling the chances, so a change in any
/// decision changes the hands after it too. Only API that main has.
fn decisions_fingerprint(bp: &Arc<Blueprint<Category>>, leaf: &Arc<LeafTables>, settings: Settings) -> u64 {
    let agent = SearchAgent::new(Arc::clone(bp), Some(Arc::clone(leaf)), settings);
    let mut h = Fnv(0xcbf2_9ce4_8422_2325);
    let decide = |h: &mut Fnv, state: &State| {
        let seat = state.current_player().unwrap();
        let public = PublicState::new(state);
        let mut probs = ActionProbs::new();
        agent.action_probs(&public, state.hole_cards(seat), &mut probs);
        for &(a, p) in probs.as_slice() {
            h.eat(action_code(a));
            h.eat(p.to_bits());
        }
        if let Some(plan) = agent.plan(&public) {
            h.eat(plan.node as u64);
            h.eat(plan.solve.iterations as u64);
            h.eat(plan.solve.exploitability.to_bits());
            for x in &plan.solve.strategy[plan.node] {
                h.eat(x.to_bits() as u64);
            }
        }
        probs
    };
    for g in 0..8u64 {
        let mut state = hand(mix(g + 900), &[]);
        let me = (g % 2) as usize;
        let mut step = 0;
        while !state.is_terminal() {
            let seat = state.current_player().unwrap();
            let probs = if seat == me {
                decide(&mut h, &state)
            } else {
                let mut probs = ActionProbs::new();
                let public = PublicState::new(&state);
                bp.action_probs(&public, state.hole_cards(seat), &mut probs);
                probs
            };
            step += 1;
            let u = (mix(g * 1000 + step) >> 11) as f64 / (1u64 << 53) as f64;
            state.apply(probs.sample(u).unwrap()).unwrap();
        }
        h.eat(state.pot() as u64);
    }
    for bet in [120, 333] {
        let line = [Action::Call, Action::Check, Action::Check, Action::RaiseTo(bet)];
        let state = hand(9, &line);
        decide(&mut h, &state);
    }
    h.0
}

/// The fingerprint above with the default settings (fast iterations, the flop solved on
/// one thread, so its sums are added in one order), recorded on main at 07464eb (the
/// engine as at aa03d36) on x86_64 Linux, where the checks run. `f64::powf` (the solver's
/// discounting) comes from the system's maths library, which may round the last bit
/// differently on another system, so the recorded number is checked where it was recorded;
/// elsewhere the decisions are checked to repeat exactly.
const MAIN_FINGERPRINT: u64 = 0xd4d7_d66b_2e39_391f;

#[test]
fn with_the_default_settings_every_decision_is_mains_bit_for_bit() {
    assert_eq!(Settings::default().leaf_source, LeafSource::Tables);
    let bp = blueprint();
    let leaf = Arc::new(tables(&bp, 20_000));
    let settings = Settings {
        flop_parallel: false,
        ..fast()
    };
    let got = decisions_fingerprint(&bp, &leaf, settings.clone());
    if cfg!(all(target_arch = "x86_64", target_os = "linux")) {
        assert_eq!(got, MAIN_FINGERPRINT, "{got:#018x}");
    } else {
        assert_eq!(decisions_fingerprint(&bp, &leaf, settings), got);
    }
}

/// Showdown equity on a turn: for each pair of combos, the chance the first wins plus half
/// a tie over the 44 river cards neither holds.
fn turn_equity(board: &[Card], combos: [&[usize]; 2]) -> Equity {
    assert_eq!(board.len(), 4);
    let dead = card_mask(board);
    let rivers: Vec<Card> = (0..52).filter(|&c| dead & (1 << c) == 0).collect();
    let rank = |c: usize, r: Card| {
        let [a, b] = combo_cards(c);
        let cards: Vec<eval::Card> = board
            .iter()
            .chain(&[a, b, r])
            .map(|&x| eval_card(x))
            .collect();
        eval::eval(&cards)
    };
    let n = [combos[0].len(), combos[1].len()];
    let mut w = vec![0f32; n[0] * n[1]];
    for (i, &a) in combos[0].iter().enumerate() {
        for (j, &b) in combos[1].iter().enumerate() {
            let (ma, mb) = (card_mask(&combo_cards(a)), card_mask(&combo_cards(b)));
            if ma & mb != 0 {
                continue;
            }
            let (mut score, mut seen) = (0.0, 0.0);
            for &r in &rivers {
                if (ma | mb) & (1 << r) != 0 {
                    continue;
                }
                let (x, y) = (rank(a, r), rank(b, r));
                score += if x > y {
                    1.0
                } else if x == y {
                    0.5
                } else {
                    0.0
                };
                seen += 1.0;
            }
            assert_eq!(seen, 44.0);
            w[i * n[1] + j] = (score / seen) as f32;
        }
    }
    Equity { n, w }
}

/// An exact oracle at the end of a turn: for each river card, the river solved for the
/// leaf's ranges (with the combos holding the card taken out), each combo's value at its
/// root as a counterfactual value, averaged over the cards as `search::netleaf` does for a
/// network one card later. Every combo of `support` gets at least a billionth of the
/// largest weight, so it is in each river solve and its value is its play's there (a
/// combo the walk reaches with weight 0 still needs a value for its regrets).
struct Oracle {
    menus: Menus,
    settings: Settings,
    /// The start of the river after each leaf of the turn's tree (made-up river card).
    leaves: Vec<State>,
    support: [Vec<usize>; 2],
    /// The largest exploitability of a river solve so far (share of its pot).
    worst: Mutex<f64>,
    calls: Mutex<usize>,
}

impl Oracle {
    fn one(&self, q: &LeafQuery<'_>) -> [Vec<f64>; 2] {
        let state = self
            .leaves
            .iter()
            .find(|s| s.pot() as f64 == q.pot)
            .expect("the query is a leaf of the tree");
        let s = state.stacks();
        assert_eq!(s[0].min(s[1]) as f64, q.behind, "what is behind at the leaf");
        let floored = [0, 1].map(|p| {
            let r = q.ranges[p];
            let max = r.iter().cloned().fold(0.0, f64::max);
            let mut out = r.to_vec();
            for &c in &self.support[p] {
                out[c] = out[c].max(1e-9 * max);
            }
            out
        });
        let mask = card_mask(q.board);
        let cards: Vec<Card> = (0..52).filter(|&c| mask & (1 << c) == 0).collect();
        let cfg = Config::new(
            state.starting_stacks(),
            state.small_blind(),
            state.big_blind(),
            state.ante(),
            state.button(),
        )
        .unwrap();
        let per_card: Vec<[Vec<f64>; 2]> = cards
            .par_iter()
            .map(|&c| {
                let mut board = q.board.to_vec();
                board.push(c);
                let m = 1u64 << c;
                let ranges = floored.clone().map(|mut r| {
                    for (h, x) in r.iter_mut().enumerate() {
                        if blocked(h, m) {
                            *x = 0.0;
                        }
                    }
                    r
                });
                let river = rebuild(&cfg, state.history(), &board);
                assert_eq!(river.street(), nlhe::Street::River);
                let inputs = Inputs {
                    start: &river,
                    board: &board,
                    weights: [&ranges[0], &ranges[1]],
                    extras: Vec::new(),
                    frozen: Vec::new(),
                    searcher: 0,
                };
                let mut out = [vec![0.0; NUM_COMBOS], vec![0.0; NUM_COMBOS]];
                let Ok(solve) = solve_street_values(&self.menus, &self.settings, &inputs) else {
                    return out; // a range is empty after the card
                };
                {
                    let mut w = self.worst.lock().unwrap();
                    *w = w.max(solve.exploitability);
                }
                let rv = solve.root_values.as_ref().expect("values at the root");
                let bmask = card_mask(&board);
                for p in 0..2 {
                    let (opp, opp_w) = live_combos(&ranges[1 - p], bmask, 0.0);
                    assert_eq!(opp, solve.combos[1 - p]);
                    let cv = counterfactual_values(
                        &rv[p],
                        &solve.combos[p],
                        &opp,
                        &opp_w,
                        river.pot() as f64,
                    );
                    for (&h, &x) in solve.combos[p].iter().zip(&cv) {
                        out[p][h] = x;
                    }
                }
                out
            })
            .collect();
        average_over_next_card(q.board.len(), [&floored[0], &floored[1]], &cards, &per_card)
    }
}

impl LeafNet for Oracle {
    fn values(&self, queries: &[LeafQuery<'_>]) -> Vec<[Vec<f64>; 2]> {
        *self.calls.lock().unwrap() += 1;
        queries.iter().map(|q| self.one(q)).collect()
    }
    fn board_cards(&self) -> usize {
        4
    }
    fn name(&self) -> String {
        "exact river solves".into()
    }
}

/// ReBeL's "perfect value net" check, one street lower than the plan put it (there is no
/// solver of a whole flop to the river to check a flop solve against; amended in the README,
/// section 11): the flop solver's code (`search::flop`) run on a turn, its leaves (the ends
/// of the turn with chips behind) valued at each iteration by exact river solves for the
/// ranges there, reaches the value of the whole turn solved by `subgame`, rivers included.
/// The two values are the same game's at an equilibrium; each solve is only near one, so
/// they must agree within twice the sum of the solves' exploitabilities (an
/// epsilon-equilibrium's value is within twice its exploitability of the game's value).
/// The best-response values a turn solve gives (the data job's labels for the combos its
/// ranges leave out, README, section 2, amendment of 30 Nov 2026), by lbr index: each
/// solved combo's is at least its value under the solve's strategy, and over the solved
/// combos they add up to the solver's own exploitability; the combos left out (pruned, or
/// not in the range) get one each, on two threads as on one; the board's combos none.
#[test]
fn a_turn_solves_best_responses_add_up_to_its_exploitability() {
    let start = hand(43, &[Action::Call, Action::Check, Action::Check, Action::Check]);
    assert_eq!(start.street(), nlhe::Street::Turn);
    let board: Vec<Card> = start.board().to_vec();
    let mask = card_mask(&board);
    // 20 combos a player with weights between 0.2 and 1, and 3 under the prune.
    let ranges = [0u64, 1].map(|p| {
        let mut r = vec![0.0; NUM_COMBOS];
        let mut k = 0;
        let mut i = 0u64;
        while k < 23 {
            let c = (mix(p * 6_007 + i) % NUM_COMBOS as u64) as usize;
            i += 1;
            if blocked(c, mask) || r[c] > 0.0 {
                continue;
            }
            r[c] = if k < 20 { 0.2 + 0.8 * (mix(c as u64 + 31 * p) % 1000) as f64 / 1000.0 } else { 0.001 };
            k += 1;
        }
        r
    });
    let mut menus = Menus::standard();
    let small = vec![vec![Size::Pot(0.75), Size::AllIn], vec![Size::AllIn]];
    menus.streets[2] = small.clone();
    menus.streets[3] = small;
    let settings = |threads| Settings {
        prune: 0.01,
        turn_target: 0.0,
        turn_iterations: 150,
        river_target: 0.0,
        river_iterations: 150,
        turn_river_menu: menus.clone(),
        turn_threads: threads,
        ..Settings::default()
    };
    let inputs = Inputs {
        start: &start,
        board: &board,
        weights: [&ranges[0], &ranges[1]],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let solved = solve_street_values_with(&menus, &settings(1), &inputs, true).expect("the turn solves");
    let rv = solved.root_values.as_ref().unwrap();
    let best = solved.best_response.as_ref().expect("asked for");
    let live = [0, 1].map(|p| live_combos(&ranges[p], mask, 0.01));
    assert_eq!([&live[0].0, &live[1].0], [&solved.combos[0], &solved.combos[1]]);
    assert!(live.iter().all(|(c, _)| c.len() == 20), "the 3 small ones are pruned");
    let mut total = 0.0;
    for (&a, &x) in live[0].0.iter().zip(&live[0].1) {
        for (&b, &y) in live[1].0.iter().zip(&live[1].1) {
            if card_mask(&combo_cards(a)) & card_mask(&combo_cards(b)) == 0 {
                total += x * y;
            }
        }
    }
    let pot = start.pot() as f64;
    let mut response = [0.0; 2];
    for p in 0..2 {
        let (combos, w) = &live[p];
        for (i, (&c, &x)) in combos.iter().zip(w).enumerate() {
            let v = rv[p][i];
            assert!(best[p][c] >= v - 1e-9 * (1.0 + v.abs()), "player {p} combo {c}: {} < {v}", best[p][c]);
            response[p] += x * best[p][c] / total;
        }
        for c in 0..NUM_COMBOS {
            assert_eq!(best[p][c].is_finite(), !blocked(c, mask), "player {p} combo {c}");
        }
    }
    let exploitability = (response[0] + response[1] - pot) / 2.0 / pot;
    assert!(solved.exploitability > 1e-4, "not solved out: {}", solved.exploitability);
    assert!(
        (exploitability - solved.exploitability).abs() < 1e-9,
        "{exploitability} against the solver's {}",
        solved.exploitability
    );
    // Without asking, none; on two threads (the rivers in parallel), the same values.
    assert!(solve_street_values(&menus, &settings(1), &inputs).unwrap().best_response.is_none());
    let two = solve_street_values_with(&menus, &settings(2), &inputs, true).unwrap();
    for p in 0..2 {
        for c in (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)) {
            let (a, b) = (best[p][c], two.best_response.as_ref().unwrap()[p][c]);
            assert!((a - b).abs() <= 1e-9 * (1.0 + a.abs()), "player {p} combo {c}: {a} {b}");
        }
    }
}

#[test]
fn a_depth_limited_solve_with_exact_values_at_its_leaves_reaches_the_full_solves_value() {
    // A limped pot of 200 checked to the turn, 1,900 behind each.
    let start = hand(
        41,
        &[Action::Call, Action::Check, Action::Check, Action::Check],
    );
    assert_eq!(start.street(), nlhe::Street::Turn);
    let board: Vec<Card> = start.board().to_vec();
    let mask = card_mask(&board);
    // 24 combos a player with weights between 0.2 and 1 (0 the big blind).
    let ranges = [0u64, 1].map(|p| {
        let mut r = vec![0.0; NUM_COMBOS];
        let mut k = 0;
        let mut i = 0u64;
        while k < 24 {
            let c = (mix(p * 7_919 + i) % NUM_COMBOS as u64) as usize;
            i += 1;
            if blocked(c, mask) || r[c] > 0.0 {
                continue;
            }
            r[c] = 0.2 + 0.8 * (mix(c as u64 + 99 * p) % 1000) as f64 / 1000.0;
            k += 1;
        }
        r
    });
    let mut menus = Menus::standard();
    let small = vec![vec![Size::Pot(0.75), Size::AllIn], vec![Size::AllIn]];
    menus.streets[2] = small.clone();
    menus.streets[3] = small;
    let settings = Settings {
        prune: 0.0,
        turn_target: 0.0005,
        turn_iterations: 4_000,
        river_target: 0.0005,
        river_iterations: 4_000,
        turn_river_menu: menus.clone(),
        turn_threads: 4,
        ..Settings::default()
    };
    // The whole turn, rivers included.
    let inputs = Inputs {
        start: &start,
        board: &board,
        weights: [&ranges[0], &ranges[1]],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    let full = solve_street_values(&menus, &settings, &inputs).expect("the turn solves");
    let rv = full.root_values.as_ref().unwrap();
    let (c0, w0) = live_combos(&ranges[0], mask, 0.0);
    let (c1, w1) = live_combos(&ranges[1], mask, 0.0);
    assert_eq!((&c0, &c1), (&full.combos[0], &full.combos[1]));
    let mut total = 0.0;
    for (&a, &x) in c0.iter().zip(&w0) {
        for (&b, &y) in c1.iter().zip(&w1) {
            if card_mask(&combo_cards(a)) & card_mask(&combo_cards(b)) == 0 {
                total += x * y;
            }
        }
    }
    let value = |p: usize, w: &[f64]| rv[p].iter().zip(w).map(|(v, w)| v * w).sum::<f64>() / total;
    let full_value = [value(0, &w0), value(1, &w1)];
    let pot = start.pot() as f64;
    assert!((full_value[0] + full_value[1] - pot).abs() < 1e-6 * pot);

    // The same turn tree, its leaves valued by the oracle.
    let tree = StreetTree::build(&start, &menus, &[]);
    let leaf_states: Vec<State> = tree
        .nodes
        .iter()
        .filter(|n| matches!(n.kind, Kind::End))
        .map(|n| n.state.clone())
        .collect();
    assert!(
        leaf_states.iter().any(|s| s.pot() > start.pot()),
        "a leaf after a bet and a call"
    );
    let oracle = Oracle {
        menus: menus.clone(),
        settings: settings.clone(),
        leaves: leaf_states,
        support: [c0.clone(), c1.clone()],
        worst: Mutex::new(0.0),
        calls: Mutex::new(0),
    };
    let equity = turn_equity(&board, [&c0, &c1]);
    let leaves: Vec<Leaf> = tree
        .nodes
        .iter()
        .map(|n| match n.kind {
            Kind::End => Leaf::Net,
            _ => Leaf::None,
        })
        .collect();
    let behind = {
        let s = start.stacks();
        s[tree.seats[0]].min(s[tree.seats[1]]) as f64
    };
    let problem = Problem {
        tree: &tree,
        combos: [c0.clone(), c1.clone()],
        weights: [w0.clone(), w1.clone()],
        pot,
        equity: &equity,
        leaves,
        buckets: [vec![0; c0.len()], vec![0; c1.len()]],
        num_buckets: [1, 1],
        choices: [1, 1],
        frozen: vec![None; tree.nodes.len()],
        restricted: Vec::new(),
        net: Some(NetSource {
            net: &oracle,
            board: board.clone(),
            behind,
        }),
        rake: subgame::Rake::NONE,
        ip_tables: Vec::new(),
        beside: None,
        barred: Vec::new(),
        plays_on: [0.0; 2],
        goes_on: Vec::new(),
    };
    let mut solver = flop::Solver::new(&problem);
    for _ in 0..150 {
        solver.iterate();
    }
    let dl_exploitability = solver.exploitability();
    let dl_value = solver.values();
    let river = *oracle.worst.lock().unwrap();
    let tolerance = 2.0 * (full.exploitability + dl_exploitability + river) * pot;
    eprintln!(
        "full {:?} (exploitability {:.5}), depth-limited {:?} (exploitability {:.5}), \
         rivers at most {:.5}, {} oracle calls: difference {:.4} chips, tolerance {:.4}",
        full_value,
        full.exploitability,
        dl_value,
        dl_exploitability,
        river,
        oracle.calls.lock().unwrap(),
        dl_value[0] - full_value[0],
        tolerance
    );
    // The leaves' values are zero-sum: the two players' values add up to the pot.
    assert!(
        (dl_value[0] + dl_value[1] - pot).abs() < 1e-6 * pot,
        "{dl_value:?}"
    );
    assert!(dl_exploitability < 0.01, "{dl_exploitability}");
    assert!(
        (dl_value[0] - full_value[0]).abs() <= tolerance,
        "the depth-limited value {} is not the full solve's {} within {tolerance}",
        dl_value[0],
        full_value[0]
    );
}

/// A random network (untrained) at the flop's leaves, F at the end of the flop or T one card
/// later averaged over the turn card: the agent plays legal actions with every hand's chances
/// adding up to 1, every flop leaf is the network's, and it repeats exactly. A network of the
/// wrong kind, or none, is refused.
#[test]
fn the_agent_with_a_network_at_the_flops_leaves_plays_legal_actions() {
    let bp = blueprint();
    for (source, kind) in [
        (LeafSource::Fnet, valuenet::Kind::FlopEnd),
        (LeafSource::Tnet, valuenet::Kind::Turn),
    ] {
        let settings = Settings {
            leaf_source: source,
            ..fast()
        };
        let net = Arc::new(valuenet::Net::random(kind, &[64, 64], 5));
        let wrong = match kind {
            valuenet::Kind::FlopEnd => valuenet::Kind::Turn,
            _ => valuenet::Kind::FlopEnd,
        };
        assert!(SearchAgent::new(Arc::clone(&bp), None, settings.clone())
            .with_value_net(Arc::new(valuenet::Net::random(wrong, &[8], 1)))
            .is_err());
        let agent = SearchAgent::new(Arc::clone(&bp), None, settings.clone())
            .with_value_net(Arc::clone(&net))
            .unwrap();
        let mut flops = 0;
        for g in 0..4u64 {
            let mut state = hand(mix(g + 300), &[]);
            let me = (g % 2) as usize;
            let mut step = 0;
            while !state.is_terminal() {
                let seat = state.current_player().unwrap();
                let public = PublicState::new(&state);
                let mut probs = ActionProbs::new();
                if seat == me {
                    agent.action_probs(&public, state.hole_cards(seat), &mut probs);
                    let legal = state.legal_actions();
                    assert!(probs.as_slice().iter().all(|&(a, _)| legal.allows(a)));
                    assert!((probs.total() - 1.0).abs() < 1e-6);
                    if state.street() == nlhe::Street::Flop {
                        let plan = agent.plan(&public).expect("the flop is solved");
                        assert!(plan.solve.net_leaves > 0);
                        assert_eq!(plan.solve.table_leaves + plan.solve.equity_leaves, 0);
                        flops += 1;
                    }
                } else {
                    bp.action_probs(&public, state.hole_cards(seat), &mut probs);
                }
                step += 1;
                let u = (mix(g * 1000 + step) >> 11) as f64 / (1u64 << 53) as f64;
                state.apply(probs.sample(u).unwrap()).unwrap();
            }
        }
        assert!(flops > 0, "{}: no flop decision", source.name());
        // Again from scratch: the same chances.
        let again = SearchAgent::new(Arc::clone(&bp), None, settings.clone())
            .with_value_net(Arc::clone(&net))
            .unwrap();
        let state = hand(7, &[Action::Call, Action::Check]);
        let public = PublicState::new(&state);
        let (mut a, mut b) = (ActionProbs::new(), ActionProbs::new());
        let hole = state.hole_cards(state.current_player().unwrap());
        agent.action_probs(&public, hole, &mut a);
        again.action_probs(&public, hole, &mut b);
        assert_eq!(a.as_slice(), b.as_slice());
        // Without its network the agent refuses to play (rather than let the blueprint
        // play the flop).
        let none = SearchAgent::new(Arc::clone(&bp), None, settings);
        let refused = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| none.plan(&public)));
        assert!(refused.is_err());
    }
}

/// The harvest: S (with the leaf tables) against the blueprint for 20 deals (this small
/// blueprint ends most hands before the flop), each flop solve
/// keeping its leaves' ranges at one iteration. On 1 and 3 threads the records are the
/// same; with the harvest off the match is the same match; each record rebuilds to the
/// start of the turn with its pot and stacks, its ranges are 0 to 1 with a largest of 1 and
/// nothing on the flop's cards, and the record file reads back and refuses damage.
/// A harvest chunk (`valuedata::harvest_chunk`, written as the data job writes it) is the
/// same bytes whatever the block and the threads: one deal a block on 3 threads (the job's
/// `HARVEST_BLOCK`, every thread working) as one block of 32 on 1 thread (the job before
/// 2 Dec 2026, when S's single-threaded search kept a 250-deal chunk on 8 threads). The
/// match plays the same hands; its sums agree to 1e-9.
#[test]
fn a_harvest_chunk_is_the_same_bytes_whatever_the_block_and_the_threads() {
    let bp = blueprint();
    let leaf = Arc::new(tables(&bp, 20_000));
    let settings = Settings {
        flop_parallel: false,
        ..fast()
    };
    assert_eq!(valuedata::HARVEST_BLOCK, 1);
    let dir = std::env::temp_dir().join(format!("harvest-blocks-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let chunk = |block: u64, threads: usize| {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .unwrap();
        let (report, records) = pool
            .install(|| {
                valuedata::harvest_chunk(
                    &bp,
                    &leaf,
                    &settings,
                    20,
                    5_211_007,
                    block,
                    5211,
                    harvest::SET_TRAIN,
                )
            })
            .expect("the chunk plays");
        assert_eq!(report.timing.threads, threads);
        let path = dir.join(format!("block-{block}-threads-{threads}.pbs"));
        harvest::write_file(&path, &records).unwrap();
        (report, std::fs::read(&path).unwrap(), records)
    };
    let (before, bytes, records) = chunk(32, 1);
    assert!(!records.is_empty(), "the chunk kept no state");
    assert!(records
        .iter()
        .all(|r| r.origin == 5211 && r.set == harvest::SET_TRAIN));
    for (block, threads) in [(1, 3), (1, 1), (7, 2), (32, 3)] {
        let (report, b, _) = chunk(block, threads);
        assert_eq!(b, bytes, "block {block}, {threads} threads: other bytes");
        assert_eq!(report.hands, before.hands);
        for (x, y) in report.results.iter().zip(&before.results) {
            assert_eq!((x.hands, x.illegal_actions), (y.hands, y.illegal_actions));
            assert!((x.bb_per_100 - y.bb_per_100).abs() <= 1e-9 * (1.0 + y.bb_per_100.abs()));
        }
    }
    std::fs::remove_dir_all(&dir).ok();
}

#[test]
fn the_harvest_is_the_same_on_any_threads_changes_nothing_and_rebuilds() {
    let bp = blueprint();
    let leaf = Arc::new(tables(&bp, 20_000));
    let stack = bp.game().config().stack;
    let settings = Settings {
        flop_parallel: false,
        ..fast()
    };
    let play = |threads: usize, sink: Option<Arc<HarvestSink>>| {
        let mut agent = SearchAgent::new(Arc::clone(&bp), Some(Arc::clone(&leaf)), settings.clone());
        if let Some(s) = sink {
            agent = agent.with_harvest(s);
        }
        let a = Side {
            name: "search",
            strategy: Arc::new(agent) as Arc<dyn Strategy + Send + Sync>,
            answers: false,
        };
        let b = Side {
            name: "blueprint",
            strategy: Arc::clone(&bp) as Arc<dyn Strategy + Send + Sync>,
            answers: false,
        };
        head_to_head(a, b, stack, 20, 53, threads).expect("the match runs")
    };
    let one = Arc::new(HarvestSink::new(77));
    let three = Arc::new(HarvestSink::new(77));
    let r1 = play(1, Some(Arc::clone(&one)));
    let r3 = play(3, Some(Arc::clone(&three)));
    let plain = play(1, None);
    let score = |r: &arena::MatchReport| {
        r.results
            .iter()
            .map(|x| (x.agent.clone(), x.bb_per_100.to_bits()))
            .collect::<Vec<_>>()
    };
    assert_eq!(score(&r1), score(&plain), "the harvest changed a decision");
    assert_eq!(score(&r1), score(&r3));
    let records = one.take_sorted();
    assert!(!records.is_empty(), "no flop solve kept anything");
    assert_eq!(records, three.take_sorted(), "1 thread and 3");
    for r in &records {
        assert_eq!(r.source, harvest::SOURCE_HARVESTED);
        assert!(r.iteration >= 1 && r.iteration <= r.iterations);
        let state = r.state(&r.flop);
        assert_eq!(state.street(), nlhe::Street::Turn, "{:?}", r.actions);
        assert_eq!(state.pot() as f32, r.pot);
        let s = state.stacks();
        assert_eq!(s[0].min(s[1]) as f32, r.behind);
        assert!(r.behind > 0.0);
        assert!(r.pot_share() > 0.0 && r.pot_share() < 1.0);
        let flop = card_mask(&r.flop);
        for p in 0..2 {
            let max = r.ranges[p].iter().cloned().fold(0.0f32, f32::max);
            assert_eq!(max, 1.0);
            for (c, &x) in r.ranges[p].iter().enumerate() {
                assert!((0.0..=1.0).contains(&x));
                if blocked(c, flop) {
                    assert_eq!(x, 0.0);
                }
            }
        }
    }
    // Different leaves of one solve and different solves have different keys.
    let mut keys: Vec<u64> = records.iter().map(|r| r.key).collect();
    keys.dedup();
    assert_eq!(keys.len(), records.len());
    // A record survives the bytes; the file checks its length and checksum.
    let mut b = Vec::new();
    records[0].write(&mut b);
    assert_eq!(b.len(), harvest::PBS_BYTES);
    assert_eq!(Pbs::read(&b).unwrap(), records[0]);
    let dir = std::env::temp_dir().join(format!("phase9-harvest-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("harvest.pbs");
    let sum = harvest::write_file(&path, &records).unwrap();
    assert_eq!(harvest::read_file(&path).unwrap(), records);
    assert_eq!(harvest::file_sha256(&path).unwrap(), sum);
    let mut bytes = std::fs::read(&path).unwrap();
    bytes[100] ^= 1;
    std::fs::write(&path, &bytes).unwrap();
    assert!(harvest::read_file(&path).is_err());
    bytes.pop();
    std::fs::write(&path, &bytes).unwrap();
    assert!(harvest::read_file(&path).is_err());
    std::fs::remove_dir_all(&dir).ok();
}

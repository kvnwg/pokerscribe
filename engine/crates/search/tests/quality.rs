//! `search quality` (`docs/research/runs/search_next/PLAN.md`): its references are right, its
//! scores are on the right side of them, and its hands never come from a held-out table.

use std::sync::{Arc, Mutex};

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{play_sessions, Agent, Player, SessionConfig, View};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal as Cards, State};
use search::agents::KnowingPlayer;
use search::cards::{combo_cards, NUM_COMBOS};
use search::grow::{evidence, share, Grow, Note};
use search::over::{nearest, Over};
use search::multi::{choose, exact_on, DepthRule, ExactHands, Kind, MultiSettings, MultiSolve, MultiSpot, MultiTree};
use search::quality::hands::{file_action, play, tables, COPIES, HERO};
use search::quality::reading::{bits, read_table};
use search::quality::spots::{collect, score, KindReading, Reference, SpotKind};
use search::quality::vector::{ranks_on, River};
use search::quality::{decisions, Mean};
use search::six::{Flops, Limit, MultiSix, Multiway, Search6, SixSettings};
use search::solve::{LeafChoice, Settings};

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
        let card = |&c: &Card| eval::Card::from_index(c).unwrap();
        let cards: Vec<eval::Card> = hole.iter().chain(board).map(card).collect();
        eval::eval(&cards).category() as u64
    }
}

/// A small file: six at the table, 20 big blinds each, trained briefly on one thread.
fn file() -> Arc<TableBlueprint<Category>> {
    use Size::*;
    let menus = TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    });
    let game = || TableGame::new(6, 20, &menus, Category, 1 << 24).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 100 } else { 1_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

fn searcher(file: &Arc<TableBlueprint<Category>>, multiway: Multiway) -> Search6<Category> {
    let settings = SixSettings {
        two: Settings {
            flop_iterations: 40,
            turn_iterations: 20,
            river_iterations: 100,
            flop_parallel: false,
            leaf_choice: LeafChoice::Both,
            ..Settings::default()
        },
        multiway,
        limit: Limit::default(),
    };
    Search6::new(Arc::clone(file), None, settings)
}

fn multi(iterations: u64, focus: bool) -> Multiway {
    Multiway::Search(MultiSix {
        iterations: [iterations; 3],
        focus,
        ..MultiSix::plan()
    })
}

/// A checked-down limped pot of `players` at the river, from seed `seed`.
fn river_of(players: usize, seed: u64) -> State {
    let config = Config::new(&vec![2_000; players], 50, 100, 0, 0).unwrap();
    let mut s = State::new(&config, Cards::from_seed(seed, players, 2)).unwrap();
    while s.street() != Street::River {
        let a = if s.legal_actions().check { Action::Check } else { Action::Call };
        s.apply(a).unwrap();
    }
    s
}

/// `count` hands of each of `players` seats, at drawn weights.
fn ranges(players: usize, count: usize, seed: u64) -> Vec<Vec<f64>> {
    let mut rng = Rng::new(seed);
    let mut one = || {
        let mut w = vec![0.0; NUM_COMBOS];
        for _ in 0..count {
            w[(rng.next_f64() * NUM_COMBOS as f64) as usize] = 0.2 + 0.8 * rng.next_f64();
        }
        w
    };
    (0..players).map(|_| one()).collect()
}

/// Runs `check` on the solved river of a small spot of three: the solver after `passes`, and its game.
fn on_river(passes: u32, check: &mut dyn FnMut(&River<'_>, &search::multi::MultiGame<ExactHands>)) {
    on_river_of(3, 60, passes, check)
}

/// The same with `players`, each with `hands` hands.
fn on_river_of(players: usize, hands: usize, passes: u32, check: &mut dyn FnMut(&River<'_>, &search::multi::MultiGame<ExactHands>)) {
    let state = river_of(players, 4);
    let weights = ranges(players, hands, 9);
    let choice = choose(&state, &[], DepthRule::END);
    let spot = MultiSpot {
        start: &state,
        board: state.board(),
        ranges: weights.iter().map(|w| Some(w.as_slice())).collect(),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let empty = MultiSolve::new(&spot, &choice.rung.menus, ExactHands, &MultiSettings::default()).unwrap();
    let mut river = River::new(empty.tree(), state.board(), empty.game().ranges());
    river.run(passes);
    check(&river, empty.game());
}

#[test]
fn the_river_reference_nears_an_equilibrium_by_the_exact_measure() {
    let share = |passes| {
        let mut share = f64::NAN;
        on_river(passes, &mut |river, game| {
            let policy = |n: u32, c: usize, o: &mut [f64]| river.average(n, c, o);
            share = exact_on(game, &policy, 1).nash_conv_share();
        });
        share
    };
    let (early, late) = (share(4), share(96));
    assert!(late < 0.4 * early, "{early} then {late}");
    assert!(late < 0.05, "{late} of the pot");
}

/// What the seats can win from each other's play by best replies, together, in shares of the pot: every deal of a small spot one by one, no
/// card twice. For any number of seats, where [`exact_on`] knows two and three.
fn every_deal(game: &search::multi::MultiGame<ExactHands>, board: &[Card], play: &dyn Fn(u32, usize, &mut [f64])) -> f64 {
    let (tree, seats, rank) = (game.tree(), game.ranges(), ranks_on(board));
    // The weight of each deal left at `node`, for the hand of `me` in all of them: its best reply, and its own play.
    #[allow(clippy::too_many_arguments)]
    fn walk(tree: &MultiTree, node: u32, me: usize, deals: &[([usize; 6], f64)], rank: &[u32], best: bool, play: &dyn Fn(u32, usize, &mut [f64])) -> f64 {
        let n = tree.node(node);
        if n.kind != Kind::Decision {
            let pays = |(hands, w): &([usize; 6], f64)| {
                let ranks = std::array::from_fn(|s| if hands[s] < NUM_COMBOS { rank[hands[s]] } else { 0 });
                w * tree.payoff(node, &ranks, me)
            };
            return deals.iter().map(pays).sum();
        }
        let (m, seat) = (tree.num_actions(node), n.seat as usize);
        let mut row = vec![0.0; m];
        let below = |a: usize, deals: &[([usize; 6], f64)]| walk(tree, tree.child(node, a), me, deals, rank, best, play);
        if seat == me {
            play(node, deals[0].0[me], &mut row);
            let values: Vec<f64> = (0..m).map(|a| below(a, deals)).collect();
            return if best { values.into_iter().fold(f64::MIN, f64::max) } else { values.iter().zip(&row).map(|(v, p)| v * p).sum() };
        }
        let rows: Vec<Vec<f64>> = deals.iter().map(|d| { play(node, d.0[seat], &mut row); row.clone() }).collect();
        (0..m).map(|a| below(a, &deals.iter().zip(&rows).map(|(d, r)| (d.0, d.1 * r[a])).collect::<Vec<_>>())).sum()
    }
    let mut deals = vec![([NUM_COMBOS; 6], 1.0, lbr::card_mask(board))];
    for r in seats {
        deals = deals.iter().flat_map(|d| r.combos.iter().zip(&r.weights).filter_map(move |(&c, &w)| {
            let mask = lbr::card_mask(&combo_cards(c as usize));
            let mut hands = d.0;
            hands[r.seat] = c as usize;
            (d.2 & mask == 0).then_some((hands, d.1 * w, d.2 | mask))
        })).collect();
    }
    let total: f64 = deals.iter().map(|d| d.1).sum();
    let mut won = 0.0;
    for r in seats {
        for &c in &r.combos {
            let mine: Vec<([usize; 6], f64)> = deals.iter().filter(|d| d.0[r.seat] == c as usize).map(|d| (d.0, d.1)).collect();
            if !mine.is_empty() {
                won += walk(tree, 0, r.seat, &mine, &rank, true, play) - walk(tree, 0, r.seat, &mine, &rank, false, play);
            }
        }
    }
    won / total / tree.state(0).pot() as f64
}

/// Four players too, by a measure that deals every hand to every seat and no card twice, which the solver itself leaves out.
#[test]
fn the_river_reference_nears_an_equilibrium_with_four_players_too() {
    let share = |players: usize, hands, passes| {
        let mut out = [f64::NAN; 2];
        on_river_of(players, hands, passes, &mut |river, game| {
            let policy = |n: u32, c: usize, o: &mut [f64]| river.average(n, c, o);
            out[0] = every_deal(game, river_of(players, 4).board(), &policy);
            if players == 3 {
                out[1] = exact_on(game, &policy, 1).nash_conv_share();
            }
        });
        out
    };
    // The measure itself: with three players it says what the engine's own says.
    let [mine, engine] = share(3, 14, 8);
    assert!(engine > 1e-3 && (mine - engine).abs() < 1e-6, "{mine} and {engine}");
    // It doesn't go to 0: the solver lets two of the others hold the same card. With 12 hands a seat that is worth 0.072 of the pot, four
    // seats together, after 96 passes and after 1,200 alike (with three players and 20 hands 0.03 to 0.045).
    let ([early, _], [late, _]) = (share(4, 12, 4), share(4, 12, 96));
    assert!(late < 0.1 * early && late < 0.1, "{early} then {late} of the pot");
}

#[test]
fn the_reference_gives_up_little_and_no_play_beats_the_best_reply() {
    on_river(96, &mut |river, _| {
        let against = river.against(0);
        let pot = 300.0;
        let (mut own, mut flat, mut total) = (0.0, 0.0, 0.0);
        for h in 0..against.combos.len() {
            let c = against.combos[h] as usize;
            let best = against.best(h);
            let mine = against.value(h, &mut |n, o| river.average(n, c, o));
            let even = against.value(h, &mut |_, o| o.fill(1.0 / o.len() as f64));
            assert!(mine <= best + 1e-6 * pot && even <= best + 1e-6 * pot);
            own += against.dealt(h) * (best - mine);
            flat += against.dealt(h) * (best - even);
            total += against.dealt(h);
        }
        assert!(own / total < 0.01 * pot, "{}", own / total);
        assert!(flat / total > 0.05 * pot, "{}", flat / total);
    });
}

#[test]
fn a_hand_that_always_wins_or_always_folds_is_worth_what_it_should_be() {
    on_river(16, &mut |river, game| {
        let (tree, against) = (game.tree(), river.against(0));
        // Folding to every bet and checking otherwise never loses a chip after the root.
        for h in 0..against.combos.len() {
            let v = against.value(h, &mut |n, o| {
                let actions: Vec<Action> = tree.actions(n).collect();
                let fold = actions.iter().position(|a| *a == Action::Fold);
                o[fold.unwrap_or_else(|| actions.iter().position(|a| *a == Action::Check).unwrap())] = 1.0;
            });
            assert!((-1e-3..=300.0 + 1e-3).contains(&v), "{v}");
        }
    });
}

#[test]
fn ranks_on_a_board_are_the_evaluators() {
    let state = river_of(3, 7);
    let rank = ranks_on(state.board());
    let of = |c: usize| {
        let cards: Vec<eval::Card> = combo_cards(c)
            .iter()
            .chain(state.board())
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        eval::eval(&cards).value() as u32
    };
    let mut seen = 0;
    for c in 0..NUM_COMBOS {
        let blocked = combo_cards(c).iter().any(|x| state.board().contains(x));
        assert_eq!(rank[c], if blocked { 0 } else { of(c) });
        seen += !blocked as usize;
    }
    assert_eq!(seen, 47 * 46 / 2);
}

/// The page looks at rivers of four only when somebody names them.
#[test]
fn rivers_of_four_are_off_unless_asked_for() {
    assert!(!SpotKind::ALL.contains(&SpotKind::River4) && SpotKind::NAMED.contains(&SpotKind::River4));
    assert!(!search::quality::page::Plan::default().kinds.contains(&SpotKind::River4));
}

#[test]
fn every_kind_of_spot_is_scored_the_same_on_any_number_of_threads() {
    let file = file();
    let agents = [
        searcher(&file, Multiway::Blueprint),
        searcher(&file, multi(256, false)),
        searcher(&file, multi(256, true)),
    ];
    let reference = Reference {
        targets: [0.02; 3],
        iterations: [60, 30, 100],
        passes: 12,
        hands: 2,
    };
    for kind in SpotKind::NAMED {
        let spots = collect(&file, kind, 2, 1, 20_000, None);
        assert_eq!(spots.len(), 2, "{}", kind.name());
        assert!(spots.iter().all(|s| !kind.multiway() || s.table == "stations"));
        let in_it = |s: &State| (0..6).filter(|&p| !s.is_folded(p)).count();
        assert!(spots.iter().all(|s| in_it(&s.state) == match kind { SpotKind::River3 => 3, SpotKind::River4 => 4, _ => 2 }));
        let run = |threads| {
            agents.iter().for_each(|a| a.clear());
            let pool = rayon::ThreadPoolBuilder::new().num_threads(threads).build().unwrap();
            pool.install(|| score(&agents, &spots, &reference))
        };
        let (one, four) = (run(1), run(4));
        assert_eq!(one.len(), 2);
        for (a, b) in one.iter().zip(&four) {
            for (x, y) in a.outcomes.iter().zip(&b.outcomes) {
                assert_eq!((x.file, x.searcher, x.reference), (y.file, y.searcher, y.reference));
                // Nothing beats the best reply (a rounding error of the pot aside).
                assert!(x.file > -1e-4 * a.pot && x.searcher.unwrap_or(0.0) > -1e-4 * a.pot);
            }
        }
        // The searcher of pots of two alone leaves the rivers of three and four to the file.
        let left = KindReading::of(kind, &one, 0);
        assert_eq!(left.passes().is_none(), kind.multiway());
        assert_eq!(KindReading::of(kind, &one, 1).left, 0);
    }
}

#[test]
fn a_searcher_as_good_as_the_reference_gives_up_next_to_nothing() {
    let file = file();
    let mut fine = searcher(&file, Multiway::Blueprint);
    fine.settings.two = Settings {
        flop_target: 0.004,
        turn_target: 0.01,
        river_target: 0.002,
        flop_iterations: 1_000,
        turn_iterations: 1_000,
        river_iterations: 5_000,
        ..fine.settings.two.clone()
    };
    let agents = [fine];
    let reference = Reference {
        targets: [0.004, 0.01, 0.002],
        ..Reference::default()
    };
    for kind in [SpotKind::River2, SpotKind::Turn2, SpotKind::Flop2] {
        let scored = score(&agents, &collect(&file, kind, 2, 2, 20_000, None), &reference);
        for s in &scored {
            let o = &s.outcomes[0];
            assert!(o.searcher.unwrap() < 0.02 * s.pot, "{}: {o:?} of {}", kind.name(), s.pot);
        }
        let r = KindReading::of(kind, &scored, 0);
        assert!(r.file.mean > r.searcher.mean, "{}: {r:?}", kind.name());
    }
}

#[test]
fn bits_count_from_a_blind_guess() {
    let board = [0, 5, 10];
    let even = vec![1.0; NUM_COMBOS];
    assert!(bits(&even, [20, 21], &board).abs() < 1e-9);
    // Twice the weight of every other hand is a little under one bit.
    let mut twice = even.clone();
    twice[lbr::combo_index(20, 21)] = 2.0;
    let open = 49.0 * 48.0 / 2.0;
    assert!((bits(&twice, [20, 21], &board) - (2.0 * open / (open + 1.0) as f64).log2()).abs() < 1e-9);
    // No weight counts as ten bits under, whatever the rest is.
    let mut none = even.clone();
    none[lbr::combo_index(20, 21)] = 0.0;
    assert_eq!(bits(&none, [20, 21], &board), -10.0);
    // The hands the board blocks don't count.
    let mut blocked = even;
    blocked[lbr::combo_index(0, 1)] = 1e9;
    assert!(bits(&blocked, [20, 21], &board).abs() < 1e-9);
}

#[test]
fn a_searcher_of_pots_of_two_reads_the_others_as_the_file_does() {
    let file = file();
    let agents = [searcher(&file, Multiway::Blueprint)];
    let all = tables();
    let looks = read_table(&file, &agents, &all[2], 3, [40, 30, 20], 4_000);
    assert_eq!(looks.table, "stations");
    for (s, wanted) in [40, 30, 20].into_iter().enumerate() {
        // Each street stops at its own number of hands, give or take the last eight deals.
        let hands = looks.by_reader[0][s].len();
        assert!((wanted..wanted + 8).contains(&hands), "street {s}: {hands}");
        for (a, b) in looks.by_reader[0][s].iter().zip(&looks.by_reader[1][s]) {
            assert_eq!(a.looks, b.looks);
            assert!((a.bits - b.bits).abs() < 1e-9);
        }
        assert_eq!(looks.gain(1, 0, s).mean, 0.0);
    }
}

/// What check B leaves out (the solves that only read the hero) changes nothing it scores.
#[test]
fn the_quick_reading_of_the_others_is_the_same_to_the_bit() {
    let file = file();
    for agent in [searcher(&file, Multiway::Blueprint), searcher(&file, multi(256, false))] {
        let quick = agent.reading_others().expect("no preflop search");
        let (mut hands, mut own) = (0, 0);
        for deal in 0..400 {
            if hands >= 12 && own > 0 {
                break;
            }
            let hand = play(&file, &tables()[2], 7, deal, &mut |s, u| file_action(&file, s, u));
            for street in [Street::Turn, Street::River] {
                let Some(state) = hand.start_of(street) else { continue };
                let (public, hole) = (PublicState::new(state), state.hole_cards(HERO));
                let whole = agent.start_ranges_for(&public, street, HERO, hole);
                let part = quick.start_ranges_for(&public, street, HERO, hole);
                for seat in (0..6).filter(|&s| s != HERO) {
                    assert_eq!(whole.seat(seat), part.seat(seat), "deal {deal}, seat {seat}");
                }
                hands += 1;
                own += (whole.seat(HERO) != part.seat(HERO)) as u32;
            }
        }
        // The hero's own range is where they part: the solves were really left out.
        assert!(hands >= 12 && own > 0, "{hands} hands, {own} own ranges apart");
    }
}

/// `flops=big` and `flops=two`: a hand is searched just as before, or played by the file.
#[test]
fn a_searcher_of_some_flops_plays_those_as_before_and_leaves_the_rest_to_the_file() {
    let file = file();
    let make = |flops| searcher(&file, multi(256, false)).with_flops(flops);
    let (all, two, big) = (make(Flops::All), make(Flops::Two), make(Flops::Big));
    let (mut small, mut large) = (0, 0);
    for deal in 0..400 {
        if small >= 8 && large >= 8 {
            break;
        }
        let hand = play(&file, &tables()[2], 7, deal, &mut |s, u| file_action(&file, s, u));
        let Some(flop) = hand.start_of(Street::Flop) else { continue };
        let players = (0..6).filter(|&s| !flop.is_folded(s)).count();
        for street in [Street::Flop, Street::Turn, Street::River] {
            // The hero's first decision of the round: the searchers are asked when it is their turn.
            let mine = |(s, _): &&(State, Action)| s.street() == street && s.current_player() == Some(HERO);
            let Some((state, _)) = hand.moves.iter().find(mine) else { continue };
            let (public, hole) = (PublicState::new(state), state.hole_cards(HERO));
            let probs = |s: &dyn Strategy| {
                let mut out = Default::default();
                s.action_probs(&public, hole, &mut out);
                out
            };
            let (searched, left) = if players == 2 { (&two, &big) } else { (&big, &two) };
            assert_eq!(probs(searched), probs(&all), "deal {deal}, {street:?}");
            assert_eq!(probs(left), probs(&*file), "deal {deal}, {street:?}");
            *(if players == 2 { &mut small } else { &mut large }) += 1;
        }
    }
    assert!(small >= 8 && large >= 8, "{small} and {large} decisions");
}

/// `streets=`: the file plays the streets that aren't named and reads everybody there, the searcher's own hands
/// too; the named ones are searched.
#[test]
fn a_searcher_of_some_streets_leaves_the_others_to_the_file() {
    let file = file();
    let make = |on| searcher(&file, Multiway::Blueprint).with_streets(on);
    // It never searches a pot of two that saw the flop: the file's reading of every seat.
    let plain = searcher(&file, Multiway::Blueprint).with_flops(Flops::Big);
    let all = make([true; 3]);
    let some = [[true, false, false], [true, false, true], [false, true, true], [false, false, true]];
    let searchers: Vec<_> = some.iter().map(|&on| (on, make(on))).collect();
    let streets = [Street::Flop, Street::Turn, Street::River];
    let (mut seen, mut apart) = ([0; 3], 0);
    for deal in 0..600 {
        if seen.iter().all(|&n| n >= 6) {
            break;
        }
        let hand = play(&file, &tables()[2], 7, deal, &mut |s, u| file_action(&file, s, u));
        let Some(flop) = hand.start_of(Street::Flop) else { continue };
        if (0..6).filter(|&s| !flop.is_folded(s)).count() != 2 {
            continue;
        }
        for (k, street) in streets.into_iter().enumerate() {
            let mine = |(s, _): &&(State, Action)| s.street() == street && s.current_player() == Some(HERO);
            let Some((state, _)) = hand.moves.iter().find(mine) else { continue };
            let (public, hole) = (PublicState::new(state), state.hole_cards(HERO));
            let probs = |s: &dyn Strategy| {
                let mut out = Default::default();
                s.action_probs(&public, hole, &mut out);
                out
            };
            let by_file = probs(&*file);
            for (on, s) in &searchers {
                assert_eq!(s.searched(&public).is_some(), on[k]);
                if !on[k] {
                    assert_eq!(probs(s), by_file, "deal {deal}, {street:?}, {on:?}");
                    continue;
                }
                apart += (probs(s) != by_file) as usize;
                // It starts from the file's ranges when the file played every street before, and from the
                // whole searcher's when that is how it played them.
                let like = match k {
                    _ if on[..k].iter().all(|&x| !x) => &plain,
                    _ if on[..k].iter().all(|&x| x) => &all,
                    _ => continue,
                };
                let (a, b) = (s.round_ranges(&public, street, HERO), like.round_ranges(&public, street, HERO));
                assert!((0..6).all(|seat| a.seat(seat) == b.seat(seat)), "deal {deal}, {street:?}, {on:?}");
            }
            seen[k] += 1;
        }
    }
    assert!(seen.iter().all(|&n| n >= 6) && apart > 0, "{seen:?} decisions, {apart} searched ones apart");
}

/// Search over any strategy, on one of our own files with that file's menu and its reading of moves, is the file's
/// searcher to the last digit: the same solves, the same play for every hand, turn and river.
#[test]
fn search_over_a_strategy_plays_as_the_files_own_searcher_does() {
    let file = file();
    let guess = |mut s: Settings| {
        s.blind = 0.2;
        s
    };
    let of_file = |on| {
        let mut settings = SixSettings { multiway: Multiway::Blueprint, ..searcher(&file, Multiway::Blueprint).settings.clone() };
        settings.two = guess(settings.two);
        Search6::new(Arc::clone(&file), None, settings).with_streets(on)
    };
    let menus = Arc::new(file.game().menus().clone());
    let over = |turn| {
        let two = guess(searcher(&file, Multiway::Blueprint).settings.two.clone());
        Over::new(Arc::clone(&file), menus.clone(), two, Limit::default(), turn).unwrap()
    };
    let pairs = [
        (of_file([false, false, true]), over(false).read_by(file.clone())),
        (of_file([false, true, true]), over(true).read_by(file.clone())),
    ];
    let by_nearest = over(false);
    let (mut seen, mut apart, mut strange) = ([0; 2], 0, 0);
    for deal in 0..900 {
        if seen.iter().all(|&n| n >= 5) && strange >= 1 {
            break;
        }
        let hand = play(&file, &tables()[deal as usize % 6], 7, deal, &mut |s, u| file_action(&file, s, u));
        for (state, _) in &hand.moves {
            if state.current_player() != Some(HERO) {
                continue;
            }
            let k = match state.street() {
                Street::Turn => 0,
                Street::River => 1,
                _ => continue,
            };
            let start = hand.start_of(state.street()).unwrap();
            if (0..6).filter(|&s| !start.is_folded(s)).count() != 2 {
                continue;
            }
            let public = PublicState::new(state);
            let mut mine = ActionProbs::new();
            for (six, any) in &pairs {
                let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).filter(|h| h.iter().all(|c| !state.board().contains(c))).collect();
                for hole in [state.hole_cards(HERO), hands[deal as usize % hands.len()]] {
                    let (mut a, mut b) = (ActionProbs::new(), ActionProbs::new());
                    six.action_probs(&public, hole, &mut a);
                    any.action_probs(&public, hole, &mut b);
                    assert_eq!(a, b, "deal {deal}, {:?}", state.street());
                    mine = a;
                }
                for &(action, _) in mine.as_slice() {
                    let (mut a, mut b) = (vec![0.0; hands.len()], vec![0.0; hands.len()]);
                    six.action_prob_for_range(&public, action, &hands, &mut a);
                    any.action_prob_for_range(&public, action, &hands, &mut b);
                    assert_eq!(a, b, "deal {deal}, {action:?}");
                }
            }
            seen[k] += 1;
            if k == 1 {
                let (mut a, mut b) = (ActionProbs::new(), ActionProbs::new());
                file.action_probs(&public, state.hole_cards(HERO), &mut a);
                pairs[0].1.action_probs(&public, state.hole_cards(HERO), &mut b);
                apart += (a != b) as usize;
                // Without the file's reading of strange bets it reads them its own way, and still plays legally.
                a.clear();
                by_nearest.action_probs(&public, state.hole_cards(HERO), &mut a);
                assert!((a.total() - 1.0).abs() < 1e-6);
                strange += (a != b) as usize;
            }
        }
    }
    assert!(seen.iter().all(|&n| n >= 5) && apart > 0 && strange > 0, "{seen:?} decisions, {apart} apart from the file, {strange} read another way");
    let (c, d) = (pairs[1].1.counts(), pairs[0].1.counts());
    assert!(c.searched > d.searched && d.solves > 0 && d.left < d.searched, "{c:?} {d:?}");
}

/// A strategy that raises to 300 with the hands of its first list and to 900 with those of the second, else calls.
struct TwoSizes;

impl Strategy for TwoSizes {
    fn action_probs(&self, _: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let (small, large) = if hole[0] < 26 { (0.5, 0.0) } else { (0.0, 0.8) };
        for (action, p) in [(Action::RaiseTo(300), small), (Action::RaiseTo(900), large), (Action::Call, 1.0 - small - large)] {
            if p > 0.0 {
                out.push(action, p);
            }
        }
    }
}

#[test]
fn a_raise_the_strategy_never_makes_is_read_as_its_two_nearest() {
    let config = Config::new(&[10_000; 3], 50, 100, 0, 0).unwrap();
    let state = State::new(&config, Cards::from_seed(3, 3, 2)).unwrap();
    let public = PublicState::new(&state);
    let hands = [[0, 1], [30, 40]];
    let read = |action| {
        let mut out = [0.0; 2];
        nearest(&TwoSizes, &public, action, &hands, &mut out);
        out
    };
    // Its own moves as they are.
    assert_eq!(read(Action::RaiseTo(300)), [0.5, 0.0]);
    assert_eq!(read(Action::Call), [0.5, 1.0 - 0.8]);
    // The pot after a call is 250. 300 is 200 over the call, 0.8 of it; 900 is 3.2; 500 is 1.6:
    // the smaller one's share is (3.2 - 1.6)(1 + 0.8) / ((3.2 - 0.8)(1 + 1.6)).
    let w = 1.6 * 1.8 / (2.4 * 2.6);
    let got = read(Action::RaiseTo(500));
    assert!((got[0] - 0.5 * w).abs() < 1e-12 && (got[1] - 0.8 * (1.0 - w)).abs() < 1e-12, "{got:?}");
    // Beyond the smallest and the largest, that one.
    assert_eq!((read(Action::RaiseTo(200)), read(Action::RaiseTo(5_000))), ([0.5, 0.0], [0.0, 0.8]));
    // A move that isn't a raise and that it never makes stays unread.
    assert_eq!(read(Action::Fold), [0.0, 0.0]);
}

#[test]
fn the_decisions_are_counted_by_the_size_of_the_pot() {
    let file = file();
    let off = decisions::count(&searcher(&file, Multiway::Blueprint), 5, 20, 200);
    assert!(off.two.decisions >= 20);
    assert_eq!((off.bigger.decisions, off.rows, off.rows_pass()), (0, 0, None));
    // 64 iterations can't give any row 50 updates often; the check must say so.
    let on = decisions::count(&searcher(&file, multi(64, false)), 5, 10, 200);
    assert!(on.bigger.decisions >= 10 && on.rows > 0);
    assert_eq!(on.rows_pass(), Some(false));
    assert!(on.rows <= on.bigger.decisions);
    let sum = |k: usize| on.by_players.iter().map(|x| x[k]).sum::<u64>();
    assert_eq!((sum(0), sum(1)), (on.rows, on.thin));
    assert!(on.by_players[0][0] > 0);
    // What has enough stops: neither size of pot runs far past it while the other is short.
    let block = 8 * tables().len() as u64;
    for pots in [on.two, on.bigger] {
        assert!(pots.decisions < 10 + 4 * block, "{}", pots.decisions);
        assert!(pots.error() >= 0.0 && pots.error() < 0.5);
    }
}

#[test]
fn the_hands_come_from_the_tuning_tables_and_from_copies() {
    let names: Vec<&str> = tables().iter().map(|t| t.name).collect();
    assert_eq!(names, [COPIES, "mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]);
    let file = file();
    for table in &tables() {
        for deal in 0..6 {
            let hand = play(&file, table, 1, deal, &mut |s, u| file_action(&file, s, u));
            assert!(!hand.moves.is_empty());
            let (last, action) = hand.moves.last().unwrap();
            let mut end = last.clone();
            end.apply(*action).unwrap();
            assert!(end.current_player().is_none());
            for street in [Street::Flop, Street::Turn, Street::River] {
                if let Some(s) = hand.start_of(street) {
                    let public = PublicState::new(s);
                    assert_eq!(public.street(), street);
                    assert!(!s.is_folded(HERO));
                }
            }
        }
    }
}

/// One table's spots are all its hands have, from the first deal on: more spots only add later deals.
#[test]
fn the_spots_of_one_table_are_a_run_of_its_hands() {
    let file = file();
    let spots = |n| collect(&file, SpotKind::River2, n, 5, 4_000, Some("mixed"));
    let (few, many) = (spots(5), spots(12));
    assert!(few.len() == 5 && many.len() == 12 && many.iter().all(|s| s.table == "mixed"));
    let deals = |s: &[search::quality::spots::Spot]| s.iter().map(|s| s.deal).collect::<Vec<_>>();
    assert_eq!(deals(&few), deals(&many)[..5]);
    assert!(deals(&many).windows(2).all(|w| w[0] < w[1]));
}

#[test]
fn a_mean_of_groups_varies_by_the_group() {
    let even = Mean::of(&[1.0, 2.0, 3.0]);
    assert!((even.mean - 2.0).abs() < 1e-12 && (even.se - (1.0f64 / 3.0).sqrt()).abs() < 1e-12);
    // The same three figures ten times each are still three groups.
    let grouped = Mean::ratio([(10.0, 10.0), (20.0, 10.0), (30.0, 10.0)].into_iter());
    assert!((grouped.mean - even.mean).abs() < 1e-12 && (grouped.se - even.se).abs() < 1e-12);
}

/// Repair 2: the solves start from ranges with a share of blind guess in every opponent's, and
/// nothing else changes: not the searcher's own range, not what is carried between the rounds.
#[test]
fn a_blind_share_goes_into_the_opponents_ranges_and_nowhere_else() {
    let file = file();
    let plain = searcher(&file, Multiway::Blueprint);
    let with = |blind: f64| {
        let mut settings = plain.settings.clone();
        settings.two.blind = blind;
        Search6::new(Arc::clone(&file), None, settings)
    };
    let (off, on) = (with(0.0), with(0.2));
    let mut seen = 0;
    for spot in collect(&file, SpotKind::River2, 6, 23, 4_000, None) {
        let public = PublicState::new(&spot.state);
        let hole = spot.state.hole_cards(HERO);
        let start = |a: &Search6<Category>| a.start_ranges_for(&public, Street::River, HERO, hole);
        assert_eq!(*start(&off), *start(&plain));
        let turn = search::quality::hands::hero_to_act(&spot.state);
        let probs = |a: &Search6<Category>| {
            let mut out = ActionProbs::new();
            a.action_probs(&PublicState::new(&turn), hole, &mut out);
            out.as_slice().to_vec()
        };
        assert_eq!(probs(&off), probs(&plain), "no share, the same play");
        // What is carried to the first searched round is the betting's, share or no share. (Later
        // rounds are read by the searcher's own play since, and that did start from the mixture.)
        let carried = |a: &Search6<Category>, s| a.round_ranges_for(&public, s, HERO, hole);
        assert_eq!(*carried(&on, Street::Flop), *carried(&plain, Street::Flop), "carried as before");
        let (tracked, mixed) = (carried(&on, Street::River), start(&on));
        let board = search::cards::card_mask(public.board());
        let live = |c: &usize| !search::cards::blocked(*c, board);
        for seat in (0..6).filter(|&s| !spot.state.is_folded(s)) {
            let (before, after) = (tracked.seat(seat), mixed.seat(seat));
            let most = (0..NUM_COMBOS).filter(live).map(|c| before[c]).fold(0.0, f64::max);
            let kept = |c: usize| if before[c] >= 0.001 * most { before[c] } else { 0.0 };
            let mass: f64 = (0..NUM_COMBOS).filter(live).map(kept).sum();
            let n = (0..NUM_COMBOS).filter(live).count() as f64;
            for c in (0..NUM_COMBOS).filter(live) {
                let blind = if seat == HERO { 0.0 } else { 0.2 };
                let want = (1.0 - blind) * kept(c) / mass + blind / n;
                assert!((after[c] / mass - want).abs() < 1e-12, "seat {seat}, hand {c}");
            }
            seen += (seat != HERO) as usize;
        }
    }
    assert!(seen >= 3, "opponents looked at: {seen}");
}

/// A checked-down limped pot of three at the turn, from seed `seed`, and a small menu for it.
fn turn_of_three(seed: u64) -> (State, search::multi::Rung) {
    let config = Config::new(&[2_000; 3], 50, 100, 0, 0).unwrap();
    let mut s = State::new(&config, Cards::from_seed(seed, 3, 2)).unwrap();
    while s.street() != Street::Turn {
        let a = if s.legal_actions().check { Action::Check } else { Action::Call };
        s.apply(a).unwrap();
    }
    (s, search::multi::ladder(Street::Turn).pop().unwrap())
}

/// The all-hands solver's average on a turn, for the exact measure: the river card is the only one
/// dealt since the root.
struct Averages<'a>(&'a River<'a>, Vec<Card>);

impl search::multi::MultiPolicy for Averages<'_> {
    fn probs(&self, node: u32, combo: usize, out: &mut [f64]) {
        self.0.average(node, combo, out)
    }
    fn later_probs(&self, node: u32, later: u16, hand: u32, out: &mut [f64]) {
        let b = self.1.iter().position(|&c| c as u16 + 1 == later).unwrap();
        self.0.average_on(node, Some(b), hand as usize, out)
    }
}

/// The judge of repair 4: solved over every river card, a turn nears an equilibrium by the exact
/// measure; its best reply and its own play stand on the right sides of each other.
#[test]
fn the_turn_judge_nears_an_equilibrium_by_the_exact_measure() {
    let (state, rung) = turn_of_three(4);
    let weights = ranges(3, 12, 9);
    let spot = MultiSpot {
        start: &state,
        board: state.board(),
        ranges: weights.iter().map(|w| Some(w.as_slice())).collect(),
        extras: &[],
        depth: DepthRule::END,
        rollout: None,
        frozen: &[],
    };
    let empty = MultiSolve::new(&spot, &rung.menus, ExactHands, &MultiSettings::default()).unwrap();
    let cards: Vec<Card> = (0..52).filter(|c| !state.board().contains(c)).collect();
    let mut turn = River::on_turn(empty.tree(), state.board(), empty.game().ranges());
    let mut share = |passes| {
        turn.run(passes);
        exact_on(empty.game(), &Averages(&turn, cards.clone()), 2).nash_conv_share()
    };
    let (early, late) = (share(4), share(76));
    assert!(late < 0.4 * early, "{early} then {late}");
    assert!(late < 0.08, "{late} of the pot");
    let (best, own) = (turn.against(0), turn.against_own_rivers(0));
    for h in 0..best.combos.len() {
        let c = best.combos[h] as usize;
        let value = |a: &search::quality::vector::Against<'_>| a.value(h, &mut |n, o| turn.average(n, c, o));
        assert!(value(&own) <= value(&best) + 1e-3 && value(&best) <= best.best(h) + 1e-3);
    }
}

/// Repair 2's second idea: the share is Bayes' rule on what a player did, and it is learned.
#[test]
fn a_growing_share_follows_what_a_player_does() {
    // Bayes' rule, and a base share that is the mean of the shares so far.
    assert!((share(0.2, 0.0) - 0.2).abs() < 1e-12);
    assert!((share(0.2, (3.0f64).ln()) - 0.6 / 1.4).abs() < 1e-12);
    assert!(share(0.5, 1e6) < 1.0 && share(0.5, -1e6) == 0.0);
    let g = Grow::named("0.1:10").unwrap();
    let mut note = Note::default();
    assert!((note.base(&g) - 0.1).abs() < 1e-12);
    note.learn(&g, 0.0);
    assert!((note.base(&g) - 0.1).abs() < 1e-12, "a hand that says nothing changes nothing");
    (0..500).for_each(|_| note.learn(&g, 2.0));
    assert!(note.base(&g) > 0.8, "{}", note.base(&g));
    (0..5_000).for_each(|_| note.learn(&g, -2.0));
    assert!(note.base(&g) < 0.2, "{}", note.base(&g));
    for bad in ["", "0.1", "0:10", "1:10", "0.1:0", "x:3"] {
        assert!(Grow::named(bad).is_err(), "{bad}");
    }
    // The evidence of a hand: the chance of every action, by the file, against one kind in so many.
    let file = file();
    let config = Config::new(&[file.game().stack_bb() * 100; 6], 50, 100, 0, 0).unwrap();
    let mut s = State::new(&config, Cards::from_seed(5, 6, 2)).unwrap();
    let first = s.current_player().unwrap();
    let hole = s.hole_cards(first);
    let shove = Action::RaiseTo(file.game().stack_bb() * 100);
    let chance = |state: &State, hole| -> f64 {
        let mut out = ActionProbs::new();
        file.action_probs(&PublicState::new(state), hole, &mut out);
        out.prob(shove)
    };
    let known = chance(&s, hole);
    s.apply(shove).unwrap();
    let e = evidence(&PublicState::new(&s), 1, &*file, &|p| (p == first).then_some(hole));
    let want = (1.0f64 / 3.0).ln() - known.max(0.001).ln();
    assert!((e[first] - want).abs() < 1e-9, "{} {want}", e[first]);
    assert!(e.iter().enumerate().all(|(p, &x)| p == first || x == 0.0));
    // Without the cards: the mean of that chance over every hand.
    let start = State::new(&config, Cards::from_seed(5, 6, 2)).unwrap();
    let mean = (0..NUM_COMBOS).map(|c| chance(&start, combo_cards(c))).sum::<f64>() / NUM_COMBOS as f64;
    let e = evidence(&PublicState::new(&s), 1, &*file, &|_| None);
    assert!((e[first] - ((1.0f64 / 3.0).ln() - mean.ln())).abs() < 1e-9);
}

/// A searcher that knows its players mixes in the share that `grow` says, seat by seat, and one that
/// knows nobody starts everybody at the start share.
#[test]
fn a_searcher_mixes_in_what_it_knows_of_each_player() {
    let file = file();
    let grow = Grow { start: 0.1, weight: 10.0 };
    let mut settings = searcher(&file, Multiway::Blueprint).settings.clone();
    settings.two.grow = Some(grow);
    let agent = Search6::new(Arc::clone(&file), None, settings);
    let bases: Vec<f64> = (0..6).map(|s| 0.1 + 0.1 * s as f64).collect();
    let knowing = agent.knowing(bases.clone());
    let mut seen = 0;
    for spot in collect(&file, SpotKind::River2, 4, 23, 4_000, None) {
        let public = PublicState::new(&spot.state);
        let (street, hole) = (Street::Flop, spot.state.hole_cards(HERO));
        let len = public.history().iter().position(|m| m.street == street).unwrap();
        let e = evidence(&public, len, &*file, &|_| None);
        let board = search::cards::card_mask(&public.board()[..3]);
        let blocked = |c: usize| search::cards::blocked(c, board);
        for (who, base) in [(&agent, vec![grow.start; 6]), (&knowing, bases.clone())] {
            let (start, tracked) = (
                who.start_ranges_for(&public, street, HERO, hole),
                who.round_ranges_for(&public, street, HERO, hole),
            );
            for seat in (0..6).filter(|&s| s != HERO && !spot.state.is_folded(s)) {
                // The weakest hands hold nothing but the guess.
                let (w, before) = (start.seat(seat), tracked.seat(seat));
                let most = (0..NUM_COMBOS).filter(|&c| !blocked(c)).map(|c| before[c]).fold(0.0, f64::max);
                let total: f64 = (0..NUM_COMBOS).filter(|&c| !blocked(c)).map(|c| w[c]).sum();
                let open = (0..NUM_COMBOS).filter(|&c| !blocked(c)).count() as f64;
                let Some(least) = (0..NUM_COMBOS).find(|&c| !blocked(c) && before[c] < 0.0001 * most) else { continue };
                let want = share(base[seat], e[seat]);
                assert!((w[least] / total * open - want).abs() < 1e-9, "seat {seat}: {} {want}", w[least] / total * open);
                seen += 1;
            }
        }
    }
    assert!(seen > 0, "a hand the file never plays so");
}

/// A player that writes down what it thinks of player 1 at the start of a session and after every hand.
struct Watched(KnowingPlayer<Category>, Arc<Mutex<Vec<(bool, f64)>>>);

impl Player for Watched {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session);
        self.1.lock().unwrap().push((true, self.0.base(Some(1))));
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view);
        self.1.lock().unwrap().push((false, self.0.base(Some(1))));
    }
}

/// Seated, that searcher learns its players over a session, forgets them at the next, and repeats.
#[test]
fn a_seated_searcher_learns_its_players_and_forgets_them() {
    let file = file();
    let mut settings = searcher(&file, Multiway::Blueprint).settings.clone();
    settings.two.grow = Some(Grow { start: 0.2, weight: 10.0 });
    let searcher = Arc::new(Search6::new(Arc::clone(&file), None, settings));
    let stations = || (0..5).map(|k| arena::simbots::agent(&format!("sim:station#{k}")).unwrap()).collect();
    let config = SessionConfig { hands: 40, stack: 2_000, threads: 1, ..SessionConfig::new(7, 2) };
    let run = || {
        let log = Arc::new(Mutex::new(Vec::new()));
        let (seat, kept) = (Arc::clone(&searcher), Arc::clone(&log));
        let arm = Agent::new("watched", move || Box::new(Watched(KnowingPlayer::new(Arc::clone(&seat)), Arc::clone(&kept))));
        let rows = play_sessions(&config, &[arm], &|_| stations(), &|_| {}).unwrap();
        let log = log.lock().unwrap().clone();
        (rows, log)
    };
    let (rows, log) = run();
    assert!(rows.iter().all(|r| r.illegal == [0]));
    let starts: Vec<usize> = (0..log.len()).filter(|&i| log[i].0).collect();
    assert_eq!(starts.len(), 2);
    for &i in &starts {
        assert_eq!(log[i].1, 0.2, "nobody is known at the start of a session");
        assert!(log[i + 1..=i + 40].iter().all(|&(start, _)| !start), "40 hands follow");
        assert_ne!(log[i + 40].1, 0.2, "something was learned");
    }
    assert_eq!((rows, log), run(), "the same again");
}

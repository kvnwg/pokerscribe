//! Free opponents with regrets of their own (`cfr::MccfrConfig::free_opponents`): without them a
//! run is bit for bit the one it was. With them and with weak players at the table, two players
//! learn the restricted Nash response, which is computed exactly here to compare.

mod common;
#[path = "common/weak.rs"]
mod weak;

use std::sync::Arc;

use cfr::{FreeOpponents, Mccfr, MccfrConfig, Policy, Sampling, Sharing, Solver};
use common::{run_state, TempDir};
use toygames::hands::Toy;
use toygames::Leduc;
use weak::{attacker_wins, in_leduc, loses, restricted_nash_response, wins, wins_from_all, worth, Both, Guests, Weak};

type Table = Mccfr<Toy<Leduc>>;

fn config(seed: u64) -> MccfrConfig {
    MccfrConfig::new(Sampling::EveryHand, seed)
}

const ALONE: FreeOpponents = FreeOpponents::ALONE;
const ALL: FreeOpponents = FreeOpponents::ALL;

/// The settings of a real run: whole numbers, a floor, a discount, some hands a deal.
fn real(seed: u64) -> MccfrConfig {
    config(seed).compact(1_000.0).regret_floor(-300.0).linear(500, 5_000).hands_per_deal(2)
}

fn solver(players: usize, cfg: MccfrConfig, guests: Option<Guests>) -> Table {
    let game = Toy::new(Leduc::new(players));
    let layout = game.layout();
    let mut s = Mccfr::every_hand(game, cfg, layout);
    if let Some(guests) = guests {
        s.set_visitors(Some(Arc::new(guests)));
    }
    if cfg.threads > 1 {
        s.set_sharing(Sharing { patient: true, merge_every: 8 });
    }
    s
}

/// What it learnt to play.
fn play(s: &Table) -> Both {
    in_leduc(s.game(), &s.average_policy())
}

/// The free opponents' regrets, in order.
fn free(s: &Table) -> Vec<f64> {
    let (groups, mut all) = (s.dense_layout().unwrap().groups(), Vec::new());
    s.for_each_free_set(0..groups, |_, r| all.extend_from_slice(r));
    all
}

/// FNV-1a over everything a run holds, as raw bits.
fn fingerprint(s: &Table) -> u64 {
    let x = run_state(s);
    let words = x.regrets.iter().chain(&x.strategy_sums).chain([&x.iterations, &x.stats.nodes_touched]);
    let bytes = words.flat_map(|w| w.to_le_bytes());
    bytes.fold(0xcbf2_9ce4_8422_2325, |h: u64, b| (h ^ b as u64).wrapping_mul(0x100_0000_01b3))
}

/// The fingerprints were taken from the trainer as it was before it knew free opponents.
#[test]
fn without_them_a_run_is_the_one_it_was() {
    let guests = Guests { weak: Weak::Honest, chance: 0.2 };
    let mut have = Vec::new();
    for players in [2, 3] {
        for (cfg, guests) in [(config(9), None), (real(9), None), (config(9), Some(guests)), (real(9), Some(guests))] {
            let mut s = solver(players, cfg, guests);
            s.run(4_000);
            s.run(3_000);
            have.push(fingerprint(&s));
        }
    }
    println!("{have:#018x?}");
    assert_eq!(have, BEFORE);
}

const BEFORE: [u64; 8] = [
    0xd4f0_9161_8ac5_47b5,
    0x5753_823a_aad6_2fd7,
    0x1c59_eb9a_eb08_4a31,
    0x2f53_3aa7_8e0c_2d93,
    0x9997_4637_0e5c_8c9d,
    0x56af_10ce_8b00_bdec,
    0x317a_9184_ea19_4ed6,
    0x9d85_42c7_128e_534f,
];

/// Nobody weak: ours comes close to the equilibrium of the plain game, with two players and, as a
/// perfect attacker sees it, with three, and the closer the longer it trains.
#[test]
fn with_nobody_weak_it_is_the_plain_game() {
    for guests in [None, Some(Guests { weak: Weak::Honest, chance: 0.0 })] {
        let mut s = solver(2, config(3).free_opponents(ALONE), guests);
        s.run(400_000);
        let lost = loses(&play(&s));
        println!("two players: a perfect attacker wins {lost:.4}");
        assert!(lost < 0.03, "{lost}");
    }
    let mut s = solver(3, config(3).free_opponents(ALONE), None);
    s.run(100_000);
    let early = attacker_wins(3, &play(&s));
    s.run(500_000);
    let late = attacker_wins(3, &play(&s));
    println!("three players: a perfect attacker wins {early:.4} and later {late:.4}");
    assert!(late < 0.6 * early && late < 0.04, "{early} {late}");
}

/// With two players one free opponent and all of them are the same thing.
#[test]
fn two_players_have_one_other_seat() {
    let guests = Some(Guests { weak: Weak::Honest, chance: 0.2 });
    let [one, all] = [ALONE, ALL].map(|free| {
        let mut s = solver(2, real(4).free_opponents(free), guests);
        s.run(3_000);
        run_state(&s)
    });
    assert_eq!(one, all);
}

/// Two players: the play that comes out is the restricted Nash response, solved exactly over the
/// whole tree by another program (`cfr::Cfr`), for two weak players and two chances: on one thread
/// with every hand, on two and on four with copies, whole numbers and some of the hands. What a
/// run without free opponents finds instead loses far more to a perfect attacker.
#[test]
fn two_players_learn_the_restricted_nash_response() {
    for weak in [Weak::Honest, Weak::Station] {
        for chance in [0.1, 0.3] {
            let exact = restricted_nash_response(weak, chance);
            let best = worth(&exact, weak, chance);
            let line = |name: &str, ours: &dyn Policy| {
                let left = best - worth(ours, weak, chance);
                println!(
                    "{weak:?} {chance}, {name}: wins {:.4} from it, a perfect attacker wins {:.4}; {left:.4} short of the best",
                    wins(ours, weak),
                    loses(ours)
                );
                (left, loses(ours))
            };
            line("exact", &exact);
            let guests = Some(Guests { weak, chance });
            let mut built = solver(2, config(1), guests);
            built.run(200_000);
            let (_, built) = line("no free opponents", &play(&built));
            let compact = config(1).compact(1_000.0);
            for (name, cfg) in [
                ("1 thread", config(1)),
                ("2 threads, 2 hands", compact.hands_per_deal(2).threads(2)),
                ("4 threads", compact.threads(4)),
            ] {
                let mut s = solver(2, cfg.free_opponents(ALONE), guests);
                s.run(400_000);
                let (left, lost) = line(name, &play(&s));
                // Never better than the best, and close to it.
                assert!((-1e-6..0.03).contains(&left), "{left}");
                assert!(lost < loses(&exact) + 0.035 && lost < 0.6 * built, "{lost}, {built}");
            }
        }
    }
}

/// Three players, two of them weak now and then. With one free opponent at a time a perfect attacker
/// alone among ours wins a fraction of what the same attacker wins without them, and less than
/// where all others are free; and ours wins as much from weak players only, or nearly.
#[test]
fn three_players_give_a_perfect_attacker_less() {
    for (weak, chance, least) in [(Weak::Honest, 0.1, 1.0), (Weak::Station, 0.3, 0.9)] {
        let guests = Some(Guests { weak, chance });
        let learn = |name: &str, cfg: MccfrConfig| {
            let mut s = solver(3, cfg, guests);
            s.run(600_000);
            let ours = play(&s);
            let (won, lost) = (wins_from_all(3, &ours, weak), attacker_wins(3, &ours));
            println!("{weak:?} {chance}, {name}: wins {won:+.4} from weak players only, a perfect attacker wins {lost:.4}");
            (won, lost)
        };
        let compact = config(7).compact(1_000.0).threads(4);
        let [built, all, one, four] = std::thread::scope(|scope| {
            [
                ("no free opponents", config(6)),
                ("all free", config(7).free_opponents(ALL)),
                ("one free", config(7).free_opponents(ALONE)),
                ("one free, 4 threads", compact.free_opponents(ALONE)),
            ]
            .map(|(name, cfg)| scope.spawn(move || learn(name, cfg)))
            .map(|t| t.join().unwrap())
        });
        for one in [one, four] {
            assert!(one.1 < 0.5 * built.1 && one.1 < all.1, "{one:?}, {all:?}, {built:?}");
            assert!(one.0 > least * built.0, "{one:?}, {built:?}");
        }
    }
}

/// In a round of theirs a free opponent learns and ours is added to the average. In a round of ours,
/// ours learns and nothing is added.
#[test]
fn each_round_teaches_one_side() {
    let guests = Some(Guests { weak: Weak::Honest, chance: 0.2 });
    for alone in [true, false] {
        let mut s = solver(3, config(4).free_opponents(FreeOpponents { ours: 2, theirs: 1, alone }), guests);
        let groups = s.dense_layout().unwrap().groups();
        let ours = |s: &Table| {
            let (mut regrets, mut sums) = (Vec::new(), Vec::new());
            s.for_each_dense_set(0..groups, |_, r, x| {
                regrets.extend_from_slice(r);
                sums.extend_from_slice(x);
            });
            (regrets, sums)
        };
        for t in 1..=60 {
            let (before, theirs) = (ours(&s), free(&s));
            s.iterate();
            let (after, now) = (ours(&s), free(&s));
            let is_theirs = t % 3 == 0;
            assert_eq!((before.0 == after.0, theirs == now), (is_theirs, !is_theirs), "round {t}");
            assert_eq!(before.1 == after.1, !is_theirs, "round {t}");
        }
    }
}

/// Every whole number any thread added to any regret, ours or theirs, is there, and every
/// strategy, after stretches of all lengths and after the run was saved and resumed.
#[test]
fn no_update_is_lost() {
    let dir = TempDir::new("free-exact");
    let path = dir.file("run.ckpt");
    let scale = 1_000.0;
    let held = |s: &Table| {
        let groups = s.dense_layout().unwrap().groups();
        let (mut regrets, mut sums) = (0i64, 0.0);
        s.for_each_dense_set(0..groups, |_, r, x| {
            regrets += r.iter().map(|x| (x * scale).round() as i64).sum::<i64>();
            sums += x.iter().sum::<f64>();
        });
        regrets += free(s).iter().map(|x| (x * scale).round() as i64).sum::<i64>();
        (regrets, sums)
    };
    for free_opponents in [ALONE, ALL, FreeOpponents { ours: 2, theirs: 3, alone: true }] {
        for merge_every in [0, 1, 8, 64] {
            let guests = Guests { weak: Weak::Honest, chance: 0.3 };
            let sharing = Sharing { patient: true, merge_every };
            let mut s = solver(3, config(8).compact(scale).threads(4).free_opponents(free_opponents), Some(guests));
            s.set_sharing(sharing);
            s.count_updates();
            let mut before = (0, 0.0);
            let check = |s: &Table, before: (i64, f64)| {
                let (added, now) = (s.added(), held(s));
                assert_eq!(now.0 - before.0, added.regrets, "{free_opponents:?}, {merge_every}");
                assert!((now.1 - before.1 - added.strategies as f64).abs() < 1e-3, "{free_opponents:?}, {merge_every}");
                now
            };
            for rounds in [1, 2, 60, 300, 5_000] {
                s.run(rounds);
                check(&s, before);
            }
            for threads in [2, 6, 1, 4] {
                before = check(&s, before);
                s.save(&path).unwrap();
                let game = Toy::new(Leduc::new(3));
                let layout = game.layout();
                s = Mccfr::resume_every_hand(game, layout, &path).unwrap();
                s.set_visitors(Some(Arc::new(guests)));
                s.set_sharing(sharing);
                s.set_threads(threads);
                s.count_updates();
                s.run(2_000);
            }
            check(&s, before);
        }
    }
}

/// Stopped, saved and resumed, wherever it was in the turns, the run is the unbroken one.
#[test]
fn a_resumed_run_is_the_unbroken_one() {
    let dir = TempDir::new("free-resume");
    let path = dir.file("run.ckpt");
    let guests = Guests { weak: Weak::Honest, chance: 0.2 };
    let resume = || {
        let game = Toy::new(Leduc::new(3));
        let layout = game.layout();
        Mccfr::resume_every_hand(game, layout, &path)
    };
    let two_in_three = FreeOpponents { ours: 2, theirs: 1, alone: true };
    for (cfg, free_opponents) in [(config(6), ALONE), (real(6), ALL), (real(6), two_in_three)] {
        let cfg = cfg.free_opponents(free_opponents);
        for guests in [Some(guests), None] {
            for stop in [3_700, 3_701, 3_702] {
                let mut whole = solver(3, cfg, guests);
                whole.run(9_000);
                let mut first = solver(3, cfg, guests);
                first.run(stop);
                first.save(&path).unwrap();
                let mut rest = resume().unwrap();
                assert_eq!(rest.config(), first.config());
                assert_eq!(rest.config().free_opponents, cfg.free_opponents);
                assert_eq!(rest.visitors_are_missing(), guests.is_some());
                if let Some(guests) = guests {
                    rest.set_visitors(Some(Arc::new(guests)));
                }
                rest.run(9_000 - stop);
                assert_eq!(run_state(&rest), run_state(&whole));
                assert_eq!(free(&rest), free(&whole));
                assert!(free(&rest).iter().any(|&r| r != 0.0));
            }
        }
    }
}

/// A run that had weak players at the table and lost them in a resume doesn't train on.
#[test]
#[should_panic(expected = "this run has visitors by its settings")]
fn a_resumed_run_does_not_go_on_without_them() {
    resumed_with(None);
}

#[test]
#[should_panic(expected = "this run has other visitors than those")]
fn a_resumed_run_does_not_go_on_with_others() {
    resumed_with(Some(Guests { weak: Weak::Honest, chance: 0.21 }));
}

fn resumed_with(guests: Option<Guests>) {
    let dir = TempDir::new(&format!("free-refused-{}", guests.is_some()));
    let path = dir.file("run.ckpt");
    let mut s = solver(2, config(1), Some(Guests { weak: Weak::Honest, chance: 0.2 }));
    s.run(100);
    s.save(&path).unwrap();
    let game = Toy::new(Leduc::new(2));
    let layout = game.layout();
    let mut s = Mccfr::resume_every_hand(game, layout, &path).unwrap();
    if let Some(guests) = guests {
        s.set_visitors(Some(Arc::new(guests)));
    }
    s.run(1);
}

/// Without free opponents and visitors the file is the one it was, byte for byte in its settings:
/// the tags an older build knows.
#[test]
fn a_plain_run_s_file_is_the_one_it_was() {
    let dir = TempDir::new("free-bytes");
    let path = dir.file("run.ckpt");
    let bytes = |cfg: MccfrConfig, guests| {
        let mut s = solver(2, cfg, guests);
        s.run(500);
        s.save(&path).unwrap();
        std::fs::read(&path).unwrap()
    };
    let guests = Some(Guests { weak: Weak::Honest, chance: 0.2 });
    let plain = bytes(config(1), None);
    let tag = |file: &[u8]| {
        // Where the two files first differ is the sampling tag.
        let at = plain.iter().zip(file).position(|(a, b)| a != b).unwrap();
        (plain[at], file[at])
    };
    assert_eq!(tag(&bytes(config(1).hands_per_deal(2), None)), (2, 3));
    assert_eq!(tag(&bytes(config(1), guests)), (2, 4));
    assert_eq!(tag(&bytes(config(1).free_opponents(ALONE), None)), (2, 4));
}

/// The memory they take: as many regrets again, and nothing else.
#[test]
fn they_take_one_more_set_of_regrets() {
    let with = |cfg| solver(3, cfg, None).memory();
    let (one, two) = (with(config(1).compact(100.0)), with(config(1).compact(100.0).free_opponents(ALONE)));
    assert_eq!((one.slots, one.info_sets, one.strategy_bytes), (two.slots, two.info_sets, two.strategy_bytes));
    assert_eq!(2 * one.regret_bytes, two.regret_bytes);
}

#[test]
#[should_panic(expected = "free opponents are for every-hand runs only")]
fn todays_trainer_refuses_them() {
    let game = Toy::new(Leduc::new(2));
    let layout = game.layout();
    Mccfr::dense(game, MccfrConfig::new(Sampling::External, 1).free_opponents(ALONE), layout);
}

#[test]
#[should_panic(expected = "each have a turn")]
fn both_have_a_turn() {
    solver(2, config(1).free_opponents(FreeOpponents { theirs: 0, ..ALONE }), None);
}

/// How far from the exact answer a run is after as many rounds, by how the rounds are split
/// between ours and the free opponents. Two players, the mean of eight runs.
#[test]
#[ignore = "a comparison, minutes: which split of the rounds is best"]
fn which_split() {
    for (weak, chance) in [(Weak::Honest, 0.1), (Weak::Honest, 0.3), (Weak::Station, 0.1), (Weak::Station, 0.3)] {
        let best = worth(&restricted_nash_response(weak, chance), weak, chance);
        for rounds in [20_000u64, 60_000, 200_000] {
            let left = |(ours, theirs): (u32, u32)| {
                let runs: Vec<f64> = (0..8)
                    .map(|seed| {
                        let cfg = config(100 + seed).linear(rounds * 27 / 4000, rounds * 27 / 100);
                        let mut s = solver(2, cfg.free_opponents(FreeOpponents { ours, theirs, alone: true }), Some(Guests { weak, chance }));
                        s.run(rounds);
                        best - worth(&play(&s), weak, chance)
                    })
                    .collect();
                let mean = runs.iter().sum::<f64>() / 8.0;
                let var = runs.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / 7.0;
                format!("{ours}:{theirs} {mean:.4} ± {:.4}", (var / 8.0).sqrt())
            };
            println!("{weak:?} {chance}, {rounds} rounds, short of the best by ours:theirs: {}", [(3, 1), (2, 1), (1, 1), (1, 2), (1, 3), (1, 5)].map(left).join(", "));
        }
    }
}

/// The same with three players, where what a perfect attacker wins can be computed but not the
/// best answer. The mean of four runs.
#[test]
#[ignore = "a comparison, minutes: which split of the rounds is best with three players"]
fn which_split_with_three() {
    for (weak, chance) in [(Weak::Honest, 0.0), (Weak::Honest, 0.1), (Weak::Station, 0.1), (Weak::Honest, 0.3)] {
        for rounds in [100_000u64, 400_000] {
            let each = |(ours, theirs): (u32, u32)| {
                let runs: Vec<[f64; 2]> = (0..4)
                    .map(|seed| {
                        let cfg = config(200 + seed).linear(rounds * 27 / 4000, rounds * 27 / 100);
                        let cfg = if theirs > 0 { cfg.free_opponents(FreeOpponents { ours, theirs, alone: true }) } else { cfg };
                        let mut s = solver(3, cfg, (chance > 0.0).then_some(Guests { weak, chance }));
                        s.run(rounds);
                        let ours = play(&s);
                        [wins_from_all(3, &ours, weak), attacker_wins(3, &ours)]
                    })
                    .collect();
                let mean = |i: usize| runs.iter().map(|x| x[i]).sum::<f64>() / 4.0;
                let sd = (runs.iter().map(|x| (x[1] - mean(1)).powi(2)).sum::<f64>() / 12.0).sqrt();
                format!("{ours}:{theirs} {:.3} and {:.4} ± {sd:.4}", mean(0), mean(1))
            };
            println!(
                "{weak:?} {chance}, {rounds} rounds, won from weak players only and by a perfect attacker, by ours:theirs (1:0: no free opponents): {}",
                [(1, 0), (2, 1), (1, 1), (1, 2), (1, 3)].map(each).join(", ")
            );
        }
    }
}

/// The table of `weak_seats/TWO_SETS.md`: three players, the mean of two runs of 2.4 million rounds,
/// with the discounts of a real run.
#[test]
#[ignore = "a table, minutes"]
fn three_player_table() {
    let forms = [("no free opponents", None), ("all free", Some(ALL)), ("one free", Some(ALONE))];
    let cases =
        [(Weak::Honest, 0.0), (Weak::Honest, 0.1), (Weak::Honest, 0.3), (Weak::Station, 0.1), (Weak::Station, 0.3)];
    std::thread::scope(|scope| {
        for (name, free) in forms {
            scope.spawn(move || {
                for (weak, chance) in cases {
                    let [a, b] = [300, 301].map(|seed| {
                        let mut cfg = config(seed).linear(16_200, 648_000);
                        cfg.free_opponents = free;
                        let mut s = solver(3, cfg, (chance > 0.0).then_some(Guests { weak, chance }));
                        s.run(2_400_000);
                        let ours = play(&s);
                        [wins_from_all(3, &ours, weak), attacker_wins(3, &ours)]
                    });
                    let mean = |i: usize| (a[i] + b[i]) / 2.0;
                    println!(
                        "{weak:?} {chance}, {name}: wins {:+.4} from weak players only, a perfect attacker wins {:.4} ({a:.4?}, {b:.4?})",
                        mean(0),
                        mean(1)
                    );
                }
            });
        }
    });
}

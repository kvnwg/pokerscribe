//! The rake and per-seat stacks in the arena (Phase 10): raked pots pay as nlhe's raked
//! payouts, raked all-in equity is the average of the raked payouts over the boards, a
//! match's figures are net of the rake and add up with the house's take, identical agents
//! still tie, AIVAT agrees with the main figure under rake, and the seats get their own
//! stacks, the same in every replay of a deal.

// Loops over seat numbers read better than iterator chains over several arrays at once.
#![allow(clippy::needless_range_loop)]

use std::sync::{Arc, Mutex};

use arena::{
    all_in_equity, all_in_equity_raked, all_in_runout, bots, run_match, Agent, EvalRanker,
    MatchConfig, MatchReport, Pots, Stacks, View,
};
use nlhe::MAX_PLAYERS;
use nlhe::{Action, BruteForceRanker, Card, Chips, Config, Deal, HandRanker, Rake, Rng, State};

const K1: Rake = Rake::new(500, Some(6), true);

/// Rakes with a cap, without one, on every hand, and tiny ones that leave odd chips.
const RAKES: [Rake; 5] = [
    K1,
    Rake::new(1_000, None, false),
    Rake::new(37, None, false),
    Rake::new(500, Some(1), false),
    Rake::new(10_000, None, true),
];

/// A random table: 2 to 6 players, blinds 1 and 2, stacks from 1 to 120 big blinds,
/// sometimes an ante.
fn random_table(rng: &mut Rng) -> Config {
    let n = 2 + rng.below(5) as usize;
    let stacks: Vec<u32> = (0..n).map(|_| 1 + rng.below(240) as u32).collect();
    let ante = if rng.below(4) == 0 { 1 } else { 0 };
    Config::new(&stacks, 1, 2, ante, rng.below(n as u64) as usize).unwrap()
}

/// A hand of random actions; `jam` in 100 raises are all in, none before `jam_from` board
/// cards are up.
fn random_hand(config: &Config, seed: u64, rng: &mut Rng, jam: u64, jam_from: usize) -> State {
    let mut state = State::from_seed(config, seed);
    while state.current_player().is_some() {
        let legal = state.legal_actions();
        let roll = rng.below(100);
        let may_jam = state.board().len() >= jam_from;
        let action = match legal.raise {
            Some(range) if may_jam && roll < jam => Action::RaiseTo(range.max_to),
            Some(range) if roll < jam + 15 => Action::RaiseTo(range.min_to),
            _ if legal.fold && roll >= 85 => Action::Fold,
            _ if legal.check => Action::Check,
            _ => Action::Call,
        };
        state.apply(action).unwrap();
    }
    state
}

/// Ranks in bands, so that ties, split pots and hands that can't win come up often.
struct Bands;
impl HandRanker for Bands {
    fn rank7(&self, cards: &[Card; 7]) -> u32 {
        EvalRanker.rank7(cards) / 400
    }
}

fn ranks(state: &State, ranker: &impl HandRanker) -> [u32; MAX_PLAYERS] {
    let mut out = [0; MAX_PLAYERS];
    let board = state.deal().board;
    for seat in 0..state.num_players() {
        if !state.is_folded(seat) {
            let [a, b] = state.hole_cards(seat);
            out[seat] = ranker.rank7(&[a, b, board[0], board[1], board[2], board[3], board[4]]);
        }
    }
    out
}

#[test]
fn raked_pots_pay_every_showdown_like_the_engine() {
    let mut rng = Rng::new(10);
    let (mut raked, mut side_pots, mut dead) = (0, 0, 0);
    for seed in 0..20_000 {
        let config = random_table(&mut rng);
        let state = random_hand(&config, seed, &mut rng, 30, 0);
        let n = state.num_players();
        let rake = RAKES[seed as usize % RAKES.len()];
        let taken = state.rake(&rake).unwrap();
        let pots = Pots::of_raked(&state, &rake);
        assert_eq!((pots.rake(), pots.total()), (taken, state.pot()));
        let banded = seed % 2 == 0;
        let r = if banded {
            ranks(&state, &Bands)
        } else {
            ranks(&state, &EvalRanker)
        };
        let won = pots.winnings(&r);
        let expected = if banded {
            state.raked_final_stacks(&Bands, &rake).unwrap()
        } else {
            state.raked_final_stacks(&EvalRanker, &rake).unwrap()
        };
        for seat in 0..n {
            assert_eq!(
                state.stacks()[seat] + won[seat],
                expected[seat],
                "seed {seed}, seat {seat}, {rake:?}: {:?}",
                state.history()
            );
        }
        // Without the rake, the same pots pay as before.
        let plain = Pots::of(&state).winnings(&r);
        assert_eq!(Pots::of(&state).with_rake(0).winnings(&r), plain);
        raked += (taken > 0) as u32;
        if state.active_mask().count_ones() >= 2 && taken > 0 {
            side_pots += (state.pots().as_slice().len() > 1) as u32;
            dead += won[..n]
                .iter()
                .enumerate()
                .any(|(s, &w)| w == 0 && !state.is_folded(s)) as u32;
        }
    }
    assert!(
        raked > 5_000 && side_pots > 500 && dead > 500,
        "{raked} raked, {side_pots} with side pots, {dead} with a live hand that won nothing"
    );
}

/// The raked expected result per seat by brute force: the betting replayed in the engine
/// on every board that could still come, paid with the rake by the engine.
fn replayed(state: &State, known: usize, rake: &Rake) -> [f64; MAX_PLAYERS] {
    let n = state.num_players();
    let config = Config::new(
        state.starting_stacks(),
        state.small_blind(),
        state.big_blind(),
        state.ante(),
        state.button(),
    )
    .unwrap();
    let original = *state.deal();
    let used: Vec<Card> = original.hole[..n]
        .iter()
        .flatten()
        .chain(&original.board[..known])
        .copied()
        .collect();
    let stub: Vec<Card> = (0..52).filter(|c| !used.contains(c)).collect();
    let mut total = [0.0; MAX_PLAYERS];
    let mut boards = 0.0;
    let mut finish = |rest: &[Card]| {
        let mut board = original.board;
        board[known..].copy_from_slice(rest);
        let mut replay =
            State::new(&config, Deal::new(&original.hole[..n], board).unwrap()).unwrap();
        for m in state.history() {
            replay.apply(m.action).unwrap();
        }
        let payouts = replay.raked_payouts(&BruteForceRanker, rake).unwrap();
        for seat in 0..n {
            total[seat] += payouts[seat] as f64;
        }
        boards += 1.0;
    };
    match 5 - known {
        1 => stub.iter().for_each(|&a| finish(&[a])),
        2 => {
            for (i, &a) in stub.iter().enumerate() {
                for &b in &stub[i + 1..] {
                    finish(&[a, b]);
                }
            }
        }
        other => panic!("{other} cards to come is too many to replay"),
    }
    total.map(|t| t / boards)
}

#[test]
fn raked_all_in_equity_equals_replaying_every_board() {
    let mut rng = Rng::new(17);
    let (mut flops, mut turns, mut side_pots) = (0, 0, 0);
    let mut seed = 0;
    while flops < 12 || turns < 60 {
        seed += 1;
        let config = random_table(&mut rng);
        let state = random_hand(&config, seed, &mut rng, 35, 3);
        let Some(known) = all_in_runout(&state) else {
            continue;
        };
        match known {
            3 if flops < 12 => flops += 1,
            4 if turns < 60 => turns += 1,
            _ => continue,
        }
        let n = state.num_players();
        side_pots += (state.pots().as_slice().len() > 1) as u32;
        let rake = RAKES[seed as usize % RAKES.len()];
        let fast = all_in_equity_raked(&state, None, &rake).unwrap();
        let slow = replayed(&state, known, &rake);
        for seat in 0..n {
            assert!(
                (fast[seat] - slow[seat]).abs() < 1e-9,
                "seed {seed}, seat {seat}, {rake:?}: {} against {} by replay",
                fast[seat],
                slow[seat]
            );
        }
        let taken = state.rake(&rake).unwrap() as f64;
        assert!((fast[..n].iter().sum::<f64>() + taken).abs() < 1e-9);
        // No rake is the plain equity, to the bit.
        assert_eq!(
            all_in_equity_raked(&state, None, &Rake::NONE),
            all_in_equity(&state, None)
        );
    }
    assert!(side_pots >= 10, "{side_pots} hands with side pots");
}

fn report(config: &MatchConfig, agents: &[&str]) -> MatchReport {
    let agents: Vec<Agent> = agents.iter().map(|a| bots::builtin(a).unwrap()).collect();
    run_match(config, &agents).unwrap()
}

#[test]
fn a_raked_match_is_net_of_the_rake_and_adds_up() {
    let k1 = format::Rake::K1;
    for (players, lineup) in [(2, vec![0, 1]), (6, vec![1, 0, 0, 0, 0, 0])] {
        let config = MatchConfig {
            threads: 2,
            ..MatchConfig::new(&lineup, 600, 3).with_aivat().with_rake(k1)
        };
        let r = report(&config, &["tag", "mixed-loose"]);
        let rake = r.rake.as_ref().expect("a raked match reports the rake");
        assert_eq!(rake.structure, "5,3,nfnd");
        assert!(rake.bb_per_100_hands > 0.0 && rake.raked_hands > 0);
        assert!(rake.flop_share > 0.0 && rake.flop_share <= 1.0);
        // Per seat held: what the agents win plus what the house takes is nothing, in
        // real chips, after all-in equity, and what they pay is the house's take.
        let seats = |x: &dyn Fn(&arena::AgentResult) -> f64| -> f64 {
            r.results.iter().map(|a| x(a) * a.seats as f64).sum::<f64>() / players as f64
        };
        let house = rake.bb_per_100_hands / players as f64;
        assert!((seats(&|a| a.actual_bb_per_100) + house).abs() < 1e-6);
        assert!((seats(&|a| a.bb_per_100) + house).abs() < 1e-6);
        let paid = seats(&|a| a.rake_paid_bb_per_100.unwrap());
        assert!((paid - house).abs() < 1e-6, "{paid} against {house}");
        // AIVAT agrees with the main figure.
        for a in &r.results {
            let aivat = a.aivat.as_ref().unwrap();
            let se = aivat.minus_main_se.unwrap();
            assert!(aivat.minus_main.abs() < 3.0 * se, "{}: {aivat:?}", a.agent);
            assert_eq!(aivat.unexplained_decisions, 0);
        }
        let text = r.summary();
        assert!(
            text.contains("rake 5,3,nfnd") && text.contains("rake paid"),
            "{text}"
        );
        // The JSON keeps the rake, and reads back (numbers to within rounding of the text).
        let json = r.to_json();
        assert!(json.contains("\"rake\"") && json.contains("rake_paid_bb_per_100"));
        let back = MatchReport::from_json(&json).unwrap();
        assert_eq!(back.config, r.config);
        let (x, y) = (back.rake.unwrap(), rake);
        assert_eq!((&x.structure, x.raked_hands), (&y.structure, y.raked_hands));
        assert!((x.bb_per_100_hands - y.bb_per_100_hands).abs() < 1e-9);
        for (a, b) in back.results.iter().zip(&r.results) {
            let (p, q) = (
                a.rake_paid_bb_per_100.unwrap(),
                b.rake_paid_bb_per_100.unwrap(),
            );
            assert!((p - q).abs() < 1e-9);
        }
    }
}

#[test]
fn identical_agents_tie_under_rake_and_each_pays_half() {
    // The same agent twice, with the same random numbers in every replay: each deal's two
    // replays mirror each other, so the two results are the same and each pays half.
    let config = MatchConfig {
        shared_randomness: true,
        threads: 2,
        ..MatchConfig::heads_up(800, 9)
            .with_aivat()
            .with_rake(format::Rake::K1)
    };
    let r = report(&config, &["mixed", "mixed"]);
    let (a, b) = (&r.results[0], &r.results[1]);
    let house = r.rake.as_ref().unwrap().bb_per_100_hands;
    assert!((a.bb_per_100 - b.bb_per_100).abs() < 1e-9);
    assert!((a.bb_per_100 + house / 2.0).abs() < 1e-6);
    let (x, y) = (a.aivat.as_ref().unwrap(), b.aivat.as_ref().unwrap());
    assert!((x.bb_per_100 - y.bb_per_100).abs() < 1e-6, "{x:?} {y:?}");
    assert!(x.corrected_decisions > 0);
}

#[test]
fn no_rake_and_equal_stacks_leave_the_match_and_its_json_as_they_were() {
    let plain = MatchConfig {
        threads: 1,
        ..MatchConfig::heads_up(300, 5).with_aivat()
    };
    let explicit = MatchConfig {
        rake: format::Rake::NONE,
        stacks: Stacks::Equal,
        ..plain.clone()
    };
    let a = report(&plain, &["tag", "mixed"]);
    let b = report(&explicit, &["tag", "mixed"]);
    assert_eq!(a.results, b.results);
    let json = a.to_json();
    assert!(a.rake.is_none());
    for key in ["\"rake\"", "\"stacks\"", "rake_paid"] {
        assert!(!json.contains(key), "{key} in {json}");
    }
    // A report with neither reads back with neither.
    let back = MatchReport::from_json(&json).unwrap();
    assert_eq!(back.config, plain);
    assert!(back.rake.is_none());
    assert!(back
        .results
        .iter()
        .all(|r| r.rake_paid_bb_per_100.is_none()));
}

/// Records each hand's starting stacks as the seat's player saw them.
fn recorder(seen: Arc<Mutex<Vec<Vec<Chips>>>>) -> Agent {
    Agent::new("recorder", move || {
        let seen = seen.clone();
        Box::new(move |view: &View<'_>| {
            if view
                .history()
                .iter()
                .all(|m| m.seat as usize != view.seat())
            {
                seen.lock().unwrap().push(view.starting_stacks().to_vec());
            }
            view.check_or_call()
        })
    })
}

#[test]
fn seats_keep_their_own_stacks() {
    let seen = Arc::new(Mutex::new(Vec::new()));
    let config = MatchConfig {
        threads: 1,
        ..MatchConfig::new(&[0, 0, 0], 50, 2)
            .plain()
            .with_stacks(Stacks::Seats(vec![500, 2_000, 9_000]))
    };
    run_match(&config, &[recorder(seen.clone())]).unwrap();
    let seen = seen.lock().unwrap();
    assert!(!seen.is_empty());
    assert!(seen.iter().all(|s| s == &[500, 2_000, 9_000]));
}

#[test]
fn drawn_stacks_change_by_deal_and_repeat_in_its_replays() {
    let choices = vec![1_500, 4_000, 25_000];
    let config = MatchConfig {
        threads: 1,
        ..MatchConfig::heads_up(300, 4).with_stacks(Stacks::Drawn(choices.clone()))
    };
    // The stacks are read at the first decision of each hand, whoever makes it; the two
    // agents are told apart so that the match is replayed.
    let seen = Arc::new(Mutex::new(Vec::<(u64, Vec<Chips>)>::new()));
    let first = |name: &'static str| {
        let log = seen.clone();
        Agent::new(name, move || {
            let log = log.clone();
            Box::new(move |view: &View<'_>| {
                if view.history().is_empty() {
                    log.lock()
                        .unwrap()
                        .push((view.board().len() as u64, view.starting_stacks().to_vec()));
                }
                view.check_or_call()
            })
        })
    };
    run_match(&config, &[first("a"), first("b")]).unwrap();
    let seen = seen.lock().unwrap();
    assert_eq!(seen.len(), 600, "one first decision a hand");
    // The two replays of each deal start from the same stacks.
    for pair in seen.chunks(2) {
        assert_eq!(pair[0].1, pair[1].1);
    }
    let distinct: std::collections::HashSet<&Vec<Chips>> = seen.iter().map(|x| &x.1).collect();
    assert!(
        distinct.len() >= 8,
        "{} different pairs of stacks",
        distinct.len()
    );
    assert!(seen.iter().all(|x| x.1.iter().all(|s| choices.contains(s))));
    // The draw is the config's, from the deal's seed alone.
    assert_eq!(config.stacks_for(77), config.stacks_for(77));
    // A whole match repeats.
    let tag = || -> Vec<Agent> {
        vec![
            bots::builtin("tag").unwrap(),
            bots::builtin("mixed").unwrap(),
        ]
    };
    let config = MatchConfig {
        threads: 3,
        ..MatchConfig::heads_up(400, 8).with_stacks(Stacks::parse("uneven", 100).unwrap())
    };
    let a = run_match(&config, &tag()).unwrap();
    let b = run_match(
        &MatchConfig {
            threads: 1,
            ..config.clone()
        },
        &tag(),
    )
    .unwrap();
    assert_eq!(a.results, b.results);
    assert!(a.summary().contains("stacks drawn from"));
}

#[test]
fn drawn_stacks_are_the_same_in_every_rotation_of_a_deal() {
    // Three and six seats, a different agent in each: duplicate play rotates the agents
    // round the seats, and every rotation of a deal starts from the same stack at each seat
    // (the stacks belong to the seats, drawn from the deal's seed alone).
    for players in [3usize, 6] {
        let choices = vec![800, 2_000, 5_000, 12_000];
        let lineup: Vec<usize> = (0..players).collect();
        let config = MatchConfig {
            threads: 1,
            ..MatchConfig::new(&lineup, 40, 9).with_stacks(Stacks::Drawn(choices.clone()))
        };
        let seen = Arc::new(Mutex::new(Vec::<(String, Vec<Chips>)>::new()));
        let agents: Vec<Agent> = (0..players)
            .map(|i| {
                let log = seen.clone();
                let name = format!("agent{i}");
                let me = name.clone();
                Agent::new(&name, move || {
                    let (log, me) = (log.clone(), me.clone());
                    Box::new(move |view: &View<'_>| {
                        if view.history().is_empty() {
                            log.lock()
                                .unwrap()
                                .push((me.clone(), view.starting_stacks().to_vec()));
                        }
                        view.check_or_call()
                    })
                })
            })
            .collect();
        let report = run_match(&config, &agents).unwrap();
        let replays = report.replays_per_deal;
        assert!(replays >= players, "{players} seats: {replays} replays");
        let seen = seen.lock().unwrap();
        assert_eq!(seen.len() as u64, report.hands, "one first decision a hand");
        let mut distinct = std::collections::HashSet::new();
        for (deal, plays) in seen.chunks(replays).enumerate() {
            // Every rotation starts from the deal's stacks, seat by seat.
            let want = config.stacks_for(arena::mix(config.seed, deal as u64));
            for (who, stacks) in plays {
                assert_eq!(stacks, &want, "{players} seats, deal {deal}, {who}");
            }
            // And the agents did rotate: the first to act is not always the same one.
            let first: std::collections::HashSet<&String> = plays.iter().map(|p| &p.0).collect();
            assert!(first.len() > 1, "{players} seats, deal {deal}");
            distinct.insert(want);
        }
        assert!(distinct.len() > 10, "{} different draws", distinct.len());
    }
}

#[test]
fn stack_and_rake_settings_are_checked() {
    let agents = [
        bots::builtin("call").unwrap(),
        bots::builtin("tag").unwrap(),
    ];
    let bad = [
        MatchConfig::heads_up(10, 1).with_stacks(Stacks::Seats(vec![100])),
        MatchConfig::heads_up(10, 1).with_stacks(Stacks::Seats(vec![100, 0])),
        MatchConfig::heads_up(10, 1).with_stacks(Stacks::Drawn(vec![])),
        MatchConfig::heads_up(10, 1).with_stacks(Stacks::Drawn(vec![0, 100])),
        MatchConfig::heads_up(10, 1).with_rake(format::Rake {
            percent: 101.0,
            cap_bb: None,
            no_flop_no_drop: false,
        }),
    ];
    for config in bad {
        assert!(run_match(&config, &agents).is_err(), "{config:?}");
    }
    assert_eq!(
        Stacks::parse("seats:20,100", 100).unwrap(),
        Stacks::Seats(vec![2_000, 10_000])
    );
    assert_eq!(
        Stacks::parse("drawn:8,12", 50).unwrap(),
        Stacks::Drawn(vec![400, 600])
    );
    assert_eq!(
        Stacks::parse("tourney", 100).unwrap(),
        Stacks::Drawn(arena::TOURNEY_BB.iter().map(|b| b * 100).collect())
    );
    assert!(Stacks::parse("seats:", 100).is_err());
    assert!(Stacks::parse("lumpy", 100).is_err());
    // The view shows the rake.
    let config = Config::new(&[1_000, 1_000], 50, 100, 0, 0).unwrap();
    let state = State::from_seed(&config, 1);
    assert_eq!(View::new(&state, 0, 0).rake(), Rake::NONE);
    assert_eq!(View::new(&state, 0, 0).with_rake(K1).rake(), K1);
}

#[test]
fn aivat_never_rakes_an_uncalled_bet() {
    use arena::{checkdown_raked, Stakes};
    // An uncapped 5%: K1's cap of 6 chips would take the same from either pot here.
    let five = Rake::new(500, None, true);
    let ranker = BruteForceRanker;

    // Heads-up, 10,000 chips: the small blind limps, the big blind checks, then bets 200
    // into 200 on the flop and the small blind folds. The 200 goes back and the called pot
    // of 200 pays 10: the big blind wins 90, as nlhe pays.
    let config = Config::new(&[10_000, 10_000], 50, 100, 0, 0).unwrap();
    let mut state = State::from_seed(&config, 3);
    state.apply(Action::Call).unwrap();
    state.apply(Action::Check).unwrap();
    assert_eq!(state.street().board_len(), 3);
    let bettor = state.current_player().unwrap();
    state.apply(Action::RaiseTo(200)).unwrap();
    let folder = state.current_player().unwrap();
    let stakes = Stakes::after(&state, Action::Fold);
    assert_eq!(stakes.uncalled(), (bettor, 200));
    let v = stakes.decided_raked(&five, true);
    state.apply(Action::Fold).unwrap();
    let paid = state.raked_payouts(&ranker, &five).unwrap();
    assert_eq!((v[bettor], v[folder]), (90.0, -100.0));
    assert_eq!(
        (v[bettor], v[folder]),
        (paid[bettor] as f64, paid[folder] as f64)
    );
    // Without a rake, the same as before: the bettor wins the 100 the folder put in.
    assert_eq!(stakes.decided_raked(&Rake::NONE, true)[bettor], 100.0);

    // An all-in called for less: 3,000 against 10,000, the big blind raises to 5,000 and
    // the small blind calls all in. The 2,000 nobody matched goes back before the rake:
    // on every full board the check-down pays what nlhe pays, to the chip (one pot, and
    // the rake an even number of chips, so a split has no odd chip).
    let config = Config::new(&[3_000, 10_000], 50, 100, 0, 0).unwrap();
    let mut boards = 0;
    for seed in 0..40 {
        let mut state = State::from_seed(&config, seed);
        state.apply(Action::Call).unwrap();
        state.apply(Action::RaiseTo(5_000)).unwrap();
        let stakes = Stakes::after(&state, Action::Call);
        assert_eq!(stakes.uncalled().1, 2_000);
        state.apply(Action::Call).unwrap();
        assert!(state.is_terminal());
        let paid = state.raked_payouts(&ranker, &five).unwrap();
        let v = checkdown_raked(state.deal(), 2, 5, &stakes, None, &five);
        for seat in 0..2 {
            assert_eq!(v[seat], paid[seat] as f64, "seed {seed} seat {seat}");
        }
        // The house takes 5% of the 6,000 called, not of the 8,000 put in.
        assert_eq!(v[0] + v[1], -300.0);
        boards += 1;
    }
    assert_eq!(boards, 40);
}

#[test]
fn aivat_values_pay_the_rake() {
    use arena::aivat::checkdown;
    use arena::{checkdown_raked, Stakes};
    let mut rng = Rng::new(21);
    let mut checked = 0;
    for seed in 0..400 {
        let config = random_table(&mut rng);
        let mut state = State::from_seed(&config, seed);
        // Into a random point of the hand.
        let stop = rng.below(6);
        for _ in 0..stop {
            let Some(_) = state.current_player() else {
                break;
            };
            let legal = state.legal_actions();
            let action = if legal.check {
                Action::Check
            } else {
                Action::Call
            };
            state.apply(action).unwrap();
        }
        let known = state.street().board_len();
        let stakes = Stakes::of(&state);
        let n = state.num_players();
        let plain = checkdown(state.deal(), n, known, &stakes, Some((200, seed)));
        let none = checkdown_raked(
            state.deal(),
            n,
            known,
            &stakes,
            Some((200, seed)),
            &Rake::NONE,
        );
        assert_eq!(plain, none);
        // The rake is the called pot's: the part of the largest commitment nobody matched
        // (the big blind's before anyone acts, an all-in called for less) goes back first.
        let total: Chips = stakes.committed[..n].iter().sum();
        let mut sorted = stakes.committed[..n].to_vec();
        sorted.sort_unstable();
        let called = total - (sorted[n - 1] - sorted[n - 2]);
        for rake in RAKES {
            let v = checkdown_raked(state.deal(), n, known, &stakes, Some((200, seed)), &rake);
            let ends_now = stakes.active.count_ones() <= 1;
            let taken = rake.amount(called, !ends_now || known >= 3) as f64;
            let sum: f64 = v[..n].iter().sum();
            assert!(
                (sum + taken).abs() < 1e-6,
                "{sum} against a rake of {taken}"
            );
            for seat in 0..n {
                assert!(v[seat] <= plain[seat] + 1e-9);
            }
            checked += 1;
        }
    }
    assert_eq!(checked, 400 * RAKES.len());
    // A hand that ends before the flop pays nothing with no flop no drop, and everything
    // but the rake goes to the seat left.
    let config = Config::new(&[1_000, 1_000], 50, 100, 0, 0).unwrap();
    let mut state = State::from_seed(&config, 1);
    state.apply(Action::RaiseTo(300)).unwrap();
    let mut s = Stakes::of(&state);
    s.active = 1;
    assert_eq!(s.decided_raked(&K1, false)[..2], [100.0, -100.0]);
    assert_eq!(s.decided_raked(&K1, true)[..2], [94.0, -100.0]);
}

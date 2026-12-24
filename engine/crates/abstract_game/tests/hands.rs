//! Table hold'em under the every-hand traversal: the payoffs, the board rows, the update
//! itself against a slow reference, and push-or-fold against its exact solution.

#[path = "../../cfr/tests/common/slow_hands.rs"]
mod slow_hands;

use std::sync::{Arc, OnceLock};

use abstract_game::{
    class_combos, class_from_name, winnings, BoardRows, Bucketer, HandDeal, Limp, Lossless,
    ShareSpec, Size, TableGame, TableMenus, TableRules, TableState, PREFLOP_CLASSES,
};
use cfr::{
    Average, DenseGroup, DenseLayout, HandGame, Mccfr, MccfrConfig, Payoff, Rng, Sampling, Solver,
};
use nlhe::{Card, HandRanker, Rake, Street};
use slow_hands::{Dealt, Slow};

/// [`Made`]'s rows, made once for the tests that use them.
fn made_rows() -> Arc<BoardRows> {
    static ROWS: OnceLock<Arc<BoardRows>> = OnceLock::new();
    ROWS.get_or_init(|| Arc::new(BoardRows::build(&Made, 4)))
        .clone()
}

/// The starting hand before the flop, the kind of made hand after it.
struct Made;

impl Bucketer for Made {
    fn num_buckets(&self, street: Street) -> u64 {
        match street {
            Street::Preflop => 169,
            _ => 20,
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return abstract_game::preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole
            .iter()
            .chain(board)
            .map(|&c| eval::Card::from_index(c).unwrap())
            .collect();
        let high = hole.iter().any(|c| c >> 2 >= 9);
        eval::eval(&cards).category() as u64 * 2 + high as u64
    }
}

fn menus() -> TableMenus {
    use Size::*;
    TableMenus {
        heads_up: [
            vec![vec![Times(2.5), AllIn], vec![AllIn]],
            vec![vec![Pot(0.5), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0)], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        multiway: [
            vec![vec![Times(3.0)], vec![AllIn], vec![]],
            vec![vec![Pot(0.75)], vec![]],
            vec![vec![AllIn], vec![]],
            vec![vec![Pot(1.0)], vec![]],
        ],
        opens: Default::default(),
        limp: Limp::SmallBlind,
    }
}

fn layout<B: Bucketer>(game: &TableGame<B>) -> DenseLayout {
    let buckets = game.buckets();
    DenseLayout::new((0..game.groups() as u32).map(|g| {
        let shape = game.group_shape(g);
        DenseGroup {
            sets: buckets[shape.street.index()],
            actions: shape.actions as usize,
            player: shape.player as usize,
            average: true,
        }
    }))
}

fn rules(rake: bool, ante: u32) -> TableRules {
    TableRules {
        ante,
        rake: if rake {
            Rake {
                basis_points: 500,
                cap: Some(300),
                no_flop_no_drop: true,
            }
        } else {
            Rake::default()
        },
    }
}

fn game(players: usize, stack_bb: u32, rules: TableRules) -> TableGame<Made> {
    TableGame::with_rules(players, stack_bb, rules, &menus(), Made, 1 << 24).unwrap()
}

/// What an ending pays a hand is what the game's own rules pay it, to the chip: split pots
/// with odd chips, antes and a rake included.
#[test]
fn endings_pay_what_the_game_pays() {
    let mut rng = Rng::new(8);
    let mut deal = HandDeal::default();
    let (mut ties, mut odd) = (0, 0);
    for players in 2..=6 {
        for (rake, ante) in [(false, 0), (true, 0), (true, 13)] {
            let game = game(players, 12, rules(rake, ante));
            let endings = game.tree().endings();
            for _ in 0..60 {
                let player = rng.below(players);
                let hands = game.deal_others(&mut deal, player, &mut rng);
                assert_eq!(hands, deal.hands.len());
                let left = 52 - 5 - 2 * (players - 1);
                assert_eq!(hands, left * (left - 1) / 2);
                let mut ranks = vec![0; hands];
                game.hand_ranks(&deal, &mut ranks);
                for _ in 0..300 {
                    let e = rng.below(endings.len());
                    let h = rng.below(hands);
                    let mut all = [0; 6];
                    for (seat, r) in all.iter_mut().enumerate().take(players) {
                        let hole = if seat == player {
                            deal.hands[h]
                        } else {
                            deal.hole[seat]
                        };
                        let b = deal.board;
                        *r = abstract_game::EvalRanker
                            .rank7(&[hole[0], hole[1], b[0], b[1], b[2], b[3], b[4]]);
                    }
                    assert_eq!(all[player], ranks[h]);
                    let won = winnings(&endings[e], players, &all)[player];
                    let expected = (won as f64 - endings[e].committed[player] as f64) / 100.0;
                    let got = match game.payoff(&mut deal, e as u32, player) {
                        Payoff::Same(x) => x,
                        Payoff::Showdown {
                            best,
                            win,
                            tie,
                            lose,
                        } => match ranks[h].cmp(&best) {
                            std::cmp::Ordering::Greater => win,
                            std::cmp::Ordering::Less => lose,
                            std::cmp::Ordering::Equal => {
                                ties += 1;
                                let pot: u32 = endings[e].committed.iter().sum();
                                odd += (!(pot - endings[e].rake).is_multiple_of(2)) as u32;
                                tie
                            }
                        },
                    };
                    assert_eq!(got, expected as f32, "ending {:?}", endings[e]);
                }
            }
        }
    }
    assert!(ties > 500 && odd > 20, "{ties} ties, {odd} with an odd pot");
}

#[test]
fn board_rows_are_the_bucketer() {
    let rows = made_rows();
    // Boards that differ in more than the suits' names.
    assert_eq!(rows.boards(), [1_755, 16_432, 134_459]);
    let mut rng = Rng::new(3);
    for i in 0..200_000 {
        let mut deck: Vec<Card> = (0..52).collect();
        for k in 0..7 {
            let j = k + rng.below(52 - k);
            deck.swap(k, j);
        }
        let board = &deck[2..2 + [0, 3, 4, 5][i % 4]];
        let hole = [deck[0], deck[1]];
        assert_eq!(
            rows.bucket(hole, board),
            Made.bucket(hole, board),
            "{deck:?}"
        );
    }
}

impl Dealt for TableGame<Made> {
    fn state(&self, deal: &HandDeal, player: usize, hand: usize) -> TableState {
        let mut hole = deal.hole.clone();
        hole[player] = deal.hands[hand];
        self.deal(&hole, deal.board)
    }
    fn public(&self, _: &HandDeal) -> u32 {
        unreachable!("a table game deals every card first")
    }
}

fn train(game: TableGame<Made>, cfg: MccfrConfig) -> Mccfr<TableGame<Made>> {
    let layout = layout(&game);
    Mccfr::every_hand(game, cfg, layout)
}

/// On real cards: the traversal's regrets and sums are those of playing every hand by itself
/// through the game's own rules.
#[test]
fn an_update_is_the_sum_over_the_hands() {
    let range = Average::Range {
        every: 1,
        growing: false,
    };
    for (players, stack_bb, rules, rounds, average) in [
        (2, 12, rules(false, 0), 6, Average::Dealt),
        (3, 8, rules(true, 10), 4, Average::Dealt),
        (6, 4, rules(false, 0), 3, Average::Dealt),
        (2, 12, rules(false, 0), 6, range),
        (3, 8, rules(true, 10), 4, range),
        (6, 4, rules(false, 0), 3, range),
    ] {
        let cfg = MccfrConfig::new(Sampling::EveryHand, 5).average(average);
        let slow_game = game(players, stack_bb, rules);
        let mut slow = Slow::new(&slow_game, slow_game.groups(), 5);
        slow.average = average;
        let mut fast = train(game(players, stack_bb, rules), cfg);
        for _ in 0..rounds {
            slow.iterate();
            fast.run(1);
            slow.check(&format!("{players} seats"), &fast, 0.02);
        }
    }
}

/// The hands another player could hold: every one that has no card of the board or of the
/// other hands dealt, and no other. 741 with six players, 1,081 with two.
#[test]
fn another_player_s_hands_are_all_that_nobody_else_blocks() {
    for (players, count) in [(2, 1_081), (3, 990), (6, 741)] {
        let plain = game(players, 10, rules(false, 0));
        let quick = game(players, 10, rules(false, 0)).with_board_rows(made_rows());
        let mut rng = Rng::new(11);
        let mut deal = HandDeal::default();
        for deal_no in 0..30 {
            let player = deal_no % players;
            let hands = plain.deal_others(&mut deal, player, &mut rng);
            for seat in (0..players).filter(|&q| q != player) {
                let mut out: Vec<Card> = deal.board.to_vec();
                for q in (0..players).filter(|&q| q != player && q != seat) {
                    out.extend(deal.hole[q]);
                }
                for (round, street) in Street::ALL.into_iter().enumerate() {
                    let board = &deal.board[..street.board_len()];
                    let mut want = Vec::new();
                    for hi in 0..52 {
                        for lo in 0..hi {
                            if !out.contains(&lo) && !out.contains(&hi) {
                                want.push(Made.bucket([lo, hi], board) as u8);
                            }
                        }
                    }
                    want.sort_unstable();
                    for game in [&plain, &quick] {
                        let mut got = vec![0; hands + cfr::hands::MAX_MORE];
                        game.hand_buckets(&deal, round, &mut got[..hands]);
                        let more = game.more_buckets(&deal, seat, round, &mut got[hands..]);
                        // Its own hand is the first of them.
                        assert_eq!(got[hands] as usize, game.other_bucket(&deal, seat, round));
                        got.truncate(hands + more);
                        assert_eq!(got.len(), count);
                        got.sort_unstable();
                        assert_eq!(got, want);
                    }
                }
            }
        }
    }
}

/// Decision points that share their numbers (design B's groups) add up in the same place.
#[test]
fn shared_storage_adds_up_too() {
    // Two sizes a bet, so that different lines reach the same stacks and pots.
    let mut two = menus();
    two.heads_up[0] = vec![
        vec![Size::Times(2.5), Size::Times(3.0)],
        vec![Size::Pot(1.0)],
    ];
    let shared = || {
        TableGame::new(2, 60, &two, Made, 1 << 24)
            .map(|g| g.shared(&ShareSpec::spr6()).unwrap())
            .unwrap()
    };
    let slow_game = shared();
    assert!(slow_game.groups() < slow_game.tree().len());
    let mut slow = Slow::new(&slow_game, slow_game.groups(), 5);
    let mut fast = train(shared(), MccfrConfig::new(Sampling::EveryHand, 5));
    for _ in 0..3 {
        slow.iterate();
        fast.run(1);
        slow.check("shared", &fast, 0.02);
    }
}

/// Every number of a run, as bits.
fn bits(s: &Mccfr<TableGame<Made>>) -> Vec<(u64, Vec<u64>)> {
    let mut all = Vec::new();
    s.for_each_set(|key, r, sums| {
        all.push((key, r.iter().chain(sums).map(|x| x.to_bits()).collect()));
    });
    all.sort_unstable();
    all
}

#[test]
fn board_rows_change_nothing_but_the_speed() {
    let cfg = MccfrConfig::new(Sampling::EveryHand, 9).compact(100.0);
    let mut plain = train(game(4, 10, rules(false, 0)), cfg);
    let mut quick = train(
        game(4, 10, rules(false, 0)).with_board_rows(made_rows()),
        cfg,
    );
    plain.run(150);
    quick.run(150);
    assert_eq!(bits(&plain), bits(&quick));
}

/// Push-or-fold with 10 big blinds, whose exact solution is `fixtures/push_fold_10bb.txt`
/// (see `push_fold.rs`). The bars are that test's; today's trainer needs 40 million
/// iterations for them.
#[test]
fn push_or_fold_is_the_exact_solution() {
    let jam_only = TableMenus {
        heads_up: [vec![vec![Size::AllIn], vec![]], vec![], vec![], vec![]],
        multiway: Default::default(),
        opens: Default::default(),
        limp: Limp::Nobody,
    };
    let game = TableGame::new(2, 10, &jam_only, Lossless, 100).unwrap();
    assert_eq!(game.tree().len(), 2);
    let groups = DenseLayout::new((0..2).map(|id| DenseGroup {
        sets: 169,
        actions: 2,
        player: game.tree().node(id).player as usize,
        average: true,
    }));
    let mut s = Mccfr::every_hand(game, MccfrConfig::new(Sampling::EveryHand, 1), groups);
    s.run(400_000);
    let mut chance = [[0.0; PREFLOP_CLASSES]; 2];
    s.for_each_set(|key, _, sums| {
        // Fold, then all in or call.
        chance[(key % 2) as usize][(key / 2) as usize] = sums[1] / (sums[0] + sums[1]);
    });
    let text = include_str!("fixtures/push_fold_10bb.txt");
    let (mut loss, mut share, mut exact) = ([0.0; 2], [0.0; 2], [0.0; 2]);
    let mut hands = 0;
    for line in text
        .lines()
        .filter(|l| !l.starts_with('#') && !l.trim().is_empty())
    {
        let f: Vec<&str> = line.split_whitespace().collect();
        let id = class_from_name(f[0]).unwrap();
        let class = id as usize;
        let x = |i: usize| f[i].parse::<f64>().unwrap();
        hands += 1;
        for seat in 0..2 {
            let (theirs, margin, weight) = (x(1 + seat), x(3 + seat), x(5 + seat));
            let ours = chance[seat][class];
            let better = (margin > 0.0) as u8 as f64;
            loss[seat] += weight * margin.abs() * (ours - better).abs();
            let combos = class_combos(id) as f64 / 1326.0;
            share[seat] += combos * ours;
            exact[seat] += combos * theirs;
            if margin.abs() >= 0.05 {
                assert!(
                    (ours - better).abs() < 0.5,
                    "{} {seat}: {ours} and {theirs}",
                    f[0]
                );
            }
        }
    }
    assert_eq!(hands, PREFLOP_CLASSES);
    println!("loss {loss:?}, shares {share:?} against {exact:?}");
    for seat in 0..2 {
        assert!(
            loss[seat] < 0.002,
            "seat {seat} gives up {} bb a hand",
            loss[seat]
        );
        assert!(
            (share[seat] - exact[seat]).abs() < 0.015,
            "shares {share:?} and {exact:?}"
        );
    }
}

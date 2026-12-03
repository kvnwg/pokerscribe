//! The six-max real state for search (Phase 8b, S1): round roots (players in acting order,
//! all-in seats, dead chips), the subgame by round and players, ranges and their updates on a
//! small trained table blueprint, and the census of streets reached.

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver};
use lbr::{PublicState, Strategy};
use nlhe::{Action, Config, Deal, State};
use search::cards::{blocked, card_mask, combo_cards, combo_index, NUM_COMBOS};
use search::table::{
    ranges_at, ranges_at_with, replay, subgame, ActionModel, Census, End, RangeFloor, RoundRoot,
    Subgame, TableRanges, Update,
};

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

fn menus() -> TableMenus {
    use Size::*;
    TableMenus::from_menus(&Menus {
        streets: [
            vec![vec![Times(3.0), AllIn], vec![AllIn]],
            vec![vec![Pot(0.75), AllIn], vec![AllIn]],
            vec![vec![Pot(1.0), AllIn], vec![AllIn]],
            vec![vec![AllIn]],
        ],
        limp: true,
    })
}

fn table_game(players: usize, stack_bb: u32) -> TableGame<Category> {
    TableGame::new(players, stack_bb, &menus(), Category, 1 << 22).unwrap()
}

/// A six-max table blueprint trained briefly on one thread.
fn blueprint(players: usize, stack_bb: u32) -> TableBlueprint<Category> {
    let iterations = if cfg!(debug_assertions) { 200 } else { 2_000 };
    let mut solver = Mccfr::new(
        table_game(players, stack_bb),
        MccfrConfig::new(Sampling::External, 5),
    );
    solver.run(iterations);
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    TableBlueprint::new(table_game(players, stack_bb), file).unwrap()
}

/// A six-max hand at 100 big blinds (blinds 50 and 100), the button in seat `button`.
fn hand(stacks: &[u32], button: usize, seed: u64) -> State {
    let config = Config::new(stacks, 50, 100, 0, button).unwrap();
    State::new(&config, Deal::from_seed(seed, stacks.len(), button)).unwrap()
}

fn play(state: &mut State, actions: &[Action]) {
    for &a in actions {
        state.apply(a).unwrap();
    }
}

use Action::{Call, Check, Fold, RaiseTo};

#[test]
fn a_round_root_has_the_players_in_acting_order_and_the_dead_chips() {
    // Button 0, small blind 1, big blind 2; seat 3 is first to act before the flop.
    let mut s = hand(&[10_000; 6], 0, 1);
    play(&mut s, &[Fold, RaiseTo(250), Fold, Call, Fold, Call]);
    assert_eq!(s.street(), Street::Flop);
    let public = PublicState::new(&s);
    let flop = RoundRoot::of(&public);
    assert_eq!(flop.street, Street::Flop);
    assert_eq!(flop.start, 6);
    // After the flop the first after the button acts first: the big blind, then 4, then 0.
    assert_eq!(flop.seats, vec![2, 4, 0]);
    assert!(flop.all_in.is_empty());
    assert_eq!(flop.pot, 3 * 250 + 50);
    assert_eq!(flop.dead, 50, "the small blind's chips");
    assert_eq!(flop.live_pot(), 750);
    assert_eq!(flop.stacks[4], 10_000 - 250);
    assert_eq!(flop.committed[1], 50);
    assert_eq!(flop.players(), 3);
    assert_eq!(flop.heads_up(), None);
    assert_eq!(flop.subgame(), Subgame::Multiway(End::CardOrSecondRaise));
    assert_eq!(s.current_player(), Some(flop.seats[0]));

    // The preflop root: everyone, from the seat after the big blind.
    let pre = RoundRoot::at(&public, Street::Preflop).unwrap();
    assert_eq!(pre.seats, vec![3, 4, 5, 0, 1, 2]);
    assert_eq!((pre.start, pre.pot, pre.dead), (0, 150, 0));
    assert_eq!(pre.subgame(), Subgame::Blueprint);
    assert_eq!(RoundRoot::at(&public, Street::Turn), None);

    // The big blind bets, seat 4 raises, seat 0 folds, the big blind calls: on the turn two
    // players, and seat 0's call before the flop is dead too.
    play(&mut s, &[RaiseTo(400), RaiseTo(1_200), Fold, Call]);
    assert_eq!(s.street(), Street::Turn);
    let public = PublicState::new(&s);
    let turn = RoundRoot::of(&public);
    assert_eq!(turn.seats, vec![2, 4]);
    assert_eq!(
        turn.heads_up(),
        Some([2, 4]),
        "the big blind is out of position"
    );
    assert_eq!(turn.dead, 50 + 250);
    assert_eq!(turn.pot, 50 + 250 + 2 * 1_450);
    assert_eq!(turn.subgame(), Subgame::TwoPlayer);
    // The flop's root is unchanged by what happened later.
    assert_eq!(RoundRoot::at(&public, Street::Flop).unwrap(), flop);
}

#[test]
fn in_a_pot_between_the_blinds_the_small_blind_is_out_of_position() {
    let mut s = hand(&[10_000; 6], 3, 2);
    // Small blind 4, big blind 5; seats 0, 1, 2 and the button fold, the small blind calls.
    play(&mut s, &[Fold, Fold, Fold, Fold, Call, Check]);
    let root = RoundRoot::of(&PublicState::new(&s));
    assert_eq!(root.heads_up(), Some([4, 5]));
    assert_eq!((root.pot, root.dead), (200, 0));
    assert_eq!(s.current_player(), Some(4));
    // Heads-up (the button is the small blind) the big blind is: Phase 7's case.
    let mut h = hand(&[10_000; 2], 1, 3);
    play(&mut h, &[Call, Check]);
    let root = RoundRoot::of(&PublicState::new(&h));
    assert_eq!(root.heads_up(), Some([0, 1]));
    assert_eq!(h.big_blind_seat(), 0);
}

#[test]
fn players_all_in_stay_in_the_pot_and_out_of_the_deciders() {
    // Seat 3 is short and goes all in; two callers: a three-way flop with two to act.
    let mut s = hand(&[10_000, 10_000, 10_000, 1_000, 10_000, 10_000], 0, 4);
    play(&mut s, &[RaiseTo(1_000), Fold, Fold, Call, Fold, Call]);
    assert_eq!(s.street(), Street::Flop);
    let root = RoundRoot::of(&PublicState::new(&s));
    assert_eq!(root.seats, vec![2, 3, 0]);
    assert_eq!(root.all_in, vec![3]);
    assert_eq!(root.deciders().collect::<Vec<_>>(), vec![2, 0]);
    assert_eq!(root.subgame(), Subgame::Multiway(End::CardOrSecondRaise));
    assert_eq!(root.dead, 50);
}

#[test]
fn the_subgame_follows_the_plan_by_round_and_players() {
    use Street::*;
    for players in 2..=6 {
        assert_eq!(subgame(Preflop, players), Subgame::Blueprint);
    }
    for street in [Flop, Turn, River] {
        assert_eq!(subgame(street, 2), Subgame::TwoPlayer);
        assert_eq!(subgame(street, 1), Subgame::Blueprint);
    }
    for players in 3..=6 {
        assert_eq!(
            subgame(Flop, players),
            Subgame::Multiway(End::CardOrSecondRaise)
        );
        assert_eq!(subgame(River, players), Subgame::Multiway(End::Hand));
    }
    assert_eq!(subgame(Turn, 3), Subgame::Multiway(End::Hand));
    assert_eq!(subgame(Turn, 4), Subgame::Multiway(End::Hand));
    assert_eq!(subgame(Turn, 5), Subgame::Multiway(End::Card));
    assert_eq!(subgame(Turn, 6), Subgame::Multiway(End::Card));
}

/// A random legal action, raises of any size.
fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(5) {
            0 if legal.fold => return Fold,
            1 | 2 if legal.check => return Check,
            1 | 2 if legal.call.is_some() => return Call,
            3 | 4 => {
                if let Some(r) = legal.raise {
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

#[test]
fn round_roots_agree_with_the_real_hand_at_random() {
    let mut rng = Rng::new(9);
    let mut checked = 0;
    for h in 0..400u64 {
        let n = 2 + (h % 5) as usize;
        let stacks: Vec<u32> = (0..n).map(|_| 2_000 + rng.below(20_000) as u32).collect();
        let mut s = hand(&stacks, (h % n as u64) as usize, h);
        while let Some(seat) = s.current_player() {
            let public = PublicState::new(&s);
            let root = RoundRoot::of(&public);
            // The seats in are those not folded at the round's start, each once.
            let mut sorted = root.seats.clone();
            sorted.sort();
            sorted.dedup();
            assert_eq!(sorted.len(), root.seats.len());
            assert!(
                root.seats.contains(&seat),
                "{seat} acts but isn't in {root:?}"
            );
            assert_eq!(root.pot, (0..n).map(|i| root.committed[i]).sum::<u32>());
            let live: u32 = root.seats.iter().map(|&i| root.committed[i]).sum();
            assert_eq!(root.live_pot(), live);
            for i in 0..n {
                assert_eq!(root.stacks[i] + root.committed[i], stacks[i]);
            }
            // At the round's start the first seat able to act is the one to act.
            if root.start == s.history().len() && s.street() != Street::Preflop {
                assert_eq!(Some(root.deciders().next().unwrap()), s.current_player());
            }
            assert_eq!(root.subgame(), subgame(s.street(), root.players()));
            checked += 1;
            let a = random_action(&s, &mut rng);
            s.apply(a).unwrap();
        }
    }
    assert!(checked > 2_000, "{checked}");
}

/// A model giving every hand the same probability.
struct Always(f64);

impl ActionModel for Always {
    fn probs(&self, _: &PublicState<'_>, _: Action, _: &[[Card; 2]], out: &mut [f64]) {
        out.fill(self.0);
    }
}

#[test]
fn an_update_multiplies_by_the_model_and_keeps_what_nothing_explains() {
    let bp = blueprint(6, 20);
    let mut s = hand(&[2_000; 6], 0, 7);
    let mut r = TableRanges::uniform(6);
    // Seat 3 opens to 300 (the menu's 3 times); its weights become the blueprint's
    // probability of that real action for every combo.
    let before = s.clone();
    let public = PublicState::new(&before);
    let action = RaiseTo(300);
    assert_eq!(r.update(&public, action, &bp), Update::Applied);
    for c in (0..NUM_COMBOS).step_by(37) {
        let mut p = [0.0];
        bp.probs(&public, action, &[combo_cards(c)], &mut p);
        let mut q = [0.0];
        Strategy::action_prob_for_range(&bp, &public, action, &[combo_cards(c)], &mut q);
        assert_eq!(p, q, "on the menu, play's own number");
        assert!((r.seat(3)[c] - p[0]).abs() < 1e-12);
    }
    assert!(r.seat(4).iter().all(|&x| x == 1.0), "other seats untouched");
    s.apply(action).unwrap();

    // A model that never takes the action: the range is kept.
    let mut kept = r.clone();
    assert_eq!(
        kept.update(&PublicState::new(&s), Fold, &Always(0.0)),
        Update::Kept
    );
    assert_eq!(kept, r);
    // An empty range is kept too.
    kept.seat_mut(4).fill(0.0);
    let empty = kept.clone();
    assert_eq!(
        kept.update(&PublicState::new(&s), Fold, &Always(0.5)),
        Update::Kept
    );
    assert_eq!(kept, empty);

    // Board cards remove every combo holding them, in every seat.
    let mut b = TableRanges::uniform(3);
    b.remove_cards(&[0, 13, 51]);
    let mask = card_mask(&[0, 13, 51]);
    for seat in 0..3 {
        for c in 0..NUM_COMBOS {
            assert_eq!(b.seat(seat)[c] == 0.0, blocked(c, mask));
        }
    }
    assert_eq!(b.weight(1, [0, 1]), 0.0);
    assert_eq!(b.weight(1, [1, 2]), 1.0);
}

#[test]
fn replayed_ranges_are_the_updates_in_order_with_the_board_removed() {
    let bp = blueprint(6, 20);
    let mut rng = Rng::new(31);
    let (mut flops, mut pure_flops) = (0, 0);
    for h in 0..300u64 {
        let mut s = hand(&[2_000; 6], (h % 6) as usize, 100 + h);
        // Odd hands are the blueprint's own play; even ones mix in random actions.
        let pure = h % 2 == 1;
        while let Some(seat) = s.current_player() {
            let a = if !pure && rng.below(3) == 0 {
                random_action(&s, &mut rng)
            } else {
                let mut out = lbr::ActionProbs::new();
                bp.action_probs(&PublicState::new(&s), s.hole_cards(seat), &mut out);
                out.sample(rng.below(1 << 30) as f64 / (1u64 << 30) as f64)
                    .unwrap()
            };
            s.apply(a).unwrap();
            if s.street() != Street::Preflop {
                break;
            }
        }
        if s.street() == Street::Preflop || s.is_terminal() {
            continue;
        }
        flops += 1;
        let public = PublicState::new(&s);
        let got = ranges_at(&public, Street::Flop, |_, _| &bp as &dyn ActionModel);
        // By hand: every preflop action, in order, from uniform ranges.
        let start = s.history().len();
        let cfg = Config::new(s.starting_stacks(), 50, 100, 0, s.button()).unwrap();
        let mut walk = State::new(&cfg, s.deal().clone()).unwrap();
        let mut want = TableRanges::uniform(6);
        let mut kept = Vec::new();
        for (i, m) in s.history()[..start].iter().enumerate() {
            if want.update(&PublicState::new(&walk), m.action, &bp) == Update::Kept {
                kept.push(i);
            }
            walk.apply(m.action).unwrap();
        }
        want.remove_cards(&s.board()[..3]);
        assert_eq!(got.ranges, want);
        assert_eq!(got.kept, kept);
        // The same through `replay`, and the board's combos are out.
        assert_eq!(
            replay(&public, start, Street::Flop, |_, _| &bp as &dyn ActionModel),
            got
        );
        let mask = card_mask(&s.board()[..3]);
        for seat in 0..6 {
            for c in 0..NUM_COMBOS {
                if blocked(c, mask) {
                    assert_eq!(got.ranges.seat(seat)[c], 0.0);
                }
                assert!(got.ranges.seat(seat)[c] >= 0.0);
            }
        }
        // The blueprint's own play explains every action and keeps each real hand in its
        // seat's range.
        if pure {
            pure_flops += 1;
            assert!(got.kept.is_empty(), "{:?}", got.kept);
            for seat in 0..6 {
                let hole = s.hole_cards(seat);
                assert!(got.ranges.seat(seat)[combo_index(hole[0], hole[1])] > 0.0);
            }
        }
        // A model per round and seat: seat 0 read as never folding changes only seat 0.
        let other = ranges_at(&public, Street::Flop, |_, seat| {
            if seat == 0 {
                &Always(1.0) as &dyn ActionModel
            } else {
                &bp as &dyn ActionModel
            }
        });
        for seat in 1..6 {
            assert_eq!(other.ranges.seat(seat), got.ranges.seat(seat));
        }
    }
    assert!(flops > 30 && pure_flops > 10, "{flops} {pure_flops}");
}

/// A model under which no combo holding `card` takes any action: a seat read this way loses
/// its real hand when it holds the card, as an opponent off the model does.
struct NoCard(u8);

impl ActionModel for NoCard {
    fn probs(&self, _: &PublicState<'_>, _: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        for (o, h) in out.iter_mut().zip(hands) {
            *o = if h.contains(&self.0) { 0.0 } else { 0.5 };
        }
    }
}

/// A floor on replayed ranges (ROADMAP 4.1 item 3): without one, `ranges_at_with` is
/// `ranges_at`, bit for bit; with one, at the flop each floored seat's range is the unfloored
/// one pruned and floored against every combo at weight 1, bit for bit, and the searcher's
/// is untouched; at the turn and the river every combo off the board keeps the floor's
/// share of its weight at the last street's start, by mass. A seat read by a model that
/// rules its real hand out has it at weight 0 without the floor and keeps it with one.
#[test]
fn a_floor_on_replayed_ranges_lifts_the_floored_seats_only() {
    let bp = blueprint(6, 20);
    let mut rng = Rng::new(47);
    let (f, prune) = (0.02, 1e-3);
    let mut checked = [0u32; 3];
    let mut lifted = 0;
    for h in 0..200u64 {
        let mut s = hand(&[2_000; 6], (h % 6) as usize, 300 + h);
        while let Some(seat) = s.current_player() {
            let a = if rng.below(3) == 0 {
                random_action(&s, &mut rng)
            } else {
                let mut out = lbr::ActionProbs::new();
                bp.action_probs(&PublicState::new(&s), s.hole_cards(seat), &mut out);
                out.sample(rng.below(1 << 30) as f64 / (1u64 << 30) as f64)
                    .unwrap()
            };
            s.apply(a).unwrap();
        }
        let public = PublicState::new(&s);
        let searcher = (h % 6) as usize;
        let floor = RangeFloor::opponents_of(searcher, 6, f, prune);
        assert!(floor.check().is_ok());
        // One opponent is read as ruling out its real hand's first card.
        let odd = (searcher + 1) % 6;
        let no_card = NoCard(s.hole_cards(odd)[0]);
        let model = |_: nlhe::Street, seat: usize| {
            if seat == odd {
                &no_card as &dyn ActionModel
            } else {
                &bp as &dyn ActionModel
            }
        };
        let mut prev: Option<TableRanges> = None;
        for (k, street) in [Street::Flop, Street::Turn, Street::River]
            .into_iter()
            .enumerate()
        {
            if public.board().len() < street.board_len() {
                break;
            }
            let plain = ranges_at(&public, street, model);
            assert_eq!(ranges_at_with(&public, street, model, None), plain);
            let floored = ranges_at_with(&public, street, model, Some(&floor));
            assert_eq!(floored.kept, plain.kept);
            assert_eq!(floored.ranges.seat(searcher), plain.ranges.seat(searcher));
            let board = &public.board()[..street.board_len()];
            let mask = card_mask(board);
            for &seat in &floor.seats {
                let w = floored.ranges.seat(seat);
                for (c, &x) in w.iter().enumerate() {
                    assert_eq!(x > 0.0, !blocked(c, mask), "seat {seat}, combo {c}");
                }
                match &prev {
                    None => {
                        let mut want = plain.ranges.clone();
                        want.floor(seat, &vec![1.0; NUM_COMBOS], board, f, prune);
                        assert_eq!(w, want.seat(seat), "the flop, seat {seat}");
                    }
                    Some(p) => {
                        let live = |c: &usize| !blocked(*c, mask);
                        let m: f64 = (0..NUM_COMBOS).filter(live).map(|c| w[c]).sum();
                        let m0: f64 = (0..NUM_COMBOS).filter(live).map(|c| p.seat(seat)[c]).sum();
                        for c in (0..NUM_COMBOS).filter(live) {
                            assert!(w[c] >= f * m / m0 * p.seat(seat)[c] * (1.0 - 1e-12));
                        }
                    }
                }
            }
            let hole = s.hole_cards(odd);
            let c = combo_index(hole[0], hole[1]);
            if plain.ranges.seat(odd)[c] == 0.0 && !blocked(c, mask) {
                assert!(floored.ranges.seat(odd)[c] > 0.0);
                lifted += 1;
            }
            checked[k] += 1;
            prev = Some(floored.ranges);
        }
    }
    assert!(
        checked.iter().all(|&n| n > 10) && lifted > 10,
        "{checked:?} {lifted}"
    );
    // Floors outside their ranges are refused.
    for (share, prune) in [(0.0, 0.0), (1.0, 0.0), (0.02, 1.0), (0.02, -0.1)] {
        let bad = RangeFloor {
            share,
            prune,
            seats: vec![1],
        };
        assert!(bad.check().is_err(), "{share} {prune}");
    }
}

/// The range check at a table (`search table-ranges`, `search::range_check`): it repeats on
/// its seed; with a floor no real hand is at weight 0 or out of the solve, on the same looks
/// as without one; a pot of two at the turn or the river solves with the opponent's range
/// whole under a floor, the searcher's as without one.
#[test]
fn the_range_check_counts_real_hands_and_times_pots_of_two() {
    use search::range_check::{run, time_spot, Check};
    use search::solve::Settings;
    use std::sync::Arc;
    let bp = Arc::new(blueprint(6, 20));
    let seated = blueprint::seat::answering_agent("blueprint", Arc::clone(&bp));
    let bot = arena::bots::builtin("random").unwrap();
    let check = Check {
        hands: 600,
        seed: 5,
        floors: vec![0.02],
        prune: 1e-3,
        spots: 3,
    };
    let r = run(&bp, &seated, &bot, &check);
    assert_eq!(run(&bp, &seated, &bot, &check).counts, r.counts);
    let mut looks = [0; 2];
    for (kind, counts) in r.counts.iter().enumerate() {
        for by in counts {
            let (none, floored) = (&by[0], &by[1]);
            assert_eq!(none.looks, floored.looks);
            assert_eq!((floored.zero, floored.out_of_solve), (0, 0));
            assert!(none.zero <= none.out_of_solve && none.out_of_solve <= none.looks);
            looks[kind] += none.looks;
        }
    }
    assert!(looks[0] > 50 && looks[1] > 100, "{looks:?}");
    let settings = Settings {
        turn_iterations: 20,
        river_iterations: 40,
        ..Settings::default()
    };
    let spots: Vec<_> = r.spots.iter().flatten().collect();
    assert!(spots.len() >= 2, "{}", spots.len());
    for spot in spots {
        let off = time_spot(&*bp, spot, None, &settings).unwrap();
        let on = time_spot(&*bp, spot, Some(0.02), &settings).unwrap();
        let mask = card_mask(&spot.state.board()[..spot.street.board_len()]);
        let unblocked = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).count();
        assert_eq!(on.opponent_combos, unblocked);
        assert!(off.opponent_combos <= unblocked);
        assert_eq!(on.searcher_combos, off.searcher_combos);
    }
}

#[test]
fn the_census_counts_streets_by_players_and_f_and_m() {
    let mut c = Census::default();
    // 1. Everyone folds to the big blind: no flop.
    let mut a = hand(&[10_000; 6], 0, 11);
    play(&mut a, &[Fold, Fold, Fold, Fold, Fold]);
    assert!(a.is_terminal());
    c.record(&a);
    // 2. A three-way flop; one folds on the flop, two see the turn, one folds there.
    let mut b = hand(&[10_000; 6], 0, 12);
    play(&mut b, &[Fold, RaiseTo(250), Fold, Call, Fold, Call]);
    play(&mut b, &[Check, RaiseTo(400), Fold, Call]);
    assert_eq!(b.street(), Street::Turn);
    play(&mut b, &[RaiseTo(800), Fold]);
    assert!(b.is_terminal());
    c.record(&b);
    // 3. Heads-up all in before the flop: every round dealt to two, none played.
    let mut d = hand(&[10_000; 6], 0, 13);
    play(&mut d, &[Fold, Fold, Fold, RaiseTo(10_000), Fold, Call]);
    assert!(d.is_terminal());
    c.record(&d);

    assert_eq!((c.hands, c.seat_hands), (3, 18));
    assert_eq!(c.dealt[0][3], 1);
    assert_eq!(c.dealt[1][2], 2);
    assert_eq!(c.dealt[0][2], 1);
    assert_eq!(c.dealt[2][2], 1);
    assert_eq!(c.played[0][3], 1);
    assert_eq!(c.played[1][2], 1);
    assert_eq!(c.played[0][2] + c.played[2][2], 0);
    assert_eq!(c.seat_flops[3], 3);
    assert_eq!(c.seat_flops[2], 2);
    assert_eq!(c.seat_acts[3], 3);
    assert_eq!(c.seat_acts[2], 0);
    assert!((c.f() - 5.0 / 18.0).abs() < 1e-12);
    assert!((c.m() - 3.0 / 5.0).abs() < 1e-12);
    assert!((c.f_acting() - 3.0 / 18.0).abs() < 1e-12);
    assert!((c.m_acting() - 1.0).abs() < 1e-12);
    assert!((c.dealt_share(1, 2) - 2.0 / 3.0).abs() < 1e-12);
    assert!((c.played_share(0, 3) - 1.0 / 3.0).abs() < 1e-12);

    // Adding is counting both; the JSON form reads back the same.
    let mut twice = c.clone();
    twice.add(&c);
    assert_eq!(twice.hands, 6);
    assert_eq!(twice.dealt[1][2], 4);
    let json = serde_json::to_string(&twice).unwrap();
    assert_eq!(serde_json::from_str::<Census>(&json).unwrap(), twice);
}

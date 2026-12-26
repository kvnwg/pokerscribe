//! `exam::holes`: a perfect opponent at real spots, against the repo's own exact best response (`subgame::exploit`).

use std::sync::Arc;

use abstract_game::{Offers, TableMenus};
use exam::forks::Shared;
use exam::holes::{left, meets, AtOnce, Bot, Cut2, Job, Look, Shy, Size, BOT, GIVES};
use exam::tricks::{rules, Fair, Trick};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::quality::rest::{Asked, Moves};
use search::street::{to_subgame, Kind, StreetTree};
use subgame::exploit::{best_response_root_values, root_values};
use subgame::{Combo, Game, Policy, Spot};

/// Plays the menu by how high its cards are, every hand a little of everything. `bold` moves it all.
#[derive(Clone)]
struct Toy {
    menu: Arc<TableMenus>,
    bold: f64,
}

impl Strategy for Toy {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let state = search::real::rebuild(&search::real::config(public), public.history(), public.board());
        let mut menu = Vec::new();
        self.menu.offer(&state, &mut menu);
        let high = (hole[0] / 4 + hole[1] / 4) as f64 / 24.0 + if hole[0] / 4 == hole[1] / 4 { 0.4 } else { 0.0 };
        let weight = |i: usize, a: Action| match a {
            Action::Fold => (1.1 - high).max(0.05),
            Action::Check | Action::Call => 0.6 + 0.5 * high,
            Action::RaiseTo(_) => self.bold * (0.05 + high * high) / (1.0 + ((i + hole[0] as usize) % 3) as f64),
        };
        let all: f64 = menu.iter().enumerate().map(|(i, &a)| weight(i, a)).sum();
        menu.iter().enumerate().for_each(|(i, &a)| out.push(a, weight(i, a) / all));
    }
}

fn menu() -> Arc<TableMenus> {
    Arc::new(TableMenus::by_name("six-lean").unwrap())
}

fn toy(bold: f64) -> Shared {
    Arc::new(Toy { menu: menu(), bold })
}

/// Two of six left, the button (seat 0) and the small blind: raised once before the flop, checked to `street`.
fn start(street: Street, seed: u64, raise: u32) -> State {
    let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), seed);
    for a in [Action::Fold, Action::Fold, Action::Fold, Action::RaiseTo(raise), Action::Call, Action::Fold] {
        s.apply(a).unwrap();
    }
    while s.street() != street {
        s.apply(Action::Check).unwrap();
    }
    s
}

/// The rows of both players at every decision of a solver's tree, asked at the real states.
struct Rows(Vec<Vec<f64>>);

impl Policy for Rows {
    fn probs(&self, node: usize, out: &mut [f64]) {
        out.copy_from_slice(&self.0[node]);
    }
}

fn combo([a, b]: [Card; 2]) -> Combo {
    Combo::new(search::cards::eval_card(a), search::cards::eval_card(b)).unwrap()
}

/// What each of his hands wins in the solver's own arithmetic: [his best answer, both playing on], and his hands in the solver's order.
fn exact(state: &State, bot: &Shared, file: &Shared, mine: &[f64], his: &[f64]) -> [Vec<f64>; 2] {
    let menus = menu();
    let tree = StreetTree::build(state, &*menus, &[]);
    let board = &state.board()[..state.street().board_len()];
    let rivers: Vec<Option<StreetTree>> = tree.nodes.iter().map(|n| matches!(n.kind, Kind::End).then(|| StreetTree::build(&n.state, &*menus, &[]))).collect();
    let made = to_subgame(&tree, &rivers, board);
    let list = left(board);
    let bot_player = tree.player(BOT);
    let mut ranges: [Vec<(Combo, f64)>; 2] = Default::default();
    ranges[bot_player] = list.iter().zip(mine).map(|(&h, &w)| (combo(h), w)).collect();
    ranges[1 - bot_player] = list.iter().zip(his).map(|(&h, &w)| (combo(h), w)).collect();
    let none = subgame::spot::BetSizes { bets: vec![], raises: vec![], allin: false };
    let turn = state.street() == Street::Turn;
    let spot = Spot {
        id: "test".into(),
        street: if turn { subgame::Street::Turn } else { subgame::Street::River },
        board: board.iter().map(|&c| search::cards::eval_card(c)).collect(),
        pot: state.pot() as f64,
        stacks: tree.seats.map(|s| state.stacks()[s] as f64),
        max_raises: 0,
        sizes: [none.clone(), none.clone()],
        river_sizes: turn.then(|| [none.clone(), none.clone()]),
        ranges,
        expected: vec![],
        sha256: String::new(),
    };
    // Every decision's real state, found by its key: the moves from the start, and the river card between.
    let mut rows = vec![Vec::new(); made.tree.nodes.len()];
    for (id, node) in made.tree.nodes.iter().enumerate() {
        let Some(player) = node.player() else { continue };
        let mut s = search::real::rebuild(&search::real::config(&PublicState::new(state)), state.history(), board);
        if let (true, Some(river)) = (turn, node.runout.and_then(|r| made.tree.runouts[r])) {
            s = search::real::rebuild(&search::real::config(&PublicState::new(state)), state.history(), &[board, &[river.index() as Card]].concat());
        }
        for token in node.key.split(' ').filter(|t| !t.is_empty()) {
            s.apply(match token {
                "x" => Action::Check,
                "c" => Action::Call,
                t if t.starts_with('b') || t.starts_with('r') => Action::RaiseTo(t[1..].parse().unwrap()),
                _ => continue, // the river card
            })
            .unwrap();
        }
        let who = if player == bot_player { bot } else { file };
        let moves = Asked(&**who).moves(&PublicState::new(&s), &list, &vec![1.0; list.len()]);
        let real = |a: &subgame::Action| match a {
            subgame::Action::Check => Action::Check,
            subgame::Action::Call => Action::Call,
            subgame::Action::Fold => Action::Fold,
            subgame::Action::Bet(x) | subgame::Action::Raise(x) => Action::RaiseTo(*x as u32),
        };
        let find = |a: Action| moves.iter().find(|m| m.0 == a);
        rows[id] = (0..list.len()).flat_map(|h| node.actions().iter().map(real).map(|a| find(a).map_or(0.0, |m| m.1[h])).collect::<Vec<_>>()).collect();
    }
    let game = Game::with_tree(spot, made.tree).unwrap();
    let policy = Rows(rows);
    [best_response_root_values(&game, &policy, 1 - bot_player, false), root_values(&game, &policy, 1 - bot_player, false)]
}

fn agrees(street: Street, seed: u64, raise: u32) {
    let state = start(street, seed, raise);
    let (bot, file, menus) = (toy(1.7), toy(0.8), menu());
    let list = left(&state.board()[..street.board_len()]);
    // Any chances do, a fifth of the hands with none.
    let chances = |k: usize| (0..list.len()).map(|h| ((h * k) % 97).saturating_sub(19) as f64 / 77.0).collect::<Vec<f64>>();
    let (mine, his) = (chances(31), chances(58));
    let (ask_bot, ask_file) = (Asked(&*bot), Asked(&*file));
    let look = Look { bot_seat: BOT, bot: &ask_bot, file: &ask_file, menu: &*menus, odd: &[], each: false, rivers: None, rare: 0.0 };
    let [best, own, plays_on] = <[Vec<f64>; 3]>::try_from(look.work(&state, &mine)).unwrap();
    assert_eq!(best, own, "no odd sizes were offered");
    // The solver counts from the spot's start; here what he put in before is taken off, for every hand of the bot's he can meet.
    let paid = state.committed()[1] as f64;
    let met = meets(&list, &mine);
    let [solver_best, solver_on] = exact(&state, &bot, &file, &mine, &his);
    let scale = solver_best.iter().fold(0.0f64, |a, b| a.max(b.abs()));
    for h in 0..list.len() {
        for (ours, theirs) in [(best[h], solver_best[h]), (plays_on[h], solver_on[h])] {
            assert!((ours + paid * met[h] - theirs).abs() < 1e-9 * scale, "hand {h}: {} and {theirs}", ours + paid * met[h]);
        }
        assert!(best[h] >= plays_on[h] - 1e-9 * scale);
    }
}

#[test]
fn a_river_is_worked_out_as_the_solver_does() {
    for (seed, raise) in [(1, 250), (2, 900), (3, 3_000)] {
        agrees(Street::River, seed, raise);
    }
}

#[test]
fn a_turn_is_worked_out_as_the_solver_does() {
    agrees(Street::Turn, 4, 2_500);
}

fn job(bot: Shared, bold: f64, odd: Vec<Size>, rare: f64) -> Job {
    Job { file: toy(bold), bot: Box::new(move || Bot::plain(Arc::clone(&bot))), menu: menu(), street: Street::River, odd, each: false, rivers: 0, rare, seed: 7 }
}

/// Of the file against itself he wins the same, to the last digit, and never less with more sizes.
#[test]
fn the_file_has_no_more_holes_than_itself() {
    let job = job(toy(0.8), 0.8, vec![Size::Pot(0.6), Size::Pot(2.0)], 0.0);
    let seen: Vec<_> = (0..400).filter_map(|d| job.deal(d)).take(6).collect();
    assert_eq!(seen.len(), 6);
    for s in seen {
        assert_eq!((s.share, &s.wins[0]), ([1.0, 1.0], &s.wins[1]));
        assert!(s.wins[0][0] >= s.wins[0][1] && s.wins[0][1] >= s.wins[0][2]);
    }
}

/// A bot that plays otherwise long before the river: its spots come up as often as it brings them, whoever played the deals.
#[test]
fn a_spot_counts_as_often_as_the_bot_brings_it() {
    let bot = toy(3.0);
    let job = job(bot, 0.4, vec![], 1.1);
    let deals = 24_000u64;
    let (mut counted, mut came, mut squares) = ([0.0; 2], [0.0; 2], [0.0; 2]);
    for d in 0..deals {
        let Some(s) = job.deal_shares(d) else { continue };
        let me = s.0 as usize;
        came[me] += 2.0;
        for i in 0..2 {
            counted[i] += s.1[i];
            squares[i] += (s.1[i] - if me == i { 2.0 } else { 0.0 }).powi(2);
        }
    }
    for i in 0..2 {
        assert!((counted[i] - came[i]).abs() < 4.0 * squares[i].sqrt(), "{i}: {} and {}", counted[i], came[i]);
    }
    assert!((came[0] - came[1]).abs() > 5.0 * (came[0] + came[1]).sqrt(), "the two come here equally often: the test shows nothing");
}

/// The hole made on purpose is found, and only by who bets the odd sizes.
#[test]
fn a_hole_against_odd_sizes_is_seen_with_odd_sizes_only() {
    let shy: Shared = Arc::new(Shy { file: toy(0.8), menu: menu(), share: 0.9 });
    let job = job(shy, 0.8, vec![Size::Pot(0.6), Size::Pot(1.25)], 0.0);
    let seen: Vec<_> = (0..400).filter_map(|d| job.deal(d)).take(6).collect();
    let more = |how: usize| seen.iter().map(|s| s.wins[1][how] - s.wins[0][how]).sum::<f64>();
    assert_eq!((more(1), more(2)), (0.0, 0.0));
    assert!(more(0) > 0.0);
}

/// A size alone beside the menu wins what it wins when nothing else is offered, on the river and with some rivers of a turn. One big blind is a bet of one
/// big blind, and the least raise is the least raise.
#[test]
fn a_size_alone_wins_what_it_wins_alone() {
    let (bot, file, menus) = (toy(1.7), toy(0.8), menu());
    let (ask_bot, ask_file) = (AtOnce(&*bot), AtOnce(&*file));
    let odd = [Size::Blinds(1.0), Size::Least, Size::Pot(3.0)];
    for street in [Street::River, Street::Turn] {
        let state = start(street, 11, 400);
        let mine = vec![1.0; left(&state.board()[..street.board_len()]).len()];
        let rivers = (street == Street::Turn).then(|| {
            let deck: Vec<Card> = (0..52).filter(|c| !state.board()[..4].contains(c)).collect();
            [vec![deck[3], deck[17]], vec![deck[8], deck[40]]]
        });
        let work = |odd: &[Size], each: bool| Look { bot_seat: BOT, bot: &ask_bot, file: &ask_file, menu: &*menus, odd, each, rivers: rivers.clone(), rare: 0.0 }.work(&state, &mine);
        let all = work(&odd, true);
        assert_eq!(all.len(), 3 + 5 * odd.len());
        assert_eq!(all[..3], work(&odd, false)[..]);
        for (i, size) in odd.iter().enumerate() {
            assert_eq!(all[3 + i], work(&[*size], false)[0], "{size:?}");
        }
        let sum = |v: &[f64]| v.iter().sum::<f64>();
        assert!(all[3..6].iter().any(|v| sum(v) > sum(&all[1])), "no odd size wins anything: the test shows nothing");
        // Where nobody has bet, the blind alone is the bet of 100 chips; as a share of the pot it is the same move.
        let share = Size::Pot(100.0 / state.pot() as f64);
        assert_eq!(state.pot(), 900);
        if street == Street::River && state.current_player() != Some(BOT) {
            assert!(sum(&work(&[share], false)[0]) >= sum(&all[3]) - 1e-9);
        }
    }
}

/// The file, but where `gives` stands in its play on `street` and it hasn't bet there yet, it bets or raises so many pots instead.
struct Tricky {
    file: Shared,
    street: Street,
    gives: fn(Action) -> bool,
    pots: f64,
}

impl Strategy for Tricky {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.file.action_probs(public, hole, out);
        let state = search::real::rebuild(&search::real::config(public), public.history(), public.board());
        let seat = state.current_player().unwrap();
        let bet = public.history().iter().any(|m| m.street == self.street && m.seat as usize == seat && matches!(m.action, Action::RaiseTo(_)));
        let (Some(legal), false) = (state.legal_actions().raise, bet || public.street() != self.street) else { return };
        let to = state.max_bet() + (self.pots * (state.pot() + state.max_bet() - state.bets()[seat]) as f64).round() as u32;
        let moves = out.as_slice().to_vec();
        out.clear();
        for (a, p) in moves {
            out.push(if (self.gives)(a) { Action::RaiseTo(to.clamp(legal.min_to, legal.max_to)) } else { a }, p);
        }
    }
}

/// A trick wins what the file wins that plays the trick, on the river and on a turn with all its rivers.
#[test]
fn a_trick_wins_what_somebody_wins_who_plays_it() {
    let (bot, menus) = (toy(1.7), menu());
    let ask_bot = AtOnce(&*bot);
    for (street, seed) in [(Street::River, 11), (Street::River, 12), (Street::Turn, 13)] {
        let state = start(street, seed, 400);
        let mine: Vec<f64> = (0..left(&state.board()[..street.board_len()]).len()).map(|h| ((h * 31) % 97) as f64 / 96.0).collect();
        let odd = [Size::Pot(0.2), Size::Pot(2.0)];
        // The turn goes with four rivers a half, once as the first half and once as the second: nobody chooses in a trick.
        let rivers = (street == Street::Turn).then(|| {
            let deck: Vec<Card> = (0..52).filter(|c| !state.board()[..4].contains(c)).collect();
            [deck.iter().copied().step_by(12).collect::<Vec<_>>(), deck.iter().copied().skip(5).step_by(12).collect()]
        });
        let work = |file: &Shared, each: bool| Look { bot_seat: BOT, bot: &ask_bot, file: &AtOnce(&**file), menu: &*menus, odd: &odd, each, rivers: rivers.clone(), rare: 0.0 }.work(&state, &mine);
        let plain = toy(0.8);
        let all = work(&plain, true);
        let mut other = 0;
        for (t, (gives, pots)) in GIVES.into_iter().flat_map(|g| [(g, 0.2), (g, 2.0)]).enumerate() {
            let tricky: Shared = Arc::new(Tricky { file: plain.clone(), street, gives, pots });
            let wins = &work(&tricky, false)[2];
            assert!(wins.iter().zip(&all[5 + t]).all(|(a, b)| (a - b).abs() < 1e-7 * (1.0 + a.abs())), "{street:?} {t}");
            other += all[2].iter().zip(wins).any(|(a, b)| (a - b).abs() > 1.0) as usize;
        }
        assert_eq!(other, 8, "a trick that changes nothing shows nothing");
    }
}

/// The hole made at the table: only after the flop, only in pots of two, only the rare moves, and the same for one hand as for all.
#[test]
fn the_cut_drops_rare_moves_in_pots_of_two_alone() {
    let (file, cut) = (toy(0.8), Cut2 { file: toy(0.8), under: 0.12 });
    let three = {
        let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 3);
        [Action::Fold, Action::Fold, Action::Fold, Action::RaiseTo(300), Action::Call, Action::Call].into_iter().for_each(|a| { s.apply(a).unwrap(); });
        s
    };
    let before = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 3);
    let mut dropped = 0;
    for (state, cuts) in [(start(Street::River, 9, 700), true), (start(Street::Flop, 9, 700), true), (three, false), (before, false)] {
        let public = PublicState::new(&state);
        let list = left(state.board());
        let all = cut.moves(&public, &list, &vec![1.0; list.len()]);
        for (h, &hole) in list.iter().enumerate().step_by(7) {
            let (mut was, mut is) = (ActionProbs::new(), ActionProbs::new());
            file.action_probs(&public, hole, &mut was);
            cut.action_probs(&public, hole, &mut is);
            let of = |p: &ActionProbs, a: Action| p.as_slice().iter().filter(|m| m.0 == a).map(|m| m.1).sum::<f64>();
            let kept: f64 = was.as_slice().iter().map(|m| m.1).filter(|&p| !cuts || p >= 0.12).sum();
            for &(a, p) in was.as_slice() {
                let should = if cuts && p < 0.12 { 0.0 } else { p / kept };
                dropped += (should == 0.0) as usize;
                let row = all.iter().find(|m| m.0 == a).map_or(0.0, |m| m.1[h]);
                assert!((of(&is, a) - should).abs() < 1e-9 && (row - should).abs() < 1e-9, "{a:?}: {p} became {} and {row}, not {should}", of(&is, a));
            }
        }
    }
    assert!(dropped > 0);
}

/// All hands at once says the same as hand by hand, and leaves no move out.
#[test]
fn all_hands_at_once_say_what_each_says() {
    let shy = Shy { file: toy(0.8), menu: menu(), share: 0.4 };
    let mut state = start(Street::River, 9, 700);
    let list = left(state.board());
    let weights: Vec<f64> = (0..list.len()).map(|h| (h % 7) as f64).collect();
    for next in [Action::RaiseTo(500), Action::RaiseTo(2_100), Action::Call] {
        let public = PublicState::new(&state);
        let (one, all) = (Asked(&shy).moves(&public, &list, &weights), AtOnce(&shy).moves(&public, &list, &weights));
        assert_eq!(one.len(), all.len());
        for (action, p) in one {
            let q = &all.iter().find(|m| m.0 == action).unwrap().1;
            assert!((0..list.len()).all(|h| weights[h] == 0.0 || (p[h] - q[h]).abs() < 1e-12));
        }
        state.apply(next).unwrap();
    }
}

/// With some of the rivers he wins no more than with all of them, on average over the draws, and as the file about the same.
#[test]
fn some_rivers_promise_no_more_than_all() {
    let state = start(Street::Turn, 4, 2_500);
    let (bot, file, menus) = (toy(1.7), toy(0.8), menu());
    let list = left(&state.board()[..4]);
    let mine: Vec<f64> = (0..list.len()).map(|h| ((h * 31) % 97) as f64 / 96.0).collect();
    let (ask_bot, ask_file) = (AtOnce(&*bot), AtOnce(&*file));
    let work = |rivers: Option<[Vec<Card>; 2]>| {
        let look = Look { bot_seat: BOT, bot: &ask_bot, file: &ask_file, menu: &*menus, odd: &[], each: false, rivers, rare: 0.0 };
        <[f64; 3]>::try_from(look.work(&state, &mine).iter().map(|v| v.iter().sum::<f64>()).collect::<Vec<_>>()).unwrap()
    };
    let whole = work(None);
    let deck: Vec<Card> = (0..52).filter(|c| !state.board()[..4].contains(c)).collect();
    // Six ways to cut the 48 rivers into parts of eight: every card is played equally often, so the file's figure must come out exactly.
    let parts: Vec<Vec<Card>> = (0..6).map(|k| deck.iter().copied().skip(k).step_by(6).collect()).collect();
    let some: Vec<[f64; 3]> = (0..6).map(|k| work(Some([parts[k].clone(), parts[(k + 1) % 6].clone()]))).collect();
    let mean = |i: usize| some.iter().map(|s| s[i]).sum::<f64>() / 6.0;
    assert!((mean(2) - whole[2]).abs() < 1e-9 * whole[2].abs().max(1.0), "{} and {}", mean(2), whole[2]);
    assert!(mean(0) <= whole[0] && mean(0) > whole[2], "{} of {}, the file {}", mean(0), whole[0], whole[2]);
}

/// Folds less to a bet under its smallest, in the proportion of the two bets, and calls instead. Nothing else moves.
#[test]
fn a_fair_file_folds_less_to_small_bets_alone() {
    let (file, fair) = (toy(0.8), Fair { file: toy(0.8), even: false, menu: menu() });
    let mut state = start(Street::River, 9, 700);
    let pot = state.pot() as f64;
    let mut offers = Vec::new();
    menu().offer(&state, &mut offers);
    let least = offers.iter().filter_map(|a| if let Action::RaiseTo(x) = a { Some(*x as f64 / pot) } else { None }).fold(f64::INFINITY, f64::min);
    let list = left(state.board());
    for bet in [100u32, (least * pot) as u32 + 1, 4_000] {
        let before = state.clone();
        state.apply(Action::RaiseTo(bet)).unwrap();
        let x = bet as f64 / pot;
        let stays = if x < least { x / (1.0 + x) * (1.0 + least) / least } else { 1.0 };
        assert_eq!(stays < 1.0, bet == 100);
        let public = PublicState::new(&state);
        for &hole in list.iter().step_by(11) {
            let (mut was, mut is) = (ActionProbs::new(), ActionProbs::new());
            file.action_probs(&public, hole, &mut was);
            fair.action_probs(&public, hole, &mut is);
            assert!((is.prob(Action::Fold) - stays * was.prob(Action::Fold)).abs() < 1e-12 && (is.total() - 1.0).abs() < 1e-9);
            for &(a, p) in is.as_slice() {
                let mut all = [0.0];
                fair.action_prob_for_range(&public, a, &[hole], &mut all);
                assert!((all[0] - p).abs() < 1e-12, "{a:?}");
                assert!(matches!(a, Action::Fold | Action::Call) || p == was.prob(a));
            }
        }
        state = before;
    }
}

/// For a raise the break-even counts the call that the raiser puts in. The manager's example: over half the pot the least raise, where the menu's smallest is a
/// pot-size raise, keeps 0.64 of the folds, and 0.40 by the size of the raise alone.
#[test]
fn a_raise_has_a_break_even_of_its_own() {
    struct Pots(f64);
    impl Offers for Pots {
        fn offer(&self, state: &State, out: &mut Vec<Action>) {
            let call = state.max_bet() - state.bets()[state.current_player().unwrap()];
            out.push(Action::Fold);
            out.push(Action::RaiseTo(state.max_bet() + (self.0 * (state.pot() + call) as f64).round() as u32));
        }
    }
    let mut state = start(Street::River, 9, 975);
    let pot = state.pot();
    assert_eq!(pot, 2_050);
    state.apply(Action::RaiseTo(pot / 2)).unwrap();
    state.apply(Action::RaiseTo(pot)).unwrap();
    let hole = left(state.board())[40];
    let folds = |s: &dyn Strategy| {
        let mut out = ActionProbs::new();
        s.action_probs(&PublicState::new(&state), hole, &mut out);
        out.prob(Action::Fold)
    };
    let fair = |even: bool, pots: f64| folds(&Fair { file: toy(0.8), even, menu: Arc::new(Pots(pots)) }) / folds(&*toy(0.8));
    for (even, pots, stays) in [(true, 1.0, 0.64), (false, 1.0, 0.40), (true, 0.4, 0.86), (false, 0.4, 0.70)] {
        assert!((fair(even, pots) - stays).abs() < 0.005, "{even} {pots}: {}", fair(even, pots));
    }
}

/// Every habit moves the chances it names and no other, at states made for it.
#[test]
fn a_habit_changes_what_it_names() {
    let play = |moves: &[Action]| {
        let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 5);
        moves.iter().for_each(|&a| s.apply(a).unwrap());
        s
    };
    use Action::{Call, Check, Fold, RaiseTo};
    // Six at the table, the button is seat 0: seat 3 is first before the flop, seat 1 after it.
    let first = play(&[]);
    let raised = play(&[RaiseTo(250)]);
    let limped = play(&[Call, Fold, RaiseTo(400), Fold, Fold, Fold]);
    let into_him = play(&[Fold, Fold, RaiseTo(250), Fold, Fold, Call]);
    let from_him = play(&[Fold, Fold, RaiseTo(250), Fold, Fold, Call, Check]);
    let bet = play(&[Fold, Fold, RaiseTo(250), Fold, Fold, Call, RaiseTo(300)]);
    let cases: Vec<(&str, &State, Action, Action)> = vec![
        ("open=6", &first, RaiseTo(250), RaiseTo(600)),
        ("limp", &first, RaiseTo(250), Call),
        ("three=5", &raised, RaiseTo(750), RaiseTo(1_250)),
        ("limp=4", &limped, Fold, RaiseTo(1_600)),
        ("limp=4", &limped, Call, RaiseTo(1_600)),
        ("bet=1bb", &into_him, Check, RaiseTo(100)),
        ("donk=1bb", &into_him, Check, RaiseTo(100)),
        ("bet=2", &from_him, Check, RaiseTo(1_100)),
        ("big=2", &into_him, RaiseTo(275), RaiseTo(1_100)),
        ("raise=min", &bet, Fold, RaiseTo(600)),
        ("bet=1bb+raise=min", &bet, Fold, RaiseTo(600)),
        // Nothing of the kind here.
        ("open=6", &raised, RaiseTo(750), RaiseTo(750)),
        ("limp", &raised, RaiseTo(750), RaiseTo(750)),
        ("three=5", &first, RaiseTo(250), RaiseTo(250)),
        ("limp=4", &raised, Fold, Fold),
        ("donk=1bb", &from_him, Check, Check),
        ("bet=1bb", &bet, Call, Call),
        ("big=2", &bet, RaiseTo(900), RaiseTo(900)),
        ("raise=min", &raised, Fold, Fold),
        ("raise=min", &into_him, Check, Check),
    ];
    struct Says(Action);
    impl Strategy for Says {
        fn action_probs(&self, _: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
            out.push(self.0, 1.0);
        }
    }
    for (rule, state, file, his) in cases {
        let trick = Trick { file: Arc::new(Says(file)), rules: rules(rule).unwrap() };
        let mut out = ActionProbs::new();
        trick.action_probs(&PublicState::new(state), [0, 5], &mut out);
        assert_eq!(out.as_slice(), &[(his, 1.0)], "{rule} at {:?}", state.history());
    }
    // One hand and all hands say the same, and nothing is lost.
    let trick = Trick { file: toy(0.8), rules: rules("bet=1bb+big=2").unwrap() };
    let state = start(Street::River, 9, 700);
    let (public, list) = (PublicState::new(&state), left(state.board()));
    let all = trick.moves(&public, &list, &vec![1.0; list.len()]);
    for (h, &hole) in list.iter().enumerate().step_by(9) {
        let mut one = ActionProbs::new();
        trick.action_probs(&public, hole, &mut one);
        assert!((all.iter().map(|m| m.1[h]).sum::<f64>() - 1.0).abs() < 1e-9);
        assert!(all.iter().all(|m| (m.1[h] - one.prob(m.0)).abs() < 1e-9));
    }
    assert!(rules("bets=1bb").is_err() && rules("bet=x").is_err());
}

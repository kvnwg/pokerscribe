//! `exam::holes`: a perfect opponent at real spots, against the repo's own exact best response (`subgame::exploit`).

use std::sync::Arc;

use abstract_game::{Offers, TableMenus};
use exam::forks::Shared;
use exam::holes::{left, meets, AtOnce, Bot, Job, Look, Shy, BOT};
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
    let look = Look { bot_seat: BOT, bot: &ask_bot, file: &ask_file, menu: &*menus, odd: &[], rivers: None, rare: 0.0 };
    let [best, own, plays_on] = look.work(&state, &mine);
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

fn job(bot: Shared, bold: f64, odd: Vec<f64>, rare: f64) -> Job {
    Job { file: toy(bold), bot: Box::new(move || Bot::plain(Arc::clone(&bot))), menu: menu(), street: Street::River, odd, rivers: 0, rare, seed: 7 }
}

/// Of the file against itself he wins the same, to the last digit, and never less with more sizes.
#[test]
fn the_file_has_no_more_holes_than_itself() {
    let job = job(toy(0.8), 0.8, vec![0.6, 2.0], 0.0);
    let seen: Vec<_> = (0..400).filter_map(|d| job.deal(d)).take(6).collect();
    assert_eq!(seen.len(), 6);
    for s in seen {
        assert_eq!((s.share, s.wins[0]), ([1.0, 1.0], s.wins[1]));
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
    let job = job(shy, 0.8, vec![0.6, 1.25], 0.0);
    let seen: Vec<_> = (0..400).filter_map(|d| job.deal(d)).take(6).collect();
    let more = |how: usize| seen.iter().map(|s| s.wins[1][how] - s.wins[0][how]).sum::<f64>();
    assert_eq!((more(1), more(2)), (0.0, 0.0));
    assert!(more(0) > 0.0);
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
        let look = Look { bot_seat: BOT, bot: &ask_bot, file: &ask_file, menu: &*menus, odd: &[], rivers, rare: 0.0 };
        look.work(&state, &mine).map(|v| v.iter().sum::<f64>())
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

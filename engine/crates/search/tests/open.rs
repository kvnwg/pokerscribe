//! What a round of ours gives to somebody who knows how we play it (`search::quality::open`): nothing where we play as the solve says, the pot where we give up, and the same whoever acts first.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver as _};
use lbr::{card_mask, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Config, State};
use search::cards::{blocked, combo_cards, eval_card};
use search::over::{Named, Over};
use search::quality::open::open;
use search::quality::rest::{by_hand, Moves};
use search::six::Limit;
use search::street::{player_of, pot_seats};

const PLAYERS: usize = 4;
const STACK_BB: u32 = 20;

/// The 169 starting hands, then the category of the best hand.
#[derive(Clone, Copy, Debug, Default)]
struct Category;

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 9 }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole.iter().chain(board).map(|&c| eval_card(c)).collect();
        eval::eval(&cards).category() as u64
    }
}

type File = TableBlueprint<Category>;

fn file() -> Arc<File> {
    use Size::*;
    let bets = vec![vec![Pot(0.5), Pot(1.0), AllIn], vec![AllIn]];
    let menus = TableMenus::from_menus(&Menus { streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], bets.clone(), bets.clone(), bets], limp: true });
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus, Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
    Arc::new(TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap())
}

/// A searcher without a brake and without a doubt, so that it plays what its solve says; it thinks from `street` on.
fn searcher(file: &Arc<File>, street: Street) -> Over<File> {
    let streets = if street == Street::Flop { "flop+turn+river&live=8/4/s20" } else { "turn+river" };
    let named = Named::parse(&format!("streets={streets}&live-turn=8/4/s20&iters=400/400/400&stop=0.0005@x")).unwrap();
    Over::new(Arc::clone(file), Arc::new(file.game().menus().clone()), named.settings, Limit::default(), true).unwrap().read_by(file.clone()).looking_on(file.clone())
}

/// The hands that `seat` holds at `start` if it has played as the file: what the searcher, too, takes them for.
fn holds(file: &Arc<File>, seed: u64, start: &State, seat: usize) -> Vec<f64> {
    let mask = card_mask(start.board());
    let combos: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).collect();
    let hands: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
    let (mut state, mut now) = (State::from_seed(&Config::new(&[STACK_BB * 100; PLAYERS], 50, 100, 0, 0).unwrap(), seed), vec![1.0; hands.len()]);
    let mut out = vec![0.0; NUM_COMBOS];
    for m in start.history() {
        if m.seat as usize == seat {
            let mut p = vec![0.0; hands.len()];
            file.action_prob_for_range(&PublicState::new(&state), m.action, &hands, &mut p);
            let next: Vec<f64> = now.iter().zip(p).map(|(x, p)| x * p).collect();
            // A move that the file never makes says nothing.
            if next.iter().any(|&x| x > 0.0) {
                now = next;
            }
        }
        state.apply(m.action).unwrap();
    }
    combos.iter().zip(now).for_each(|(&c, x)| out[c] = x);
    out
}

/// Gives up whatever it holds.
struct GivesUp;
impl Moves for GivesUp {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let free = public.legal_actions().allows(Action::Check);
        by_hand(hands, weights, &mut |_, out: &mut ActionProbs| out.push(if free { Action::Check } else { Action::Fold }, 1.0))
    }
}

/// Every hand goes all in.
struct Shoves;
impl Moves for Shoves {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let (legal, all) = (public.legal_actions(), Action::RaiseTo(STACK_BB * 100));
        by_hand(hands, weights, &mut |_, out: &mut ActionProbs| out.push(if legal.allows(all) { all } else { Action::Call }, 1.0))
    }
}

/// A hand of four in which the first raises to three blinds, as the file does, and the big blind calls, at the start of `street`.
fn start(seed: u64, street: Street) -> State {
    let mut state = State::from_seed(&Config::new(&[STACK_BB * 100; PLAYERS], 50, 100, 0, 0).unwrap(), seed);
    for a in [Action::RaiseTo(300), Action::Fold, Action::Fold, Action::Call] {
        state.apply(a).unwrap();
    }
    while state.street() != street {
        state.apply(Action::Check).unwrap();
    }
    state
}

#[test]
fn knowing_us_is_worth_nothing_where_we_play_as_the_solve_and_the_pot_where_we_give_up() {
    let file = file();
    for (street, seed) in [(Street::Flop, 1), (Street::Turn, 2)] {
        let (over, at) = (searcher(&file, street), start(seed, street));
        let (seats, pot) = (pot_seats(&at), at.pot() as f64);
        for me in seats {
            let him = seats[(seats[0] == me) as usize];
            let (mine, his) = (holds(&file, seed, &at, me), holds(&file, seed, &at, him));
            let solves = over.beside(None);
            let out = open(&over.beside(None), &at, me, &mine, &his, &[&solves, &GivesUp, &Shoves], 0.0).unwrap();
            let name = format!("{street:?}, we are player {}, the pot {pot}: {out:?}, {:?}", player_of(&at, me), solves.counts());
            // As the solve: nobody gains by knowing it, nothing is given away, and no move differs.
            assert!(solves.counts().left == 0 && out.other[0] < 1e-6, "{name}");
            assert!((out.knows[0] - out.level).abs() < 0.004 * pot && out.costs[0] >= -1e-6 && out.costs[0] < 0.004 * pot, "{name}");
            // Whoever gives up loses the pot at least to somebody who knows it (on the round that comes next we play on), and that is dear.
            assert!(out.knows[1] > pot * (1.0 - 1e-6) && out.costs[1] > 0.02 * pot && out.other[1] > 0.1, "{name}");
            // All in with everything: he waits for good hands and wins more from it if he knows it.
            assert!(out.knows[2] > out.level + 0.05 * pot && out.costs[2] > -1e-6, "{name}");
        }
    }
}

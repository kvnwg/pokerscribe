//! The council with search on the river (`council:FILE?...&river=SHARE`): its own move there comes from [`Over`], and
//! nothing else about it changes.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use arena::{play_sessions, Agent, SessionConfig};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use council::agent::{Council, Named, Options};
use council::strategy::Readable;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::State;
use search::over::Over;
use search::quality::hands::{file_action, play, tables};
use search::six::Limit;
use search::solve::Settings;

/// Card groups by the kind of hand.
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

type File = Arc<TableBlueprint<Category>>;

/// A small file: six at the table, 20 big blinds each, trained briefly on one thread.
fn file() -> File {
    use Size::*;
    let menus = TableMenus::from_menus(&Menus {
        streets: [vec![vec![AllIn]], vec![vec![Pot(0.75), AllIn], vec![AllIn]], vec![vec![Pot(1.0), AllIn]], vec![vec![Pot(0.5), AllIn]]],
        limp: true,
    });
    let game = || TableGame::new(6, 20, &menus, Category, 1 << 24).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 100 } else { 1_000 });
    Arc::new(TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap())
}

fn over(file: &File) -> Arc<Over<TableBlueprint<Category>>> {
    let settings = Settings { river_iterations: 60, blind: 0.2, ..Settings::default() };
    let over = Over::new(file.clone(), Arc::new(file.game().menus().clone()), settings, Limit::default(), false).unwrap();
    Arc::new(over.read_by(file.clone()))
}

fn options(text: &str) -> Options {
    Named::parse(&format!("f?salt=1&home=seat&{text}")).unwrap().options
}

/// Its chances with `hand` at `state`.
fn chances(of: &dyn Strategy, state: &State, hand: [Card; 2]) -> Vec<(nlhe::Action, f64)> {
    let mut out = ActionProbs::new();
    of.action_probs(&PublicState::new(state), hand, &mut out);
    let mut out: Vec<_> = out.as_slice().iter().copied().filter(|x| x.1 > 0.0).collect();
    out.sort_by_key(|x| format!("{:?}", x.0));
    out
}

/// The same moves, with chances that differ by no more than a rounding error: one list was added up in another order.
fn same(a: &[(nlhe::Action, f64)], b: &[(nlhe::Action, f64)]) -> bool {
    a.len() == b.len() && a.iter().zip(b).all(|(x, y)| x.0 == y.0 && (x.1 - y.1).abs() < 1e-6)
}

/// With nobody to ask it is search over the file, in every hand of a session.
#[test]
fn with_nobody_to_ask_it_plays_as_search_over_the_file() {
    let file = file();
    let council = Council::new(file.clone(), options("kinds=none")).with_river(over(&file));
    let arms = [council::agent::agent("council", Arc::new(council)), search::play::strategy_agent("over", over(&file))];
    let plain = Council::new(file.clone(), options("kinds=none"));
    let arms = [arms[0].clone(), arms[1].clone(), council::agent::agent("plain", Arc::new(plain))];
    let stations = |_| (0..5).map(|k| arena::simbots::agent(&format!("sim:station#{k}")).unwrap()).collect::<Vec<Agent>>();
    let config = SessionConfig { hands: 150, stack: 2_000, threads: 2, ..SessionConfig::new(7, 4) };
    let rows = play_sessions(&config, &arms, &stations, &|_| {}).unwrap();
    assert!(rows.iter().all(|r| r.illegal == [0; 3]));
    assert!(rows.iter().all(|r| r.bb_per_100[0] == r.bb_per_100[1]), "council and search over the file");
    assert!(rows.iter().any(|r| r.bb_per_100[0] != r.bb_per_100[2]), "search changed something");
}

/// Read by an attacker: before the river and in bigger pots it is the plain council, on the river of a pot of two its own move comes
/// from the search, for one hand and for all of them.
#[test]
fn only_its_own_move_on_the_river_of_a_pot_of_two_changes() {
    let file = file();
    let read = |kinds: &str, river: bool| {
        let council = Council::new(file.clone(), options(kinds));
        Readable::new(Arc::new(if river { council.with_river(over(&file)) } else { council }), None)
    };
    let (bare, asking, plain) = (read("kinds=none", true), read("kinds=G&notes=off&gate=on", true), read("kinds=G&notes=off&gate=on", false));
    let searcher = over(&file);
    let (mut twos, mut others, mut apart) = (0, 0, 0);
    for deal in 0..600 {
        if twos >= 6 && others >= 12 {
            break;
        }
        let hand = play(&file, &tables()[deal as usize % 6], 11, deal, &mut |s, u| file_action(&file, s, u));
        for (state, action) in &hand.moves {
            let seat = state.current_player().unwrap();
            let hole = state.hole_cards(seat);
            let two = state.street() == Street::River && state.active_mask().count_ones() == 2;
            if two && twos < 6 {
                twos += 1;
                let own = chances(&*searcher, state, hole);
                assert!(same(&chances(&bare, state, hole), &own), "{state:?}");
                apart += !same(&own, &chances(&*file, state, hole)) as usize;
                let hands: Vec<[Card; 2]> = (0..20).map(|k| [2 * k, 2 * k + 1]).filter(|h| h.iter().all(|c| !state.board().contains(c))).collect();
                let mut all = [vec![0.0; hands.len()], vec![0.0; hands.len()]];
                bare.action_prob_for_range(&PublicState::new(state), *action, &hands, &mut all[0]);
                searcher.action_prob_for_range(&PublicState::new(state), *action, &hands, &mut all[1]);
                assert!(all[0].iter().zip(&all[1]).all(|(a, b)| (a - b).abs() < 1e-6), "{all:?}");
            } else if !two && others < 12 && !state.board().is_empty() {
                others += 1;
                assert_eq!(chances(&asking, state, hole), chances(&plain, state, hole));
            }
        }
    }
    assert!(twos == 6 && others == 12 && apart > 0, "{twos} {others} {apart}");
}

#[test]
fn the_name_asks_for_it_and_the_council_alone_cannot_open_it() {
    let named = Named::parse("a.bps?salt=1&river=0.2").unwrap();
    assert_eq!(named.options, Options { river: Some(0.2), ..Named::parse("a.bps?salt=1").unwrap().options });
    assert!(named.open().is_err_and(|e| e.contains("river=")));
    assert!(Named::parse("a.bps?river=2").is_err() && Named::parse("a.bps?river=on").is_err());
    assert_eq!(Named::parse("a.bps").unwrap().options.river, None);
}

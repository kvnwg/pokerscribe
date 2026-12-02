//! Phase 8b, S2: Phase 7's two-player search on a pot of two at a six-max table. The pot's
//! two seats by position; a table pot with the folded seats' chips in it solves bit for bit
//! as the heads-up pot of the same size, stacks and ranges (dead chips are pot like any
//! other, and the subgame pays the pot to its winner); the table blueprint's menus build a
//! legal tree whose turn and river solve.

use abstract_game::{Menus, Offers, TableMenus};
use lbr::PublicState;
use nlhe::{parse_card, Action, Card, Config, Deal, State, Street};
use search::cards::{combo_cards, NUM_COMBOS};
use search::solve::{solve_street, Inputs, LeafBlueprint, Settings, StreetSolve};
use search::street::{player_of, pot_seats, Kind, StreetTree};

use Action::{Call, Check, Fold, RaiseTo};

fn cards(s: &str) -> Vec<Card> {
    s.split_whitespace()
        .map(|c| parse_card(c).unwrap())
        .collect()
}

/// A hand with these stacks, the button in seat `button`, and these hole cards and board.
fn hand(stacks: &[u32], button: usize, holes: &str, board: &str) -> State {
    let config = Config::new(stacks, 50, 100, 0, button).unwrap();
    let h = cards(holes);
    let hole: Vec<[Card; 2]> = h.chunks(2).map(|p| [p[0], p[1]]).collect();
    let board: [Card; 5] = cards(board).try_into().unwrap();
    State::new(&config, Deal::new(&hole, board).unwrap()).unwrap()
}

fn play(state: &mut State, actions: &[Action]) {
    for &a in actions {
        state.apply(a).unwrap();
    }
}

const SIX: &str = "2c 3c 4d 5d 6h 7h 8s 9s Tc Jc Qd Kd";
const BOARD: &str = "Ah Kh 7d 2s 9h";

/// No leaf tables: every flop leaf is valued by equity, checked down.
struct NoLeaves;

impl LeafBlueprint for NoLeaves {
    fn leaf_bucket(&self, hole: [Card; 2], _: &[Card]) -> u64 {
        (hole[0] % 9) as u64
    }
    fn leaf_node(&self, _: &PublicState<'_>) -> Option<u32> {
        None
    }
}

/// Two ranges over the 1,326 combos, made up but fixed.
fn ranges() -> [Vec<f64>; 2] {
    [0u64, 1].map(|p| {
        (0..NUM_COMBOS)
            .map(|c| {
                let [a, b] = combo_cards(c);
                let h = (a as u64 * 53 + b as u64 + 7 * p) % 11;
                if h < 3 {
                    0.0
                } else {
                    h as f64 / 10.0
                }
            })
            .collect()
    })
}

fn solve(state: &State, menus: &dyn Offers, settings: &Settings) -> StreetSolve {
    let r = ranges();
    let inputs = Inputs {
        start: state,
        board: state.board(),
        weights: [&r[0], &r[1]],
        extras: Vec::new(),
        frozen: Vec::new(),
        searcher: 0,
    };
    solve_street(&NoLeaves, None, menus, settings, &inputs, None).unwrap()
}

fn settings() -> Settings {
    Settings {
        flop_iterations: 60,
        turn_iterations: 40,
        river_iterations: 200,
        flop_parallel: false,
        ..Settings::default()
    }
}

fn same(a: &StreetSolve, b: &StreetSolve) {
    assert_eq!(a.combos, b.combos);
    assert_eq!(a.strategy, b.strategy, "the strategies, bit for bit");
    assert_eq!(a.iterations, b.iterations);
    assert_eq!(a.exploitability.to_bits(), b.exploitability.to_bits());
    assert_eq!(a.tree.nodes.len(), b.tree.nodes.len());
}

#[test]
fn the_pot_seats_are_the_two_still_in_out_of_position_first() {
    // Six-max, button 0: seat 3 opens, the button calls, both blinds fold.
    let mut s = hand(&[10_000; 6], 0, SIX, BOARD);
    play(&mut s, &[RaiseTo(250), Fold, Fold, Call, Fold, Fold]);
    assert_eq!(s.street(), Street::Flop);
    assert_eq!(pot_seats(&s), [3, 0]);
    assert_eq!(player_of(&s, 3), 0);
    assert_eq!(player_of(&s, 0), 1);
    assert_eq!(s.current_player(), Some(3));
    // Between the blinds: the small blind is out of position.
    let mut b = hand(&[10_000; 6], 0, SIX, BOARD);
    play(&mut b, &[Fold, Fold, Fold, Fold, Call, Check]);
    assert_eq!(pot_seats(&b), [1, 2]);
    // Heads-up: the big blind and the button, as in Phase 7, before the flop too.
    let h = hand(&[10_000; 2], 1, "2c 3c 4d 5d", BOARD);
    assert_eq!(pot_seats(&h), [0, 1]);
    assert_eq!(h.big_blind_seat(), 0);
}

#[test]
#[should_panic(expected = "a pot of two players, not 3")]
fn a_pot_of_three_is_not_a_pot_of_two() {
    let mut s = hand(&[10_000; 6], 0, SIX, BOARD);
    play(&mut s, &[RaiseTo(250), Fold, Fold, Call, Fold, Call]);
    pot_seats(&s);
}

/// The same pot of 650 with 9,750 behind each: at a six-max table, seat 3's open called by
/// the button with both blinds' 150 chips dead; and heads-up, an open to 325 called.
fn table_and_heads_up() -> (State, State) {
    let mut t = hand(&[10_000; 6], 0, SIX, BOARD);
    play(&mut t, &[RaiseTo(250), Fold, Fold, Call, Fold, Fold]);
    let mut h = hand(&[10_075; 2], 0, "2c 3c 4d 5d", BOARD);
    play(&mut h, &[RaiseTo(325), Call]);
    for s in [&t, &h] {
        assert_eq!(s.street(), Street::Flop);
        assert_eq!(s.pot(), 650);
        let [oop, ip] = pot_seats(s);
        assert_eq!((s.stacks()[oop], s.stacks()[ip]), (9_750, 9_750));
    }
    (t, h)
}

#[test]
fn dead_chips_solve_as_the_same_pot_heads_up() {
    let (mut t, mut h) = table_and_heads_up();
    let menus = Menus::standard();
    let settings = settings();
    // The flop (leaves by equity), the turn and the river, each from its start.
    for street in [Street::Flop, Street::Turn, Street::River] {
        assert_eq!((t.street(), h.street()), (street, street));
        let a = solve(&t, &menus, &settings);
        let b = solve(&h, &menus, &settings);
        same(&a, &b);
        assert!(a.iterations > 0);
        assert_eq!(a.tree.seats, [3, 0]);
        assert_eq!(b.tree.seats, [1, 0]);
        // The same tree: the same actions everywhere, and a fold is the same player's.
        for (x, y) in a.tree.nodes.iter().zip(&b.tree.nodes) {
            assert_eq!(x.path, y.path);
            assert_eq!(x.put, y.put);
            match (&x.kind, &y.kind) {
                (Kind::Fold { folder: f }, Kind::Fold { folder: g }) => assert_eq!(f, g),
                (Kind::Decision { player: p, .. }, Kind::Decision { player: q, .. }) => {
                    assert_eq!(p, q)
                }
                (Kind::Showdown, Kind::Showdown) | (Kind::End, Kind::End) => {}
                (k, l) => panic!("{k:?} against {l:?}"),
            }
        }
        // Both check to the next street.
        play(&mut t, &[Check, Check]);
        play(&mut h, &[Check, Check]);
    }
}

#[test]
fn a_pot_between_the_blinds_solves_as_phase_7_s() {
    // Everyone folds to the small blind, who completes; the big blind checks: the same
    // pot heads-up, where the button is the small blind.
    let mut t = hand(&[10_000; 6], 0, SIX, BOARD);
    play(&mut t, &[Fold, Fold, Fold, Fold, Call, Check]);
    let mut h = hand(&[10_000; 2], 0, "2c 3c 4d 5d", BOARD);
    play(&mut h, &[Call, Check]);
    let menus = Menus::standard();
    let settings = settings();
    for _ in 0..3 {
        same(&solve(&t, &menus, &settings), &solve(&h, &menus, &settings));
        play(&mut t, &[Check, Check]);
        play(&mut h, &[Check, Check]);
    }
}

#[test]
fn a_table_blueprint_s_menus_build_a_legal_tree_that_solves() {
    let menus = TableMenus::by_name("six-lean").unwrap();
    let (mut t, _) = table_and_heads_up();
    // A bet off the menu by the player out of position, added where it was made.
    let extra = search::street::Extra {
        path: Vec::new(),
        action: RaiseTo(111),
    };
    for street in [Street::Flop, Street::Turn, Street::River] {
        let extras = if street == Street::Flop {
            vec![extra.clone()]
        } else {
            Vec::new()
        };
        let tree = StreetTree::build(&t, &menus, &extras);
        let mut decisions = 0;
        let mut offered = Vec::new();
        for n in &tree.nodes {
            match &n.kind {
                Kind::Decision {
                    player, actions, ..
                } => {
                    decisions += 1;
                    let seat = n.state.current_player().unwrap();
                    assert_eq!(tree.seats[*player], seat);
                    let legal = n.state.legal_actions();
                    assert!(actions.iter().all(|&a| legal.allows(a)), "{actions:?}");
                    offered.clear();
                    menus.actions(&n.state, &mut offered);
                    assert!(offered.iter().all(|a| actions.contains(a)));
                    let added = actions.len() - offered.len();
                    assert_eq!(added, usize::from(n.path.is_empty() && !extras.is_empty()));
                }
                Kind::Fold { folder } => {
                    assert!(n.state.is_folded(tree.seats[*folder]));
                    assert!(!n.state.is_folded(tree.seats[1 - folder]));
                }
                Kind::Showdown | Kind::End => {}
            }
        }
        assert!(decisions > 3, "{decisions}");
        if street != Street::Flop {
            let solved = solve(&t, &menus, &settings());
            for (id, n) in solved.tree.nodes.iter().enumerate() {
                if let Kind::Decision {
                    player, actions, ..
                } = &n.kind
                {
                    let k = actions.len();
                    for pos in 0..solved.combos[*player].len() {
                        let row = &solved.strategy[id][pos * k..(pos + 1) * k];
                        let total: f32 = row.iter().sum();
                        assert!((total - 1.0).abs() < 1e-3, "{row:?}");
                    }
                }
            }
        }
        play(&mut t, &[Check, Check]);
    }
}

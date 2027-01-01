//! What a hand is worth at the end of the flop if the other player goes on as another file does, by its own card groups (`lean-ends=files`, `search::live::GoesOn`).

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{ReadRules, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver as _};
use lbr::{combo_index, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, Deal, State};
use search::cards::{combo_cards, eval_card};
use search::flop::WAYS;
use search::leaf::{biased, PRIOR_DEALS as PULL};
use search::live::{Alike, GoesOn, How, LeafWorker, Move};

const PLAYERS: usize = 4;
const STACK_BB: u32 = 20;

/// The 169 starting hands, then the category of the best hand; with `fine` 2 also whether the higher card is over a nine.
#[derive(Clone, Copy, Debug)]
struct Category {
    fine: u64,
}

impl Bucketer for Category {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 9 * self.fine }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return preflop_class(hole) as u64;
        }
        let cards: Vec<eval::Card> = hole.iter().chain(board).map(|&c| eval_card(c)).collect();
        let high = hole.iter().map(|c| c / 4).max().unwrap() > 7;
        eval::eval(&cards).category() as u64 * self.fine + if self.fine == 2 && high { 1 } else { 0 }
    }
}

type File = TableBlueprint<Category>;

fn file(seed: u64, fine: u64, later: Vec<Vec<Size>>) -> Arc<File> {
    use Size::*;
    let flop = vec![vec![Pot(0.5), AllIn], vec![AllIn]];
    let menus = TableMenus::from_menus(&Menus { streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], flop, later.clone(), later], limp: true });
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus, Category { fine }, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, seed));
    solver.run(if cfg!(debug_assertions) { 300 } else { 4_000 });
    // Where it meets a bet that it doesn't know, it takes the nearest: a file's own way throws a coin there by the cards on the table, and here every river card is asked.
    let rules = ReadRules::parse("nearest").unwrap();
    Arc::new(TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap().with_read_rules(rules))
}

fn bets() -> Vec<Vec<Size>> {
    vec![vec![Size::Pot(0.5), Size::Pot(1.0), Size::AllIn], vec![Size::AllIn]]
}

/// `7h` and such, one after the other.
fn cards(text: &str) -> Vec<Card> {
    let at = |list: &str, c: u8| list.bytes().position(|x| x == c).unwrap() as Card;
    text.split_whitespace().map(|c| at("23456789TJQKA", c.as_bytes()[0]) * 4 + at("cdhs", c.as_bytes()[1])).collect()
}

/// A hand of four on this board in which two limp and see the flop, and what they do on it.
fn hand(board: [Card; 5], moves: &[Action]) -> State {
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let free: Vec<Card> = (0..52).filter(|c| !board.contains(c)).collect();
    let holes: Vec<[Card; 2]> = free.chunks_exact(2).take(PLAYERS).map(|c| [c[0], c[1]]).collect();
    let mut state = State::new(&config, Deal::new(&holes, board).unwrap()).unwrap();
    for a in [Action::Fold, Action::Fold, Action::Call, Action::Check].iter().chain(moves) {
        state.apply(*a).unwrap();
    }
    state
}

/// The share of the pot at `start` that the player out of position ends up with, counted as in the leaf tables: what he takes from the whole pot less what he has put in since.
fn played_out(state: &State, start: &State, seats: [usize; 2], hands: [[Card; 2]; 2], board: &[Card; 5], plays: &[&dyn Fn(&State, [Card; 2]) -> Vec<(Action, f64)>; 2]) -> f64 {
    let put = (state.committed()[seats[0]] - start.committed()[seats[0]]) as f64;
    let share = |part: f64| (part * state.pot() as f64 - put) / start.pot() as f64;
    if state.is_folded(seats[0]) {
        return share(0.0);
    }
    if state.is_folded(seats[1]) {
        return share(1.0);
    }
    let Some(seat) = state.current_player().filter(|_| !state.is_terminal()) else {
        let value = |h: [Card; 2]| eval::eval(&h.iter().chain(board).map(|&c| eval_card(c)).collect::<Vec<_>>()).value();
        let (a, b) = (value(hands[0]), value(hands[1]));
        return share(if a > b { 1.0 } else if a == b { 0.5 } else { 0.0 });
    };
    let who = usize::from(seat == seats[1]);
    plays[who](state, hands[who]).into_iter().filter(|x| x.1 > 0.0).map(|(a, p)| {
        let mut next = state.clone();
        next.apply(a).unwrap();
        p * played_out(&next, start, seats, hands, board, plays)
    }).sum()
}

const ALL: How = How { runouts: 2_352, partners: 0, classes: Some((Alike::Cards, 1_326)) };

#[test]
fn our_own_file_as_another_one_says_what_it_says_itself() {
    let ours = file(3, 1, bets());
    let flop = cards("Ah 8d 3c");
    let mine: Vec<usize> = (0..1_326).step_by(7).filter(|&c| combo_cards(c).iter().all(|x| !flop.contains(x))).collect();
    let his: Vec<usize> = (0..1_326).step_by(5).filter(|&c| combo_cards(c).iter().all(|x| !flop.contains(x))).collect();
    let board = cards("Ah 8d 3c 5s 5h").try_into().unwrap();
    let (checked, bet) = (hand(board, &[Action::Check, Action::Check]), hand(board, &[Action::RaiseTo(100), Action::Call]));
    let how = How::parse("98/16/s20").unwrap();
    // We go on as our file does, or pick among its four ways too, as the whole bot does.
    for (him, own) in [(0, 1), (1, 1), (0, 4), (1, 4)] {
        let combos = if him == 1 { [&mine[..], &his[..]] } else { [&his[..], &mine[..]] };
        let choices = if him == 1 { [own, 4] } else { [4, own] };
        let today = ours.values(&how, &flop, combos, &[&checked, &bet], choices);
        let beside = ours.values_beside(&how, &flop, combos, &[&checked, &bet], choices, him, &[&*ours]).unwrap();
        assert_eq!((&today.classes, today.sizes), (&beside.classes, beside.sizes));
        for (a, b) in today.tables.iter().zip(&beside.tables) {
            let (a, b) = (a.as_ref().unwrap(), b.as_ref().unwrap());
            assert_eq!((a.len(), a.len() * 2), (today.sizes[0] * today.sizes[1] * 4 * own, b.len()));
            for (was, is) in a.chunks_exact(4 * own).zip(b.chunks_exact(WAYS * own)) {
                for o in 0..own {
                    for way in 0..WAYS {
                        let as_ours = was[lies(him, if way < 4 { way } else { 0 }, o, 4, own)];
                        assert_eq!(is[lies(him, way, o, WAYS, own)].to_bits(), as_ours.to_bits(), "{him} {own}: his way {way} against ours {o}");
                    }
                }
            }
        }
    }
}

/// Where his way `way` of `ways` against our `o` of `own` lies in a cell of a table: the player out of position comes first.
fn lies(him: usize, way: usize, o: usize, ways: usize, own: usize) -> usize {
    if him == 1 { o * ways + way } else { way * own + o }
}

fn probs(file: &Arc<File>, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    file.action_probs(&PublicState::new(state), hole, &mut out);
    out.as_slice().to_vec()
}

/// Our file's move in one of its four ways to go on: as it is, or with more folds, more checks and calls, or more raises.
fn in_a_way(ours: &Arc<File>, way: usize, state: &State, hole: [Card; 2]) -> Vec<(Action, f64)> {
    let plain = probs(ours, state, hole);
    let Some(more) = way.checked_sub(1) else { return plain };
    let kinds: Vec<usize> = plain.iter().map(|x| match x.0 { Action::Fold => 0, Action::Check | Action::Call => 1, Action::RaiseTo(_) => 2 }).collect();
    let mut out = vec![0.0; plain.len()];
    biased(&plain.iter().map(|x| x.1).collect::<Vec<_>>(), &kinds, more, &mut out);
    plain.iter().zip(out).map(|(x, p)| (x.0, p)).collect()
}

/// Every move of our file's menu at `state`, as chips of the real hand, with what it says.
fn menu(ours: &Arc<File>, state: &State) -> Vec<(Action, Move)> {
    let seat = state.current_player().unwrap();
    let (bet, pot) = (state.max_bet() as f64, (state.pot() + state.max_bet() - state.bets()[seat]) as f64);
    let (_, moves) = ours.place(state).unwrap();
    moves.into_iter().map(|m| (match m {
        Move::Fold => Action::Fold,
        Move::Pass if state.legal_actions().check => Action::Check,
        Move::Pass => Action::Call,
        Move::Raise(share) => Action::RaiseTo((bet + share * pot).round() as u32),
        Move::AllIn(_) => Action::RaiseTo(state.bets()[seat] + state.stacks()[seat]),
    }, m)).collect()
}

/// The prices of `ours` beside `file` against the same hands played out one by one: from `moves` on, where `on` are the cards that lie by then. How many of them come out otherwise than
/// our own file's.
fn against_by_hand(ours: &Arc<File>, file: &Arc<File>, him: usize, on: &[Card], moves: &[Action], hands: [[&str; 2]; 2]) -> usize {
    // The solve wants its hands in order.
    let sorted = hands.map(|h| {
        let mut c = h.map(|x| { let x = cards(x); combo_index(x[0], x[1]) });
        c.sort_unstable();
        c
    });
    let state = |more: &[Card]| {
        let mut board = on.to_vec();
        board.extend(more);
        board.extend((0..52).filter(|c| !on.contains(c)).take(5 - board.len()).collect::<Vec<Card>>());
        hand(board.try_into().unwrap(), moves)
    };
    let values = ours.values_beside(&ALL, on, [&sorted[0], &sorted[1]], &[&state(&[])], [4, 4], him, &[&**file]).unwrap();
    let table = values.tables[0].as_ref().unwrap();
    let plain = |s: &State, h: [Card; 2]| probs(ours, s, h);
    // His move, and then that one of ours that says the same or comes nearest.
    let his = |s: &State, h: [Card; 2]| {
        let menu = menu(ours, s);
        let says: Vec<Move> = menu.iter().map(|x| x.1).collect();
        let mut out: Vec<(Action, f64)> = menu.iter().map(|x| (x.0, 0.0)).collect();
        probs(file, s, h).into_iter().for_each(|(a, p)| out[Move::of(s, a).among(&says)].1 += p);
        out
    };
    let mut apart = 0;
    // Against each of our own four ways; on the flop, where playing it out takes long, against two of them.
    for o in if on.len() == 4 { vec![0, 1, 2, 3] } else { vec![0, 3] } {
        let own = |s: &State, h: [Card; 2]| in_a_way(ours, o, s, h);
        let (mut by_hand, mut cells, mut many) = (vec![], vec![], 0);
        for (a, b) in [(0, 0), (0, 1), (1, 0), (1, 1)] {
            let held = [combo_cards(sorted[0][a]), combo_cards(sorted[1][b])];
            let left: Vec<Card> = (0..52).filter(|c| !held.iter().flatten().chain(on).any(|x| x == c)).collect();
            let runouts: Vec<Vec<Card>> = match on.len() {
                4 => left.iter().map(|&r| vec![r]).collect(),
                _ => left.iter().flat_map(|&t| left.iter().filter(move |&&r| r != t).map(move |&r| vec![t, r])).collect(),
            };
            // Out of position sits whoever acts first after the flop: the small blind.
            let mean = |his: &dyn Fn(&State, [Card; 2]) -> Vec<(Action, f64)>| runouts.iter().map(|more| {
                let at = state(more);
                let plays = if him == 1 { [&own as _, his] } else { [his, &own as _] };
                played_out(&at, &at, [1, 2], held, &[on, &more[..]].concat().try_into().unwrap(), &plays)
            }).sum::<f64>() / runouts.len() as f64;
            by_hand.push([mean(&plain), mean(&his)]);
            cells.push((values.classes[0][a] as usize * values.sizes[1] + values.classes[1][b] as usize) * WAYS * 4);
            many = left.len() * if on.len() == 4 { 1 } else { left.len() - 1 };
        }
        for (i, &cell) in cells.iter().enumerate() {
            let price = |way: usize| table[cell + lies(him, way, o, WAYS, 4)] as f64;
            for (way, x) in [(0, 0), (4, 1)] {
                // A table pulls every price a little towards what the two hands are worth by themselves, as if that had come up a few times more.
                let side = |of: [usize; 2]| (by_hand[of[0]][x] + by_hand[of[1]][x]) / 2.0;
                let alone = side([i & 2, i | 1]) + side([i & 1, i | 2]) - (side([0, 1]) + side([2, 3])) / 2.0;
                let pulled = (by_hand[i][x] * many as f64 + PULL * alone) / (many as f64 + PULL);
                assert!((price(way) - pulled).abs() < 1e-4, "{him}, {} cards, way {way} against our {o}: {} by hand {pulled}", on.len(), price(way));
            }
            apart += usize::from(o == 0 && (price(4) - price(0)).abs() > 1e-3);
        }
    }
    apart
}

#[test]
fn another_file_goes_on_by_its_own_cards_and_moves() {
    // The same bets and other card groups, and then other bets as well.
    let (ours, same, other) = (file(3, 1, bets()), file(4, 2, bets()), file(5, 2, vec![vec![Size::Pot(0.7), Size::AllIn], vec![Size::AllIn]]));
    let board = cards("Ah 8d 3c 5s");
    let (checks, hands) = ([Action::Check; 4], [["As Kd", "7h 6h"], ["8c 8s", "Kh Th"]]);
    let mut apart = [0; 2];
    for him in [1, 0] {
        // Every card to come is counted on both sides, so the two agree to the rounding.
        for file in [&same, &other] {
            apart[0] += against_by_hand(&ours, file, him, &board, &checks, hands);
            apart[0] += against_by_hand(&ours, file, him, &board, &[Action::Check, Action::Check, Action::RaiseTo(100), Action::Call], hands);
        }
        // With two cards to come his group on the turn counts too.
        apart[1] += against_by_hand(&ours, &other, him, &board[..3], &checks[..2], hands);
    }
    println!("{apart:?} otherwise than our own file");
    assert!(apart[0] > 8 && apart[1] > 2, "{apart:?}");
}

/// The files' ways come from one table of them all: each has to say what it says with no other file beside it, to the last digit, wherever it stands in the row.
#[test]
fn several_files_at_once_say_what_each_says_alone() {
    let ours = file(3, 1, bets());
    let others = [file(4, 2, bets()), file(5, 2, vec![vec![Size::Pot(0.7), Size::AllIn], vec![Size::AllIn]]), file(6, 1, bets()), ours.clone()];
    let flop = cards("Ah 8d 3c");
    let mine: Vec<usize> = (0..1_326).step_by(7).filter(|&c| combo_cards(c).iter().all(|x| !flop.contains(x))).collect();
    let his: Vec<usize> = (0..1_326).step_by(5).filter(|&c| combo_cards(c).iter().all(|x| !flop.contains(x))).collect();
    let board = cards("Ah 8d 3c 5s 5h").try_into().unwrap();
    let (checked, bet) = (hand(board, &[Action::Check, Action::Check]), hand(board, &[Action::RaiseTo(100), Action::Call]));
    for (how, him, own) in [("98/16/s20", 1, 4), ("98/16/s20", 0, 1), ("48/400/s20", 1, 1), ("48/400/s20", 0, 4)] {
        let how = How::parse(how).unwrap();
        let (combos, choices) = if him == 1 { ([&mine[..], &his[..]], [own, 4]) } else { ([&his[..], &mine[..]], [4, own]) };
        let asked = |files: &[&dyn GoesOn]| ours.values_beside(&how, &flop, combos, &[&checked, &bet], choices, him, files).unwrap();
        let together = asked(&others.iter().map(|f| &**f as &dyn GoesOn).collect::<Vec<_>>());
        let mut unlike = 0;
        for (place, file) in others.iter().enumerate() {
            let alone = asked(&[&**file]);
            for (all, one) in together.tables.iter().zip(&alone.tables) {
                let cells = all.as_ref().unwrap().chunks_exact(WAYS * own).zip(one.as_ref().unwrap().chunks_exact(WAYS * own));
                for (all, one) in cells {
                    for o in 0..own {
                        let (x, y) = (all[lies(him, 4 + place, o, WAYS, own)], one[lies(him, 4, o, WAYS, own)]);
                        assert_eq!(x.to_bits(), y.to_bits(), "{him} {own}: file {place} against our way {o}");
                        unlike += (x != one[lies(him, 0, o, WAYS, own)]) as usize;
                    }
                }
            }
        }
        assert!(unlike > 100, "the files play as ours does: {unlike}");
    }
}

#[test]
fn a_move_finds_the_one_that_says_the_same() {
    use Move::*;
    let ours = [Fold, Pass, Raise(0.5), Raise(1.0), AllIn(4.0)];
    let to = |m: Move| m.among(&ours);
    assert_eq!([to(Fold), to(Pass), to(Raise(0.5)), to(Raise(0.66)), to(Raise(0.8)), to(Raise(3.0)), to(AllIn(1.0))], [0, 1, 2, 2, 3, 4, 4]);
    // Nobody can fold where there is nothing to call, nor raise where we don't.
    assert_eq!([Fold.among(&[Pass, AllIn(2.0)]), Raise(0.5).among(&[Fold, Pass]), AllIn(3.0).among(&[Fold, Pass, Raise(1.0)])], [0, 1, 2]);
}

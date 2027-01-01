//! Our own play before the flop from a book (`book=` in an `over:` name, [`search::over::Mine`]): our chair plays it and its own hands are read by it. The others haven't got it, so
//! they go on being read by the file, and after the flop nobody plays otherwise.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{Book, ReadRules, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver as _};
use lbr::{combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Config, State};
use search::cards::eval_card;
use search::over::{Mine, Named, Over};
use search::six::Limit;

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

/// A table file of four at 20 big blinds, trained briefly.
fn file() -> Arc<File> {
    use Size::*;
    let after = || vec![vec![Pot(0.5), AllIn], vec![AllIn]];
    let menus = TableMenus::from_menus(&Menus { streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], after(), after(), after()], limp: true });
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus, Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
    Arc::new(TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap())
}

/// The file with a book for every place before the flop: with the better half of the starting hands each move alike, with the others the first one (the fold, or the check).
fn booked(file: &File, name: &str) -> Arc<File> {
    let tree = file.game().tree();
    let places = (0..tree.len() as u32).filter(|&n| tree.node(n).street == Street::Preflop);
    let rows = places.map(|n| {
        let k = tree.node(n).num_actions();
        (n, (0..169 * k).map(|i| if (i / k) % 2 == 0 { 1.0 / k as f64 } else { f64::from(u8::from(i % k == 0)) }).collect::<Vec<_>>())
    });
    let path = std::env::temp_dir().join(format!("own-book-{name}-{}.book", std::process::id()));
    Book::new(tree, rows).save(&path).unwrap();
    let twin = file.read_otherwise(ReadRules::parse(&format!("book:{}", path.display())).unwrap());
    std::fs::remove_file(path).unwrap();
    Arc::new(twin)
}

const THINKS: &str = "streets=flop+turn+river&live=4/2/s8&live-turn=4/2/s8&iters=12/12/12&stop=0.001&blind=0.2&known=0.01";

fn searcher(file: &Arc<File>) -> Over<File> {
    let named = Named::parse(&format!("{THINKS}@x")).unwrap();
    let over = Over::new(Arc::clone(file), Arc::new(file.game().menus().clone()), named.settings, Limit::default(), true).unwrap();
    over.guessing(named.guess).unwrap().staying(named.near).read_by(file.clone()).looking_on(file.clone())
}

fn ask(bot: &dyn Strategy, public: &PublicState<'_>, hand: [Card; 2]) -> Vec<(Action, f64)> {
    let mut p = ActionProbs::new();
    bot.action_probs(public, hand, &mut p);
    p.as_slice().to_vec()
}

#[test]
fn our_chair_alone_plays_the_book() {
    let file = file();
    let twin = booked(&file, "plays");
    let (plain, all) = (searcher(&file), searcher(&twin));
    let with = searcher(&file).by_a_book(Mine { play: twin.clone(), read: twin.clone() });
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let (mut rng, mut otherwise, mut flops, mut later) = (Rng::new(7), 0, 0, 0);
    for deal in 0..30 {
        let mut state = State::from_seed(&config, 70 + deal);
        while let Some(me) = state.current_player() {
            let (public, hand) = (PublicState::new(&state), state.hole_cards(me));
            let street = state.street();
            let move_ = if street == Street::Preflop {
                // Before the flop it plays as the twin does, for one hand and for all of them, and the file plays otherwise.
                let (is, was) = (ask(&with, &public, hand), ask(&*file, &public, hand));
                assert_eq!(is, ask(&*twin, &public, hand));
                otherwise += usize::from(is != was);
                let mut each = [vec![0.0; hands.len()], vec![0.0; hands.len()]];
                with.action_prob_for_range(&public, was[0].0, &hands, &mut each[0]);
                twin.action_prob_for_range(&public, was[0].0, &hands, &mut each[1]);
                assert_eq!(each[0], each[1]);
                // Two go on, by a raise and a call or by two calls.
                let legal = state.legal_actions();
                match state.history().len() {
                    0 | 1 => Action::Fold,
                    2 if deal % 2 == 0 => Action::RaiseTo(300),
                    _ if legal.check => Action::Check,
                    _ => Action::Call,
                }
            } else {
                let guess = [&plain, &with, &all].map(|x| x.guess_at(&public, street, me));
                for seat in (0..PLAYERS).filter(|&s| s != me) {
                    assert_eq!(guess[1].seat(seat), guess[0].seat(seat), "the others are read by the file");
                }
                // On the flop nobody's own solves count yet, so our hands are those of somebody who plays nothing but the book.
                if street == Street::Flop {
                    assert_eq!(guess[1].seat(me), guess[2].seat(me), "we are read by the book");
                    flops += usize::from(guess[1].seat(me) != guess[0].seat(me));
                }
                assert_eq!(ask(&*twin, &public, hand), ask(&*file, &public, hand));
                later += 1;
                let p = ask(&with, &public, hand);
                let mut u = rng.next_f64();
                p.iter().find(|x| { u -= x.1; u < 0.0 }).unwrap_or(&p[0]).0
            };
            state.apply(move_).unwrap();
        }
    }
    assert!(otherwise > 20 && flops > 20 && later > 60, "{otherwise} {flops} {later}");
}

#[test]
fn the_word_and_what_it_goes_with() {
    let named = Named::parse("streets=river&book=a/b.book@x").unwrap();
    assert_eq!(named.book.as_deref(), Some("a/b.book"));
    assert_eq!(Named::parse("streets=river@x").unwrap().book, None);
    assert!(Named::parse("streets=river&adviser=F?tables=C&adviser-before=raised&book=a@x").err().unwrap().contains("one of them"));
    assert!(searcher(&file()).other(&named).err().unwrap().contains("book="));
}

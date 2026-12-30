//! An empty chair and a book for each depth, together (`search::chairs`, `search::depth`): a hand of five players with 50 big blinds is laid out for six and goes to
//! the book for 50, whether it is first laid out and then given to its book or the other way round (`docs/research/runs/empty_chair/README.md`).

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, TableGame};
use blueprint::{table_menus, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chairs, Chips, Config, Rng, State, Street};
use search::chairs::Filled;
use search::depth::Depths;

const MENU: &str = "spec:pre_hu=2.5x,a/3x,a/a pre_mw=2.5x,a/3x,a/a open_sb=2.5x,a limp=none flop_hu=1 flop_mw=~ turn_hu=1 turn_mw=~ river_hu=1,a river_mw=~";
/// The table that every book was made for.
const SIX: usize = 6;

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
        let cards: Vec<eval::Card> = hole.iter().chain(board).map(|&c| eval::Card::from_index(c).unwrap()).collect();
        eval::eval(&cards).category() as u64
    }
}

/// A book for six players with so many big blinds each, trained for a moment.
fn book(blinds: u32) -> Arc<TableBlueprint<Category>> {
    let game = || TableGame::new(SIX, blinds, &table_menus(MENU).unwrap(), Category, 1 << 24).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
    Arc::new(TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap())
}

fn chances(s: &(impl Strategy + ?Sized), state: &State, hand: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hand, &mut out);
    out.as_slice().to_vec()
}

#[test]
fn five_players_with_50_blinds_get_a_sixth_chair_and_the_book_for_50() {
    let books = [(50, book(50)), (100, book(100))];
    type Any = Arc<dyn Strategy + Send + Sync>;
    let filled = |s: Any| Filled::new("a book", s, SIX);
    // First a sixth chair, then the book that the hand of six belongs to.
    let chair_first = filled(Arc::new(Depths::new(books.iter().map(|(blinds, b)| (*blinds, b.clone() as Any)).collect())));
    // First the book for the hand as it is, then a sixth chair before that book.
    let book_first = Depths::new(books.iter().map(|(blinds, b)| (*blinds, Arc::new(filled(b.clone())) as Any)).collect());

    let mut rng = Rng::new(1_320_919);
    for players in 3..=SIX {
        // Everybody with 50, everybody with 100, and each with one of the two.
        for kind in 0..3 {
            let (mut asked, mut other, mut by_book) = (0, 0, [0; 2]);
            for hand in 0..80 {
                let stacks: Vec<Chips> = (0..players).map(|_| [5_000, 10_000][if kind < 2 { kind } else { (rng.next_u64() % 2) as usize }]).collect();
                let config = Config::new(&stacks, 50, 100, 0, hand % players).unwrap();
                let mut s = State::from_seed(&config, rng.next_u64());
                while let Some(us) = s.current_player() {
                    let cards = s.hole_cards(us);
                    let ours = chances(&chair_first, &s, cards);
                    assert_eq!(ours, chances(&book_first, &s, cards), "{players} players, {stacks:?}");
                    let laid = Chairs::new(&config, SIX).map_or_else(|| s.clone(), |at| at.laid(&s));
                    assert_eq!(laid.num_players(), SIX);
                    // What the player to act can win or lose, counted here by hand among those who really sit there.
                    let most = (0..players).filter(|&p| p != us && !s.is_folded(p)).map(|p| stacks[p]).max().unwrap();
                    let right = (stacks[us].min(most) == 10_000) as usize;
                    assert_eq!(ours, chances(&*books[right].1, &laid, cards), "{players} players, {stacks:?}");
                    if kind < 2 {
                        assert_eq!(right, kind);
                        assert!(books[right].1.decision_point(&PublicState::new(&laid)).is_some(), "the book knows this hand");
                    }
                    other += (ours != chances(&*books[1 - right].1, &laid, cards)) as usize;
                    (asked, by_book[right]) = (asked + 1, by_book[right] + 1);
                    let mut probs = ActionProbs::new();
                    ours.iter().for_each(|x| probs.push(x.0, x.1));
                    s.apply(probs.sample((rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64).unwrap()).unwrap();
                }
            }
            println!("{players} players, {}: {asked} decisions, {by_book:?} by the books for 50 and 100, at {other} the other book says something else", ["50 each", "100 each", "50 or 100"][kind]);
            assert!(other * 2 > asked, "the two books differ");
            assert!(kind < 2 || by_book.iter().all(|&n| n > 40), "both books are asked");
        }
    }
}

/// With two players no chair is filled, in either order: they are another game, and the hand goes to its book as it is.
#[test]
fn two_players_are_left_alone() {
    /// Says how many sit there, by calling with that share.
    struct Counts;
    impl Strategy for Counts {
        fn action_probs(&self, public: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
            out.push(Action::Fold, 1.0 - public.num_players() as f64 / 10.0);
            out.push(Action::Call, public.num_players() as f64 / 10.0);
        }
    }
    let books = || Depths::new(vec![(50, Arc::new(Counts) as Arc<dyn Strategy + Send + Sync>), (100, Arc::new(Counts))]);
    let chair_first = Filled::new("the books", Arc::new(books()), SIX);
    let book_first = Depths::new(vec![(50, Arc::new(Filled::new("a book", Arc::new(books()), SIX)) as Arc<dyn Strategy + Send + Sync>)]);
    for (players, seen) in [(2, 0.2), (3, 0.6), (5, 0.6), (6, 0.6)] {
        let s = State::from_seed(&Config::new(&vec![5_000; players], 50, 100, 0, 0).unwrap(), 1_320_919);
        let hand = s.hole_cards(s.current_player().unwrap());
        for who in [&chair_first as &dyn Strategy, &book_first] {
            assert_eq!(chances(who, &s, hand)[1], (Action::Call, seen), "{players} players");
        }
    }
}

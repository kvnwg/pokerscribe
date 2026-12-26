//! River search with the other player's hands from the council's models (`search::council_river`), on a small strategy.

use std::sync::Arc;

use abstract_game::TableMenus;
use council::agent::{Adviser, Council, Fixed, Known, Options};
use council::cards::{mask, Starts};
use council::dice::Dice;
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, EvalRanker, State, Street};
use search::council_river::{told, Chair, Mix, Reading, Way};
use search::over::Over;
use search::quality::rest::{Asked, Hands, Moves};
use search::solve::Settings;

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

type Shared = Arc<dyn Strategy + Send + Sync>;

const IDS: [u32; 6] = [0, 1, 2, 3, 4, 5];

/// A council on the small strategy; with `pays` it has a price that nobody has paid.
fn council(pays: Option<f64>) -> Arc<Council> {
    let fixed = Fixed { home: false, ..Fixed::salted(1) };
    let file: Arc<dyn File> = Arc::new(toy::Toy);
    Arc::new(Council::new(file, Options { fixed: Some(fixed), pays, ..Options::default() }))
}

fn over(file: &Shared) -> Over<dyn Strategy + Send + Sync> {
    let settings = Settings { river_iterations: 60, blind: 0.2, ..Settings::default() };
    Over::new(Arc::clone(file), Arc::new(TableMenus::by_name("six-lean").expect("a menu")), settings, Default::default(), false).expect("settings")
}

/// Who stays in with most of what the small strategy folds.
const LOOSE: [usize; 2] = [1, 2];

/// Plays hands with the small strategy in every seat but the [`LOOSE`] ones, a council behind seat 0's chair. `see` gets every river of two at
/// its first decision, if that is seat 0's, with the council's adviser.
fn session(council: &Arc<Council>, hands: u64, mut see: impl FnMut(&State, usize, &mut Adviser, u64)) {
    let mut adviser = Adviser::new(Arc::clone(council));
    adviser.begin_session(0);
    for n in 0..hands {
        let table = Config::new(&[10_000; 6], 50, 100, 0, n as usize % 6).expect("a table");
        let mut s = State::from_seed(&table, 77_000 + n);
        let mut dice = Dice::new(n);
        adviser.begin_hand(&arena::View::new(&s, 0, n).with_ids(&IDS));
        while let Some(p) = s.current_player() {
            let others: Vec<usize> = (1..6).filter(|&q| !s.is_folded(q)).collect();
            if p == 0 {
                if s.street() == Street::River && others.len() == 1 {
                    see(&s, others[0], &mut adviser, n);
                }
                adviser.chances(&arena::View::new(&s, 0, n).with_ids(&IDS));
            }
            let mut probs = ActionProbs::new();
            toy::Toy.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
            let action = probs.sample(dice.unit()).expect("a move");
            let stays = LOOSE.contains(&p) && action == Action::Fold && dice.unit() < 0.7;
            s.apply(if stays { Action::Call } else { action }).expect("a legal move");
        }
        let net = s.payouts(&EvalRanker).expect("it is over")[0];
        adviser.end_hand(&arena::View::finished(&s, 0, n, net).with_ids(&IDS));
    }
}

fn known<'a>(adviser: &'a Adviser, s: &State) -> Known<'a> {
    std::array::from_fn(|k| adviser.notes().get(&IDS[(k + s.button()) % 6]))
}

fn chance(moves: &[(Action, Vec<f64>)], action: Action, hand: usize) -> f64 {
    moves.iter().find(|m| m.0 == action).map_or(0.0, |m| m.1[hand])
}

/// What two ways do with every hand, move by move.
fn same(a: &[(Action, Vec<f64>)], b: &[(Action, Vec<f64>)], hands: usize) -> bool {
    a.iter().chain(b).all(|m| (0..hands).all(|h| (chance(a, m.0, h) - chance(b, m.0, h)).abs() < 1e-9))
}

/// The council in the chair says the same as the one that sits at a table, for the hand it holds there. Where it is open its own moves stand and search has
/// the rest.
#[test]
fn the_councils_moves_stand_and_search_has_the_rest() {
    let council = council(None);
    let file: Shared = Arc::new(toy::Toy);
    let over = over(&file);
    let (mut open, mut moved, mut searched, mut rivers) = (0, 0, 0, 0);
    session(&council, 220, |s, other, adviser, n| {
        // The first hands only fill the notes.
        if n < 120 || rivers == 12 {
            return;
        }
        rivers += 1;
        let hands = Hands::on(s.board());
        let public = PublicState::new(s);
        let all = vec![1.0; hands.list.len()];
        let at_the_table = adviser.chances(&arena::View::new(s, 0, n).with_ids(&IDS));
        let chair = Chair::new(&council, known(adviser, s), &*file);
        let answer = chair.answer(&public, &hands.list, &all);
        let held = hands.list.iter().position(|h| mask(h) == mask(&s.hole_cards(0))).expect("its hand");
        for (action, p) in &at_the_table {
            assert!((chance(&answer.moves, *action, held) - p).abs() < 1e-9, "{action:?}");
        }
        let mix = Mix::parse("equal").expect("a mix").weights(&chair.reads(s, 0, other), &hands.list);
        let by_models = told(&over, 6, &hands.list, [(0, &all), (other, &mix)]);
        let (guess, plain) = (over.beside(None), Asked(&*file));
        let ask = |way: &dyn Moves| way.moves(&public, &hands.list, &all);
        let (council_alone, both) = (ask(&Way { chair: &chair, council: true, open: &plain, shut: &plain }), ask(&Way { chair: &chair, council: true, open: &by_models, shut: &guess }));
        assert!(same(&council_alone, &answer.moves, hands.list.len()));
        if !answer.open {
            assert!(same(&both, &ask(&guess), hands.list.len()));
            return;
        }
        open += 1;
        let search = ask(&by_models);
        for (action, _) in both.iter().chain(&search).chain(&answer.moves) {
            for h in 0..hands.list.len() {
                let right = if answer.quiet[h] { chance(&search, *action, h) } else { chance(&answer.moves, *action, h) };
                assert!((chance(&both, *action, h) - right).abs() < 1e-9);
            }
        }
        moved += answer.quiet.iter().filter(|q| !**q).count();
        searched += !same(&search, &ask(&guess), hands.list.len()) as usize;
        let without = ask(&Way { chair: &chair, council: false, open: &by_models, shut: &guess });
        assert!(same(&without, &search, hands.list.len()));
    });
    println!("{rivers} rivers, open at {open}, {moved} hands with another move than the file's, search with other hands plays otherwise at {searched}");
    assert!(open > 4 && moved > 100 && searched > 4, "too little to say anything: {open}, {moved}, {searched}");
}

/// With a price that nobody has paid, the council stays shut, and every way is today's search.
#[test]
fn shut_it_is_todays_search() {
    let council = council(Some(1e6));
    let file: Shared = Arc::new(toy::Toy);
    let over = over(&file);
    let mut rivers = 0;
    session(&council, 60, |s, other, adviser, _| {
        if rivers == 4 {
            return;
        }
        rivers += 1;
        let hands = Hands::on(s.board());
        let (public, all) = (PublicState::new(s), vec![1.0; hands.list.len()]);
        let chair = Chair::new(&council, known(adviser, s), &*file);
        let mix = Mix::parse("equal").expect("a mix").weights(&chair.reads(s, 0, other), &hands.list);
        let (by_models, guess) = (told(&over, 6, &hands.list, [(0, &all), (other, &mix)]), over.beside(None));
        for council in [true, false] {
            let way = Way { chair: &chair, council, open: &by_models, shut: &guess };
            assert!(same(&way.moves(&public, &hands.list, &all), &guess.moves(&public, &hands.list, &all), hands.list.len()));
        }
        assert_eq!(chair.asked(), [1, 0]);
    });
    assert!(rivers > 2, "too little to say anything");
}

/// How the kinds' hands are put together, on figures made by hand.
#[test]
fn how_the_kinds_are_put_together() {
    let hands = [[0, 1], [2, 3], [4, 5], [6, 7]];
    let starts = Starts::get();
    let of = |w: [f64; 4]| {
        // A hand that isn't among those left has a weight too: it mustn't count.
        let mut all = vec![0.0; 1326];
        all[starts.at([50, 51])] = 9.0;
        hands.iter().zip(w).for_each(|(h, w)| all[starts.at(*h)] = w);
        all
    };
    let reading = Reading { likely: vec![0.1, 0.3], hands: vec![of([1.0, 1.0, 0.0, 0.0]), of([0.0, 0.0, 0.2, 0.6])], odds: vec![2f64.ln(), 0.0] };
    let near = |word: &str, right: [f64; 4]| {
        let w = Mix::parse(word).expect("a mix").weights(&reading, &hands);
        assert!(w.iter().zip(right).all(|(a, b)| (a - b).abs() < 1e-12), "{word}: {w:?}");
    };
    near("equal", [0.25, 0.25, 0.125, 0.375]);
    // The first kind counts 2 x 0.1, the second 1 x 0.3.
    near("posterior", [0.2, 0.2, 0.15, 0.45]);
    near("equal+0.2", [0.25, 0.25, 0.15, 0.35]);
    let nobody = Reading { likely: vec![0.0; 2], hands: vec![of([0.0; 4]), of([0.0; 4])], odds: vec![0.0; 2] };
    assert_eq!(Mix::parse("equal").expect("a mix").weights(&nobody, &hands), vec![0.25; 4]);
    for bad in ["", "even", "equal+", "equal+1", "equal+-0.1", "posterior+x"] {
        assert!(Mix::parse(bad).is_err(), "{bad}");
    }
}

/// Against players who stay in with most of what the file folds, the models' hands are nearer to the truth than the file's.
#[test]
fn the_models_are_nearer_to_a_loose_player() {
    let council = council(None);
    let file: Shared = Arc::new(toy::Toy);
    let (mut nearer, mut rivers) = (0, 0);
    session(&council, 400, |s, other, adviser, n| {
        if n < 60 || rivers == 12 || !LOOSE.contains(&other) {
            return;
        }
        rivers += 1;
        let hands = Hands::on(s.board());
        // These players' real chances: the small strategy, which stays in with 0.7 of what it folds.
        let (mut at, mut truth, mut by_file) = (State::new(&Config::new(&[10_000; 6], 50, 100, 0, s.button()).expect("a table"), *s.deal()).expect("the cards"), vec![1.0; hands.list.len()], vec![1.0; hands.list.len()]);
        for m in s.history() {
            if m.seat as usize == other {
                for (h, &hand) in hands.list.iter().enumerate() {
                    let mut probs = ActionProbs::new();
                    toy::Toy.chances(&PublicState::new(&at), hand, &mut probs);
                    let of = |a: Action| probs.prob(a);
                    by_file[h] *= of(m.action);
                    truth[h] *= if m.action == Action::Call { of(Action::Call) + 0.7 * of(Action::Fold) } else { of(m.action) };
                }
            }
            at.apply(m.action).expect("a legal move");
        }
        let chair = Chair::new(&council, known(adviser, s), &*file);
        let mix = Mix::parse("equal").expect("a mix").weights(&chair.reads(s, 0, other), &hands.list);
        let far = |w: &[f64]| {
            let (x, y): (f64, f64) = (w.iter().sum(), truth.iter().sum());
            if x <= 0.0 { 1.0 } else { 0.5 * w.iter().zip(&truth).map(|(a, b)| (a / x - b / y).abs()).sum::<f64>() }
        };
        nearer += (far(&mix) < far(&by_file)) as usize;
    });
    println!("nearer than the file at {nearer} of {rivers} rivers");
    assert!(rivers > 6 && 2 * nearer > rivers, "{nearer} of {rivers}");
}

//! River search with the other player's hands from the council's models (`search::council_river`), on a small strategy.

use std::sync::Arc;

use abstract_game::TableMenus;
use council::agent::{Adviser, Council, Fixed, Known, Options};
use council::cards::{mask, Starts};
use council::dice::Dice;
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, EvalRanker, State, Street};
use search::both::{Both, Read, Seated};
use search::council_river::{told, Chair, Mix, Reading, Telling, Way, Word};
use search::over::{Helper, Over};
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

/// The bot with the word `hands=` (`search::both`) plays a river as the way that was measured on rivers does, wherever the council is open, and as the bot
/// without the word where it is shut.
#[test]
fn the_word_is_the_way_that_was_measured() {
    // Nobody ever pays the second council, so it is shut.
    let [(open, _, later, others), (none, shut, _, same)] = [None, Some(1e6)].map(|pays| the_word_beside_the_way(council(pays), 6));
    assert!(open >= 4 && later >= 2 && others > 50, "too little to say anything: {open} {later} {others}");
    assert!((none, same) == (0, 0) && shut >= 6, "{none} {shut} {same}");
}

/// At how many rivers of a session `council` was open and at how many shut, how many of them were our second decision, and how many hands play otherwise with
/// the word than without. At each of them the word is held against the way.
fn the_word_beside_the_way(council: Arc<Council>, rivers: usize) -> (usize, usize, usize, usize) {
    let file: Shared = Arc::new(toy::Toy);
    let over = Arc::new(over(&file));
    let mix = Mix::parse("posterior").expect("a mix");
    let told_ = Arc::new(Both::telling(Arc::clone(&council), Arc::clone(&over), mix).expect("a fixed council"));
    let plain = Arc::new(Both::new(Arc::clone(&council), Arc::clone(&over) as Shared).expect("a fixed council"));
    let (mut open, mut shut, mut other_moves, mut later) = (0, 0, 0, 0);
    session(&council, 260, |s, other, adviser, n| {
        if n < 100 || open + shut >= rivers && later >= 2 {
            return;
        }
        let hands = Hands::on(s.board());
        let public = PublicState::new(s);
        let view = arena::View::new(s, 0, n).with_ids(&IDS);
        let (read, without) = (Read::knowing(Arc::clone(&told_), Some(adviser.frozen(&view))), Read::knowing(Arc::clone(&plain), Some(adviser.frozen(&view))));
        let ask = |strategy: &Read, hand| {
            let mut probs = ActionProbs::new();
            strategy.action_probs(&public, hand, &mut probs);
            probs
        };
        let chair = Chair::new(&council, known(adviser, s), &*file);
        // What was done on the river itself is for the search to read, from the hands with which both came there.
        let start = at_the_river(s);
        // A search leaves out our own hands that are less than a thousandth as likely as the likeliest. Whoever is given the hands leaves out none.
        let mut mine = said(&start, 0, &hands, &file);
        let least = Settings::default().prune * mine.iter().copied().fold(0.0, f64::max);
        mine.iter_mut().filter(|w| **w < least).for_each(|w| *w = 0.0);
        let weights = mix.weights(&chair.reads(&start, 0, other), &hands.list);
        let (by_models, guess) = (told(&over, 6, &hands.list, [(0, &mine), (other, &weights)]), over.beside(None));
        let way = Way { chair: &chair, council: true, open: &by_models, shut: &guess }.moves(&public, &hands.list, &mine);
        let is_open = chair.answer(&public, &hands.list, &mine).open;
        let word = Word::new(Arc::clone(&council), adviser.frozen(&view), mix);
        assert_eq!(word.knows(&public), is_open);
        // Did it open on the way, the bot knows that its first move here came from the other search. The way that was measured takes it for one of this search.
        let (mut at, mut changed) = (start.clone(), false);
        for m in &s.history()[start.history().len()..] {
            changed |= m.seat == 0 && word.knows(&PublicState::new(&at)) != is_open;
            at.apply(m.action).expect("a legal move");
        }
        if changed {
            return;
        }
        for (h, &hand) in hands.list.iter().enumerate().step_by(9).filter(|x| mine[x.0] > 0.0) {
            let (now, was) = (ask(&read, hand), ask(&without, hand));
            for (action, _) in way.iter() {
                assert!((now.prob(*action) - chance(&way, *action, h)).abs() < 1e-9, "{action:?} {hand:?}: {} {}", now.prob(*action), chance(&way, *action, h));
            }
            if !is_open {
                assert_eq!(now.as_slice(), was.as_slice());
            }
            other_moves += now.as_slice().iter().any(|x| (x.1 - was.prob(x.0)).abs() > 0.01) as usize;
        }
        *(if is_open { &mut open } else { &mut shut }) += 1;
        later += s.history().iter().any(|m| m.street == Street::River && m.seat == 0) as usize;
    });
    println!("open at {open}, shut at {shut}, {later} of them our second decision, {other_moves} hands play otherwise with the word");
    (open, shut, later, other_moves)
}

/// `s` when its river had just been dealt.
fn at_the_river(s: &State) -> State {
    let mut at = State::new(&Config::new(&[10_000; 6], 50, 100, 0, s.button()).expect("a table"), *s.deal()).expect("the cards");
    s.history().iter().take_while(|m| m.street != Street::River).for_each(|m| at.apply(m.action).expect("a legal move"));
    at
}

/// The chances of each hand to make all the moves of `seat` up to `start`, by the file.
fn said(start: &State, seat: usize, hands: &Hands, file: &Shared) -> Vec<f64> {
    let mut at = State::new(&Config::new(&[10_000; 6], 50, 100, 0, start.button()).expect("a table"), *start.deal()).expect("the cards");
    let mut out = vec![1.0; hands.list.len()];
    for m in start.history() {
        if m.seat as usize == seat {
            let mut p = vec![0.0; out.len()];
            file.action_prob_for_range(&PublicState::new(&at), m.action, &hands.list, &mut p);
            out.iter_mut().zip(p).for_each(|(o, p)| *o *= p);
        }
        at.apply(m.action).expect("a legal move");
    }
    out
}

/// Sessions at which the council says much, with the turn and the river searched: in its chair the bot with the word says what it says when it is laid open
/// ([`Seated::laid_open`]), and with a council that nobody paid it is the bot without the word, to the last digit, at every decision. So is the bot that hears
/// the word on the last card only (`@river`), before the last card.
#[test]
fn in_its_chair_it_plays_what_it_says() {
    let file: Shared = Arc::new(toy::Toy);
    let settings = Settings { turn_iterations: 20, river_iterations: 30, blind: 0.2, ..Settings::default() };
    let over: Arc<Over<dyn Strategy + Send + Sync>> =
        Arc::new(Over::new(Arc::clone(&file), Arc::new(TableMenus::by_name("six-lean").expect("a menu")), settings, Default::default(), true).expect("settings"));
    for (pays, how, opens) in [(None, "posterior", true), (Some(1e6), "posterior", false), (None, "posterior@river", true)] {
        let how = Telling::parse(how).expect("how");
        let council = council(pays);
        let mut with = Seated::new(Arc::new(Both::telling(Arc::clone(&council), Arc::clone(&over), how).expect("a fixed council")));
        let mut without = Seated::new(Arc::new(Both::new(Arc::clone(&council), Arc::clone(&over) as Shared).expect("a fixed council")));
        [&mut with, &mut without].into_iter().for_each(|x| x.begin_session(0));
        let (mut late, mut apart, mut looked) = (0, 0, 0);
        for n in 0..if opens { 130 } else { 40 } {
            let table = Config::new(&[10_000; 6], 50, 100, 0, n as usize % 6).expect("a table");
            let mut s = State::from_seed(&table, 77_000 + n);
            let mut dice = Dice::new(n);
            [&mut with, &mut without].into_iter().for_each(|x| x.begin_hand(&arena::View::new(&s, 0, n).with_ids(&IDS)));
            let open = with.laid_open(&arena::View::new(&s, 0, n).with_ids(&IDS));
            while let Some(p) = s.current_player() {
                let two = (1..6).filter(|&q| !s.is_folded(q)).count() == 1;
                if p == 0 && (n >= 70 || !opens) {
                    let view = arena::View::new(&s, 0, n).with_ids(&IDS);
                    let (a, b) = (with.chances(&view).0, without.chances(&view).0);
                    let mut read = ActionProbs::new();
                    open.action_probs(&PublicState::new(&s), s.hole_cards(0), &mut read);
                    assert!(search::both::same(&a, read.as_slice()), "{a:?} {read:?}");
                    if !opens || how.river_only && s.street() != Street::River {
                        assert_eq!(a, b);
                    }
                    if two && matches!(s.street(), Street::Turn | Street::River) {
                        late += 1;
                        apart += !search::both::same(&a, &b) as usize;
                    }
                    looked += 1;
                } else if p == 0 {
                    // So that the notes and accounts are the same; nothing is searched.
                    let view = arena::View::new(&s, 0, n).with_ids(&IDS);
                    with.without_thinking(&view);
                    without.without_thinking(&view);
                }
                let mut probs = ActionProbs::new();
                toy::Toy.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
                let action = probs.sample(dice.unit()).expect("a move");
                let stays = LOOSE.contains(&p) && action == Action::Fold && dice.unit() < 0.7;
                s.apply(if stays { Action::Call } else { action }).expect("a legal move");
            }
            let net = s.payouts(&EvalRanker).expect("it is over")[0];
            [&mut with, &mut without].into_iter().for_each(|x| x.end_hand(&arena::View::finished(&s, 0, n, net).with_ids(&IDS)));
        }
        println!("{how:?}: {looked} decisions, {late} on the turn or river against one, {apart} of them otherwise with the word");
        assert!(looked > 30 && late > 3 && (apart > 0) == opens, "{looked} {late} {apart}");
    }
}

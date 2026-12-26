//! A file with a patch under the searcher (`over:...@patched:FILE|PATCH`) and under the council (`council:FILE?patch=PATCH&...`): each reads and
//! plays the patched answers, and where the patch says what the file says, nothing changes.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, TableGame};
use blueprint::{table_menus, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use council::agent::Named;
use council::strategy::Readable;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::cards::{combo_cards, NUM_COMBOS};
use search::over::Over;
use search::patch::{Answers, Line, Patch, Patched, Reader};
use search::real::rebuild_actions;
use search::six::Limit;
use search::table::ActionModel;

const OURS: &str = "spec:pre_hu=2.5x,a/3x,a/a pre_mw=2.5x,a/3x,a/a open_sb=2.5x,a limp=none flop_hu=1 flop_mw=~ turn_hu=1 turn_mw=~ river_hu=1,a river_mw=~";
const FOREIGN: &str = "spec:pre_hu=2x,a/4.3x,a/a pre_mw=2x,a/4.3x,a/a open_sb=2x,a limp=none flop_hu=1 flop_mw=~ turn_hu=1 turn_mw=~ river_hu=1,a river_mw=~";
/// The button opens, the big blind raises it to 4.3 times: a size that the file doesn't have.
const RERAISED: [u16; 6] = [0, 0, 0, 250, 0, 1075];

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

type File = TableBlueprint<Category>;

/// Six at the table, 100 big blinds each, trained for a moment.
fn file() -> Arc<File> {
    let game = || TableGame::new(6, 100, &table_menus(OURS).unwrap(), Category, 1 << 24).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

/// The state after these moves, as a patch writes them (0 a fold, 1 a check or call, else what a raise is to).
fn after(line: &[u16], board: &[Card]) -> State {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let mut actions: Vec<Action> = vec![];
    for &w in line {
        let passive = if rebuild_actions(&config, &actions, board).legal_actions().check { Action::Check } else { Action::Call };
        actions.push(match w { 0 => Action::Fold, 1 => passive, to => Action::RaiseTo(to as u32) });
    }
    rebuild_actions(&config, &actions, board)
}

fn chances(s: &(impl Strategy + ?Sized), state: &State, hand: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hand, &mut out);
    out.as_slice().to_vec()
}

/// All hands without a card of the board.
fn hands(board: &[Card]) -> Vec<[Card; 2]> {
    (0..NUM_COMBOS).map(combo_cards).filter(|h| h.iter().all(|c| !board.contains(c))).collect()
}

/// A patch for the button's answer to the re-raise: each class of hands does what `says` gives of it for the file's own answer.
fn patch(file: &File, says: impl Fn(u32, Vec<f64>) -> Vec<f64>) -> Patch {
    let state = after(&RERAISED, &[]);
    let actions = [Action::Fold, Action::Call, Action::RaiseTo(10_000)];
    let mut rows = vec![0.0; 169 * 3];
    for hand in hands(&[]) {
        let of = chances(file, &state, hand);
        let own = actions.iter().map(|a| of.iter().filter(|x| x.0 == *a).map(|x| x.1).sum()).collect();
        let class = preflop_class(hand) as u32;
        says(class, own).iter().enumerate().for_each(|(i, &p)| rows[class as usize * 3 + i] = p as f32);
    }
    let lines: HashMap<Line, Answers> = HashMap::from([(RERAISED.to_vec(), Answers { actions: actions.to_vec(), chances: rows })]);
    Patch::new(OURS, FOREIGN, lines).unwrap()
}

/// Calls with every third class, folds the others.
fn thirds(class: u32, _: Vec<f64>) -> Vec<f64> {
    if class % 3 == 0 { vec![0.0, 1.0, 0.0] } else { vec![1.0, 0.0, 0.0] }
}

fn patched(file: &Arc<File>, patch: Patch) -> Arc<Patched> {
    Arc::new(Patched { file: Arc::clone(file) as Arc<dyn Strategy + Send + Sync>, patch })
}

const BOARD: [Card; 5] = [1, 14, 30, 47, 20];

#[test]
fn a_searcher_reads_moves_by_the_patch_where_it_answers() {
    let file = file();
    let patched = patched(&file, patch(&file, thirds).cut());
    let reader = Reader { patched: Arc::clone(&patched), file: file.clone() };
    let probs = |model: &dyn ActionModel, line: &[u16], action, hands: &[[Card; 2]]| {
        let mut out = vec![0.0; hands.len()];
        model.probs(&PublicState::new(&after(line, &[])), action, hands, &mut out);
        out
    };
    let all = hands(&[]);
    // The button's answer to the re-raise is the patch's.
    let calls = probs(&reader, &RERAISED, Action::Call, &all);
    assert!(all.iter().zip(&calls).all(|(&h, &p)| p == f64::from(preflop_class(h) % 3 == 0)));
    assert_ne!(calls, probs(&*file, &RERAISED, Action::Call, &all));
    // The re-raise itself, and what is done after an open of ours: as the file reads them.
    for (n, action) in [(5, Action::RaiseTo(1075)), (3, Action::RaiseTo(250)), (5, Action::Call), (0, Action::Fold)] {
        let (a, b) = (probs(&reader, &RERAISED[..n], action, &all), probs(&*file, &RERAISED[..n], action, &all));
        assert_eq!(a, b);
        assert!(a.iter().any(|&p| p > 0.0));
    }
}

/// The searcher as `search::agents` builds it on a file and on a patched one.
fn searcher(base: Arc<dyn Strategy + Send + Sync>, reader: Arc<dyn ActionModel + Send + Sync>) -> Over<dyn Strategy + Send + Sync> {
    let named = search::over::Named::parse("streets=river&iters=100/200&blind=0.2@x").unwrap();
    let menus = Arc::new(table_menus(OURS).unwrap());
    Over::new(base, menus, named.settings, Limit::default(), named.turn).unwrap().read_by(reader)
}

#[test]
fn a_searcher_on_a_patched_file_plays_the_river_against_the_patched_hands() {
    let file = file();
    let alone = searcher(file.clone(), file.clone());
    let on = |patch: Patch| {
        let patched = patched(&file, patch);
        searcher(patched.clone(), Arc::new(Reader { patched, file: file.clone() }))
    };
    let (same, other) = (on(patch(&file, |_, own| own)), on(patch(&file, thirds)));
    // The river of a pot in which the patch has answered, and of one in which nobody bet a size the file doesn't know.
    let river = |re: u16| [&[0, 0, 0, 250, 0, re, 1][..], &[1; 4]].concat();
    let furthest = |a: &Over<_>, b: &Over<_>, line: &[u16]| {
        let state = after(line, &BOARD);
        assert_eq!((state.street(), state.current_player()), (Street::River, Some(2)));
        let far = |h: [Card; 2]| {
            let (a, b) = (chances(a, &state, h), chances(b, &state, h));
            let of = |x: &[(Action, f64)], y: Action| x.iter().filter(|z| z.0 == y).map(|z| z.1).sum::<f64>();
            a.iter().chain(&b).map(|x| (of(&a, x.0) - of(&b, x.0)).abs()).fold(0.0, f64::max)
        };
        hands(&BOARD).into_iter().step_by(11).map(far).fold(0.0, f64::max)
    };
    // The big blind acts, so what matters is what it takes the button to hold.
    assert!(furthest(&alone, &same, &river(1075)) < 1e-3, "a patch that says what the file says changes nothing");
    assert!(furthest(&alone, &other, &river(1075)) > 0.1, "other hands of the button, another river");
    assert_eq!(furthest(&alone, &other, &river(750)), 0.0, "no foreign size, no patch");
    // The patched seat plays the patch, then the file.
    for hand in hands(&BOARD).into_iter().step_by(50) {
        let answer = chances(&other, &after(&RERAISED, &[]), hand);
        assert_eq!(answer, [(if preflop_class(hand) % 3 == 0 { Action::Call } else { Action::Fold }, 1.0)]);
        let flop = after(&[&RERAISED[..], &[1]].concat(), &BOARD[..3]);
        assert_eq!(chances(&other, &flop, hand), chances(&*file, &flop, hand));
    }
}

/// A council that asks nobody plays the file it stands on: with a patch, the patched one.
#[test]
fn a_council_stands_on_the_patched_file() {
    let file = file();
    let under = Patched::<dyn council::File> { file: file.clone(), patch: patch(&file, thirds) };
    let named = Named::parse("x?salt=3&home=seat&kinds=none").unwrap();
    let council = Readable::new(Arc::new(named.open_on(Arc::new(under)).unwrap()), None);
    let plain = Readable::new(Arc::new(named.open_on(file.clone()).unwrap()), None);
    let patched = patched(&file, patch(&file, thirds));
    let (mut patch_spoke, mut spots) = (0, 0);
    for n in 0..=RERAISED.len() {
        for line in [RERAISED[..n].to_vec(), [&RERAISED[..n.min(3)], &[200]].concat()] {
            let state = after(&line, &[]);
            for hand in hands(&[]).into_iter().step_by(29) {
                let (a, b) = (chances(&council, &state, hand), chances(&*patched, &state, hand));
                // A fixed council with `home=seat` says one move, the one it draws: it must be one that the patched file makes.
                assert!(a.iter().all(|x| b.iter().any(|y| y.0 == x.0 && y.1 > 0.0)), "{line:?}: {a:?} {b:?}");
                if b.len() == 1 {
                    assert_eq!(a, b);
                }
                patch_spoke += usize::from(line == RERAISED && a != chances(&plain, &state, hand));
                spots += 1;
            }
        }
    }
    assert!(patch_spoke > 5 && spots > 500, "{patch_spoke} of {spots}");
}

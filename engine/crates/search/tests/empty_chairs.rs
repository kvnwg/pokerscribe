//! Our agents at tables with empty chairs (`search::chairs`, `docs/research/runs/empty_chair/README.md`): a file for six answers with three to five players as
//! in the same hand at a table of six, and the searcher goes on counting the real cards.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, TableGame};
use blueprint::{table_menus, StrategyFile, TableBlueprint, TableSpec, Training};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chairs, Config, Rng, Sizes, State, Street};
use search::cards::{combo_cards, NUM_COMBOS};
use search::chairs::{chairs_of, Filled};
use search::depth::{Depths, Table};
use search::over::Over;
use search::six::Limit;

const MENU: &str = "spec:pre_hu=2.5x,a/3x,a/a pre_mw=2.5x,a/3x,a/a open_sb=2.5x,a limp=none flop_hu=1 flop_mw=~ turn_hu=1 turn_mw=~ river_hu=1,a river_mw=~";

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

/// So many at the table, 100 big blinds each, trained for a moment.
fn trained(players: usize) -> (Arc<TableBlueprint<Category>>, StrategyFile) {
    let game = || TableGame::new(players, 100, &table_menus(MENU).unwrap(), Category, 1 << 24).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
    let spec = TableSpec { players, stack_bb: 100, menu: MENU.into(), abstraction: "nowhere".into(), training: Training::default(), ante: 0, rake: Default::default(), limp: None, share: None };
    let file = StrategyFile::from_table_solver(&solver, Some(spec), None, 0.0).file;
    (Arc::new(TableBlueprint::new(game(), file.clone()).unwrap()), file)
}

fn chances(s: &(impl Strategy + ?Sized), state: &State, hand: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hand, &mut out);
    out.as_slice().to_vec()
}

fn table(players: usize, button: usize) -> Config {
    Config::new(&vec![10_000; players], 50, 100, 0, button).unwrap()
}

/// Hands that are played by the file itself, so that it always knows where it is.
#[test]
fn a_file_for_six_plays_with_fewer() {
    let (file, _) = trained(6);
    let filled = Filled::new("the file", file.clone(), 6);
    let mut rng = Rng::new(1_320_911);
    for players in 3..=6 {
        let (mut asked, mut lost, mut folds) = (0, 0, 0);
        for hand in 0..150 {
            let mut s = State::from_seed(&table(players, hand % players), rng.next_u64());
            while let Some(us) = s.current_player() {
                let cards = s.hole_cards(us);
                let ours = chances(&filled, &s, cards);
                match Chairs::new(&table(players, hand % players), 6) {
                    Some(at) => assert_eq!(ours, chances(&*file, &at.laid(&s), cards)),
                    None => assert_eq!((players, &ours), (6, &chances(&*file, &s, cards))),
                }
                let mut one = [0.0];
                filled.action_prob_for_range(&PublicState::new(&s), ours[0].0, &[cards], &mut one);
                assert_eq!(one[0], ours.iter().filter(|x| x.0 == ours[0].0).map(|x| x.1).sum::<f64>());
                // The file by itself checks or calls wherever it is lost.
                let alone = chances(&*file, &s, cards);
                lost += (alone.len() == 1 && alone[0].1 == 1.0 && matches!(alone[0].0, Action::Check | Action::Call)) as usize;
                asked += 1;
                let mut probs = ActionProbs::new();
                ours.iter().for_each(|x| probs.push(x.0, x.1));
                let action = probs.sample((rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64).unwrap();
                folds += (action == Action::Fold) as usize;
                s.apply(action).unwrap();
            }
        }
        println!("{players} players: {asked} decisions, {folds} folds, the file by itself only checks or calls at {lost}");
        assert!(folds * 4 > asked, "it folds bad hands");
        assert_eq!(lost == asked, players < 6);
    }
}

/// Books for five and for six on one shelf: five are shown to the first as they sit, three and four with a chair or two more, and six to the other.
#[test]
fn a_shelf_gets_as_many_chairs_as_its_book_has() {
    let books = [5, 6].map(|players| trained(players).0);
    let on = |i: usize| (Table { players: i + 5, blinds: 100 }, books[i].clone() as Arc<dyn Strategy + Send + Sync>);
    let shelf = Filled::new("the shelf", Arc::new(Depths::at_tables(vec![on(1), on(0)])), Sizes::new([6, 5]));
    let mut rng = Rng::new(1_320_778);
    for players in 3..=6 {
        let mut folds = 0;
        for hand in 0..60 {
            let config = table(players, hand % players);
            let mut s = State::from_seed(&config, rng.next_u64());
            while let Some(us) = s.current_player() {
                let (cards, book) = (s.hole_cards(us), &books[(players == 6) as usize]);
                let ours = chances(&shelf, &s, cards);
                let laid = Chairs::new(&config, players.max(5)).map_or_else(|| s.clone(), |at| at.laid(&s));
                assert_eq!(laid.num_players(), players.max(5));
                assert_eq!(ours, chances(&**book, &laid, cards));
                let mut probs = ActionProbs::new();
                ours.iter().for_each(|x| probs.push(x.0, x.1));
                let action = probs.sample((rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64).unwrap();
                folds += (action == Action::Fold) as usize;
                s.apply(action).unwrap();
            }
        }
        assert!(folds > 60, "{players} players: {folds} folds, so the book knows where it is");
    }
}

/// A file for 100 big blinds in hands with 50: it says itself where it doesn't know the hand any more, which is where it checks or calls with everything. At its
/// own table it never says so, though it may be lost there too. The council's guesses go by it (`stranger=`).
#[test]
fn a_file_says_where_it_is_lost() {
    use council::File;
    let (file, _) = trained(6);
    // Two at the table are another game from the first card on ([`nlhe::Chairs`]).
    assert!(file.is_lost(&PublicState::new(&State::from_seed(&table(2, 0), 1))));
    let mut rng = Rng::new(1_320_778);
    for stack in [5_000, 10_000] {
        let (mut lost, mut knows, mut unsaid) = (0, 0, 0);
        for hand in 0..400 {
            let mut s = State::from_seed(&Config::new(&[stack; 6], 50, 100, 0, hand % 6).unwrap(), rng.next_u64());
            while let Some(us) = s.current_player() {
                let public = PublicState::new(&s);
                let (is_lost, stands) = (file.is_lost(&public), file.decision_point(&public).is_some());
                assert!(!is_lost || stack != 10_000);
                assert_eq!(is_lost, !stands && stack != 10_000);
                (lost, knows, unsaid) = (lost + is_lost as usize, knows + stands as usize, unsaid + (!stands && !is_lost) as usize);
                let legal = s.legal_actions();
                if !stands {
                    let passive = if legal.check { Action::Check } else { Action::Call };
                    assert_eq!(chances(&*file, &s, s.hole_cards(us)), [(passive, 1.0)]);
                }
                // Anybody: calls, raises to any size, and folds now and then.
                let action = match (rng.next_u64() % 10, legal.raise) {
                    (0..=2, _) if legal.fold && !legal.check => Action::Fold,
                    (3..=6, Some(r)) => Action::RaiseTo(r.min_to + (rng.next_u64() % (r.max_to - r.min_to + 1) as u64) as u32),
                    _ => if legal.check { Action::Check } else { Action::Call },
                };
                s.apply(action).unwrap();
            }
        }
        println!("{} blinds: lost at {lost} decisions and says so, knows its way at {knows}, checks or calls without a word at {unsaid}", stack / 100);
        assert!(knows > 200 && (stack == 10_000 || lost > 100), "{knows} {lost}");
    }
}

/// The searcher at a small table and the searcher at the bigger one solve the same river: the cards that are made up for the empty chairs count for nothing.
#[test]
fn the_searcher_counts_the_real_cards() {
    let (file, _) = trained(6);
    let over = |base: Arc<dyn Strategy + Send + Sync>| {
        let named = search::over::Named::parse("streets=river&iters=100/200&blind=0.2@x").unwrap();
        Over::new(base, Arc::new(table_menus(MENU).unwrap()), named.settings, Limit::default(), named.turn).unwrap()
    };
    // Outside the file: the whole searcher sees the table with empty chairs, as our bots do. Inside: the searcher sees the small table and its file alone has the chairs filled.
    let outside = Filled::new("the searcher", Arc::new(over(file.clone())), 6);
    let inside = over(Arc::new(Filled::new("the file", file.clone(), 6)));
    for players in 3..=5 {
        let config = table(players, 1);
        let mut s = search::real::rebuild_actions(&config, &[], &[1, 14, 30, 47, 20]);
        // Everybody folds to the button, who opens; the big blind calls and both check to the river, where the big blind bets the pot.
        let folds = vec![Action::Fold; players - 3];
        let line = [Action::RaiseTo(250), Action::Fold, Action::Call, Action::Check, Action::Check, Action::Check, Action::Check, Action::RaiseTo(550)];
        folds.into_iter().chain(line).for_each(|a| s.apply(a).unwrap());
        assert_eq!((s.street(), s.current_player()), (Street::River, Some(1)));
        let (mut far, mut thinks) = (0f64, 0);
        for hand in (0..NUM_COMBOS).map(combo_cards).filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(9) {
            let (a, b, of_file) = (chances(&outside, &s, hand), chances(&inside, &s, hand), chances(&*file, &Chairs::new(&config, 6).unwrap().laid(&s), hand));
            let of = |x: &[(Action, f64)], y: Action| x.iter().filter(|z| z.0 == y).map(|z| z.1).sum::<f64>();
            far = a.iter().chain(&b).map(|x| (of(&a, x.0) - of(&b, x.0)).abs()).fold(far, f64::max);
            thinks += (a != of_file) as usize;
        }
        println!("{players} players: at most {far:.2e} between the two, {thinks} hands played otherwise than by the file");
        assert!(far < 1e-6 && thinks > 20, "{players} players: {far} {thinks}");
    }
}

/// How many chairs a name's files have, whatever stands around them.
#[test]
fn a_name_tells_its_chairs() {
    let dir = std::env::temp_dir().join(format!("empty-chairs-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    for players in [5, 6] {
        trained(players).1.save(&dir.join(format!("{players}.bps"))).unwrap();
    }
    let of = |name: &str| chairs_of(&name.replace("DIR", dir.to_str().unwrap()));
    for name in [
        "blueprint:DIR/6.bps",
        "blueprint:DIR/6.bps?tables=DIR/cards&read=never-all-in+tiny-first&map=1",
        "patched:blueprint:DIR/6.bps?tables=DIR/cards|DIR/big.patch?from=1.6",
        "over:streets=flop+turn+river&live=98/16/s60&known=0.01@patched:blueprint:DIR/6.bps?tables=x|DIR/big.patch?from=1.6",
        "both:council:DIR/6.bps?tables=x&patch=DIR/big.patch?from=1.6&salt=1|over:streets=river@patched:blueprint:DIR/6.bps?tables=x|DIR/big.patch",
        "both:rest=open:council:DIR/6.bps?salt=1|over:streets=river@blueprint:DIR/6.bps",
        "cut:0.1:blueprint:DIR/6.bps",
        "borrow:blueprint:DIR/6.bps|blueprint:DIR/6.bps&when=pre",
        "depth:50+100@blueprint:DIR/6.bps|blueprint:DIR/6.bps",
        "pfsearch:DIR/6.bps",
        "plcp:nowhere.plcp?tables=x",
        "council:plcp:nowhere.plcp?tables=x&salt=1",
    ] {
        assert_eq!(of(name), Ok(Some(6.into())), "{name}");
    }
    assert_eq!(of("blueprint:DIR/5.bps"), Ok(Some(5.into())));
    // A shelf may have books for several tables.
    std::fs::write(dir.join("one.shelf"), "blueprint:{here}/6.bps?tables=x\n").unwrap();
    std::fs::write(dir.join("two.shelf"), "blueprint:{here}/6.bps?tables=x\npatched:blueprint:{here}/5.bps?tables=x|{here}/big.patch?from=1.6\n").unwrap();
    for name in ["shelf:DIR/NAME.shelf", "council:shelf:DIR/NAME.shelf?salt=1&kinds=GTDR", "over:streets=river&known=0.01@shelf:DIR/NAME.shelf",
        "both:council:shelf:DIR/NAME.shelf?salt=1|over:streets=river@shelf:DIR/NAME.shelf"] {
        assert_eq!(of(&name.replace("NAME", "one")), Ok(Some(6.into())), "{name}");
        assert_eq!(of(&name.replace("NAME", "two")), Ok(Some(Sizes::new([5, 6]))), "{name}");
    }
    assert!(of("both:council:shelf:DIR/two.shelf?salt=1|over:streets=river@shelf:DIR/one.shelf").unwrap_err().contains("5 or 6"));
    for name in ["tag", "sim:nit#2", "overfold:0.3"] {
        assert_eq!(of(name), Ok(None), "{name}");
    }
    assert!(of("borrow:blueprint:DIR/6.bps|blueprint:DIR/5.bps&when=pre").unwrap_err().contains("made for a table of 6"));
    assert!(of("blueprint:DIR/7.bps").is_err(), "nobody guesses the chairs of a file that isn't there");
    std::fs::remove_dir_all(dir).unwrap();
}

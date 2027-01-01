//! Books before the flop (`search::book_maker`, `blueprint::book`): a file is read with its book wherever it is read, the walks win what the hands win, and who learns gets better.

use std::sync::Arc;
use std::time::Duration;

use abstract_game::{preflop_class, Bucketer, TableGame};
use blueprint::{table_menus, Book, ReadRules, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{combo_cards, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, EvalRanker, Rng, State, Street};
use search::book_maker::{After, Cards, Fixed, Leads, Learned, Room, BLOCK, SEATS};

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

fn game(menu: &str) -> TableGame<Category> {
    TableGame::new(SEATS, 100, &table_menus(menu).unwrap(), Category, 1 << 24).unwrap()
}

fn trained(rounds: u64, seed: u64) -> StrategyFile {
    let mut solver = Mccfr::new(game(MENU), MccfrConfig::new(Sampling::External, seed));
    solver.run(rounds);
    StrategyFile::from_table_solver(&solver, None, None, 0.0).file
}

fn opened(file: &StrategyFile) -> Arc<TableBlueprint<Category>> {
    Arc::new(TableBlueprint::new(game(MENU), file.clone()).unwrap())
}

const FOREVER: Duration = Duration::from_secs(1 << 30);

fn room(ours: &StrategyFile, mates: &[(&StrategyFile, bool)]) -> Room<Category> {
    let mates = mates.iter().map(|&(f, same)| ("a file".to_string(), if same { After::Same(opened(f)) } else { After::Other(opened(f) as _) })).collect();
    Room::new(opened(ours), mates).unwrap()
}

fn says(s: &dyn Strategy, state: &State, hand: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hand, &mut out);
    out.as_slice().to_vec()
}

fn near(a: (f64, f64), b: (f64, f64), errors: f64) -> bool {
    (a.0 - b.0).abs() < errors * (a.1 * a.1 + b.1 * b.1).sqrt()
}

/// The first of all to act folds every hand in the book, and the file plays on elsewhere.
#[test]
fn a_book_is_read_wherever_the_file_is() {
    let file = trained(2_000, 5);
    let r = room(&file, &[(&file, true)]);
    let first = r.places.iter().position(|p| p.line.is_empty()).unwrap();
    let k = r.places[first].actions.len();
    let fold: Vec<f32> = (0..169 * k).map(|i| if r.places[first].actions[i % k] == Action::Fold { 1.0 } else { 0.0 }).collect();
    let play = Fixed::with(&r.file, [(first as u32, fold)].into());
    let path = std::env::temp_dir().join(format!("a-book-{}.book", std::process::id()));
    let book = r.book(&play);
    book.save(&path).unwrap();
    assert_eq!(Book::load(&path).unwrap(), book);
    let rules = ReadRules::parse(&format!("never-all-in+book:{}", path.display())).unwrap();
    assert_eq!(ReadRules::parse(&rules.name()).unwrap(), rules);
    assert!(ReadRules::parse("book:/nowhere").is_err());
    let (plain, with) = (opened(&file), TableBlueprint::new(game(MENU), file.clone()).unwrap().with_read_rules(rules));
    let all: Vec<[Card; 2]> = (0..1326).map(combo_cards).collect();
    let cfg = Config::new(&[10_000; SEATS], 50, 100, 0, 0).unwrap();
    let mut state = State::from_seed(&cfg, 3);
    for turn in 0..3 {
        let mut folds = vec![0.0; all.len()];
        with.action_prob_for_range(&PublicState::new(&state), Action::Fold, &all, &mut folds);
        for (&hand, fold) in all.iter().zip(folds) {
            let (is, was) = (says(&with, &state, hand), says(&*plain, &state, hand));
            assert!((is.iter().filter(|x| x.0 == Action::Fold).map(|x| x.1).sum::<f64>() - fold).abs() < 1e-9);
            if turn == 0 { assert_eq!(fold, 1.0) } else { assert_eq!(is, was) }
        }
        state.apply(Action::Fold).unwrap();
    }
    // It is for this tree alone.
    let other = game(&MENU.replace("2.5x,a/3x", "3x,a/3x").replace("limp=none", "limp=merged"));
    assert!(book.fits(r.ours.game().tree(), 169) && !book.fits(other.tree(), 169));
    // And read back it is the same play.
    let again = r.read(&book);
    for p in 0..r.places.len() as u32 {
        assert!(r.chances(&again, p).iter().zip(&*r.chances(&play, p)).all(|(a, b)| (a - b).abs() < 1e-3));
    }
    std::fs::remove_file(path).unwrap();
}

/// Six copies win nothing from each other; a file that is asked at the real state plays as along the tree; and the walk over all hands wins what single hands win.
#[test]
fn the_walks_win_what_the_hands_win() {
    let (file, poor) = (trained(if cfg!(debug_assertions) { 2_000 } else { 20_000 }, 5), trained(200, 6));
    let rounds = if cfg!(debug_assertions) { 3_000 } else { 60_000 };
    let r = room(&file, &[(&file, true), (&poor, true), (&poor, false)]);
    let won = |only| r.value(1, |dice, _| r.among(dice, &r.file, Some(only)), Cards::new(11, rounds), 4)[0][0];
    let (own, along, asked) = (won(0), won(1), won(2));
    assert!(own.0.abs() < 4.0 * own.1, "{own:?}");
    assert!((along.0 - asked.0).abs() < 1e-3, "{along:?} {asked:?}");
    let five: Arc<dyn Strategy + Send + Sync> = opened(&poor);
    let table = r.table(&[r.ours.clone(), r.ours.clone()], &five, Cards::new(12, rounds), 4);
    assert_eq!(table[1][1].0, 0.0);
    assert!(near(table[0][0], along, 4.0), "{table:?} {along:?}");
    // The same, hand by hand.
    let (mut rng, mut sum, mut square) = (Rng::new(13), 0.0, 0.0);
    let hands = 20 * rounds;
    for hand in 0..hands {
        let cfg = Config::new(&[10_000; SEATS], 50, 100, 0, hand as usize % SEATS).unwrap();
        let mut state = State::from_seed(&cfg, rng.next_u64());
        while let Some(seat) = state.current_player() {
            let mut out = ActionProbs::new();
            let who: &dyn Strategy = if seat == 0 { &*r.ours } else { &*five };
            who.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut out);
            state.apply(out.sample((rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64).unwrap()).unwrap();
        }
        let x = state.payouts(&EvalRanker).unwrap()[0] as f64 / 100.0;
        sum += x;
        square += x * x;
    }
    let n = hands as f64;
    let plain = (sum / n, ((square / n - (sum / n).powi(2)) / n).sqrt());
    assert!(near(plain, along, 4.0), "{plain:?} {along:?}");
    assert!(along.0 > 4.0 * along.1, "a better file wins: {along:?}");
}

/// Our buckets worked out beforehand for every board change no figure.
#[test]
fn looked_up_beforehand_it_is_the_same() {
    let (file, poor) = (trained(2_000, 5), trained(200, 6));
    let won = |r: &Room<_>| r.value(1, |dice, _| r.among(dice, &r.file, None), Cards::new(14, 3_000), 4)[0][0];
    let plain = room(&file, &[(&file, true), (&poor, true)]);
    let (one, two) = (won(&plain), won(&plain.with_rows(4)));
    assert!(one.1 > 0.0 && (one.0 - two.0).abs() < 1e-6 && (one.1 - two.1).abs() < 1e-6, "{one:?} {two:?}");
}

/// A lean among poor players alone wins more than the file, a player who knows a poor play wins from it, and asking finds better moves.
#[test]
fn who_learns_gets_better() {
    let (file, poor) = (trained(2_000, 5), trained(200, 6));
    let rounds = if cfg!(debug_assertions) { 20_000 } else { 200_000 };
    let r = room(&file, &[(&poor, true), (&file, true)]);
    let n = r.places.len();
    let new = |count: usize| (0..count).map(|_| Learned::new(n, 100.0)).collect::<Vec<_>>();
    let (hero, free) = (Learned::new(n, 100.0), new(SEATS));
    assert_eq!(r.lean(&hero, &free, 1.0, 21, 0, rounds, FOREVER, 4), rounds);
    assert_eq!(free.iter().map(|f| f.places(1)[0]).sum::<usize>(), 0);
    let lean = hero.average(1, &r.file);
    let (hero, free) = (Learned::new(n, 100.0), new(SEATS));
    r.lean(&hero, &free, 0.5, 21, 0, rounds, FOREVER, 4);
    assert!(free.iter().all(|f| f.places(1)[0] > 0) && hero.regret(rounds as f64) > 0.0);
    let leads = [0, 1].map(|m| Leads::new(n, r.print(m)));
    leads.iter().enumerate().for_each(|(m, l)| assert_eq!(r.leads(l, m, 22, 0, rounds, FOREVER, 4), rounds));
    let asking = r.asking(&leads, 1.0, 0.0, 0.0, false, 30);
    let arms = [&*r.file, &lean, &asking];
    let won = r.value(3, |dice, a| r.among(dice, arms[a], None), Cards::new(23, rounds / 4), 4);
    assert!(won[1][1].0 > 3.0 * won[1][1].1 && won[2][1].0 > 3.0 * won[2][1].1, "{won:?}");
    // Asked only where somebody has raised, it leaves the first move alone.
    assert!(r.asking(&leads, 1.0, 0.0, 0.0, true, 30).own().all(|(p, _)| r.places[p as usize].raises > 0));
    for alone in [false, true] {
        let him = new(if alone { SEATS } else { 1 });
        r.attack(&him, &r.file, alone, 24, 0, rounds, FOREVER, 4);
        let (knows, files): (Vec<Fixed>, Vec<Fixed>) = him.iter().map(|h| (h.average(1, &r.file), Fixed::with(&r.file, Default::default()))).unzip();
        let won = r.value(2, |dice, a| r.attacked(dice, if a == 0 { &files } else { &knows }, &r.file, alone), Cards::new(25, rounds / 4), 4);
        assert!(won[1][1].0 > 3.0 * won[1][1].1, "{alone} {won:?}");
    }
}

/// Shares of the asking from several machines make the book that one machine makes; each block of cards is told once; and what the lists leave out isn't missed.
#[test]
fn shares_and_blocks_add_up() {
    let (file, poor) = (trained(2_000, 5), trained(200, 6));
    let r = room(&file, &[(&poor, true), (&file, true)]);
    let (n, rounds) = (r.places.len(), 20_000);
    assert!(r.print(0) != r.print(1));
    // Each mate by itself, the first in two halves, written down and read again.
    let share = |m: usize, first: u64, rounds: u64| {
        let leads = Leads::new(n, r.print(m)).from_visit(1);
        r.leads(&leads, m, 31, first, rounds, FOREVER, 4);
        let mut out = Vec::new();
        leads.write(&mut out, 1).unwrap();
        out
    };
    let read = |x: &[u8]| Leads::read(&mut &x[..], n).unwrap().unwrap();
    let parts = [share(0, 0, rounds / 2), share(0, rounds / 2, rounds / 2), share(1, 0, rounds)];
    let mut joined = [read(&parts[0]), read(&parts[2])];
    joined[0].join(read(&parts[1])).unwrap();
    assert!(joined[0].join(read(&parts[1])).is_err(), "the same cards twice");
    assert!(joined[0].join(read(&parts[2])).is_err(), "another mate");
    assert!(Leads::read(&mut &parts[0][..], n + 1).is_err() && Leads::read(&mut &[][..], n).unwrap().is_none());
    let whole = [read(&share(0, 0, rounds)), read(&parts[2])];
    let (a, b) = (r.asking(&joined, 1.0, 0.0, 0.0, false, 30), r.asking(&whole, 1.0, 0.0, 0.0, false, 30));
    assert!(a.own().count() > 3 && a.own().map(|x| x.0).eq(b.own().map(|x| x.0)));
    for p in (0..n as u32).filter(|&p| whole[0].of(p, 0, 30).is_some()) {
        for (x, y) in (0..169).flat_map(|c| joined[0].of(p, c, 30).into_iter().flatten().zip(whole[0].of(p, c, 30).into_iter().flatten())) {
            assert!((x.0 - y.0).abs() < 1e-2 && (x.1 - y.1).abs() < 1e-2 * (1.0 + y.1), "{x:?} {y:?}");
        }
    }
    // A higher bar for the lead moves fewer hands.
    let moved = |play: &Fixed| play.own().map(|(p, row)| row.iter().zip(&*r.chances(&r.file, p)).filter(|(a, b)| a != b).count()).sum::<usize>();
    assert!(moved(&r.asking(&whole, 1.0, 0.5, 0.0, false, 30)) < moved(&b));
    // Only among the file's own moves: whatever is picked is one of them, and it is the best of all wherever that is one of them.
    let (among, file) = (r.asking(&whole, 1.0, 0.0, 0.2, false, 30), &r.file);
    let (mut picked, mut same) = (0, 0);
    for (p, row) in among.own() {
        let (k, its, all) = (r.places[p as usize].actions.len(), r.chances(file, p), r.chances(&b, p));
        for c in (0..169).filter(|c| row[c * k..][..k] != its[c * k..][..k]) {
            let one = |play: &[f32]| (0..k).find(|&i| play[c * k + i] == 1.0);
            let i = one(row).expect("one move outright");
            assert!(its[c * k + i] >= 0.2, "{p} {c}: {}", its[c * k + i]);
            picked += 1;
            if let Some(j) = one(&all).filter(|&j| its[c * k + j] >= 0.2) {
                assert_eq!(i, j, "{p} {c}");
                same += 1;
            }
        }
    }
    assert!(picked > same && same > 0 && picked < moved(&b), "{picked} {same}");

    let told = std::sync::Mutex::new(Vec::new());
    let tell = |block: u64, won: &[f64]| told.lock().unwrap().push((block, won.to_vec()));
    let arms = [&*r.file, &a];
    let all = r.value(2, |dice, i| r.among(dice, arms[i], None), Cards { seed: 32, first: 2 * BLOCK, rounds: 3 * BLOCK + 500, tell: Some(&tell) }, 4);
    let mut told = told.into_inner().unwrap();
    told.sort_by_key(|x| x.0);
    assert_eq!(told.iter().map(|x| x.0).collect::<Vec<_>>(), [2, 3, 4, 5]);
    for i in 0..2 {
        let sum: f64 = told.iter().map(|x| x.1[i]).sum();
        assert!((sum / (3 * BLOCK + 500) as f64 - all[i][0].0).abs() < 1e-9);
    }

    // A place seen fewer than ten times is the file's: fewer lists, and the play is as good. And where later rounds count more, it wins as well.
    let learn = |often: u32, late: f32| {
        let hero = Learned::new(n, 100.0).from_visit(often).late(late);
        let free: Vec<Learned> = (0..SEATS).map(|_| Learned::new(n, 100.0)).collect();
        r.lean(&hero, &free, 1.0, 33, 0, 100_000, FOREVER, 4);
        (hero.places(30), hero.average(30, &r.file))
    };
    let ((many, one), (few, ten), (_, late)) = (learn(1, 0.0), learn(10, 0.0), learn(10, 1.0));
    assert!(many[2] == many[0] && few[2] < many[2] && few[2] >= few[1], "{many:?} {few:?}");
    let arms = [&one, &ten, &*r.file, &late];
    let won = r.value(2, |dice, i| r.among(dice, arms[i], None), Cards::new(34, 50_000), 4);
    assert!(won[1][1].0.abs() < 4.0 * won[1][1].1 + 0.02, "{won:?}");
    let won = r.value(2, |dice, i| r.among(dice, arms[2 + i], None), Cards::new(35, 50_000), 4);
    assert!(won[1][1].0 > 3.0 * won[1][1].1, "{won:?}");
}

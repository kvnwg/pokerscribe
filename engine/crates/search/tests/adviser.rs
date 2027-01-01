//! Moves that two files agree on (`search::adviser`, `adviser=` in an `over:` name): where nobody is asked or the two don't agree it is today's searcher to the last digit, an agreed
//! move is one that both files put ahead by their own play-outs, the same question always has the same answer, and after a move that the thinking didn't know the file plays the round out.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver as _};
use lbr::{card_mask, combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Config, State};
use search::adviser::{all_in, worked_out, Adviser, Draws, Form, PlayOuts, Them, Words, KNOWN};
use search::cards::eval_card;
use search::over::{Helper, Named, Over};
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

/// A table file of four at 20 big blinds, trained briefly on one thread, on other cards for every `seed`.
fn file(seed: u64) -> Arc<File> {
    use Size::*;
    let menus = TableMenus::from_menus(&Menus {
        streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], vec![vec![Pot(0.5), Pot(1.0), AllIn], vec![AllIn]], vec![vec![Pot(0.5), Pot(1.0), AllIn], vec![AllIn]], vec![vec![Pot(0.5), AllIn], vec![AllIn]]],
        limp: true,
    });
    let game = || TableGame::new(PLAYERS, STACK_BB, &menus, Category, 1 << 22).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, seed));
    solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    Arc::new(TableBlueprint::new(game(), file).unwrap())
}

const THINKS: &str = "streets=flop+turn+river&live=4/2/s8&live-turn=4/2/s8&iters=12/12/12&stop=0.001&blind=0.2&known=0.01";
/// Pieces of 500 and what is left.
const PLAYS: usize = 600;

fn searcher(file: &Arc<File>) -> Over<File> {
    let named = Named::parse(&format!("{THINKS}@x")).unwrap();
    let over = Over::new(Arc::clone(file), Arc::new(file.game().menus().clone()), named.settings, Limit::default(), true).unwrap();
    over.guessing(named.guess).unwrap().staying(named.near).read_by(file.clone()).looking_on(file.clone())
}

fn them(file: &Arc<File>) -> Them {
    Them { plays: file.clone(), reads: Some(file.clone()) }
}

fn adviser(ours: &Arc<File>, second: &Arc<File>, words: &[(&str, &str)]) -> Arc<Adviser> {
    advisers(ours, &[second], words)
}

/// Our own file and all of `others`.
fn advisers(ours: &Arc<File>, others: &[&Arc<File>], words: &[(&str, &str)]) -> Arc<Adviser> {
    // Every file under a name of its own, as on a disk.
    let name = |x: &Arc<File>| format!("{:p}?tables=cards", Arc::as_ptr(x));
    let mut its = Words::parse(&name(others[0])).unwrap();
    its.read("plays", &PLAYS.to_string()).unwrap();
    words.iter().for_each(|(k, v)| its.read(k, v).unwrap());
    others[1..].iter().for_each(|x| its.read("and", &name(x)).unwrap());
    Arc::new(Adviser::new(its, them(ours), others.iter().map(|x| them(x)).collect(), Arc::new(ours.game().menus().clone())))
}

fn ask(bot: &dyn Strategy, public: &PublicState<'_>, hand: [Card; 2]) -> ActionProbs {
    let mut p = ActionProbs::new();
    bot.action_probs(public, hand, &mut p);
    p
}

/// Hands of four played by `bot` from the flop on; two see it, in every fourth hand three. `each` sees every decision.
fn play(bot: &dyn Strategy, from: u64, deals: u64, mut each: impl FnMut(&PublicState<'_>, [Card; 2], bool)) {
    pressed(bot, from, deals, |public, hand, two| {
        each(public, hand, two);
        false
    })
}

/// The same, but whoever is next after a decision for which `each` says `true` raises if he can, and by as little as he can, so that the round comes back.
fn pressed(bot: &dyn Strategy, from: u64, deals: u64, mut each: impl FnMut(&PublicState<'_>, [Card; 2], bool) -> bool) {
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut rng = Rng::new(from);
    for deal in 0..deals {
        let (mut state, mut began, mut press) = (State::from_seed(&config, from + deal), 0, false);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if public.history().last().is_none_or(|m| m.street != state.street()) {
                began = state.active_mask().count_ones();
            }
            let was = std::mem::replace(&mut press, false);
            let raise = state.legal_actions().raise.filter(|_| was).map(|x| Action::RaiseTo(x.min_to));
            press = each(&public, state.hole_cards(seat), began == 2 && state.street() != Street::Preflop);
            let p = ask(bot, &public, state.hole_cards(seat));
            assert!((p.total() - 1.0).abs() < 1e-6);
            let first = match state.street() {
                Street::Preflop if state.legal_actions().check => Some(Action::Check),
                Street::Preflop if state.history().len() < 2 - usize::from(deal % 4 == 0) => Some(Action::Fold),
                Street::Preflop => Some(Action::Call),
                _ => raise,
            };
            state.apply(first.unwrap_or_else(|| p.sample(rng.next_f64()).unwrap())).unwrap();
        }
    }
}

#[test]
fn an_agreed_move_is_one_that_both_files_put_ahead() {
    let (ours, second) = (file(5), file(6));
    let today = searcher(&ours);
    let bot = today.advised_by(adviser(&ours, &second, &[]));
    // The same bot built by itself, with more cores for a move, and one with other dice.
    let (alone, dice) = (searcher(&ours).advised_by(adviser(&ours, &second, &[("cores", "3")])), today.advised_by(adviser(&ours, &second, &[("salt", "2")])));
    // And one that never makes a move that our file makes less than once in 100.
    let braked = today.advised_by(adviser(&ours, &second, &[("least", "0.01")]));
    let (mut asked, mut agreed, mut other, mut ranges, mut kept) = (0, 0, 0, 0, 0);
    play(&bot, 900, if cfg!(debug_assertions) { 12 } else { 40 }, |public, hand, two| {
        let (p, was) = (ask(&bot, public, hand), ask(&today, public, hand));
        assert_eq!(p, ask(&alone, public, hand), "side by side as alone, and asked again as before");
        if !two {
            assert_eq!(p, was, "nobody is asked before the flop or with three and more in");
            return;
        }
        asked += 1;
        other += usize::from(ask(&dice, public, hand) != p);
        // One hand and a range get the same answer.
        if asked % 10 == 0 {
            let every: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).filter(|h| card_mask(h) & card_mask(public.board()) == 0).step_by(97).chain([hand]).collect();
            for &(a, x) in p.as_slice() {
                let mut row = vec![0.0; every.len()];
                bot.action_prob_for_range(public, a, &every, &mut row);
                assert_eq!(row[every.len() - 1], x);
                every.iter().zip(&row).for_each(|(h, &x)| assert_eq!(ask(&bot, public, *h).prob(a), x));
            }
            ranges += 1;
        }
        let mut own = ActionProbs::new();
        ours.action_probs(public, hand, &mut own);
        let careful = ask(&braked, public, hand);
        if careful != was && careful.as_slice().len() == 1 && careful != own {
            assert!(own.prob(careful.as_slice()[0].0) >= 0.01, "{careful:?} {own:?}");
            kept += 1;
        }
        // Another play than the thinking's: one agreed move, or the file's own mix after a move that the thinking didn't know.
        if p == was {
            return;
        }
        if p.as_slice().len() > 1 || p == own {
            return;
        }
        let (action, chance) = p.as_slice()[0];
        assert!(chance == 1.0 && !all_in(public, action), "{action} {own:?}");
        // By thousands of other draws the pick is the best or close to it for our own file as for the second one: its lead can't be far below nothing.
        let moves: Vec<Action> = own.as_slice().iter().chain(was.as_slice()).map(|x| x.0).chain([action]).fold(Vec::new(), |mut all, a| { if !all.contains(&a) { all.push(a) } all });
        let mix: Vec<(usize, f64)> = was.as_slice().iter().map(|x| (moves.iter().position(|&a| a == x.0).unwrap(), x.1)).collect();
        for its in [them(&ours), them(&second)] {
            let mut draws = Draws::new(public, hand, &*ours, &its, &moves, 77 + agreed).unwrap();
            draws.more(1_000, &(0..moves.len()).collect::<Vec<_>>()).unwrap();
            let (lead, error) = draws.ahead(moves.iter().position(|&a| a == action).unwrap(), &mix);
            assert!(lead > -5.0 * error - 1.0, "{action}: {lead} ± {error}");
        }
        assert_eq!(bot.adviser().unwrap().says(public, hand, &was, &[action]), None, "nobody agrees on a bet that only the thinking has");
        agreed += 1;
    });
    let counts = bot.adviser().unwrap().counts();
    println!("{asked} asked, {agreed} agreed, {other} otherwise with other dice, {ranges} ranges, {kept} with the brake, {counts:?}");
    assert!(asked > 15 && kept > 3 && agreed > 3 && other > 0 && ranges > 0 && counts.agreed >= agreed);
}

/// What a move is ahead of the mix `today` on average over `files`, by many draws of their own, and the error of that.
fn on_average(public: &PublicState<'_>, hand: [Card; 2], ours: &Arc<File>, files: &[&Arc<File>], moves: &[Action], today: &ActionProbs, seed: u64) -> Vec<(f64, f64)> {
    let mix: Vec<(usize, f64)> = today.as_slice().iter().map(|x| (moves.iter().position(|&a| a == x.0).unwrap(), x.1)).collect();
    let mut sums = vec![(0.0, 0.0); moves.len()];
    for file in files {
        let its = them(file);
        let mut draws = Draws::new(public, hand, &**ours, &its, moves, seed).unwrap();
        draws.more(2_000, &(0..moves.len()).collect::<Vec<_>>()).unwrap();
        for (a, sum) in sums.iter_mut().enumerate() {
            let (lead, error) = draws.ahead(a, &mix);
            *sum = (sum.0 + lead, sum.1 + error * error);
        }
    }
    let n = files.len() as f64;
    sums.into_iter().map(|(lead, squares)| (lead / n, squares.sqrt() / n)).collect()
}

#[test]
fn several_files_agree_on_less_and_their_mean_is_ahead_by_the_most() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let today = searcher(&ours);
    let (pair, all) = (adviser(&ours, &second, &[]), advisers(&ours, &[&second, &third], &[]));
    let mean = advisers(&ours, &[&second, &third], &[("form", "mean")]);
    let bot = today.advised_by(Arc::clone(&mean));
    // More cores for a move change nothing, on the river alone nothing changes before it, and a brake holds back what our file hardly makes.
    let (cores, river) = (searcher(&ours).advised_by(advisers(&ours, &[&second, &third], &[("form", "mean"), ("cores", "3")])), today.advised_by(advisers(&ours, &[&second, &third], &[("form", "mean"), ("streets", "river")])));
    let braked = advisers(&ours, &[&second, &third], &[("form", "mean"), ("least", "0.2")]);
    // Ahead by half a blind or more: the same move, or none.
    let far = advisers(&ours, &[&second, &third], &[("form", "mean"), ("blinds", "0.5")]);
    // Only among the moves that the thinking makes itself at least once in ten.
    let among = advisers(&ours, &[&second, &third], &[("form", "mean"), ("among", "0.1")]);
    let (mut fewer, mut both, mut said, mut alone, mut held, mut farther, mut equals, mut same) = (0, 0, 0, 0, 0, 0, 0, 0);
    play(&bot, 4_900, if cfg!(debug_assertions) { 12 } else { 40 }, |public, hand, two| {
        let was = ask(&today, public, hand);
        let p = ask(&bot, public, hand);
        assert_eq!(p, ask(&cores, public, hand));
        if !two || public.street() != Street::River {
            assert_eq!(ask(&river, public, hand), was);
        }
        if !two {
            assert_eq!(p, was, "nobody is asked before the flop or with three and more in");
            return;
        }
        // The third file only ever takes away from what two agree on.
        match (pair.says(public, hand, &was, &[]), all.says(public, hand, &was, &[])) {
            (two, Some(a)) => { assert_eq!(two, Some(a)); both += 1; }
            (Some(_), None) => fewer += 1,
            _ => {}
        }
        let mut own = ActionProbs::new();
        ours.action_probs(public, hand, &mut own);
        if let Some(a) = braked.says(public, hand, &was, &[]) {
            assert!(own.prob(a) >= 0.2 && !all_in(public, a), "{a} {own:?}");
            held += 1;
        }
        let (any, half) = (mean.says(public, hand, &was, &[]), far.says(public, hand, &was, &[]));
        assert!(half.is_none() || half == any, "{half:?} {any:?}");
        farther += usize::from(half.is_some());
        // The best of all is the best of ours where it is one of ours, to the last digit: the others aren't even played out.
        let equal = among.says(public, hand, &was, &[]);
        assert!(equal.is_none_or(|a| was.prob(a) >= 0.1 && !all_in(public, a)), "{equal:?} {was:?}");
        if any.is_some_and(|a| was.prob(a) >= 0.1) {
            assert_eq!(equal, any);
            same += 1;
        }
        equals += usize::from(equal.is_some());
        let Some(action) = any else { return };
        assert!(!all_in(public, action), "{action}");
        assert_ne!(mean.says(public, hand, &was, &[action]), Some(action), "a bet that only the thinking has is nobody's advice");
        said += 1;
        alone += usize::from(pair.says(public, hand, &was, &[]) != Some(action));
        // By many other draws it is ahead of today's mix or close to it, and no other move but an all-in is far ahead of it.
        let moves: Vec<Action> = own.as_slice().iter().chain(was.as_slice()).map(|x| x.0).chain([action]).fold(Vec::new(), |mut all, a| { if !all.contains(&a) { all.push(a) } all });
        let leads = on_average(public, hand, &ours, &[&ours, &second, &third], &moves, &was, 99 + said as u64);
        let (lead, error) = leads[moves.iter().position(|&a| a == action).unwrap()];
        assert!(lead > -5.0 * error - 0.7, "{action}: {lead} ± {error}");
        assert!(half.is_none() || lead > -5.0 * error, "{action}: ahead by half a blind or more, but {lead} ± {error}");
        for (&a, &(other, its)) in moves.iter().zip(&leads).filter(|x| !all_in(public, *x.0)) {
            assert!(other - lead < 5.0 * (error + its) + 0.7, "{a} {other} ± {its} but {action} {lead} ± {error}");
        }
    });
    println!("{both} moves of all three, {fewer} of the two alone; the mean gives {said}, {alone} of them not the pair's; {held} with the brake, {farther} by half a blind or more; {equals} among the thinking's own, {same} of them the best of all");
    assert!(both > 0 && fewer > 0 && said > 5 && alone > 0 && held > 0 && farther > 0 && farther < said && same > 0 && equals > same && same < said);
}

/// `adviser-many=`: on a street that began with three or more in our bot plays its file, and there the files may be asked too, or there alone.
#[test]
fn with_the_word_they_are_asked_with_three_or_more_in() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let today = searcher(&ours);
    let with = |many| today.advised_by(advisers(&ours, &[&second, &third], &[("form", "mean"), ("many", many)]));
    let (off, on, only) = (with("off"), with("on"), Arc::new(with("only")));
    let left_out = today.advised_by(advisers(&ours, &[&second, &third], &[("form", "mean")]));
    let (turn, knows) = (today.advised_by(advisers(&ours, &[&second, &third], &[("form", "mean"), ("many", "only"), ("streets", "turn")])), only.helped_by(Arc::new(Knows)));
    let (mut asked, mut said, mut of_two, mut ranges, mut streets) = (0, 0, 0, 0, [0; 3]);
    play(&on, 7_900, if cfg!(debug_assertions) { 60 } else { 240 }, |public, hand, two| {
        // Hands of two are looked at now and then, for they cost a solve each.
        if two && of_two > 12 {
            return;
        }
        let (was, p) = (ask(&today, public, hand), ask(&on, public, hand));
        assert_eq!(ask(&off, public, hand), ask(&left_out, public, hand), "off is the word left out");
        if public.street() == Street::Preflop || two {
            assert_eq!(p, ask(&off, public, hand));
            assert_eq!(ask(&*only, public, hand), was);
            of_two += usize::from(two && p != was);
            return;
        }
        let mut own = ActionProbs::new();
        ours.action_probs(public, hand, &mut own);
        assert_eq!(was, own, "the file plays there");
        assert_eq!(ask(&off, public, hand), own);
        let before = only.counts();
        assert_eq!(ask(&*only, public, hand), p);
        let after = only.counts();
        assert_eq!((after.searched - before.searched, after.left - before.left), (u64::from(p != own), 0), "a round that isn't searched is never left to the file");
        assert_eq!(ask(&turn, public, hand), if public.street() == Street::Turn { p.clone() } else { own.clone() });
        assert_eq!(ask(&knows, public, hand), if public.street() == Street::River { own.clone() } else { p.clone() }, "it rests where a helper knows the hands");
        asked += 1;
        if asked % 10 == 0 {
            for &(a, x) in p.as_slice() {
                let mut row = [0.0];
                on.action_prob_for_range(public, a, &[hand], &mut row);
                assert_eq!(row[0], x);
            }
            ranges += 1;
        }
        if p == own {
            return;
        }
        let [(action, chance)] = p.as_slice()[..] else { panic!("{p:?} for {own:?}") };
        assert!(chance == 1.0 && !all_in(public, action), "{action}");
        said += 1;
        streets[public.street().index() - 1] += 1;
        // By many other draws it is ahead of the file's mix or close to it, and no other move but an all-in is far ahead of it.
        let moves: Vec<Action> = own.as_slice().iter().map(|x| x.0).chain([action]).fold(Vec::new(), |mut all, a| { if !all.contains(&a) { all.push(a) } all });
        let leads = on_average(public, hand, &ours, &[&ours, &second, &third], &moves, &own, 199 + said as u64);
        let (lead, error) = leads[moves.iter().position(|&a| a == action).unwrap()];
        assert!(lead > -5.0 * error - 0.7, "{action}: {lead} ± {error}");
        for (&a, &(other, its)) in moves.iter().zip(&leads).filter(|x| !all_in(public, *x.0)) {
            assert!(other - lead < 5.0 * (error + its) + 0.7, "{a} {other} ± {its} but {action} {lead} ± {error}");
        }
    });
    println!("{asked} asked with three or more in, {said} other moves, by street {streets:?}; {ranges} ranges; {of_two} other moves of two");
    assert!(asked > 20 && said > 5 && ranges > 1 && of_two > 3 && streets.iter().filter(|&&n| n > 0).count() > 1);
}

/// `adviser-before=`: before the flop our bot plays its file, and there the files may be asked too, everywhere or only where somebody has raised.
#[test]
fn with_the_word_they_are_asked_before_the_flop() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let today = searcher(&ours);
    let with = |words: &[(&str, &str)]| today.advised_by(advisers(&ours, &[&second, &third], &[&[("form", "mean")], words].concat()));
    let (off, on, raised) = (with(&[]), Arc::new(with(&[("before", "on"), ("streets", "none")])), with(&[("before", "raised"), ("streets", "none")]));
    // The one that thinks nowhere (`streets=none`) is the file with the files asked there.
    let mut words = on.adviser().unwrap().words().clone();
    words.alone = true;
    let still = today.advised_by(Arc::new(Adviser::new(words, them(&ours), vec![them(&second), them(&third)], Arc::new(ours.game().menus().clone()))));
    let (also, knows) = (with(&[("before", "on")]), on.helped_by(Arc::new(Knows)));
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let (mut asked, mut said, mut facing, mut after, mut ranges) = (0, 0, 0, 0, 0);
    for deal in 0..if cfg!(debug_assertions) { 6 } else { 30 } {
        let (mut state, mut rng) = (State::from_seed(&config, 8_900 + deal), Rng::new(deal));
        // Every other hand begins with a raise, so that there is something to answer.
        let mut first = (deal % 2 == 0).then_some(Action::RaiseTo(300));
        while let Some(seat) = state.current_player() {
            let (public, hand) = (PublicState::new(&state), state.hole_cards(seat));
            let was = ask(&today, &public, hand);
            if state.street() != Street::Preflop {
                // After the flop each of them is the bot with its words for those streets.
                assert_eq!((ask(&*on, &public, hand), ask(&raised, &public, hand)), (was.clone(), was));
                assert_eq!(ask(&also, &public, hand), ask(&off, &public, hand));
                let mut own = ActionProbs::new();
                ours.action_probs(&public, hand, &mut own);
                assert_eq!(ask(&still, &public, hand), own);
                after += 1;
                break;
            }
            let (p, mut own) = (ask(&*on, &public, hand), ActionProbs::new());
            ours.action_probs(&public, hand, &mut own);
            assert_eq!((&was, &ask(&off, &public, hand)), (&own, &own), "the file plays there");
            assert_eq!((&ask(&also, &public, hand), &ask(&knows, &public, hand)), (&p, &p), "before the flop nobody knows the hands better");
            assert_eq!(ask(&still, &public, hand), p);
            let somebody = public.max_bet() > 100;
            assert_eq!(ask(&raised, &public, hand), if somebody { p.clone() } else { own.clone() });
            // The same starting hand in other suits has the same answer.
            let turned = hand.map(|c| c / 4 * 4 + (c % 4 + 1) % 4);
            assert_eq!((ask(&*on, &public, turned), ask(&*on, &public, [hand[1], hand[0]])), (p.clone(), p.clone()));
            asked += 1;
            if asked % 10 == 0 {
                let (a, x) = p.as_slice()[0];
                let mut row = [0.0; 2];
                on.action_prob_for_range(&public, a, &[hand, turned], &mut row);
                assert_eq!(row, [x; 2]);
                ranges += 1;
            }
            if p != own {
                let [(action, chance)] = p.as_slice()[..] else { panic!("{p:?} for {own:?}") };
                assert!(chance == 1.0 && !all_in(&public, action), "{action}");
                said += 1;
                facing += usize::from(somebody);
                // By many other draws it is ahead of the file's mix or close to it, and no other move but an all-in is far ahead of it.
                let moves: Vec<Action> = own.as_slice().iter().map(|x| x.0).chain([action]).fold(Vec::new(), |mut all, a| { if !all.contains(&a) { all.push(a) } all });
                let leads = on_average(&public, hand, &ours, &[&ours, &second, &third], &moves, &own, 299 + said as u64);
                let (lead, error) = leads[moves.iter().position(|&a| a == action).unwrap()];
                assert!(lead > -5.0 * error - 0.7, "{action}: {lead} ± {error}");
                for (&a, &(other, its)) in moves.iter().zip(&leads).filter(|x| !all_in(&public, *x.0)) {
                    assert!(other - lead < 5.0 * (error + its) + 0.7, "{a} {other} ± {its} but {action} {lead} ± {error}");
                }
            }
            let move_ = first.take().filter(|&a| state.legal_actions().allows(a)).unwrap_or_else(|| own.sample(rng.next_f64()).unwrap());
            state.apply(move_).unwrap();
        }
    }
    println!("{asked} asked before the flop, {said} other moves, {facing} of them facing a raise; {ranges} ranges; {after} flops");
    assert!(asked > 20 && said > 5 && facing > 1 && said > facing && ranges > 1 && after > 1);
}

/// Advisers who share their play-outs say what each says by itself, to the last digit, whoever is asked first and whichever files they have in common.
#[test]
fn whoever_shares_the_play_outs_says_the_same() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let today = searcher(&ours);
    let who: [(&[&Arc<File>], &[(&str, &str)]); 6] = [
        (&[&second], &[]), (&[&second, &third], &[]), (&[&second, &third], &[("form", "least")]), (&[&second, &third], &[("form", "mean")]), (&[&third, &second], &[("form", "mean")]), (&[&second], &[("plays", "150")]),
    ];
    let shared = Arc::new(PlayOuts::default());
    let alone = who.map(|(files, words)| advisers(&ours, files, words));
    let beside = who.map(|(files, words)| Arc::into_inner(advisers(&ours, files, words)).unwrap().sharing(Arc::clone(&shared)));
    let mut said = [0; 6];
    play(&today, 6_100, if cfg!(debug_assertions) { 6 } else { 20 }, |public, hand, two| {
        if two {
            let was = ask(&today, public, hand);
            for k in 0..6 {
                let says = alone[k].says(public, hand, &was, &[]);
                assert_eq!(says, beside[k].says(public, hand, &was, &[]), "{k}");
                said[k] += usize::from(says.is_some());
            }
        }
    });
    println!("moves of six advisers: {said:?}");
    assert!(said.iter().all(|&n| n > 0), "{said:?}");
}

/// The form `least`: whatever all of them pick is its answer too, it has more of them than `agree` has, and nobody who was asked has its move behind.
#[test]
fn on_the_river_it_is_worked_out_what_the_play_outs_say() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let today = searcher(&ours);
    let words = |more: &[(&str, &str)]| advisers(&ours, &[&second, &third], &[&[("form", "mean")], more].concat());
    let (dice, exact) = (today.advised_by(words(&[])), today.advised_by(words(&[("exact", "on")])));
    // Several advisers that look in one place say what each says by itself.
    let shared = Arc::new(PlayOuts::default());
    let beside = Arc::new(Adviser::new(words(&[("exact", "on")]).words().clone(), them(&ours), vec![them(&second), them(&third)], Arc::new(ours.game().menus().clone())).sharing(shared));
    let (mut rivers, mut squares, mut count, mut alike, mut other) = (0, 0.0, 0, 0, 0);
    play(&exact, 7_300, if cfg!(debug_assertions) { 12 } else { 60 }, |public, hand, two| {
        let (was, p) = (ask(&today, public, hand), ask(&exact, public, hand));
        if !two || public.street() != Street::River {
            return assert_eq!(p, ask(&dice, public, hand), "before the river, and with three in, it is played out as before");
        }
        rivers += 1;
        let says = words(&[("exact", "on")]).says(public, hand, &was, &[]);
        assert_eq!(says, beside.says(public, hand, &was, &[]));
        // At our first move of the round; after a move of theirs that the thinking hardly makes, our file plays the round out.
        if !public.history().iter().any(|m| m.street == Street::River && Some(m.seat as usize) == public.current_player()) {
            assert_eq!(p.as_slice(), says.map_or(was.clone(), |a| { let mut q = ActionProbs::new(); q.push(a, 1.0); q }).as_slice());
        }
        let mut own = ActionProbs::new();
        ours.action_probs(public, hand, &mut own);
        let moves: Vec<Action> = own.as_slice().iter().chain(was.as_slice()).map(|x| x.0).fold(Vec::new(), |mut all, a| { if !all.contains(&a) { all.push(a) } all });
        for (k, file) in [&ours, &second, &third].into_iter().enumerate() {
            let its = them(file);
            let found = worked_out(public, hand, &*ours, &its, &moves);
            let Some(mut draws) = Draws::new(public, hand, &*ours, &its, &moves, 31 + k as u64) else { assert!(found.is_none()); continue };
            let (found, every) = (found.expect("the play-outs found somebody"), (0..moves.len()).collect::<Vec<_>>());
            draws.more(if cfg!(debug_assertions) { 300 } else { 3_000 }, &every).unwrap();
            for m in every {
                // Against a mix of nothing at all: what the move itself pays. The dealt hands also leave out the cards of those who folded, which the sums don't: a few hundredths of a blind.
                let ((a, none), (b, error)) = (found.ahead(m, &[]), draws.ahead(m, &[]));
                assert_eq!(none, 0.0);
                assert!((a - b).abs() < 5.0 * error + 0.1, "{}: {a} worked out, {b} ± {error} played out", moves[m]);
                squares += ((a - b) / (error + 0.02)).powi(2);
                count += 1;
            }
        }
        match (says, words(&[]).says(public, hand, &was, &[])) {
            (Some(a), Some(b)) => if a == b { alike += 1 } else { other += 1 },
            _ => {}
        }
    });
    println!("{rivers} decisions, {count} figures, {:.2} errors apart; the same move {alike} times, another one {other} times", (squares / count as f64).sqrt());
    assert!(rivers > 5 && count > 30 && squares / (count as f64) < 1.7 && alike > 3 * other);
}

#[test]
fn the_smallest_lead_counts_and_nobody_may_be_against_it() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let today = searcher(&ours);
    let (pair, all) = (adviser(&ours, &second, &[]), advisers(&ours, &[&second, &third], &[]));
    let (two, three) = (adviser(&ours, &second, &[("form", "least")]), advisers(&ours, &[&second, &third], &[("form", "least")]));
    let braked = advisers(&ours, &[&second, &third], &[("form", "least"), ("least", "0.2")]);
    let bot = today.advised_by(Arc::clone(&three));
    let (mut agreed, mut of_two, mut of_three, mut held) = (0, 0, 0, 0);
    play(&bot, 4_900, if cfg!(debug_assertions) { 12 } else { 40 }, |public, hand, heads_up| {
        let was = ask(&today, public, hand);
        let now = ask(&bot, public, hand);
        if !heads_up {
            assert_eq!(now, was, "nobody is asked before the flop or with three and more in");
            return;
        }
        let (least, least_of_two) = (three.says(public, hand, &was, &[]), two.says(public, hand, &was, &[]));
        // A move that everybody likes best has the largest lead with everybody, so also the largest smallest one.
        for (agree, least) in [(pair.says(public, hand, &was, &[]), least_of_two), (all.says(public, hand, &was, &[]), least)] {
            if let Some(a) = agree {
                assert_eq!(least, Some(a));
                agreed += 1;
            }
        }
        of_two += usize::from(least_of_two.is_some());
        let mut own = ActionProbs::new();
        ours.action_probs(public, hand, &mut own);
        if let Some(a) = braked.says(public, hand, &was, &[]) {
            assert!(own.prob(a) >= 0.2 && !all_in(public, a), "{a} {own:?}");
            held += 1;
        }
        let Some(action) = least else { return };
        assert!(least_of_two.is_some() && !all_in(public, action), "a third file only ever takes away: {action}");
        assert_ne!(three.says(public, hand, &was, &[action]), Some(action), "a bet that only the thinking has is nobody's advice");
        of_three += 1;
        // By many other draws none of them has it far behind today's mix.
        let moves: Vec<Action> = own.as_slice().iter().chain(was.as_slice()).map(|x| x.0).chain([action]).fold(Vec::new(), |mut all, a| { if !all.contains(&a) { all.push(a) } all });
        let mine = moves.iter().position(|&a| a == action).unwrap();
        for file in [&ours, &second, &third] {
            let (lead, error) = on_average(public, hand, &ours, &[file], &moves, &was, 77 + of_three as u64)[mine];
            assert!(lead > -5.0 * error - 0.7, "{action}: {lead} ± {error}");
        }
    });
    println!("{agreed} moves that all of them pick, {of_two} by the smallest lead of two, {of_three} of three, {held} with the brake");
    assert!(agreed > 0 && of_two > of_three && of_three > 0 && held > 0);
}

#[test]
fn the_word_changes_nothing_where_it_has_nothing_to_say() {
    let (ours, second) = (file(5), file(6));
    let today = searcher(&ours);
    // Nobody is ever ahead by so many errors but where a move is ahead on every draw; and one that is asked on the river alone.
    let (deaf, river) = (today.advised_by(adviser(&ours, &second, &[("least", "0.5"), ("lead", "10")])), today.advised_by(adviser(&ours, &second, &[("streets", "river")])));
    let (mut same, mut early) = (0, 0);
    play(&today, 1_900, if cfg!(debug_assertions) { 12 } else { 40 }, |public, hand, two| {
        let was = ask(&today, public, hand);
        same += usize::from(two && ask(&deaf, public, hand) == was);
        if public.street() != Street::River {
            assert_eq!(ask(&river, public, hand), was);
            early += usize::from(two);
        }
    });
    assert!(same > 15 && early > 10, "{same} {early}");
}

/// After an agreed move that the solve makes with less than [`KNOWN`] the file plays the rest of the round, unless both files agree on something once more.
#[test]
fn after_a_move_that_the_thinking_does_not_know_the_file_plays_the_round_out() {
    let (ours, second) = (file(5), file(6));
    let today = searcher(&ours);
    let bot = today.advised_by(adviser(&ours, &second, &[("least", "0"), ("lead", "0")]));
    // Among the thinking's own moves it never comes to that: the solve goes on knowing the hand, and where nothing is said its mix stands.
    let own = today.advised_by(adviser(&ours, &second, &[("lead", "0"), ("among", "0.01")]));
    let (mut picked, mut kept) = (0, 0);
    pressed(&own, 2_900, if cfg!(debug_assertions) { 20 } else { 40 }, |public, hand, two| {
        if two {
            let (p, was) = (ask(&own, public, hand), ask(&today, public, hand));
            if p == was {
                kept += 1;
            } else {
                assert!(p.as_slice().len() == 1 && was.prob(p.as_slice()[0].0) >= KNOWN, "{p:?} {was:?}");
                picked += 1;
            }
        }
        false
    });
    println!("{picked} times one of the thinking's own moves, {kept} times its mix");
    assert!(picked > 3 && kept > 3);
    let mut made: HashMap<String, bool> = HashMap::new();
    let (mut strayed, mut files) = (0, 0);
    pressed(&bot, 2_900, if cfg!(debug_assertions) { 40 } else { 80 }, |public, hand, two| {
        if !two {
            return false;
        }
        let me = public.current_player().unwrap();
        let key = format!("{me}{hand:?}{:?}{}", public.board(), public.street() as u8);
        let (p, was) = (ask(&bot, public, hand), ask(&today, public, hand));
        if made.get(&key).copied().unwrap_or(false) {
            strayed += 1;
            let own = ask(&*ours, public, hand);
            files += usize::from(p == own);
            assert!(p == own || p.as_slice().len() == 1, "{p:?} {own:?}");
        }
        let [(action, _)] = p.as_slice()[..] else { return false };
        let unknown = was.prob(action) < KNOWN;
        *made.entry(key).or_default() |= unknown;
        unknown
    });
    println!("{strayed} decisions after one, {files} of them the file's");
    assert!(strayed > 3 && files > 0);
}

/// Somebody who knows what the others hold on the river.
struct Knows;

impl Helper for Knows {
    fn knows(&self, at: &PublicState<'_>) -> bool {
        at.street() == Street::River
    }
    fn hands(&self, _: &State, _: usize, _: usize) -> Vec<f64> {
        vec![1.0; NUM_COMBOS]
    }
}

#[test]
fn it_rests_where_a_helper_knows_the_hands() {
    let (ours, second) = (file(5), file(6));
    let today = Arc::new(searcher(&ours));
    let bot = Arc::new(today.advised_by(adviser(&ours, &second, &[("lead", "0")])));
    let (helped, plain) = (bot.helped_by(Arc::new(Knows)), today.helped_by(Arc::new(Knows)));
    let (mut river, mut before) = (0, 0);
    play(&*today, 3_900, if cfg!(debug_assertions) { 12 } else { 40 }, |public, hand, two| {
        if !two {
            return;
        }
        if public.street() == Street::River {
            assert_eq!(ask(&helped, public, hand), ask(&plain, public, hand));
            river += 1;
        } else {
            assert_eq!(ask(&helped, public, hand), ask(&*bot, public, hand));
            before += usize::from(ask(&*bot, public, hand) != ask(&*today, public, hand));
        }
    });
    assert!(river > 3 && before > 0, "{river} {before}");
}

#[test]
fn the_name_is_read_and_wrong_ones_refused() {
    let named = |words: &str| Named::parse(&format!("{words}@blueprint:x?tables=y"));
    assert_eq!(named(THINKS).unwrap().adviser, None);
    let its = named(&format!("{THINKS}&adviser-plays=2000&adviser=second.bps?tables=cards&adviser-least=0.01")).unwrap().adviser.unwrap();
    assert_eq!((its.file.as_str(), its.cards.as_str(), its.plays, its.least), ("second.bps", "cards", 2000, 0.01));
    let its = named(&format!("{THINKS}&adviser=b?tables=c&adviser-and=d?tables=e&adviser-form=mean&adviser-and=f?tables=g")).unwrap().adviser.unwrap();
    assert_eq!((its.and, its.form), (vec![("d".into(), "e".into()), ("f".into(), "g".into())], Form::Mean));
    for wrong in ["&adviser=a?tables=b&adviser-among=2", "&adviser=a?tables=b&adviser-exact=2", "&adviser-and=a?tables=b", "&adviser=a?tables=b&adviser-and=c", "&adviser=a?tables=b&adviser-form=most", "&adviser=second.bps", "&adviser-plays=1000", "&adviser=a?tables=b&adviser-plays=1", "&adviser=a?tables=b&adviser-what=1", "&adviser=a?tables=b&menu=six-lean", "&adviser=a?tables=b&adviser=a?tables=b"] {
        assert!(named(&format!("{THINKS}{wrong}")).is_err(), "{wrong}");
    }
    // The thinking with three or more in and the advisers there: one or the other.
    for (many, fine) in [("", true), ("&adviser-many=off", true), ("&adviser-many=on", false), ("&adviser-many=only", false)] {
        for (thinks, refused) in [("", false), ("&many=6/6", !fine)] {
            assert_eq!(named(&format!("{THINKS}{thinks}&adviser=a?tables=b{many}")).is_err(), refused, "{thinks} {many}");
        }
    }
    // Only a council can be open or shut, so a searcher by itself is refused with the word.
    for (when, fine) in [("", true), ("&adviser-when=always", true), ("&adviser-when=shut", false)] {
        let name = format!("over:{THINKS}&adviser=second.bps?tables=cards{when}@blueprint:x?tables=y");
        assert_eq!(search::agents::needs_no_council(&name).is_ok(), fine, "{when}");
    }
    let [left_out, always] = ["", "&adviser-when=always"].map(|when| named(&format!("{THINKS}&adviser=a?tables=b{when}")).unwrap().adviser);
    assert_eq!(left_out, always);
}

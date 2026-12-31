//! Leaning on several files (`search::lean`, `lean=` in an `over:` name): where nobody leans it is today's searcher to the last digit, the rows are those of somebody who is one of the
//! files, a solve that leans all the way finds the best answer to that player, and the same question always has the same answer.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver as _};
use lbr::{ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Config, State};
use search::adviser::Them;
use search::cards::{blocked, card_mask, combo_cards, eval_card};
use search::lean::{Lean, Words, FLOOR, LEAST};
use search::over::{Helper, Named, Over};
use search::quality::rest::{Asked, Attack, Hands, Moves, Rest};
use search::real::{config, rebuild};
use search::six::Limit;
use search::street::{Kind, StreetTree};
use search::table::TableRanges;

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

fn searcher(file: &Arc<File>, words: &str) -> Over<File> {
    let named = Named::parse(&format!("{words}@x")).unwrap();
    let over = Over::new(Arc::clone(file), Arc::new(file.game().menus().clone()), named.settings, Limit::default(), named.turn).unwrap();
    over.guessing(named.guess).unwrap().staying(named.near).read_by(file.clone()).looking_on(file.clone())
}

fn them(file: &Arc<File>) -> Them {
    Them { plays: file.clone(), reads: Some(file.clone()) }
}

/// Our own file and all of `others`.
fn leaning(ours: &Arc<File>, others: &[&Arc<File>], share: f64, words: &[(&str, &str)]) -> Arc<Lean> {
    let mut its = Words::parse(&share.to_string()).unwrap();
    others.iter().for_each(|_| its.read("on", "another?tables=cards").unwrap());
    words.iter().for_each(|(k, v)| its.read(k, v).unwrap());
    Arc::new(Lean::new(its, them(ours), others.iter().map(|x| them(x)).collect()))
}

fn ask(bot: &dyn Strategy, public: &PublicState<'_>, hand: [Card; 2]) -> ActionProbs {
    let mut p = ActionProbs::new();
    bot.action_probs(public, hand, &mut p);
    p
}

/// Hands of four played by `bot` from the flop on; two see it, in every fourth hand three. `each` sees every decision, and whether two are in.
fn play(bot: &dyn Strategy, from: u64, deals: u64, mut each: impl FnMut(&State, [Card; 2], bool)) {
    let config = Config::new(&[2_000; PLAYERS], 50, 100, 0, 0).unwrap();
    let mut rng = Rng::new(from);
    for deal in 0..deals {
        let (mut state, mut began) = (State::from_seed(&config, from + deal), 0);
        while let Some(seat) = state.current_player() {
            let public = PublicState::new(&state);
            if public.history().last().is_none_or(|m| m.street != state.street()) {
                began = state.active_mask().count_ones();
            }
            each(&state, state.hole_cards(seat), began == 2 && state.street() != Street::Preflop);
            let p = ask(bot, &public, state.hole_cards(seat));
            assert!((p.total() - 1.0).abs() < 1e-6);
            let first = match state.street() {
                Street::Preflop if state.legal_actions().check => Some(Action::Check),
                Street::Preflop if state.history().len() < 2 - usize::from(deal % 4 == 0) => Some(Action::Fold),
                Street::Preflop => Some(Action::Call),
                _ => None,
            };
            state.apply(first.unwrap_or_else(|| p.sample(rng.next_f64()).unwrap())).unwrap();
        }
    }
}

const DEALS: u64 = if cfg!(debug_assertions) { 12 } else { 40 };

#[test]
fn it_leans_on_the_streets_it_names_and_nowhere_else() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let today = Arc::new(searcher(&ours, THINKS));
    let bot = |share, words: &[(&str, &str)]| searcher(&ours, THINKS).leaning(leaning(&ours, &[&second, &third], share, words));
    let river = Arc::new(bot(0.5, &[]));
    let (both, alone, free) = (bot(0.5, &[("streets", "turn+river")]), river.beside(None), bot(0.5, &[("known", "0")]));
    let flop = bot(0.5, &[("streets", "flop")]);
    let (mut flops, mut turns, mut rivers, mut brakes) = ((0, 0), (0, 0), (0, 0), 0);
    play(&*river, 900, DEALS, |state, hand, two| {
        let public = PublicState::new(state);
        let (was, p) = (ask(&*today, &public, hand), ask(&*river, &public, hand));
        assert_eq!(p, ask(&alone, &public, hand), "side by side as alone, and asked again as before");
        match state.street() {
            Street::River if two => {
                rivers = (rivers.0 + 1, rivers.1 + usize::from(p != was));
                brakes += usize::from(ask(&free, &public, hand) != p);
            }
            Street::Turn if two => {
                assert_eq!(p, was);
                if turns.0 < 8 {
                    turns = (turns.0 + 1, turns.1 + usize::from(ask(&both, &public, hand) != was));
                }
            }
            at => {
                assert_eq!(p, was);
                assert_eq!(ask(&both, &public, hand), was);
                if !two || at == Street::Flop && flops.0 < 12 {
                    let leans = ask(&flop, &public, hand);
                    if two {
                        flops = (flops.0 + 1, flops.1 + usize::from(leans != was));
                    } else {
                        assert_eq!(leans, was, "before the flop and with three in nobody leans");
                    }
                }
            }
        }
    });
    println!("flop {flops:?}, turn {turns:?}, river {rivers:?}, the brake in {brakes}");
    assert!(flops.1 * 2 > flops.0 && flops.0 > 3 && turns.1 * 2 > turns.0 && turns.0 > 3 && rivers.1 * 2 > rivers.0 && rivers.0 > 3 && brakes > 0);
}

/// Somebody who knows what the others hold on the river, or is only sure of something there.
struct Knows(bool);

impl Helper for Knows {
    fn knows(&self, at: &PublicState<'_>) -> bool {
        self.0 && at.street() == Street::River
    }
    fn sure(&self, at: &PublicState<'_>) -> bool {
        at.street() == Street::River
    }
    fn hands(&self, _: &State, _: usize, _: usize) -> Vec<f64> {
        vec![1.0; NUM_COMBOS]
    }
}

#[test]
fn it_rests_where_a_helper_knows_the_hands() {
    let (ours, second) = (file(5), file(6));
    let today = Arc::new(searcher(&ours, THINKS));
    let bot = |when| Arc::new(searcher(&ours, THINKS).leaning(leaning(&ours, &[&second], 0.5, &[("when", when)])));
    let (always, shut) = (bot("always"), bot("shut"));
    let helped = |bot: &Arc<Over<File>>, knows| bot.helped_by(Arc::new(Knows(knows)));
    let (known, sure, resting, plain) = (helped(&always, true), helped(&always, false), helped(&shut, false), helped(&today, true));
    let mut river = 0;
    play(&*today, 3_900, DEALS, |state, hand, two| {
        let public = PublicState::new(state);
        if !two {
            return;
        }
        let (leans, was) = (ask(&*always, &public, hand), ask(&*today, &public, hand));
        assert_eq!(leans, ask(&*shut, &public, hand), "with no council the two are the same");
        if state.street() == Street::River {
            assert_eq!(ask(&known, &public, hand), ask(&plain, &public, hand));
            assert_eq!(ask(&sure, &public, hand), leans);
            assert_eq!(ask(&resting, &public, hand), was);
            river += usize::from(leans != was);
        } else {
            for bot in [&known, &sure, &resting] {
                assert_eq!(ask(bot, &public, hand), was);
            }
        }
    });
    assert!(river > 3, "{river}");
}

/// The first decision of every river of two that `bot` gets to.
fn rivers(bot: &dyn Strategy, from: u64) -> Vec<State> {
    starts(bot, from, Street::River)
}

/// The same of any street after the first.
fn starts(bot: &dyn Strategy, from: u64, street: Street) -> Vec<State> {
    let mut out = Vec::new();
    play(bot, from, 3 * DEALS, |state, _, two| {
        if two && state.street() == street && state.history().last().is_some_and(|m| m.street != street) {
            out.push(state.clone());
        }
    });
    out
}

/// The hands that go with this board, by number and by cards.
fn holdings(board: &[Card]) -> (Vec<usize>, Vec<[Card; 2]>) {
    let mask = card_mask(board);
    let combos: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).collect();
    let list = combos.iter().map(|&c| combo_cards(c)).collect();
    (combos, list)
}

/// Somebody who drew one of the files before the hand and plays it to the end, by a whole hand's moves: every file that brings any hand to the river at `start` counts the same there.
struct OneOf<'a> {
    files: Vec<&'a Arc<File>>,
    seat: usize,
    /// One over the number of hands that each file brings to the river, 0 for a file that brings none.
    each: Vec<f64>,
}

impl<'a> OneOf<'a> {
    fn new(files: Vec<&'a Arc<File>>, start: &State, seat: usize) -> OneOf<'a> {
        let mut out = OneOf { each: vec![1.0; files.len()], files, seat };
        let came: Vec<Vec<f64>> = holdings(start.board()).1.iter().map(|&h| out.came(&PublicState::new(start), h)).collect();
        out.each = (0..out.files.len()).map(|i| came.iter().map(|x| x[i]).sum::<f64>()).map(|all| if all > 1e-9 { 1.0 / all } else { 0.0 }).collect();
        out
    }

    /// How often each file has played `hand` up to here.
    fn came(&self, public: &PublicState<'_>, hand: [Card; 2]) -> Vec<f64> {
        let mut state = rebuild(&config(public), &[], public.board());
        let mut out = self.each.clone();
        for m in public.history() {
            if m.seat as usize == self.seat {
                for (x, file) in out.iter_mut().zip(&self.files) {
                    *x *= ask(&***file, &PublicState::new(&state), hand).prob(m.action);
                }
            }
            state.apply(m.action).unwrap();
        }
        out
    }

    /// The hands he brings to `start`.
    fn hands(&self, start: &State, list: &[[Card; 2]]) -> Vec<f64> {
        list.iter().map(|&h| self.came(&PublicState::new(start), h).iter().sum()).collect()
    }
}

impl Strategy for OneOf<'_> {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        let came = self.came(public, hand);
        let all: f64 = came.iter().sum();
        let mut sum: Vec<(Action, f64)> = Vec::new();
        for (i, (x, file)) in came.iter().zip(&self.files).enumerate() {
            // A hand that no file brings here: each that brings any says the same.
            let x = if all > 0.0 { x / all } else { f64::from(u8::from(self.each[i] > 0.0)) / self.each.iter().filter(|e| **e > 0.0).count() as f64 };
            for &(a, p) in ask(&***file, public, hand).as_slice() {
                match sum.iter_mut().find(|s| s.0 == a) {
                    Some(s) => s.1 += x * p,
                    None => sum.push((a, x * p)),
                }
            }
        }
        sum.iter().for_each(|&(a, p)| out.push(a, p));
    }
}

#[test]
fn the_rows_are_those_of_somebody_who_is_one_of_the_files() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let lean = leaning(&ours, &[&second, &third], 0.5, &[]);
    let (mut nodes, mut told, mut on_flops) = (0, 0, 0);
    let flops = starts(&*ours, 1_950, Street::Flop);
    for start in rivers(&*ours, 1_900).iter().take(8).chain(flops.iter().take(3)) {
        let public = PublicState::new(start);
        let tree = StreetTree::build(start, ours.game().menus(), &[]);
        let (all, list) = holdings(start.board());
        let before = nodes;
        for player in 0..2 {
            let seat = tree.seats[player];
            let one = OneOf::new(vec![&ours, &second, &third], start, seat);
            let hands = lean.hands(&public, seat, None).unwrap();
            if one.each.iter().all(|&e| e == 0.0) {
                // The script of [`play`] made him call where no file ever does. The files' readers have a word for that, his moves by hand haven't.
                continue;
            }
            // Half today's guess, here all hands alike, and half the mean of the files that bring any.
            let some_files = one.each.iter().filter(|e| **e > 0.0).count() as f64;
            let mixed = lean.mixed(TableRanges::uniform(PLAYERS).seat(seat), &hands);
            assert!((mixed.iter().sum::<f64>() - 1.0).abs() < 1e-9);
            for (&c, w) in all.iter().zip(one.hands(start, &list)) {
                let (his, by_hand) = (2.0 * mixed[c] - 1.0 / NUM_COMBOS as f64, w / some_files);
                assert!((his - by_hand).abs() < 1e-7, "{c}: {his} and {by_hand}");
            }
            let some: Vec<usize> = (0..list.len()).step_by(29).collect();
            let combos: Vec<usize> = some.iter().map(|&h| all[h]).collect();
            let rows = lean.rows(&tree, &[], player, &combos, &hands);
            for (node, rows) in tree.nodes.iter().zip(&rows) {
                let Kind::Decision { player: p, actions, .. } = &node.kind else {
                    assert!(rows.is_empty());
                    continue;
                };
                if *p != player {
                    assert!(rows.is_empty());
                    continue;
                }
                nodes += 1;
                for (&h, row) in some.iter().zip(rows.chunks_exact(actions.len())) {
                    let by_hand = ask(&one, &PublicState::new(&node.state), list[h]);
                    for (&a, &x) in actions.iter().zip(row) {
                        assert!((x - by_hand.prob(a)).abs() < 1e-6, "{a:?}: {x} and {}", by_hand.prob(a));
                        told += usize::from(x > 0.01 && x < 0.99);
                    }
                }
            }
        }
        if start.street() == Street::Flop {
            on_flops += nodes - before;
        }
    }
    assert!(nodes > 12 && told > 100 && on_flops > 3, "{nodes} {told} {on_flops}");
}

#[test]
fn leaning_all_the_way_is_the_best_answer_to_the_files_and_the_share_is_a_dial() {
    let (ours, second) = (file(5), file(6));
    let words = "streets=river&iters=12/12/2000&stop=0.0005&blind=0.2";
    let today = searcher(&ours, words);
    let bots: Vec<Over<File>> = [1.0, 0.5].map(|share| searcher(&ours, words).leaning(leaning(&ours, &[&second], share, &[]))).into();
    let (mut won, mut lost, mut many) = ([0.0; 5], [0.0; 5], 0);
    for start in rivers(&*ours, 2_900).iter().take(if cfg!(debug_assertions) { 2 } else { 8 }) {
        let public = PublicState::new(start);
        let tree = StreetTree::build(start, ours.game().menus(), &[]);
        let hands = Hands::on(start.board());
        for (me, him) in [(0, 1), (1, 0)].map(|x| (tree.seats[x.0], tree.seats[x.1])) {
            let one = OneOf::new(vec![&ours, &second], start, him);
            let mine = OneOf::new(vec![&ours], start, me).hands(start, &hands.list);
            let theirs = one.hands(start, &hands.list);
            let (file, other, plain, whole, half) = (Asked(&*ours), Asked(&*second), Asked(&today), Asked(&bots[0]), Asked(&bots[1]));
            let ways: [&dyn Moves; 5] = [&file, &other, &plain, &whole, &half];
            let Some(worked) = (Rest { hands: &hands, me, ways: &ways, them: &Asked(&one), pairs: &[], rare: 0.0 }).work(start, &mine, &theirs) else { continue };
            let values = &worked.values;
            // Nobody wins more from them than the one who leans on them all the way.
            for (w, x) in values.iter().enumerate() {
                assert!(values[3] > x - 0.005 * public.pot() as f64, "{w}: {values:?} with {} in the pot", public.pot());
            }
            // What somebody who knows a way of playing wins from it.
            let meets: f64 = hands.meets(&mine).iter().sum();
            for (w, way) in ways.iter().enumerate() {
                let all: f64 = Attack { hands: &hands, me, way: *way, file: &file, rare: 0.0, extra: &[], only: None }.work(start, &mine).iter().sum();
                won[w] += values[w] / public.pot() as f64;
                lost[w] += all / meets / public.pot() as f64;
            }
            many += 1;
        }
    }
    println!("{many} rivers, in shares of the pot: from the files {won:?}, an attacker {lost:?}");
    assert!(many > 2 && won[3] > won[4] && won[4] > won[2], "{won:?}");
    assert!(lost[3] > lost[4] && lost[4] > lost[2], "{lost:?}");
}

/// The chance of `m`'s kind of move by hand, as `file` plays: the slow way, one hand after the other.
fn kind_of(file: &File, public: &PublicState<'_>, hand: [Card; 2], action: Action) -> f64 {
    let raises = |a: Action| matches!(a, Action::RaiseTo(_));
    ask(file, public, hand).as_slice().iter().filter(|x| x.0 == action || raises(x.0) && raises(action)).map(|x| x.1).sum()
}

#[test]
fn each_file_counts_by_how_likely_his_moves_are_by_it() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let files = [&ours, &second, &third];
    let bot = |words: &[(&str, &str)]| leaning(&ours, &[&second, &third], 0.5, words);
    let (same, hand, notes) = (bot(&[]), bot(&[("weigh", "hand")]), bot(&[("weigh", "notes")]));
    let mut apart = 0;
    for start in rivers(&*ours, 4_900).iter().chain(&starts(&*ours, 4_950, Street::Turn)).take(12) {
        let public = PublicState::new(start);
        for seat in (0..PLAYERS).filter(|&s| !public.is_folded(s)) {
            // By hand: every hand that he can hold weighs the same before the first card, and each file's player keeps what it would have come with.
            let by_hand = files.map(|file| {
                let mut state = rebuild(&config(&public), &[], public.board());
                let (mut range, mut sum) = (vec![1.0; NUM_COMBOS], 0.0);
                for m in public.history() {
                    if m.seat as usize == seat {
                        let free = holdings(state.board()).0;
                        let all: f64 = free.iter().map(|&c| range[c]).sum();
                        let mut next = vec![0.0; NUM_COMBOS];
                        free.iter().for_each(|&c| next[c] = range[c] * kind_of(file, &PublicState::new(&state), combo_cards(c), m.action).max(LEAST));
                        range = next;
                        sum += (range.iter().sum::<f64>() / all).ln();
                    }
                    state.apply(m.action).unwrap();
                }
                sum
            });
            let says = same.likely(&public, seat);
            assert!(says.iter().zip(by_hand).all(|(a, b)| (a - b).abs() < 1e-6), "{says:?} and {by_hand:?}");
            let Some(counts) = hand.hands(&public, seat, None).map(|h| h.counts()) else { continue };
            assert_eq!(notes.hands(&public, seat, None).unwrap().counts(), counts, "a stranger's hand is all there is");
            assert!(same.hands(&public, seat, None).unwrap().counts().iter().all(|x| x.1 == 1.0));
            let n = counts.len() as f64;
            assert!((counts.iter().map(|x| x.1).sum::<f64>() - n).abs() < 1e-9 && counts.iter().all(|x| x.1 >= FLOOR), "{counts:?}");
            let all: f64 = counts.iter().map(|x| by_hand[x.0].exp()).sum();
            for &(i, much) in &counts {
                assert!((much - FLOOR - (1.0 - FLOOR) * n * by_hand[i].exp() / all).abs() < 1e-5, "{counts:?} for {by_hand:?}");
            }
            apart += usize::from(counts.iter().any(|x| (x.1 - 1.0).abs() > 0.05));
            // However sure his earlier hands are, the others keep their floor, and it is what `only:` says.
            for &(k, _) in &counts {
                let before: Vec<f64> = (0..3).map(|i| if i == k { 0.0 } else { -5_000.0 }).collect();
                let only = bot(&[("weigh", &format!("only:{k}"))]).hands(&public, seat, None).unwrap().counts();
                assert_eq!(notes.hands(&public, seat, Some(&before)).unwrap().counts(), only);
                assert!(only.iter().all(|x| x.0 == k || x.1 == FLOOR));
            }
        }
    }
    assert!(apart > 6, "{apart}");
}

#[test]
fn a_searcher_weighs_the_files_where_it_leans_and_nowhere_else() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let bot = |words: &[(&str, &str)]| Arc::new(searcher(&ours, THINKS).leaning(leaning(&ours, &[&second, &third], 0.5, words)));
    let (same, hand, level, notes) = (bot(&[]), bot(&[("weigh", "hand")]), bot(&[("weigh", "hand"), ("floor", "1")]), bot(&[("weigh", "notes")]));
    // For whoever sits there his earlier hands speak for the third file, or for nobody.
    let met = |x: Option<Vec<f64>>| Arc::new(vec![x; PLAYERS]);
    let (sure, strangers, only) = (notes.having_met(met(Some(vec![-900.0, -900.0, 0.0]))), notes.having_met(met(None)), bot(&[("weigh", "only:2")]));
    let (mut river, mut other) = (0, [0; 2]);
    play(&*same, 5_900, DEALS, |state, cards, two| {
        let public = PublicState::new(state);
        let p = ask(&*same, &public, cards);
        assert_eq!(p, ask(&*level, &public, cards), "a floor of 1 leaves all alike");
        let weighed = ask(&*hand, &public, cards);
        assert_eq!(weighed, ask(&*notes, &public, cards));
        assert_eq!(weighed, ask(&strangers, &public, cards));
        let his = ask(&sure, &public, cards);
        // Where the hand itself leaves out the third file, there is nothing to be sure of.
        if two && state.street() == Street::River {
            assert_eq!(his, ask(&*only, &public, cards));
            river += 1;
            other = [other[0] + usize::from(weighed != p), other[1] + usize::from(his != p)];
        } else {
            assert!(weighed == p && his == p);
        }
    });
    println!("{river} decisions on the river, other by the hand and by the notes {other:?}");
    assert!(river > 3 && other[0] > 1 && other[1] > 1);
}

#[test]
fn the_name_is_read_and_wrong_ones_refused() {
    let named = |words: &str| Named::parse(&format!("{THINKS}{words}@blueprint:x?tables=y"));
    assert_eq!(named("").unwrap().lean, None);
    let its = named("&lean-known=0&lean=0.25&lean-on=second.bps?tables=cards&lean-streets=turn+river&lean-on=third.bps?tables=k10").unwrap().lean.unwrap();
    assert_eq!((its.share, its.streets, its.known, its.shut_only), (0.25, [false, true, true], Some(0.0), false));
    assert_eq!(its.on, vec![("second.bps".to_string(), "cards".to_string()), ("third.bps".into(), "k10".into())]);
    assert_eq!(named("&lean=0.5&lean-streets=flop+turn+river").unwrap().lean.unwrap().streets, [true; 3]);
    for (street, words) in [("flop", "streets=turn+river"), ("turn", "streets=river")] {
        assert!(Named::parse(&format!("{words}&iters=12/12/12&stop=0.001&lean=0.5@x")).is_ok());
        assert!(Named::parse(&format!("{words}&iters=12/12/12&stop=0.001&lean=0.5&lean-streets={street}@x")).is_err(), "{street} isn't searched");
    }
    // It goes with a brake and with an adviser, not with another way to stay near the file on the same street.
    assert!(named("&lean=0.5&adviser=a?tables=b").is_ok());
    for wrong in ["&lean=0", "&lean=2", "&lean-on=a?tables=b", "&lean=0.5&lean=0.5", "&lean=0.5&lean-on=a", "&lean=0.5&lean-streets=river+flop", "&lean=0.5&lean-what=1", "&lean=0.5&menu=six-lean", "&lean-weigh=hand", "&lean=0.5&lean-weigh=me", "&lean=0.5&lean-floor=2"] {
        assert!(named(wrong).is_err(), "{wrong}");
    }
    // Only a council can be open or shut, so a searcher by itself is refused with the word.
    // And only a chair beside a council keeps notes.
    for (when, fine) in [("", true), ("&lean-when=always", true), ("&lean-when=shut", false), ("&lean-weigh=same", true), ("&lean-weigh=hand&lean-floor=0.5", true), ("&lean-weigh=notes", false)] {
        let name = format!("over:{THINKS}&lean=0.5&lean-on=second.bps?tables=cards{when}@blueprint:x?tables=y");
        assert_eq!(search::agents::needs_no_council(&name).is_ok(), fine, "{when}");
    }
}

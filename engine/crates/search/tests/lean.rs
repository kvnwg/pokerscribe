//! Leaning on several files (`search::lean`, `lean=` in an `over:` name): where nobody leans it is today's searcher to the last digit, the rows are those of somebody who is one of the
//! files, a solve that leans all the way finds the best answer to that player, and the same question always has the same answer.

use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, Card, Menus, Size, Street, TableGame, TableMenus};
use blueprint::{StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Rng, Sampling, Solver as _};
use lbr::{ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Config, State};
use search::adviser::{all_in, Them};
use search::cards::{blocked, card_mask, combo_cards, eval_card};
use search::lean::{Later, Lean, Words};
use search::live::{AsFiles, GoesOn, How, LeafWorker as _};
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
    file_on(seed, vec![vec![Pot(0.5), Pot(1.0), AllIn], vec![AllIn]])
}

/// The same with other bets on the flop and the turn.
fn file_on(seed: u64, bets: Vec<Vec<Size>>) -> Arc<File> {
    file_with(seed, bets, vec![vec![Size::Pot(0.5), Size::AllIn], vec![Size::AllIn]])
}

/// The same with other bets on the river too.
fn file_with(seed: u64, bets: Vec<Vec<Size>>, river: Vec<Vec<Size>>) -> Arc<File> {
    use Size::*;
    let menus = TableMenus::from_menus(&Menus { streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], bets.clone(), bets, river], limp: true });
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
    let files = its.ends.iter().any(|x| matches!(x, Later::Files | Later::Hand));
    let lean = Lean::new(its, them(ours), others.iter().map(|x| them(x)).collect());
    Arc::new(if files { lean.going_on_by(others.iter().map(|x| Arc::clone(x) as Arc<dyn GoesOn + Send + Sync>).collect()) } else { lean })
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
    // Whoever also goes on from the round's end as our file does plays the turn otherwise, and the river, which ends with the hand, as before.
    let (ends, last) = (bot(0.5, &[("streets", "turn+river"), ("ends", "on")]), bot(0.5, &[("ends", "on")]));
    let (mut flops, mut turns, mut rivers, mut brakes, mut on) = ((0, 0), (0, 0), (0, 0), 0, 0);
    play(&*river, 900, DEALS, |state, hand, two| {
        let public = PublicState::new(state);
        let (was, p) = (ask(&*today, &public, hand), ask(&*river, &public, hand));
        assert_eq!(p, ask(&alone, &public, hand), "side by side as alone, and asked again as before");
        match state.street() {
            Street::River if two => {
                rivers = (rivers.0 + 1, rivers.1 + usize::from(p != was));
                brakes += usize::from(ask(&free, &public, hand) != p);
                assert_eq!(ask(&last, &public, hand), p);
            }
            Street::Turn if two => {
                assert_eq!(p, was);
                if turns.0 < 8 {
                    let leans = ask(&both, &public, hand);
                    turns = (turns.0 + 1, turns.1 + usize::from(leans != was));
                    on += usize::from(ask(&ends, &public, hand) != leans);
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
    println!("flop {flops:?}, turn {turns:?} and {on} otherwise with the round's end, river {rivers:?}, the brake in {brakes}");
    assert!(on * 2 > turns.0);
    assert!(flops.1 * 2 > flops.0 && flops.0 > 3 && turns.1 * 2 > turns.0 && turns.0 > 3 && rivers.1 * 2 > rivers.0 && rivers.0 > 3 && brakes > 0);
}

/// `lean-ends=files`: the other player goes on from the end of the flop and of the turn as the file does that he is.
#[test]
fn he_goes_on_from_the_rounds_end_as_the_file_does_that_he_is() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let bot = |others: &[&Arc<File>], share: f64, ends: &str| searcher(&ours, THINKS).leaning(leaning(&ours, others, share, &[("streets", "flop+turn+river"), ("ends", ends)]));
    // All the way, and the only other file is our own once more: whichever he is, he goes on as our file does, and nothing is left for him to choose.
    let (same, own) = (bot(&[&ours], 1.0, "files"), bot(&[&ours], 1.0, "on"));
    let (files, on, again) = (bot(&[&second, &third], 0.5, "files"), bot(&[&second, &third], 0.5, "on"), bot(&[&second, &third], 0.5, "files"));
    // The word for one round alone: the flop is then thought through as with the word for both, or as without it.
    let (flop_only, turn_only, free) = (bot(&[&second, &third], 0.5, "files:flop"), bot(&[&second, &third], 0.5, "files:turn"), bot(&[&second, &third], 0.5, "free"));
    let (mut streets, mut apart, mut farthest) = ([0; 3], [0; 3], 0.0f64);
    play(&on, 4_900, DEALS / 2, |state, hand, two| {
        let street = state.street().index();
        if !two || streets[street - 1] >= 6 {
            return;
        }
        streets[street - 1] += 1;
        let public = PublicState::new(state);
        let (a, b) = (ask(&same, &public, hand), ask(&own, &public, hand));
        farthest = a.as_slice().iter().map(|&(x, p)| (p - b.prob(x)).abs()).fold(farthest, f64::max);
        let by_files = ask(&files, &public, hand);
        assert_eq!(by_files, ask(&again, &public, hand), "the same question, the same answer");
        if state.street() == Street::Flop {
            assert_eq!(by_files, ask(&flop_only, &public, hand));
            assert_eq!(ask(&free, &public, hand), ask(&turn_only, &public, hand));
        }
        // On the river too: it ends with the hand, but our own hands there are those that our solve of the turn brings along.
        apart[street - 1] += usize::from(by_files != ask(&on, &public, hand));
    });
    println!("flop, turn and river {streets:?}, otherwise than with our own file's rest of the hand {apart:?}; our file as its own second apart by up to {farthest:.1e}");
    // A round that can't be thought through is played by our file, and nobody would hear of it. (A hand that a solve leaves out is its file's too.)
    assert_eq!(same.counts(), own.counts());
    assert!([&files, &on].iter().all(|bot| bot.counts().searched > 10 && bot.counts().left <= 2), "{:?} {:?}", files.counts(), on.counts());
    assert!(farthest < 1e-6 && streets.iter().all(|&n| n > 3) && apart[0] * 2 > streets[0] && apart[1] * 2 > streets[1], "{farthest} {streets:?} {apart:?}");
}

/// `lean-pick=`: one of the moves is made that the leaning solve mixes, never all in, and later in the hand the bot knows its own hands as without the word.
#[test]
fn of_the_moves_that_it_mixes_it_makes_one() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let bot = |pick: &[(&str, &str)]| {
        let words = [&[("streets", "flop+turn+river"), ("known", "0"), ("ends", "on:flop")], pick].concat();
        searcher(&ours, THINKS).leaning(leaning(&ours, &[&second, &third], 0.5, &words))
    };
    let (mixes, picks, turn_only) = (bot(&[]), bot(&[("pick", "0.1")]), bot(&[("pick", "0.1:turn")]));
    let (mut streets, mut picked) = ([0; 3], [0; 3]);
    play(&mixes, 5_900, DEALS / 2, |state, hand, two| {
        if !two {
            return;
        }
        let (public, at) = (PublicState::new(state), state.street().index() - 1);
        let [mix, p, late] = [&mixes, &picks, &turn_only].map(|bot| ask(bot, &public, hand));
        streets[at] += 1;
        assert_eq!(&late, if state.street() == Street::Turn { &p } else { &mix });
        if p != mix {
            picked[at] += 1;
            let &[(action, sure)] = p.as_slice() else { panic!("one move alone: {p:?}") };
            assert!(sure == 1.0 && mix.prob(action) > 0.0999 && !all_in(&public, action), "{action:?} of {mix:?}");
        }
    });
    println!("flop, turn and river {streets:?}, one of several moves was made {picked:?}");
    assert!((0..3).all(|at| streets[at] > 3 && picked[at] * 4 > streets[at]), "{streets:?} {picked:?}");
    // A solve that fails would leave the round to the file, and nobody would hear of it. What is left to it are the few hands that a solve hasn't, the same ones for both.
    let (a, b) = (mixes.counts(), picks.counts());
    assert!(a.solves == b.solves && b.searched > 10 && a.left == 2 * b.left && b.left * 10 < b.searched, "{a:?} {b:?}");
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

/// Our part of the pot at `from`, the start of the river, with `mine` in seat `me` when we go on as `ours` does and the other one with `theirs` as `his` does, if the river is `card`: all the ways in which the
/// hand can go on are followed.
fn goes_on(ours: &File, his: &File, from: &State, card: Card, me: usize, hands: [[Card; 2]; 2]) -> f64 {
    let (start, pot) = (from.committed()[me] as f64, from.pot() as f64);
    let board: Vec<Card> = from.board()[..4].iter().copied().chain([card]).collect();
    let strength = |hand: [Card; 2]| eval::eval(&hand.iter().chain(&board).map(|&c| eval_card(c)).collect::<Vec<_>>());
    let take = match strength(hands[0]).cmp(&strength(hands[1])) {
        std::cmp::Ordering::Less => 0.0,
        std::cmp::Ordering::Equal => 0.5,
        std::cmp::Ordering::Greater => 1.0,
    };
    let mut todo = vec![(rebuild(&config(&PublicState::new(from)), from.history(), &board), 1.0)];
    let mut all = 0.0;
    while let Some((state, chance)) = todo.pop() {
        let Some(seat) = state.current_player().filter(|_| !state.is_terminal()) else {
            let others_fold = (0..PLAYERS).all(|s| s == me || state.is_folded(s));
            let take = if state.is_folded(me) { 0.0 } else if others_fold { 1.0 } else { take };
            all += chance * (take * state.pot() as f64 - state.committed()[me] as f64 + start) / pot;
            continue;
        };
        let (file, hand) = if seat == me { (ours, hands[0]) } else { (his, hands[1]) };
        for &(a, p) in ask(file, &PublicState::new(&state), hand).as_slice().iter().filter(|x| x.1 > 0.0) {
            let mut next = state.clone();
            next.apply(a).unwrap();
            todo.push((next, chance * p));
        }
    }
    all
}

/// `lean-ends=hand`: how often he gets to each place of the round as each file is what the file's own moves say, and what every hand of ours gets from him after it is what comes out if all rivers and all
/// ways to go on are followed one by one.
#[test]
fn what_every_hand_gets_is_what_the_files_really_play() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let lean = leaning(&ours, &[&second, &third], 0.5, &[("streets", "flop+turn"), ("ends", "hand")]);
    let (mut places, mut ends, mut some) = (0, 0, 0);
    for start in starts(&*ours, 7_300, Street::Turn).iter().take(3) {
        let tree = StreetTree::build(start, ours.game().menus(), &[]);
        let (all, list) = holdings(start.board());
        for me in 0..2 {
            let (him, seats) = (1 - me, tree.seats);
            let one = OneOf::new(vec![&ours, &second, &third], start, seats[him]);
            if one.each.contains(&0.0) {
                continue;
            }
            let hands = lean.hands(&PublicState::new(start), seats[him]).unwrap();
            let there = lean.there(&tree, &[], him, &all, &hands);
            for (id, node) in tree.nodes.iter().enumerate() {
                places += 1;
                for h in (id % 7..list.len()).step_by(61) {
                    for (file, x) in one.came(&PublicState::new(&node.state), list[h]).iter().enumerate() {
                        assert!((there[file][id][h] - x).abs() < 1e-7, "file {file}, place {id}, hand {h}: {} and {x}", there[file][id][h]);
                    }
                }
            }
            // Every end of the round where somebody still has chips: some hands of ours against every 90th of his.
            let at: Vec<usize> = (0..tree.nodes.len()).filter(|&id| matches!(tree.nodes[id].kind, Kind::End)).collect();
            let states: Vec<&State> = at.iter().map(|&id| &tree.nodes[id].state).collect();
            let his: Vec<Vec<Vec<f64>>> = at.iter().map(|&id| there.iter().map(|x| x[id].iter().enumerate().map(|(h, &x)| if h % 90 == id % 90 { x } else { 0.0 }).collect()).collect()).collect();
            let equity = search::equity::turn_equity(start.board(), [&all, &all]);
            let others: [&dyn GoesOn; 2] = [&*second, &*third];
            let asked = AsFiles { him, files: &others, there: &his, equity: &equity };
            let (_, gets) = ours.values_by_hand(&How::parse("48/all/s8").unwrap(), start.board(), [&all, &all], &states, [1, 1], &asked).unwrap();
            for ((state, his), gets) in states.iter().zip(&his).zip(&gets) {
                let Some(gets) = gets else { continue };
                ends += 1;
                for h in [ends * 37 % list.len(), ends * 101 % list.len()] {
                    let (mut met, mut got) = (0.0, 0.0);
                    for (j, theirs) in list.iter().enumerate().filter(|x| !x.1.iter().any(|c| list[h].contains(c))) {
                        let files = [&ours, &second, &third];
                        for (file, x) in files.iter().zip(his).map(|(f, x)| (f, x[j])).filter(|x| x.1 > 0.0) {
                            let cards: Vec<Card> = (0..52).filter(|c| !start.board().contains(c) && !list[h].contains(c) && !theirs.contains(c)).collect();
                            met += x * cards.len() as f64;
                            got += x * cards.iter().map(|&c| goes_on(&ours, file, state, c, seats[me], [list[h], *theirs])).sum::<f64>();
                            some += 1;
                        }
                    }
                    if met > 0.0 {
                        assert!((gets[h] as f64 - got / met).abs() < 1e-4, "player {me}, hand {h}: {} and {}", gets[h], got / met);
                    }
                }
            }
        }
    }
    assert!(places > 20 && ends > 6 && some > 200, "{places} {ends} {some}");
}

/// The whole searcher with that word: the same question has the same answer, every round that it leans on is thought through to its end, and it is another bot than with `files`.
#[test]
fn he_is_one_of_the_files_for_the_whole_round() {
    let (ours, second, third) = (file(5), file(6), file(7));
    let bot = |share: f64, ends: &str| searcher(&ours, THINKS).leaning(leaning(&ours, &[&second, &third], share, &[("streets", "flop+turn+river"), ("ends", ends), ("known", "0")]));
    let (hand, again, files, turn_only) = (bot(0.5, "hand"), bot(0.5, "hand"), bot(0.5, "files"), bot(0.5, "hand:turn"));
    let free = bot(0.5, "free");
    let (mut streets, mut apart) = ([0; 3], [0; 3]);
    play(&hand, 4_900, DEALS / 2, |state, cards, two| {
        let street = state.street().index();
        if !two || streets[street - 1] >= 6 {
            return;
        }
        streets[street - 1] += 1;
        let public = PublicState::new(state);
        let mine = ask(&hand, &public, cards);
        assert!((mine.as_slice().iter().map(|x| x.1).sum::<f64>() - 1.0).abs() < 1e-6);
        assert_eq!(mine, ask(&again, &public, cards), "the same question, the same answer");
        if state.street() == Street::Flop {
            assert_eq!(ask(&free, &public, cards), ask(&turn_only, &public, cards));
        }
        apart[street - 1] += usize::from(mine != ask(&files, &public, cards));
    });
    println!("flop, turn and river {streets:?}, otherwise than with files {apart:?}; {:?}", hand.counts());
    assert!(hand.counts().searched > 10 && hand.counts().left <= 2, "{:?}", hand.counts());
    assert!(streets.iter().all(|&n| n > 3) && apart[0] * 2 > streets[0] && apart[1] * 2 > streets[1], "{streets:?} {apart:?}");
}

/// Never folds, and checks, calls or raises by lot, whatever it holds: a small bet, a big one, everything. No file plays like that.
struct AnyMove;

impl Strategy for AnyMove {
    fn action_probs(&self, public: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let mut moves = vec![if legal.check { Action::Check } else { Action::Call }];
        for share in legal.raise.iter().flat_map(|_| [0.3, 1.3, 1e6]) {
            let raise = legal.raise.unwrap();
            let to = Action::RaiseTo((public.max_bet() + (share * public.pot() as f64) as u32).clamp(raise.min_to, raise.max_to));
            if !moves.contains(&to) {
                moves.push(to);
            }
        }
        moves.iter().for_each(|&m| out.push(m, 1.0 / moves.len() as f64));
    }
}

/// `lean-blank=today`: where a solve that leans all the way says nothing about our hand (he made a move that no file makes with any hand), today's thinking answers, and everywhere else nothing changes.
#[test]
fn where_leaning_says_nothing_today_s_thinking_answers() {
    // Files that bet and never raise: where he raises all the same, none of them comes along.
    let never = || vec![vec![Size::Pot(0.5)], vec![]];
    let (ours, second) = (file_with(5, never(), never()), file_with(6, never(), never()));
    // One searched round at a time, so that both know our own hands alike when it starts.
    for (round, words) in [("flop", "streets=flop+river&live=4/2/s8&iters=12/12/40"), ("river", "streets=river&iters=12/12/40")] {
        let thinks = format!("{words}&stop=0.001&blind=0.2&known=0.01");
        let today = searcher(&ours, &thinks);
        let bot = |more: &[(&str, &str)]| searcher(&ours, &thinks).leaning(leaning(&ours, &[&second], 1.0, &[&[("streets", round), ("known", "0")], more].concat()));
        let (without, with) = (bot(&[]), bot(&[("blank", "today")]));
        let (mut silent, mut said, mut wrong) = (0, 0, 0);
        // Hands are played until enough of both kinds were seen.
        for from in (9_100..9_100 + DEALS * 12).step_by(5) {
            if silent > 4 && said > 4 {
                break;
            }
            play(&AnyMove, from, 5, |state, hand, two| {
                if !two || state.street().index() != (if round == "flop" { 1 } else { 3 }) {
                    return;
                }
                let public = PublicState::new(state);
                let (a, b) = (ask(&without, &public, hand), ask(&with, &public, hand));
                let (rows, first) = (a.as_slice(), a.as_slice()[0].1);
                if rows.len() > 1 && rows.iter().all(|x| x.1 == first) {
                    silent += 1;
                    // Today's thinking has the very same bets in its tree, so its answer is the one that is asked for.
                    wrong += usize::from(b != ask(&today, &public, hand));
                } else {
                    said += 1;
                    assert_eq!(a, b, "{round}: another move where the solve had one");
                }
            });
        }
        println!("{round}: {silent} decisions about which leaning said nothing, {wrong} of them not answered as today, {said} others");
        assert!(silent > 2 && said > 2 && wrong == 0, "{round}: {silent} {wrong} {said}");
    }
}

/// `lean-least=`: the moves that the leaning solve makes more rarely than that are left out, and the others share their chance as they stand to each other.
#[test]
fn rare_moves_are_left_out() {
    let (ours, second) = (file(5), file(6));
    let bot = |more: &[(&str, &str)]| searcher(&ours, "streets=river&iters=12/12/60&stop=0.001&blind=0.2&known=0.01").leaning(leaning(&ours, &[&second], 0.5, &[&[("known", "0")], more].concat()));
    let (all, some) = (bot(&[]), bot(&[("least", "0.1")]));
    let (mut seen, mut cut) = (0, 0);
    play(&all, 5_200, DEALS * 3, |state, hand, two| {
        if !two || state.street() != Street::River {
            return;
        }
        let public = PublicState::new(state);
        let (a, b) = (ask(&all, &public, hand), ask(&some, &public, hand));
        let top = a.as_slice().iter().map(|x| x.1).fold(0.0, f64::max);
        let even = a.as_slice().iter().all(|x| x.1 == top);
        let stays = |p: f64| even || p >= 0.1 || p == top;
        let left: f64 = a.as_slice().iter().map(|x| x.1).filter(|&p| stays(p)).sum();
        for &(action, p) in a.as_slice() {
            // One of the edge, to the last digits of the solve's own rounding.
            if (p - 0.1).abs() > 1e-6 {
                assert!((b.prob(action) - if stays(p) { p / left } else { 0.0 }).abs() < 1e-5, "{action:?}: {p} became {}", b.prob(action));
            }
            cut += usize::from(!stays(p) && p > 0.0);
        }
        seen += 1;
    });
    println!("{seen} river decisions, {cut} moves left out");
    assert!(seen > 6 && cut > 3, "{seen} {cut}");
}

/// `lean-share=0.25:river`: on the round that it names the bot is the one with that share, elsewhere the one with the name's own.
#[test]
fn a_round_can_have_a_share_of_its_own() {
    let (ours, second) = (file(5), file(6));
    for (round, words) in [("flop", "streets=flop+river&live=4/2/s8&iters=12/12/40"), ("river", "streets=river&iters=12/12/40")] {
        let bot = |share, more: &[(&str, &str)]| searcher(&ours, &format!("{words}&stop=0.001&blind=0.2&known=0.01")).leaning(leaning(&ours, &[&second], share, &[&[("streets", round), ("known", "0")], more].concat()));
        let (most, least, named) = (bot(0.75, &[]), bot(0.25, &[]), bot(0.75, &[("share", "0.25:turn+river")]));
        let (like, other) = if round == "flop" { (&most, &least) } else { (&least, &most) };
        let (mut seen, mut apart) = (0, 0);
        for from in (7_300..7_300 + DEALS * 3).step_by(5) {
            if seen > 8 && apart > 2 {
                break;
            }
            play(&*ours, from, 5, |state, hand, two| {
                if two && state.street().index() == (if round == "flop" { 1 } else { 3 }) {
                    let public = PublicState::new(state);
                    let p = ask(&named, &public, hand);
                    assert_eq!(p, ask(like, &public, hand), "{round}");
                    seen += 1;
                    apart += usize::from(p != ask(other, &public, hand));
                }
            });
        }
        println!("{round}: {seen} decisions, {apart} where the other share plays otherwise");
        assert!(seen > 4 && apart > 2, "{round}: {seen} {apart}");
    }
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
            let hands = lean.hands(&public, seat).unwrap();
            if one.each.iter().all(|&e| e == 0.0) {
                // The script of [`play`] made him call where no file ever does. The files' readers have a word for that, his moves by hand haven't.
                continue;
            }
            // Half today's guess, here all hands alike, and half the mean of the files that bring any.
            let some_files = one.each.iter().filter(|e| **e > 0.0).count() as f64;
            let mixed = lean.mixed(TableRanges::uniform(PLAYERS).seat(seat), &hands, start.street());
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
    let ends = |words: &str| named(words).unwrap().lean.unwrap().ends;
    assert_eq!([ends("&lean=0.5"), ends("&lean=0.5&lean-ends=on"), ends("&lean=0.5&lean-ends=files")], [Later::Free, Later::Ours, Later::Files].map(|x| [x; 2]));
    assert_eq!(ends("&lean=0.5&lean-ends=files:flop&lean-ends=on:turn"), [Later::Files, Later::Ours]);
    assert!(named("&lean=0.5&lean-ends=theirs").is_err() && named("&lean=0.5&lean-ends=files&lean-ends=on").is_err());
    // The choice among the mixed moves: in a round that leans, without a brake, for all of them or once for each.
    let picks = |words: &str| named(&format!("&lean=0.5{words}")).map(|n| n.lean.unwrap().pick);
    assert_eq!(picks("&lean-streets=turn+river&lean-known=0&lean-pick=0.01"), Ok([Some(0.01); 3]));
    assert_eq!(picks("&lean-streets=flop+turn&lean-known=0&lean-pick=0.01:flop&lean-pick=0.1:turn"), Ok([Some(0.01), Some(0.1), None]));
    assert!(picks("&lean-known=0&lean-pick=0.01").is_ok());
    for wrong in ["&lean-known=0&lean-pick=0.01:flop+turn", "&lean-streets=turn+river&lean-pick=0.01", "&lean-streets=turn+river&lean-known=0&lean-pick=0.01:flop", "&lean-streets=turn&lean-known=0&lean-pick=0.1&lean-pick=0.01"] {
        assert!(picks(wrong).is_err(), "{wrong}");
    }
    // It goes with a brake and with an adviser, not with another way to stay near the file on the same street.
    assert!(named("&lean=0.5&adviser=a?tables=b").is_ok());
    for wrong in ["&lean=0", "&lean=2", "&lean-on=a?tables=b", "&lean=0.5&lean=0.5", "&lean=0.5&lean-on=a", "&lean=0.5&lean-streets=river+flop", "&lean=0.5&lean-what=1", "&lean=0.5&menu=six-lean"] {
        assert!(named(wrong).is_err(), "{wrong}");
    }
    // Only a council can be open or shut, so a searcher by itself is refused with the word.
    for (when, fine) in [("", true), ("&lean-when=always", true), ("&lean-when=shut", false)] {
        let name = format!("over:{THINKS}&lean=0.5&lean-on=second.bps?tables=cards{when}@blueprint:x?tables=y");
        assert_eq!(search::agents::needs_no_council(&name).is_ok(), fine, "{when}");
    }
}

/// `lean-lost=out`: a file whose own game can't follow the hand says nothing there, and where it can everything is as without the word.
#[test]
fn a_file_that_has_lost_the_hand_is_left_out() {
    // The narrow one knows only all in as a bet on the flop and the turn. Some smaller bets it takes for that, and when they are called its game is over.
    let (ours, second, narrow) = (file(5), file(6), file_on(7, vec![vec![Size::AllIn], vec![Size::AllIn]]));
    let (today, out) = (leaning(&ours, &[&second, &narrow], 0.5, &[]), leaning(&ours, &[&second, &narrow], 0.5, &[("lost", "out")]));
    let two = leaning(&ours, &[&second], 0.5, &[]);
    let same = |a: &[f64], b: &[f64]| a.len() == b.len() && a.iter().zip(b).all(|(x, y)| (x - y).abs() < 1e-9);
    // Rounds that it comes to without the hand, rounds that it follows, and in those the decisions at which it has lost it and the others.
    let (mut gone, mut there, mut lost, mut follows, mut apart) = (0, 0, 0, 0, 0);
    let mut all = rivers(&*ours, 2_900);
    all.extend(starts(&*ours, 2_950, Street::Turn));
    for start in &all {
        let public = PublicState::new(start);
        let tree = StreetTree::build(start, ours.game().menus(), &[]);
        let combos: Vec<usize> = holdings(start.board()).0.into_iter().step_by(37).collect();
        for player in 0..2 {
            let seat = tree.seats[player];
            let Some(hands) = out.hands(&public, seat) else { continue };
            let (before, fewer) = (today.hands(&public, seat).unwrap(), two.hands(&public, seat));
            let (with, was) = (out.mixed(TableRanges::uniform(PLAYERS).seat(seat), &hands, start.street()), today.mixed(TableRanges::uniform(PLAYERS).seat(seat), &before, start.street()));
            let rows = out.rows(&tree, &[], player, &combos, &hands);
            if narrow.decision_point(&public).is_none() {
                let Some(fewer) = fewer else { continue };
                gone += 1;
                assert!(same(&with, &two.mixed(TableRanges::uniform(PLAYERS).seat(seat), &fewer, start.street())));
                assert!(rows.iter().zip(two.rows(&tree, &[], player, &combos, &fewer)).all(|(a, b)| same(a, &b)));
                continue;
            }
            there += 1;
            assert!(same(&with, &was));
            let old = today.rows(&tree, &[], player, &combos, &before);
            for (id, node) in tree.nodes.iter().enumerate().filter(|x| !rows[x.0].is_empty()) {
                let at = PublicState::new(&node.state);
                if ours.decision_point(&at).is_none() || second.decision_point(&at).is_none() || narrow.decision_point(&at).is_some() {
                    follows += usize::from(narrow.decision_point(&at).is_some());
                    assert!(narrow.decision_point(&at).is_none() || same(&rows[id], &old[id]));
                    continue;
                }
                lost += 1;
                apart += usize::from(!same(&rows[id], &old[id]));
                if let Some(fewer) = &fewer {
                    let without = two.rows(&tree, &[], player, &combos, fewer);
                    // A hand that neither of the two brings there is read by the plain mean, in which the narrow one has no say either.
                    assert!(same(&rows[id], &without[id]), "{:?}", node.path);
                }
            }
        }
    }
    println!("{gone} rounds without the narrow one, {there} with it; in those it has lost {lost} decisions ({apart} read otherwise) and follows {follows}");
    assert!(gone > 5 && there > 5 && lost > 5 && apart > 0 && follows > 20, "{gone} {there} {lost} {apart} {follows}");
}

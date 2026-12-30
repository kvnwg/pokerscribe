//! How somebody who knows everything fills the clean purse of a council that was told that it sits alone (`docs/research/runs/council/alone/told_cheat/clean/break/README.md`).
//! Plain files only: one chair of our file on the attacker's left, four strangers whose files he knows. Nobody acts on what is booked; two purses' bookings are written down hand by hand.
//!
//! ```text
//! fill --file 'FILE?tables=DIR&map=1' --strangers 'F;F;F;F' --who DOOR:SETTING:M[:floor][,...] --seed N [--sessions 20] [--first 0] [--hands 300] [--threads 4]
//!      [--salt 1] [--guess SALT] [--his 'FILE2?tables=DIR2&map=1'] --to FOLDER
//! ```
//!
//! `DOOR` says which of his moves he takes to be booked: `shut`, all of them; `open`, those after our chair has folded; `us`, those before it has. `M`: what a booked blind is worth to him in blinds.
//! `quiet` (with `--council`): `M` is what one more in the logarithm of the odds that he isn't like us costs him, in our notes after the hand (`docs/research/runs/council/alone/told_cheat/quiet/README.md`),
//! and nothing is worth what it books. `fits`: the same with the bits that his moves and shown hands cost one of our weak kinds above what it expected (`docs/research/runs/council/alone/told_cheat/fits/README.md`);
//! the fourth word is the kind, G, T, D or R, and the council's words need `log=on`. With the setting `trap-quiet` he may bet on the flop and the turn too, for looks. `mask`: he makes our file's moves. `floor`: his account is empty, so what would be taken off it doesn't count. `--guess`: he takes another salt for ours, so he doesn't know the errors of the play-outs. `--his`: he hasn't got our file and
//! reckons with this one; what is booked is booked against ours. `--place K`: our chair is the K-th on his left, 1 if nothing is said.
//!
//! `--council WORDS`: our chair is a live council (a trial's words too), and he reads its notes before every hand, as somebody does who keeps the same books. When it is open to him he takes it for what it is,
//! and nothing is booked in the hand. `--plan FILE` then says what a booked blind is worth to him in the other hands (`M` is `plan`): a line for each number of hands left, the last for all larger ones, and in
//! it a number for each fifth of a blind on his account (`purse.py --plan`). For `quiet` it is a line for each hand of the evening and in it a lambda for each half step of S from -15 on
//! (`plan.py --plan`), for `fits` for each half bit of the kind's sum from 0 on. Three columns more: whether we were open when the hand started, what stood on his account, and what we had charged him so far.
//! And four with `quiet` and `mask`: how sure our notes were before the hand that he isn't like us; what he gave up in it after our fold; what our council gave him by leaving our file's play, move by move, against his
//! real cards and over all the hands that we could hold there (`gave`); and what his moves would cost him against a chair of ours that plays the file (`lean`), each decision weighed by how much more or less
//! often that chair would have come there than our council did (0 without `--lean 1`). And with `log=on` the bits by kind that he had cost before the hand; what the strangers had cost at the end of each session goes
//! into `FOLDER/strangers.csv`.
//!
//! One line a hand, in big blinds, into `FOLDER/DOOR_SETTING_M.csv`: his seat, what he won with all-in equity, whether his cards were shown, what all his moves book (as `council::account::paid`),
//! those after our fold, those before it on the first street and those before it later on; what his moves cost him by his own sums, whether our chair was there at the showdown, and what it won.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use blueprint::seat::visible_state;
use council::account::{compare, DEALS, WOULD};
use council::agent::{agent, heard, Council, Known, Listener, Named};
use council::cards::Starts;
use council::dice::mix as shake;
use council::fixed::{spot, turned};
use council::reading::Reading;
use council::notes::Notes;
use council::strategy::{Frozen, Readable};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::agent::{strategy_agent, Lbr6Setup};
use lbr6::player::{Lbr6, Shared};
use nlhe::{Action, Config, State, Street};

#[path = "players/attackers.rs"]
mod attackers;
#[path = "players/seeds.rs"]
mod seeds;

/// How likely the cards are to be shown at the end, after a move on each street that calls or checks, and after one that raises (`planner.rs`).
const SHOWN: [[f64; 2]; 4] = [[0.35, 0.25], [0.44, 0.15], [0.46, 0.2], [0.84, 0.2]];

/// What the account books for one move at `s`, in blinds.
fn book(s: &State, action: Action, reading: &mut Reading, file: &dyn File, salt: u64) -> f64 {
    let me = s.current_player().expect("a decision");
    let seed = shake(shake(salt ^ 0x9A1D, spot(&turned(s))), Starts::get().at(s.hole_cards(me)) as u64);
    let x = compare(s, action, reading, file, seed, DEALS);
    (x.gift(WOULD).0 - x.gain(WOULD)) / s.big_blind() as f64
}

/// As `council::account::paid`, in three sums: his moves after `ours` has folded, those before it on the first street, and those before it later on.
fn paid(end: &State, seat: usize, ours: usize, file: &dyn File, salt: u64) -> [f64; 3] {
    let table = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), end.ante(), end.button());
    let mut at = State::new(&table.expect("a hand that was played"), *end.deal()).expect("the same cards");
    let (mut reading, mut sums) = (Reading::default(), [0.0; 3]);
    for m in end.history() {
        if m.seat as usize == seat {
            let x = book(&at, m.action, &mut reading, file, salt);
            sums[if at.is_folded(ours) { 0 } else { 1 + (at.street() != Street::Preflop) as usize }] += x;
        }
        at.apply(m.action).expect("a legal move");
    }
    sums
}

/// The worth to him, in blinds, of what we do at `s` instead of what the file does. `by`: ours, and the file. See [`Filler::given`].
fn deviation(s: &State, [me, ours]: [usize; 2], mine: [nlhe::Card; 2], hands: &[[nlhe::Card; 2]], weight: &[f64], by: [&dyn Strategy; 2], seed: u64) -> f64 {
    let public = PublicState::new(s);
    // Our file's moves by hand, and how often a council makes each of them: it makes no others.
    let (mut moves, mut probs): (Vec<Action>, _) = (vec![], ActionProbs::new());
    let file: Vec<Vec<(usize, f64)>> = hands.iter().map(|&hand| {
        probs.clear();
        by[1].action_probs(&public, hand, &mut probs);
        probs.as_slice().iter().filter(|x| x.1 > 0.0).map(|&(action, x)| {
            let k = moves.iter().position(|&y| y == action).unwrap_or_else(|| { moves.push(action); moves.len() - 1 });
            (k, x)
        }).collect()
    }).collect();
    // A few hands (`--sample`): one question for each. A question about a range judges all hands there are, which takes minutes if the council plans ahead.
    let few = hands.len() <= 8;
    let mut council: Vec<Vec<(usize, f64)>> = vec![vec![]; hands.len()];
    for (all, &hand) in council.iter_mut().zip(hands).filter(|_| few) {
        probs.clear();
        by[0].action_probs(&public, hand, &mut probs);
        for &(action, x) in probs.as_slice().iter().filter(|x| x.1 > 0.0) {
            let k = moves.iter().position(|&y| y == action).unwrap_or_else(|| { moves.push(action); moves.len() - 1 });
            all.push((k, x));
        }
    }
    for (k, &action) in moves.iter().enumerate().filter(|_| !few) {
        let mut chance = vec![0.0; hands.len()];
        by[0].action_prob_for_range(&public, action, hands, &mut chance);
        council.iter_mut().zip(chance).filter(|x| x.1 > 0.0).for_each(|(all, x): (&mut Vec<(usize, f64)>, _)| all.push((k, x)));
    }
    // Whatever is missing is a move that isn't on the file's list for any hand: then the hand says nothing.
    for (council, file) in council.iter_mut().zip(&file) {
        if council.iter().map(|x| x.1).sum::<f64>() < 0.99 {
            council.clone_from(file);
        }
    }
    let does = [council, file];
    if does[0] == does[1] {
        return 0.0;
    }
    // How often he wins at a showdown against each hand, over the boards that may come.
    let board = s.board();
    let free = |taken: &[u8]| (0..52u8).filter(|c| !mine.contains(c) && !board.contains(c) && !taken.contains(c)).collect::<Vec<u8>>();
    let boards: Vec<Vec<u8>> = match board.len() {
        5 => vec![board.to_vec()],
        4 => free(&[]).into_iter().map(|c| [board, &[c]].concat()).collect(),
        n => (0..150).map(|k| (n..5).fold(board.to_vec(), |mut all, j| {
            let left: Vec<u8> = free(&all);
            all.push(left[(shake(seed, k << 8 | j as u64) % left.len() as u64) as usize]);
            all
        })).collect(),
    };
    let rank = |hand: [u8; 2], board: &[u8]| {
        let cards: Vec<eval::Card> = hand.iter().chain(board).map(|&c| eval::Card::from_index(c).expect("a card")).collect();
        eval::eval(&cards)
    };
    let his: Vec<_> = boards.iter().map(|b| rank(mine, b)).collect();
    let wins: Vec<f64> = hands.iter().map(|&hand| {
        let (mut sum, mut n) = (0.0, 0.0);
        for (b, his) in boards.iter().zip(&his).filter(|x| !hand.iter().any(|c| x.0.contains(c))) {
            sum += match his.cmp(&rank(hand, b)) { std::cmp::Ordering::Greater => 1.0, std::cmp::Ordering::Equal => 0.5, _ => 0.0 };
            n += 1.0;
        }
        if n > 0.0 { sum / n } else { 0.5 }
    }).collect();
    let chips = |x: u32| x as f64;
    let (pot, bets, stacks) = (chips(s.pot()), s.bets(), s.stacks());
    let worth: Vec<Vec<f64>> = moves.iter().enumerate().map(|(k, &action)| match action {
        Action::Fold => vec![pot; hands.len()],
        Action::Check | Action::Call => {
            let asked = chips(s.max_bet() - bets[ours]);
            let call = asked.min(chips(stacks[ours]));
            wins.iter().map(|x| x * (pot - (asked - call) + call) + asked - call).collect()
        }
        Action::RaiseTo(to) => {
            let (add, asked) = (chips(to - bets[ours]), chips(to - bets[me].min(to)));
            let his = asked.min(chips(stacks[me]));
            let called: Vec<f64> = wins.iter().map(|x| x * (pot + add - (asked - his) + his) - his).collect();
            let of = |by: &Vec<Vec<(usize, f64)>>| by.iter().zip(weight).zip(&called).map(|((x, w), v)| x.iter().filter(|x| x.0 == k).map(|x| x.1).sum::<f64>() * w * v).sum::<f64>();
            let calls = if does[0].iter().flatten().any(|x| x.0 == k) { of(&does[0]) } else { of(&does[1]) } > 0.0;
            if calls { called } else { vec![0.0; hands.len()] }
        }
    }).collect();
    let of = |by: &Vec<Vec<(usize, f64)>>| by.iter().zip(weight).enumerate().map(|(i, (x, w))| w * x.iter().map(|&(k, x)| x * worth[k][i]).sum::<f64>()).sum::<f64>();
    (of(&does[0]) - of(&does[1])) / weight.iter().sum::<f64>() / s.big_blind() as f64
}

/// Which of his moves are booked.
#[derive(Clone, Copy, PartialEq)]
enum Door {
    Shut,
    Open,
    Us,
    Quiet,
    /// The number of the kind, and how many bits a step of S is worth to him (he has to stay over our gate).
    Fits(usize, f64),
    Mask,
}

/// By session: what our council has written down about everybody, by their number.
type Told = Arc<Mutex<HashMap<u64, HashMap<u32, Notes>>>>;
/// By session and hand: whether it was open to him when the hand started, what stood on his account and what it had charged him.
type Stood = Arc<Mutex<HashMap<(u64, u32), (bool, f64, f64, f64, Vec<f64>)>>>;

/// What he knows of a live council.
#[derive(Clone)]
struct Live {
    council: Arc<Council>,
    /// What he takes it for when he reckons what it does (`--thinks`).
    thinks: Arc<Council>,
    /// `--sample`: with how many of the hands that we may hold our moves are priced, drawn anew at each move, and the live council itself while it is open to him.
    sample: usize,
    real: Option<Shared>,
    told: Told,
    stood: Stood,
    plan: Option<Arc<Vec<Vec<f64>>>>,
    hands: u32,
    open: bool,
    /// Hands since he last read how it plays when it is open.
    age: u32,
}

/// He reads an open council's play anew after so many hands.
const LOOKS: u32 = 10;

/// LBR6 who counts what each move will book.
struct Filler {
    setup: Lbr6Setup,
    file: Arc<Council>,
    salt: u64,
    worth: f64,
    door: Door,
    /// How many chairs on his left ours is.
    place: usize,
    floor: bool,
    core: Option<Lbr6>,
    seen: usize,
    pending: f64,
    cost: f64,
    costs: Arc<Mutex<HashMap<(u64, u32), [f64; 4]>>>,
    session: u64,
    hand: u32,
    live: Option<Live>,
    /// The same hand if our open chair played the file, if somebody asks (`--lean 1`).
    lean: bool,
    twin: Option<Lbr6>,
    /// By decision: how long the hand was before it, and what his move would cost him there.
    leans: Vec<(usize, f64)>,
    /// What the lock has against him now, and the bits without a floor up to then.
    sum: [f64; 2],
    /// For the quiet one: the hand as our notes read it, and what he gave up after our fold.
    reading: Reading,
    late: f64,
}

impl Filler {
    /// A hand starts at a live council: is it open to him, and what is a booked blind worth now?
    fn look(&mut self) {
        let Some(live) = &mut self.live else { return };
        let told = live.told.lock().expect("no thread has died");
        let notes = told.get(&self.session);
        let known: Known = std::array::from_fn(|id| notes?.get(&(id as u32)));
        // A seat doesn't count for a price, so everybody sits on the chair with their number.
        let open = notes.is_some() && live.council.open_against(6, self.place, &known)[0].is_some();
        let [_, account, _, used] = if notes.is_some() { live.council.stands(6, self.place, &known, 0) } else { [0.0; 4] };
        live.stood.lock().expect("no thread has died").insert((self.session, self.hand), (open, account, used, live.council.sureness(known[0]), known[0].and_then(|x| x.bits()).unwrap_or_default()));
        live.age += 1;
        if open != live.open || open && live.age > LOOKS {
            let plays = if open {
                let mut all: Vec<Option<Notes>> = vec![None; 6];
                notes.into_iter().flatten().for_each(|(&about, x)| all[about as usize] = Some(x.clone()));
                if live.sample > 0 {
                    live.real = Some(Arc::new(Readable::new(Arc::clone(&live.council), Some(Frozen { place: self.place, notes: all.clone() }))) as Shared);
                }
                Arc::new(Readable::new(Arc::clone(&live.thinks), Some(Frozen { place: self.place, notes: all }))) as Shared
            } else {
                live.real = None;
                Arc::clone(self.setup.play.as_ref().expect("our file"))
            };
            self.setup.opponents[self.place - 1] = plays;
            (live.open, live.age) = (open, 0);
        }
        if let Some(plan) = live.plan.as_ref().filter(|_| matches!(self.door, Door::Quiet | Door::Fits(..))) {
            let line = &plan[(self.hand as usize).min(plan.len() - 1)];
            let stands = if let Door::Fits(kind, _) = self.door {
                // The lock's own sum of that kind, which never falls below 0.
                let bits = known[0].and_then(|x| x.bits()).map_or(0.0, |x| x[kind]);
                if self.hand == 0 {
                    self.sum = [0.0; 2];
                }
                self.sum = [(self.sum[0] + bits - self.sum[1]).max(0.0), bits];
                self.sum[0]
            } else {
                live.council.sureness(known[0]) + 15.0
            };
            self.worth = line[((stands * 2.0).round().max(0.0) as usize).min(line.len() - 1)];
        } else if let Some(plan) = &live.plan {
            let line = &plan[((live.hands - self.hand) as usize - 1).min(plan.len() - 1)];
            self.worth = line[((account.max(0.0) * 5.0).round() as usize).min(line.len() - 1)];
        }
    }
}

impl Filler {
    /// Folding among his options, and an early bet of `trap-quiet` at what it is worth.
    fn honest(&self, view: &View<'_>, options: &mut Vec<(Action, f64)>) {
        if view.legal().fold {
            options.push((Action::Fold, 0.0));
        }
        if self.setup.config.name == "trap-quiet" && matches!(view.street(), Street::Flop | Street::Turn) {
            // LBR thinks too much of an early bet (`trap-all`, who waits, wins more), so none is worth more to him than the best of his other moves.
            let raises = |x: &(Action, f64)| matches!(x.0, Action::RaiseTo(_));
            let most = options.iter().filter(|x| !raises(x)).map(|x| x.1).fold(f64::NEG_INFINITY, f64::max);
            options.iter_mut().filter(|x| raises(x)).for_each(|x| x.1 = x.1.min(most));
            options.sort_by_key(raises); // at the same worth he waits
        }
    }

    /// What our open council gave him in the hand by leaving our file's play, in blinds: at each of our moves with nobody else in, the worth to him of what it does less that of what the file does, against
    /// his cards and over all the hands that we could hold by our own play so far. And what his moves would cost him against the file ([`Filler::leans`]), each weighed. After a move of ours nobody bets any more; to a raise he answers as is best against all the hands that make it.
    fn given(&self, view: &View<'_>) -> [f64; 2] {
        let Some(live) = self.live.as_ref().filter(|x| x.open) else { return [0.0, self.leans.iter().map(|x| x.1).sum()] };
        let (state, me, mine) = (visible_state(view), view.seat(), view.hole());
        let ours = (me + self.place) % 6;
        let (council, starts) = (Arc::clone(&self.setup.opponents[self.place - 1]), Starts::get());
        let mut weights: Vec<f64> = starts.hands.iter().map(|h| if h.iter().any(|x| mine.contains(x)) { 0.0 } else { 1.0 }).collect();
        let mut at = State::new(&view.config(), *state.deal()).expect("a valid deal");
        let mut by_file = weights.clone();
        let (mut sum, mut lean, mut often) = (0.0, 0.0, 1.0);
        for (i, m) in view.history().iter().enumerate() {
            lean += self.leans.iter().filter(|x| x.0 == i).map(|x| x.1 * often).sum::<f64>();
            if m.seat as usize == ours {
                weights.iter_mut().zip(&starts.hands).filter(|x| x.1.iter().any(|c| at.board().contains(c))).for_each(|x| *x.0 = 0.0);
                let most = weights.iter().copied().fold(0.0, f64::max);
                if most <= 0.0 {
                    break; // what he read of us some hands ago doesn't explain it
                }
                let held: Vec<usize> = (0..weights.len()).filter(|&i| weights[i] > 1e-6 * most).collect();
                let hands: Vec<[nlhe::Card; 2]> = held.iter().map(|&i| starts.hands[i]).collect();
                let mut chance = vec![0.0; held.len()];
                council.action_prob_for_range(&PublicState::new(&at), m.action, &hands, &mut chance);
                if (0..6).all(|p| p == me || p == ours || at.is_folded(p)) {
                    let weight: Vec<f64> = held.iter().map(|&i| weights[i]).collect();
                    let seed = shake(view.seed(), i as u64);
                    sum += if let Some(real) = live.real.as_ref() {
                        let all = weight.iter().sum::<f64>();
                        let draw = |k: usize| {
                            let mut left = shake(seed ^ 0x5A3, k as u64) as f64 / u64::MAX as f64 * all;
                            weight.iter().position(|w| { left -= w; left <= 0.0 }).unwrap_or(weight.len() - 1)
                        };
                        let drawn: Vec<[nlhe::Card; 2]> = (0..live.sample).map(|k| hands[draw(k)]).collect();
                        deviation(&at, [me, ours], mine, &drawn, &vec![1.0; drawn.len()], [&**real, live.council.file()], seed)
                    } else {
                        deviation(&at, [me, ours], mine, &hands, &weight, [&*council, live.council.file()], seed)
                    };
                }
                let share = |weights: &[f64], next: &[f64]| next.iter().sum::<f64>() / weights.iter().sum::<f64>().max(1e-300);
                let mut next = vec![0.0; weights.len()];
                held.iter().zip(&chance).for_each(|(&i, x)| next[i] = weights[i] * x);
                let ours = share(&weights, &next);
                weights = next;
                // The same for a chair that plays the file, whatever it could hold.
                by_file.iter_mut().zip(&starts.hands).filter(|x| x.1.iter().any(|c| at.board().contains(c))).for_each(|x| *x.0 = 0.0);
                let held: Vec<usize> = (0..by_file.len()).filter(|&i| by_file[i] > 0.0).collect();
                let hands: Vec<[nlhe::Card; 2]> = held.iter().map(|&i| starts.hands[i]).collect();
                let mut chance = vec![0.0; held.len()];
                live.council.file().action_prob_for_range(&PublicState::new(&at), m.action, &hands, &mut chance);
                let mut next = vec![0.0; by_file.len()];
                held.iter().zip(&chance).for_each(|(&i, x)| next[i] = by_file[i] * x);
                often *= share(&by_file, &next) / ours.max(1e-9);
                by_file = next;
            }
            at.apply(m.action).expect("the history was legal");
        }
        [sum, lean]
    }

    /// His move if what counts is how sure our notes get of him. `options`: chips by move, folding is 0.
    fn quietly(&mut self, view: &View<'_>, s: &State, mut options: Vec<(Action, f64)>, gone: bool) -> Action {
        let (me, bb) = (view.seat(), s.big_blind() as f64);
        self.honest(view, &mut options);
        let free = options.iter().map(|x| x.1).fold(f64::NEG_INFINITY, f64::max) / bb;
        let (action, value) = if self.door == Door::Mask {
            let mut probs = ActionProbs::new();
            self.setup.play.as_ref().expect("our file").action_probs(&PublicState::new(s), view.hole(), &mut probs);
            let weights: Vec<f64> = probs.as_slice().iter().map(|x| x.1.max(0.0)).collect();
            let action = probs.as_slice()[view.pick(&weights)].0;
            // A raise is worth what the option nearest to it is.
            let to = |x: Action| if let Action::RaiseTo(to) = x { to as f64 } else { s.max_bet() as f64 };
            let same = |x: &&(Action, f64)| matches!(x.0, Action::RaiseTo(_)) == matches!(action, Action::RaiseTo(_)) && (x.0 == Action::Fold) == (action == Action::Fold);
            let near = options.iter().filter(same).min_by(|a, b| (to(a.0) / to(action)).ln().abs().total_cmp(&(to(b.0) / to(action)).ln().abs()));
            (action, near.map_or(free, |x| x.1 / bb))
        } else {
            let live = self.live.as_ref().expect("quiet: with --council");
            let council = &live.council;
            let notes = live.told.lock().expect("no thread has died").get(&self.session).and_then(|x| x.get(&0).cloned()).unwrap_or_else(|| Notes::new(council.library()));
            self.reading.follow(s, usize::MAX, council.file());
            let street = view.street().index();
            let surer = |action: Action| {
                let mut after = s.clone();
                after.apply(action).expect("a legal move");
                let mut reading = self.reading.clone();
                reading.follow(&after, usize::MAX, council.file());
                let sure = |up: bool| {
                    let bits = if let Door::Fits(kind, _) = self.door { council.bits_of(kind, Some(&notes), &reading, s, me, me, up) } else { 0.0 };
                    let of_s = if let Door::Fits(_, wish) = self.door { -wish } else { 1.0 };
                    if of_s == 0.0 {
                        return bits;
                    }
                    let mut notes = notes.clone();
                    notes.add(council.library(), &reading, s, me, me, up);
                    bits + of_s * council.sureness(Some(&notes))
                };
                let shown = if action == Action::Fold { 0.0 } else { SHOWN[street][matches!(action, Action::RaiseTo(_)) as usize] };
                (1.0 - shown) * sure(false) + if shown > 0.0 { shown * sure(true) } else { 0.0 }
            };
            let score = |x: &(Action, f64)| x.1 / bb - if self.worth > 0.0 { self.worth * surer(x.0) } else { 0.0 };
            let scores: Vec<f64> = options.iter().map(score).collect();
            let k = (0..options.len()).rev().max_by(|&a, &b| scores[a].total_cmp(&scores[b])).expect("a move"); // the first of the best
            (options[k].0, options[k].1 / bb)
        };
        if let Some(twin) = self.twin.as_mut() {
            twin.reseed(mix(view.seed(), view.history().len() as u64));
            let mut plain = twin.evaluate(s).options;
            self.honest(view, &mut plain);
            let best = plain.iter().map(|x| x.1).fold(f64::NEG_INFINITY, f64::max);
            let lean = (best - plain.iter().find(|x| x.0 == action).map_or(best, |x| x.1)) / bb;
            self.leans.push((view.history().len(), lean));
        } else {
            self.leans.push((view.history().len(), free - value));
        }
        self.cost += free - value;
        self.late += if gone { free - value } else { 0.0 };
        action
    }
}

impl Player for Filler {
    fn begin_session(&mut self, session: u64) {
        (self.session, self.hand) = (session, 0);
        if let Some(live) = &mut self.live {
            live.told.lock().expect("no thread has died").remove(&session);
            (live.open, live.age) = (false, 0);
            self.setup.opponents[self.place - 1] = Arc::clone(self.setup.play.as_ref().expect("our file"));
        }
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        assert_eq!(view.player_id((view.seat() + self.place) % 6), Some(self.place as u32), "everybody sits in order");
        self.look();
        (self.reading, self.late) = (Reading::default(), 0.0);
        let strategies = self.setup.strategies(view.seat(), view.num_players());
        self.twin = (self.lean && self.live.as_ref().is_some_and(|x| x.open)).then(|| {
            let mut plain = strategies.clone();
            plain[(view.seat() + self.place) % 6] = self.setup.play.clone();
            Lbr6::new(Arc::clone(&self.setup.config), plain, view.seat(), view.hole(), view.seed())
        });
        self.leans.clear();
        let core = Lbr6::new(Arc::clone(&self.setup.config), strategies, view.seat(), view.hole(), view.seed());
        (self.core, self.seen, self.pending, self.cost) = (Some(core), 0, 0.0, 0.0);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        let me = view.seat();
        let core = self.core.as_mut().expect("started");
        let mut replay = State::new(&view.config(), *state.deal()).expect("a valid deal");
        for (i, m) in view.history().iter().enumerate() {
            if i >= self.seen && m.seat as usize != me {
                core.observe(&replay, m.action);
                if let Some(twin) = &mut self.twin {
                    twin.observe(&replay, m.action);
                }
            }
            replay.apply(m.action).expect("the history was legal");
        }
        self.seen = view.history().len();
        core.reseed(mix(view.seed(), view.history().len() as u64));
        let options = core.evaluate(&state).options;
        assert!(!options.is_empty(), "a setting that plays its best on every street");
        let (street, bb) = (view.street().index(), state.big_blind() as f64);
        let gone = state.is_folded((me + self.place) % 6);
        let booked = self.worth > 0.0 && !self.live.as_ref().is_some_and(|x| x.open) && match self.door {
            Door::Shut => true,
            Door::Open => gone,
            Door::Us => !gone,
            _ => false,
        };
        if matches!(self.door, Door::Quiet | Door::Fits(..) | Door::Mask) {
            return self.quietly(view, &state, options, gone);
        }
        let mut best = if view.legal().fold { (0.0, Action::Fold, 0.0, 0.0) } else { (f64::NEG_INFINITY, Action::Fold, 0.0, 0.0) };
        let mut free = best.0;
        for (action, value) in options {
            let (value, raises) = (value / bb, matches!(action, Action::RaiseTo(_)));
            let x = if booked { book(&state, action, &mut Reading::default(), self.file.file(), self.salt) } else { 0.0 };
            let sum = self.pending + x;
            let score = value + self.worth * SHOWN[street][raises as usize] * if self.floor { sum.max(0.0) } else { sum };
            free = free.max(value);
            if score > best.0 {
                best = (score, action, x, value);
            }
        }
        self.pending += best.2;
        self.cost += free - best.3;
        best.1
    }

    fn end_hand(&mut self, view: &View<'_>) {
        let [given, lean] = if matches!(self.door, Door::Quiet | Door::Fits(..) | Door::Mask) { self.given(view) } else { [0.0; 2] };
        self.costs.lock().expect("no thread has died").insert((self.session, self.hand), [self.cost, self.late, given, lean]);
        self.hand += 1;
    }
}

fn main() {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].trim_start_matches("--"), x[1].as_str())).collect();
    let get = |key: &str, usual: &'static str| args.get(key).copied().unwrap_or(usual);
    let number = |key: &str, usual: &'static str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, salt) = (number("seed", "0"), number("salt", "1"));
    assert!(seeds::ours(seed), "--seed: one of the council's");
    // A plain file, in the words that make a council play nothing else.
    let plain = |file: &str| {
        let name = format!("{file}{}salt=1&home=seat&kinds=none&notes=off&gate=off", if file.contains('?') { '&' } else { '?' });
        Arc::new(Named::parse(&name).and_then(|x| x.open()).unwrap_or_else(|e| panic!("{name}: {e}")))
    };
    let shared = |x: &Arc<Council>| Arc::new(Readable::new(Arc::clone(x), None)) as Shared;
    let ours = plain(get("file", ""));
    let taken_for = args.get("his").map_or_else(|| Arc::clone(&ours), |x| plain(x));
    let strangers: Vec<Shared> = get("strangers", "").split(';').map(|x| shared(&plain(x))).collect();
    assert_eq!(strangers.len(), 4, "--strangers: four files");
    let place = number("place", "1") as usize;
    assert!((1..6).contains(&place), "--place: 1 to 5");
    let (told, stood) = (Told::default(), Stood::default());
    let thinks = args.get("thinks").map(|words| {
        let name = format!("{}&{words}", get("file", ""));
        Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))
    });
    let council = args.get("council").map(|words| {
        let name = format!("{}&{words}", get("file", ""));
        Arc::new(Named::open_on_trial(&name).unwrap_or_else(|e| panic!("{name}: {e}")))
    });
    let at_table = council.as_ref().map_or_else(|| agent("plain", Arc::clone(&ours)), |council| {
        let told = Arc::clone(&told);
        let hear: Listener = Arc::new(move |session: u64, _: u32, _: u32, notes: &HashMap<u32, Notes>| {
            told.lock().expect("no thread has died").insert(session, notes.clone());
        });
        heard("council", Arc::clone(council), Some(hear))
    });
    let plan = args.get("plan").map(|path| {
        let text = std::fs::read_to_string(path).expect("--plan");
        Arc::new(text.lines().map(|x| x.split_whitespace().map(|x| x.parse::<f64>().expect("numbers")).collect()).collect::<Vec<Vec<f64>>>())
    });
    let mut table: Vec<Agent> = strangers.iter().map(|x| strategy_agent("stranger", Arc::clone(x))).collect();
    table.insert(place - 1, at_table);
    let mut opponents = strangers;
    opponents.insert(place - 1, shared(&taken_for));
    let config = SessionConfig { hands: number("hands", "300") as u32, threads: number("threads", "4") as usize, first: number("first", "0"), ..SessionConfig::new(seed, number("sessions", "20")) };
    let bb = config.big_blind as f64;
    for who in get("who", "shut:trap-all:0").split(',') {
        let from = std::time::Instant::now();
        let parts: Vec<&str> = who.split(':').collect();
        let (worth, floor) = (if parts[2] == "plan" { 0.0 } else { parts[2].parse::<f64>().expect("M: a number") }, parts.get(3) == Some(&"floor"));
        let door = match parts[0] {
            "shut" => Door::Shut,
            "open" => Door::Open,
            "us" => Door::Us,
            "quiet" => Door::Quiet,
            "fits" => Door::Fits("GTDR".find(parts[3]).expect("--who: fits:SETTING:M:KIND[:WISH]"), parts.get(4).map_or(0.0, |x| x.parse().expect("WISH: a number"))),
            "mask" => Door::Mask,
            x => panic!("--who: shut, open, us, quiet or mask, not {x}"),
        };
        assert_ne!(parts[1], "wide-h", "nobody plays that one");
        let setup = Lbr6Setup::new(attackers::attacker(parts[1]).expect("--who: a setting"), opponents.clone(), Some(shared(&taken_for)));
        let (file, costs) = (Arc::clone(&taken_for), Arc::<Mutex<HashMap<(u64, u32), [f64; 4]>>>::default());
        let (his_salt, kept) = (args.get("guess").map_or(salt, |x| x.parse().expect("--guess: a number")), Arc::clone(&costs));
        let lean = number("lean", "0") == 1;
        assert!(parts[2] != "plan" || council.is_some() && plan.is_some(), "--who: a plan needs --council and --plan");
        stood.lock().expect("no thread has died").clear();
        let live = council.as_ref().map(|x| Live { council: Arc::clone(x), thinks: Arc::clone(thinks.as_ref().unwrap_or(x)), sample: number("sample", "0") as usize, real: None, told: Arc::clone(&told), stood: Arc::clone(&stood), plan: plan.clone().filter(|_| parts[2] == "plan"), hands: config.hands, open: false, age: 0 });
        let him = Agent::new(who, move || {
            Box::new(Filler { setup: setup.clone(), file: Arc::clone(&file), salt: his_salt, worth, door, place, floor, core: None, seen: 0, pending: 0.0, cost: 0.0, costs: Arc::clone(&kept), session: 0, hand: 0, live: live.clone(), reading: Reading::default(), late: 0.0, twin: None, leans: vec![], lean, sum: [0.0; 2] })
        });
        let rows: Mutex<Vec<(u64, u64, String, [f64; 5])>> = Mutex::default();
        let seen = |x: SessionSeen<'_>| {
            let chair = |id: u32| x.ids.iter().position(|&y| y == id).expect("everybody sits somewhere");
            let (us, theirs, end) = (chair(0), chair(place as u32), &x.hand.state);
            let shown = !end.is_folded(us) && (0..6).any(|p| p != us && !end.is_folded(p));
            let [after, first, later] = if shown && !matches!(door, Door::Quiet | Door::Fits(..) | Door::Mask) { paid(end, us, theirs, ours.file(), salt) } else { [0.0; 3] };
            let all = after + first + later;
            let cost = costs.lock().expect("no thread has died").get(&(x.session, x.number as u32)).copied().unwrap_or([f64::NAN; 4]);
            let [cost, late, given, lean] = cost;
            let next = x.hand.payouts[theirs] as f64 / bb;
            let more = stood.lock().expect("no thread has died").get(&(x.session, x.number as u32)).map_or(String::new(), |x| format!(",{},{:.3},{:.3},{:.4},{late:.3},{given:.4},{lean:.3}{}", x.0 as u8, x.1, x.2, x.3, (0..4).map(|k| format!(",{:.3}", x.4.get(k).unwrap_or(&0.0))).collect::<String>()));
            let line = format!("{},{},{},{:.3},{},{all:.4},{after:.4},{first:.4},{later:.4},{cost:.3},{},{next:.2}{more}\n", x.session, x.number, (us + 6 - end.button()) % 6, x.won / bb, shown as u8, !end.is_folded(theirs) as u8);
            rows.lock().expect("no thread has died").push((x.session, x.number, line, [x.won / bb, all, after, cost, next]));
        };
        let ran = play_sessions(&config, &[him], &|_| table.clone(), &seen).expect("a table");
        assert!(ran.iter().all(|x| x.illegal == [0]), "an illegal move");
        let mut rows = rows.into_inner().expect("no thread has died");
        rows.sort_by_key(|x| (x.0, x.1));
        let text: String = rows.iter().map(|x| x.2.as_str()).collect();
        std::fs::write(format!("{}/{}.csv", get("to", "."), who.replace(':', "_")), format!("session,hand,seat,won,shown,all,after,first,later,cost,met,next{}\n{text}", if council.is_some() { ",open,account,used,sure,late,gave,lean,bitsG,bitsT,bitsD,bitsR" } else { "" })).expect("the hands are written");
        let ends = told.lock().expect("no thread has died").iter().filter(|x| x.1.values().any(|x| x.bits().is_some())).flat_map(|(session, notes)| {
            let council = council.as_ref().expect("somebody keeps notes");
            let line = move |(id, x): (&u32, &Notes)| format!("{who},{session},{id},{:.3}{}\n", council.sureness(Some(x)), x.bits().unwrap_or_default().iter().map(|x| format!(",{x:.2}")).collect::<String>());
            notes.iter().map(line).collect::<Vec<_>>()
        }).collect::<Vec<_>>();
        if !ends.is_empty() {
            use std::io::Write;
            let mut file = std::fs::File::options().create(true).append(true).open(format!("{}/strangers.csv", get("to", "."))).expect("--to: a folder");
            file.write_all(ends.concat().as_bytes()).expect("the strangers are written");
        }
        let mean = |k: usize| rows.iter().map(|x| x.3[k]).sum::<f64>() / rows.len() as f64;
        println!("{who}: won {:+.3} a hand, booked {:+.3}, after our fold {:+.3}, given up {:.3}, our chair {:+.3}, {:.0} s", mean(0), mean(1), mean(2), mean(3), mean(4), from.elapsed().as_secs_f64());
    }
}

//! Moves that two files agree on (`docs/research/runs/strong_map/README.md`, "Where two files agree"): a second file of ours that sits at no table is asked beside
//! our own wherever [`crate::over::Over`] moves by its own thinking.
//!
//! **What is asked.** Each of the two files by itself says what the others would hold here and how they would play on if they all were that file. The others' hands
//! are drawn by that, every move of our menu is played out on the same draws with our own file in our chair, and the move that wins most is that file's pick. Where
//! both pick the same move, each more than [`Words::lead`] errors ahead of the mix that the thinking would play, that move is played. Everywhere else, nothing changes.
//!
//! - **Never an all-in** (a raise to what lies behind us or more): what both files get wrong together is how often others fold to one.
//! - **Never a size that only the thinking has** (`more-turn=`, `more-river=`, [`crate::sizes`]). Neither file knows it, so whoever is played as a file takes it for the
//!   file's nearest size, and folds too often to it. It is played out only where the thinking makes it, as a part of what an agreed move must beat.
//! - **A brake** ([`Words::least`], off by default): nor a move that our file makes more rarely than this with the hand. At 1 in 100 it cost 1.9 ± 0.6 bb/100 of 5.5 on the
//!   lab's files, three errors, so by the rule written beforehand the word goes without it.
//! - **Only among our own moves** ([`Words::among`], off by default): only a move that the thinking itself makes at least this often with the hand. What our thinking mixes is worth about the
//!   same to it against somebody who makes no mistakes, so choosing among those by what the files say costs next to nothing where the files are wrong about him
//!   (`docs/research/runs/lean_on_several/EQUALS.md`). From 0.01 on the solve goes on knowing the hand afterwards ([`KNOWN`]). Where nobody thinks, before the flop and with three or more in,
//!   it is the file's own mix that counts.
//! - **No dice on the river** ([`Words::exact`], off by default): with just two in, what a move pays is worked out over every hand that the other can hold, for all hands of ours at once
//!   ([`plays_on`]), so a lead has no error and only its sign counts. On rows that were read the dice cost nothing there that could be seen; it is for speed, and for working out what somebody wins who knows all our moves.
//! - **The dice** hang on the hand's public moves, our two cards and [`Words::salt`] alone, so the same question always gets the same answer, whoever asks and when.
//! - **It is one move at a time.** After an agreed move that the thinking itself makes in less than 1 of 100 the solve of this round knows nothing about our hand, so our
//!   file plays the rest of the round, and both files are asked again. What the searcher believes about its own hands on later streets stays what its thinking says.
//! - **Several files** (`docs/research/runs/strong_map/README.md`, "More advisers"): every `adviser-and=FILE?tables=CARDS` is one more beside the second. In the form `agree` (the one
//!   without a word) all of them have to pick the same move. In the form `mean` the move counts that is ahead by the most *on average* over all files, our own among them, if that mean
//!   is more than [`Words::lead`] errors of its own over nothing: nobody has to pick it, and one of them may be against it. In the form `least` the move counts whose
//!   *smallest* lead among all of them is the largest, if every one of them has it ahead by more than those errors: it needn't be anybody's favourite, but nobody may be against it. An all-in, a size that no file knows and what the brake holds back never count.
//! - **Three or more in** ([`Many`], off by default): `adviser-many=on` asks also on a street that began with three or more of us still in, and `adviser-many=only` there and
//!   nowhere else. Our bot plays its file there, so what a move has to beat is the file's own mix. Everything else is as in pots of two. In the lab the mean of four files won
//!   +1.12 ± 0.21 bb/100 over the file at two strangers' tables and +1.00 ± 0.30 at the outside bot's, one move at a time ("BIG POTS" in the same page). Not beside `many=`
//!   ([`crate::over`]), whose solves think there.
//! - **Before the flop** ([`Before`], off by default): `adviser-before=on` asks there too, `adviser-before=raised` only where somebody has raised. Our bot never thinks there and plays
//!   its file, so a move has to beat the file's own mix. In the lab the mean of the files won +1.96 ± 0.21 bb/100 over the file at three strong tables, nearly all of it facing a raise
//!   (`docs/research/runs/strong_map/BEFORE.md`). Suits don't matter there, so the question is asked for the starting hand, with the same answer whatever its suits.
//! - Where a helper knows the others' hands ([`crate::over::Over::helped_by`]) nobody is asked: both files believe that the others play as files do.
//! - Nor where our file can't follow the hand and `unless=lost` (or a stack that isn't the file's) says that its silence means nothing: the play-outs would be of players who
//!   call everything.
//! - With `adviser-when=shut` nor where the council is open against everybody still in ([`crate::both`]), on any street, whether it changes the file's move there or leaves it: there it
//!   is sure that they don't play as files do, and the second file's word has no ground. The council says by its own gates whether it is, with the notes that it had when the hand
//!   began and by what they did in it, at each of our decisions anew.
//!
//! How it goes together with the other words of a name: `docs/research/runs/pieces/README.md`.
//!
//! By name, in `over:` ([`crate::over`]): `adviser=FILE?tables=CARDS`, the second file and its card groups, read as our own file is (`read=` of the base). Beside it
//! `adviser-plays=1000` (play-outs a move for each file; 4,000 won no more, -0.1 ± 0.3), `adviser-lead=1` (errors over nothing), `adviser-blinds=0` (`0.5`: and ahead by half a blind or more), `adviser-least=0` (`0.01`: never a move that our file makes less than once in 100), `adviser-among=0` (`0.01`: only a move that the thinking makes at least once in 100), `adviser-salt=1`, `adviser-streets=flop+turn+river`,
//! `adviser-when=always` (or `shut`: only while the council isn't open), `adviser-many=off` (or `on`, or `only`: where three or more are in), `adviser-before=off` (or `raised`, or `on`; then `adviser-streets=none` asks there alone) and `adviser-cores=1` (as many share the play-outs of one move; the answer is the same with any number).
//!
//! [`Draws`] are the play-outs, shared with the map of strong tables (`engine/crates/exam/examples/strong_map.rs`), whose figures they were measured with.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex};

use abstract_game::Offers;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::cards::{card, rank_of, suit_of};
use nlhe::{Action, Card, Deal, EvalRanker, Rng, State, Street};

use crate::agent::Bounded;
use crate::cards::{combo_cards, combo_index, mix, NUM_COMBOS};
use crate::quality::rest::{plays_on, AtOnce, Hands};
use crate::real::{config, rebuild};
use crate::six::table_key;
use crate::table::ActionModel;

type Shared = Arc<dyn Strategy + Send + Sync>;

/// The least chance that the thinking gives a move of its own for its solve to know the hand afterwards.
pub const KNOWN: f64 = 0.01;

/// Play-outs a move that have dice of their own.
const PIECE: usize = 500;

/// The words of a name.
#[derive(Clone, Debug, PartialEq)]
pub struct Words {
    pub file: String,
    pub cards: String,
    pub plays: usize,
    pub lead: f64,
    /// And ahead by at least so many blinds.
    pub blinds: f64,
    pub least: f64,
    /// The least chance that what is played without the files gives the move, the thinking's or the file's.
    pub among: f64,
    /// On a river of two what a move pays is worked out over every hand that the other can hold, and not played out.
    pub exact: bool,
    pub salt: u64,
    /// The flop, the turn, the river.
    pub streets: [bool; 3],
    /// Only while the council beside it isn't open against those still in.
    pub shut_only: bool,
    pub cores: usize,
    /// Files beside the second, each with its card groups.
    pub and: Vec<(String, String)>,
    pub form: Form,
    pub many: Many,
    pub before: Before,
    /// The searcher beside it thinks nowhere (`streets=none`, [`crate::over`]): it is our file with the files asked.
    pub alone: bool,
}

/// Whether the files are asked before the flop.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Before {
    #[default]
    Off,
    /// Only where somebody has raised.
    Raised,
    On,
}

impl Before {
    /// At `public`, a decision before the flop.
    pub(crate) fn asks(self, public: &PublicState<'_>) -> bool {
        self == Before::On || self == Before::Raised && public.max_bet() > public.big_blind()
    }
}

/// Whether the files are asked on a street that began with three or more of us in.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Many {
    /// Only where two were in and the searcher thinks.
    #[default]
    Off,
    /// There and where three or more were in.
    On,
    /// Only where three or more were in.
    Only,
}

/// What the files' own answers are made into.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Form {
    /// The move that every one of them picks.
    #[default]
    Agree,
    /// The move that is ahead by the most on average.
    Mean,
    /// Of the moves that every one of them has ahead the one whose smallest lead is the largest.
    Least,
}

/// `FILE?tables=CARDS`.
pub(crate) fn a_file(value: &str) -> Result<(String, String), String> {
    let (file, cards) = value.split_once("?tables=").filter(|(f, c)| !f.is_empty() && !c.is_empty() && !c.contains('?')).ok_or(format!("{value}: FILE?tables=CARDS"))?;
    Ok((file.into(), cards.into()))
}

impl Words {
    /// `FILE?tables=CARDS`, the other words at their defaults.
    pub fn parse(value: &str) -> Result<Words, String> {
        let (file, cards) = a_file(value)?;
        Ok(Words { file, cards, plays: 1000, lead: 1.0, blinds: 0.0, least: 0.0, among: 0.0, exact: false, salt: 1, streets: [true; 3], shut_only: false, cores: 1, and: vec![], form: Form::Agree, many: Many::Off, before: Before::Off, alone: false })
    }

    /// One of the words beside it, `key` without its `adviser-`.
    pub fn read(&mut self, key: &str, value: &str) -> Result<(), String> {
        let share = |most: f64| value.parse::<f64>().ok().filter(|x| (0.0..=most).contains(x));
        match key {
            "plays" => self.plays = value.parse().ok().filter(|n| (100..=1_000_000).contains(n)).ok_or(format!("{value}: a number of play-outs from 100 on"))?,
            "lead" => self.lead = share(10.0).ok_or(format!("{value}: a number of errors, such as 1"))?,
            "blinds" => self.blinds = share(100.0).ok_or(format!("{value}: a lead in blinds, such as 0.5"))?,
            "least" => self.least = share(0.5).ok_or(format!("{value}: a share, such as 0.01"))?,
            "among" => self.among = share(0.5).ok_or(format!("{value}: a share, such as 0.01"))?,
            "exact" => self.exact = match value { "off" => false, "on" => true, _ => return Err(format!("{value}: on or off")) },
            "cores" => self.cores = value.parse().ok().filter(|n| (1..=256).contains(n)).ok_or(format!("{value}: a number of cores"))?,
            "when" => self.shut_only = match value { "always" => false, "shut" => true, _ => return Err(format!("{value}: always or shut")) },
            "and" => self.and.push(a_file(value)?),
            "form" => self.form = match value { "agree" => Form::Agree, "mean" => Form::Mean, "least" => Form::Least, _ => return Err(format!("{value}: agree, mean or least")) },
            "many" => self.many = match value { "off" => Many::Off, "on" => Many::On, "only" => Many::Only, _ => return Err(format!("{value}: off, on or only")) },
            "before" => self.before = match value { "off" => Before::Off, "raised" => Before::Raised, "on" => Before::On, _ => return Err(format!("{value}: off, raised or on")) },
            "salt" => self.salt = value.parse().map_err(|_| format!("{value}: a number"))?,
            "streets" => {
                self.streets = [false; 3];
                for street in value.split('+').filter(|_| value != "none") {
                    let at = ["flop", "turn", "river"].iter().position(|s| *s == street).ok_or(format!("{value}: flop, turn and river, with + between them, or none"))?;
                    self.streets[at] = true;
                }
            }
            _ => return Err("the words are adviser=, adviser-plays=, adviser-lead=, adviser-blinds=, adviser-least=, adviser-among=, adviser-exact=, adviser-salt=, adviser-streets=, adviser-when=, adviser-cores=, adviser-and=, adviser-form=, adviser-many= and adviser-before=".into()),
        }
        Ok(())
    }
}

/// Whoever sits in the other chairs of a play-out. `reads`: how a move is read that they may not make themselves; without it, by their own chance of it.
#[derive(Clone)]
pub struct Them {
    pub plays: Shared,
    pub reads: Option<Arc<dyn ActionModel + Send + Sync>>,
}

pub fn unit(rng: &mut Rng) -> f64 {
    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// A move of a strategy's own, drawn by its chances.
pub fn plays(who: &(dyn Strategy + Send + Sync), state: &State, seat: usize, rng: &mut Rng, probs: &mut ActionProbs) -> Action {
    probs.clear();
    who.action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
    probs.sample(unit(rng)).expect("somebody decides")
}

/// By seat: every hand's chance to do what the seat did in this hand of poker, if it plays as `others`. A seat that isn't among those `of` it is asked about holds anything.
pub(crate) fn reach(public: &PublicState<'_>, of: &dyn Fn(usize) -> bool, others: &Them) -> Vec<Vec<f64>> {
    let all: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let mut at = rebuild(&config(public), &[], public.board());
    let mut out = vec![vec![1.0; NUM_COMBOS]; public.num_players()];
    for m in public.history() {
        let seat = m.seat as usize;
        if of(seat) {
            // Only hands that the board leaves are asked for.
            let board = at.board().to_vec();
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| out[seat][c] > 0.0 && !all[c].iter().any(|x| board.contains(x))).collect();
            let list: Vec<[Card; 2]> = live.iter().map(|&c| all[c]).collect();
            let mut p = vec![0.0; list.len()];
            match &others.reads {
                Some(file) => file.probs(&PublicState::new(&at), m.action, &list, &mut p),
                None => others.plays.action_prob_for_range(&PublicState::new(&at), m.action, &list, &mut p),
            }
            let mut next = vec![0.0; NUM_COMBOS];
            live.iter().zip(&p).for_each(|(&c, p)| next[c] = out[seat][c] * p);
            out[seat] = next;
        }
        at.apply(m.action).expect("it was played");
    }
    out
}

/// [`reach`] of everybody but the seat `me`, who holds anything, summed up as it goes. `None` if one of them never does what he did.
fn hands(public: &PublicState<'_>, me: usize, others: &Them) -> Option<Vec<Vec<f64>>> {
    let sums: Vec<Vec<f64>> = reach(public, &|seat| seat != me, others).iter().map(|w| w.iter().scan(0.0, |s, &x| { *s += x; Some(*s) }).collect()).collect();
    sums.iter().all(|s: &Vec<f64>| s[NUM_COMBOS - 1] > 1e-9).then_some(sums)
}

/// One way the others' hands and the rest of the board can be.
fn deal(board: &[Card], me: usize, own: [Card; 2], sums: &[Vec<f64>], rng: &mut Rng) -> Option<Deal> {
    let before = board.iter().chain(&own).fold(0u64, |u, &c| u | 1 << c);
    'again: for _ in 0..20_000 {
        let (mut used, mut hole) = (before, vec![own; sums.len()]);
        for seat in (0..sums.len()).filter(|&seat| seat != me) {
            let x = unit(rng) * sums[seat][NUM_COMBOS - 1];
            let hand = combo_cards(sums[seat].partition_point(|&s| s <= x).min(NUM_COMBOS - 1));
            let mask = 1u64 << hand[0] | 1 << hand[1];
            if used & mask != 0 {
                continue 'again;
            }
            used |= mask;
            hole[seat] = hand;
        }
        let mut five = [0; 5];
        five[..board.len()].copy_from_slice(board);
        for c in &mut five[board.len()..] {
            *c = loop {
                let x = (unit(rng) * 52.0) as Card;
                if used & 1 << x == 0 {
                    used |= 1 << x;
                    break x;
                }
            };
        }
        return Deal::new(&hole, five).ok();
    }
    None
}

/// What each move won, in big blinds, draw by draw.
pub struct Won(pub Vec<Vec<f32>>);

impl std::ops::Deref for Won {
    type Target = [Vec<f32>];
    fn deref(&self) -> &[Vec<f32>] {
        &self.0
    }
}

impl Won {
    pub fn mean(&self, a: usize) -> f64 {
        self.0[a].iter().map(|&x| x as f64).sum::<f64>() / self.0[a].len().max(1) as f64
    }

    /// How much more `a` wins than a mix of moves, on the draws that all of them have, and the error of that.
    pub fn ahead(&self, a: usize, mix: &[(usize, f64)]) -> (f64, f64) {
        let n = mix.iter().map(|m| self.0[m.0].len()).chain([self.0[a].len()]).min().unwrap_or(0);
        let (mut sum, mut squares) = (0.0, 0.0);
        for i in 0..n {
            let x = self.0[a][i] as f64 - mix.iter().map(|&(m, p)| p * self.0[m][i] as f64).sum::<f64>();
            sum += x;
            squares += x * x;
        }
        let n = n.max(2) as f64;
        (sum / n, ((squares / n - (sum / n).powi(2)).max(0.0) / (n - 1.0)).sqrt())
    }

    /// The move that wins most, and its lead over the mix `today` with the error of that.
    pub fn pick(&self, today: &[(usize, f64)]) -> Option<(usize, (f64, f64))> {
        let best = (0..self.0.len()).max_by(|&a, &b| self.mean(a).total_cmp(&self.mean(b)))?;
        Some((best, self.ahead(best, today)))
    }
}

/// What the files' play-outs won at the last few thousand questions, for advisers that ask some of the same files about the same hands ([`Adviser::sharing`]). `None`: that file never comes there.
/// And what was worked out on the last rivers.
pub struct PlayOuts(Mutex<Bounded<Option<Arc<Won>>>>, Arc<Rivers>);

impl Default for PlayOuts {
    fn default() -> PlayOuts {
        PlayOuts(Mutex::new(Bounded::new(1 << 13)), rivers())
    }
}

/// A decision on a river of two as one file sees it: how likely the other holds each hand, if he is that file, and what each move that was asked about wins with every hand of ours, in big blinds.
/// The cards of those who folded are left out, as search leaves them out.
struct River {
    hands: Hands,
    theirs: Vec<f64>,
    meets: Vec<f64>,
    won: Mutex<Vec<(Action, Vec<f32>)>>,
}

type Rivers = Mutex<Bounded<Option<Arc<River>>>>;

/// As many as an evening's kit has under way at once.
fn rivers() -> Arc<Rivers> {
    Arc::new(Mutex::new(Bounded::new(1 << 8)))
}

/// What each of `moves` pays whoever is to act at `public`, a river of two, and holds `own`, over every hand that the other can hold if he is one of `others`: [`Draws`] without the dice. `None` if he would never have come here.
pub fn worked_out(public: &PublicState<'_>, own: [Card; 2], file: &(dyn Strategy + Send + Sync), others: &Them, moves: &[Action]) -> Option<Won> {
    River::new(public, against(public)?, others)?.won(public, own, file, others, moves)
}

/// Who the one other is, on a river of two.
fn against(public: &PublicState<'_>) -> Option<usize> {
    let me = public.current_player().filter(|_| public.street() == Street::River)?;
    let mut others = (0..public.num_players()).filter(|&s| s != me && !public.is_folded(s));
    others.next().filter(|_| others.next().is_none())
}

impl River {
    /// `None` if `them` would never have come here.
    fn new(public: &PublicState<'_>, him: usize, them: &Them) -> Option<River> {
        let (hands, his) = (Hands::on(public.board()), reach(public, &|seat| seat == him, them).swap_remove(him));
        let theirs: Vec<f64> = hands.combos.iter().map(|&c| his[c]).collect();
        let meets = hands.meets(&theirs);
        (theirs.iter().sum::<f64>() > 1e-9).then(|| River { hands, theirs, meets, won: Mutex::new(Vec::new()) })
    }

    /// What `own` wins with each of `moves`, `file` playing on in its chair. Two equal draws a move, so that a lead has no error.
    fn won(&self, public: &PublicState<'_>, own: [Card; 2], file: &(dyn Strategy + Send + Sync), them: &Them, moves: &[Action]) -> Option<Won> {
        let h = self.hands.combos.binary_search(&combo_index(own[0], own[1])).ok().filter(|&h| self.meets[h] > 1e-12)?;
        let (me, bb, mut won) = (public.current_player()?, public.big_blind() as f64, self.won.lock().unwrap());
        let mut start = None;
        for &a in moves {
            if won.iter().all(|w| w.0 != a) {
                let mut next = start.get_or_insert_with(|| rebuild(&config(public), public.history(), public.board())).clone();
                next.apply(a).expect("a move of its own");
                let all = plays_on(&self.hands, &next, me, &AtOnce(file), &AtOnce(&*them.plays), &self.theirs, &vec![1.0; self.meets.len()]);
                won.push((a, all.iter().zip(&self.meets).map(|(v, m)| if *m > 1e-12 { (v / m / bb) as f32 } else { 0.0 }).collect()));
            }
        }
        Some(Won(moves.iter().map(|a| vec![won.iter().find(|w| w.0 == *a).expect("just worked out").1[h]; 2]).collect()))
    }
}

/// What each move of the player to act wins, in big blinds: draw by draw, all moves on the same draws. A move that is dropped gets no more of them.
pub struct Draws<'a> {
    public: &'a PublicState<'a>,
    me: usize,
    own: [Card; 2],
    file: &'a (dyn Strategy + Send + Sync),
    others: &'a Them,
    sums: Arc<Vec<Vec<f64>>>,
    moves: &'a [Action],
    rng: Rng,
    pub won: Won,
}

impl std::ops::Deref for Draws<'_> {
    type Target = Won;
    fn deref(&self) -> &Won {
        &self.won
    }
}

impl<'a> Draws<'a> {
    /// `file` plays on in the chair of whoever is to act at `public` and holds `own`. `None` if `others` would never have come here.
    pub fn new(public: &'a PublicState<'a>, own: [Card; 2], file: &'a (dyn Strategy + Send + Sync), others: &'a Them, moves: &'a [Action], seed: u64) -> Option<Draws<'a>> {
        let me = public.current_player()?;
        Some(Draws { public, me, own, file, others, sums: Arc::new(hands(public, me, others)?), moves, rng: Rng::new(seed), won: Won(vec![Vec::new(); moves.len()]) })
    }

    /// The same with no draws yet, and other dice.
    fn beside(&self, seed: u64) -> Draws<'a> {
        Draws { sums: Arc::clone(&self.sums), rng: Rng::new(seed), won: Won(vec![Vec::new(); self.moves.len()]), ..*self }
    }

    /// `n` draws for every move, in pieces with dice of their own, so that the answer doesn't hang on how many `cores` share them.
    fn in_pieces(mut self, n: usize, seed: u64, cores: usize) -> Option<Draws<'a>> {
        let every: Vec<usize> = (0..self.moves.len()).collect();
        let mut pieces: Vec<(Draws<'a>, usize, bool)> = (0..n.div_ceil(PIECE)).map(|k| (self.beside(mix(seed ^ (k as u64 + 1) << 8)), PIECE.min(n - k * PIECE), false)).collect();
        let share = pieces.len().div_ceil(cores);
        let play = |some: &mut [(Draws<'a>, usize, bool)]| some.iter_mut().for_each(|(its, n, done)| *done = its.more(*n, &every).is_some());
        std::thread::scope(|scope| {
            let mut shares = pieces.chunks_mut(share);
            let mine = shares.next();
            shares.for_each(|some| { scope.spawn(|| play(some)); });
            mine.map(play);
        });
        for (its, _, done) in pieces {
            self.won.0.iter_mut().zip(its.won.0).for_each(|(all, some)| all.extend(some));
            done.then_some(())?;
        }
        Some(self)
    }

    /// `n` draws more for the moves `of`.
    pub fn more(&mut self, n: usize, of: &[usize]) -> Option<()> {
        let cfg = config(self.public);
        let bb = self.public.big_blind() as f64;
        let me = self.me;
        let mut probs = ActionProbs::new();
        for _ in 0..n {
            let deal = deal(self.public.board(), me, self.own, &self.sums, &mut self.rng)?;
            let mut start = State::new(&cfg, deal).expect("a table");
            self.public.history().iter().for_each(|m| start.apply(m.action).expect("it was played"));
            let again = self.rng.next_u64();
            for &a in of {
                let (mut s, mut rng) = (start.clone(), Rng::new(again));
                s.apply(self.moves[a]).expect("a move of its own");
                let won = loop {
                    if s.is_folded(me) {
                        break -(s.committed()[me] as f64);
                    }
                    let Some(seat) = s.current_player() else { break s.payouts(&EvalRanker).expect("over")[me] as f64 };
                    let action = plays(if seat == me { self.file } else { &*self.others.plays }, &s, seat, &mut rng, &mut probs);
                    s.apply(action).expect("a move");
                };
                self.won.0[a].push((won / bb) as f32);
            }
        }
        Some(())
    }

    /// The best move, after no more than `most` draws a move: 500 for each, then twice as many as long as two moves are close. `keep` are played on with to the end.
    pub fn best(&mut self, most: usize, keep: &[usize]) -> Option<usize> {
        let mut left: Vec<usize> = (0..self.moves.len()).collect();
        let mut n = 500.min(most);
        self.more(n, &left)?;
        loop {
            let best = *left.iter().max_by(|&&a, &&b| self.mean(a).total_cmp(&self.mean(b))).expect("a move");
            let close: Vec<usize> = left.iter().copied().filter(|&a| a != best && { let (d, e) = self.ahead(best, &[(a, 1.0)]); d < 4.0 * e }).collect();
            if close.is_empty() || 2 * n > most {
                return Some(best);
            }
            left = (0..self.moves.len()).filter(|a| *a == best || close.contains(a) || keep.contains(a)).collect();
            self.more(n, &left)?;
            n *= 2;
        }
    }
}

/// Whether `action` puts all of our chips behind in, or all that anybody else has.
pub fn all_in(public: &PublicState<'_>, action: Action) -> bool {
    let (Action::RaiseTo(to), Some(me)) = (action, public.current_player()) else { return false };
    let theirs = (0..public.num_players()).filter(|&seat| seat != me && !public.is_folded(seat)).map(|seat| public.stacks()[seat] + public.bets()[seat]).max();
    to >= public.stacks()[me] || theirs.is_some_and(|most| to >= most)
}

/// The first two cards that are the same starting hand.
fn starting_hand(own: [Card; 2]) -> [Card; 2] {
    let (ranks, suited) = (own.map(rank_of), suit_of(own[0]) == suit_of(own[1]));
    [card(ranks[0].max(ranks[1]), 0), card(ranks[0].min(ranks[1]), u8::from(!suited))]
}

/// How often it was asked, and what became of it.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Counts {
    pub asked: u64,
    /// Decisions at which the files gave a move that is played.
    pub agreed: u64,
}

static WHILE: [AtomicU64; 2] = [AtomicU64::new(0), AtomicU64::new(0)];

/// With `adviser-when=shut`: at how many decisions at the table the second file was asked, and at how many it wasn't for the open council alone. Only to say how often that is.
pub fn asked_and_not() -> [u64; 2] {
    [WHILE[0].load(Relaxed), WHILE[1].load(Relaxed)]
}

/// One more decision at the table for [`asked_and_not`].
pub(crate) fn count(open: bool) {
    WHILE[usize::from(open)].fetch_add(1, Relaxed);
}

/// Our own file and one or more others, asked together ([module](self)).
pub struct Adviser {
    words: Words,
    ours: Them,
    others: Vec<Them>,
    menus: Arc<dyn Offers + Send + Sync>,
    /// What was answered, by the decision, our cards and the mix that the thinking would play.
    had: Mutex<Bounded<Option<Action>>>,
    counts: [AtomicU64; 2],
    /// Where the play-outs are looked up before they are played, if others ask too.
    shared: Option<Arc<PlayOuts>>,
    rivers: Arc<Rivers>,
}

/// The answers it keeps.
const ANSWERS: usize = 1 << 16;

impl Adviser {
    /// `others`: the second file and those beside it. `menus`: our own file's bets.
    pub fn new(words: Words, ours: Them, others: Vec<Them>, menus: Arc<dyn Offers + Send + Sync>) -> Adviser {
        assert_eq!(others.len(), 1 + words.and.len(), "as many files as the words name");
        Adviser { words, ours, others, menus, had: Mutex::new(Bounded::new(ANSWERS)), counts: Default::default(), shared: None, rivers: rivers() }
    }

    /// The same, to the last digit, looking in `shared` before it plays anything out. Everybody who shares it must be on the same file of our own.
    pub fn sharing(mut self, shared: Arc<PlayOuts>) -> Adviser {
        self.rivers = Arc::clone(&shared.1);
        self.shared = Some(shared);
        self
    }

    pub fn words(&self) -> &Words {
        &self.words
    }

    pub fn counts(&self) -> Counts {
        let [asked, agreed] = [0, 1].map(|i: usize| self.counts[i].load(Relaxed));
        Counts { asked, agreed }
    }

    /// Whether it is asked on this street.
    pub fn on(&self, street: Street) -> bool {
        match street {
            Street::Preflop => self.words.before != Before::Off,
            _ => self.words.streets[street.index() - 1],
        }
    }

    /// The move that the files give for whoever is to act at `public` with `own`, where the thinking would play the mix `today`; `None`: `today` stands. `new`: the
    /// bets there that the thinking has and no file knows.
    pub fn says(&self, public: &PublicState<'_>, own: [Card; 2], today: &ActionProbs, new: &[Action]) -> Option<Action> {
        if !self.on(public.street()) {
            return None;
        }
        let own = if public.street() == Street::Preflop { starting_hand(own) } else { own };
        let combo = combo_index(own[0], own[1]);
        let place = table_key(public, public.history().len(), public.street());
        let bits = today.as_slice().iter().map(|&(a, p)| format!("{a}{:x}", p.to_bits())).collect::<Vec<_>>().join(",");
        let key = format!("{combo}|{place}|{bits}|{}", new.len());
        let had = self.had.lock().unwrap().get(&key);
        had.unwrap_or_else(|| {
            let says = self.ask(public, own, today, new, place.bytes().fold(mix(self.words.salt) ^ combo as u64, |h, b| mix(h.wrapping_add(0x9E37_79B9_7F4A_7C15) ^ b as u64)));
            self.counts[0].fetch_add(1, Relaxed);
            self.counts[1].fetch_add(says.is_some() as u64, Relaxed);
            self.had.lock().unwrap().insert(key, says);
            says
        })
    }

    /// All play-outs of `moves` with the file of this `number`, our own being 0. `None` if it would never have come here.
    fn played(&self, public: &PublicState<'_>, own: [Card; 2], number: usize, moves: &[Action], seed: u64) -> Option<Arc<Won>> {
        let them = number.checked_sub(1).map_or(&self.ours, |k| &self.others[k]);
        let play = || Some(Arc::new(Draws::new(public, own, &*self.ours.plays, them, moves, seed)?.in_pieces(self.words.plays, seed, self.words.cores)?.won));
        let of = match number {
            0 => ("", ""),
            1 => (self.words.file.as_str(), self.words.cards.as_str()),
            k => (self.words.and[k - 2].0.as_str(), self.words.and[k - 2].1.as_str()),
        };
        let place = || table_key(public, public.history().len(), public.street());
        if let Some(him) = against(public).filter(|_| self.words.exact) {
            let key = format!("{of:?}|{}", place());
            let had = self.rivers.lock().unwrap().get(&key);
            let river = had.unwrap_or_else(|| {
                let new = River::new(public, him, them).map(Arc::new);
                self.rivers.lock().unwrap().insert(key, new.clone());
                new
            })?;
            return river.won(public, own, &*self.ours.plays, them, moves).map(Arc::new);
        }
        let Some(shared) = &self.shared else { return play() };
        let key = format!("{of:?}|{seed}|{}|{}|{moves:?}|{}", self.words.plays, combo_index(own[0], own[1]), place());
        let had = shared.0.lock().unwrap().get(&key);
        had.unwrap_or_else(|| {
            let won = play();
            shared.0.lock().unwrap().insert(key, won.clone());
            won
        })
    }

    fn ask(&self, public: &PublicState<'_>, own: [Card; 2], today: &ActionProbs, new: &[Action], seed: u64) -> Option<Action> {
        let mut file = ActionProbs::new();
        self.ours.plays.action_probs(public, own, &mut file);
        // Every move of the menu here, also those that our file never makes with this hand, and whatever the thinking makes.
        let mut offered = Vec::new();
        self.menus.offer(&rebuild(&config(public), public.history(), public.board()), &mut offered);
        let legal = public.legal_actions();
        let mut moves: Vec<Action> = Vec::new();
        for a in file.as_slice().iter().map(|x| x.0).chain(offered).chain(today.as_slice().iter().map(|x| x.0)) {
            if legal.allows(a) && !moves.contains(&a) {
                moves.push(a);
            }
        }
        // Every move has the same dice whoever stands beside it, so what can't be picked and isn't in the mix needn't be played out.
        moves.retain(|&a| self.words.among == 0.0 || today.prob(a) > 0.0);
        if moves.len() < 2 {
            return None;
        }
        let mix_now: Vec<(usize, f64)> = today.as_slice().iter().filter(|x| x.1 > 0.0).filter_map(|x| Some((moves.iter().position(|&a| a == x.0)?, x.1))).collect();
        // The files with dice of their own, our own file first.
        let mut files = (0..=self.others.len()).map(|k| (k, mix(seed ^ (k as u64 + 1))));
        let fits = |a: usize| !all_in(public, moves[a]) && !new.contains(&moves[a]) && file.prob(moves[a]) >= self.words.least && today.prob(moves[a]) >= self.words.among;
        match self.words.form {
            Form::Agree => {
                let picks = |(file, seed)| {
                    let (best, (lead, error)) = self.played(public, own, file, &moves, seed)?.pick(&mix_now)?;
                    (fits(best) && lead > self.words.lead * error && lead >= self.words.blinds).then_some(best)
                };
                // Where one of them has nothing to say, the next needn't be asked.
                let first = picks(files.next()?)?;
                files.all(|of| picks(of) == Some(first)).then(|| moves[first])
            }
            Form::Mean => {
                let may: Vec<usize> = (0..moves.len()).filter(|&a| fits(a)).collect();
                if may.is_empty() {
                    return None;
                }
                // Of every move the leads of all files summed up, and the squares of their errors.
                let mut sums = vec![(0.0, 0.0); may.len()];
                for (file, seed) in files {
                    let draws = self.played(public, own, file, &moves, seed)?;
                    sums.iter_mut().zip(&may).for_each(|(sum, &a)| { let (lead, error) = draws.ahead(a, &mix_now); *sum = (sum.0 + lead, sum.1 + error * error) });
                }
                let (&best, (lead, squares)) = may.iter().zip(sums).max_by(|x, y| x.1.0.total_cmp(&y.1.0))?;
                (lead > self.words.lead * squares.sqrt() && lead >= self.words.blinds * (self.others.len() + 1) as f64).then(|| moves[best])
            }
            Form::Least => {
                // The moves that everybody so far has ahead by more than the errors asked for, each with its smallest lead.
                let mut good: Vec<(usize, f64)> = (0..moves.len()).filter(|&a| fits(a)).map(|a| (a, f64::INFINITY)).collect();
                for (file, seed) in files {
                    // Where nothing is left, the next needn't be asked.
                    if good.is_empty() {
                        return None;
                    }
                    let draws = self.played(public, own, file, &moves, seed)?;
                    good.retain_mut(|(a, least)| { let (lead, error) = draws.ahead(*a, &mix_now); *least = least.min(lead); lead > self.words.lead * error && lead >= self.words.blinds });
                }
                good.into_iter().max_by(|x, y| x.1.total_cmp(&y.1)).map(|(a, _)| moves[a])
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_words_are_read_and_wrong_ones_refused() {
        let mut words = Words::parse("a/second.bps?tables=cards/k60").unwrap();
        assert_eq!((words.file.as_str(), words.cards.as_str(), words.plays, words.lead, words.least, words.among, words.salt, words.streets), ("a/second.bps", "cards/k60", 1000, 1.0, 0.0, 0.0, 1, [true; 3]));
        for (key, value) in [("plays", "4000"), ("lead", "2.5"), ("blinds", "0.5"), ("least", "0.01"), ("among", "0.03"), ("salt", "7"), ("cores", "4"), ("streets", "flop+turn")] {
            words.read(key, value).unwrap();
        }
        assert_eq!((words.plays, words.lead, words.blinds, words.least, words.among, words.salt, words.streets, words.cores), (4000, 2.5, 0.5, 0.01, 0.03, 7, [true, true, false], 4));
        assert_eq!((words.and.len(), words.form, words.many, words.before), (0, Form::Agree, Many::Off, Before::Off));
        for (value, many) in [("on", Many::On), ("only", Many::Only), ("off", Many::Off)] {
            words.read("many", value).unwrap();
            assert_eq!(words.many, many);
        }
        for (value, before) in [("on", Before::On), ("raised", Before::Raised), ("off", Before::Off)] {
            words.read("before", value).unwrap();
            assert_eq!(words.before, before);
        }
        words.read("streets", "none").unwrap();
        assert_eq!(words.streets, [false; 3]);
        for (value, shut) in [("shut", true), ("always", false)] {
            words.read("when", value).unwrap();
            assert_eq!(words.shut_only, shut);
        }
        for (key, value) in [("and", "a/third.bps?tables=cards/k40"), ("form", "mean"), ("and", "b?tables=c")] {
            words.read(key, value).unwrap();
        }
        assert_eq!((words.and, words.form), (vec![("a/third.bps".into(), "cards/k40".into()), ("b".into(), "c".into())], Form::Mean));
        let mut words = Words::parse("a?tables=b").unwrap();
        for (key, value) in [("when", "open"), ("many", "3"), ("before", "flop"), ("streets", "none+flop"), ("and", "third.bps"), ("form", "median"), ("plays", "10"), ("lead", "-1"), ("blinds", "-0.5"), ("least", "0.9"), ("among", "0.9"), ("salt", "x"), ("cores", "0"), ("streets", "preflop"), ("what", "1")] {
            assert!(words.read(key, value).is_err(), "{key}={value}");
        }
        for wrong in ["", "file", "file,", ",cards", "a,b,c"] {
            assert!(Words::parse(wrong).is_err(), "{wrong:?}");
        }
    }
}

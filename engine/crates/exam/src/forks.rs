//! What a bot that thinks wins more than its plain file, counted at the forks alone (`docs/research/runs/exam/thinker/README.md`).
//!
//! **The idea.** Let the bot play its hands. Wherever it would play otherwise than the plain file, play both moves out many times,
//! *with the plain file in the bot's seat from there on*, and add up the differences. That sum is, on average, exactly what the bot
//! wins more than the plain file:
//!
//! ```text
//! bot - file = the mean, over hands the bot plays, of the sum over its decisions of
//!              (value of the bot's mix of moves - value of the file's mix), both valued with the file playing on
//! ```
//!
//! Each term is what changes when the bot plays one decision more itself, so the terms add up to the whole and nothing is counted
//! twice. (In the literature: the performance difference lemma.) Nothing is left out either: a later move of the bot's is counted
//! at its own decision. `tests/forks.rs` checks it to the last digit on small games.
//!
//! **What it needs**: that the file, the cards and the others don't remember. The bot may. (Others who do: [`Five::People`].) No play-out asks the bot to think.
//!
//! **Calmer still.** Every term may be averaged over whatever the bot can't influence. [`Hands`] says over what: the cards to
//! come (always), our own hand by the bot's own chances, and the others' hands by theirs.
//!
//! Two seatings, as in the exam: the bot alone among five others, or one of the others alone among five of the bot, whose chips
//! then count. In the second an attacker may sit alone ([`Five::Attacker`], LBR6): against the bot he knows the bot, against the
//! file the file. He plays otherwise against the bot, so his own forks count too, and the play-outs go on with the attacker who
//! knows the file. The sum is what he wins more from the bot than from its file.
//!
//! **Two bots against each other** ([`Five::Bot`]): one bot alone among five of another. Every seat that plays otherwise than the plain file has
//! forks, all counted in the chips of seat 0, and the play-outs go on with the plain file in all six seats. Six plain files win nothing from each
//! other, so the sum is what the one bot wins from the five. The two may stand on different files: one of them, or neither, plays as the plain one.

use std::cell::RefCell;
use std::sync::Arc;
use std::time::Instant;

use arena::{all_in_equity, mix, Agent, Player, Stacks, View, DEFAULT_MAX_RUNOUTS};
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use lbr6::{Lbr6, Lbr6Config, StreetPolicy};
use nlhe::{Action, Card, Chips, Config, EvalRanker, Move, Rng, State, Street, MAX_PLAYERS};
use search::quality::rest::{self, Rest};
use search::table::RoundRoot;

use crate::late::{Late, Who};
use crate::moods::Moody;
use crate::open_book::{Open, CALL, CHECK, FOLD, RAISE};
use crate::people::unit;
use crate::tables::{table, Kind, OTHERS};
use crate::truth::{reach, Weak};

/// Any strategy that says its chances.
pub type Shared = Arc<dyn Strategy + Send + Sync>;

/// Who sits at a table number.
pub type Seats = Arc<dyn Fn(u64) -> Result<Vec<Agent>, String> + Send + Sync>;

/// The five others, or the one in the other seating.
#[derive(Clone)]
pub enum Five {
    /// A new table of weak players for every number.
    Weak(Kind),
    /// So many of these weak players, and copies of one strategy in the other chairs. The weak ones are those of [`Five::Weak`] at the same number who
    /// have these chairs, and they move on by a chair from one number to the next ([`weak_chairs`]).
    Mixed(Kind, usize, Shared),
    /// Copies of one strategy.
    Strong(Shared),
    /// Five for every number who may remember. They go through the hands with the plain file at the table, and every bot meets them in the mood
    /// that these hands have left them in: the same people for all, so the count stays exact hand by hand. What it leaves out is how a bot
    /// itself changes their mood. Their own way of deciding must change nothing in them (`act`). Their hands can be averaged if somebody asks them
    /// what they do with each ([`Job::asked`]).
    People(Seats),
    /// The same, for one that thinks for seconds: in the play-outs, hundreds for each fork, they play on as the plain file does. **Not exact:** a
    /// fork is then worth what it is worth against the file from there on.
    Thinkers(Shared),
    /// The same, and nearer to the truth where two are held against each other ([`Plays::Versus`]): in the play-outs the five think on to the end of the street that the fork is on, a last
    /// card of two is worked out with their own play ([`Job::rivers`]), and only from the next street on the file plays for them. In a hand that the bot has left
    /// the file plays for them too, so that nobody thinks for nothing; the bot's notes then are of such hands.
    Minds(Shared),
    /// LBR6, who knows who he plays against. Only alone among five of the bot.
    Attacker(Arc<Lbr6Config>),
    /// Five of another bot, who says its chances for every hand; it may remember, then each of the five has its own notes.
    Bot(Arc<Arm>),
}

/// Which of the five others are weak at a mixed table of this number: spread out, one chair further in every number, so that nobody always sits behind them
/// (as `council/examples/room.rs` seats them).
pub fn weak_chairs(weak: usize, number: u64) -> [bool; OTHERS] {
    let mut out = [false; OTHERS];
    [0, 2, 4, 1, 3][..weak].iter().for_each(|k| out[(k + (number % OTHERS as u64) as usize) % OTHERS] = true);
    out
}

/// A player with a memory of its table, who says its chances for the hand it holds. A hand is played to its end for it, also when
/// it is out, and `chances` is asked at each of its decisions once.
pub trait Remembers: Send {
    fn begin_session(&mut self, session: u64);
    fn begin_hand(&mut self, view: &View<'_>);
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)>;
    fn end_hand(&mut self, view: &View<'_>);
    /// How it plays the hand that has just begun with every hand it could hold, if it can say so. Its own hand is then averaged too.
    fn this_hand(&self) -> Option<Shared> {
        None
    }
    /// The rest of the hand isn't looked at ([`Job::whole_from`]): it may play on without thinking.
    fn rest(&mut self) {}
    /// The two bots that are held against each other in this chair ([`Plays::Versus`]).
    fn two(&mut self) -> Option<&mut Versus> {
        None
    }
}

/// Two bots in one chair: what the first wins more than the second, on the same hands ([`Plays::Versus`]). A coin says before each hand which of them
/// plays it; the other one is asked everything too and takes notes of the same hands. Or it plays the same cards by itself afterwards, and takes notes of
/// that ([`Plays::Apart`]).
pub struct Versus {
    minds: [Box<dyn Remembers>; 2],
    leads: usize,
    apart: bool,
}

impl Remembers for Versus {
    fn begin_session(&mut self, session: u64) {
        self.minds.iter_mut().for_each(|m| m.begin_session(session))
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.minds.iter_mut().for_each(|m| m.begin_hand(view))
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let [a, b] = &mut self.minds;
        if self.apart {
            return [a, b][self.leads].chances(view);
        }
        let said = [a.chances(view), b.chances(view)];
        said.into_iter().nth(self.leads).expect("two")
    }
    fn end_hand(&mut self, view: &View<'_>) {
        if self.apart {
            return self.minds[self.leads].end_hand(view);
        }
        self.minds.iter_mut().for_each(|m| m.end_hand(view))
    }
    fn this_hand(&self) -> Option<Shared> {
        self.minds[self.leads].this_hand()
    }
    fn rest(&mut self) {
        self.minds.iter_mut().for_each(|m| m.rest())
    }
    fn two(&mut self) -> Option<&mut Versus> {
        Some(self)
    }
}

impl Remembers for council::agent::Adviser {
    fn begin_session(&mut self, session: u64) {
        Self::begin_session(self, session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Self::begin_hand(self, view)
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        Self::chances(self, view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Self::end_hand(self, view)
    }
}

/// Any player: by the chances it reports for its move ([`Player::probabilities`]), or else by the move itself, which gives the same
/// mean with more noise.
pub struct Acts(pub Box<dyn Player>);

impl Remembers for Acts {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let action = self.0.act(view);
        self.0.probabilities().map_or_else(|| vec![(action, 1.0)], |p| p.to_vec())
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view)
    }
}

/// Somebody who also remembers what it thought earlier in the hand, made fit for [`Five::People`]: each of its decisions is made by a copy as it was
/// when the hand began. So asking changes nothing in it, and its mood still goes from hand to hand.
#[derive(Clone)]
pub struct Anew<P>(pub P);

impl<P: Player + Clone> Player for Anew<P> {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view)
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0.clone().act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view)
    }
}

/// How a bot plays.
pub enum Plays {
    /// It says its chances for every hand it could hold.
    Every(Shared),
    /// For the hand it holds alone (a searcher that thinks about its own hand). That hand then stays as it was dealt.
    One(Shared),
    /// It says its chances for every hand, and each seat has a strategy of its own: councils whose notes stay as they are.
    Seats(Frozen),
    /// The same as the second, and it remembers. A table number is a session for it.
    Remembers(New),
    /// What the first of two such bots wins more than the second, both of which can say how they play every hand ([`Remembers::this_hand`]). Counted for
    /// each by itself, two that hardly differ go apart after the first other move and add up the luck of two different hands. Here they judge the same
    /// hands: a coin says who plays, and at each decision the forks of the first count as many times as it comes here more often than the
    /// two together do on average, less those of the second in the same way. So where both come as often and play alike nothing is left, not even
    /// noise. The mean is the same as that of the two counts' difference; `tests/forks.rs` checks it.
    Versus([New; 2]),
    /// The same for two that don't keep the same books, such as councils with other prices: what such a bot may do next depends on the hands it has played
    /// itself. So each goes through the whole session by itself, on the same cards and dice, and its notes are of its own hands alone. Each hand is judged in one
    /// chair as above, both with the notes that they have come to it with. As the cards of a hand know nothing of the notes before it, the mean is exactly
    /// that of the two counts' difference. The chips are those of the two hands, the one less the other.
    Apart([New; 2]),
}

/// Makes a bot that remembers, new for every table number.
pub type New = Arc<dyn Fn() -> Box<dyn Remembers> + Send + Sync>;

/// A bot that is measured against the plain file.
pub struct Arm {
    pub plays: Plays,
    /// It plays as the file before the flop. Checked at every decision with the hand that was dealt.
    pub same_before_flop: bool,
}

impl Arm {
    /// Its strategy in this seat, if other hands can be asked about.
    fn every(&self, seat: usize) -> Option<&Shared> {
        match &self.plays {
            Plays::Every(s) => Some(s),
            Plays::Seats(s) => s[seat].as_ref(),
            _ => None,
        }
    }
}

/// The bots with a memory, by seat.
type Minds = Vec<Option<Box<dyn Remembers>>>;

/// Who sits where: nobody changes the seat, the button moves.
const IDS: [u32; MAX_PLAYERS] = [0, 1, 2, 3, 4, 5];

/// How one decision is averaged. Every way has the same mean.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Hands {
    /// Everybody holds what they were dealt.
    Dealt,
    /// The seat that decides holds any hand it could have here, by the bot's chances.
    Own,
    /// So does everybody still in, by their own chances.
    All,
}

impl Hands {
    pub const WAYS: [Hands; 3] = [Hands::Dealt, Hands::Own, Hands::All];
}

pub struct Job {
    /// The plain file: it plays on in every play-out, and its chips are the bots' yardstick.
    pub plain: Shared,
    pub arms: Vec<Arm>,
    pub five: Five,
    /// What an attacker plays on the streets that aren't his own (fcpa6: before the flop), as `search lbr6`'s `--play` does. `None`: the plain file.
    pub his: Option<Shared>,
    /// One of the others alone among five of the bot.
    pub lone: bool,
    /// Who the weak players are: a tuning seed of the exam's.
    pub players: u64,
    /// Every card and draw.
    pub seed: u64,
    /// Hands for each table number.
    pub hands: u64,
    /// What everybody sits down with in every hand. [`Stacks::Equal`]: 100 big blinds, as in the exam (others: `docs/research/runs/stack_sizes/README.md`).
    pub stacks: Stacks,
    /// What the seat whose chips count sits down with, in chips, whatever the others have (the same page, "How much to bring"). `None`: as [`Job::stacks`] says.
    pub own: Option<Chips>,
    /// How many sit at the table, the measured one and the first of the others: 2 to [`OTHERS`] + 1. The other chairs are empty. Every exam has all six; for
    /// fewer see `docs/research/runs/empty_chair/README.md`.
    pub chairs: usize,
    /// Pairs of play-outs for each fork and way.
    pub pairs: usize,
    /// The ways of averaging that are worked out. The others read 0.
    pub ways: Vec<Hands>,
    /// Of the hands that a bot could hold in the chair of two ([`Plays::Apart`], [`Plays::Versus`]) only those of one part in so many are asked about: the part in which the
    /// hand lies that it was dealt ([`part_of`]). 1: all of them. The mean stays what it is: the parts are fixed before a card is dealt, so once it is known in which of
    /// them the dealt hand lies, every hand of that part is as likely as it was. What is left out only makes a figure a little less sure, and a bot that plans its next
    /// moves needs nearly all its time for these questions. Every chip, move and pot stays the same.
    pub own_parts: usize,
    /// For two bots in one chair ([`Plays::Versus`], [`Plays::Apart`]) alone: a river that starts with two players is played with this many last cards, the dealt one and others drawn
    /// from what is left of the deck, no card twice, each to its end with dice of its own, and each counts a part. The mean stays what it is, for any of them could as well have been dealt. On the last card a move
    /// is worth the whole pot or nothing and hardly takes any thinking, so this is the cheapest way to a calmer figure. 1: the dealt one alone. Only among others who say their
    /// chances ([`Five::Strong`], [`Five::Minds`]). Every chip, move and pot of the hand itself stays the same.
    pub last_cards: usize,
    /// The people of [`Five::People`] once more, for [`Hands::All`]: they go through the same hands in the same chairs, so they are in the same mood, and are
    /// asked with every hand what they would have done, [`ASKED`] times if they can't say their chances. **Nearly exact:** their chances of having each
    /// hand are then counted, not known. `None`: their hands stay as they were dealt.
    pub asked: Option<Moody>,
    /// A hand whose pot at the flop is smaller than this many big blinds is looked at with a chance of its pot over this, and then
    /// counts as many times more. 0: every hand. A bot that remembers sees every hand to its end and plays on in one that isn't looked at,
    /// or in which nothing can count any more because the one who sits alone has folded, by its cheaper play if it has one
    /// ([`Remembers::rest`]); a bot without a memory that sits with it ([`Five::Bot`]) then plays the plain file. Its notes then come partly from hands played so, the one thing in here that isn't exact for it. With
    /// [`Job::side`] hands it is.
    pub whole_from: f64,
    /// A bot that remembers thinks in the hands that aren't looked at too ([`Job::whole_from`]), so its notes are its own. Slower, and nothing is left that
    /// isn't exact for it.
    pub awake: bool,
    /// For two bots in one chair ([`Plays::Versus`]) that can differ only on streets that begin with three or more in (`adviser-many=only`, and nothing else between them): on a street
    /// that begins with two, if both have played the hand alike so far with every hand they could hold, nothing can count any more, and the rest is played as one that isn't looked at
    /// ([`Job::whole_from`], [`Job::awake`]). It saves most of the thinking and changes no figure but by the notes. **Whoever asks for it has to know that they can't differ there.**
    pub from_three: bool,
    /// For one alone among five of a bot ([`Five::Bot`]), who says his chances for every hand and who plays as the file but for moves before the flop that the file never makes
    /// ([`crate::tricks`], `chart`): only what follows such a move is looked at, so a row says what he wins **more than the file in his chair**, on the same cards. Until he comes to a
    /// decision with such a move in it, and after any other move of his, he and the file in his chair are the same player and nothing counts; what is left of the hand is played as one that isn't
    /// looked at ([`Job::whole_from`], [`Job::awake`]). Checked at every one of these decisions: a move that the file knows, but a fold, he has to make with every hand as often as the file.
    pub from_new: bool,
    /// The last street whose decisions are looked at. Later ones count nothing, and a bot that remembers plays them by its cheaper play
    /// ([`Remembers::rest`]), so its chips aren't its own any more. The sums of the streets that are looked at stay what they are: nothing that is
    /// played later in the hand is in them. (The notes of one that remembers come partly from hands played so, as with [`Job::whole_from`].)
    pub until: Street,
    /// Beside each hand of the table this many more are dealt with the same button, which nobody remembers: a bot plays them with its notes
    /// as they stood when the hand began ([`Remembers::this_hand`]). The mean of them all counts as the one hand. A bot that remembers then
    /// looks at every hand of its session itself, so its notes are its own, and small pots are looked at less often ([`Job::whole_from`]) in
    /// the hands beside it alone. That is exact: a note is only ever read here, never made.
    pub side: u64,
    /// The kind of a decision, 0 to [`PILES`] - 1: the forks are added up by it too.
    pub pile: Option<Pile>,
    /// For two bots in one chair ([`Plays::Versus`]) alone: a river that starts with two players isn't priced fork by fork but worked out over every hand of
    /// both ([`search::quality::rest`]), so whether the other one happens to hold the better hand is no luck in it any more. `None`: fork by fork, as every
    /// other bot. Only against others who say their chances ([`Five::Strong`], [`Five::Minds`]) or can be asked any time ([`Five::Weak`]), or some of both ([`Five::Mixed`]).
    pub rivers: Option<Rivers>,
    /// For two bots in one chair alone, too: a turn that starts with two players is worked out to the end of the hand, over every hand of both and every line of play ([`crate::late`]).
    /// Nothing is priced fork by fork in such a hand any more, and it is played on without thinking (but see [`Job::awake`]). Only for two that play alike up to there, and against
    /// others who say their chances; every other turn goes fork by fork. All of it stands under the turn in [`Sums::streets`]. A river of two whose turn had more players is worked out in
    /// the same way, and always looked at.
    pub turns: Option<Turns>,
}

/// How a turn of two is worked out ([`Job::turns`]).
#[derive(Clone)]
pub struct Turns {
    /// In big blinds: a turn with this much in the pot, or more, is always worked out. A smaller one is so much more seldom, and counts so many times.
    pub pot: f64,
    /// So many river cards, the same ones for both bots and after every line.
    pub rivers: usize,
    /// Lines that come up more rarely than this are played on by the file.
    pub rare: f64,
    /// Every spot is worked out a second time ([`Sums::thinks`]), with this one in his place from its first decision on, whichever of the two sits there: say a searcher on his file, who
    /// thinks about a bet that the file would read as another one. Up to there he has played as he is. In rare lines the file plays for him. (That he thinks after such a bet alone would be
    /// no fair question: then the one who makes it meets a stronger player than the other.)
    pub thinks: Option<Shared>,
}

/// How a river of two is worked out ([`Job::rivers`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Rivers {
    /// How often a weak player is asked with each hand what it does. It can't say its chances, and the sizes of its bets are put together to a few
    /// ([`crate::truth::Weak`]): the one thing in here that isn't exact.
    pub draws: u64,
    /// Lines that come up more rarely than this, in a share of the river's play, are played on by the file ([`Rest::rare`]).
    pub rare: f64,
}

/// Says of which kind a decision is, from what everybody can see.
pub type Pile = Box<dyn Fn(&PublicState<'_>) -> usize + Send + Sync>;
pub const PILES: usize = 24;

/// The forks of one kind of decision.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Heap {
    /// Decisions of this kind, and those where some hand would play otherwise.
    pub decisions: u64,
    pub forks: u64,
    /// How far the two mixes are apart at these forks, added up: 1 for a fork where they never make the same move.
    pub apart: f64,
    /// Their sum by the last of the ways that are worked out, in chips.
    pub value: f64,
}

/// A bot with its notes as they stood when a hand began, by seat.
pub type Frozen = [Option<Shared>; MAX_PLAYERS];

/// What one bot's hands of one table number add up to, in chips.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Sums {
    /// The bot's chips minus the plain file's on the same cards and dice, all-in equity in place of the run-outs.
    pub chips: f64,
    /// The sum of its forks, by [`Hands::WAYS`].
    pub ways: [f64; 3],
    /// The variance that the play-outs themselves add to each.
    pub noise: [f64; 3],
    /// The last of the ways that are worked out, by street.
    pub streets: [f64; 4],
    /// The same as the last of `ways` in the spots of [`Job::turns`], with [`Turns::thinks`] in his place.
    pub thinks: f64,
    /// The same way by [`Job::pile`].
    pub piles: [Heap; PILES],
    /// Decisions looked at, and those where some hand would play otherwise.
    pub decisions: u64,
    pub forks: u64,
    /// Decisions where the bot, asked about all its hands at once, says something else for the hand it holds than when it plays it.
    /// Then the sum isn't about the bot that plays. It must stay 0.
    pub odd: u64,
    /// The last of the ways for two in one chair, by the first step in which they differ with a hand ([`First`]): street, kind, how often. What the two do later with that
    /// hand stands there too, so without a class of steps the first bot wins this much less, if it then plays the hand on as the second does. All together they are `ways`.
    pub first: [[f64; 12]; 4],
    /// The pot at the first decision looked at, of one hand. 0 in a sum of hands.
    pub pot: f64,
    /// The pot at the flop, of one hand, if there was a decision after it. 0 in a sum of hands.
    pub flop: f64,
    /// Seconds in the bot's own thinking, and in the play-outs.
    pub thinking: f64,
    pub pricing: f64,
}

/// What moves are called in [`Fork::kinds`]. A raise is new if the file plays it with less than 1% of this hand.
pub const KINDS: [&str; 5] = ["fold", "check", "call", "raise", "new raise"];

/// The first step in which the two in one chair differ with a hand: the move that the first of them makes more often by the most, and how often the second makes it.
/// A place in [`Sums::first`]: the street, then three for each of fold, check, call and raise: under 1 in 100, under 1 in 10, more often.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct First(u8);

impl First {
    pub const OFTEN: [f64; 2] = [0.01, 0.1];

    /// `None` if the two chances of every move are the same. `(move, the first one's chance, the second one's)`.
    fn of(street: Street, moves: impl Iterator<Item = (Action, f64, f64)>) -> Option<First> {
        let (action, more, often) = moves.map(|(m, a, b)| (m, a - b, b)).max_by(|x, y| x.1.total_cmp(&y.1))?;
        let kind = match action {
            Action::Fold => 0,
            Action::Check => 1,
            Action::Call => 2,
            Action::RaiseTo(_) => 3,
        };
        let band = First::OFTEN.iter().filter(|&&x| often >= x).count();
        (more > ROUNDING).then_some(First((street.index() * 12 + kind * 3 + band) as u8))
    }
}

/// One fork, by the last of the [`Job::ways`]: where it was, and which moves the bot put in the place of which.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Fork {
    pub deal: u64,
    pub street: usize,
    /// Players still in, the seat that decides among them.
    pub players: usize,
    /// The pot, and what a call costs, in chips.
    pub pot: f64,
    pub call: f64,
    /// What the bot's mix is worth more than the file's, in chips, times the weight of the hand.
    pub value: f64,
    /// The same with somebody else in his place ([`Sums::thinks`]).
    pub thinks: f64,
    /// How far the mixes are apart, over the hands the seat may hold: 0 the same, 1 never the same move.
    pub apart: f64,
    /// The value by [`KINDS`]: the bot's move, then the file's in its place.
    pub kinds: [[f64; 5]; 5],
}

/// What pricing a fork gives: the mean in chips, the variance of that mean, and the last two of [`Fork`].
#[derive(Clone, Default)]
struct Priced {
    mean: f64,
    noise: f64,
    apart: f64,
    kinds: [[f64; 5]; 5],
    /// The mean once more, one part for each play-out: the hand that decides, and what it adds.
    parts: Arc<Vec<(usize, f64)>>,
}

pub struct Row {
    pub number: u64,
    pub hands: u64,
    /// What the plain file wins on these cards, in chips.
    pub file: f64,
    pub arms: Vec<Sums>,
    /// By bot, each hand with a decision looked at: the pot at its first one in chips, the seconds of thinking, the sum of its forks
    /// by the last of the [`Job::ways`], the chips, the pot at the flop (0 without a decision after it), and which hand of the table number it was.
    pub each: Vec<Vec<[f64; 6]>>,
    /// By bot, its forks one by one. A hand beside the session's ([`Job::side`]) has the deal of the one it lies beside.
    pub forks: Vec<Vec<Fork>>,
}

/// How often somebody who can't say its chances is asked with each hand ([`Job::asked`]).
const ASKED: u64 = 64;

/// Before two moves are played out, this many deals are drawn, and the play-outs go to those where the moves differ most.
const DRAWN: usize = 1000;

/// The seat whose chips count.
pub const HERO: usize = 0;

/// The others at one table number.
struct Table {
    agents: Vec<Agent>,
    /// By chair, who sits there in the place of the weak player: at a mixed table alone.
    strong: [Option<Shared>; OTHERS],
    open: Vec<Open>,
    /// Those of [`Job::asked`] as they were when this hand began.
    asked: RefCell<Vec<Weak>>,
    /// The forks of this deal that are priced already, whichever bot stood there.
    kept: RefCell<Vec<Kept>>,
}

/// A fork with its price. Two bots that come to the same spot of a deal with the same chances for every hand, and would move alike there, have the
/// same fork: same cards, same dice, same play-outs. So the second one's price is the first one's to the last bit, and isn't worked out again.
struct Kept {
    /// Of the deal and the number of moves so far ([`Here::seed`]).
    seed: u64,
    history: Vec<Move>,
    who: Vec<bool>,
    moves: Moves,
    /// Of the seats in `who`, in their order.
    weights: Vec<Vec<f64>>,
    priced: Priced,
}

/// The attacker in his seat: as he plays against the bot, and as he would against the file.
#[derive(Clone)]
struct Attack {
    bot: Lbr6,
    file: Lbr6,
}

impl Attack {
    fn sees(&mut self, state: &State, action: Action) {
        self.bot.observe(state, action);
        self.file.observe(state, action);
    }
}

/// A decision of a bot, or of the attacker.
struct Here<'a> {
    state: &'a State,
    seat: usize,
    /// For everything drawn here.
    seed: u64,
    /// How many times the hand counts.
    weight: f64,
    table: &'a Table,
    attack: Option<&'a Attack>,
}

/// One hand as it goes: every state in which somebody moved, and each seat's chances to have come here with each hand.
#[derive(Clone)]
struct Seen {
    before: Vec<State>,
    /// How many of the moves each seat's weights know.
    known: [usize; MAX_PLAYERS],
    weights: [Vec<f64>; MAX_PLAYERS],
    /// How the bots play this hand with every hand they could hold, by seat. `None`: only the hand it was dealt can be asked about.
    bots: [Option<Shared>; MAX_PLAYERS],
    /// The two that are held against each other in the chair that counts.
    two: Option<Two>,
    /// The hand's forks so far.
    forks: Vec<Fork>,
}

/// [`Versus`] in one hand: how each of the two plays every hand it could hold, and its chances to have come here with it.
#[derive(Clone)]
struct Two {
    bots: [Shared; 2],
    weights: [Vec<f64>; 2],
    /// How many of the moves the weights know.
    known: usize,
    /// By hand: the first step in which the two differed on the way here.
    first: Vec<Option<First>>,
}

impl Two {
    /// The chances to have come here of the one who plays, before the coin is thrown.
    fn mean(&self) -> Vec<f64> {
        self.weights[0].iter().zip(&self.weights[1]).map(|(a, b)| 0.5 * (a + b)).collect()
    }
}

/// This river with so many other last cards, drawn from the cards that nobody was dealt, no card twice.
fn other_rivers(state: &State, seed: u64, count: usize) -> Vec<State> {
    let deal = state.deal();
    let dealt = deal.hole[..state.num_players()].iter().fold(card_mask(&deal.board), |m, h| m | card_mask(h));
    let mut left: Vec<Card> = (0..52).filter(|&c| dealt & card_mask(&[c]) == 0).collect();
    let mut rng = Rng::new(seed);
    (0..count.min(left.len()))
        .map(|_| {
            let mut other = *deal;
            other.board[4] = left.swap_remove((unit(&mut rng) * left.len() as f64) as usize);
            state.with_deal(other).expect("a card that nobody has")
        })
        .collect()
}

/// In which of `parts` parts a hand lies ([`Job::own_parts`]). The 169 starting hands stand in a row, pairs, suited and not suited, each from the highest down, and are
/// given out one by one like cards: so every part has as many good ones as bad ones, and every suit of each. With more parts than that the two cards themselves are given
/// out: at 1,326, one part for every hand there is, nobody asks about another hand than the one that was dealt.
fn part_of(hand: [Card; 2], parts: usize) -> usize {
    if parts > 169 {
        return combo_index(hand[0], hand[1]) % parts;
    }
    let [a, b] = hand.map(|c| c as usize / 4);
    let (high, low) = (12 - a.max(b), 12 - a.min(b));
    // The hands with a higher high card: 12 with an ace, 11 with a king, ...
    let place = high * (25 - high) / 2 + low.max(high + 1) - high - 1;
    let start = match (a == b, hand[0] % 4 == hand[1] % 4) {
        (true, _) => high,
        (_, true) => 13 + place,
        _ => 13 + 78 + place,
    };
    start % parts
}

/// How far the chances of a hand may be from adding up to 1, and two answers about one hand from each other.
const ROUNDING: f64 = 1e-6;

/// The chances of one decision: a row for each hand asked, a column for each move.
#[derive(Clone, PartialEq)]
struct Moves {
    actions: Vec<Action>,
    /// By hand (a combo index), then move: the bot's chance and the file's. `None` where they are the same.
    rows: Vec<Option<Vec<[f64; 2]>>>,
}

impl Moves {
    /// The place of a move, a new one if it isn't there yet.
    fn column(&mut self, action: Action) -> usize {
        self.actions.iter().position(|x| *x == action).unwrap_or_else(|| {
            self.actions.push(action);
            self.actions.len() - 1
        })
    }

    /// Adds one player's chances (0 the bot, 1 the file) to a hand's row.
    fn put(&mut self, row: &mut Vec<[f64; 2]>, who: usize, probs: &ActionProbs) {
        for &(action, p) in probs.as_slice() {
            let at = self.column(action);
            row.resize(row.len().max(at + 1), [0.0; 2]);
            row[at][who] += p / probs.total();
        }
    }

    /// Keeps a hand's row if the two mixes differ by more than a rounding. Asked by the range, the chances of a hand add up to 1 only within [`ROUNDING`], so a row can stand
    /// above on one move and below on none. That is a rounding too, and nothing to price: nobody plays another move there more often.
    fn keep(&mut self, hand: usize, row: Vec<[f64; 2]>) {
        let both = row.iter().any(|x| x[0] > x[1]) && row.iter().any(|x| x[0] < x[1]);
        self.rows[hand] = Some(row);
        let apart = self.apart(hand);
        assert!(apart.is_finite() && (both || apart < 10.0 * ROUNDING), "a hand's chances don't add up: {apart} on one side alone");
        if apart < 1e-9 || !both {
            self.rows[hand] = None;
        }
    }

    /// Whether the bot's chances for this hand are the same in both.
    fn agree(&self, other: &Moves, hand: usize) -> bool {
        let chance = |of: &Moves, row: &[[f64; 2]], m: Action| of.actions.iter().position(|x| *x == m).and_then(|k| row.get(k)).map_or(0.0, |x| x[0]);
        match (&self.rows[hand], &other.rows[hand]) {
            (Some(a), Some(b)) => self.actions.iter().chain(&other.actions).all(|&m| (chance(self, a, m) - chance(other, b, m)).abs() < ROUNDING),
            (None, None) => true,
            // The same as the file for one of them, and as good as the same for the other.
            _ => self.apart(hand).max(other.apart(hand)) < ROUNDING,
        }
    }

    /// How far the two mixes of this hand are apart: 0 the same, 1 never the same move.
    fn apart(&self, hand: usize) -> f64 {
        self.rows[hand].as_ref().map_or(0.0, |r| 0.5 * r.iter().map(|x| (x[0] - x[1]).abs()).sum::<f64>())
    }

    /// What a move of this hand is called, a place in [`KINDS`].
    fn kind(&self, hand: usize, action: Action) -> usize {
        match action {
            Action::Fold => 0,
            Action::Check => 1,
            Action::Call => 2,
            Action::RaiseTo(_) => {
                let at = self.actions.iter().position(|a| *a == action);
                let file = self.rows[hand].as_ref().zip(at).and_then(|(r, k)| r.get(k)).map_or(0.0, |x| x[1]);
                if file < 0.01 { 4 } else { 3 }
            }
        }
    }

    /// Two moves of a hand whose mixes differ: one that the bot plays more often, one that the file does, each by how much more.
    fn two(&self, hand: usize, u: f64) -> [Action; 2] {
        let row = self.rows[hand].as_ref().expect("its mixes differ");
        [1.0, -1.0].map(|sign| {
            let more = |x: &[f64; 2]| (sign * (x[0] - x[1])).max(0.0);
            let mut left = u * row.iter().map(more).sum::<f64>();
            let mut last = None;
            for (a, x) in self.actions.iter().zip(row) {
                let m = more(x);
                if m > 0.0 {
                    last = Some(*a);
                    if left < m {
                        break;
                    }
                    left -= m;
                }
            }
            last.expect("its mixes differ")
        })
    }
}

fn did(action: Action) -> usize {
    match action {
        Action::Fold => FOLD,
        Action::Check => CHECK,
        Action::Call => CALL,
        Action::RaiseTo(_) => RAISE,
    }
}

/// Each hand's weight times the chance that this strategy makes this move with it.
pub(crate) fn weigh(strategy: &Shared, before: &State, action: Action, weights: &mut Vec<f64>) {
    let board = card_mask(before.board());
    let live: Vec<usize> = (0..NUM_COMBOS).filter(|&h| weights[h] > 0.0 && card_mask(&combo_cards(h)) & board == 0).collect();
    let old = std::mem::replace(weights, vec![0.0; NUM_COMBOS]);
    if live.is_empty() {
        return;
    }
    let hands: Vec<[Card; 2]> = live.iter().map(|&h| combo_cards(h)).collect();
    let mut p = vec![0.0; live.len()];
    strategy.action_prob_for_range(&PublicState::new(before), action, &hands, &mut p);
    live.iter().zip(p).for_each(|(&h, p)| weights[h] = old[h] * p);
}

/// A strategy's moves at a decision, asked about all its hands at once: a bot that works them out together does so only once.
pub(crate) struct Together<'a>(pub(crate) &'a Shared);

impl rest::Moves for Together<'_> {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let live: Vec<usize> = (0..hands.len()).filter(|&h| weights[h] > 0.0).collect();
        let cards: Vec<[Card; 2]> = live.iter().map(|&h| hands[h]).collect();
        self.0.action_prob_for_range(public, Action::Fold, &cards, &mut vec![0.0; cards.len()]);
        rest::by_hand(hands, weights, &mut |hand, out| {
            let mut said = ActionProbs::new();
            self.0.action_probs(public, hand, &mut said);
            said.as_slice().iter().for_each(|x| out.push(x.0, x.1 / said.total()));
        })
    }
}

/// Every hand that could be held here.
fn free_hands(state: &State) -> impl Iterator<Item = [Card; 2]> + '_ {
    (0..NUM_COMBOS).map(combo_cards).filter(|h| h.iter().all(|c| !state.board().contains(c)))
}

/// A number in [0, 1) for a seat's decision, the same whoever sits there.
fn die(own: u64, seat: usize, moves: usize) -> f64 {
    unit(&mut Rng::new(mix(mix(own, 100 + seat as u64), moves as u64)))
}

impl Job {
    /// Whether a bot sits there.
    fn measured(&self, seat: usize) -> bool {
        (seat == HERO) != self.lone
    }

    /// The bot that sits there when `arm` plays. `None`: the plain file, or somebody who plays the same whoever is measured.
    fn bot<'a>(&'a self, arm: Option<&'a Arm>, seat: usize) -> Option<&'a Arm> {
        match &self.five {
            Five::Bot(other) if !self.measured(seat) => arm.map(|_| &**other),
            _ => arm.filter(|_| self.measured(seat)),
        }
    }

    /// Whether the plain file sits there when nobody is measured, and in every play-out.
    fn files(&self, seat: usize) -> bool {
        self.measured(seat) || matches!(self.five, Five::Bot(_))
    }

    /// The number among the others of who sits there.
    fn other(&self, seat: usize) -> usize {
        if self.lone { 0 } else { seat - 1 }
    }

    /// The strategy of the one in this seat, if he isn't somebody who only makes his moves.
    fn says<'a>(&'a self, seat: usize, table: &Table) -> Option<&'a Shared> {
        match &self.five {
            Five::Strong(s) | Five::Thinkers(s) | Five::Minds(s) => Some(s),
            Five::Mixed(_, _, s) => table.strong[self.other(seat)].as_ref().map(|_| s),
            _ => None,
        }
    }

    /// Plays the hands of one table number with every bot.
    pub fn row(&self, number: u64) -> Result<Row, String> {
        let nobody: [Option<Shared>; OTHERS] = Default::default();
        let chairs = self.chairs;
        if !(2..=OTHERS + 1).contains(&chairs) {
            return Err(format!("{chairs} players: a table seats 2 to {}", OTHERS + 1));
        }
        let table = match &self.five {
            Five::Mixed(..) if chairs != OTHERS + 1 => return Err("a mixed table has six players: with empty chairs nobody could say how many weak ones sit there".into()),
            Five::Mixed(_, weak, _) if self.lone || !(1..OTHERS).contains(weak) => return Err("a mixed table has one to four weak players, and the bot sits there alone".into()),
            // Their books are opened only to average their hands. The other ways don't look, so they may be used on the exam's judging seeds too.
            Five::Weak(kind) | Five::Mixed(kind, ..) => Table {
                agents: table(*kind, self.players, number)?,
                strong: match &self.five {
                    Five::Mixed(_, weak, strong) => weak_chairs(*weak, number).map(|w| (!w).then(|| Arc::clone(strong))),
                    _ => nobody,
                },
                open: if self.ways.contains(&Hands::All) { Open::table(*kind, self.players, number)? } else { vec![] },
                asked: Default::default(),
                kept: Default::default(),
            },
            Five::People(_) if self.ways.contains(&Hands::All) && self.asked.is_none() => return Err("nobody knows the chances of these people's hands: leave the way `all` out".into()),
            Five::People(seats) => Table { agents: seats(number)?, strong: nobody, open: vec![], asked: Default::default(), kept: Default::default() },
            Five::Bot(other) if self.lone || self.side > 0 || matches!(other.plays, Plays::Versus(_) | Plays::Apart(_) | Plays::One(_)) => {
                return Err("the five others are one bot that says its chances for every hand, without hands beside the session's".into())
            }
            Five::Attacker(_) if !self.lone => return Err("an attacker sits alone among five of the bot".into()),
            _ => Table { agents: vec![], strong: nobody, open: vec![], asked: Default::default(), kept: Default::default() },
        };
        let mut players: Vec<Box<dyn Player>> = table.agents.iter().map(Agent::player).collect();
        if matches!(self.five, Five::People(_)) {
            players.iter_mut().for_each(|p| p.begin_session(number));
        }
        // Their doubles, who are asked.
        let mut sitting = match (&self.five, &self.asked) {
            (Five::People(_), Some(asked)) if self.ways.contains(&Hands::All) => asked(number)?,
            _ => vec![],
        };
        sitting.iter_mut().for_each(|p| p.begin_session(number));
        if (self.lone || self.side > 0 || matches!(self.five, Five::Bot(_))) && self.arms.iter().any(|a| matches!(a.plays, Plays::Versus(_) | Plays::Apart(_))) {
            return Err("two bots are held against each other in one chair, without hands beside the session's".into());
        }
        if self.last_cards > 1 && !(matches!(self.five, Five::Strong(_) | Five::Minds(_)) && self.arms.iter().all(|a| matches!(a.plays, Plays::Versus(_) | Plays::Apart(_)))) {
            return Err("other last cards are for two bots in one chair, among others who say their chances".into());
        }
        if self.from_three && !self.arms.iter().all(|a| matches!(a.plays, Plays::Versus(_))) {
            return Err("only two bots in one chair can be alike with two in".into());
        }
        if self.from_new && !(matches!(self.five, Five::Bot(_)) && self.whole_from == 0.0 && self.arms.iter().all(|a| matches!(a.plays, Plays::Every(_)))) {
            return Err("only one without a memory among five of a bot can be looked at from his new moves on".into());
        }
        let mut minds: Vec<Minds> = self
            .arms
            .iter()
            .map(|arm| {
                let seat = |s| match &self.bot(Some(arm), s)?.plays {
                    Plays::Remembers(new) => {
                        let mut mind = new();
                        mind.begin_session(number);
                        Some(mind)
                    }
                    Plays::Versus(both) | Plays::Apart(both) => {
                        let mut mind = Versus { minds: [both[0](), both[1]()], leads: 0, apart: matches!(arm.plays, Plays::Apart(_)) };
                        mind.begin_session(number);
                        Some(Box::new(mind) as Box<dyn Remembers>)
                    }
                    _ => None,
                };
                (0..chairs).map(seat).collect()
            })
            .collect();
        let mut out = Row { number, hands: self.hands, file: 0.0, arms: vec![Sums::default(); self.arms.len()], each: vec![vec![]; self.arms.len()], forks: vec![vec![]; self.arms.len()] };
        for deal in number * self.hands..(number + 1) * self.hands {
            let own = mix(mix(self.seed, 0x666f_726b), deal);
            let mut stacks = self.stacks.of(10_000, chairs, own);
            if let Some(ours) = self.own {
                stacks[HERO] = ours;
            }
            let config = Config::new(&stacks, 50, 100, 0, deal as usize % chairs).map_err(|e| e.to_string())?;
            table.kept.borrow_mut().clear();
            let start = State::from_seed(&config, own);
            let remember = |s: &usize| matches!(self.five, Five::People(_)) && !self.measured(*s);
            for s in (0..chairs).filter(remember) {
                let view = View::new(&start, s, mix(own, 2 + s as u64));
                players[self.other(s)].begin_hand(&view);
                if let Some(x) = sitting.get_mut(self.other(s)) {
                    x.begin_hand(&view);
                }
            }
            *table.asked.borrow_mut() = sitting.iter().map(|x| x.asked(ASKED, mix(own, 0x6173_6b65))).collect();
            let (plain, _, end, _) = self.play(None, &start, own, &table, &mut players, &mut vec![], None, 0.0, &mut Sums::default());
            out.file += plain;
            let beside: Vec<(u64, State, f64)> = (0..self.side)
                .map(|k| {
                    let own = mix(mix(mix(self.seed, 0x7369_6465), deal), k);
                    let start = State::from_seed(&config, own);
                    let (plain, ..) = self.play(None, &start, own, &table, &mut players, &mut vec![], None, 0.0, &mut Sums::default());
                    (own, start, plain)
                })
                .collect();
            for ((((arm, minds), sums), each), forks) in self.arms.iter().zip(&mut minds).zip(&mut out.arms).zip(&mut out.each).zip(&mut out.forks) {
                let mut mine = Sums::default();
                let remembers = minds.iter().any(Option::is_some);
                let whole_from = if remembers && self.side > 0 { 0.0 } else { self.whole_from };
                let (bot, weight, _, mut new) = self.play(Some(arm), &start, own, &table, &mut players, minds, None, whole_from, &mut mine);
                mine.chips = weight * (bot - plain);
                if let Some(two) = minds.get_mut(HERO).and_then(|m| m.as_mut()?.two()) {
                    if two.apart {
                        // The other one plays the hand by itself.
                        let (other, times) = self.by_itself(&start, own, &table, &mut players, &mut *two.minds[1 - two.leads], &mut mine);
                        mine.chips = [1.0, -1.0][two.leads] * (mine.chips - times * (other - plain));
                    } else {
                        // Each of them plays every other hand.
                        mine.chips *= [2.0, -2.0][two.leads];
                    }
                }
                if mine.decisions > 0 {
                    let last = Hands::WAYS.iter().rposition(|w| self.ways.contains(w)).map_or(0.0, |w| mine.ways[w]);
                    each.push([mine.pot, mine.thinking, last, mine.chips, mine.flop, (deal - number * self.hands) as f64]);
                }
                if self.side > 0 {
                    let frozen: Option<Frozen> = remembers.then(|| std::array::from_fn(|s| minds.get(s)?.as_ref()?.this_hand()));
                    if frozen.as_ref().is_some_and(|f| (0..chairs).any(|s| self.measured(s) && f[s].is_none())) {
                        return Err("hands beside the session's need a bot that says its chances for any hand, by its notes as they stand".into());
                    }
                    for (own, start, plain) in &beside {
                        let mut one = Sums::default();
                        let (bot, weight, _, more) = self.play(Some(arm), start, *own, &table, &mut players, &mut vec![], frozen.as_ref(), self.whole_from, &mut one);
                        one.chips = weight * (bot - plain);
                        mine.add(&one);
                        new.extend(more);
                    }
                    mine.share(1.0 / (self.side + 1) as f64);
                }
                sums.add(&mine);
                let share = 1.0 / (self.side + 1) as f64;
                forks.extend(new.into_iter().map(|f| Fork { deal, value: share * f.value, kinds: f.kinds.map(|row| row.map(|x| share * x)), ..f }));
            }
            // Only now, when every bot has played the hand against them as they were.
            for s in (0..chairs).filter(remember) {
                let net = end.payouts(&EvalRanker).expect("the hand is over")[s];
                let view = View::finished(&end, s, mix(own, 2 + s as u64), net);
                players[self.other(s)].end_hand(&view);
                if let Some(x) = sitting.get_mut(self.other(s)) {
                    x.end_hand(&view);
                }
            }
        }
        Ok(out)
    }

    /// One hand with a bot in its seats, its forks added to `sums`: the chips that count, how many times the hand does, and how it stood
    /// when nothing could count any more, and the forks one by one. Without a bot the file sits there.
    #[allow(clippy::too_many_arguments)]
    fn play(&self, arm: Option<&Arm>, start: &State, own: u64, table: &Table, players: &mut [Box<dyn Player>], minds: &mut Minds, frozen: Option<&Frozen>, whole_from: f64, sums: &mut Sums) -> (f64, f64, State, Vec<Fork>) {
        let mut state = start.clone();
        fn sees(state: &State, seat: usize, own: u64) -> View<'_> {
            View::new(state, seat, mix(own, 40 + seat as u64)).with_ids(&IDS)
        }
        let remembers = minds.iter().any(Option::is_some);
        // The others live through the file's hands ([`Job::row`]): it has to be played to its end.
        let watched = arm.is_none() && matches!(self.five, Five::People(_));
        for (seat, mind) in minds.iter_mut().enumerate() {
            mind.iter_mut().for_each(|m| m.begin_hand(&sees(&state, seat, own)));
            if let Some(two) = mind.as_mut().and_then(|m| m.two()) {
                two.leads = (die(own, 51, 0) < 0.5) as usize;
            }
        }
        let bot_at = |s: usize| match self.bot(arm.filter(|_| s < state.num_players()), s) {
            Some(_) if frozen.is_some() => frozen.and_then(|f| f[s].clone()),
            Some(arm) => arm.every(s).cloned().or_else(|| minds.get(s)?.as_ref()?.this_hand()),
            None => None,
        };
        let bots = std::array::from_fn(bot_at);
        let dealt = part_of(start.hole_cards(HERO), self.own_parts);
        let could = |h: usize| (part_of(combo_cards(h), self.own_parts) == dealt) as u8 as f64;
        let two = minds.get_mut(HERO).and_then(|m| m.as_mut()?.two()).map(|v| Two {
            bots: std::array::from_fn(|k| v.minds[k].this_hand().expect("both say how they play every hand they could hold")),
            weights: std::array::from_fn(|_| (0..NUM_COMBOS).map(could).collect()),
            known: 0,
            first: vec![None; NUM_COMBOS],
        });
        let mut seen = Seen { before: vec![], known: [0; MAX_PLAYERS], weights: std::array::from_fn(|_| vec![]), bots, two, forks: vec![] };
        let (mut probs, mut weight, mut flop) = (ActionProbs::new(), 1.0, false);
        // Whether the river has begun, and whether all of it is counted already ([`Job::rivers`]).
        let (mut river, mut whole) = (false, false);
        // How much of the hand's weight is left for the last card that was dealt ([`Job::last_cards`]).
        let mut part = 1.0;
        // The same for the turn ([`Job::turns`]): the rest of the hand is played without thinking.
        let (mut turn, mut resting) = (false, false);
        // The street that is played, and whether nothing can count any more ([`Job::from_three`]).
        let (mut street, mut alike) = (Street::Preflop, false);
        // Whether he has made a move that the file never makes, and whether he can't any more ([`Job::from_new`]).
        let (mut new, mut over) = (false, false);
        if self.from_new && arm.is_some() {
            weight = 0.0;
        }
        let mut attack = match &self.five {
            Five::Attacker(config) => {
                let knows = |who: Option<&Arm>| {
                    let bot = |s| who.map_or(&self.plain, |a| a.every(s).expect("an attacker asks about every hand"));
                    let seats = (0..state.num_players()).map(|s| (s != HERO).then(|| Arc::clone(bot(s)))).collect();
                    Lbr6::new(Arc::clone(config), seats, HERO, state.hole_cards(HERO), mix(own, 98))
                };
                Some(Attack { bot: knows(arm), file: knows(None) })
            }
            _ => None,
        };
        while let Some(seat) = state.current_player() {
            if state.is_folded(HERO) {
                if !remembers && !watched {
                    break;
                }
                if whole_from > 0.0 || self.from_new {
                    minds.iter_mut().flatten().for_each(|m| m.rest());
                }
            }
            if let Some(arm) = arm.filter(|_| self.from_new && !new) {
                if state.street() != Street::Preflop || over {
                    weight = 0.0;
                    if !self.awake {
                        minds.iter_mut().flatten().for_each(|m| m.rest());
                    }
                } else if seat == HERO {
                    weight = self.has_new_moves(arm.every(HERO).expect("he says his chances"), &state) as u8 as f64;
                }
            }
            // Without the seat that counts the hand is over for every sum, its chips are what they are and stay counted once.
            if !flop && state.street() != Street::Preflop && whole_from > 0.0 && arm.is_some() && !state.is_folded(HERO) {
                flop = true;
                let share = (state.pot() as f64 / (whole_from * state.big_blind() as f64)).min(1.0);
                if die(own, 50, 0) < share {
                    weight = 1.0 / share;
                } else if remembers {
                    weight = 0.0;
                    if !self.awake {
                        minds.iter_mut().flatten().for_each(|m| m.rest());
                    }
                } else {
                    return (0.0, 0.0, state, vec![]);
                }
            }
            let looked = state.street().index() <= self.until.index();
            if !looked {
                minds.iter_mut().flatten().for_each(|m| m.rest());
            }
            if self.from_three && state.street() != street {
                street = state.street();
                let inside = (0..state.num_players()).filter(|&s| !state.is_folded(s)).count();
                if seen.two.is_some() && weight > 0.0 && inside < 3 && !state.is_folded(HERO) {
                    self.catch_up_two(&state, HERO, &mut seen);
                    let two = seen.two.as_ref().expect("two in this chair");
                    if two.weights[0] == two.weights[1] {
                        (weight, alike) = (0.0, true);
                        if !self.awake {
                            minds.iter_mut().flatten().for_each(|m| m.rest());
                        }
                    }
                }
            }
            if state.street() == Street::Turn && !turn {
                turn = true;
                let two = seen.two.is_some() && looked && weight > 0.0 && !state.is_folded(HERO);
                if let Some(how) = self.turns.as_ref().filter(|_| two) {
                    let from = Instant::now();
                    let here = Here { state: &state, seat: HERO, seed: mix(own, 7000 + state.history().len() as u64), weight, table, attack: None };
                    whole = self.rest_of_two(&here, Street::Turn, how, &mut seen, sums);
                    sums.pricing += from.elapsed().as_secs_f64();
                    (river, resting) = (whole, whole && !self.awake);
                    if resting {
                        minds.iter_mut().flatten().for_each(|m| m.rest());
                    }
                }
            }
            if state.street() == Street::River && !river {
                river = true;
                let two = seen.two.is_some() && looked && weight > 0.0 && !state.is_folded(HERO);
                let from = Instant::now();
                let here = Here { state: &state, seat: HERO, seed: mix(own, 7000 + state.history().len() as u64), weight, table, attack: None };
                if let Some(how) = self.turns.as_ref().filter(|_| two) {
                    whole = self.rest_of_two(&here, Street::River, how, &mut seen, sums);
                }
                if let Some(how) = self.rivers.filter(|_| two && !whole) {
                    whole = self.river_of_two(&here, how, &mut seen, sums);
                }
                sums.pricing += from.elapsed().as_secs_f64();
                if two && !whole && self.last_cards > 1 {
                    let leads = minds.get_mut(HERO).and_then(|m| m.as_mut()?.two()).expect("two in this chair").leads;
                    let others = other_rivers(&state, mix(own, 60), self.last_cards - 1);
                    part = 1.0 / (1 + others.len()) as f64;
                    for (k, other) in others.into_iter().enumerate() {
                        let mut its = Seen { forks: vec![], ..seen.clone() };
                        self.another_river(other, mix(own, 6100 + k as u64), weight * part, leads, table, players, &mut its, sums);
                        seen.forks.append(&mut its.forks);
                    }
                }
            }
            let u = die(own, seat, state.history().len());
            let here = |attack| Here { state: &state, seat, seed: mix(own, 7000 + state.history().len() as u64), weight: weight * part, table, attack };
            let action = if self.files(seat) {
                let public = PublicState::new(&state);
                let hole = state.hole_cards(seat);
                probs.clear();
                // Where nothing counts any more, a bot without a memory that plays on for somebody else's notes needn't think either.
                let idle = whole_from > 0.0 && (weight == 0.0 || !looked || state.is_folded(HERO));
                match self.bot(arm, seat).filter(|b| !(idle && b.every(seat).is_some())) {
                    None => self.plain.action_probs(&public, hole, &mut probs),
                    Some(arm) => {
                        let from = Instant::now();
                        match &arm.plays {
                            _ if frozen.is_some() => seen.bots[seat].as_ref().expect("its notes stand").action_probs(&public, hole, &mut probs),
                            Plays::Seats(s) => s[seat].as_ref().expect("a strategy for every seat of the bot").action_probs(&public, hole, &mut probs),
                            Plays::Every(s) | Plays::One(s) => s.action_probs(&public, hole, &mut probs),
                            Plays::Remembers(_) => {
                                let mind = minds[seat].as_mut().expect("a mind for every bot that remembers");
                                mind.chances(&sees(&state, seat, own)).into_iter().for_each(|x| probs.push(x.0, x.1));
                            }
                            Plays::Versus(_) | Plays::Apart(_) => {
                                let pair = minds[seat].as_mut().and_then(|m| m.two()).expect("two in this chair");
                                // Whoever never makes a move that the other one made can't be here, and isn't asked how it would go on.
                                let here = |w: &Vec<f64>| w.iter().any(|x| *x > 0.0);
                                let possible = if looked && weight > 0.0 && !resting {
                                    self.catch_up_two(&state, seat, &mut seen);
                                    seen.two.as_ref().expect("two").weights.each_ref().map(here)
                                } else {
                                    [true; 2]
                                };
                                for k in (0..2).filter(|&k| possible[k] && (!pair.apart || k == pair.leads)) {
                                    let said = pair.minds[k].chances(&sees(&state, seat, own));
                                    if k == pair.leads {
                                        said.into_iter().for_each(|x| probs.push(x.0, x.1));
                                    }
                                }
                            }
                        }
                        sums.thinking += from.elapsed().as_secs_f64();
                        if state.street() == Street::Preflop && arm.same_before_flop {
                            let mut file = ActionProbs::new();
                            self.plain.action_probs(&public, hole, &mut file);
                            assert_eq!(file.as_slice(), probs.as_slice(), "it plays as the file before the flop");
                        } else if whole && !resting {
                            // It is counted. What is left is that the bot says for the hand it holds what it says when it plays it.
                            let leads = minds[seat].as_mut().and_then(|m| m.two()).expect("two in this chair").leads;
                            let mut open = ActionProbs::new();
                            seen.two.as_ref().expect("two in this chair").bots[leads].action_probs(&public, hole, &mut open);
                            sums.decisions += 1;
                            sums.odd += !self.moves_of_one(&probs, &state, hole).agree(&self.moves_of_one(&open, &state, hole), combo_index(hole[0], hole[1])) as u64;
                        } else if looked && !state.is_folded(HERO) && weight > 0.0 && !resting {
                            let from = Instant::now();
                            let leads = minds.get_mut(seat).and_then(|m| m.as_mut()?.two()).map_or(0, |v| v.leads);
                            self.fork(&here(attack.as_ref()), &probs, leads, &mut seen, players, sums);
                            sums.pricing += from.elapsed().as_secs_f64();
                        }
                    }
                }
                let action = probs.sample(u).expect("a play");
                if self.from_new && arm.is_some() && seat == HERO && !new && !over {
                    let public = PublicState::new(&state);
                    let mut file = ActionProbs::new();
                    // With some hand the file makes this move too: he is that player now, and the file in his chair wins the same from here on.
                    let known = free_hands(&state).any(|h| {
                        file.clear();
                        self.plain.action_probs(&public, h, &mut file);
                        file.prob(action) > 0.0
                    });
                    (new, over) = (!known, known && weight > 0.0);
                }
                action
            } else if let (Some(attack), Some(_)) = (&mut attack, arm) {
                let from = Instant::now();
                let mut move_of = |who: &mut Lbr6| self.attackers_move(who, &state, u, &mut probs);
                let (a, b) = (move_of(&mut attack.bot), move_of(&mut attack.file));
                sums.thinking += from.elapsed().as_secs_f64();
                if looked && a != b {
                    let from = Instant::now();
                    sums.decisions += 1;
                    let mut moves = Moves { actions: vec![a, b], rows: vec![None; NUM_COMBOS] };
                    let hole = state.hole_cards(seat);
                    moves.rows[combo_index(hole[0], hole[1])] = Some(vec![[1.0, 0.0], [0.0, 1.0]]);
                    self.averages(&here(Some(attack)), &moves, &mut seen, players, sums);
                    sums.pricing += from.elapsed().as_secs_f64();
                }
                a
            } else if alike && !self.awake && matches!(self.five, Five::Minds(_)) {
                probs.clear();
                self.plain.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
                probs.sample(u).expect("a play")
            } else {
                self.others_move(&state, seat, u, mix(own, 2 + seat as u64), table, players, attack.as_mut().map(|a| &mut a.file), &mut probs)
            };
            if let Some(attack) = &mut attack {
                let from = Instant::now();
                match arm {
                    Some(_) => attack.sees(&state, action),
                    None => attack.file.observe(&state, action),
                }
                sums.thinking += from.elapsed().as_secs_f64();
            }
            if arm.is_some() {
                seen.before.push(state.clone());
            }
            state.apply(action).expect("a legal move");
        }
        for (seat, mind) in minds.iter_mut().enumerate() {
            if let Some(mind) = mind {
                let net = state.payouts(&EvalRanker).expect("the hand is over")[seat];
                mind.end_hand(&View::finished(&state, seat, mix(own, 40 + seat as u64), net).with_ids(&IDS));
            }
        }
        (chips(&state, mix(own, 99)), weight, state, seen.forks)
    }

    /// Whether `one` has a move here that the file never makes ([`Job::from_new`]). Whatever the file makes too, but a fold, he has to make as often with every hand.
    fn has_new_moves(&self, one: &Shared, state: &State) -> bool {
        let public = PublicState::new(state);
        let (mut his, mut file) = (ActionProbs::new(), ActionProbs::new());
        let (mut known, mut own): (Vec<Action>, Vec<([Card; 2], Action, f64)>) = (vec![], vec![]);
        for hand in free_hands(state) {
            (his.clear(), file.clear());
            one.action_probs(&public, hand, &mut his);
            self.plain.action_probs(&public, hand, &mut file);
            for &(a, p) in file.as_slice().iter().filter(|x| x.1 > 0.0) {
                assert!(a == Action::Fold || (his.prob(a) - p).abs() < 1e-9, "{a:?} with {hand:?}: the file makes this move, and he makes it otherwise");
                if !known.contains(&a) {
                    known.push(a);
                }
            }
            own.extend(his.as_slice().iter().filter(|x| x.1 > 0.0 && file.prob(x.0) == 0.0).map(|x| (hand, x.0, x.1)));
        }
        assert!(own.iter().all(|x| x.1 == Action::Fold || !known.contains(&x.1)), "a move that the file makes with other hands");
        own.iter().any(|x| x.1 != Action::Fold)
    }

    /// The river of a hand of two in one chair once more, with another last card ([`Job::last_cards`]), as `leads` plays it: its forks are added up as those of the hand.
    #[allow(clippy::too_many_arguments)]
    fn another_river(&self, mut state: State, own: u64, weight: f64, leads: usize, table: &Table, players: &mut [Box<dyn Player>], seen: &mut Seen, sums: &mut Sums) {
        let mut probs = ActionProbs::new();
        while let Some(seat) = state.current_player().filter(|_| !state.is_folded(HERO)) {
            let u = die(own, seat, state.history().len());
            let action = if seat == HERO {
                self.catch_up_two(&state, seat, seen);
                let from = Instant::now();
                probs.clear();
                seen.two.as_ref().expect("two in this chair").bots[leads].action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
                sums.thinking += from.elapsed().as_secs_f64();
                let from = Instant::now();
                let here = Here { state: &state, seat, seed: mix(own, 7000 + state.history().len() as u64), weight, table, attack: None };
                self.fork(&here, &probs, leads, seen, players, sums);
                sums.pricing += from.elapsed().as_secs_f64();
                probs.sample(u).expect("a play")
            } else {
                self.others_move(&state, seat, u, mix(own, 2 + seat as u64), table, players, None, &mut probs)
            };
            seen.before.push(state.clone());
            state.apply(action).expect("a legal move");
        }
    }

    /// The hand once more, as this bot plays it from its first card to its last: the same cards and dice, and it thinks where it would have if somebody had looked at
    /// it alone ([`Job::play`]). For its notes ([`Plays::Apart`]); no fork is priced. Gives its chips and how many times they count.
    #[allow(clippy::too_many_arguments)]
    fn by_itself(&self, start: &State, own: u64, table: &Table, players: &mut [Box<dyn Player>], mind: &mut dyn Remembers, sums: &mut Sums) -> (f64, f64) {
        fn sees(state: &State, own: u64) -> View<'_> {
            View::new(state, HERO, mix(own, 40 + HERO as u64)).with_ids(&IDS)
        }
        let (mut state, mut probs, mut weight, mut flop) = (start.clone(), ActionProbs::new(), 1.0, false);
        mind.begin_hand(&sees(&state, own));
        while let Some(seat) = state.current_player() {
            if !flop && state.street() != Street::Preflop && self.whole_from > 0.0 && !state.is_folded(HERO) {
                flop = true;
                let share = (state.pot() as f64 / (self.whole_from * state.big_blind() as f64)).min(1.0);
                weight = if die(own, 50, 0) < share { 1.0 / share } else { 0.0 };
                if weight == 0.0 && !self.awake {
                    mind.rest();
                }
            }
            if state.street().index() > self.until.index() {
                mind.rest();
            }
            let u = die(own, seat, state.history().len());
            let action = if seat == HERO {
                let from = Instant::now();
                probs.clear();
                mind.chances(&sees(&state, own)).into_iter().for_each(|x| probs.push(x.0, x.1));
                sums.thinking += from.elapsed().as_secs_f64();
                probs.sample(u).expect("a play")
            } else {
                self.others_move(&state, seat, u, mix(own, 2 + seat as u64), table, players, None, &mut probs)
            };
            state.apply(action).expect("a legal move");
        }
        let net = state.payouts(&EvalRanker).expect("the hand is over")[HERO];
        mind.end_hand(&View::finished(&state, HERO, mix(own, 40 + HERO as u64), net).with_ids(&IDS));
        (chips(&state, mix(own, 99)), weight)
    }

    /// The attacker's move. On a street that isn't his own he plays by [`Job::his`] file.
    fn attackers_move(&self, who: &mut Lbr6, state: &State, u: f64, probs: &mut ActionProbs) -> Action {
        if who.config().streets[state.street().index()] != StreetPolicy::Play {
            return who.act(state);
        }
        probs.clear();
        self.his.as_ref().unwrap_or(&self.plain).action_probs(&PublicState::new(state), state.hole_cards(HERO), probs);
        probs.sample(u).expect("a play")
    }

    #[allow(clippy::too_many_arguments)]
    fn others_move(&self, state: &State, seat: usize, u: f64, seed: u64, table: &Table, players: &mut [Box<dyn Player>], attacker: Option<&mut Lbr6>, probs: &mut ActionProbs) -> Action {
        match &self.five {
            Five::Attacker(_) => self.attackers_move(attacker.expect("he sits there"), state, u, probs),
            _ if self.says(seat, table).is_some() => {
                probs.clear();
                let idle = matches!(self.five, Five::Minds(_)) && state.is_folded(HERO);
                self.says(seat, table).filter(|_| !idle).unwrap_or(&self.plain).action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
                probs.sample(u).expect("a play")
            }
            Five::Bot(_) => unreachable!("the file sits there, or the bot"),
            _ => {
                let view = View::new(state, seat, seed);
                let action = players[self.other(seat)].act(&view);
                if state.legal_actions().allows(action) { action } else { view.check_or_fold() }
            }
        }
    }

    /// The chips that count if this seat makes this move and the file plays on in the bots' seats.
    #[allow(clippy::too_many_arguments)]
    fn play_on(&self, state: &State, action: Action, seed: u64, table: &Table, players: &mut [Box<dyn Player>], attack: Option<&Attack>, probs: &mut ActionProbs) -> f64 {
        let mut attacker = attack.map(|a| a.file.clone());
        let (mut state, street) = (state.clone(), state.street());
        let step = |state: &mut State, attacker: &mut Option<Lbr6>, action: Action| {
            if let Some(attacker) = attacker {
                attacker.observe(state, action);
            }
            state.apply(action).expect("a legal move");
        };
        step(&mut state, &mut attacker, action);
        while let Some(seat) = state.current_player() {
            if state.is_folded(HERO) {
                break;
            }
            let u = die(seed, seat, state.history().len());
            let files = match self.five {
                Five::Thinkers(_) => true,
                Five::Minds(_) => state.street() != street,
                _ => false,
            };
            let action = if files || self.files(seat) {
                probs.clear();
                self.plain.action_probs(&PublicState::new(&state), state.hole_cards(seat), probs);
                probs.sample(u).expect("a play")
            } else {
                self.others_move(&state, seat, u, mix(seed, 2 + seat as u64), table, players, attacker.as_mut(), probs)
            };
            step(&mut state, &mut attacker, action);
        }
        if state.is_folded(HERO) {
            return -(state.committed()[HERO] as f64);
        }
        state.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64
    }

    /// The bot's chances and the file's at a decision, for these hands.
    fn moves(&self, bot: &Shared, state: &State, hands: &[usize]) -> Moves {
        let public = PublicState::new(state);
        let cards: Vec<[Card; 2]> = hands.iter().map(|&h| combo_cards(h)).collect();
        let mut out = Moves { actions: vec![], rows: vec![None; NUM_COMBOS] };
        let mut probs = ActionProbs::new();
        let who = [bot, &self.plain];
        // Asked about all hands at once first, a bot that works them out together does so.
        bot.action_prob_for_range(&public, Action::Fold, &cards, &mut vec![0.0; cards.len()]);
        // The moves come from a few hands. A hand whose chances don't add up to 1 over them is asked by itself.
        for s in who {
            for &hand in cards.iter().step_by((cards.len() / 8).max(1)) {
                probs.clear();
                s.action_probs(&public, hand, &mut probs);
                probs.as_slice().iter().for_each(|x| {
                    out.column(x.0);
                });
            }
        }
        let mut columns = vec![[vec![], vec![]]; out.actions.len()];
        for (a, both) in out.actions.iter().zip(&mut columns) {
            for (s, column) in who.iter().zip(both) {
                column.resize(cards.len(), 0.0);
                s.action_prob_for_range(&public, *a, &cards, column);
            }
        }
        for (i, (&h, &hand)) in hands.iter().zip(&cards).enumerate() {
            let mut row: Vec<[f64; 2]> = columns.iter().map(|c| [c[0][i], c[1][i]]).collect();
            for (k, s) in who.iter().enumerate() {
                if (row.iter().map(|x| x[k]).sum::<f64>() - 1.0).abs() < ROUNDING {
                    continue;
                }
                probs.clear();
                s.action_probs(&public, hand, &mut probs);
                row.iter_mut().for_each(|x| x[k] = 0.0);
                out.put(&mut row, k, &probs);
            }
            out.keep(h, row);
        }
        out
    }

    /// The same for a bot that has said its chances for the hand it holds.
    fn moves_of_one(&self, said: &ActionProbs, state: &State, hole: [Card; 2]) -> Moves {
        let mut out = Moves { actions: vec![], rows: vec![None; NUM_COMBOS] };
        let mut file = ActionProbs::new();
        self.plain.action_probs(&PublicState::new(state), hole, &mut file);
        let mut row = vec![];
        out.put(&mut row, 0, said);
        out.put(&mut row, 1, &file);
        out.keep(combo_index(hole[0], hole[1]), row);
        out
    }

    /// Brings a seat's weights up to date: its chance to have made all its moves so far with each hand.
    fn catch_up(&self, here: &Here, seat: usize, seen: &mut Seen) {
        let state = here.state;
        let weights = &mut seen.weights[seat];
        if weights.is_empty() {
            weights.resize(NUM_COMBOS, 1.0);
        }
        for (before, m) in seen.before.iter().zip(state.history()).skip(seen.known[seat]).filter(|x| x.1.seat as usize == seat) {
            let strategy = match &self.five {
                _ if self.files(seat) => seen.bots[seat].as_ref().expect("its hand stays as it was dealt"),
                _ if self.says(seat, here.table).is_some() => self.says(seat, here.table).expect("he does"),
                Five::People(_) => {
                    let board = card_mask(before.board());
                    let live: Vec<usize> = (0..NUM_COMBOS).filter(|&h| weights[h] > 0.0 && card_mask(&combo_cards(h)) & board == 0).collect();
                    let hands: Vec<[Card; 2]> = live.iter().map(|&h| combo_cards(h)).collect();
                    let had: Vec<f64> = live.iter().map(|&h| weights[h]).collect();
                    let asked = &here.table.asked.borrow()[self.other(seat)];
                    let p = asked.chances(&PublicState::new(before), m.action, &hands, &had);
                    weights.fill(0.0);
                    // The hand it holds made this move, so it can. If it never did when it was asked, it does so seldom.
                    let hole = before.hole_cards(seat);
                    let dealt = combo_index(hole[0], hole[1]);
                    for ((&h, had), p) in live.iter().zip(had).zip(p) {
                        weights[h] = had * if h == dealt { p.max(0.5 / ASKED as f64) } else { p };
                    }
                    continue;
                }
                Five::Attacker(_) | Five::Bot(_) => unreachable!("they keep the hand they were dealt, or a bot sits there"),
                _ => {
                    // The size of a bet says nothing: in none of the three kinds does it depend on the hand.
                    here.table.open[self.other(seat)].weigh(&View::new(before, seat, 0), did(m.action), weights);
                    continue;
                }
            };
            weigh(strategy, before, m.action, weights);
        }
        seen.known[seat] = state.history().len();
    }

    /// The same for two in one chair, each by its own chances.
    fn catch_up_two(&self, state: &State, seat: usize, seen: &mut Seen) {
        let two = seen.two.as_mut().expect("two in this chair");
        for (before, m) in seen.before.iter().zip(state.history()).skip(two.known).filter(|x| x.1.seat as usize == seat) {
            for (bot, weights) in two.bots.iter().zip(&mut two.weights) {
                weigh(bot, before, m.action, weights);
            }
        }
        two.known = state.history().len();
        (seen.weights[seat], seen.known[seat]) = (two.mean(), two.known);
    }

    /// One decision of two in one chair, as the moves of a single bot: with each hand the chances of the first less the file's, as many times as the
    /// first comes here more often than the two do on average, less the same of the second. What is above zero stands in the bot's place, what is
    /// below in the file's. And whether the one who plays (`leads`) says for the hand it holds what it says when it plays it.
    fn moves_of_two(&self, two: &mut Two, mean: &[f64], leads: usize, said: &Moves, state: &State, hands: &[usize], dealt: usize) -> (Moves, bool) {
        let mut out = Moves { actions: vec![], rows: vec![None; NUM_COMBOS] };
        let mut rows: Vec<Vec<f64>> = vec![vec![]; NUM_COMBOS];
        let mut agree = true;
        let mut each = [None, None];
        for (k, sign) in [1.0, -1.0].into_iter().enumerate() {
            let has: Vec<usize> = hands.iter().copied().filter(|&h| two.weights[k][h] > 0.0).collect();
            if has.is_empty() {
                continue;
            }
            let moves = self.moves(&two.bots[k], state, &has);
            agree &= k != leads || moves.agree(said, dealt);
            let columns: Vec<usize> = moves.actions.iter().map(|&a| out.column(a)).collect();
            for &h in &has {
                let Some(row) = &moves.rows[h] else { continue };
                let times = sign * two.weights[k][h] / mean[h];
                rows[h].resize(out.actions.len(), 0.0);
                row.iter().zip(&columns).for_each(|(x, &c)| rows[h][c] += times * (x[0] - x[1]));
            }
            each[k] = Some((moves, columns));
        }
        if let [Some(a), Some(b)] = &each {
            for &h in hands.iter().filter(|&&h| two.weights.iter().all(|w| w[h] > 0.0)) {
                // Who has no row plays this hand as the file does, and the other one's row says how that is.
                let chance = |of: &(Moves, Vec<usize>), who: usize, c: usize| {
                    let row = of.0.rows[h].as_ref()?;
                    Some(of.1.iter().position(|x| *x == c).and_then(|k| row.get(k)).map_or(0.0, |x| x[who]))
                };
                let of = |c: usize| (out.actions[c], chance(a, 0, c).or_else(|| chance(b, 1, c)).unwrap_or(0.0), chance(b, 0, c).or_else(|| chance(a, 1, c)).unwrap_or(0.0));
                two.first[h] = two.first[h].or_else(|| First::of(state.street(), (0..out.actions.len()).map(of)));
            }
        }
        for &h in hands {
            out.keep(h, rows[h].iter().map(|x| [x.max(0.0), (-x).max(0.0)]).collect());
        }
        (out, agree)
    }

    /// A river that has just begun, with two bots in the chair that counts: what the first wins more than the second in all of it, over every hand that both players
    /// may hold here. Whether it could be worked out; if not, its forks are priced one by one.
    ///
    /// It is the sum of the forks that it stands for: each of the two counts with its own chances to have come here, and beside the file, which is what the two
    /// have in common if they came here on different ways. The cards of those who folded stay as they were dealt, as in every fork, and nobody else can hold them.
    fn river_of_two(&self, here: &Here, how: Rivers, seen: &mut Seen, sums: &mut Sums) -> bool {
        let Here { state, seat: me, weight, .. } = *here;
        let Some(two) = RoundRoot::at(&PublicState::new(state), Street::River).and_then(|r| r.heads_up()).filter(|x| x.contains(&me)) else { return false };
        let him = two[(two[0] == me) as usize];
        self.catch_up_two(state, me, seen);
        let hands = rest::Hands::on(state.board());
        let gone = (0..state.num_players()).filter(|&s| state.is_folded(s)).fold(0, |m, s| m | card_mask(&state.hole_cards(s)));
        let free: Vec<f64> = hands.list.iter().map(|h| (card_mask(h) & gone == 0) as u8 as f64).collect();
        let on = |weights: &[f64]| -> Vec<f64> { hands.combos.iter().zip(&free).map(|(&c, f)| weights[c] * f).collect() };
        // Who of the others says its chances: all of them, or at a mixed table some.
        let strong = match &self.five {
            Five::Thinkers(_) => None,
            _ => self.says(him, here.table),
        };
        let (weak, theirs) = match &self.five {
            _ if strong.is_some() => {
                self.catch_up(here, him, seen);
                (None, on(&seen.weights[him]))
            }
            Five::Weak(_) | Five::Mixed(..) => {
                let weak = Weak::new(here.table.agents[self.other(him)].clone(), how.draws, mix(here.seed, 0x7269_7665));
                let (theirs, _) = reach(state, him, &hands, &|before, action, now| weak.chances(before, action, &hands.list, now));
                (Some(weak), theirs.iter().zip(&free).map(|(x, f)| x * f).collect())
            }
            _ => return false,
        };
        let strong = strong.map(Together);
        let them: &dyn rest::Moves = weak.as_ref().map_or_else(|| strong.as_ref().expect("one of the two") as &dyn rest::Moves, |w| w);
        let pair = seen.two.as_ref().expect("two in this chair");
        let meets = hands.meets(&theirs);
        let often = |mine: &[f64]| mine.iter().zip(&meets).map(|(a, b)| a * b).sum::<f64>();
        let mine = pair.weights.each_ref().map(|w| on(w));
        let all = 0.5 * (often(&mine[0]) + often(&mine[1]));
        if all <= 0.0 {
            return false;
        }
        let file = Together(&self.plain);
        let bots = pair.bots.each_ref().map(Together);
        let work = |ways: &[&dyn rest::Moves], mine: &[f64]| Rest { hands: &hands, me, ways, them, pairs: &[], rare: how.rare }.work(state, mine, &theirs).map(|x| x.values);
        let value = if mine[0] == mine[1] {
            // They came here alike: the file falls out.
            work(&[&file, &bots[0], &bots[1]], &mine[0]).map_or(0.0, |x| x[1] - x[2])
        } else {
            let gain = |k: usize| work(&[&file, &bots[k]], &mine[k]).map_or(0.0, |x| (x[1] - x[0]) * often(&mine[k]) / all);
            gain(0) - gain(1)
        };
        for (w, way) in Hands::WAYS.iter().enumerate() {
            if self.ways.contains(way) {
                sums.ways[w] += weight * value;
            }
        }
        sums.streets[Street::River.index()] += weight * value;
        if value != 0.0 {
            sums.forks += 1;
            seen.forks.push(Fork { street: Street::River.index(), players: 2, pot: state.pot() as f64, value: weight * value, ..Fork::default() });
        }
        true
    }

    /// The same for a turn or a river that has just begun, to the end of the hand ([`Job::turns`]). Whether it is counted, or left out for its small pot.
    fn rest_of_two(&self, here: &Here, street: Street, how: &Turns, seen: &mut Seen, sums: &mut Sums) -> bool {
        let Here { state, seat: me, weight, seed, .. } = *here;
        let Some(two) = RoundRoot::at(&PublicState::new(state), street).and_then(|r| r.heads_up()).filter(|x| x.contains(&me)) else { return false };
        let him = two[(two[0] == me) as usize];
        let theirs = match &self.five {
            Five::Strong(s) | Five::Minds(s) => Who::new(Arc::clone(s)),
            _ => return false,
        };
        self.catch_up_two(state, me, seen);
        self.catch_up(here, him, seen);
        let pair = seen.two.as_ref().expect("two in this chair");
        if pair.weights[0] != pair.weights[1] {
            return false;
        }
        let share = if street == Street::River { 1.0 } else { (state.pot() as f64 / (how.pot * state.big_blind() as f64)).min(1.0) };
        if die(seed, 52, 0) >= share {
            return true;
        }
        let gone = (0..state.num_players()).filter(|&s| state.is_folded(s)).fold(card_mask(state.board()), |m, s| m | card_mask(&state.hole_cards(s)));
        let free = |weights: &[f64]| -> Vec<f64> { weights.iter().enumerate().map(|(h, w)| w * (card_mask(&combo_cards(h)) & gone == 0) as u8 as f64).collect() };
        let ours = pair.bots.each_ref().map(|b| Who::new(Arc::clone(b)));
        let late = Late { file: Arc::clone(&self.plain), ours, theirs, slow: matches!(self.five, Five::Minds(_)), rivers: how.rivers, rare: how.rare };
        let (mine, his, weight) = (free(&pair.weights[0]), free(&seen.weights[him]), weight / share);
        let worth = |late: &Late| {
            let [a, b] = late.worth(state, him, gone, &mine, &his, seed);
            a - b
        };
        let value = worth(&late);
        let thinks = how.thinks.as_ref().map_or(value, |who| worth(&Late { theirs: Who::new(Arc::clone(who)), slow: true, ..late }));
        sums.thinks += weight * thinks;
        for (w, way) in Hands::WAYS.iter().enumerate() {
            if self.ways.contains(way) {
                sums.ways[w] += weight * value;
            }
        }
        sums.streets[street.index()] += weight * value;
        if value != 0.0 {
            sums.forks += 1;
            seen.forks.push(Fork { street: street.index(), players: 2, pot: state.pot() as f64, value: weight * value, thinks: weight * thinks, ..Fork::default() });
        }
        true
    }

    /// One decision of a bot's: what its mix of moves is worth more than the file's.
    /// `leads`: who plays, if there are two.
    fn fork(&self, here: &Here, said: &ActionProbs, leads: usize, seen: &mut Seen, players: &mut [Box<dyn Player>], sums: &mut Sums) {
        let &Here { state, seat, .. } = here;
        sums.decisions += 1;
        let pile = self.pile.as_ref().map(|p| p(&PublicState::new(state)));
        if let Some(p) = pile {
            sums.piles[p].decisions += 1;
        }
        if sums.pot == 0.0 {
            sums.pot = state.pot() as f64;
        }
        if sums.flop == 0.0 && state.street() != Street::Preflop {
            // Without what was bet since: a seat that is in and can bet has a turn on the flop.
            sums.flop = (state.pot() - state.bets().iter().sum::<Chips>()) as f64;
        }
        let hole = state.hole_cards(seat);
        let dealt = combo_index(hole[0], hole[1]);
        // The hands it could hold here, by its own chances. One that only speaks for the hand it holds has that one.
        let (hands, moves) = match seen.bots[seat].clone() {
            Some(_) if seen.two.is_some() => {
                let board = card_mask(state.board());
                let hands: Vec<usize> = (0..NUM_COMBOS).filter(|&h| seen.weights[seat][h] > 0.0 && card_mask(&combo_cards(h)) & board == 0).collect();
                let alone = self.moves_of_one(said, state, hole);
                let (moves, agree) = self.moves_of_two(seen.two.as_mut().expect("two"), &seen.weights[seat], leads, &alone, state, &hands, dealt);
                sums.odd += !agree as u64;
                (hands, moves)
            }
            None => (vec![dealt], self.moves_of_one(said, state, hole)),
            Some(bot) => {
                self.catch_up(here, seat, seen);
                let board = card_mask(state.board());
                let hands: Vec<usize> = (0..NUM_COMBOS).filter(|&h| seen.weights[seat][h] > 0.0 && card_mask(&combo_cards(h)) & board == 0).collect();
                let moves = self.moves(&bot, state, &hands);
                let alone = self.moves_of_one(said, state, hole);
                sums.odd += !moves.agree(&alone, dealt) as u64;
                (hands, moves)
            }
        };
        if moves.rows.iter().any(Option::is_some) {
            let before = sums.streets[state.street().index()];
            self.averages(here, &moves, seen, players, sums);
            if let Some(p) = pile {
                let own = |h: usize| if seen.bots[seat].is_some() { seen.weights[seat][h] } else { 1.0 };
                let (mut apart, mut all) = (0.0, 0.0);
                for &h in &hands {
                    apart += own(h) * moves.apart(h);
                    all += own(h);
                }
                let heap = &mut sums.piles[p];
                heap.forks += 1;
                heap.apart += apart / all;
                heap.value += sums.streets[state.street().index()] - before;
            }
        }
    }

    /// One fork, by every way of averaging.
    fn averages(&self, here: &Here, moves: &Moves, seen: &mut Seen, players: &mut [Box<dyn Player>], sums: &mut Sums) {
        let &Here { state, seat, weight, .. } = here;
        sums.forks += 1;
        let n = state.num_players();
        let bots = seen.bots.clone();
        // Who may hold something else: nobody but the seats still in. The attacker's moves are for the hand he has.
        let turned = |way: Hands, s: usize| match way {
            _ if state.is_folded(s) || (self.files(s) && bots[s].is_none()) || (here.attack.is_some() && s == HERO) => false,
            Hands::Dealt => false,
            Hands::Own => s == seat,
            Hands::All => true,
        };
        let mut before: Option<(Vec<bool>, Priced)> = None;
        for (w, way) in Hands::WAYS.into_iter().enumerate().filter(|x| self.ways.contains(&x.1)) {
            let who: Vec<bool> = (0..n).map(|s| turned(way, s)).collect();
            // The same way as the one before it: the same figure.
            let priced = match &before {
                Some((same, p)) if *same == who => p.clone(),
                _ => {
                    for s in (0..n).filter(|&s| who[s]) {
                        self.catch_up(here, s, seen);
                    }
                    self.price(here, who.clone(), moves, seen, players)
                }
            };
            let (value, noise) = (priced.mean, priced.noise);
            sums.ways[w] += weight * value;
            sums.noise[w] += weight * weight * noise;
            if self.ways.last() == Some(&way) {
                sums.streets[state.street().index()] += weight * value;
                if let Some(two) = &seen.two {
                    for &(hand, part) in priced.parts.iter() {
                        if let Some(First(at)) = two.first[hand] {
                            sums.first[at as usize / 12][at as usize % 12] += weight * part;
                        }
                    }
                }
            }
            before = Some((who, priced));
        }
        if let Some((_, last)) = before {
            seen.forks.push(Fork {
                deal: 0,
                street: state.street().index(),
                players: (0..n).filter(|&s| !state.is_folded(s)).count(),
                pot: state.pot() as f64,
                call: (state.max_bet() - state.bets()[seat]) as f64,
                value: weight * last.mean,
                apart: last.apart,
                kinds: last.kinds.map(|row| row.map(|x| weight * x)),
                thinks: 0.0,
            });
        }
    }

    /// [`Job::priced`], or what it gave another bot in the very same fork ([`Kept`]).
    fn price(&self, here: &Here, who: Vec<bool>, moves: &Moves, seen: &Seen, players: &mut [Box<dyn Player>]) -> Priced {
        // An attacker plays each bot as he knows it: there no two forks are the same. One bot has nobody to share with.
        if here.attack.is_some() || self.arms.len() < 2 {
            return self.priced(here, &who, moves, seen, players);
        }
        let weights = || who.iter().zip(&seen.weights).filter(|x| *x.0).map(|x| x.1);
        let same = |k: &Kept| k.seed == here.seed && k.who == who && k.history == here.state.history() && k.moves == *moves && k.weights.iter().eq(weights());
        if let Some(k) = here.table.kept.borrow().iter().find(|k| same(k)) {
            return k.priced.clone();
        }
        let priced = self.priced(here, &who, moves, seen, players);
        let kept = Kept { seed: here.seed, history: here.state.history().to_vec(), moves: moves.clone(), weights: weights().cloned().collect(), who, priced: priced.clone() };
        here.table.kept.borrow_mut().push(kept);
        priced
    }

    /// The mean over deals of the bot's mix minus the file's, in chips. `who` may hold other hands.
    fn priced(&self, here: &Here, who: &[bool], moves: &Moves, seen: &Seen, players: &mut [Box<dyn Player>]) -> Priced {
        let &Here { state, seat, seed, attack, .. } = here;
        let n = state.num_players();
        let mut rng = Rng::new(mix(seed, 1));
        let still: u64 = (0..n).filter(|&s| !who[s]).fold(card_mask(state.board()), |m, s| m | card_mask(&state.hole_cards(s)));
        // Running sums of each changing seat's weights over the hands it may hold.
        let sums: Vec<Vec<(f64, usize)>> = (0..n)
            .map(|s| {
                let mut all = 0.0;
                let hands = (0..if who[s] { NUM_COMBOS } else { 0 }).filter(|&h| seen.weights[s][h] > 0.0 && card_mask(&combo_cards(h)) & still == 0);
                hands.map(|h| { all += seen.weights[s][h]; (all, h) }).collect()
            })
            .collect();
        // Deals by their own chances: every seat by its weights, thrown away if two hold the same card.
        let mut deals: Vec<([[Card; 2]; MAX_PLAYERS], usize)> = Vec::with_capacity(DRAWN);
        let mut running = Vec::with_capacity(DRAWN);
        let mut all = 0.0;
        let drawn = if who.iter().any(|&w| w) { DRAWN } else { 1 };
        while deals.len() < drawn {
            let (mut used, mut hole) = (still, state.deal().hole);
            let mut own = combo_index(hole[seat][0], hole[seat][1]);
            let fits = (0..n).filter(|&s| who[s]).all(|s| {
                let x = unit(&mut rng) * sums[s].last().expect("the hand it was dealt").0;
                let h = sums[s][sums[s].partition_point(|y| y.0 <= x).min(sums[s].len() - 1)].1;
                (hole[s], own) = (combo_cards(h), if s == seat { h } else { own });
                let free = used & card_mask(&hole[s]) == 0;
                used |= card_mask(&hole[s]);
                free
            });
            if fits {
                all += moves.apart(own);
                running.push(all);
                deals.push((hole, own));
            }
        }
        if all == 0.0 {
            return Priced::default();
        }
        let mut probs = ActionProbs::new();
        let (mut sum, mut squares, mut kinds) = (0.0, 0.0, [[0.0; 5]; 5]);
        let turn = unit(&mut rng);
        let mut parts = Vec::with_capacity(self.pairs);
        for k in 0..self.pairs {
            // Evenly spread over the deals, each as often as its two mixes differ.
            let at = (k as f64 + turn) / self.pairs as f64 * all;
            let (hole, own) = deals[running.partition_point(|&y| y <= at).min(drawn - 1)];
            let [a, b] = moves.two(own, unit(&mut rng));
            let mut deal = *state.deal();
            deal.hole = hole;
            let mut used = hole[..n].iter().fold(card_mask(state.board()), |m, h| m | card_mask(h));
            for slot in &mut deal.board[state.board().len()..] {
                *slot = loop {
                    let c = (unit(&mut rng) * 52.0) as Card;
                    if used >> c & 1 == 0 {
                        break c;
                    }
                };
                used |= 1 << *slot;
            }
            let dealt = state.with_deal(deal).expect("different cards");
            let dice = mix(seed, 1000 + k as u64);
            let mut end = |m| self.play_on(&dealt, m, dice, here.table, players, attack, &mut probs);
            let d = end(a) - end(b);
            sum += d;
            parts.push((own, all / drawn as f64 * d / self.pairs as f64));
            squares += d * d;
            kinds[moves.kind(own, a)][moves.kind(own, b)] += d;
        }
        let (n, apart) = (self.pairs as f64, all / drawn as f64);
        let mean = sum / n;
        let noise = apart * apart * (squares / n - mean * mean).max(0.0) / (n - 1.0).max(1.0);
        Priced { mean: apart * mean, noise, apart, kinds: kinds.map(|row| row.map(|x| apart * x / n)), parts: Arc::new(parts) }
    }
}

impl Sums {
    fn add(&mut self, x: &Sums) {
        self.chips += x.chips;
        for w in 0..3 {
            self.ways[w] += x.ways[w];
            self.noise[w] += x.noise[w];
        }
        self.streets.iter_mut().zip(x.streets).for_each(|(a, b)| *a += b);
        self.first.iter_mut().flatten().zip(x.first.iter().flatten()).for_each(|(a, b)| *a += b);
        self.thinks += x.thinks;
        for (a, b) in self.piles.iter_mut().zip(x.piles) {
            a.decisions += b.decisions;
            a.forks += b.forks;
            a.apart += b.apart;
            a.value += b.value;
        }
        self.decisions += x.decisions;
        self.forks += x.forks;
        self.odd += x.odd;
        self.thinking += x.thinking;
        self.pricing += x.pricing;
    }

    /// Makes the sum of some hands their mean: the money only. Decisions and seconds stay what they were in all.
    fn share(&mut self, of: f64) {
        self.chips *= of;
        self.thinks *= of;
        self.ways.iter_mut().chain(&mut self.streets).chain(self.first.iter_mut().flatten()).chain(self.piles.iter_mut().map(|h| &mut h.value)).for_each(|x| *x *= of);
        self.noise.iter_mut().for_each(|x| *x *= of * of);
    }
}

/// What the seat that counts wins in a hand that is over for it, all-in equity in place of the run-out.
fn chips(state: &State, seed: u64) -> f64 {
    if state.is_folded(HERO) {
        return -(state.committed()[HERO] as f64);
    }
    match all_in_equity(state, Some((DEFAULT_MAX_RUNOUTS, seed))) {
        Some(all) => all[HERO],
        None => state.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64,
    }
}

//! The council at the table.

use std::collections::{HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::Duration;

use arena::{Agent, Player, View};
use blueprint::seat::visible_state;
use blueprint::{Load, ReadRules, TableBlueprint};
use folknet::past::Past;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, State};
use outside::plcp::reader::Reader;

use crate::account::{paid, paid_apart};
use crate::cards::{Starts, HANDS, STARTS};
use crate::dice::{mix, Dice};
use crate::fitted::{Pull, Way};
use crate::fixed::{judge_by, spot, turned, Ahead, Allowed, Asked, Candidate, Clock, Followed, May, Others, Weighing, GROUP};
use crate::gaps::{unstored, Untold, PLCP, QUIET};
use crate::models::{library_with, Kind, Model, Part, Smooth};
use crate::notes::{Notes, GATE};
use crate::push::{Against, Push};
use crate::people::{self, Moods, Source};
use crate::reading::{turn, Reading};
use crate::rule::{choose, HEDGE};
use crate::shy::{ByKind, Shy};
use crate::spot::SEATS;
use crate::strange::Guess;
use crate::second::{self, first_decision, Played, Purses, Second};
use crate::ledger::Player as Read;
use crate::{diary, ledger, unlike, File};

/// Its name in `arena/agents.json`.
pub const PREFIX: &str = "council:";
/// Models of each kind asked about each player, as in the audit's program.
const ASKED: usize = 6;
/// The same for a fixed strategy, which always asks the same ones. With six it mattered which six.
const ALWAYS_ASKED: usize = 12;

/// How the council becomes a fixed strategy ([`crate::fixed`]).
#[derive(Clone, Debug, PartialEq)]
pub struct Fixed {
    /// Seeds every number that is drawn.
    pub salt: u64,
    /// Models of each kind asked about each player.
    pub asked: usize,
    /// Which of them: the first `asked` in the order of [`crate::unlike`] (0), the next ones (1), ...
    pub set: usize,
    /// Our file mixes its moves. `true`: the number that picks one comes from the spot, our cards and
    /// the salt. `false`: from the seat's own dice, as the plain file's does.
    pub home: bool,
    /// The time for one decision at the table. When it is up, the file's move is made.
    pub limit: Option<Duration>,
}

impl Fixed {
    pub fn salted(salt: u64) -> Fixed {
        Fixed { salt, asked: ALWAYS_ASKED, set: 0, home: true, limit: None }
    }
}

/// The switches.
#[derive(Clone, Debug, PartialEq)]
pub struct Options {
    /// Without it, the dice come from the deal, as in the audit's program.
    pub fixed: Option<Fixed>,
    /// The kinds of model that have a say. A test at a table made from one kind leaves it out.
    pub kinds: Vec<Kind>,
    /// Ask the models that fit what each player did in this session; without it, any of them.
    pub notes: bool,
    /// Act only when everybody still in is surely unlike us.
    pub gate: bool,
    /// The most a single hand may say for "not like us", for the gate: the logarithm of the odds.
    /// Without it one odd hand can open the gate.
    pub loudest: Option<f64>,
    /// Act only while the account of everybody still in covers this price a hand, in big blinds ([`crate::account`]).
    pub pays: Option<f64>,
    /// Everybody else at the table who may be a council too adds the price once more: what a player gives away once is
    /// in all their books, and they must not all spend it.
    pub shared: bool,
    /// What everybody's account starts with, in big blinds: the most that somebody who never pays can use up.
    pub credit: f64,
    /// [`HEDGE`].
    pub hedge: f64,
    /// Where the file has no stored answer ([`crate::gaps`]): the share of a player's hands without one
    /// above which the council is quiet. `None`: it never asks, and takes what the file does there at its word.
    pub quiet: Option<f64>,
    /// Draws the invented players and the amateurs.
    pub library_seed: u64,
    /// The folder of the players with a wrong goal, for [`Kind::Wrong`] ([`crate::wrong`]).
    pub wrong: Option<PathBuf>,
}

impl Default for Options {
    fn default() -> Options {
        Options {
            fixed: None,
            kinds: Kind::ALL.to_vec(),
            notes: true,
            gate: true,
            loudest: None,
            pays: None,
            shared: true,
            credit: 0.0,
            hedge: HEDGE,
            quiet: Some(QUIET),
            library_seed: 1,
            wrong: None,
        }
    }
}

/// A braver way for hands against players whose accounts are fuller ([`Trial::bold`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Bold {
    /// Big blinds a hand, counted as [`Options::pays`] is, and above it.
    pub pays: f64,
    /// So much must be left in the account after that price, counted in the same way, so that the bolder hands don't use up what the usual ones live on.
    pub from: f64,
    pub way: Bravery,
}

/// Hands with somebody still in who hasn't paid or isn't surely unlike us, a **guest**, beside somebody who has and is, a **host** ([`Trial::guests`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Guests {
    /// Big blinds a hand, counted as [`Options::pays`] is, on top of what the hand costs the hosts' accounts anyway. The fullest host's account pays it.
    pub pays: f64,
    /// So much must be left in a host's account after all that, counted in the same way.
    pub from: f64,
    /// How such a hand is weighed; `None`: as the council's other words say.
    pub way: Option<Bravery>,
    pub are: Company,
}

/// Who a guest is taken for, and what is asked of him. Only the first can be asked for in a name; the others are for measuring
/// (`docs/research/runs/council/mixed/README.md`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Company {
    /// Our own file: he holds what it would hold here, and plays on by it. Nothing is asked of him.
    File,
    /// One of the weak models, as everybody else. Nothing is asked of him.
    Models,
    /// The same, and only his account isn't asked, if the notes don't call him surely unlike us. The gate is.
    Unpaid,
    /// Our own file, and only the gate isn't asked. His account is.
    Unsure,
}

impl Guests {
    /// `PAYS:FROM` or `PAYS:FROM:WAY`, as `0.12:7.5:agreed`.
    fn of_word(word: &str) -> Option<Guests> {
        let mut parts = word.split(':');
        let mut number = || parts.next()?.parse::<f64>().ok().filter(|x| x.is_finite() && *x >= 0.0);
        let (pays, from) = (number()?, number()?);
        let way = match parts.next() {
            None => None,
            Some(way) => Some(Bravery::of_word(way)?),
        };
        parts.next().is_none().then_some(Guests { pays, from, way, are: Company::File })
    }
}

/// How a [`Bold`] hand is weighed. Each is braver than the one before.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Bravery {
    /// The average of the kinds decides, and extra bluffs need them all: `agree=off&bluffs=agree`.
    Agreed,
    /// The average decides about everything: `agree=off`.
    Average,
    /// The same, and no standard error is taken off: `agree=off&margin=0`.
    Plain,
    /// The same without the hedge.
    Free,
}

impl Bravery {
    fn of_word(word: &str) -> Option<Bravery> {
        Some(match word {
            "agreed" => Bravery::Agreed,
            "average" => Bravery::Average,
            "plain" => Bravery::Plain,
            "free" => Bravery::Free,
            _ => return None,
        })
    }

    fn weigh(self, usual: Weighing) -> Weighing {
        let average = Weighing { agree: false, ..usual };
        match self {
            Bravery::Agreed => Weighing { allowed: Allowed { bluffs: May::Agreed, ..usual.allowed }, ..average },
            Bravery::Average => average,
            Bravery::Plain => Weighing { margin: 0.0, push: None, each: None, ..average },
            Bravery::Free => Weighing { margin: 0.0, push: None, each: None, hedge: 0.0, ..average },
        }
    }
}

impl Bold {
    /// `PAYS:FROM:WAY`, as `0.19:3:agreed`.
    fn of_word(word: &str) -> Option<Bold> {
        let number = |x: &str, least: f64| x.parse::<f64>().ok().filter(|x| x.is_finite() && *x >= least);
        let mut parts = word.split(':');
        let bold = Bold {
            pays: number(parts.next()?, 0.0).filter(|x| *x > 0.0)?,
            from: number(parts.next()?, 0.0)?,
            way: Bravery::of_word(parts.next()?)?,
        };
        parts.next().is_none().then_some(bold)
    }
}

/// Another way of weighing the kinds' words, for a trial. A council gets it from [`Council::on_trial`], as in `examples/room.rs`. What it
/// measured: `docs/research/runs/council/room/README.md`. An agent's name may ask for [`Trial::agree`], [`Trial::allowed`],
/// [`Trial::debts`], [`Trial::now`], [`Trial::lent`], [`Trial::door`], [`Trial::own`], [`Trial::shy`], [`Trial::by_file`], [`Trial::raises`], [`Trial::real_draws`], [`Trial::smooth`], [`Trial::bold`], [`Trial::guests`] and [`Trial::moves`] only ([`Named::trial`]): they may become the next version (`docs/research/runs/council/next_version/PLAN.md`).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Trial {
    /// [`Weighing::agree`], [`Weighing::margin`], [`Weighing::deals`].
    pub agree: bool,
    pub margin: f64,
    pub deals: f64,
    /// Times that on the flop, the turn and the river, where a deal costs less and less time. `None`: as before the flop. `docs/research/runs/council/rest/STREETS.md`.
    pub streets: Option<[f64; 3]>,
    /// [`Weighing::boards`]: only for the moves that are tried at the table, not for those that are asked about on the way ([`Weighing::ahead`]).
    pub boards: u32,
    /// Another margin for a move that raises more than the file's, everywhere or only as far as it is meant for somebody who is still in ([`crate::push`]). `None`: [`Trial::margin`] too.
    pub push: Option<Push>,
    /// Errors taken off each kind's own figure where all of them must see the gain (`sizes=agree`, `bluffs=agree`; [`Weighing::each`]). `None`: [`Trial::margin`], as everywhere.
    /// `docs/research/runs/council/rest/EACH.md`.
    pub each: Option<f64>,
    /// All kinds are one: a player may be any of the asked models of any kind, and each counts as much as it fits the notes.
    pub pool: bool,
    /// Within a kind, a model counts by its fit to this power. 1: as in every named council. Above 1 it is a number of hands N, and the power
    /// is N / (N + n) after n hands of the session: as if no more than N hands counted.
    pub within: f64,
    /// A kind counts by its fit to this power, in the notes and in the hand being played. 1: as in the plain pot. 0: each kind as much as the
    /// others, as in the plain average. Above 1: as `within`. `None`: the usual, 1 with `pool` and 0 without. It means nothing where all must agree.
    pub between: Option<f64>,
    /// With `between`: every kind keeps this part of an equal say, however little it foretold. 0: none.
    pub keep: f64,
    /// Asks models that are fitted to each player during the session ([`crate::fitted`]).
    pub pull: Option<Pull>,
    /// With `pull`: so many models of each kind are fitted, the most different ones ([`crate::unlike`]).
    pub fitted: usize,
    /// The part of the average that single people have ([`Kind::People`]), whatever the number of kinds. `None`: as much as every other kind.
    pub voice: Option<f64>,
    /// [`Weighing::allowed`]: what it leaves out.
    pub allowed: Allowed,
    /// With `pays`: an account may go below 0. Otherwise it stops there, and an attacker whose bookings go up and down gets the good luck for nothing
    /// (`docs/research/runs/council/planner/README.md`).
    pub debts: bool,
    /// With `pays`: what was used on a player counts once for everybody who can still be a council **now**, not for as many as there could be in the
    /// hand in which it was used. Against five councils that is the same; at a table of strangers the first hands become cheaper once we know them
    /// (`docs/research/runs/council/cheaper_safety/README.md`).
    pub now: bool,
    /// With `pays`: if several councils may share what a player gives, a hand costs the price times their number to this power. 1: as in every named council. Above 1
    /// a hand is dear while the others at the table may be copies of us, and cheap once we know that we sit there alone, so the credit can be a large one
    /// (`docs/research/runs/council/alone/README.md`).
    pub copies: f64,
    /// How sure the council must be that a player is unlike us before it acts against them, and before it takes them for no council: the chance, from [`GATE`],
    /// as in every named council, to below 1. A strong player who isn't one of us passes the usual line by luck now and then
    /// (`docs/research/runs/council/alone/README.md`).
    pub sure: f64,
    /// How much surer it must be with every hand it has notes on a player for: the logarithm of the odds ([`GATE`] is 2.94 of it), added to [`Trial::sure`]. 0: the same line
    /// all evening, as in every named council. Against weak players the notes grow surer by 0.1 to 0.25 a hand; a strong player who isn't one of us stays just above
    /// the usual line all evening (`docs/research/runs/council/alone/README.md`).
    pub rise: f64,
    /// The gate as the notes had it when the hand started, as the price and the count of councils always are: no move of the hand being played opens it or shuts it. Else
    /// somebody who holds the notes just under the line can open the gate with one weak move whenever the cards are good, and is charged for those hands only
    /// (`docs/research/runs/council/alone/PICKS.md`).
    pub start: bool,
    /// With `shared=off`, a second door: the council is open too wherever one that isn't told that it sits alone would be, with this in the place of [`Trial::rise`]:
    /// everybody still in is over that lower line, and has an account that covers the price of all the councils that the notes can't rule out by it. A hand costs what it
    /// always costs. So being told, and a steeper line for it, never makes a council play less than before (`docs/research/runs/exam/told/FIVE_WEAK.md`).
    pub door: Option<f64>,
    /// With `door=`: the told door has a purse of its own, and the other one keeps the usual account as if there were no told door ([`Clean`]).
    pub clean: Option<Clean>,
    /// With `door=`: the told door is shut to whoever our notes are too sure of ([`Upper`]). Without `clean=` it then has an endless purse ([`Clean::ENDLESS`]).
    pub upper: Option<Upper>,
    /// The same for whoever no weak kind explains: the line is over the bits that the player's moves and shown hands cost the kind that fits best, above what it expected
    /// itself ([`crate::notes::Notes::least_surprise`]). A player whom one of our weak kinds describes stays near 0, and nobody can save up for later.
    pub fits: Option<Upper>,
    /// With `door=`: at the told door no single hand may say more than this for "not like us", the hand being played included ([`Notes::capped`]); what it says for "like us"
    /// isn't bounded. Somebody strong who limps now and then, only to look unlike us, then has to do it in more than every second hand, and that costs him more than he wins. The
    /// other door counts every hand in full, as without this word (`docs/research/runs/council/alone/told_cheat/third/README.md`).
    pub shout: Option<f64>,
    /// `later=N`: whoever sat down after the first hand of our session gets, once the notes have seen N of his hands, what the others have in the clean purse from the start
    /// ([`Clean::credit`]). Without the word he gets it never, so in every hand that he stays in the told door is shut, and at a table where people come and go that is soon most of them
    /// (`docs/research/runs/council/latecomers/README.md`). Every other rule of that door asks him as it asks everybody.
    pub later: Option<u32>,
    /// With `now`: of the credit, a council uses only one part of the number of councils that may be there to this power, as far as we know now, and all of it once we
    /// surely sit alone. 0: always all of it, as in every named council. Somebody who comes back again and again under new names lives on the credit alone
    /// (`docs/research/runs/council/alone/BREAK_IT.md`).
    pub lent: f64,
    /// With `now`: once everybody else is surely no council, a player's own account need only cover this part of what is used on them, and the rest may come
    /// from what the others at the table gave and we haven't used. `None`: everybody pays alone.
    pub own: Option<f64>,
    /// The models fold to big bets more often than they say ([`crate::shy`]).
    pub shy: Option<ByKind>,
    /// Every move that isn't the file's is written down with what the council believed ([`crate::diary`]), and asked anew with so many times the deals. 0: no.
    pub diary: f64,
    /// Every candidate move at every open decision is written down with what each kind says of it ([`crate::ledger`]).
    pub log: bool,
    /// The council may change moves. `false`: it keeps its notes and accounts, and chooses the file ([`crate::second`]), but plays that file's every move.
    pub moves: bool,
    /// When a move is tried out, we may also play on by our own file, a fifth plan beside the four simple ones ([`crate::playout::PLANS`]), before the flop and
    /// after it, or only for the moves before it (`docs/research/runs/council/own_plan/README.md`).
    pub by_file: ByFile,
    /// [`Weighing::raises`].
    pub raises: bool,
    /// The invented players, the amateurs and our own play-outs see draws as people do ([`crate::cards::real_draw`]). `false`: as in every named council until 30 December
    /// 2026, three to a flush on the flop is a strong draw to them, even with a single card of theirs, so that they stay in with a third of all hands for nothing
    /// (`docs/research/runs/council/draws/README.md`). The learned kinds keep the label that they were learned with.
    pub real_draws: bool,
    /// [`Weighing::ahead`]: planning our later moves of a hand, too (`docs/research/runs/council/rest/PLANNING_BUILD.md`).
    pub ahead: Option<Ahead>,
    /// `trust=FREE:RATE`: the plans that win more from weak players, and are worth more to whoever only pretends to be one, are for those whom a weak kind explains: [`Trial::ahead`]
    /// and [`Trial::by_file`] count only while everybody still in was under this line when the hand started, as [`Trial::fits`] counts it, and came to the table no later than the
    /// others or [`LATE`] hands ago. Against anybody else the council plays to the letter as it does without those two words, and no door is shut or opened by this one
    /// (`docs/research/runs/exam/told/PLANNING.md`).
    pub trust: Option<Upper>,
    /// The doubles copy people drawn from a smooth distribution, whom nobody ever was, and no longer sixteen rows of real ones
    /// (`docs/research/runs/council/smooth_d/README.md`). `None`: the rows.
    pub smooth: Option<Smooth>,
    /// With `pays`: braver ways for hands in which everybody still in has a fuller account, the dearer ones last. Each hand is charged by the dearest way
    /// that a player's account covers, whether it was used or not, as a hand that starts open always is
    /// (`docs/research/runs/council/bold/README.md`).
    pub bold: [Option<Bold>; BOLD],
    /// With `pays` and the gate: hands may be open in which somebody still in hasn't paid or isn't surely unlike us, as long as somebody else in it has and is
    /// (`docs/research/runs/council/mixed/README.md`).
    pub guests: Option<Guests>,
}

/// How many braver ways a council may have ([`Trial::bold`]).
pub const BOLD: usize = 4;

/// At which of our decisions our own file is one of the ways to play on. It then plays the rest of the hand, on every street.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ByFile {
    Never,
    /// At decisions before the flop. After it the four simple plans alone, as ever.
    Before,
    Always,
}

impl ByFile {
    pub fn at(self, s: &State) -> bool {
        self == ByFile::Always || self == ByFile::Before && s.board().is_empty()
    }
}

/// The same library, where the models of these kinds fold to big bets more often than they say.
pub fn corrected(library: Vec<Vec<Model>>, kinds: &[Kind], shy: &ByKind) -> Vec<Vec<Model>> {
    let of = |(models, kind): (Vec<Model>, &Kind)| match shy.of(*kind) {
        x if x == Shy::default() => models,
        x => models.into_iter().map(|m| Model::Shy(m.into(), x)).collect(),
    };
    library.into_iter().zip(kinds).map(of).collect()
}

/// A power of [`Trial::within`] or [`Trial::between`] after so many hands.
fn power(p: f64, hands: u32) -> f64 {
    if p <= 1.0 { p } else { p / (p + hands as f64) }
}

impl Trial {
    /// Takes the words of a trial out of a council's options: `agree=on|off`, `margin=X`, `each=X`, `deals=X`, `streets=F:T:R`, `boards=N`, `push=X[:people|:stays]` ([`Push`]), `pool=on|off`, `within=X`, `between=X`,
    /// `keep=X`, `pull=BEFORE:AFTER:FLOOR` ([`Pull`]), `fitted=N`, `voice=X`, `debts=on|off`, `counts=now|then`, `copies=X`, `lent=X`, `sure=X`, `rise=X`, `door=X`, `clean=CREDIT:PRICE[:debts]` ([`Clean`]), `upper=FREE:RATE` and `fits=FREE:RATE` ([`Upper`]), `shout=X`, `ahead=N:K`, `trust=FREE:RATE`, `later=N`, `opens=start|any`, `own=X`, `bluffs=on|off|agree`, `folds=on|off`, `calls=on|off|agree`,
    /// `sizes=on|off|agree`, `weak=X` ([`Allowed`]), `shy=...` ([`ByKind::of_words`]), `diary=X`, `log=on|off`, `plans=simple|file|file-before`, `raises=agree|average`, `draws=real|old`, `doubles=rows|large|small` ([`Smooth`]), `bold=PAYS:FROM:WAY+...` ([`Bold`]),
    /// `guests=PAYS:FROM[:WAY]` ([`Guests`]) and with it, for measuring, `company=file|models|unpaid|unsure` ([`Company`]), and `moves=on|off`. What is left is for [`Named::parse`].
    pub fn split(words: &str) -> Result<(Trial, String), String> {
        let (mut trial, mut rest, mut company, mut tilt, mut start) = (Trial::default(), vec![], None, 0.0, 0.0);
        for word in words.split('&') {
            let wrong = || format!("{word}: not a trial");
            let on = |value: &str| match value {
                "on" => Ok(true),
                "off" => Ok(false),
                _ => Err(wrong()),
            };
            let may = |value: &str| if value == "agree" { Ok(May::Agreed) } else { on(value).map(|yes| if yes { May::Yes } else { May::No }) };
            match word.split_once('=') {
                Some(("agree", x)) => trial.agree = on(x)?,
                Some(("pool", x)) => trial.pool = on(x)?,
                Some(("debts", x)) => trial.debts = on(x)?,
                Some(("counts", "now")) => trial.now = true,
                Some(("counts", "then")) => trial.now = false,
                Some(("counts", _)) => return Err(wrong()),
                Some(("copies", x)) => trial.copies = x.parse().ok().filter(|m| (1.0..=4.0).contains(m)).ok_or_else(wrong)?,
                Some(("sure", x)) => trial.sure = x.parse().ok().filter(|m| (GATE..1.0).contains(m)).ok_or_else(wrong)?,
                Some(("rise", x)) => trial.rise = x.parse().ok().filter(|m| (0.0..=0.5).contains(m)).ok_or_else(wrong)?,
                Some(("door", x)) => trial.door = Some(x.parse().ok().filter(|m| (0.0..=0.5).contains(m)).ok_or_else(wrong)?),
                Some(("clean", x)) => trial.clean = Some(Clean::of_word(x).ok_or_else(wrong)?),
                Some(("upper", x)) => trial.upper = Some(Upper::of_word(x).ok_or_else(wrong)?),
                Some(("fits", x)) => trial.fits = Some(Upper::of_word(x).ok_or_else(wrong)?),
                Some(("shout", x)) => trial.shout = Some(x.parse().ok().filter(|m| (0.1..=20.0).contains(m)).ok_or_else(wrong)?),
                Some(("later", x)) => trial.later = Some(x.parse().ok().filter(|n| (1..=1000).contains(n)).ok_or_else(wrong)?),
                Some(("trust", x)) => trial.trust = Some(Upper::of_word(x).ok_or_else(wrong)?),
                Some(("opens", "start")) => trial.start = true,
                Some(("opens", "any")) => trial.start = false,
                Some(("opens", _)) => return Err(wrong()),
                Some(("lent", x)) => trial.lent = x.parse().ok().filter(|m| (0.0..=4.0).contains(m)).ok_or_else(wrong)?,
                Some(("own", x)) => trial.own = Some(x.parse().ok().filter(|m| (0.0..=1.0).contains(m)).ok_or_else(wrong)?),
                Some(("moves", x)) => trial.moves = on(x)?,
                Some(("log", x)) => trial.log = on(x)?,
                Some(("plans", "file")) => trial.by_file = ByFile::Always,
                Some(("plans", "file-before")) => trial.by_file = ByFile::Before,
                Some(("plans", "simple")) => trial.by_file = ByFile::Never,
                Some(("plans", _)) => return Err(wrong()),
                Some(("raises", "average")) => trial.raises = true,
                Some(("raises", "agree")) => trial.raises = false,
                Some(("raises", _)) => return Err(wrong()),
                Some(("draws", "real")) => trial.real_draws = true,
                Some(("draws", "old")) => trial.real_draws = false,
                Some(("draws", _)) => return Err(wrong()),
                Some(("doubles", "rows")) => trial.smooth = None,
                Some(("doubles", x)) => trial.smooth = Some(Smooth::of_word(x).ok_or_else(wrong)?),
                Some(("bold", x)) => {
                    let ways = x.split('+').map(|x| Bold::of_word(x).ok_or_else(wrong)).collect::<Result<Vec<Bold>, _>>()?;
                    // The account that covers a dearer way covers the cheaper ones too.
                    let rising = ways.windows(2).all(|x| x[0].pays < x[1].pays && x[0].pays + x[0].from <= x[1].pays + x[1].from);
                    if ways.len() > BOLD || !rising {
                        return Err(wrong());
                    }
                    trial.bold = std::array::from_fn(|k| ways.get(k).copied());
                }
                Some(("guests", x)) => trial.guests = Some(Guests::of_word(x).ok_or_else(wrong)?),
                Some(("company", x)) => {
                    company = Some(match x {
                        "file" => Company::File,
                        "models" => Company::Models,
                        "unpaid" => Company::Unpaid,
                        "unsure" => Company::Unsure,
                        _ => return Err(wrong()),
                    })
                }
                Some(("bluffs", x)) => trial.allowed.bluffs = may(x)?,
                Some(("folds", x)) => trial.allowed.folds = on(x)?,
                Some(("calls", x)) => trial.allowed.calls = may(x)?,
                Some(("sizes", x)) => trial.allowed.sizes = may(x)?,
                Some(("weak", x)) => trial.allowed.weak = x.parse().ok().filter(|m| (0.0..=1.0).contains(m)).ok_or_else(wrong)?,
                Some(("margin", x)) => trial.margin = x.parse().ok().filter(|m| (0.0..=10.0).contains(m)).ok_or_else(wrong)?,
                Some(("each", x)) => trial.each = Some(x.parse().ok().filter(|m| (0.0..=10.0).contains(m)).ok_or_else(wrong)?),
                Some(("push", x)) => trial.push = Some(Push::of_word(x).ok_or_else(wrong)?),
                Some(("within", x)) => trial.within = x.parse().ok().filter(|m| (0.0..=1000.0).contains(m)).ok_or_else(wrong)?,
                Some(("between", x)) => trial.between = Some(x.parse().ok().filter(|m| (0.0..=1000.0).contains(m)).ok_or_else(wrong)?),
                Some(("keep", x)) => trial.keep = x.parse().ok().filter(|m| (0.0..=1.0).contains(m)).ok_or_else(wrong)?,
                Some(("pull", x)) => {
                    let numbers = x.split(':').map(|x| x.parse().ok().filter(|m| (0.0..=10.0).contains(m)).ok_or_else(wrong));
                    let &[before, after, floor] = &numbers.collect::<Result<Vec<f64>, _>>()?[..] else { return Err(wrong()) };
                    trial.pull = Some(Pull { before, after, floor: Some(floor).filter(|x| *x < 0.5).ok_or_else(wrong)?, tilt: 0.0, start: 0.0 });
                }
                Some(("fitted", x)) => trial.fitted = x.parse().ok().filter(|n| (1..=1000).contains(n)).ok_or_else(wrong)?,
                Some(("voice", x)) => trial.voice = Some(x.parse().ok().filter(|m| (0.01..=0.99).contains(m)).ok_or_else(wrong)?),
                Some(("shy", x)) => trial.shy = Some(ByKind::of_words(x).ok_or_else(wrong)?),
                Some(("diary", x)) => trial.diary = x.parse().ok().filter(|n| (0.0..=100.0).contains(n)).ok_or_else(wrong)?,
                Some(("deals", x)) => trial.deals = x.parse().ok().filter(|n| (1.0..=100.0).contains(n)).ok_or_else(wrong)?,
                Some(("streets", x)) => {
                    let times = x.split(':').map(|x| x.parse().ok().filter(|n| (1.0..=100.0).contains(n)).ok_or_else(wrong));
                    trial.streets = Some(times.collect::<Result<Vec<f64>, _>>()?.try_into().map_err(|_| wrong())?);
                }
                Some(("boards", x)) => trial.boards = x.parse().ok().filter(|n| (2..=1000).contains(n)).ok_or_else(wrong)?,
                // Only for measurements: no agent's name may hold these three.
                Some(("ahead", x)) => {
                    let (deals, few) = x.split_once(':').ok_or_else(wrong)?;
                    let deals = deals.parse().ok().filter(|n| (8.0..=96.0).contains(n)).ok_or_else(wrong)?;
                    trial.ahead = Some(Ahead { deals, few: few.parse().ok().filter(|n| (1..=1000).contains(n)).ok_or_else(wrong)? });
                }
                Some(("tilt", x)) => tilt = x.parse().ok().filter(|m| (0.0..=3.0).contains(m)).ok_or_else(wrong)?,
                Some(("start", x)) => start = x.parse().ok().filter(|m| (0.0..=2.0).contains(m)).ok_or_else(wrong)?,
                _ => rest.push(word),
            }
        }
        if tilt > 0.0 {
            trial.pull.as_mut().ok_or("tilt=X is for models that are corrected, with pull=")?.tilt = tilt;
        }
        if start > 0.0 {
            trial.pull.as_mut().ok_or("start=X is for models that are corrected, with pull=")?.start = start;
        }
        match (company, &mut trial.guests) {
            (Some(company), Some(guests)) => guests.are = company,
            (Some(_), None) => return Err("company= goes with guests=".into()),
            _ => {}
        }
        Ok((trial, rest.join("&")))
    }
}

impl Default for Trial {
    /// None: as every named council weighs them.
    fn default() -> Trial {
        let Weighing { agree, margin, deals, allowed, .. } = Weighing::usual(0.0);
        Trial { agree, margin, deals, streets: None, boards: 0, push: None, each: None, pool: false, within: 1.0, between: None, keep: 0.0, pull: None, fitted: 64, voice: None, allowed, debts: false, now: false, copies: 1.0, lent: 0.0, sure: GATE, rise: 0.0, door: None, clean: None, upper: None, fits: None, shout: None, start: false, own: None, shy: None, diary: 0.0, log: false, moves: true, by_file: ByFile::Never, raises: false, real_draws: false, smooth: None, ahead: None, trust: None, later: None, bold: [None; BOLD], guests: None }
    }
}

/// The purse of the door of a council that is told that it sits alone ([`Trial::clean`]), against somebody who knows it and pays by striking
/// (`docs/research/runs/council/alone/told_cheat/clean/README.md`). A hand in which only this door is open, when it starts or at one of our decisions, costs `price`.
/// A gift counts only if it was made **to us while we played our file**: by a move before our fold, in a hand in which the council was open against him at none of our decisions. Where it was
/// open, what looks like a gift may be the strike itself; and what he does once we are gone may be good play against the others, whom he may know better than our file does.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Clean {
    /// What everybody starts with who sits there in the first hand of our session, in big blinds. Whoever comes later starts with nothing ([`Trial::later`]).
    pub credit: f64,
    pub price: f64,
    /// Whether it may go below 0, so that bad luck in what is booked isn't forgotten.
    pub debts: bool,
}

impl Clean {
    /// More than 4,000 hands: for a told door that another rule guards. Whoever comes later still has no credit ([`Trial::later`]).
    pub const ENDLESS: Clean = Clean { credit: 900.0, price: 0.19, debts: false };

    /// `CREDIT:PRICE[:debts]`.
    fn of_word(word: &str) -> Option<Clean> {
        let mut parts = word.split(':');
        let mut number = |most: f64| parts.next()?.parse().ok().filter(|x| (0.0..=most).contains(x));
        let (credit, price) = (number(900.0)?, number(10.0).filter(|x| *x > 0.0)?);
        let debts = match parts.next() {
            None => false,
            Some("debts") => true,
            Some(_) => return None,
        };
        parts.next().is_none().then_some(Clean { credit, price, debts })
    }
}

/// The upper line of the told door ([`Trial::upper`], `docs/research/runs/council/alone/told_cheat/upper/README.md`). Real weak players play a little unlike our file. Somebody who strikes
/// at an open council plays wildly unlike it, and the notes grow sure of that much faster. So this door is shut against a player of whom they were surer than `free + rate x hands` when the
/// hand started: the logarithm of the odds ([`Council::sureness`]) and the hands that they hold. The other door knows nothing of it.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Upper {
    pub free: f64,
    pub rate: f64,
}

/// Whoever comes to the table later than the others is a new name, maybe of somebody who sat there before, and is met without [`Trial::trust`] for so many hands.
pub const LATE: u32 = 30;

/// Whether a weak kind explains the player at `seat` well enough ([`Trial::trust`]), by the notes at the start of the hand.
fn explained(line: Upper, seat: usize, known: &Known<'_>) -> bool {
    let longest = known.iter().flatten().filter(|x| !x.nobody).map(|x| x.hands).max().unwrap_or(0);
    known[seat].is_some_and(|x| {
        let late = x.hands < LATE && 2 * x.hands < longest;
        !late && x.least_surprise().is_some_and(|bits| bits <= line.at(x.hands))
    })
}

impl Upper {
    /// `FREE:RATE`.
    fn of_word(word: &str) -> Option<Upper> {
        let (free, rate) = word.split_once(':')?;
        let number = |x: &str| x.parse().ok().filter(|x| (0.0..=100.0).contains(x));
        Some(Upper { free: number(free)?, rate: number(rate)? })
    }

    /// Where the line is after so many hands.
    pub fn at(self, hands: u32) -> f64 {
        self.free + self.rate * hands as f64
    }
}

/// One way through the gate: how much surer the notes must be with every hand, and whether everybody whom they can't rule out counts as one of us in the price.
#[derive(Clone, Copy, Debug)]
struct Door {
    rise: f64,
    shared: bool,
    /// The price of a hand, if its own clean purse pays and not the account ([`Trial::clean`]).
    clean: Option<f64>,
    /// Whom it is shut to although the notes say that they are unlike us ([`Trial::upper`]).
    upper: Option<Upper>,
    fits: Option<Upper>,
    /// The most that a single hand may say for "not like us" here ([`Options::loudest`], [`Trial::shout`]).
    loudest: Option<f64>,
}

/// The council, shared by every seat and thread that plays it.
pub struct Council {
    file: Arc<dyn File>,
    library: Vec<Vec<Model>>,
    /// By kind: the models a fixed council asks when it knows nothing, and after them all the rest.
    order: Vec<Vec<usize>>,
    /// Which kind has its say first: the quickest.
    say: Vec<usize>,
    options: Options,
    trial: Trial,
    /// By kind: the models that are fitted ([`Trial::fitted`]).
    fitted: Vec<Vec<usize>>,
    /// Decisions at the table that ran out of time.
    struck: AtomicU64,
    second: Option<Second>,
    /// Files of strong players who aren't us ([`Council::with_strangers`]).
    strangers: Vec<Arc<dyn File>>,
    /// What it knows of an empty chair.
    nobody: Notes,
}

/// What is known of each seat's player. `None`: nothing.
pub type Known<'a> = [Option<&'a Notes>; SEATS];

/// By kind, in which order its models are asked before anything is known of a player: each as unlike the ones before it as can be. For a fixed council.
fn orders(library: &[Vec<Model>], options: &Options) -> Vec<Vec<usize>> {
    options.fixed.as_ref().map_or(vec![], |fixed| {
        let of_kind = |models: &Vec<Model>| {
            let mut order = unlike::order(models);
            order.rotate_left(fixed.set * fixed.asked % models.len());
            order
        };
        library.iter().map(of_kind).collect()
    })
}

/// Whether nobody sits in `seat` ([`Notes::on_nobody`]): no player, so no council that shares, no guest and no account.
fn is_empty(known: &Known<'_>, seat: usize) -> bool {
    known[seat].is_some_and(|notes| notes.nobody)
}

impl Council {
    pub fn new(file: Arc<dyn File>, options: Options) -> Council {
        let own = if options.kinds.contains(&Kind::People) { people::own() } else { None };
        Council::with_people(file, options, own.as_ref())
    }

    /// [`Council::new`], where the single people come from `people`: for the programs that measure.
    pub fn with_people(file: Arc<dyn File>, options: Options, people: Option<&Source>) -> Council {
        let library = library_with(&options.kinds, options.library_seed, people, options.wrong.as_deref());
        let order = orders(&library, &options);
        let quickest = [Kind::Learned, Kind::Invented, Kind::Amateurs, Kind::Wrong, Kind::Doubles, Kind::People];
        let file: Arc<dyn File> = if options.quiet.is_none() && file.has_gaps() { Arc::new(Untold(file)) } else { file };
        let say = quickest.iter().filter_map(|kind| options.kinds.iter().position(|k| k == kind)).collect();
        let nobody = Notes::on_nobody(&library);
        Council { file, library, order, say, options, trial: Trial::default(), fitted: vec![], struck: AtomicU64::new(0), second: None, strangers: vec![], nobody }
    }

    /// The same council with a third answer in its notes: strong, but not one of us. Each of `files` is a guess at such a player, at its full weight beside our own file, so that
    /// nobody is surely unlike us whom any of them explains (`docs/research/runs/council/strong_stranger/README.md`). They play nothing, and nobody is taken for a copy of them.
    /// Where one of them is lost, at a table that it wasn't made for, it is no guess (`strange.rs`).
    pub fn with_strangers(self, files: Vec<Arc<dyn File>>) -> Council {
        assert!(files.is_empty() || self.is_fixed() && self.options.notes && self.options.gate, "strangers are for a fixed council with notes and the gate");
        assert!(files.is_empty() || self.options.loudest.is_none() && self.second.is_none(), "strangers don't go with loudest= or a second file");
        let guess = |file| Arc::new(Guess { file, ours: Arc::clone(&self.file) }) as Arc<dyn File>;
        Council { strangers: files.into_iter().map(guess).collect(), ..self }
    }

    /// The same council with more types in kind T, those that a program lent as `file` ([`crate::models::lend`]). **For measurements only.** Before [`Council::on_trial`].
    pub fn with_types(mut self, file: usize) -> Council {
        assert!(self.trial == Trial::default(), "the trial comes after the types");
        let kind = self.options.kinds.iter().position(|k| *k == Kind::Learned).expect("a council with learned types");
        self.library[kind].extend((0..crate::models::types(file).types.len()).map(|i| Model::Learned(file, i)));
        self.order = orders(&self.library, &self.options);
        self.nobody = Notes::on_nobody(&self.library);
        self
    }

    /// The same council with a second file, which plays whole hands against players who are surely unlike us and whose accounts cover `pays` big blinds,
    /// counted as [`Options::pays`] is ([`crate::second`]). `gate`: how sure it must be of them, [`GATE`] as the council itself, or more.
    pub fn with_second(self, file: Arc<dyn File>, pays: f64, gate: f64) -> Council {
        assert!((GATE..1.0).contains(&gate), "the second file's gate is at least the council's");
        assert!(self.is_fixed() && self.options.notes && self.options.gate, "a second file is for a fixed council with notes and the gate");
        Council { second: Some(Second { file, pays, gate }), ..self }
    }

    /// The same council with another way of weighing, for a fixed one.
    pub fn on_trial(self, trial: Trial) -> Council {
        assert!(self.is_fixed() || trial == Trial::default(), "a trial is of a fixed council");
        assert!(trial.between.is_none() || trial.pool || !trial.agree, "between= means nothing where all kinds must agree");
        assert!(trial.keep == 0.0 || (trial.between.is_some() && !trial.pool), "keep= is a floor for the kinds' say in an average, with between=");
        assert!(trial.voice.is_none() || (!trial.agree && !trial.pool && self.options.kinds.contains(&Kind::People)), "voice= is the part of single people in an average");
        assert!(trial.shy.is_none() || trial.pull.is_none(), "shy= and pull= are two ways to correct a model");
        let plain = trial.within == 1.0 && trial.between.is_none() && !trial.pool && trial.diary == 0.0;
        assert!(trial.guests.is_none() || (plain && self.options.gate && self.options.notes && self.options.pays.is_some()), "guests= is for a council with notes, the gate and an account, and with the usual say of the kinds");
        assert!(trial.ahead.is_none() || (plain && trial.guests.is_none() && !trial.raises && !trial.log), "ahead= is for a council with the usual say of the kinds, beside nobody");
        let fitted = self.order.iter().map(|x| x.iter().take(trial.fitted).copied().collect()).collect();
        // The sixteen of a smooth crowd come in the order they are asked in, as those of the rows do.
        let library = match trial.smooth {
            Some(smooth) => self.library.into_iter().map(|kind| kind.into_iter().map(|m| m.with_smooth(smooth)).collect()).collect(),
            None => self.library,
        };
        // The order stays that of the models as they were.
        let library = if trial.real_draws { library.into_iter().map(|kind| kind.into_iter().map(Model::with_real_draws).collect()).collect() } else { library };
        let library = match trial.shy {
            Some(shy) => corrected(library, &self.options.kinds, &shy),
            None => library,
        };
        Council { trial, fitted, library, ..self }
    }

    pub fn file(&self) -> &dyn File {
        &*self.file
    }

    /// The second file, if there is one.
    pub fn second(&self) -> Option<&Second> {
        self.second.as_ref()
    }

    /// The file whose moves are the home moves of a hand: the strong one, or the second.
    pub fn file_of(&self, second: bool) -> &dyn File {
        if second { &*self.second.as_ref().expect("a second file").file } else { &*self.file }
    }

    pub fn library(&self) -> &[Vec<Model>] {
        &self.library
    }

    /// Whether it keeps notes on the players of a session.
    pub fn remembers(&self) -> bool {
        self.options.notes || self.options.gate || self.options.pays.is_some()
    }

    /// The models asked about each player: those that fit the notes best, in an order drawn from
    /// `seed` where the notes don't say.
    fn asked(&self, known: &Known<'_>, us: usize, seed: u64) -> Vec<[Vec<(&Model, f64)>; SEATS]> {
        let of_seat = |kind: usize, seat: usize| {
            let models = &self.library[kind];
            let weights = match known[seat] {
                Some(notes) if self.options.notes => notes.weights(kind),
                _ => vec![1.0; models.len()],
            };
            let mut order: Vec<(&Model, f64)> = models.iter().zip(weights).collect();
            let mut dice = Dice::new(mix(seed, 40 + seat as u64));
            for i in (1..order.len()).rev() {
                order.swap(i, dice.below(i + 1));
            }
            order.sort_by(|a, b| b.1.total_cmp(&a.1));
            order.truncate(ASKED);
            order
        };
        let of_kind = |kind| std::array::from_fn(|seat| if seat == us { vec![] } else { of_seat(kind, seat) });
        (0..self.library.len()).map(of_kind).collect()
    }

    /// The move our file makes at `view`, where `s` is what it shows.
    pub fn home(&self, view: &View<'_>, s: &State, probs: &mut ActionProbs) -> Action {
        self.home_of(false, view, s, probs)
    }

    /// [`Council::home`] in a hand that the second file plays, or that it doesn't.
    pub fn home_of(&self, second: bool, view: &View<'_>, s: &State, probs: &mut ActionProbs) -> Action {
        let file = self.file_of(second);
        probs.clear();
        file.chances(&PublicState::new(s), view.hole(), probs);
        if matches!(self.options.fixed, Some(Fixed { home: true, .. })) {
            return self.drawn(spot(&turned(s)), view.hole(), probs).expect("a fixed draw");
        }
        // The same draw as the plain file's in this seat.
        file.draw(view, probs)
    }

    /// The file's move with `hand` at `spot`, where the salt draws it from its chances.
    pub fn drawn(&self, spot: u64, hand: [Card; 2], probs: &ActionProbs) -> Option<Action> {
        let fixed = self.options.fixed.as_ref().filter(|fixed| fixed.home)?;
        let number = mix(mix(fixed.salt ^ 0x5555, spot), Starts::get().at(hand) as u64);
        Some(probs.sample(Dice::new(number).unit()).expect("the file has a move"))
    }

    /// How many decisions at the table ran out of time ([`Fixed::limit`]) and made the file's move.
    pub fn struck(&self) -> u64 {
        self.struck.load(Ordering::Relaxed)
    }

    /// Whether it plays as the file whenever somebody it knows nothing about is still in: with `pays=` nobody without an account has paid
    /// ([`Council::everybody_paid`]). Without it a council may open within one hand, by what is done there. With [`Trial::guests`] it may open beside a stranger,
    /// but only against somebody it knows: whoever knows nobody still plays the file.
    pub fn is_shut_to_strangers(&self) -> bool {
        self.options.pays.is_some()
    }

    pub fn is_fixed(&self) -> bool {
        self.options.fixed.is_some()
    }

    /// The `count` models of a kind that fit the notes on a player best, by their numbers, and how much each counts.
    fn asked_by(&self, kind: usize, notes: Option<&Notes>, count: usize) -> Vec<(usize, f64)> {
        let weights = match notes {
            Some(notes) if self.options.notes => notes.weights(kind),
            _ => vec![1.0; self.library[kind].len()],
        };
        let mut order = self.order[kind].clone();
        order.sort_by(|&a, &b| weights[b].total_cmp(&weights[a]));
        order.truncate(count);
        order.into_iter().map(|i| (i, weights[i])).collect()
    }

    /// The models a fixed council asks about each player: those that fit the notes best, by the fixed
    /// order where the notes don't say.
    fn asked_of_all(&self, fixed: &Fixed, s: &State, known: &Known<'_>) -> Vec<[Vec<Candidate<'_>>; SEATS]> {
        let us = s.current_player();
        let of_seat = |kind: usize, notes: Option<&Notes>| {
            self.asked_by(kind, notes, fixed.asked).into_iter().map(|(i, weight)| (i, &self.library[kind][i], weight)).collect()
        };
        let still_in = |seat: usize| seat < s.num_players() && Some(seat) != us && !s.is_folded(seat);
        let of_kind = |kind| std::array::from_fn(|seat| if still_in(seat) { of_seat(kind, known[seat]) } else { vec![] });
        (0..self.library.len()).map(of_kind).collect()
    }

    /// What each kind of model says that the player in `seat` holds at `s` ([`turned`]), whoever is to act there: how likely the kind was to act as
    /// the player did in this hand, and by hand the chance of doing so, the models of a kind counted by the notes. For whoever wants to search with it
    /// (`docs/research/runs/council_river/README.md`); the council itself draws hands instead.
    pub fn hands_at(&self, s: &State, us: usize, seat: usize, known: &Known<'_>) -> Vec<(f64, Vec<f64>)> {
        let fixed = self.options.fixed.as_ref().expect("a fixed council");
        let board = crate::cards::mask(s.board());
        let free: Vec<bool> = Starts::get().hands.iter().map(|h| board & crate::cards::mask(h) == 0).collect();
        let mut followed = Followed::default();
        followed.moods = self.moods(known);
        followed.follow(s, us);
        let of_kind = |kind: usize| {
            let weights = match known[seat] {
                Some(notes) if self.options.notes => notes.weights(kind),
                _ => vec![1.0; self.library[kind].len()],
            };
            let mut order = self.order[kind].clone();
            order.sort_by(|&a, &b| weights[b].total_cmp(&weights[a]));
            order.truncate(fixed.asked);
            let all: f64 = order.iter().map(|&i| weights[i]).sum();
            let mut sum = vec![0.0; HANDS];
            for i in order {
                let theirs = followed.weights(&self.library[kind][i], (kind, i), seat);
                sum.iter_mut().zip(theirs).zip(&free).filter(|x| *x.1).for_each(|((sum, w), _)| *sum += weights[i] / all * w);
            }
            (sum.iter().sum::<f64>() / free.iter().filter(|x| **x).count() as f64, sum)
        };
        (0..self.library.len()).map(of_kind).collect()
    }

    /// The models of all kinds in one list ([`Trial::pool`]): those asked of each kind, each kind as likely as the others
    /// before anything was seen, and each model as likely as the others of its kind.
    fn pooled(&self, fixed: &Fixed, s: &State, known: &Known<'_>) -> [Vec<Candidate<'_>>; SEATS] {
        let by_kind = self.asked_of_all(fixed, s, known);
        std::array::from_fn(|seat| {
            let best = |kind: usize| match known[seat] {
                Some(notes) if self.options.notes => notes.models[kind].iter().copied().fold(f64::MIN, f64::max),
                _ => 0.0,
            };
            let most = (0..by_kind.len()).map(best).fold(f64::MIN, f64::max);
            let of_kind = |(kind, seats): (usize, &[Vec<Candidate<'_>>; SEATS])| {
                let share = (best(kind) - most).exp() / self.library[kind].len() as f64;
                // Their numbers are their own, so that nothing read for the gate is taken for theirs.
                seats[seat].iter().map(|&(i, _, weight)| (1000 * (kind + 1) + i, &self.library[kind][i], weight * share)).collect::<Vec<_>>()
            };
            by_kind.iter().enumerate().flat_map(of_kind).collect()
        })
    }

    /// Everybody still in, in a trial with [`Trial::within`], [`Trial::between`] or [`Trial::pull`]: by kind, or all kinds in one list.
    fn on_other_terms<'a>(&'a self, fixed: &Fixed, s: &State, known: &Known<'a>) -> Others<'a> {
        let Trial { within, pool, .. } = self.trial;
        let between = self.trial.between.unwrap_or(if pool { 1.0 } else { 0.0 });
        let mut by_kind: Vec<[Vec<Candidate<'a>>; SEATS]> = self.asked_of_all(fixed, s, known);
        // By kind and seat: how well the kind foretold the player, as a logarithm, at the power that counts.
        let mut told = vec![[0.0; SEATS]; by_kind.len()];
        let mut powers = [between; SEATS];
        for (kind, seats) in by_kind.iter_mut().enumerate() {
            for (seat, asked) in seats.iter_mut().enumerate().filter(|x| !x.1.is_empty()) {
                let notes = known[seat].filter(|_| self.options.notes);
                let tailor = notes.and_then(|x| x.tailor.as_deref()).filter(|x| !x.best.is_empty());
                let [within, between] = [within, between].map(|p| power(p, notes.map_or(0, |x| x.hands)));
                match tailor {
                    // Their numbers are their own, as in the pot.
                    Some(x) => *asked = x.best[kind].iter().map(|(i, model, told)| (GROUP / 2 + i, model, (within * (told - x.best[kind][0].2)).exp())).collect(),
                    None => asked.iter_mut().for_each(|x| x.2 = x.2.powf(within)),
                }
                told[kind][seat] = between * tailor.map_or_else(|| notes.map_or(0.0, |x| x.told(kind)), |x| x.kinds[kind]);
                powers[seat] = between;
            }
        }
        if !pool {
            return Others::at(s, by_kind).with_shares(told, powers);
        }
        let one_list = std::array::from_fn(|seat| {
            let most = told.iter().map(|x| x[seat]).fold(f64::MIN, f64::max);
            let of_kind = |(kind, seats): (usize, &mut [Vec<Candidate<'a>>; SEATS])| {
                let asked = std::mem::take(&mut seats[seat]);
                let share = (told[kind][seat] - most).exp() / asked.iter().map(|x| x.2).sum::<f64>();
                asked.into_iter().map(move |(i, model, weight)| (GROUP * (kind + 1) + i, model, weight * share)).collect::<Vec<_>>()
            };
            by_kind.iter_mut().enumerate().flat_map(of_kind).collect()
        });
        Others::at(s, vec![one_list]).softly(powers)
    }

    /// As a fixed strategy: our move at `s` for each hand of `asked` and each move the file may make
    /// with it. `s` is [`turned`], `followed` has followed it, and no hidden card is looked at.
    ///
    /// Before the flop the suits don't count, as they don't for the file: all hands of a kind, say ace
    /// and king suited, get one answer.
    pub fn answer(
        &self,
        s: &State,
        asked: &[Asked],
        followed: &mut Followed,
        known: &Known<'_>,
        clock: &Clock,
    ) -> Vec<Vec<Action>> {
        if !s.board().is_empty() {
            return self.answer_each(s, asked, followed, known, clock);
        }
        let starts = Starts::get();
        let kind = |x: &Asked| starts.start[starts.at(x.hand)] as usize;
        let mut kinds: Vec<Asked> = vec![];
        let mut places = [usize::MAX; STARTS];
        for x in asked {
            let place = &mut places[kind(x)];
            if *place == usize::MAX {
                *place = kinds.len();
                kinds.push(Asked { hand: starts.stands[kind(x)], homes: vec![] });
            }
            let homes = &mut kinds[*place].homes;
            x.homes.iter().for_each(|home| if !homes.contains(home) { homes.push(*home) });
        }
        let answers = self.answer_each(s, &kinds, followed, known, clock);
        let of = |x: &Asked, home: &Action| {
            let place = places[kind(x)];
            let home = kinds[place].homes.iter().position(|a| a == home).expect("it was asked");
            answers[place][home]
        };
        asked.iter().map(|x| x.homes.iter().map(|home| of(x, home)).collect()).collect()
    }

    /// What each player had been through before this hand, if single people are asked and there are notes.
    fn moods(&self, known: &Known<'_>) -> [Moods; SEATS] {
        known.map(|notes| notes.map_or(Moods::default(), |x| x.past.moods()))
    }

    /// The kind of single people, if there is one and a trial gives it a part of its own ([`Trial::voice`]): how much louder it speaks.
    fn louder(&self) -> Option<(usize, f64)> {
        self.trial.voice.and_then(|part| {
            let kind = self.options.kinds.iter().position(|k| *k == Kind::People)?;
            Some((kind, (part / (1.0 - part) * (self.library.len() - 1) as f64).ln()))
        })
    }

    /// Whether it may be open at `s` at all: somebody can be asked, and everybody still in has paid.
    fn may_open(&self, door: Door, s: &State, known: &Known<'_>) -> bool {
        // Without a price it is never charged for being open, so there is nothing to find out.
        !self.library.is_empty() && (self.trial.moves || self.options.pays.is_some()) && self.options.pays.is_none_or(|pays| self.everybody_covers(door, pays, s, known))
    }

    /// Whether a fixed council is open at `s`, which is [`turned`], with these notes: whether it would judge the moves there ([`Followed::judged`] after
    /// [`Council::answer`]). It judges none here, so this is quick.
    pub fn opens(&self, s: &State, known: &Known<'_>) -> bool {
        let fixed = self.options.fixed.as_ref().expect("a fixed council");
        if !self.trial.moves || !self.a_door_may_open(s, known) && self.guests_at(s, known).is_none() {
            return false;
        }
        let mut followed = Followed::default();
        self.follow(&mut followed, s, known);
        self.opened(fixed, s, known, &mut followed).is_some()
    }

    /// The gate that `rise` and `shared=` ask for.
    fn own_door(&self) -> Door {
        Door { rise: self.trial.rise, shared: self.options.shared, clean: self.clean().map(|x| x.price), upper: self.trial.upper, fits: self.trial.fits, loudest: self.options.loudest.or(self.trial.shout) }
    }

    /// The gate of a council that isn't told that it sits alone, if there is one beside ours ([`Trial::door`]).
    fn second_door(&self) -> Option<Door> {
        self.trial.door.filter(|_| !self.options.shared).map(|rise| Door { rise, shared: true, clean: None, upper: None, fits: None, loudest: self.options.loudest })
    }

    /// The purse of our own door, if it has one of its own beside another door ([`Trial::clean`], [`Trial::upper`]).
    pub fn clean(&self) -> Option<Clean> {
        self.trial.clean.or(self.trial.upper.or(self.trial.fits).map(|_| Clean::ENDLESS)).filter(|_| !self.options.shared && self.trial.door.is_some())
    }

    /// Whether by the accounts one of the doors may be open at `s`. Without a clean purse the second asks for more than the first of every account.
    fn a_door_may_open(&self, s: &State, known: &Known<'_>) -> bool {
        self.may_open(self.own_door(), s, known) || self.clean().and(self.second_door()).is_some_and(|door| self.may_open(door, s, known))
    }

    /// Whether the council is open at `s` against everybody still in, by its own gate or by the second one. The hand in progress may have shut one and not the other.
    /// Which of them it is stands in [`Followed::doors`], for both only with a clean purse, where it matters who pays.
    fn open_by_a_door(&self, others: &Others<'_>, followed: &mut Followed, s: &State, known: &Known<'_>) -> bool {
        let mut open = |door| self.may_open(door, s, known) && self.open_to_all(door, others, followed, known, self.trial.sure);
        let own = open(self.own_door());
        let second = (!own || self.clean().is_some()) && self.second_door().is_some_and(open);
        followed.doors = [own, second];
        own || second
    }

    /// Everybody still in at `s` if the council is open there, and the seats of the guests if it is so only beside some ([`Trial::guests`]).
    fn opened<'a>(&'a self, fixed: &Fixed, s: &State, known: &Known<'_>, followed: &mut Followed) -> Option<(Others<'a>, Option<[bool; SEATS]>)> {
        if self.a_door_may_open(s, known) {
            let others = Others::at(s, self.asked_of_all(fixed, s, known)).feeling(followed.moods).louder(self.louder());
            if self.open_by_a_door(&others, followed, s, known) {
                return Some((others, None));
            }
        }
        let guests = self.guests_at(s, known)?;
        let are = self.trial.guests?.are;
        let others = Others::at(s, self.asked_of_all(fixed, s, known)).feeling(followed.moods).louder(self.louder());
        let others = self.beside(others, Some(guests));
        self.open_to(self.own_door(), &others, followed, known, self.trial.sure, |seat| are == Company::Unpaid || !guests[seat]).then_some((others, Some(guests)))
    }

    /// `others` with our file in the guests' seats, unless a trial takes them for weak models ([`Company`]). Every list of models needs it, also one that is made
    /// anew for [`Trial::pull`] and its like.
    fn beside<'a>(&self, others: Others<'a>, guests: Option<[bool; SEATS]>) -> Others<'a> {
        match (guests, self.trial.guests) {
            (Some(seats), Some(Guests { are: Company::File | Company::Unsure, .. })) => others.with_guests(seats, None),
            _ => others,
        }
    }

    /// Who is a guest at `s`, if by the notes the council may be open beside them: everybody still in who is no host, where at least one is.
    fn guests_at(&self, s: &State, known: &Known<'_>) -> Option<[bool; SEATS]> {
        let Guests { are, .. } = self.trial.guests.filter(|_| !self.library.is_empty())?;
        let (us, n) = (s.current_player().expect("our turn"), s.num_players());
        let hosts = self.hosts(n, us, known);
        let live = |p: usize| p < n && p != us && !s.is_folded(p);
        let guests: [bool; SEATS] = std::array::from_fn(|p| live(p) && !hosts[p]);
        let asked = match are {
            Company::File | Company::Models => true,
            Company::Unpaid => (0..n).all(|p| !guests[p] || !self.known_unlike_us(self.own_door(), known[p], self.trial.sure)),
            Company::Unsure => {
                let covered = self.covered(self.own_door(), self.options.pays?, n, us, known);
                (0..n).all(|p| !guests[p] || covered[p])
            }
        };
        (asked && guests.contains(&true) && (0..n).any(|p| live(p) && hosts[p])).then_some(guests)
    }

    /// The hosts of a hand ([`Trial::guests`]), by the notes as they were when it started: surely unlike us, and with an account that covers the hand, the
    /// guests' price and what must be left.
    fn hosts(&self, players: usize, us: usize, known: &Known<'_>) -> [bool; SEATS] {
        let (Some(guests), Some(pays)) = (self.trial.guests, self.options.pays) else { return [false; SEATS] };
        let (many, prices) = (self.sharing(self.own_door(), players, us, known), self.council_prices(pays, players, us, known));
        let covers = |p: usize| known[p].is_some_and(|x| self.left(x, many[p]) >= prices[p] + (guests.pays + guests.from) * self.times(many[p]));
        std::array::from_fn(|p| p < players && p != us && !is_empty(known, p) && covers(p) && self.known_unlike_us(self.own_door(), known[p], self.trial.sure))
    }

    /// Whose account pays the guests' price in a hand, and how much: the fullest host's, whenever a guest sits at the table, whether he stays in or not.
    pub fn guests_cost(&self, players: usize, us: usize, known: &Known<'_>) -> Option<(usize, f64)> {
        let guests = self.trial.guests?;
        let (hosts, open) = (self.hosts(players, us, known), self.open_against(players, us, known));
        if (0..players).all(|p| p == us || is_empty(known, p) || open[p].is_some()) {
            return None;
        }
        let many = self.sharing(self.own_door(), players, us, known);
        let left = |p: usize| known[p].map_or(0.0, |x| self.left(x, many[p]));
        // Counted clockwise from us, so that no chair's number decides between two accounts as full.
        let payer = (1..players).map(|k| (us + k) % players).filter(|&p| hosts[p]).reduce(|a, b| if left(b) > left(a) { b } else { a })?;
        Some((payer, guests.pays * self.times(many[payer])))
    }

    /// Reads the moves of `s` that `followed` hasn't read yet, for [`Council::answer`] with the same notes. `s` is [`turned`], and it is our turn.
    pub fn follow(&self, followed: &mut Followed, s: &State, known: &Known<'_>) {
        followed.moods = self.moods(known);
        followed.follow(s, s.current_player().expect("our turn"));
    }

    fn answer_each(
        &self,
        s: &State,
        asked: &[Asked],
        followed: &mut Followed,
        known: &Known<'_>,
        clock: &Clock,
    ) -> Vec<Vec<Action>> {
        let fixed = self.options.fixed.as_ref().expect("a fixed council");
        followed.judged = false;
        let (file, louder) = (&*self.file, self.louder());
        let Some((others, guests)) = self.opened(fixed, s, known, followed) else {
            return asked.iter().map(|x| x.homes.clone()).collect();
        };
        others.live().iter().filter(|&&seat| guests.is_none_or(|x| !x[seat])).for_each(|&seat| followed.open[seat] = true);
        let [told, other] = followed.doors;
        for &seat in others.live() {
            followed.found[0][seat] |= told && !other;
            followed.found[1][seat] |= other;
        }
        followed.beside |= guests.is_some();
        if !self.trial.moves {
            return asked.iter().map(|x| x.homes.clone()).collect();
        }
        followed.judged = true;
        let unstored = unstored(file, s, &asked.iter().map(|x| x.hand).collect::<Vec<_>>());
        if unstored.iter().all(|gap| *gap) {
            return asked.iter().map(|x| x.homes.clone()).collect();
        }
        let seed = mix(fixed.salt, spot(s));
        let Trial { agree, margin, deals, streets, boards, push, each, pool, within, between, keep, pull, allowed, by_file, raises, real_draws, ahead, .. } = self.trial;
        // By the street of this decision, whatever comes later in the hand.
        let deals = deals * streets.filter(|_| !s.board().is_empty()).map_or(1.0, |x| x[s.board().len() - 3]);
        let trusted = self.trial.trust.is_none_or(|line| others.live().iter().all(|&seat| explained(line, seat, known)));
        let (by_file, ahead) = (by_file.at(s) && trusted, ahead.filter(|_| trusted));
        let push = push.map(|x| x.margin(margin, &self.options.kinds, others.live().iter().filter_map(|&seat| known[seat])));
        let weighing = Weighing { agree, margin, push, each, hedge: self.options.hedge, keep, deals, boards, allowed, by_file, raises, real_draws, ahead };
        let braver = if guests.is_some() { self.trial.guests.and_then(|x| x.way) } else { self.bold_at(s, known).map(|x| x.way) };
        let weighing = braver.map_or(weighing, |x| x.weigh(weighing));
        let pooled;
        let (others, say) = if within != 1.0 || between.is_some() || pull.is_some() {
            pooled = self.beside(self.on_other_terms(fixed, s, known).feeling(followed.moods).louder(louder), guests);
            (&pooled, if pool { &[0][..] } else { &self.say[..] })
        } else if pool {
            pooled = Others::at(s, vec![self.pooled(fixed, s, known)]).feeling(followed.moods);
            (&pooled, &[0][..])
        } else {
            (&others, &self.say[..])
        };
        let mut answers = judge_by(s, others, say, asked, followed, file, &weighing, seed, clock);
        for ((answer, x), _) in answers.iter_mut().zip(asked).zip(unstored).filter(|x| x.1) {
            *answer = x.homes.clone();
        }
        if let (true, [x], [answer]) = (self.trial.diary > 0.0, asked, &answers[..]) {
            for (&home, &answer) in x.homes.iter().zip(answer).filter(|x| x.0 != x.1) {
                assert!(keep == 0.0 && !pool && between.is_none() && within == 1.0 && pull.is_none() && louder.is_none() && boards == 0, "a diary knows only the plain average");
                let mut asks = |seed, times| diary::reckon(s, others, say, x.hand, [answer, home], (by_file.then_some(file), real_draws), followed, seed, times).unwrap_or_default();
                let told = |kind: usize| others.live().iter().filter_map(|&p| known[p]).filter(|_| kind < self.library.len()).map(|notes| notes.told(kind)).sum();
                diary::write(diary::Entry {
                    moves: [answer, home],
                    then: asks(seed, deals),
                    anew: asks(mix(seed, 0xD1A2), self.trial.diary),
                    told: std::array::from_fn(told),
                });
            }
        }
        if let (true, [x], [answer]) = (self.trial.log, asked, &answers[..]) {
            // With fitted models (`pull`) too every kind has an equal say as long as `between` isn't asked for.
            assert!(!pool && between.is_none() && within == 1.0 && louder.is_none() && deals == 1.0 && boards == 0, "a log knows only the plain average");
            let many = self.sharing(self.own_door(), s.num_players(), s.current_player().expect("our turn"), known);
            let players = self.read(others, followed, known, &many);
            let way = self.bold_way(s, known);
            for (&home, &chosen) in x.homes.iter().zip(answer) {
                let mut moves = crate::rule::moves(s);
                moves.retain(|a| *a != home);
                moves.insert(0, home);
                let own = (by_file.then_some(file), real_draws);
                let said: Option<Vec<_>> = (0..self.library.len()).map(|kind| ledger::says(s, others, kind, x.hand, &moves, own, followed, seed)).collect();
                let (Some(said), Some(copies)) = (said, ledger::among_copies(s, others, x.hand, &moves, file, followed, seed)) else { continue };
                let mut probs = ActionProbs::new();
                file.chances(&lbr::PublicState::new(s), x.hand, &mut probs);
                let whole: f64 = probs.as_slice().iter().map(|x| x.1).sum();
                let line = |a: usize| ledger::Line {
                    action: moves[a],
                    kinds: said.iter().map(|kind| kind[a]).collect(),
                    copies: copies[a],
                    file: probs.as_slice().iter().filter(|x| x.0 == moves[a]).map(|x| x.1).sum::<f64>() / whole,
                };
                let paid = players.iter().map(|x| x.paid).fold(f64::MAX, f64::min);
                let lines = (1..moves.len()).map(line).collect();
                ledger::write(ledger::Page { at: s.history().len(), home, chosen, bold: way, paid, lines, players: players.clone() });
            }
        }
        answers
    }

    /// Whether the hand counts and the gate is open against everybody still in, by the notes and by what they did in the hand.
    fn open_to_all(&self, door: Door, others: &Others<'_>, followed: &mut Followed, known: &Known<'_>, gate: f64) -> bool {
        self.open_to(door, others, followed, known, gate, |_| true)
    }

    /// The same, where only the seats that `asks` names must be surely unlike us.
    fn open_to(&self, door: Door, others: &Others<'_>, followed: &mut Followed, known: &Known<'_>, gate: f64, asks: impl Fn(usize) -> bool) -> bool {
        let file = &*self.file;
        others.live().iter().all(|&seat| self.hand_counts(|| followed.gap(file, seat)))
            && (!self.options.gate
                || others.live().iter().enumerate().filter(|x| asks(*x.1)).all(|(k, &seat)| {
                    if self.trial.start {
                        return self.known_unlike_us(door, known[seat], gate);
                    }
                    let (chances, by_file) = others.chances(k, followed, file);
                    let by_us = self.by_us(k, by_file, others, followed, known);
                    self.unlike_us(door, known[seat], chances.into_iter(), by_us, gate)
                }))
    }

    /// How likely one of us, or a strong stranger whose file we have, was to act as `live()[k]` did in this hand, beside all the notes say; `by_file` our own file's chance.
    fn by_us(&self, k: usize, by_file: f64, others: &Others<'_>, followed: &mut Followed, known: &Known<'_>) -> f64 {
        if self.second.is_none() && self.strangers.is_empty() {
            return by_file;
        }
        let second = self.second.as_ref().map_or(by_file, |x| others.chance_of_second(k, followed, &*x.file));
        let now = [by_file.max(1e-9), second.max(1e-9)];
        let strange: Vec<f64> = self.strangers.iter().enumerate().map(|(which, file)| others.chance_of_stranger(k, followed, which, &**file).max(1e-9)).collect();
        let best = strange.iter().copied().fold(now[0].max(now[1]), f64::max);
        known[others.live()[k]].map_or(best, |notes| notes.as_us(now, &strange))
    }

    /// Whether the second file plays this hand for whoever is to act at `s`, which is [`turned`]. That is decided at their first decision of the hand, so
    /// the answer is the same at every later one.
    pub fn takes_second(&self, s: &State, known: &Known<'_>) -> bool {
        let Some(second) = &self.second else { return false };
        let s = &first_decision(s);
        if !self.everybody_covers(self.own_door(), second.pays, s, known) {
            return false;
        }
        let mut followed = Followed::default();
        self.follow(&mut followed, s, known);
        let asked = self.asked_of_all(self.options.fixed.as_ref().expect("a fixed council"), s, known);
        self.open_to_all(self.own_door(), &Others::at(s, asked).feeling(followed.moods), &mut followed, known, second.gate)
    }

    /// **The one place that says "this hand doesn't count".** False if at one of a player's moves in the hand too much
    /// of what the player could hold met a gap in the file ([`Options::quiet`]); `gap` is that player's
    /// [`Reading::gap`] or [`Followed::gap`]. The council is then quiet for the rest of the hand, before any gate is
    /// asked. ([`crate::account`] sees the player's cards, and asks for exactly those.)
    pub fn hand_counts(&self, gap: impl FnOnce() -> f64) -> bool {
        !(self.file.has_gaps() && self.options.quiet.is_some_and(|quiet| gap() > quiet))
    }

    /// What `notes` say of whoever sits in `seat` at `view`'s table. `None`: a player they know nothing of. An empty chair is no such player
    /// ([`Notes::on_nobody`]).
    fn known_of<'a>(&'a self, notes: &'a HashMap<u32, Notes>, view: &View<'_>, seat: usize) -> Option<&'a Notes> {
        if view.is_empty_chair(seat) { Some(&self.nobody) } else { view.player_id(seat).and_then(|id| notes.get(&id)) }
    }

    /// The same for the whole table, by seat.
    fn known_by<'a>(&'a self, notes: &'a HashMap<u32, Notes>, view: &View<'_>) -> Known<'a> {
        std::array::from_fn(|seat| if seat < view.num_players() { self.known_of(notes, view, seat) } else { None })
    }

    /// The same by chair from the button.
    fn known_at<'a>(&'a self, notes: &'a HashMap<u32, Notes>, view: &View<'_>) -> Known<'a> {
        let (n, button) = (view.num_players(), view.button());
        std::array::from_fn(|k| if k < n { self.known_of(notes, view, (k + button) % n) } else { None })
    }

    /// The notes on a player we know nothing of.
    fn nothing_known(&self) -> Notes {
        let mut notes = Notes::new(&self.library);
        notes.also = self.second.as_ref().map(|_| [0.0; 2]);
        notes.strange = vec![0.0; self.strangers.len()];
        if self.keeps_accounts() { notes.with_credit(self.options.credit) } else { notes }
    }

    /// The same for the notes at the table: whoever sits there in the `first` hand of our session has the credit of the clean purse, whoever comes later hasn't.
    fn newcomer(&self, first: bool) -> Notes {
        Notes { clean: self.clean().filter(|_| first).map_or(0.0, |x| x.credit), ..self.nothing_known() }
    }

    fn keeps_accounts(&self) -> bool {
        self.options.pays.is_some() || self.second.is_some()
    }

    /// Whether the notes say how many hands were seen: in a trial.
    pub fn counts_hands(&self) -> bool {
        self.trial != Trial::default()
    }

    /// Whether it needs to know what a player has been through at the table ([`Notes::past`]).
    fn asks_people(&self) -> bool {
        self.options.kinds.contains(&Kind::People)
    }

    /// Whether it writes down every candidate ([`Trial::log`]).
    pub fn logs(&self) -> bool {
        self.trial.log
    }

    /// Whether the notes say how surprised each kind was by a player ([`crate::surprise`]).
    fn asks_surprise(&self) -> bool {
        self.trial.log || self.trial.fits.is_some() || self.trial.trust.is_some()
    }

    /// Whether the notes count how often a player gives up to a bet.
    fn asks_gives_up(&self) -> bool {
        self.trial.push.is_some_and(|x| x.against == Against::Stays)
    }

    /// What is known of everybody still in, for a judge or a log: by seat of [`Others::live`].
    fn read(&self, others: &Others<'_>, followed: &mut Followed, known: &Known<'_>, many: &[usize; SEATS]) -> Vec<Read> {
        let of = |(k, &seat): (usize, &usize)| {
            let (chances, by_file) = others.chances(k, followed, &*self.file);
            let by_us = self.by_us(k, by_file, others, followed, known).max(1e-9);
            let now = chances.iter().map(|x| (x / by_us).ln());
            let nobody = self.nothing_known();
            let notes = known[seat].unwrap_or(&nobody);
            Read {
                hands: notes.hands,
                sure: notes.unlike_us(now),
                paid: notes.left(self.times(many[seat])),
                told: (0..self.library.len()).map(|kind| (notes.told(kind) - notes.file) / std::f64::consts::LN_2).collect(),
                surprises: notes.surprises.as_ref().map_or(vec![Default::default(); self.library.len()], |x| x.0.clone()),
            }
        };
        others.live().iter().enumerate().map(of).collect()
    }

    /// Which models it fits to each player, and how, if a trial asks for it.
    fn way(&self) -> Option<Way> {
        let (pull, fixed) = (self.trial.pull?, self.options.fixed.as_ref()?);
        Some(Way { pull, fitted: self.trial.fitted, asked: fixed.asked, set: fixed.set })
    }

    /// The notes of a line ([`Notes::line`]) as this council has them at the table after `hands` hands of a session. A council that fits models to
    /// the players takes only notes of one that fits the same ones in the same way. One that doesn't leaves those models out, wherever the notes
    /// come from. The same goes for what a player has been through, which only a council that asks single people needs.
    pub fn recall(&self, line: &str, hands: u32) -> Result<Notes, String> {
        let mut notes = Notes::of_line(line, &self.library)?;
        notes.hands = if self.counts_hands() { hands } else { 0 };
        match (self.asks_people(), notes.past == Past::default()) {
            (false, _) => notes.past = Past::default(),
            (true, true) if hands > 0 => return Err("notes without what the player has been through, and the council asks single people (kinds=P)".into()),
            _ => {}
        }
        match (&self.second, notes.also) {
            (None, _) => notes.also = None,
            (Some(_), None) if hands > 0 => return Err("notes without what a second file says, and the council has one (second=)".into()),
            (Some(_), also) => notes.also = also.or(Some([0.0; 2])),
        }
        match self.strangers.len() {
            n if n == notes.strange.len() => {}
            0 => notes.strange = vec![],
            _ if hands > 0 => return Err("notes without what each stranger's file says, and the council has some (stranger=)".into()),
            n => notes.strange = vec![0.0; n],
        }
        match (self.asks_surprise(), &notes.surprises) {
            (false, _) => notes.surprises = None,
            (true, None) if hands > 0 => return Err("notes without how surprised each kind was, and the council asks for it (log=on, fits= or trust=)".into()),
            _ => {}
        }
        match (self.asks_gives_up(), notes.gives_up) {
            (false, _) => notes.gives_up = None,
            (true, None) if hands > 0 => return Err("notes without how often the player gives up, and the council asks for it (push=X:stays)".into()),
            _ => {}
        }
        if self.trial.shout.is_some() && hands > 0 && notes.sure == 0.0 && notes.file != 0.0 {
            return Err("notes without the sum in which no hand may say much, and the council asks for it (shout=)".into());
        }
        let (ours, theirs) = (self.way(), notes.tailor.as_ref().and_then(|x| x.way));
        match (ours, theirs) {
            (None, _) => notes.tailor = None,
            (Some(ours), Some(theirs)) if ours == theirs => {}
            (Some(ours), Some(theirs)) => return Err(format!("notes with models fitted by {theirs:?}, the council's way is {ours:?}")),
            (Some(_), None) => return Err("notes without fitted models, and the council plays with some (pull=)".into()),
        }
        Ok(notes)
    }

    /// Whether the notes alone say that a player is surely unlike us, as sure as `gate`. An empty chair is: no council sits there.
    fn known_unlike_us(&self, door: Door, notes: Option<&Notes>, gate: f64) -> bool {
        notes.is_some_and(|x| x.nobody) || self.unlike_us(door, notes, self.library.iter().map(|_| 1.0), 1.0, gate)
    }

    /// How sure the notes alone are that a player is unlike us, for measuring: the logarithm of the odds that the gate weighs ([`GATE`] is 2.94 of it).
    pub fn sureness(&self, notes: Option<&Notes>) -> f64 {
        self.sure_by(self.options.loudest, notes)
    }

    /// The same as our own door counts it, where no single hand may say much ([`Trial::shout`]).
    pub fn sure_at_our_door(&self, notes: Option<&Notes>) -> f64 {
        self.sure_by(self.own_door().loudest, notes)
    }

    fn sure_by(&self, loudest: Option<f64>, notes: Option<&Notes>) -> f64 {
        let even = self.library.iter().map(|_| 0.0);
        match (loudest, notes) {
            (Some(loudest), Some(notes)) => notes.capped(even, loudest),
            (_, None) => 0.0,
            (None, Some(notes)) => ((0..self.library.len()).map(|kind| notes.odds(kind)).sum::<f64>() / self.library.len() as f64).ln(),
        }
    }

    /// The price of a hand against each seat's player, where `pays` is asked for: once for us, and with
    /// [`Options::shared`] once more for everybody else whom the notes don't call surely unlike us.
    fn prices(&self, pays: f64, players: usize, us: usize, known: &Known<'_>) -> [f64; SEATS] {
        self.sharing(self.own_door(), players, us, known).map(|many| pays * self.times(many))
    }

    /// How many councils may share what each seat's player gives: us, and everybody else whom the notes don't call surely unlike us.
    fn sharing(&self, door: Door, players: usize, us: usize, known: &Known<'_>) -> [usize; SEATS] {
        let others = (0..players).filter(|&p| p != us);
        let like: Vec<usize> = others.filter(|&p| door.shared && !self.known_unlike_us(door, known[p], self.trial.sure)).collect();
        std::array::from_fn(|p| 1 + like.iter().filter(|&&q| q != p).count())
    }

    /// The same for whoever measures: how many councils ours counts, itself among them, by the price it asks of the player in `seat`.
    pub fn counts(&self, players: usize, us: usize, seat: usize, known: &Known<'_>) -> usize {
        self.sharing(self.own_door(), players, us, known)[seat]
    }

    /// How much more the gate asks for with every hand that there are notes on ([`Trial::rise`]).
    pub fn rise(&self) -> f64 {
        self.trial.rise
    }

    /// How many times the price a hand costs if so many councils may share what a player gives ([`Trial::copies`]).
    pub fn times(&self, many: usize) -> f64 {
        if self.trial.copies == 1.0 { many as f64 } else { (many as f64).powf(self.trial.copies) }
    }

    /// The part of the credit that a council keeps back if so many councils may be there ([`Trial::lent`]).
    fn kept_back(&self, many: usize) -> f64 {
        if self.trial.lent == 0.0 { 0.0 } else { self.options.credit * (1.0 - (many as f64).powf(-self.trial.lent)) }
    }

    /// What is left on a player's account, as far as we know now, if so many councils may share what the player gives.
    pub fn left(&self, notes: &Notes, many: usize) -> f64 {
        notes.left(self.times(many)) - self.kept_back(many)
    }

    /// The same for a hand of one door: what pays for it is the account, or the clean purse ([`Trial::clean`]). Nothing does over an upper line ([`Trial::upper`], [`Trial::fits`]).
    fn left_for(&self, door: Door, notes: &Notes, many: usize) -> f64 {
        let far = |x: Upper| notes.least_surprise().is_some_and(|bits| bits > x.at(notes.hands));
        if door.upper.is_some_and(|x| self.sureness(Some(notes)) > x.at(notes.hands)) || door.fits.is_some_and(far) {
            return f64::NEG_INFINITY;
        }
        if door.clean.is_some() { notes.clean } else { self.left(notes, many) }
    }

    /// And what it costs there, where the usual price is `pays`.
    fn price_for(&self, door: Door, pays: f64, many: usize) -> f64 {
        door.clean.unwrap_or(pays * self.times(many))
    }

    /// How the notes of us stand towards the player at `seat` when a hand starts, for somebody who knows all we do: how far above the gate's line they are (the logarithm of
    /// the odds), what is left on the account, what a hand costs, and what was charged so far. With a second door it is that one's line, account and price where only it is open.
    pub fn stands(&self, players: usize, us: usize, known: &Known<'_>, seat: usize) -> [f64; 4] {
        let by = |door: Door| {
            let many = self.sharing(door, players, us, known)[seat];
            let (left, used, hands) = known[seat].map_or((0.0, 0.0, 0), |x| (self.left_for(door, x, many), x.used, x.hands));
            let line = (self.trial.sure / (1.0 - self.trial.sure)).ln() + door.rise * hands as f64;
            [self.sure_by(door.loudest, known[seat]) - line, left, self.price_for(door, self.options.pays.unwrap_or(0.0), many), used]
        };
        let open = |x: &[f64; 4]| x[0] >= 0.0 && x[1] >= x[2];
        let own = by(self.own_door());
        if open(&own) { own } else { self.second_door().map(by).filter(open).unwrap_or(own) }
    }

    /// How far above the gate's line the player at `seat` stands at our turn, the moves of the hand being played among them, and whether the council is
    /// open. `None`: folded, or our notes can't say.
    pub fn stands_now(&self, s: &State, known: &Known<'_>, seat: usize) -> Option<(f64, bool)> {
        let fixed = self.options.fixed.as_ref().filter(|_| !self.library.is_empty())?;
        let mut followed = Followed::default();
        self.follow(&mut followed, s, known);
        let others = Others::at(s, self.asked_of_all(fixed, s, known)).feeling(followed.moods).louder(self.louder());
        let k = others.live().iter().position(|&x| x == seat)?;
        let (chances, by_file) = others.chances(k, &mut followed, &*self.file);
        let (kinds, by_file) = (chances.len() as f64, by_file.max(1e-9));
        let sure = match self.own_door().loudest {
            Some(loudest) => {
                let now = chances.iter().map(|chance| (chance / by_file).ln());
                known[seat].map_or_else(|| Notes::new(&self.library).capped(now.clone(), loudest), |x| x.capped(now.clone(), loudest))
            }
            None => chances.iter().enumerate().map(|(kind, chance)| known[seat].map_or(1.0, |x| x.odds(kind)) * chance / by_file / kinds).sum::<f64>().max(1e-300).ln(),
        };
        let hands = known[seat].map_or(0, |x| x.hands);
        let open = self.open_by_a_door(&others, &mut followed, s, known);
        Some((sure - (self.trial.sure / (1.0 - self.trial.sure)).ln() - self.trial.rise * hands as f64, open))
    }

    /// For somebody who knows all we do: how far the player at `seat` would be from the weak kind that fits best ([`Notes::least_surprise`]), if the hand were over at `s` and nothing turned
    /// up. `notes`: ours before the hand, of a council that keeps count (`fits=`, `log=on`). `s` as the table has it, not [`turned`].
    pub fn bits_now(&self, s: &State, notes: Option<&Notes>, us: usize, seat: usize) -> f64 {
        let mut notes = notes.cloned().unwrap_or_else(|| self.nothing_known());
        let mut reading = Reading::default();
        reading.feel(seat, &notes.past.moods());
        reading.follow(s, us, &*self.file);
        let count = self.options.fixed.as_ref().map_or(ASKED, |x| x.asked);
        let asked: Vec<_> = (0..self.library.len()).map(|kind| self.asked_by(kind, Some(&notes), count)).collect();
        notes.surprise(&self.library, &asked, &reading, s, us, seat, false);
        notes.least_surprise().expect("just counted")
    }

    /// Whose account covers a hand, by the notes as they were when it started. The one place that knows what an account is.
    fn covered(&self, door: Door, pays: f64, players: usize, us: usize, known: &Known<'_>) -> [bool; SEATS] {
        let many = self.sharing(door, players, us, known);
        let left = |p: usize| known[p].map(|notes| self.left_for(door, notes, many[p]));
        let mut covered: [bool; SEATS] = std::array::from_fn(|p| p != us && !is_empty(known, p) && left(p).is_some_and(|x| x >= self.price_for(door, pays, many[p])));
        let others = || (1..players).map(|k| (us + k) % players).filter(|&p| !is_empty(known, p));
        let Some(own) = self.trial.own.filter(|_| others().all(|p| self.known_unlike_us(door, known[p], self.trial.sure))) else { return covered };
        // We are the only council here. What the table gave and we haven't used pays for those whose own account is empty: the fullest first, and
        // of two as full the next one clockwise from us.
        let mut table = others().filter_map(left).sum::<f64>() - pays * others().filter(|&p| covered[p]).count() as f64;
        let mut short: Vec<usize> = others().filter(|&p| !covered[p]).collect();
        short.sort_by(|&p, &q| left(q).partial_cmp(&left(p)).expect("numbers"));
        for p in short {
            let theirs = known[p].is_some_and(|notes| notes.paid >= own * (notes.used + pays));
            if theirs && table >= pays {
                covered[p] = true;
                table -= pays;
            }
        }
        covered
    }

    /// The dearest of the braver ways ([`Trial::bold`]) that a player's account covers, with `many` councils sharing it: by its place in the list.
    fn boldest(&self, notes: Option<&Notes>, many: usize) -> Option<usize> {
        let times = self.times(many);
        let left = self.left(notes?, many);
        self.trial.bold.iter().rposition(|x| x.is_some_and(|x| left >= (x.pays + x.from) * times))
    }

    /// The braver way in which a hand is played at `s`: the dearest that the accounts of all who are still in beside us cover.
    fn bold_at(&self, s: &State, known: &Known<'_>) -> Option<Bold> {
        self.bold_way(s, known).and_then(|way| self.trial.bold[way])
    }

    /// The same by its place in the list.
    fn bold_way(&self, s: &State, known: &Known<'_>) -> Option<usize> {
        self.trial.bold[0]?;
        let us = s.current_player().expect("our turn");
        let many = self.sharing(self.own_door(), s.num_players(), us, known);
        let live = (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p));
        live.map(|p| self.boldest(known[p], many[p])).min().flatten()
    }

    /// What a hand costs each seat's account if the council is open against its player: [`Options::pays`], or the price of the dearest braver way that the
    /// account covers.
    fn council_prices(&self, pays: f64, players: usize, us: usize, known: &Known<'_>) -> [f64; SEATS] {
        let many = self.sharing(self.own_door(), players, us, known);
        std::array::from_fn(|p| {
            let way = self.boldest(known[p], many[p]).and_then(|way| self.trial.bold[way]);
            way.map_or(pays, |x| x.pays) * self.times(many[p])
        })
    }

    /// Whether everybody still in beside us has an account that covers a hand at `pays`.
    fn everybody_covers(&self, door: Door, pays: f64, s: &State, known: &Known<'_>) -> bool {
        let us = s.current_player().expect("our turn");
        let covered = self.covered(door, pays, s.num_players(), us, known);
        let mut live = (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p));
        live.all(|p| covered[p])
    }

    /// The price of a hand against each seat's player if the council is open against them before the hand
    /// starts, by the gate and by the account; `None` if it is shut. Without `pays` nothing is asked for.
    pub fn open_against(&self, players: usize, us: usize, known: &Known<'_>) -> [Option<f64>; SEATS] {
        let pays = self.options.pays.unwrap_or(0.0);
        let (open, prices) = (self.open_at(self.own_door(), pays, self.trial.sure, players, us, known), self.council_prices(pays, players, us, known));
        let second = self.second_door().map(|door| self.open_at(door, pays, self.trial.sure, players, us, known));
        if let Some(clean) = self.clean() {
            // Where both are open the usual account pays, as it would without the told door.
            let (other, many) = (second.expect("a clean purse goes with a second door"), self.sharing(self.second_door().expect("it"), players, us, known));
            return std::array::from_fn(|p| if other[p] { Some(pays * self.times(many[p])) } else { open[p].then_some(clean.price) });
        }
        std::array::from_fn(|p| (open[p] || second.is_some_and(|x| x[p])).then_some(prices[p]))
    }

    /// With a clean purse, by door (the told one, the other): against whom it is open when a hand starts, by the notes `known` before it, and how many councils the other
    /// one counts. The told one only where the other isn't.
    fn started(&self, players: usize, us: usize, known: &Known<'_>) -> Option<([[bool; SEATS]; 2], [usize; SEATS])> {
        let (_, pays, other) = (self.clean()?, self.options.pays?, self.second_door()?);
        let [told, theirs] = [self.own_door(), other].map(|door| self.open_at(door, pays, self.trial.sure, players, us, known));
        Some(([std::array::from_fn(|p| told[p] && !theirs[p]), theirs], self.sharing(other, players, us, known)))
    }

    /// The same for the second file: its price against each seat's player whom it may play against by the notes and the account; `None` everywhere if there is none.
    pub fn second_against(&self, players: usize, us: usize, known: &Known<'_>) -> [Option<f64>; SEATS] {
        self.second.as_ref().map_or([None; SEATS], |x| {
            let (open, prices) = (self.open_at(self.own_door(), x.pays, x.gate, players, us, known), self.prices(x.pays, players, us, known));
            std::array::from_fn(|p| open[p].then_some(prices[p]))
        })
    }

    /// Whom it may play against by the notes and the account when a hand starts, by one door.
    fn open_at(&self, door: Door, pays: f64, gate: f64, players: usize, us: usize, known: &Known<'_>) -> [bool; SEATS] {
        let covered = self.covered(door, pays, players, us, known);
        std::array::from_fn(|p| covered[p] && (!self.options.gate || self.known_unlike_us(door, known[p], gate)))
    }

    /// What a hand costs each seat's account, and how many accounts pay the council's price and how many the second file's. A hand is charged if it
    /// started open and covered, by the notes `known` before it, or if the council was `found` open at one of our decisions, or the second file `met` the player.
    /// The council's price goes first. `None`: there are no accounts.
    fn costs(&self, players: usize, us: usize, known: &Known<'_>, found: impl Fn(usize) -> bool, met: impl Fn(usize) -> bool) -> Option<([f64; SEATS], [u8; 2])> {
        if !self.keeps_accounts() {
            return None;
        }
        let whole = self.options.pays.map(|pays| (self.council_prices(pays, players, us, known), self.open_against(players, us, known)));
        let small = self.second.as_ref().map(|x| (self.prices(x.pays, players, us, known), self.second_against(players, us, known)));
        let (mut costs, mut charged) = ([0.0; SEATS], [0; 2]);
        for seat in (0..players).filter(|&p| p != us) {
            let whole = whole.as_ref().filter(|x| x.1[seat].is_some() || found(seat)).map(|x| (0, x.0[seat]));
            let small = small.as_ref().filter(|x| x.1[seat].is_some() || met(seat)).map(|x| (1, x.0[seat]));
            if let Some((which, price)) = whole.or(small) {
                costs[seat] = price;
                charged[which] += 1;
            }
        }
        if let Some((payer, price)) = self.guests_cost(players, us, known) {
            costs[payer] += price;
        }
        Some((costs, charged))
    }

    /// Whether a player is surely unlike us, as sure as `gate`: `chances` are those of each kind to act as it did in this
    /// hand, `by_file` our own file's, or with a second file that of one of us ([`Notes::as_us`]).
    fn unlike_us(&self, door: Door, notes: Option<&Notes>, chances: impl Iterator<Item = f64>, by_file: f64, gate: f64) -> bool {
        let kinds = self.library.len() as f64;
        let by_file = by_file.max(1e-9);
        let higher = notes.map_or(0.0, |notes| door.rise * notes.hands as f64);
        if let Some(loudest) = door.loudest {
            let now = chances.map(|chance| (chance / by_file).ln());
            let sure = match notes {
                Some(notes) => notes.capped(now, loudest),
                None => Notes::new(&self.library).capped(now, loudest),
            };
            return sure >= (gate / (1.0 - gate)).ln() + higher;
        }
        let odds = chances.enumerate().map(|(kind, chance)| notes.map_or(1.0, |n| n.odds(kind)) * chance / by_file / kinds);
        let odds = odds.sum::<f64>();
        if higher > 0.0 {
            return odds.ln() >= (gate / (1.0 - gate)).ln() + higher;
        }
        odds.is_infinite() || odds / (1.0 + odds) >= gate
    }

    /// Our move at `s`, where the file would make `home`. `reading` has followed the hand; `seed`
    /// is the hand's.
    pub fn choose(&self, s: &State, home: Action, reading: &Reading, known: &Known<'_>, seed: u64) -> Action {
        let us = s.current_player().expect("our turn");
        let still_in = |seat: &usize| *seat != us && !s.is_folded(*seat);
        if unstored(&*self.file, s, &[s.hole_cards(us)])[0]
            || !(0..s.num_players()).filter(still_in).all(|seat| self.hand_counts(|| reading.gap(seat)))
        {
            return home;
        }
        let (table, chances) = reading.table(s, &self.asked(known, us, seed));
        if self.options.gate {
            let dead = crate::cards::mask(&s.hole_cards(us)) | crate::cards::mask(s.board());
            let unlike_us = table.live.iter().enumerate().all(|(k, &seat)| {
                self.unlike_us(self.own_door(), known[seat], chances.iter().map(|chance| chance[k]), reading.chance_of_file(seat, dead), self.trial.sure)
            });
            if !unlike_us {
                return home;
            }
        }
        let seed = mix(seed ^ 0x7777, turn(s, us));
        choose(s, home, &table, &*self.file, self.options.hedge, seed)
    }
}

/// Hears what a council of a session knows after each hand: `(session, hands, its player's number,
/// its notes by the others' numbers)`.
pub type Listener = Arc<dyn Fn(u64, u32, u32, &HashMap<u32, Notes>) + Send + Sync>;

/// The council in one seat.
struct Seated {
    council: Arc<Council>,
    listener: Option<Listener>,
    session: (u64, u32),
    /// By [`View::player_id`]; empty in a match, where nobody is known.
    notes: HashMap<u32, Notes>,
    /// Those who came after the first hand and haven't got their credit yet ([`Trial::later`]).
    waits: HashSet<u32>,
    reading: Reading,
    /// The same hand if everybody played our second file. Empty without one.
    by_second: Reading,
    /// The same if everybody played the file of a strong stranger, by file.
    by_strangers: Vec<Reading>,
    followed: Followed,
    probs: ActionProbs,
    /// Whether the second file plays the hand, once we have had a decision, and against whom, counted from the button.
    second: Option<bool>,
    met: [bool; SEATS],
}

impl Seated {
    fn follow(&mut self, view: &View<'_>) -> State {
        let s = visible_state(view);
        self.reading.follow(&s, view.seat(), self.council.file());
        if let Some(second) = &self.council.second {
            self.by_second.follow(&s, view.seat(), &*second.file);
        }
        self.by_strangers.resize_with(self.council.strangers.len(), Reading::default);
        self.by_strangers.iter_mut().zip(&self.council.strangers).for_each(|(by, file)| by.follow(&s, view.seat(), &**file));
        s
    }

    fn new(council: Arc<Council>, listener: Option<Listener>) -> Seated {
        Seated {
            council,
            listener,
            session: (0, 0),
            notes: HashMap::new(),
            waits: HashSet::new(),
            reading: Reading::default(),
            by_second: Reading::default(),
            by_strangers: vec![],
            followed: Followed::default(),
            probs: ActionProbs::new(),
            second: None,
            met: [false; SEATS],
        }
    }

    /// Which file plays this hand: decided at our first move of it.
    fn takes_second(&mut self, view: &View<'_>, s: &State) -> bool {
        if self.council.second.is_none() {
            return false;
        }
        if let Some(second) = self.second {
            return second;
        }
        let s = turned(s);
        let second = self.council.takes_second(&s, &self.council.known_at(&self.notes, view));
        self.met = std::array::from_fn(|k| second && k < s.num_players() && Some(k) != s.current_player() && !s.is_folded(k));
        self.second = Some(second);
        second
    }

    /// The home move at `view`, from the file that plays this hand; its chances stay in `probs`.
    fn home(&mut self, view: &View<'_>, s: &State) -> Action {
        let second = self.takes_second(view, s);
        self.council.home_of(second, view, s, &mut self.probs)
    }

    /// Our move at `view` for each move the file may make there. `s` is what the view shows.
    fn answers(&mut self, view: &View<'_>, s: &State, homes: Vec<Action>) -> Vec<Action> {
        if self.council.library.is_empty() {
            return homes;
        }
        if self.council.options.fixed.is_some() {
            let known = self.council.known_at(&self.notes, view);
            let clock = Clock::starting(self.council.options.fixed.as_ref().and_then(|x| x.limit));
            let s = turned(s);
            self.council.follow(&mut self.followed, &s, &known);
            let asked = [Asked { hand: view.hole(), homes }];
            let answers = self.council.answer(&s, &asked, &mut self.followed, &known, &clock).swap_remove(0);
            self.council.struck.fetch_add(clock.struck() as u64, Ordering::Relaxed);
            return answers;
        }
        let known = self.council.known_by(&self.notes, view);
        self.reading.follow(s, view.seat(), self.council.file());
        homes.into_iter().map(|home| self.council.choose(s, home, &self.reading, &known, view.seed())).collect()
    }
}

impl Player for Seated {
    fn begin_session(&mut self, session: u64) {
        self.notes.clear();
        self.waits.clear();
        self.session = (session, 0);
    }

    fn begin_hand(&mut self, _view: &View<'_>) {
        self.reading = Reading::default();
        self.by_second = Reading::default();
        self.by_strangers.clear();
        self.followed = Followed::default();
        (self.second, self.met) = (None, [false; SEATS]);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let s = visible_state(view);
        let home = self.home(view, &s);
        self.answers(view, &s, vec![home])[0]
    }

    fn end_hand(&mut self, view: &View<'_>) {
        if !self.council.remembers() {
            return;
        }
        let s = self.follow(view);
        // What the hand costs each account: its price if the council was open, by the notes as they were when it started or at one of our
        // decisions, whether we did something with it or not. Else the second file's, by the same rule.
        let n = view.num_players();
        let (costs, many, sure, started) = {
            let known = self.council.known_by(&self.notes, view);
            let sure = known.map(|x| self.council.sureness(x) as f32);
            let chair = |seat: usize| (seat + n - s.button()) % n;
            let costs = self.council.costs(n, view.seat(), &known, |seat| self.followed.open[chair(seat)], |seat| self.met[chair(seat)]);
            (costs, self.council.sharing(self.council.own_door(), n, view.seat(), &known), sure, self.council.started(n, view.seat(), &known))
        };
        let found = self.followed.found.map(|by| std::array::from_fn::<bool, SEATS, _>(|seat| seat < n && by[(seat + n - s.button()) % n]));
        let (mut booked, mut purses, first) = (0.0, [Purses::default(); SEATS], self.session.1 == 0);
        for seat in (0..view.num_players()).filter(|&p| p != view.seat()) {
            if let Some(id) = view.player_id(seat) {
                let library = self.council.library();
                if !first && !self.notes.contains_key(&id) {
                    self.waits.insert(id);
                }
                let notes = self.notes.entry(id).or_insert_with(|| self.council.newcomer(first));
                let moods = notes.past.moods();
                let up = view.shown(seat).is_some();
                self.reading.feel(seat, &moods);
                if self.council.asks_surprise() {
                    let count = self.council.options.fixed.as_ref().map_or(ASKED, |x| x.asked);
                    let asked: Vec<_> = (0..library.len()).map(|kind| self.council.asked_by(kind, Some(notes), count)).collect();
                    notes.surprise(library, &asked, &self.reading, &s, view.seat(), seat, up);
                }
                if self.council.asks_gives_up() {
                    notes.stood(&self.reading, seat);
                }
                match self.council.own_door().loudest {
                    Some(loudest) => notes.add_capped(library, &self.reading, &s, view.seat(), seat, up, loudest),
                    None => notes.add(library, &self.reading, &s, view.seat(), seat, up),
                }
                notes.add_second([&self.reading, &self.by_second], &s, view.seat(), seat, up);
                notes.add_strangers(&self.by_strangers, &s, view.seat(), seat, up);
                if self.council.asks_people() {
                    notes.lived(&s, seat);
                }
                notes.hands += self.council.counts_hands() as u32;
                if let Some(way) = self.council.way() {
                    notes.fit(library, &self.council.fitted, &way, &s, view.seat(), seat, up, &moods);
                }
                if let Some((costs, _)) = costs {
                    let salt = self.council.options.fixed.as_ref().map_or(0, |x| x.salt);
                    let Trial { now, own, debts, .. } = self.council.trial;
                    booked += if let (Some(clean), Some((started, many))) = (self.council.clean(), started) {
                        let gave = if up { paid_apart(&s, seat, view.seat(), self.council.file(), salt) } else { [0.0; 2] };
                        purses[seat] = Purses { started: started.map(|x| x[seat]), found: found.map(|x| x[seat]), gave };
                        let [told, theirs] = [0, 1].map(|door: usize| started[door][seat] || found[door][seat]);
                        // The other door's account is what it would be if there were no told door.
                        let (whole, pays) = (self.council.times(many[seat]), self.council.options.pays.expect("an account"));
                        notes.settle_lent(if theirs { pays * whole / whole } else { 0.0 }, gave[0], whole, self.council.kept_back(many[seat]), debts);
                        let struck = found[0][seat] || found[1][seat];
                        notes.settle_clean(if told { clean.price } else { 0.0 }, if struck { 0.0 } else { gave[0] - gave[1] }, clean.debts);
                        gave[0]
                    } else {
                        let gave = if up { paid(&s, seat, self.council.file(), salt) } else { 0.0 };
                        if now {
                            // The price once, whichever file it was for: what it counts is settled at every look.
                            let whole = self.council.times(many[seat]);
                            let times = own.filter(|_| many[seat] == 1).unwrap_or(whole);
                            notes.settle_lent(costs[seat] / whole, gave, times, self.council.kept_back(many[seat]), debts);
                        } else if debts { notes.settle_with_debts(costs[seat], gave) } else { notes.settle(costs[seat], gave) }
                        gave
                    };
                }
                if self.council.trial.later.is_some_and(|n| notes.hands >= n) && self.waits.remove(&id) {
                    notes.clean += self.council.newcomer(true).clean;
                }
            }
        }
        if let Some(me) = view.player_id(view.seat()) {
            let charged = costs.map_or([0; 2], |x| x.1);
            second::tell(me, Played { second: self.second == Some(true), open: self.followed.open.contains(&true), beside: self.followed.beside, sure, charged, booked, purses });
        }
        self.session.1 += 1;
        if let (Some(listener), Some(me)) = (&self.listener, view.player_id(view.seat())) {
            listener(self.session.0, self.session.1, me, &self.notes);
        }
    }
}

/// The council as an adviser. It sits behind somebody else's chair for a session, sees what that player sees, keeps the
/// notes a council in that chair would keep, and says what it would do there. It never plays.
pub struct Adviser(Seated);

impl Adviser {
    pub fn new(council: Arc<Council>) -> Adviser {
        Adviser(Seated::new(council, None))
    }

    /// What it knows of each player, by [`View::player_id`].
    pub fn notes(&self) -> &HashMap<u32, Notes> {
        &self.0.notes
    }

    /// From its next hand with player `id` on, the fitted models of it are told a part of the truth. **For measurements only** ([`crate::models::Halves`]): the
    /// council has to fit models (`pull=`), and everybody it has seen no hand of is played against as ever.
    pub fn told(&mut self, id: u32, truth: Model, part: Part) {
        assert!(self.0.council.way().is_some(), "only fitted models can be told anything");
        self.0.notes.entry(id).or_insert_with(|| self.0.council.nothing_known()).tailor.get_or_insert_default().hears(truth, part);
    }

    /// What it knows of everybody at `view`'s table, as it stands now, from its own chair.
    pub fn frozen(&self, view: &View<'_>) -> crate::strategy::Frozen {
        let of = |seat: usize| self.council().known_of(self.notes(), view, seat).filter(|_| seat != view.seat()).cloned();
        crate::strategy::Frozen { place: view.seat(), notes: (0..view.num_players()).map(of).collect() }
    }

    pub fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session);
    }

    pub fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view);
    }

    pub fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view);
    }

    /// The chance of each move it could make at `view`: the file's chances, each on the move the council makes where the
    /// file would make that one.
    ///
    /// A council in the chair is asked at every decision, and what it sees there counts for its accounts at the end of the
    /// hand. So ask at every decision, whether anybody wants to hear the answer or not.
    pub fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let seated = &mut self.0;
        if matches!(seated.council.options.fixed, Some(Fixed { home: true, .. })) {
            return vec![(seated.act(view), 1.0)];
        }
        let s = visible_state(view);
        seated.home(view, &s);
        let homes: Vec<(Action, f64)> = seated.probs.as_slice().iter().copied().filter(|x| x.1 > 0.0).collect();
        let moves = seated.answers(view, &s, homes.iter().map(|x| x.0).collect());
        added(moves, &homes)
    }

    /// The move a council in the chair makes at `view`, with the same dice.
    pub fn act(&mut self, view: &View<'_>) -> Action {
        self.0.act(view)
    }

    /// Whether the council was open at the decision that [`Adviser::chances`] was asked about last: everybody still in had paid and the gate let it
    /// through. It may have said the file's move all the same. For a fixed council.
    pub fn judged(&self) -> bool {
        self.0.followed.judged
    }

    /// The council it sits in for.
    pub fn council(&self) -> &Arc<Council> {
        &self.0.council
    }
}

/// The chance of each move, where `moves` are the answers to `homes`: the same answer to two of them once, with both chances.
pub fn added(moves: Vec<Action>, homes: &[(Action, f64)]) -> Vec<(Action, f64)> {
    let mut out: Vec<(Action, f64)> = vec![];
    for (action, &(_, chance)) in moves.into_iter().zip(homes) {
        match out.iter_mut().find(|x| x.0 == action) {
            Some(x) => x.1 += chance,
            None => out.push((action, chance)),
        }
    }
    out
}

/// Seats the council.
pub fn agent(name: &str, council: Arc<Council>) -> Agent {
    heard(name, council, None)
}

/// Seats the council and lets `listener` read its notes.
pub fn heard(name: &str, council: Arc<Council>, listener: Option<Listener>) -> Agent {
    Agent::new(name, move || {
        Box::new(Seated::new(Arc::clone(&council), listener.clone()))
    })
}

/// What `council:FILE[?OPTION=VALUE&...]` asks for.
#[derive(Clone, Debug, PartialEq)]
pub struct Named<'a> {
    pub file: &'a Path,
    pub tables: Option<&'a Path>,
    pub load: Load,
    pub read: ReadRules,
    pub options: Options,
    /// How it weighs the kinds' words and what it leaves out. Only [`WEIGHED`] can be asked for in a name.
    pub trial: Trial,
    /// The second file, what a hand of it costs, and its gate ([`crate::second`]).
    pub second: Option<(&'a Path, f64, f64)>,
    /// Files of strong strangers, each with its folder of card groups and how it hears bets ([`Council::with_strangers`]).
    pub strangers: Vec<(&'a str, &'a str, ReadRules)>,
}

/// The words of a [`Trial`] that an agent's name may hold, and `stranger`, which names files and is read before them. The exam's kit reads this list.
const WEIGHED: [&str; 37] = ["agree", "bluffs", "folds", "calls", "sizes", "weak", "debts", "counts", "copies", "lent", "sure", "rise", "door", "clean", "upper", "fits", "shout", "opens", "own", "shy", "moves", "plans", "ahead", "trust", "later", "raises", "draws", "doubles", "bold", "pull", "guests", "stranger", "deals", "streets", "boards", "margin", "each"];

impl<'a> Named<'a> {
    /// Reads the part of the name after [`PREFIX`]. Options: `tables=DIR`, `read=RULES` and `map=1`
    /// as for a strategy file; `kinds=GTDR` (letters of [`Kind`]; P, single people, only once there is a file of the council's own), `notes=on|off`, `gate=on|off`;
    /// `wrong=DIR`, the folder of the players of kind W ([`crate::wrong`]);
    /// `loudest=X`, the most a single hand may say for "not like us" ([`Options::loudest`]);
    /// `pays=X`, big blinds a hand that everybody still in must have paid before ([`Options::pays`]);
    /// `shared=on|off`, whether others who may be councils add to it ([`Options::shared`]); `credit=X`, what
    /// every account starts with ([`Options::credit`]);
    /// `hedge=X` from 0 to 1, how much a move's worth against copies of our file counts ([`Options::hedge`]);
    /// `quiet=X` from 0 to 1 or `off`, for a file with gaps ([`Options::quiet`]);
    /// `salt=N` makes it a fixed strategy, with `asked=N`, `set=N`, `home=salt|seat` and
    /// `limit=MILLISECONDS` as in [`Fixed`];
    /// for a fixed one, `agree=off`, the average of the kinds instead of all of them ([`Trial::agree`]), and `bluffs=off|agree`, `folds=off`,
    /// `calls=off|agree`, `sizes=off|agree`, `weak=X`, what it leaves out ([`Allowed`]); `debts=on`, an account that may go below 0 ([`Trial::debts`]);
    /// `counts=now`, what was used counts by who can still be a council ([`Trial::now`]), and with it `own=X` from 0 to 1 ([`Trial::own`]);
    /// `copies=X` from 1 to 4, a price that grows faster with the number of councils that there may be ([`Trial::copies`]);
    /// `lent=X` from 0 to 4 with `counts=now`, a credit that shrinks with that number ([`Trial::lent`]);
    /// `rise=X` from 0 to 0.5, a gate that asks for more with every hand seen ([`Trial::rise`]); `opens=start`, a gate that nothing in the hand being played opens or
    /// shuts ([`Trial::start`]);
    /// `pull=BEFORE:AFTER:FLOOR`, models that are corrected towards what a player did ([`Trial::pull`]);
    /// `shy=...`, models that fold to big bets more often than they say ([`Trial::shy`]); `plans=file`, our own file as a fifth way to play on when a move is
    /// tried out, and `plans=file-before`, the same at our decisions before the flop only ([`Trial::by_file`]);
    /// `deals=X` from 1 to 100, so many times the usual deals for each move that is tried, and `margin=X` from 0 to 10, so many standard errors taken off what it seems to win
    /// ([`Trial::deals`], [`Trial::margin`]); `each=X` from 0 to 10, the same off each kind's own figure where all four must agree ([`Trial::each`]);
    /// `streets=F:T:R`, each from 1 to 100, so many times the deals on the flop, the turn and the river ([`Trial::streets`]), and `boards=N` from 2 to 1000, an all-in before the river
    /// that is counted over so many boards ([`Trial::boards`]);
    /// `raises=average`, the average of the kinds decides about a raise with a good hand after the flop where the file calls ([`Trial::raises`]).
    /// `draws=real`, invented players, amateurs and play-outs of ours that see draws as people do ([`Trial::real_draws`]);
    /// `doubles=large|small`, doubles of people drawn from a smooth distribution ([`Trial::smooth`]);
    /// `bold=PAYS:FROM:WAY+...`, braver ways for hands against players with fuller accounts ([`Trial::bold`]): `agreed`, `average`, `plain` or `free` ([`Bravery`]);
    /// `guests=PAYS:FROM[:WAY]`, hands with somebody still in who hasn't paid or isn't surely unlike us, at the price of those who have and are ([`Trial::guests`]);
    /// `second=FILE2&second-pays=X`, a second file on the same card groups for hands against players who are surely unlike us, and its price in big blinds
    /// ([`crate::second`]); `second-gate=X`, how sure it must be of that (0.95, as the council itself); `moves=off`, a council that chooses the file and never changes a move ([`Trial::moves`]).
    /// `stranger=FILE@FOLDER[@RULES]`, as often as there are files: a strong player who isn't one of us, a third answer in the notes ([`Council::with_strangers`]). FOLDER: its
    /// card groups, RULES: how it hears bets, as `read=`; FILE may be `plcp:FILE`.
    /// `kinds=none` asks nobody: the plain file. FILE may also be `plcp:FILE`: the outside bot's, read by
    /// our reader (`outside::plcp`); then `tables=` is its folder of card groups. `search::agents` also takes `shelf:FILE` there, a list of books for tables
    /// with other stacks or fewer players (`search::shelf`); then the words about the file stand in the list.
    pub fn parse(rest: &'a str) -> Result<Named<'a>, String> {
        let (file, options) = rest.split_once('?').unwrap_or((rest, ""));
        let mut named = Named {
            file: Path::new(file),
            tables: None,
            load: Load::Read,
            read: ReadRules::default(),
            options: Options::default(),
            trial: Trial::default(),
            second: None,
            strangers: vec![],
        };
        let (mut second, mut its_price, mut its_gate) = (None, None, None);
        let switch = |value: &str| match value {
            "on" | "1" => Ok(true),
            "off" | "0" => Ok(false),
            _ => Err(format!("{value:?} is neither on nor off")),
        };
        let mut weighed = vec![];
        for option in options.split('&').filter(|x| !x.is_empty()) {
            let (key, value) = option.split_once('=').ok_or(format!("{option:?} is not an option"))?;
            match key {
                "tables" => named.tables = Some(Path::new(value)),
                "read" => named.read = ReadRules::parse(value)?,
                "wrong" => named.options.wrong = Some(PathBuf::from(value)),
                "map" => named.load = if switch(value)? { Load::Map } else { Load::Read },
                "notes" => named.options.notes = switch(value)?,
                "gate" => named.options.gate = switch(value)?,
                "loudest" => match value.parse::<f64>() {
                    Ok(x) if x > 0.0 => named.options.loudest = Some(x),
                    _ => return Err(format!("{option}: a number above 0")),
                },
                "pays" => match value.parse::<f64>() {
                    Ok(x) if x > 0.0 && x.is_finite() => named.options.pays = Some(x),
                    _ => return Err(format!("{option}: a number above 0")),
                },
                "credit" => match value.parse::<f64>() {
                    Ok(x) if (0.0..1e3).contains(&x) => named.options.credit = x,
                    _ => return Err(format!("{option}: big blinds")),
                },
                "second" => second = Some(Path::new(value)),
                "stranger" => {
                    let mut parts = value.split('@');
                    let (file, tables, rules) = (parts.next().unwrap_or(""), parts.next().unwrap_or(""), parts.next());
                    if file.is_empty() || tables.is_empty() || parts.next().is_some() {
                        return Err(format!("{option}: FILE@FOLDER, or FILE@FOLDER@RULES"));
                    }
                    named.strangers.push((file, tables, rules.map_or(Ok(ReadRules::default()), ReadRules::parse)?));
                }
                "second-pays" => match value.parse::<f64>() {
                    Ok(x) if x > 0.0 && x.is_finite() => its_price = Some(x),
                    _ => return Err(format!("{option}: a number above 0")),
                },
                "second-gate" => match value.parse::<f64>() {
                    Ok(x) if (GATE..1.0).contains(&x) => its_gate = Some(x),
                    _ => return Err(format!("{option}: a number from {GATE} to below 1")),
                },
                "shared" => named.options.shared = switch(value)?,
                "hedge" => match value.parse::<f64>() {
                    Ok(x) if (0.0..=1.0).contains(&x) => named.options.hedge = x,
                    _ => return Err(format!("{option}: a number from 0 to 1")),
                },
                "quiet" if value == "off" => named.options.quiet = None,
                "quiet" => match value.parse::<f64>() {
                    Ok(x) if (0.0..=1.0).contains(&x) => named.options.quiet = Some(x),
                    _ => return Err(format!("{option}: a number from 0 to 1, or off")),
                },
                "salt" | "asked" | "set" | "limit" => {
                    let number: u64 = value.parse().map_err(|_| format!("{option}: a number"))?;
                    let fixed = named.options.fixed.get_or_insert(Fixed::salted(0));
                    match key {
                        "salt" => fixed.salt = number,
                        "asked" if number == 0 => return Err("asked=0: at least one".into()),
                        "asked" => fixed.asked = number as usize,
                        "limit" => fixed.limit = Some(Duration::from_millis(number)),
                        _ => fixed.set = number as usize,
                    }
                }
                "home" => {
                    let fixed = named.options.fixed.get_or_insert(Fixed::salted(0));
                    fixed.home = match value {
                        "salt" => true,
                        "seat" => false,
                        _ => return Err(format!("{option}: salt or seat")),
                    }
                }
                "kinds" if value == "none" => named.options.kinds = vec![],
                "kinds" => {
                    let kinds = Kind::of_letters(value)?;
                    if kinds.contains(&Kind::People) && people::own().is_none() {
                        return Err(format!("kinds={value}: the council has no people of its own yet (P)"));
                    }
                    named.options.kinds = kinds;
                }
                _ if WEIGHED.contains(&key) => weighed.push(option),
                _ => return Err(format!("{key}= is not an option of the council")),
            }
        }
        named.second = match (second, its_price) {
            (None, None) if its_gate.is_none() => None,
            (Some(file), Some(pays)) => Some((file, pays, its_gate.unwrap_or(GATE))),
            _ => return Err("second=FILE and second-pays=X go together".into()),
        };
        if named.second.is_some() && (named.options.fixed.is_none() || !named.options.notes || !named.options.gate) {
            return Err("second= is for a fixed council with notes and the gate: give it salt=N".into());
        }
        if named.second.is_some() && named.options.loudest.is_some() {
            return Err("second= and loudest= don't go together: that one asks our own file alone who is one of us".into());
        }
        if !named.strangers.is_empty() {
            if named.options.fixed.is_none() || !named.options.notes || !named.options.gate {
                return Err("stranger= is for a fixed council with notes and the gate: give it salt=N".into());
            }
            if named.options.loudest.is_some() || named.second.is_some() {
                return Err("stranger= doesn't go with loudest= or second=: they ask other files who is one of us".into());
            }
        }
        if matches!((&named.second, named.options.pays), (&Some((_, its, _)), Some(pays)) if its > pays) {
            return Err("second-pays= above pays=: an open hand would cost less than a shut one".into());
        }
        named.trial = Trial::split(&weighed.join("&"))?.0;
        if named.trial != Trial::default() && named.options.fixed.is_none() {
            return Err(format!("{}: for a fixed council, give it salt=N", weighed.join("&")));
        }
        if named.options.pays.is_some() && named.options.fixed.is_none() {
            return Err("pays= is for a fixed council: give it salt=N".into());
        }
        if named.trial.debts && named.options.pays.is_none() {
            return Err("debts= is for a council with an account: give it pays=X".into());
        }
        if named.trial.start && !(named.options.notes && named.options.gate) {
            return Err("opens=start is for a council with notes and the gate".into());
        }
        if named.trial.door.is_some() {
            if named.options.shared || named.options.pays.is_none() || !(named.options.notes && named.options.gate) {
                return Err("door= is for a council that is told that it sits alone: give it shared=off, pays=X, notes and the gate".into());
            }
            if named.trial.own.is_some() || named.second.is_some() || named.trial.bold[0].is_some() || named.trial.guests.is_some() {
                return Err("door= doesn't go with own=, second=, bold= or guests=: they use the same accounts in another way".into());
            }
        }
        if named.trial.clean.is_some() && !(named.trial.door.is_some() && named.trial.now) {
            return Err("clean= is the purse of a told council's own door beside another one: give it shared=off, door=X and counts=now".into());
        }
        if (named.trial.upper.is_some() || named.trial.fits.is_some()) && !(named.trial.door.is_some() && named.trial.now) {
            return Err("upper= and fits= are the upper lines of a told council's own door beside another one: give it shared=off, door=X and counts=now".into());
        }
        if named.trial.shout.is_some() && (named.trial.door.is_none() || named.options.loudest.is_some() || !named.strangers.is_empty()) {
            return Err("shout= is for a told council's own door beside another one: give it shared=off and door=X, and neither loudest= nor stranger=".into());
        }
        if named.trial.later.is_some() && !((named.trial.clean.is_some() || named.trial.upper.is_some() || named.trial.fits.is_some()) && named.trial.door.is_some() && named.trial.now) {
            return Err("later= is about the clean purse of a told council's own door beside another one: give it shared=off, door=X, counts=now and one of clean=, upper= and fits=".into());
        }
        let allowed = named.trial.allowed;
        if named.trial.each.is_some() && (named.trial.agree || ![allowed.bluffs, allowed.calls, allowed.sizes].contains(&May::Agreed)) {
            return Err("each= is about moves that every kind must want although the average decides: give it agree=off and one of sizes=agree, bluffs=agree and calls=agree".into());
        }
        if named.trial.trust.is_some() && (named.trial.ahead.is_none() && named.trial.by_file == ByFile::Never || !named.options.notes) {
            return Err("trust= says to whom ahead= and plans=file are for: give it one of them, and notes".into());
        }
        if named.trial.now && named.options.pays.is_none() {
            return Err("counts=now is for a council with an account: give it pays=X".into());
        }
        if named.trial.lent != 0.0 && !(named.trial.now && named.options.pays.is_some()) {
            return Err("lent= is for a council with an account that counts by now: give it pays=X and counts=now".into());
        }
        if named.trial.copies != 1.0 && named.options.pays.is_none() {
            return Err("copies= is for a council with an account: give it pays=X".into());
        }
        if let Some(bold) = named.trial.bold[0] {
            if named.options.pays.is_none_or(|pays| pays > bold.pays) {
                return Err("bold= is for a council with an account, and its ways cost no less than pays=X".into());
            }
            if named.trial.own.is_some() || named.second.is_some() {
                return Err("bold= doesn't go with own= or second=: they use the same accounts in another way".into());
            }
        }
        if let Some(guests) = named.trial.guests {
            if named.options.pays.is_none() || !named.options.notes || !named.options.gate || guests.pays <= 0.0 {
                return Err("guests= is for a council with an account, notes and the gate, and it has a price above 0".into());
            }
            if named.trial.own.is_some() || named.second.is_some() {
                return Err("guests= doesn't go with own= or second=: they use the same accounts in another way".into());
            }
        }
        if named.trial.own.is_some() && !named.trial.now {
            return Err("own= goes with counts=now".into());
        }
        if named.options.kinds.contains(&Kind::Wrong) != named.options.wrong.is_some() {
            return Err("kind W and wrong=DIR, its folder, go together".into());
        }
        Ok(named)
    }

    /// The outside bot's file, if that is what is named.
    pub fn outside(&self) -> Option<&'a str> {
        self.file.to_str()?.strip_prefix(PLCP)
    }

    /// Opens the council on its file, for a table of six.
    pub fn open(&self) -> Result<Council, String> {
        self.open_on(self.open_file()?)
    }

    /// [`Named::open`], on this strategy instead of the file: the file with something over it, such as a patch.
    pub fn open_on(&self, file: Arc<dyn File>) -> Result<Council, String> {
        self.options.wrong.as_deref().map(crate::wrong::open).transpose()?;
        let council = Council::new(file, self.options.clone()).on_trial(self.trial).with_strangers(self.open_strangers()?);
        Ok(match self.open_second()? {
            Some((file, pays, gate)) => council.with_second(file, pays, gate),
            None => council,
        })
    }

    /// The files of strong strangers. They are mapped, since several arms of a program may hold them.
    pub fn open_strangers(&self) -> Result<Vec<Arc<dyn File>>, String> {
        let open = |&(file, tables, read): &(&str, &str, ReadRules)| {
            let named = Named { file: Path::new(file), tables: Some(Path::new(tables)), load: Load::Map, read, options: Options::default(), trial: Trial::default(), second: None, strangers: vec![] };
            named.open_file()
        };
        self.strangers.iter().map(open).collect()
    }

    /// The second file, its price and its gate, opened as the first is.
    pub fn open_second(&self) -> Result<Option<(Arc<dyn File>, f64, f64)>, String> {
        let Some((file, pays, gate)) = self.second else { return Ok(None) };
        if self.outside().is_some() || file.to_str().is_some_and(|x| x.starts_with(PLCP)) {
            return Err("second= is for files of our own".into());
        }
        Ok(Some((Named { file, second: None, strangers: vec![], options: self.options.clone(), ..*self }.open_file()?, pays, gate)))
    }

    /// [`Named::parse`] and [`Named::open`], and `rest` may hold the words of a trial too ([`Trial::split`]). For the programs that measure: the
    /// name of an agent can't ask for one.
    pub fn open_on_trial(rest: &str) -> Result<Council, String> {
        let (file, options) = rest.split_once('?').unwrap_or((rest, ""));
        let (trial, options) = Trial::split(options)?;
        Ok(Named::parse(&format!("{file}?{options}"))?.open()?.on_trial(trial))
    }

    /// The strategy file alone, for a table of six.
    pub fn open_file(&self) -> Result<Arc<dyn File>, String> {
        self.open_for(|players| players == SEATS)
    }

    /// The strategy file as one of several, each for a table of its own: it may be for fewer players.
    pub fn open_book(&self) -> Result<Arc<dyn File>, String> {
        self.open_for(|players| players <= SEATS)
    }

    fn open_for(&self, fits: impl Fn(usize) -> bool) -> Result<Arc<dyn File>, String> {
        let path = self.file.display();
        if let Some(file) = self.outside() {
            let tables = self.tables.ok_or(format!("{path}: tables=DIR, its folder of card groups"))?;
            if self.read != ReadRules::default() {
                return Err(format!("{path}: read= is for our own files, this one has its own way"));
            }
            let reader = Reader::open(Path::new(file), tables).map_err(|e| format!("{path}: {e}"))?;
            return Ok(Arc::new(reader));
        }
        let spec = TableBlueprint::spec_of(self.file).map_err(|e| format!("{path}: {e}"))?;
        let spec = spec.ok_or(format!("{path}: the council needs a table strategy file"))?;
        if !fits(spec.players) {
            return Err(format!("{path}: a file for {} players, the council plays six", spec.players));
        }
        let file = TableBlueprint::shared(self.file, self.tables, self.load, self.read).map_err(|e| format!("{path}: {e}"))?;
        Ok(file)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The name in docs/research/runs/council/FROZEN.md spells out what the short one, which was measured, leaves to
    /// the defaults. If a default changes, this fails: the frozen version must not change with it.
    #[test]
    fn the_frozen_name_is_the_version_that_was_measured() {
        let page = include_str!("../../../../docs/research/runs/council/FROZEN.md");
        let full = page.lines().find_map(|x| x.strip_prefix("council:")).expect("the frozen name on a line of its own");
        let full = Named::parse(full).unwrap();
        let measured = Named::parse("FILE?tables=DIR&read=never-all-in+near-all-in&map=1&salt=1&home=seat").unwrap();
        assert_eq!(full, measured);
        let fixed = Fixed { salt: 1, asked: 12, set: 0, home: false, limit: None };
        let all = Options { fixed: Some(fixed), kinds: Kind::ALL.to_vec(), notes: true, gate: true, loudest: None, pays: None, shared: true, credit: 0.0, hedge: 0.3, quiet: Some(QUIET), library_seed: 1, wrong: None };
        assert_eq!(full.options, all);
    }

    #[test]
    fn a_name_says_the_file_and_the_switches() {
        let plain = Named::parse("a/b.bps").unwrap();
        assert_eq!((plain.file, plain.tables, plain.load), (Path::new("a/b.bps"), None, Load::Read));
        assert_eq!(plain.options, Options::default());
        assert!(plain.options.notes && plain.options.gate && plain.options.kinds.len() == 4);
        assert_eq!(plain.options.fixed, None);
        let fixed = Named::parse("b.bps?salt=7").unwrap().options.fixed;
        assert_eq!(fixed, Some(Fixed { salt: 7, asked: 12, set: 0, home: true, limit: None }));
        let fixed = Named::parse("b.bps?salt=7&asked=6&set=1&home=seat&limit=250").unwrap().options.fixed;
        assert_eq!(fixed, Some(Fixed { salt: 7, asked: 6, set: 1, home: false, limit: Some(Duration::from_millis(250)) }));
        assert_eq!(Named::parse("b.bps?kinds=none").unwrap().options.kinds, []);
        let core = Named::parse("b.bps?tables=k&read=never-all-in+near-all-in&map=1&kinds=GT&notes=off&gate=off").unwrap();
        assert_eq!((core.tables, core.load), (Some(Path::new("k")), Load::Map));
        assert_eq!(core.read, ReadRules::parse("never-all-in+near-all-in").unwrap());
        assert_eq!(core.options.kinds, [Kind::Invented, Kind::Learned]);
        assert!(!core.options.notes && !core.options.gate);
        assert_eq!((plain.options.loudest, Named::parse("b.bps?loudest=1").unwrap().options.loudest), (None, Some(1.0)));
        assert_eq!((plain.options.hedge, Named::parse("b.bps?hedge=0.6").unwrap().options.hedge), (HEDGE, 0.6));
        assert_eq!((plain.options.pays, Named::parse("b.bps?pays=0.06&salt=1").unwrap().options.pays), (None, Some(0.06)));
        assert!(plain.options.shared && !Named::parse("b.bps?shared=off").unwrap().options.shared);
        assert_eq!((plain.options.credit, Named::parse("b.bps?credit=6").unwrap().options.credit), (0.0, 6.0));
        assert_eq!((plain.options.quiet, plain.outside()), (Some(QUIET), None));
        assert_eq!(Named::parse("b.bps?quiet=off").unwrap().options.quiet, None);
        assert_eq!(Named::parse("b.bps?quiet=0.2").unwrap().options.quiet, Some(0.2));
        let outside = Named::parse("plcp:a/b.plcp?tables=k&salt=1").unwrap();
        assert_eq!((outside.outside(), outside.tables), (Some("a/b.plcp"), Some(Path::new("k"))));
        for wrong in ["plcp:b.plcp", "plcp:b.plcp?tables=k&read=never-all-in", "plcp:none.plcp?tables=k"] {
            assert!(Named::parse(wrong).unwrap().open_file().is_err(), "{wrong}");
        }
        for wrong in ["b.bps?quiet=on", "b.bps?quiet=2", "b.bps?pays=0.06", "b.bps?credit=-1", "b.bps?credit=a", "b.bps?pays=0", "b.bps?pays=a", "b.bps?hedge=1.1", "b.bps?hedge=a", "b.bps?kinds=GX", "b.bps?kinds=GG", "b.bps?kinds=", "b.bps?notes=yes", "b.bps?heat=1", "b.bps?map", "b.bps?asked=0", "b.bps?home=1", "b.bps?loudest=0", "b.bps?loudest=a"] {
            assert!(Named::parse(wrong).is_err(), "{wrong}");
        }
    }

    #[test]
    fn a_name_may_ask_for_counting_by_now() {
        let trial = |words: &str| Named::parse(words).map(|x| x.trial);
        assert_eq!(trial("file?salt=1&pays=0.12&counts=now"), Ok(Trial { now: true, ..Trial::default() }));
        assert_eq!(trial("file?salt=1&pays=0.12&counts=now&own=0.5"), Ok(Trial { now: true, own: Some(0.5), ..Trial::default() }));
        assert_eq!(trial("file?salt=1&pays=0.12&counts=then"), Ok(Trial::default()));
        for wrong in ["file?salt=1&counts=now", "file?pays=0.12&counts=now", "file?salt=1&pays=0.12&own=0.5", "file?salt=1&pays=0.12&counts=now&own=2", "file?salt=1&pays=0.12&counts=on"] {
            assert!(trial(wrong).is_err(), "{wrong}");
        }
    }
}

//! Search over any strategy: [`Over`] plays a [`Strategy`] and searches the river, or the turn and the river, of
//! pots of two on top of it. [`crate::six::Search6`] does the same for our own files, and more. This one asks nothing of
//! the strategy but what every [`Strategy`] gives, so a file of another program can have search as well
//! (`docs/research/runs/search_next/streets/PAPER.md`, "What search asks of a file").
//!
//! - **What it needs**: the strategy, for its own play and for the ranges, and a table menu, for the bets a solve
//!   offers ([`Offers`]). Bets that were really made are added. No tree, no card groups and no leaf tables: a turn or river
//!   solve goes to the end of the hand with every real card. The flop needs more: what its ends are worth, worked out on the
//!   spot by something that knows the strategy from inside ([`Over::looking_on`]).
//! - **What it does** is Phase 7's search as [`crate::six::Search6`] plays it: the round solved from its start with both
//!   ranges, solved again when somebody bets what isn't in it, its own earlier decisions of the round frozen. On one of our own
//!   files, with that file's menu, it plays the same as `Search6` with the same streets, digit for digit
//!   (`tests/over.rs`).
//! - **The ranges**: every move of the others is read by the strategy, and so are its own in the rounds that weren't
//!   searched. A raise that the strategy never makes itself has no chance in it, so it is read as a mix of its two nearest raises
//!   ([`nearest`]). A strategy with a reading of its own can bring it ([`Over::read_by`]).
//! - Pots of three or more and the play before the flop are the strategy's, and the flop unless [`Over::looking_on`].
//!
//! By name ([`Named`], `search::agents`): `over:OPTIONS@NAME`, NAME any agent that can say its chances, OPTIONS
//! `KEY=VALUE` joined by `&`:
//!
//! - `streets=river`, `turn+river`, `flop+river` or `flop+turn+river` (it must be given); `streets=none` beside `adviser-before=` or `adviser-many=`: it thinks nowhere, and is the
//!   strategy with other files asked where those two words say;
//! - `live=CARDS/PARTNERS/CLASSES`: how the ends of a searched flop get their values ([`crate::live`]), and `live-turn=` the same for a turn
//!   that stops at the river card, as in a `search6:` name. Only on our own files and the outside bot's;
//! - `iters=T/R`: the iteration caps of a turn and a river solve (default 300/1000);
//! - `stop=SHARE`, `stop=FLOP/TURN`: the solves of the flop and the turn stop when a perfect opponent could win no more than this
//!   share of the pot (default 0.01 and 0.02);
//! - `blind=SHARE`: the blind share in the others' ranges (default none; the search page's choice is 0.2);
//!   `blind=X/Y`: X for a player whose raises so far were all of sizes the strategy makes, Y after an odd one ([`oddness`]);
//! - `blind-turn=SHARE`, `blind-river=SHARE`: another blind share for the solves of this street, beside `blind=`, which then holds for the
//!   streets before it (`docs/research/runs/real_strong/DOUBT.md`);
//! - `odd=raise`: after an odd raise only that it was a raise is read, not how big ([`AnyRaise`]);
//! - `safe=SHARE`: the safeguard, in place of a blind share ([`crate::solve::Safe`]): this share of the other player's hands is any
//!   hand, and each of those may walk away at the river's start with the most it could win against the strategy. River only. With `known=`
//!   beside it the promise is the solve's, before its rare moves are taken out;
//! - `odd=all`: after any raise of the others only that it was a raise is read;
//! - `step=HEAT`, `anchor=HEAT`: near the file ([`crate::anchor`]), a step from it or a solve that pays for leaving it. HEAT in big
//!   blinds, or `5%` of the pot. `floor=SHARE`: the least the file's chance of a move counts as (default 0.01). River only;
//! - `known=SHARE`: the solve as ever, but a move that the file makes more rarely than this with the hand isn't played, and its share goes
//!   to the hand's other moves. On every searched street. With `step=` or `anchor=` beside it `known=` is the flop's and the turn's and the other the river's
//!   (`docs/research/runs/anchored/README.md`, the row `river`);
//! - `only=raises`, `only=rest`: `known=` holds for bets and raises alone, or for checks, calls and folds alone; `at=SPOTS`: it holds only where the
//!   searcher is first to act (`lead`), was checked to (`checked`), faces a bet of up to a third of the pot, the pot or more (`tiny`, `usual`,
//!   `over`), or was raised (`raised`), several with `+`; `upto=SHARE`: a rare move
//!   isn't left out but keeps up to this share of the hand's play; `unless=odd`: `known=` rests from the first raise on that somebody else
//!   makes by a size the strategy doesn't make there ([`oddness`]), in this hand (`docs/research/runs/adapting/README.md`); `unless=lost`: it rests
//!   where the file's own game can't follow the hand, and the file only checks or calls. With other stacks than the file was trained at it does so without the
//!   word (`docs/research/runs/stack_sizes/README.md`);
//! - `tiny=check`: a first bet of its own of a seventh of the pot at most, which its solve doesn't have, was a check of its own ([`crate::ask`]). Without
//!   it the file plays the rest of the round after such a bet, and in the next one its own hands are as they were before the bet;
//! - `many=FLOP/TURN`: rounds of a solve where three or more are in when the flop or the turn is dealt, 0 for a street that the strategy plays
//!   ([`Crowd`], by [`crate::yardstick`]; `docs/research/runs/three_in/README.md`). Only on our own files and with `known=`, whose share is the brake there too.
//!   The doubt (`blind=`) isn't for these solves, `unless=odd` doesn't let their brake rest, and the river with three and more stays the strategy's;
//! - `more-turn=SIZES`, `more-river=SIZES`: on this street the searcher weighs more bets than its file knows, for its own chair alone; the other player keeps the
//!   file's and may answer everything. SIZES are bets and raises by shares of the pot, `b0.25+b0.75+r0.5` ([`crate::sizes`]). For `known=` such a size is as
//!   rare as the file's nearest to it ([`nearest`]). They are for a street that begins with two: with `many=` a flop or a turn of three and more is played as without them;
//! - `book=PATH`: a list of other answers before the flop for our own chair ([`blueprint::Book`], `docs/research/runs/book/README.md`). We play the file with the list in it, and in every
//!   solve our own hands are read by it; everybody else is read by the plain file, because nobody else has the list. Only on our own files, and not with `adviser-before=`, which
//!   asks the same question anew at every decision, nor on a file that is read with `read=book:`, where everybody is taken to play the list ([`Mine`]);
//! - `adviser=FILE?tables=CARDS`: a second file of ours that sits at no table. Where it and our own agree on a move, by their play-outs, that move is played in place of
//!   the thinking's, in either gear ([`crate::adviser`], with `adviser-plays=`, `adviser-lead=`, `adviser-blinds=`, `adviser-least=`, `adviser-among=`, `adviser-salt=`, `adviser-streets=`; `docs/research/runs/strong_map/README.md`). More files
//!   with `adviser-and=FILE?tables=CARDS`, once for each, and `adviser-form=mean` or `least` for how all of them are heard ([`crate::adviser::Form`]). `adviser-when=shut`, for
//!   `both:` alone: only while the council there isn't open. `adviser-many=on`, `only`: also, or only, on a street that began with three or more in, where this searcher plays the
//!   strategy ([`crate::adviser::Many`]); not beside `many=`. `adviser-before=on`, `raised`: also before the flop, or there only where somebody has raised ([`crate::adviser::Before`]);
//! - `lean=SHARE`: a river (or a turn) solve in which the other player, with this chance, holds and plays what our file would, and else plays as he likes ([`crate::lean`]).
//!   `lean-on=FILE?tables=CARDS`, once for each: the mean of these files and ours in its place. `lean-streets=`, `lean-known=`, `lean-when=`, `lean-lost=`, `lean-blank=`, `lean-least=`, `lean-share=`, `lean-ends=` and `lean-pick=` (the last four again for each round that they name, as in `lean-ends=files:flop`) go with it. Not with `step=`, `anchor=`
//!   or `safe=` on the same street, nor with `told=` or `menu=`;
//! - `menu=NAME`: the table menu of a solve's bets (default the file's own for one of our files, else `six-lean`).
//!
//! `blind=X/Y`, `odd=` and `safe=` guess the others' hands in another way (`docs/research/runs/search_next/river/better/PLAN.md`). They are off
//! unless named.
//!
//! `over:streets=river&blind=0.2@blueprint:FILE?tables=DIR` is `search6:FILE?tables=DIR&streets=river&blind=0.2`.

use std::collections::{BTreeSet, VecDeque};
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex, OnceLock};

use abstract_game::Offers;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, State, Street};

use crate::adviser::{self, Adviser, Before, Many};
use crate::anchor::{known_as, Anchor, Near, Only, Rule, Spots, Way};
use crate::agent::{extras_for, plan_probs, Bounded, Plan, CACHE_ENTRIES};
use crate::cards::{blocked, card_mask, combo_cards, combo_index, NUM_COMBOS};
use crate::floor;
use crate::lean::{self, Later, Lean};
use crate::quality::rest::{by_hand, oddness, Moves, Spot};
use crate::quality::spots::on_tree;
use crate::real::{board_at, config, rebuild, street_start};
use crate::six::{previous, table_key, Limit, SixSettings};
use crate::sizes::{Sizes, Wider};
use crate::live::{How, LeafWorker};
use crate::solve::{solve_late_street, solve_street_with, Beside, Choose, Ends, Extras, Inputs, LeafBlueprint, Safe, Settings, SolveError, StreetSolve};
use crate::street::{find_action, player_of, pot_seats, Extra, Kind, StreetTree};
use crate::table::{ActionModel, RoundRoot, TableRanges};

pub const PREFIX: &str = "over:";

/// The words that [`Over::in_another_gear`] may change: how the others' hands are guessed and how near the file it stays, never what is solved or where.
const GEARED: [&str; 7] = ["blind", "blind-turn", "blind-river", "known", "step", "anchor", "floor"];
/// Those of them that speak of the river alone, `step=`, `anchor=` and `floor=` as long as `known=` has the streets before it.
const RIVERS: [&str; 4] = ["blind-river", "step", "anchor", "floor"];

/// Other ways to guess the others' hands. All off is today's.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Guess {
    /// After an odd raise only that it was a raise is read ([`AnyRaise`]).
    pub any_raise: bool,
    /// So is every other raise. Only beside `any_raise`.
    pub every_raise: bool,
    /// The blind share for a player who has made an odd raise, in place of [`Settings::blind`].
    pub blind_odd: Option<f64>,
    /// The blind share of the turn's solves and of the river's, in place of [`Settings::blind`].
    pub blind_late: [Option<f64>; 2],
    /// The safeguard's share ([`Safe`]).
    pub safe: Option<f64>,
    /// Its own hands, for once: a tiny first bet that its solve doesn't have was made with the hands that it checks ([`stood_for_a_check`]).
    pub own_tiny: bool,
}

impl Guess {
    fn check(&self, settings: &Settings, turn: bool) -> Result<(), String> {
        let share = |x: f64| x > 0.0 && x < 1.0;
        if self.blind_odd.is_some_and(|y| !share(y) || !share(settings.blind)) {
            return Err("blind=X/Y: two shares over 0 and under 1".into());
        }
        if self.blind_late != [None; 2] {
            if self.blind_late.iter().flatten().any(|&y| !share(y)) || !share(settings.blind) || self.blind_odd.is_some() {
                return Err("blind-turn= and blind-river=: shares over 0 and under 1, beside blind=X".into());
            }
            if self.blind_late[0].is_some() && !turn {
                return Err("blind-turn= is for a searched turn".into());
            }
        }
        if let Some(s) = self.safe {
            if !share(s) {
                return Err(format!("safe={s}: a share over 0 and under 1"));
            }
            if settings.guesses() || turn {
                return Err("safe= takes the place of blind=, and is for streets=river".into());
            }
            if !settings.rake.is_none() {
                return Err("safe= is for a table without a rake".into());
            }
        }
        Ok(())
    }
}

impl Guess {
    /// The blind share that the solves of `street` have of their own, if any.
    fn blind_at(&self, street: Street) -> Option<f64> {
        match street {
            Street::Turn => self.blind_late[0],
            Street::River => self.blind_late[1],
            _ => None,
        }
    }
}

/// What a name `over:OPTIONS@NAME` asks for.
#[derive(Clone, Debug)]
pub struct Named {
    /// The flop is searched too, with its leaf values worked out on the spot ([`Settings::live`]).
    pub flop: bool,
    pub turn: bool,
    pub settings: Settings,
    pub guess: Guess,
    /// Whose chances the others' moves are read by, when that is told ([`Over::told`]).
    pub told: Option<String>,
    /// Play near the file, when it is asked for ([`crate::anchor`]).
    pub near: Option<Near>,
    /// The same for the river, when that is asked for in another way than for the streets before it.
    pub near_river: Option<Near>,
    /// Rounds of a solve of the flop and of the turn with three or more in, when it is asked for.
    pub many: Option<[u32; 2]>,
    /// More bets for its own chair, on the turn and on the river.
    pub more: [Sizes; 2],
    /// The second file that is asked, when one is named.
    pub adviser: Option<adviser::Words>,
    /// Leaning on files, when it is asked for ([`crate::lean`]).
    pub lean: Option<lean::Words>,
    /// Our own play before the flop, when a book for it is named ([`Over::by_a_book`]).
    pub book: Option<String>,
    /// The menu, when one is named.
    pub menu: Option<String>,
    /// The strategy's own name.
    pub base: String,
}

impl Named {
    /// Reads what follows [`PREFIX`].
    pub fn parse(rest: &str) -> Result<Named, String> {
        let (options, base) = rest.split_once('@').ok_or("over:OPTIONS@NAME, NAME the strategy to search on")?;
        let (mut streets, mut settings, mut menu, mut book, mut seen) = (None, SixSettings::gate().two, None, None, Vec::new());
        let (mut guess, mut told, mut near, mut known, mut least, mut rule, mut many) = (Guess::default(), None, None, None, None, None::<Rule>, None);
        let mut more = [Sizes::default(), Sizes::default()];
        let (mut second, mut about) = (None::<adviser::Words>, Vec::new());
        let (mut lean, mut about_lean, mut nowhere) = (None::<lean::Words>, Vec::new(), false);
        for option in options.split('&') {
            let (key, value) = option.split_once('=').ok_or_else(|| format!("{option:?}: an option is KEY=VALUE"))?;
            // `adviser-and=` and `lean-on=` may come again, once for each file, and `lean-ends=`, `lean-least=`, `lean-pick=` and `lean-share=` once for each round that they name.
            if seen.contains(&key) && !["adviser-and", "lean-on"].contains(&key) && !(["lean-ends", "lean-least", "lean-pick", "lean-share"].contains(&key) && value.contains(':')) {
                return Err(format!("{key}= is given twice"));
            }
            seen.push(key);
            match key {
                "streets" => {
                    streets = Some(match value {
                        "river" => (false, false),
                        "none" => { nowhere = true; (false, false) }
                        "turn+river" => (false, true),
                        "flop+river" => (true, false),
                        "flop+turn+river" => (true, true),
                        _ => return Err(format!("streets={value}: river, turn+river, flop+river or flop+turn+river")),
                    })
                }
                "iters" => {
                    let caps: Option<Vec<u32>> = value.split('/').map(|n| n.parse().ok().filter(|&n| n > 0)).collect();
                    let flop = settings.flop_iterations;
                    (settings.flop_iterations, settings.turn_iterations, settings.river_iterations) = match caps.as_deref() {
                        Some(&[t, r]) => (flop, t, r),
                        Some(&[f, t, r]) => (f, t, r),
                        _ => return Err(format!("iters={value}: TURN/RIVER or FLOP/TURN/RIVER, numbers of rounds")),
                    };
                }
                "blind" => {
                    let (known, odd) = value.split_once('/').map_or((value, None), |(x, y)| (x, Some(y)));
                    let share = |x: &str| x.parse::<f64>().map_err(|_| format!("blind={value}: a share, such as 0.2, or two"));
                    guess.blind_odd = odd.map(share).transpose()?;
                    settings.blind = known.parse().map_err(|_| format!("blind={value}: a share, such as 0.2"))?;
                    settings.check_blind()?;
                }
                "blind-turn" | "blind-river" => {
                    let share = value.parse().map_err(|_| format!("{key}={value}: a share, such as 0.35"))?;
                    guess.blind_late[(key == "blind-river") as usize] = Some(share);
                }
                "odd" => {
                    (guess.any_raise, guess.every_raise) = match value {
                        "raise" => (true, false),
                        "all" => (true, true),
                        _ => return Err(format!("odd={value}: raise or all")),
                    }
                }
                "safe" => guess.safe = Some(value.parse().map_err(|_| format!("safe={value}: a share, such as 0.5"))?),
                "step" | "anchor" => {
                    let way = if key == "step" { Way::Step } else { Way::Solve };
                    if near.replace(Near::parse(way, value).map_err(|e| format!("{key}={e}"))?).is_some() {
                        return Err("step= or anchor=, one of them".into());
                    }
                }
                "known" => known = Some(Near::known(value).map_err(|e| format!("known={e}"))?),
                "floor" => {
                    let share = value.parse::<f64>().ok().filter(|x| *x > 0.0 && *x < 0.2);
                    least = Some(share.ok_or(format!("floor={value}: a share, such as 0.01"))?);
                }
                "at" => rule.get_or_insert_default().at = Spots::parse(value)?,
                "only" => rule.get_or_insert_default().only = Only::parse(value)?,
                "inside" => rule.get_or_insert_default().inside = lean::streets_named(value).map_err(|e| format!("inside={e}"))?,
                "unless" if value == "odd" => rule.get_or_insert_default().unless_odd = true,
                "unless" if value == "lost" => rule.get_or_insert_default().unless_lost = true,
                "unless" => return Err(format!("unless={value}: odd or lost")),
                "upto" => {
                    let share = value.parse::<f64>().ok().filter(|x| *x > 0.0 && *x < 1.0);
                    rule.get_or_insert_default().upto = share.ok_or(format!("upto={value}: a share, such as 0.05"))?;
                }
                "tiny" if value == "check" => guess.own_tiny = true,
                "tiny" => return Err(format!("tiny={value}: check")),
                "many" => {
                    let rounds: Option<Vec<u32>> = value.split('/').map(|n| n.parse().ok()).collect();
                    let rounds = rounds.and_then(|v| <[u32; 2]>::try_from(v).ok()).filter(|v| *v != [0; 2]);
                    many = Some(rounds.ok_or(format!("many={value}: FLOP/TURN, numbers of rounds, such as 1000/2000"))?);
                }
                "more-turn" | "more-river" => {
                    let sizes = Sizes::parse(value).map_err(|e| format!("{key}={e}"))?;
                    if sizes.is_empty() {
                        return Err(format!("{key}=: bets and raises, such as b0.25+b0.75+r0.5"));
                    }
                    more[(key == "more-river") as usize] = sizes;
                }
                "adviser" => second = Some(adviser::Words::parse(value).map_err(|e| format!("adviser={e}"))?),
                _ if key.starts_with("adviser-") => about.push((key, value)),
                "lean" => lean = Some(lean::Words::parse(value).map_err(|e| format!("lean={e}"))?),
                _ if key.starts_with("lean-") => about_lean.push((key, value)),
                "menu" => menu = Some(value.to_string()),
                "book" => book = Some(value.to_string()),
                "told" => told = Some(value.to_string()),
                "stop" => settings.read_stops(value)?,
                "live" => settings.live = Some(How::parse(value).map_err(|e| format!("live={e}"))?),
                "live-turn" => settings.live_turn = Some(How::parse(value).map_err(|e| format!("live-turn={e}"))?),
                _ => return Err(format!("{key}=: the options are streets, iters, stop, blind, blind-turn, blind-river, odd, safe, told, step, anchor, known, floor, only, at, upto, inside, unless, tiny, book, many, more-turn, more-river, adviser, lean, live, live-turn and menu")),
            }
        }
        let (flop, turn) = streets.ok_or("streets= is needed: river, turn+river, flop+river or flop+turn+river")?;
        guess.check(&settings, turn)?;
        match (&mut near, least) {
            (Some(near), Some(least)) => near.floor = least,
            (_, Some(_)) => return Err("floor= goes with step= or anchor=".into()),
            _ => {}
        }
        match (&mut known, rule) {
            (Some(known), Some(rule)) => known.rule = rule,
            (_, Some(_)) => return Err("only=, at=, upto=, inside= and unless= go with known=".into()),
            _ => {}
        }
        if known.is_some_and(|n: Near| n.rule.inside != [false; 3] && (n.rule.unless_odd || n.rule.upto > 0.0 || near.is_some() || guess.safe.is_some())) {
            return Err("inside= goes with known= alone: with no unless=odd, upto=, step=, anchor= or safe= beside it".into());
        }
        if known.is_some_and(|n: Near| n.rule.inside[0] && !flop || n.rule.inside[1] && !turn) {
            return Err("inside= names a street that isn't searched".into());
        }
        if near.is_some() && (guess.safe.is_some() || known.is_none() && (flop || turn) || known.is_some() && !(flop || turn)) {
            return Err("step= and anchor= are for streets=river, or for the river beside known= on the streets before it, and neither goes with safe=".into());
        }
        let (near, near_river) = if known.is_some() { (known, near) } else { (near, None) };
        if near.is_some_and(|n| n.rule.unless_lost) && !flop {
            return Err("unless=lost goes with a searched flop: only there the searcher knows the file from inside".into());
        }
        if many.is_some() && !near.is_some_and(|n| n.way == Way::Known && (Rule { unless_odd: false, unless_lost: false, ..n.rule }) == Rule::default()) {
            return Err("many= goes with known=, and with no only=, at= or upto= beside it: its solves have that brake and no other".into());
        }
        if many.is_some() && (told.is_some() || menu.is_some()) {
            return Err("many= goes with the file's own menu, and not with told=".into());
        }
        if flop != settings.live.is_some() || settings.live_turn.is_some() && !turn {
            return Err("live= goes with a searched flop, which needs it, and live-turn= with a searched turn".into());
        }
        if !more[0].is_empty() && !turn {
            return Err("more-turn= is for a searched turn".into());
        }
        let holds = |near: Option<Near>| guess.safe.is_some() || near.is_some_and(|n| n.way != Way::Known);
        if !more[0].is_empty() && holds(near) || !more[1].is_empty() && holds(near_river.or(near)) {
            return Err("more-turn= and more-river= don't go with safe=, nor with step= or anchor= on the same street, which hold on to the file's own bets".into());
        }
        for (key, value) in about {
            let words = second.as_mut().ok_or(format!("{key}= goes with adviser="))?;
            words.read(&key["adviser-".len()..], value).map_err(|e| format!("{key}={e}"))?;
        }
        if nowhere {
            let asks = second.as_mut().filter(|words| (words.before != Before::Off || words.many != Many::Off) && lean.is_none() && many.is_none() && known.is_none());
            asks.ok_or("streets=none thinks nowhere: it goes with adviser-before= or adviser-many=, and with nothing that is for a solve")?.alone = true;
        }
        if second.is_some() && (told.is_some() || menu.is_some()) {
            return Err("adviser= goes with the file's own menu, and not with told=".into());
        }
        if book.is_some() && second.as_ref().is_some_and(|words| words.before != Before::Off) {
            return Err("book= or adviser-before=, one of them: both say what we play before the flop".into());
        }
        if many.is_some() && second.as_ref().is_some_and(|words| words.many != Many::Off) {
            return Err("adviser-many= is for rounds that the strategy plays, and many= thinks there".into());
        }
        for (key, value) in about_lean {
            let words = lean.as_mut().ok_or(format!("{key}= goes with lean="))?;
            words.read(&key["lean-".len()..], value).map_err(|e| format!("{key}={e}"))?;
        }
        if let Some(words) = &lean {
            if told.is_some() || menu.is_some() {
                return Err("lean= goes with the file's own menu, and not with told=".into());
            }
            let [on_flop, on_turn, on_river] = words.streets;
            if on_flop && !flop || on_turn && !turn {
                return Err("lean-streets= with the flop or the turn is for a searched flop or turn".into());
            }
            if (on_flop || on_turn) && holds(near) || on_river && holds(near_river.or(near)) {
                return Err("lean= doesn't go with step=, anchor= or safe= on the same street".into());
            }
            let picks = words.pick.iter().any(Option::is_some);
            if picks && !words.pick.iter().zip(words.streets).any(|(pick, leans)| pick.is_some() && leans) {
                return Err("lean-pick= is for rounds that lean: see lean-streets=".into());
            }
            if on_turn && words.pick[1].is_some() && settings.live_turn.is_none() {
                return Err("lean-pick= on the turn goes with live-turn=".into());
            }
            if words.streets.iter().zip(words.ends).zip(words.pick).any(|((leans, ends), pick)| *leans && ends == Later::Hand && pick.is_some()) {
                return Err("lean-pick= and lean-ends=hand, one of them on each round".into());
            }
            if on_turn && words.ends[1] == Later::Hand && settings.live_turn.is_none() {
                return Err("lean-ends=hand on the turn goes with live-turn=".into());
            }
            if picks && !(words.known == Some(0.0) || words.known.is_none() && near.is_none()) {
                return Err("lean-pick= goes with lean-known=0: a brake would cut moves after the choice".into());
            }
        }
        if told.is_some() && (settings.guesses() || guess != Guess::default()) {
            return Err("told= is in place of a guess: no blind=, odd= or safe= beside it".into());
        }
        Ok(Named { flop, turn, settings, guess, told, near, near_river, many, more, adviser: second, lean, book, menu, base: base.to_string() })
    }
}

/// The solves its cache keeps, as `Search6`'s.
const SOLVES: usize = 1024;

/// Our own play before the flop from a list beside the strategy ([`Over::by_a_book`]), and how our own hands are read from it.
#[derive(Clone)]
pub struct Mine {
    pub play: Arc<dyn Strategy + Send + Sync>,
    pub read: Arc<dyn ActionModel + Send + Sync>,
}

/// Somebody who may know more about the others' hands than the strategy says, for one hand of poker ([`Over::helped_by`]).
pub trait Helper: Send + Sync {
    /// Whether its word counts at this decision of the searcher's. The answer must be the same whenever it is asked.
    fn knows(&self, at: &PublicState<'_>) -> bool;

    /// What it says that `seat` holds at `start`, where a round begins, as seen from the seat `me`: a weight for each of the 1,326 combos.
    fn hands(&self, start: &State, me: usize, seat: usize) -> Vec<f64>;

    /// Whether whoever stands behind the word is sure at this decision that the others aren't as the strategy says, also where the word itself doesn't count.
    fn sure(&self, at: &PublicState<'_>) -> bool {
        self.knows(at)
    }
}

/// Who plays the rounds in which three or more are in ([`Over::with_a_crowd`]).
pub trait Crowd: Strategy + Send + Sync {
    /// Whether it thinks for itself in the round of `street`, one that has begun.
    fn thinks_in(&self, public: &PublicState<'_>, street: Street) -> bool;
}

/// How often it searched, and what became of it ([`Over::counts`]).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Counts {
    pub decisions: u64,
    /// Decisions played from a solve.
    pub searched: u64,
    pub solves: u64,
    /// Decisions of a searched round the strategy played: the solve failed or was cut short, or left the hand out.
    pub left: u64,
}

struct Caches {
    ranges: Bounded<Arc<TableRanges>>,
    solves: Bounded<Arc<StreetSolve>>,
    /// Decisions whose solve was cut short or failed: the rest of the round is the strategy's.
    short: Bounded<bool>,
    /// Whether somebody else had raised oddly up to there ([`Over::rested`]).
    odd: Bounded<bool>,
}

impl Caches {
    fn new() -> Arc<Mutex<Caches>> {
        let (ranges, solves) = (Bounded::new(CACHE_ENTRIES), Bounded::new(SOLVES));
        Arc::new(Mutex::new(Caches { ranges, solves, short: Bounded::new(CACHE_ENTRIES), odd: Bounded::new(CACHE_ENTRIES) }))
    }
}

/// The last solves of searchers on the same strategy with the same menus, each found again by all that went into it ([`Over::remembering`]). Bots of different names
/// that come to the same question think about it once, and each gets to the last digit what it would have worked out for itself.
#[derive(Default)]
pub struct Solved(Mutex<VecDeque<(Vec<u8>, Arc<StreetSolve>)>>);

/// How many it keeps: the two are asked shortly after one another.
const SOLVED: usize = 128;

/// A strategy with search on top ([module](self)).
pub struct Over<S: ?Sized> {
    base: Arc<S>,
    menus: Arc<dyn Offers + Send + Sync>,
    settings: Settings,
    guess: Guess,
    near: Option<Near>,
    /// More bets for its own chair, on the turn and on the river ([`Over::offering`]).
    more: [Sizes; 2],
    /// On the river, if that isn't `near` ([`Named::near_river`]).
    near_river: Option<Near>,
    limit: Limit,
    turn: bool,
    /// Works out what the ends of a flop are worth, and of a turn that stops at the river card ([`Over::looking_on`]).
    leaves: Option<Arc<dyn LeafWorker + Send + Sync>>,
    reader: Option<Arc<dyn ActionModel + Send + Sync>>,
    mine: Option<Mine>,
    /// How the others really play ([`Over::told`]).
    told: Option<Arc<dyn Strategy + Send + Sync>>,
    /// The ranges every solve starts from, in place of its own ([`Over::beside`]).
    given: Option<Arc<TableRanges>>,
    /// Who plays where three or more are in ([`Over::with_a_crowd`]).
    crowd: Option<Arc<dyn Crowd>>,
    /// The second file that is asked for moves ([`Over::advised_by`]).
    adviser: Option<Arc<Adviser>>,
    /// The files that its solves lean on ([`Over::leaning`]).
    lean: Option<Arc<Lean>>,
    /// Whom it asks about the others' hands ([`Over::helped_by`]).
    helper: Option<Arc<dyn Helper>>,
    /// The searcher without the helper. It plays a hand for as long as the helper knows nothing, so nothing is solved twice.
    usual: Option<Arc<Over<S>>>,
    /// Who plays the streets up to this one ([`Over::after`]).
    first: Option<(Street, Arc<Over<S>>)>,
    /// Its own, or shared with the searcher whose rule doesn't rest ([`Over::resting`]).
    caches: Arc<Mutex<Caches>>,
    /// The solves it shares with others on the same strategy, if anybody does ([`Over::remembering`]).
    solved: Option<Arc<Solved>>,
    asked: [AtomicU64; 4],
}

impl<S: Strategy + Send + Sync + ?Sized> Over<S> {
    /// `base` with the river searched, and the turn too if `turn`. `menus` are the bets a solve offers.
    pub fn new(base: Arc<S>, menus: Arc<dyn Offers + Send + Sync>, settings: Settings, limit: Limit, turn: bool) -> Result<Over<S>, String> {
        settings.check_blind()?;
        settings.check_rake()?;
        if settings.grow.is_some() || settings.range_floor.is_some() {
            return Err("search over any strategy takes a fixed blind share, no growing one and no floor".into());
        }
        Ok(Over { base, menus, settings, guess: Guess::default(), near: None, near_river: None, more: Default::default(), limit, turn, leaves: None, reader: None, mine: None, told: None, given: None, crowd: None, adviser: None, lean: None, helper: None, usual: None, first: None, caches: Caches::new(), solved: None, asked: Default::default() })
    }

    /// The same, but before the flop its own chair plays `mine`, and its own hands are read by it. Everybody else goes on being read by the strategy: the others haven't got our book.
    pub fn by_a_book(mut self, mine: Mine) -> Over<S> {
        self.mine = Some(mine);
        self
    }

    /// What is played where nothing is solved: the strategy, and before the flop our own book ([`Over::by_a_book`]).
    fn unsolved(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        match &self.mine {
            Some(mine) if public.street() == Street::Preflop => mine.play.action_probs(public, hole, out),
            _ => self.base.action_probs(public, hole, out),
        }
    }

    /// The same for one move with each of these hands.
    fn unsolved_for(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        match &self.mine {
            Some(mine) if public.street() == Street::Preflop => mine.play.action_prob_for_range(public, action, hands, out),
            _ => self.base.action_prob_for_range(public, action, hands, out),
        }
    }

    /// The same, with moves read by `reader` instead of [`nearest`].
    pub fn read_by(mut self, reader: Arc<dyn ActionModel + Send + Sync>) -> Over<S> {
        self.reader = Some(reader);
        self
    }

    /// The same, with the others' moves read by the chances of `them`, who really sit there. Only for measuring what a wrong guess
    /// costs: at a table nobody knows them.
    pub fn told(mut self, them: Arc<dyn Strategy + Send + Sync>) -> Over<S> {
        self.told = Some(them);
        self
    }

    /// The same, with the leaf values that [`Settings::live`] and [`Settings::live_turn`] ask for worked out by `leaves`. Without it the
    /// flop isn't searched and the turn is solved to the end of the hand.
    pub fn looking_on(mut self, leaves: Arc<dyn LeafWorker + Send + Sync>) -> Over<S> {
        self.leaves = Some(leaves);
        self
    }

    /// The same, to the last digit, looking in `solved` before it solves anything. Everybody who shares it must be on the same strategy, with the same menus.
    pub fn remembering(mut self, solved: Arc<Solved>) -> Over<S> {
        self.solved = Some(solved);
        self
    }

    /// The same, with `crowd` in the rounds where it thinks: those with three or more in. When two are left on the next street, its own hands
    /// are read by what it played there.
    pub fn with_a_crowd(mut self, crowd: Arc<dyn Crowd>) -> Over<S> {
        self.crowd = Some(crowd);
        self
    }

    /// Who plays the round of `street`, if that isn't this searcher and the strategy.
    fn crowd_in(&self, public: &PublicState<'_>, street: Street) -> Option<&dyn Crowd> {
        self.crowd.as_deref().filter(|c| c.thinks_in(public, street))
    }

    /// The same, guessing the others' hands as `guess` says.
    pub fn guessing(mut self, guess: Guess) -> Result<Over<S>, String> {
        guess.check(&self.settings, self.turn)?;
        self.guess = guess;
        Ok(self)
    }

    /// The same, playing near the strategy ([`crate::anchor`]), if `near` says so.
    pub fn staying(mut self, near: Option<Near>) -> Over<S> {
        self.near = near;
        self
    }

    /// The same, weighing more bets for its own chair than the menus have: `more` on the turn and on the river.
    pub fn offering(mut self, more: [Sizes; 2]) -> Over<S> {
        self.more = more;
        self
    }

    /// The bets of a solve of `street` for the searcher in seat `me`: the menus', and its own beside them.
    pub(crate) fn wider(&self, street: Street, me: usize) -> Wider<'_> {
        static NONE: Sizes = Sizes { bets: Vec::new(), raises: Vec::new() };
        let more = match street {
            Street::Turn => &self.more[0],
            Street::River => &self.more[1],
            _ => &NONE,
        };
        Wider { own: &*self.menus, seat: me, street, more }
    }

    /// The same, but on the river it plays near the strategy in this way, if there is one ([`Named::near_river`]).
    pub fn staying_on_the_river(mut self, near: Option<Near>) -> Over<S> {
        self.near_river = near;
        self
    }

    /// `lost`: the strategy can't follow the hand here ([`Over::is_lost`]). Then a river that holds on to it (`step=`, `anchor=`) has nothing to hold on to, and is solved as without.
    fn near_at(&self, street: Street, lost: bool) -> Option<Near> {
        self.near_river.filter(|_| street == Street::River && !lost).or(self.near)
    }

    /// Whether the file can't follow the hand to this decision, where that counts: with `unless=lost` everywhere, without it only at other stacks than the file's own.
    /// There it only checks or calls, with anything, and so does whoever is played as the file does. `known=` holds nothing back there ([`Over::keep_known`]), a river's
    /// step isn't taken from there, and the second file isn't asked.
    fn is_lost(&self, public: &PublicState<'_>) -> bool {
        self.leaves.as_ref().is_some_and(|l| (self.near.is_some_and(|n| n.rule.unless_lost) || !l.own_stacks(public)) && !l.follows(public))
    }

    /// The same searcher with `unless=odd`, to the last digit the one that name asks for. The two share what they have solved: up to the first raise of
    /// somebody else's by a size the strategy doesn't make they play alike, so of two that sit side by side only one thinks there.
    pub fn resting(&self) -> Result<Over<S>, String> {
        let near = self.near.filter(|n| n.way == Way::Known && !n.rule.unless_odd && n.rule.inside == [false; 3]).ok_or("unless=odd goes with known=, once, and not with inside=")?;
        Ok(Over { near: Some(Near { rule: Rule { unless_odd: true, ..near.rule }, ..near }), caches: Arc::clone(&self.caches), ..self.beside(None) })
    }

    /// The same searcher with `more-turn=` and `more-river=`, to the last digit the one that name asks for. The two share what they have solved before the first
    /// street with more bets, so of two that sit side by side only one thinks there.
    pub fn weighing(&self, more: [Sizes; 2]) -> Over<S> {
        Over { more, caches: Arc::clone(&self.caches), ..self.beside(None) }
    }

    /// The same searcher with `adviser=`, to the last digit the one that name asks for. The two share what they have solved: whoever is asked changes the move that is
    /// played and nothing of the thinking.
    pub fn advised_by(&self, adviser: Arc<Adviser>) -> Over<S> {
        Over { adviser: Some(adviser), caches: Arc::clone(&self.caches), ..self.beside(None) }
    }

    /// The same, its solves leaning on files ([`crate::lean`]). For a searcher that has solved nothing yet.
    pub fn leaning(mut self, lean: Arc<Lean>) -> Over<S> {
        self.lean = Some(lean);
        self
    }

    /// The files that the solve for the decision at `public` leans on, if it does.
    fn leans(&self, public: &PublicState<'_>, helper: Option<&dyn Helper>) -> Option<&Lean> {
        let lean = self.lean.as_deref().filter(|l| l.words().on_street(public.street()) && !self.is_lost(public))?;
        (!helper.is_some_and(|h| h.knows(public) || lean.words().shut_only && h.sure(public))).then_some(lean)
    }

    /// The second file that is asked for moves, if there is one.
    pub fn adviser(&self) -> Option<&Arc<Adviser>> {
        self.adviser.as_ref()
    }

    /// The mark of what this searcher remembers of a hand of `me`'s after `len` moves: its solves of `street`, or the hands at that street's start. Where its rule
    /// rests or it has weighed more bets it isn't what the one beside it remembers ([`Over::resting`], [`Over::weighing`]).
    fn mark(&self, public: &PublicState<'_>, len: usize, street: Street, me: usize, solves: bool) -> String {
        let weighed = |at: Street| street > at || solves && street == at;
        let more = !self.more[0].is_empty() && weighed(Street::Turn) || !self.more[1].is_empty() && weighed(Street::River);
        format!("{}{}", self.rested(public, len, street, me), if more { "more|" } else { "" })
    }

    fn rested(&self, public: &PublicState<'_>, len: usize, street: Street, me: usize) -> &'static str {
        if !self.near.is_some_and(|n| n.rule.unless_odd) {
            return "";
        }
        let key = format!("O{me}|{}", table_key(public, len, street));
        let had = self.caches.lock().unwrap().odd.get(&key);
        let odd = had.unwrap_or_else(|| {
            let odd = odd_seats(&*self.base, public, len).iter().enumerate().any(|(seat, &odd)| odd && seat != me);
            self.caches.lock().unwrap().odd.insert(key, odd);
            odd
        });
        if odd { "odd|" } else { "" }
    }

    /// Another searcher on the same strategy, with the same menus and reader, and the settings and the guess of `named`. Its
    /// `base` is not looked at.
    pub fn other(&self, named: &Named) -> Result<Over<S>, String> {
        if named.menu.is_some() {
            return Err("another searcher on the same strategy keeps its menu".into());
        }
        if named.many.is_some() {
            return Err("many= isn't for another searcher on the same strategy".into());
        }
        if named.adviser.is_some() {
            return Err("adviser= isn't for another searcher on the same strategy".into());
        }
        if named.lean.is_some() {
            return Err("lean= isn't for another searcher on the same strategy".into());
        }
        if named.told.is_some() {
            return Err("told= isn't for another searcher on the same strategy".into());
        }
        if named.book.is_some() {
            return Err("book= isn't for another searcher on the same strategy".into());
        }
        let other = Over::new(Arc::clone(&self.base), Arc::clone(&self.menus), named.settings.clone(), self.limit, named.turn)?;
        Over { reader: self.reader.clone(), leaves: self.leaves.clone(), near: named.near, near_river: named.near_river, more: named.more.clone(), solved: self.solved.clone(), ..other }.guessing(named.guess)
    }

    /// The searcher that this one's name would give with `words` in it, each in place of the same word or added ([`crate::gears`]). `name` is this one's own. Everything that `words`
    /// don't speak of is shared: the strategy, the menus, how moves are read, who plays where three or more are in the second file that is asked and the files that the solves lean on. If they speak of the river alone, so are the solves of the
    /// streets before it ([`Over::after`]). A river that holds on to the file (`step=`, `anchor=`) is solved on the file's own bets: `more-river=` falls away there.
    pub fn in_another_gear(self: &Arc<Self>, name: &str, words: &str) -> Result<Over<S>, String> {
        let rest = name.strip_prefix(PREFIX).ok_or("another gear is for an over: name")?;
        let (options, base) = rest.split_once('@').ok_or("over:OPTIONS@NAME")?;
        let key = |x: &str| x.split('=').next().unwrap_or(x).to_string();
        let new: Vec<&str> = words.split('&').collect();
        if let Some(bad) = new.iter().find(|x| !GEARED.contains(&key(x).as_str())) {
            return Err(format!("{bad}: another gear may change {}", GEARED.join(", ")));
        }
        let holds = new.iter().any(|x| ["step", "anchor"].contains(&key(x).as_str()));
        let kept = options.split('&').filter(|x| new.iter().all(|y| key(x) != key(y)) && !(holds && key(x) == "more-river"));
        let named = Named::parse(&format!("{}@{base}", kept.chain(new.iter().copied()).collect::<Vec<_>>().join("&")))?;
        let over = self.other(&Named { many: None, menu: None, adviser: None, lean: None, book: None, ..named })?;
        let over = Over { crowd: self.crowd.clone(), adviser: self.adviser.clone(), lean: self.lean.clone(), mine: self.mine.clone(), ..over };
        let late = new.iter().all(|x| RIVERS.contains(&key(x).as_str())) && (over.near_river.is_some() || over.near == self.near);
        Ok(if late { over.after(Street::Turn, Arc::clone(self)) } else { over })
    }

    /// The same searcher again, with nothing remembered, for looking at **one** river. With `given` its solves start from
    /// those chances of every seat's hands, not from its own reading: no guess and no blind share. Only for measuring
    /// what the guess costs ([`crate::quality::rest`]); at a table nobody knows them.
    pub fn beside(&self, given: Option<Arc<TableRanges>>) -> Over<S> {
        Over {
            base: Arc::clone(&self.base),
            menus: Arc::clone(&self.menus),
            settings: self.settings.clone(),
            // Who is given the hands guesses nothing, and needs no safeguard.
            guess: if given.is_some() { Guess::default() } else { self.guess },
            near: self.near,
            more: self.more.clone(),
            near_river: self.near_river,
            limit: self.limit,
            turn: self.turn && given.is_none(),
            leaves: self.leaves.clone().filter(|_| given.is_none()),
            reader: self.reader.clone(),
            mine: self.mine.clone(),
            told: self.told.clone(),
            crowd: self.crowd.clone().filter(|_| given.is_none()),
            adviser: self.adviser.clone().filter(|_| given.is_none()),
            lean: self.lean.clone().filter(|_| given.is_none()),
            given,
            helper: None,
            usual: None,
            first: None,
            caches: Caches::new(),
            solved: self.solved.clone(),
            asked: Default::default(),
        }
    }

    /// The same searcher again, with nothing remembered, for **one** hand of poker in which `helper` may know more about the others. Wherever it does
    /// ([`Helper::knows`]), the solve that the decision is played from starts from the other player's hands as the helper says them, without a blind share.
    /// Everywhere else it is this searcher, to the last digit. Its own hands are read by its own solves as ever, each by the one it really played from.
    pub fn helped_by(self: &Arc<Self>, helper: Arc<dyn Helper>) -> Over<S> {
        Over { helper: Some(helper), usual: Some(Arc::clone(self)), ..self.beside(None) }
    }

    /// Whether the helper knew anything at a decision of `me`'s in this hand that is searched, the one at `public` among them, or was sure of something that keeps a solve from leaning.
    fn was_helped(&self, helper: &dyn Helper, public: &PublicState<'_>, me: usize) -> bool {
        let history = public.history();
        let mine = (0..history.len()).filter(|&k| history[k].seat as usize == me && self.searches(public, history[k].street));
        let shut_only = self.lean.as_ref().is_some_and(|l| l.words().shut_only);
        mine.chain([history.len()]).any(|k| {
            let then = rebuild(&config(public), &history[..k], public.board());
            let then = PublicState::new(&then);
            helper.knows(&then) || shut_only && helper.sure(&then)
        })
    }

    /// The same, but up to `street` it plays what `first` plays, and knows its own hands by that. For two searchers that are the same up to
    /// there, so that nothing is solved twice where both are measured on one hand ([`Over::beside`]).
    pub fn after(mut self, street: Street, first: Arc<Over<S>>) -> Over<S> {
        self.first = Some((street, first));
        self
    }

    /// Reads a move of somebody else as the searcher does: by its reader, or else by [`nearest`].
    pub fn read(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        match &self.reader {
            Some(reader) => reader.probs(before, action, hands, out),
            None => nearest(&*self.base, before, action, hands, out),
        }
    }

    /// Every seat's hands as a solve of `street` for the searcher in seat `me` starts from them, the blind share included.
    pub fn guess_at(&self, public: &PublicState<'_>, street: Street, me: usize) -> Arc<TableRanges> {
        self.start_ranges(public, street, me)
    }

    /// Its settings, the blind share among them.
    pub fn settings(&self) -> &Settings {
        &self.settings
    }

    /// How it guesses the others' hands, beside [`Settings::blind`].
    pub fn guess(&self) -> Guess {
        self.guess
    }

    /// Whether it searches turns of two.
    pub fn searches_turn(&self) -> bool {
        self.turn
    }

    /// The strategy it searches on.
    pub fn base(&self) -> &Arc<S> {
        &self.base
    }

    pub fn counts(&self) -> Counts {
        let [decisions, searched, solves, left] = [0, 1, 2, 3].map(|i: usize| self.asked[i].load(Relaxed));
        Counts { decisions, searched, solves, left }
    }

    /// Whether the round of `street` is searched: two players at its start, one of them still to act for chips.
    fn searches(&self, public: &PublicState<'_>, street: Street) -> bool {
        let on = match street {
            _ if self.adviser.as_ref().is_some_and(|a| a.words().alone) => false,
            Street::River => true,
            Street::Turn => self.turn,
            Street::Flop => self.settings.live.is_some() && self.leaves.is_some(),
            Street::Preflop => false,
        };
        on
            && RoundRoot::at(public, street).is_some_and(|r| r.heads_up().is_some())
    }

    /// Every seat's weights at the start of `street`, for the searcher in seat `me`.
    fn ranges(&self, public: &PublicState<'_>, street: Street, me: usize) -> Arc<TableRanges> {
        let Some(prev) = previous(street) else {
            return Arc::new(TableRanges::uniform(public.num_players()));
        };
        let history = public.history();
        let (from, to) = (street_start(history, prev), street_start(history, street));
        let key = format!("{}R{me}|{}", self.mark(public, to, street, me, false), table_key(public, to, street));
        if let Some(r) = self.caches.lock().unwrap().ranges.get(&key) {
            return r;
        }
        let mut r = (*self.ranges(public, prev, me)).clone();
        let own_by_solve = self.searches(public, prev);
        let crowd = self.crowd_in(public, prev).map(Crowded);
        let mut state = rebuild(&config(public), &history[..from], public.board());
        for m in &history[from..to] {
            let before = PublicState::new(&state);
            let said = self.told.as_deref().filter(|_| m.seat as usize != me).map(Said);
            let model: &dyn ActionModel = match &self.reader {
                _ if own_by_solve && m.seat as usize == me => &Own(self),
                _ if crowd.is_some() && m.seat as usize == me => crowd.as_ref().expect("asked"),
                _ if said.is_some() => said.as_ref().expect("asked"),
                _ if prev == Street::Preflop && m.seat as usize == me && self.mine.is_some() => &*self.mine.as_ref().expect("asked").read,
                Some(reader) => &**reader,
                None => &Nearest(&*self.base),
            };
            if self.guess.any_raise && m.seat as usize != me {
                r.update(&before, m.action, &AnyRaise { base: &*self.base, known: model, every: self.guess.every_raise });
            } else {
                r.update(&before, m.action, model);
            }
            state.apply(m.action).expect("the public history is legal in its own table");
        }
        r.remove_cards(board_at(public.board(), street));
        let r = Arc::new(r);
        self.caches.lock().unwrap().ranges.insert(key, Arc::clone(&r));
        r
    }

    /// [`Over::start_ranges`] with the other player's hands as the helper says them.
    fn helped_ranges(&self, helper: &dyn Helper, public: &PublicState<'_>, street: Street, me: usize) -> Arc<TableRanges> {
        let usual = self.start_ranges(public, street, me);
        let start = rebuild(&config(public), &public.history()[..street_start(public.history(), street)], public.board());
        let mut all = (*usual).clone();
        for seat in pot_seats(&start).into_iter().filter(|&seat| seat != me) {
            let says = helper.hands(&start, me, seat);
            // Whoever says that no hand comes here says nothing.
            if says.iter().any(|&w| w > 0.0) {
                all.seat_mut(seat).copy_from_slice(&says);
            }
        }
        all.remove_cards(board_at(public.board(), street));
        Arc::new(all)
    }

    /// The ranges a solve starts from: small weights cut, and the blind share in every other seat's.
    fn start_ranges(&self, public: &PublicState<'_>, street: Street, me: usize) -> Arc<TableRanges> {
        if let Some(given) = &self.given {
            return Arc::clone(given);
        }
        let tracked = self.ranges(public, street, me);
        if !self.settings.guesses() && self.guess.safe.is_none() {
            return tracked;
        }
        let odd = match self.guess.blind_odd {
            Some(_) => odd_seats(&*self.base, public, street_start(public.history(), street)),
            None => Vec::new(),
        };
        let board = card_mask(board_at(public.board(), street));
        let mut mixed = (*tracked).clone();
        for seat in 0..mixed.players() {
            let w = mixed.seat_mut(seat);
            floor::prune(w, board, self.settings.prune);
            // With the safeguard the solve itself adds the hands that may be anything.
            if seat != me && self.guess.safe.is_none() {
                let share = self.guess.blind_odd.filter(|_| odd[seat]).or(self.guess.blind_at(street)).unwrap_or(self.settings.blind);
                floor::apply(w, &floor::uniform(), board, share);
            }
        }
        Arc::new(mixed)
    }

    /// The strategy's own play at a decision of a solve's tree, a row for each of these combos. A raise it makes there that the tree
    /// hasn't is played as the nearest one the tree has.
    fn file_rows(&self, tree: &StreetTree, id: usize, combos: &[usize]) -> Vec<f64> {
        rows_on_tree(&*self.base, tree, id, combos)
    }

    pub(crate) fn solve<'a>(&'a self, street: Street, menus: &dyn Offers, inputs: &Inputs<'a>, mut extras: Extras<'a>) -> Result<StreetSolve, SolveError> {
        self.asked[2].fetch_add(1, Relaxed);
        match &self.leaves {
            Some(leaves) if street != Street::River => {
                extras.live = Some(&**leaves);
                solve_street_with(&NoTables, None, &extras, menus, &self.settings, inputs, None)
            }
            _ => solve_late_street(menus, &self.settings, inputs, &extras),
        }
    }

    /// [`Over::solve`] of the round of `public` that `inputs` start, or what somebody who shares [`Solved`] got for the very same question. `extras` have nothing but
    /// what [`Over::plan`] gives them.
    fn solve_once<'a>(&'a self, public: &PublicState<'_>, menus: &Wider<'_>, inputs: &Inputs<'a>, extras: Extras<'a>) -> Result<StreetSolve, SolveError> {
        // A river near the file, one that leans on files, the safeguard and a solve against the clock hang on more than the question below says.
        let plain = extras.anchor.is_none() && extras.bar.is_none() && extras.restrict.is_none() && extras.safe.is_none() && extras.bound.deadline.is_none();
        let Some(solved) = self.solved.as_ref().filter(|_| plain) else { return self.solve(menus.street, menus, inputs, extras) };
        let start = table_key(public, inputs.start.history().len(), menus.street);
        let words = (start, menus.street, menus.more, inputs.searcher, &inputs.extras, extras.bound, self.leaves.is_some(), &self.settings);
        let mut question = format!("{words:?}").into_bytes();
        inputs.weights.iter().for_each(|w| question.extend(w.iter().flat_map(|x| x.to_le_bytes())));
        for (path, rows) in &inputs.frozen {
            question.extend(format!("{path:?}{}", rows.len()).into_bytes());
            question.extend(rows.iter().flat_map(|x| x.to_le_bytes()));
        }
        let had = solved.0.lock().unwrap().iter().rev().find(|x| x.0 == question).map(|x| Arc::clone(&x.1));
        if let Some(had) = had {
            return Ok((*had).clone());
        }
        let new = self.solve(menus.street, menus, inputs, extras)?;
        let kept = Arc::new(new.clone());
        let mut all = solved.0.lock().unwrap();
        all.push_back((question, kept));
        if all.len() > SOLVED {
            all.pop_front();
        }
        Ok(new)
    }

    /// Pluribus's way to read the others: the moves of a round this searcher searches, by one solve of the round with every size that was
    /// really bet in its tree. `ranges` are the hands at the round's start and `me` the searcher's seat. For each move of the round, with each of the
    /// 1,326 combos, how often the solve makes it; `None` for a round that isn't searched or can't be solved, or that isn't over.
    pub fn read_by_solve(&self, public: &PublicState<'_>, street: Street, ranges: &TableRanges, me: usize) -> Option<Vec<Vec<f64>>> {
        if !self.searches(public, street) || street.index() >= public.street().index() {
            return None;
        }
        let (start, end) = (street_start(public.history(), street), public.history().iter().take_while(|m| m.street <= street).count());
        let actions: Vec<Action> = public.history()[start..end].iter().map(|m| m.action).collect();
        let start_state = rebuild(&config(public), &public.history()[..start], public.board());
        let seats = pot_seats(&start_state);
        let inputs = Inputs {
            start: &start_state,
            board: board_at(public.board(), street),
            weights: [ranges.seat(seats[0]), ranges.seat(seats[1])],
            extras: extras_for(&start_state, &*self.menus, Vec::new(), &actions)?,
            frozen: Vec::new(),
            searcher: player_of(&start_state, me),
        };
        let solve = self.solve(street, &*self.menus, &inputs, Extras { bound: self.limit.bound(street, None), ..Extras::default() }).ok()?;
        let read = |k: usize| {
            let at = solve.tree.walk(&actions[..k]).ok()?;
            let node = &solve.tree.nodes[at];
            let Kind::Decision { actions: offered, player, .. } = &node.kind else { return None };
            let a = find_action(&node.state, offered, actions[k])?;
            let by_combo = |c: usize| solve.position(*player, c).map_or(0.0, |pos| solve.row(at, pos)[a] as f64);
            Some((0..NUM_COMBOS).map(by_combo).collect())
        };
        (0..actions.len()).map(read).collect()
    }

    /// [`Over::file_rows`], but a raise in the tree that was really made and that the strategy doesn't make has the chance by which it
    /// is read ([`Over::read_by`]), taken evenly from the hand's other moves.
    fn read_rows(&self, tree: &StreetTree, extras: &[Extra], id: usize, combos: &[usize]) -> Vec<f64> {
        rows_as_read(&*self.base, self.reader.as_deref().map(|r| r as _), tree, extras, id, combos)
    }

    /// `unless=odd`: the other player's raises in this round's tree that were really made and that the strategy doesn't make there
    /// ([`oddness`]; every other raise of the tree is the menu's). `None`: somebody but the searcher raised so before the round.
    fn odd_raises<'a>(&self, tree: &StreetTree, inputs: &'a Inputs<'_>) -> Option<Vec<&'a Extra>> {
        let (start, me) = (PublicState::new(inputs.start), pot_seats(inputs.start)[inputs.searcher]);
        if odd_seats(&*self.base, &start, start.history().len()).iter().enumerate().any(|(seat, &odd)| odd && seat != me) {
            return None;
        }
        let mask = card_mask(inputs.board);
        let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).map(combo_cards).collect();
        let theirs = |x: &&Extra| {
            let Some(node) = tree.walk(&x.path).ok().map(|at| &tree.nodes[at]) else { return false };
            let before = PublicState::new(&node.state);
            before.current_player() != Some(me) && oddness(&before, x.action, raises(&*self.base, &before, &hands).into_iter()) > 0
        };
        Some(inputs.extras.iter().filter(theirs).collect())
    }

    /// `known=`: takes the moves that the strategy makes more rarely than `least` out of the searcher's play ([`known_by`]). A decision that was
    /// already played stays as it was played.
    ///
    /// Where the file can't follow the hand it only checks or calls, and that says nothing about what is rare. With other stacks than those it was trained at, its
    /// silence therefore holds nothing back (`docs/research/runs/stack_sizes/README.md`, "The fault"). At its own stacks it still does, unless the name has
    /// `unless=lost`: our best bot passed its exam so.
    fn keep_known(&self, solve: &mut StreetSolve, menus: &Wider<'_>, inputs: &Inputs<'_>, least: f64, rule: Rule) {
        let silent = self.leaves.as_ref().filter(|l| rule.unless_lost || !l.own_stacks(&PublicState::new(inputs.start)));
        let Some(odd) = (if rule.unless_odd { self.odd_raises(&solve.tree, inputs) } else { Some(Vec::new()) }) else { return };
        for (id, node) in solve.tree.nodes.iter().enumerate() {
            if odd.iter().any(|x| node.path.starts_with(&x.path) && node.path.get(x.path.len()) == Some(&x.action)) {
                continue;
            }
            let Kind::Decision { player, actions, .. } = &node.kind else { continue };
            if *player != inputs.searcher || inputs.frozen.iter().any(|f| f.0 == node.path) || solve.strategy[id].is_empty() {
                continue;
            }
            if !rule.at.holds(Spot::of(&PublicState::new(&node.state))) {
                continue;
            }
            if silent.is_some_and(|l| !l.follows(&PublicState::new(&node.state))) {
                continue;
            }
            let file = self.read_rows(&solve.tree, &inputs.extras, id, &solve.combos[*player]);
            let held: Vec<bool> = actions.iter().map(|&a| rule.only.holds(a)).collect();
            let chance = self.with_the_lent(&file, &node.state, actions, &menus.only(&node.state), &solve.combos[*player]);
            known_as(&mut solve.strategy[id], &file, chance.as_ref().unwrap_or(&file), &held, least, rule.upto);
        }
    }

    /// `inside=`: what [`Over::keep_known`] would cut at a decision of the searcher's, as moves that a hand doesn't have in the solve
    /// ([`crate::solve::Bar`]). `None`: the rule rests there. It has to say the same as `keep_known`, which still runs after the solve.
    #[allow(clippy::too_many_arguments)]
    fn barred(&self, tree: &StreetTree, id: usize, combos: &[usize], me: usize, menus: &Wider<'_>, inputs: &Inputs<'_>, least: f64, rule: Rule) -> Option<Vec<bool>> {
        let node = &tree.nodes[id];
        let Kind::Decision { player, actions, .. } = &node.kind else { return None };
        let silent = self.leaves.as_ref().filter(|l| rule.unless_lost || !l.own_stacks(&PublicState::new(inputs.start)));
        if *player != me || !rule.at.holds(Spot::of(&PublicState::new(&node.state))) || silent.is_some_and(|l| !l.follows(&PublicState::new(&node.state))) {
            return None;
        }
        let file = self.read_rows(tree, &inputs.extras, id, combos);
        let chance = self.with_the_lent(&file, &node.state, actions, &menus.only(&node.state), combos).unwrap_or_else(|| file.clone());
        let k = actions.len();
        let mut out = vec![false; file.len()];
        for ((row, file), chance) in out.chunks_exact_mut(k).zip(file.chunks_exact(k)).zip(chance.chunks_exact(k)) {
            let gone: Vec<bool> = (0..k).map(|a| rule.only.holds(actions[a]) && chance[a] < least).collect();
            // As in `known_as`: a hand for which the file has no such move at all keeps everything.
            if (0..k).filter(|&a| !gone[a]).map(|a| file[a]).sum::<f64>() > 0.0 {
                row.copy_from_slice(&gone);
            }
        }
        Some(out)
    }

    /// The file's chances at a decision, `file`, with one for each of the sizes that the searcher has there and the file hasn't (`mine`): with each hand the
    /// chance by which such a bet of somebody else's is read, a mix of the file's nearest smaller and nearest larger size ([`nearest`]). Nothing is taken from the
    /// other moves for it. `None` where there is no such size.
    fn with_the_lent(&self, file: &[f64], state: &State, actions: &[Action], mine: &[Action], combos: &[usize]) -> Option<Vec<f64>> {
        if mine.is_empty() {
            return None;
        }
        let hands: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
        let (public, mut lent, mut rows) = (PublicState::new(state), vec![0.0; combos.len()], file.to_vec());
        for (at, &action) in actions.iter().enumerate().filter(|x| mine.contains(x.1)) {
            lent.fill(0.0);
            nearest(&*self.base, &public, action, &hands, &mut lent);
            for (row, &p) in rows.chunks_exact_mut(actions.len()).zip(&lent) {
                row[at] = row[at].max(p);
            }
        }
        Some(rows)
    }

    /// The solve that plays the decision at `public` and where in it that is, or `None`: the strategy plays it.
    fn plan(&self, public: &PublicState<'_>) -> Option<Plan> {
        let (me, street, history) = (public.current_player()?, public.street(), public.history());
        if !self.searches(public, street) {
            return None;
        }
        if let Some((_, first)) = self.first.as_ref().filter(|x| street <= x.0) {
            return first.plan(public);
        }
        if let (Some(helper), Some(usual)) = (&self.helper, &self.usual) {
            if !self.was_helped(&**helper, public, me) {
                return usual.plan(public);
            }
        }
        let start = street_start(history, street);
        let actions: Vec<Action> = history[start..].iter().map(|m| m.action).collect();
        let start_state = rebuild(&config(public), &history[..start], public.board());
        let seats = pot_seats(&start_state);
        let player = player_of(&start_state, me);
        let menus = self.wider(street, me);
        // The searcher's decisions of the round so far, and this one: each has the solve it was played from.
        let mine = (0..actions.len()).filter(|&k| history[start + k].seat as usize == me).chain([actions.len()]);
        let mut last: Option<Arc<StreetSolve>> = None;
        let (mut last_helped, mut last_lost, mut last_leaning) = (false, false, false);
        let mut frozen: Vec<(Vec<Action>, Vec<f32>)> = Vec::new();
        for k in mine {
            let key = format!("{}S{me}|{}", self.mark(public, start + k, street, me, true), table_key(public, start + k, street));
            let (kept, short) = {
                let c = self.caches.lock().unwrap();
                (c.solves.get(&key), c.short.get(&key).is_some())
            };
            if short {
                return None;
            }
            // What the helper knew at a decision hangs on the moves before it alone, and so does the key.
            let then = rebuild(&config(public), &history[..start + k], public.board());
            let helper = self.helper.as_deref().filter(|x| x.knows(&PublicState::new(&then)));
            let lost = self.near_river.is_some() && street == Street::River && self.is_lost(&PublicState::new(&then));
            let lean = self.leans(&PublicState::new(&then), self.helper.as_deref());
            // Thinks the round through with these bets in its tree, leaning on `lean` or not.
            let think = |lean: Option<&Lean>, extras: Vec<Extra>| -> Result<StreetSolve, SolveError> {
                let frozen = if self.guess.own_tiny { with_the_tiny(&start_state, &menus, &extras, &actions, &frozen) } else { frozen.clone() };
                let mut ranges = helper.map_or_else(|| self.start_ranges(public, street, me), |x| self.helped_ranges(x, public, street, me));
                let them = seats[1 - player];
                let lean = lean.and_then(|l| Some((l, l.hands(&PublicState::new(&start_state), them)?)));
                let by_hand = lean.as_ref().is_some_and(|l| l.0.words().ends_at(street) == Later::Hand);
                if let Some((lean, hands)) = lean.as_ref().filter(|_| !by_hand) {
                    let mixed = lean.mixed(ranges.seat(them), hands, street);
                    Arc::make_mut(&mut ranges).seat_mut(them).copy_from_slice(&mixed);
                }
                let inputs = Inputs {
                    start: &start_state,
                    board: board_at(public.board(), street),
                    weights: [ranges.seat(seats[0]), ranges.seat(seats[1])],
                    extras,
                    frozen,
                    searcher: player,
                };
                let mut bounded = Extras { bound: self.limit.bound(street, None), ..Extras::default() };
                let (every, file) = ((0..NUM_COMBOS).collect::<Vec<usize>>(), |t: &StreetTree, id: usize, c: &[usize]| self.file_rows(t, id, c));
                if let Some(share) = self.guess.safe.filter(|_| self.given.is_none()) {
                    bounded.safe = Some(Safe { share, file: &file });
                    bounded.keep[1 - player] = Some(&every);
                }
                let read = |t: &StreetTree, id: usize, c: &[usize]| self.read_rows(t, &inputs.extras, id, c);
                bounded.anchor = self.near_at(street, lost).filter(|n| n.way != Way::Known).map(|near| {
                    let heat = near.chips(start_state.pot() as f64, start_state.big_blind() as f64);
                    Anchor { way: near.way, heat, floor: near.floor, file: &read }
                });
                let theirs = OnceLock::new();
                let leaned = |t: &StreetTree, id: usize, c: &[usize]| {
                    let (lean, hands) = lean.as_ref()?;
                    if !matches!(&t.nodes[id].kind, Kind::Decision { player: p, .. } if *p != player) {
                        return None;
                    }
                    let rows: &Vec<Vec<f64>> = theirs.get_or_init(|| lean.rows(t, &inputs.extras, 1 - player, c, hands));
                    Some((lean.words().share_at(street), rows[id].clone()))
                };
                let later = lean.as_ref().map(|l| l.0.later()).unwrap_or_default();
                let alone = lean.as_ref().filter(|l| l.0.words().picks_at(street).is_some()).map(|(l, hands)| l.alone(hands)).unwrap_or_default();
                let by_end = |t: &StreetTree, id: usize, c: &[usize]| {
                    let (lean, hands) = lean.as_ref().expect("only a solve that leans asks");
                    let rows: &Vec<Vec<f64>> = theirs.get_or_init(|| lean.rows(t, &inputs.extras, 1 - player, c, hands));
                    rows[id].clone()
                };
                let there = |t: &StreetTree, c: &[usize]| {
                    let (lean, hands) = lean.as_ref().expect("only a solve that leans asks");
                    lean.there(t, &inputs.extras, 1 - player, c, hands)
                };
                if let Some((lean, _)) = lean.as_ref().filter(|_| by_hand) {
                    // The free player keeps today's guess of his hands, and the files bring their own, which may be others.
                    bounded.beside = Some(Beside { player: 1 - player, chance: lean.words().share_at(street), files: &later, there: &there });
                    bounded.keep[1 - player] = Some(&every);
                } else if let Some((lean, _)) = &lean {
                    bounded.restrict = Some(&leaned);
                    let ends = lean.words().ends_at(street);
                    let files = (ends == Later::Files).then_some((&later[..], &by_end as _));
                    bounded.ends = Some(Ends { player: 1 - player, chance: lean.words().share_at(street), files }).filter(|_| ends != Later::Free);
                    bounded.choose = lean.words().picks_at(street).map(|least| Choose { player, least, all_in: false, hands: &alone });
                }
                // The brake inside the solve ([`Rule::inside`]).
                let known = self.near_at(street, lost).filter(|n| n.way == Way::Known && n.rule.is_inside(street));
                let least = lean.as_ref().and_then(|l| l.0.words().known).or(known.map(|n| n.floor)).unwrap_or(0.0);
                let bar = |t: &StreetTree, id: usize, c: &[usize]| self.barred(t, id, c, player, &menus, &inputs, least, known.expect("asked").rule);
                if known.is_some() && least > 0.0 {
                    bounded.bar = Some(&bar);
                }
                let mut s = self.solve_once(public, &menus, &inputs, bounded)?;
                if let Some(Near { floor, rule, .. }) = self.near_at(street, lost).filter(|n| n.way == Way::Known) {
                    // A leaning solve may have a brake of its own, or none.
                    let floor = lean.as_ref().and_then(|l| l.0.words().known).unwrap_or(floor);
                    if floor > 0.0 {
                        self.keep_known(&mut s, &menus, &inputs, floor, rule);
                    }
                }
                if let Some((lean, _)) = lean.as_ref().filter(|l| l.0.words().least_at(street) > 0.0) {
                    without_rare(&mut s, player, lean.words().least_at(street), &inputs.frozen);
                }
                Ok(s)
            };
            let fresh = kept.is_none();
            let mut solve = match (kept, &last) {
                (Some(s), _) => s,
                (None, Some(s)) if helper.is_some() == last_helped && lost == last_lost && lean.is_some() == last_leaning && s.tree.walk(&actions[..k]).is_ok() => Arc::clone(s),
                _ => {
                    let extras: Vec<Extra> = last.as_ref().map(|s| s.extras.clone()).unwrap_or_default();
                    match think(lean, extras_for(&start_state, &menus, extras, &actions[..k])?) {
                        Ok(s) => Arc::new(s),
                        // Cut short, or a round that can't be solved (after a move of ours of a size the solve doesn't have, its earlier play no
                        // longer fits the tree). The strategy plays the rest of the round, and nobody tries again for the next hand asked.
                        Err(_) => {
                            self.caches.lock().unwrap().short.insert(key, true);
                            return None;
                        }
                    }
                }
            };
            if fresh && lean.is_some_and(|l| l.words().blank) {
                let at = solve.tree.walk(&actions[..k]).ok().filter(|&at| says_nothing(&solve, at).next().is_some());
                if let Some((at, today)) = at.and_then(|at| Some((at, think(None, solve.extras.clone()).ok()?))) {
                    solve = Arc::new(answered(&solve, at, &today));
                }
            }
            self.caches.lock().unwrap().solves.insert(key, Arc::clone(&solve));
            if k < actions.len() {
                let node = solve.tree.walk(&actions[..k]).ok()?;
                frozen.push((solve.tree.nodes[node].path.clone(), solve.strategy[node].clone()));
            }
            (last, last_helped, last_lost, last_leaning) = (Some(solve), helper.is_some(), lost, lean.is_some());
        }
        let solve = last?;
        let node = solve.tree.walk(&actions).ok()?;
        let mine = matches!(&solve.tree.nodes[node].kind, Kind::Decision { player: p, .. } if *p == player);
        mine.then_some(Plan { solve, node, player })
    }
}

/// `lean-least=`: takes the moves out of `player`'s play that a hand makes more rarely than `least`, and never the one that it makes the most. A decision that was already played stays as it was
/// played, and a hand about which the solve says nothing keeps every move.
fn without_rare(solve: &mut StreetSolve, player: usize, least: f64, frozen: &[(Vec<Action>, Vec<f32>)]) {
    for (node, rows) in solve.tree.nodes.iter().zip(&mut solve.strategy) {
        let Kind::Decision { player: p, actions, .. } = &node.kind else { continue };
        if *p != player || rows.is_empty() || frozen.iter().any(|f| f.0 == node.path) {
            continue;
        }
        for row in rows.chunks_exact_mut(actions.len()) {
            let top = row.iter().copied().fold(0.0, f32::max);
            if row.iter().all(|&x| x == top) {
                continue;
            }
            row.iter_mut().filter(|x| (**x as f64) < least && **x < top).for_each(|x| *x = 0.0);
            let left: f32 = row.iter().sum();
            row.iter_mut().for_each(|x| *x /= left);
        }
    }
}

/// The hands (their places) about which a solve says nothing at the decision `at`: every move has the very same chance, because nobody whom the solve expects comes there against them, and so it never
/// found one better than another.
fn says_nothing(solve: &StreetSolve, at: usize) -> impl Iterator<Item = usize> + '_ {
    let Kind::Decision { actions, .. } = &solve.tree.nodes[at].kind else { unreachable!("asked at a decision") };
    let k = actions.len();
    solve.strategy[at].chunks_exact(k).enumerate().filter(move |(_, row)| k > 1 && row.iter().all(|x| *x == row[0])).map(|x| x.0)
}

/// `lean-blank=today`: the solve with the answers of `today`, the same round thought through without leaning, for the hands about which it says nothing at the decision `at`.
fn answered(solve: &StreetSolve, at: usize, today: &StreetSolve) -> StreetSolve {
    let mut out = solve.clone();
    let node = &solve.tree.nodes[at];
    let (Kind::Decision { player, actions, .. }, Ok(there)) = (&node.kind, today.tree.walk(&node.path)) else { return out };
    for pos in says_nothing(solve, at) {
        let Some(same) = today.position(*player, solve.combos[*player][pos]) else { continue };
        for rows in std::iter::once(&mut out.strategy).chain(&mut out.chosen) {
            rows[at][pos * actions.len()..][..actions.len()].copy_from_slice(today.row(there, same));
        }
    }
    out
}

/// What is played, with the second file asked ([`crate::adviser`]).
impl<S: Strategy + Send + Sync + ?Sized> Over<S> {
    /// The adviser, if it is asked at the decision at `public`: one that is searched, or with `adviser-many=` one of a round that began with three or more in, that our file can
    /// follow, and where nobody knows the others' hands better.
    fn asks(&self, public: &PublicState<'_>) -> Option<&Adviser> {
        self.would_ask(public).filter(|a| !(a.words().shut_only && self.council_is_open(public)))
    }

    /// The same without the word `adviser-when=shut`.
    fn would_ask(&self, public: &PublicState<'_>) -> Option<&Adviser> {
        let adviser = self.adviser.as_deref().filter(|a| a.on(public.street()))?;
        let three_in = || RoundRoot::at(public, public.street()).is_some_and(|round| round.seats.len() > 2);
        let here = match adviser.words().many {
            _ if public.street() == Street::Preflop => adviser.words().before.asks(public),
            Many::Off => self.searches(public, public.street()),
            Many::On => self.searches(public, public.street()) || three_in(),
            Many::Only => three_in(),
        };
        if !here {
            return None;
        }
        (!self.is_lost(public) && !self.helper.as_ref().is_some_and(|h| h.knows(public))).then_some(adviser)
    }

    fn council_is_open(&self, public: &PublicState<'_>) -> bool {
        self.helper.as_ref().is_some_and(|h| h.sure(public))
    }

    /// The bets that this searcher alone has at `public`, and that neither file knows.
    fn new_sizes(&self, public: &PublicState<'_>) -> Vec<Action> {
        let wider = self.wider(public.street(), public.current_player().expect("our turn"));
        if wider.more.is_empty() {
            return vec![];
        }
        wider.only(&rebuild(&config(public), public.history(), public.board()))
    }

    /// What the thinking plays with this hand, or the strategy where it has nothing to say. `true`: from a solve.
    fn thinks(&self, plan: Option<&Plan>, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) -> bool {
        if plan.is_some_and(|plan| plan_probs(plan, public, hole, out)) {
            return true;
        }
        out.clear();
        self.unsolved(public, hole, out);
        false
    }

    /// The same with the adviser in it: [`Over::thinks`] into `out`, but from an agreed move on that the solve knows nothing about the strategy for the rest of the round, and
    /// then the move that both files agree on, if there is one.
    fn plays(&self, adviser: &Adviser, public: &PublicState<'_>, plan: Option<&Plan>, hole: [Card; 2], out: &mut ActionProbs) -> bool {
        // Without a solve the strategy plays anyway, whatever the hand did before.
        let strayed = plan.is_some() && self.strayed(adviser, public, hole);
        let mut solved = self.thinks(plan.filter(|_| !strayed), public, hole, out);
        if let Some(action) = adviser.says(public, hole, out, &self.new_sizes(public)) {
            out.clear();
            out.push(action, 1.0);
            solved = true;
        }
        solved
    }

    /// Whether an earlier move of ours in this round was an agreed one that the thinking makes in less than [`adviser::KNOWN`] with this hand.
    fn strayed(&self, adviser: &Adviser, public: &PublicState<'_>, hole: [Card; 2]) -> bool {
        let (Some(me), history, street) = (public.current_player(), public.history(), public.street()) else { return false };
        let mut probs = ActionProbs::new();
        // In their order: at the first such move the thinking still knew the hand, and that one settles it.
        (street_start(history, street)..history.len()).filter(|&k| history[k].seat as usize == me).any(|k| {
            let state = rebuild(&config(public), &history[..k], public.board());
            let before = PublicState::new(&state);
            probs.clear();
            self.thinks(self.plan(&before).as_ref(), &before, hole, &mut probs);
            if probs.prob(history[k].action) >= adviser::KNOWN || self.asks(&before).is_none() {
                return false;
            }
            adviser.says(&before, hole, &probs, &self.new_sizes(&before)) == Some(history[k].action)
        })
    }
}

/// The play of `base` at a decision of a solve's tree, a row for each of these combos. A raise it makes there that the tree hasn't is played as the nearest one the tree has.
fn rows_on_tree<S: Strategy + ?Sized>(base: &S, tree: &StreetTree, id: usize, combos: &[usize]) -> Vec<f64> {
    let node = &tree.nodes[id];
    let Kind::Decision { actions, .. } = &node.kind else { unreachable!("asked at a decision") };
    let public = PublicState::new(&node.state);
    let mut rows = vec![0.0; combos.len() * actions.len()];
    let mut probs = ActionProbs::new();
    for (&c, row) in combos.iter().zip(rows.chunks_exact_mut(actions.len())) {
        probs.clear();
        base.action_probs(&public, combo_cards(c), &mut probs);
        on_tree(&probs, actions, row);
    }
    rows
}

/// [`rows_on_tree`], but a raise in the tree that was really made (`extras`) and that `base` doesn't make has the chance by which it is read, by `reader` or else by [`nearest`],
/// taken evenly from the hand's other moves.
pub(crate) fn rows_as_read<S: Strategy + ?Sized>(base: &S, reader: Option<&dyn ActionModel>, tree: &StreetTree, extras: &[Extra], id: usize, combos: &[usize]) -> Vec<f64> {
    let mut rows = rows_on_tree(base, tree, id, combos);
    let node = &tree.nodes[id];
    let Kind::Decision { actions, .. } = &node.kind else { unreachable!("asked at a decision") };
    let hands: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
    let (public, mut chance) = (PublicState::new(&node.state), vec![0.0; combos.len()]);
    for extra in extras.iter().filter(|e| e.path == node.path) {
        let Some(at) = actions.iter().position(|a| *a == extra.action) else { continue };
        if rows.iter().skip(at).step_by(actions.len()).any(|&p| p > 0.0) {
            continue;
        }
        match reader {
            Some(reader) => reader.probs(&public, extra.action, &hands, &mut chance),
            None => nearest(base, &public, extra.action, &hands, &mut chance),
        }
        for (row, &p) in rows.chunks_exact_mut(actions.len()).zip(&chance) {
            row.iter_mut().for_each(|x| *x *= 1.0 - p);
            row[at] = p;
        }
    }
    rows
}

/// Whether `action` at `state` is a first bet of a seventh of the pot at most: the one-blind question stands where the bot checks ([`crate::ask`]).
fn stood_for_a_check(state: &State, action: Action) -> bool {
    matches!(action, Action::RaiseTo(x) if state.max_bet() == 0 && x * 7 <= state.pot())
}

/// Where the check is among a solve's `actions`, if `action` stands for it and isn't among them itself.
fn check_for(state: &State, actions: &[Action], action: Action) -> Option<usize> {
    let known = !stood_for_a_check(state, action) || find_action(state, actions, action).is_some();
    actions.iter().position(|&a| a == Action::Check).filter(|_| !known)
}

/// The searcher's earlier decisions of the round, on the tree with `extras`: where it made a tiny bet that its solve didn't have, `actions` say, the hands that it
/// checked there have made it, all of them, because whether it bets hangs on nobody's cards.
fn with_the_tiny(start: &State, menus: &dyn Offers, extras: &[Extra], actions: &[Action], frozen: &[(Vec<Action>, Vec<f32>)]) -> Vec<(Vec<Action>, Vec<f32>)> {
    let (new, old) = (StreetTree::build(start, menus, extras), StreetTree::build(start, menus, &[]));
    let fit = |(path, rows): &(Vec<Action>, Vec<f32>)| {
        let kept = || (path.clone(), rows.clone());
        // Only the round's first bet can be one, so the solve that this row is from had the plain tree up to here.
        let (Ok(a), Ok(b)) = (old.walk(path), new.walk(path)) else { return kept() };
        let (Kind::Decision { actions: had, .. }, Kind::Decision { actions: has, .. }) = (&old.nodes[a].kind, &new.nodes[b].kind) else { return kept() };
        let Some(check) = actions.get(path.len()).and_then(|&x| check_for(&old.nodes[a].state, had, x)) else { return kept() };
        if rows.len() % had.len() != 0 {
            return kept();
        }
        let from: Vec<Option<usize>> = has.iter().map(|x| if *x == Action::Check { None } else { Some(had.iter().position(|y| y == x).unwrap_or(check)) }).collect();
        (path.clone(), rows.chunks_exact(had.len()).flat_map(|row| from.iter().map(|k| k.map_or(0.0, |k| row[k]))).collect())
    };
    frozen.iter().map(fit).collect()
}

/// A solve whose leaf values are worked out on the spot reads no leaf tables, so it asks for no place in them.
struct NoTables;

impl LeafBlueprint for NoTables {
    fn leaf_bucket(&self, _: [Card; 2], _: &[Card]) -> u64 {
        0
    }

    fn leaf_node(&self, _: &PublicState<'_>) -> Option<u32> {
        None
    }
}

/// The searcher's own moves in a round it searched, read by the solves it played them from.
struct Own<'a, S: ?Sized>(&'a Over<S>);

impl<S: Strategy + Send + Sync + ?Sized> ActionModel for Own<'_, S> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let Some(plan) = self.0.plan(before) else {
            return match &self.0.reader {
                Some(reader) => reader.probs(before, action, hands, out),
                None => nearest(&*self.0.base, before, action, hands, out),
            };
        };
        let node = &plan.solve.tree.nodes[plan.node];
        let Kind::Decision { actions, .. } = &node.kind else { unreachable!("a plan is at a decision") };
        let tiny = || self.0.guess.own_tiny.then(|| check_for(&node.state, actions, action)).flatten();
        let at = find_action(&node.state, actions, action).or_else(tiny);
        for (hand, slot) in hands.iter().zip(out.iter_mut()) {
            let row = plan.solve.position(plan.player, combo_index(hand[0], hand[1])).map(|pos| plan.solve.row(plan.node, pos));
            *slot = at.and_then(|a| row.map(|r| r[a] as f64)).unwrap_or(0.0);
        }
    }
}

/// Its own moves in a round that the crowd played for it.
struct Crowded<'a>(&'a dyn Crowd);

impl ActionModel for Crowded<'_> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.action_prob_for_range(before, action, hands, out)
    }
}

/// Moves read by [`nearest`].
struct Nearest<'a, S: ?Sized>(&'a S);

impl<S: Strategy + ?Sized> ActionModel for Nearest<'_, S> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        nearest(self.0, before, action, hands, out)
    }
}

/// A strategy's own chances, for reading the moves it really made.
struct Said<'a>(&'a (dyn Strategy + Send + Sync));

impl ActionModel for Said<'_> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.action_prob_for_range(before, action, hands, out)
    }
}

/// The sizes `base` raises to at `before` with any of `hands`, as moves.
pub fn raises<S: Strategy + ?Sized>(base: &S, before: &PublicState<'_>, hands: &[[Card; 2]]) -> Vec<Action> {
    let mut sizes: BTreeSet<Chips> = BTreeSet::new();
    let mut probs = ActionProbs::new();
    for hand in hands {
        probs.clear();
        base.action_probs(before, *hand, &mut probs);
        sizes.extend(probs.as_slice().iter().filter(|x| x.1 > 0.0).filter_map(|x| match x.0 {
            Action::RaiseTo(to) => Some(to),
            _ => None,
        }));
    }
    sizes.into_iter().map(Action::RaiseTo).collect()
}

/// For each seat, whether one of its raises among the first `to` moves was of a size `base` doesn't know there
/// ([`oddness`]: more than 10% off every size it makes with some hand).
fn odd_seats<S: Strategy + ?Sized>(base: &S, public: &PublicState<'_>, to: usize) -> Vec<bool> {
    let mut odd = vec![false; public.num_players()];
    let mut state = rebuild(&config(public), &[], public.board());
    for m in &public.history()[..to] {
        let seat = m.seat as usize;
        if matches!(m.action, Action::RaiseTo(_)) && !odd[seat] {
            let before = PublicState::new(&state);
            let mask = card_mask(before.board());
            let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).map(combo_cards).collect();
            odd[seat] = oddness(&before, m.action, raises(base, &before, &hands).into_iter()) > 0;
        }
        state.apply(m.action).expect("the public history is legal in its own table");
    }
    odd
}

/// Moves read by `known`, but a raise of a size `base` doesn't make there ([`oddness`]) only as a raise: with each hand the
/// chance that `base` raises at all.
struct AnyRaise<'a, S: ?Sized> {
    base: &'a S,
    known: &'a dyn ActionModel,
    /// A raise of a size it does make is read as only a raise too.
    every: bool,
}

impl<S: Strategy + ?Sized> ActionModel for AnyRaise<'_, S> {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        if matches!(action, Action::RaiseTo(_)) && (self.every || oddness(before, action, raises(self.base, before, hands).into_iter()) > 0) {
            let mut probs = ActionProbs::new();
            for (hand, slot) in hands.iter().zip(out.iter_mut()) {
                probs.clear();
                self.base.action_probs(before, *hand, &mut probs);
                *slot = probs.as_slice().iter().filter(|x| matches!(x.0, Action::RaiseTo(_))).map(|x| x.1).sum();
            }
            // Where it never raises, there is nothing to read in that either.
            if out.iter().any(|&p| p > 0.0) {
                return;
            }
        }
        self.known.probs(before, action, hands, out)
    }
}

/// The chance that `base` makes this move with each of `hands`. If it never does and the move is a raise, the raise is read as a
/// mix of the nearest smaller and the nearest larger one it does make here, by the pseudo-harmonic rule on their
/// sizes as shares of the pot. Beyond its smallest or its largest, that one alone.
pub fn nearest<S: Strategy + ?Sized>(base: &S, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
    base.action_prob_for_range(before, action, hands, out);
    let Action::RaiseTo(to) = action else { return };
    if out.iter().any(|&p| p > 0.0) {
        return;
    }
    let mut plays: Vec<ActionProbs> = Vec::with_capacity(hands.len());
    let mut sizes: BTreeSet<Chips> = BTreeSet::new();
    for hand in hands {
        let mut p = ActionProbs::new();
        base.action_probs(before, *hand, &mut p);
        sizes.extend(p.as_slice().iter().filter(|&&(_, x)| x > 0.0).filter_map(|&(a, _)| match a {
            Action::RaiseTo(size) => Some(size),
            _ => None,
        }));
        plays.push(p);
    }
    let (below, above) = (sizes.range(..to).next_back().copied(), sizes.range(to..).next().copied());
    let (small, large, w) = match (below, above) {
        (Some(a), Some(b)) => (a, b, small_share(before, a, b, to)),
        (Some(a), None) | (None, Some(a)) => (a, a, 1.0),
        (None, None) => return,
    };
    for (p, slot) in plays.iter().zip(out.iter_mut()) {
        *slot = w * p.prob(Action::RaiseTo(small)) + (1.0 - w) * p.prob(Action::RaiseTo(large));
    }
}

/// The share of the smaller size `a` in a raise to `x` between `a` and `b`: (B - X)(1 + A) / ((B - A)(1 + X)), each size
/// as what it adds to a call, over the pot after the call.
fn small_share(before: &PublicState<'_>, a: Chips, b: Chips, x: Chips) -> f64 {
    let seat = before.current_player().expect("someone is to act");
    let call = before.max_bet();
    let pot = (before.pot() + call - before.bets()[seat]) as f64;
    let [a, b, x] = [a, b, x].map(|size| (size - call) as f64 / pot);
    ((b - x) * (1.0 + a) / ((b - a) * (1.0 + x))).clamp(0.0, 1.0)
}

/// One solve answers for every hand, so it is looked for once.
impl<S: Strategy + Send + Sync + ?Sized> Moves for Over<S> {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        if let Some(crowd) = self.crowd_in(public, public.street()) {
            return by_hand(hands, weights, &mut |hand, out| crowd.action_probs(public, hand, out));
        }
        let plan = self.plan(public);
        if let Some(adviser) = self.asks(public) {
            return by_hand(hands, weights, &mut |hand, out| {
                self.plays(adviser, public, plan.as_ref(), hand, out);
            });
        }
        by_hand(hands, weights, &mut |hand, out| {
            if !plan.as_ref().is_some_and(|plan| plan_probs(plan, public, hand, out)) {
                out.clear();
                self.unsolved(public, hand, out);
            }
        })
    }
}

impl<S: Strategy + Send + Sync + ?Sized> Strategy for Over<S> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.asked[0].fetch_add(1, Relaxed);
        if let Some(crowd) = self.crowd_in(public, public.street()) {
            return crowd.action_probs(public, hole, out);
        }
        if self.would_ask(public).is_some_and(|a| a.words().shut_only) {
            adviser::count(self.council_is_open(public));
        }
        if let Some(adviser) = self.asks(public) {
            out.clear();
            let solved = self.plays(adviser, public, self.plan(public).as_ref(), hole, out);
            if solved || self.searches(public, public.street()) {
                self.asked[if solved { 1 } else { 3 }].fetch_add(1, Relaxed);
            }
            return;
        }
        if self.plan(public).is_some_and(|plan| plan_probs(&plan, public, hole, out)) {
            self.asked[1].fetch_add(1, Relaxed);
            return;
        }
        if self.searches(public, public.street()) {
            self.asked[3].fetch_add(1, Relaxed);
        }
        out.clear();
        self.unsolved(public, hole, out)
    }

    /// One solve answers for every hand. A hand it left out is the strategy's, as in play.
    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        if let Some(crowd) = self.crowd_in(public, public.street()) {
            return crowd.action_prob_for_range(public, action, hands, out);
        }
        // With an adviser every hand is asked by itself, thousands of play-outs for each.
        if let Some(adviser) = self.asks(public) {
            let (plan, mut probs) = (self.plan(public), ActionProbs::new());
            for (hand, slot) in hands.iter().zip(out.iter_mut()) {
                probs.clear();
                self.plays(adviser, public, plan.as_ref(), *hand, &mut probs);
                *slot = probs.prob(action);
            }
            return;
        }
        let Some(plan) = self.plan(public) else {
            return self.unsolved_for(public, action, hands, out);
        };
        let mut probs = ActionProbs::new();
        let mut left: Vec<usize> = Vec::new();
        for (i, hand) in hands.iter().enumerate() {
            probs.clear();
            if plan_probs(&plan, public, *hand, &mut probs) {
                out[i] = probs.prob(action);
            } else {
                left.push(i);
            }
        }
        if !left.is_empty() {
            let hs: Vec<[Card; 2]> = left.iter().map(|&i| hands[i]).collect();
            let mut p = vec![0.0; hs.len()];
            self.unsolved_for(public, action, &hs, &mut p);
            for (&i, x) in left.iter().zip(p) {
                out[i] = x;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_name_says_what_is_searched_and_on_what() {
        let n = Named::parse("streets=turn+river&iters=100/500&blind=0.2&menu=six-lean@plcp:B?tables=D&x=1").unwrap();
        assert_eq!((n.turn, n.menu.as_deref(), n.base.as_str()), (true, Some("six-lean"), "plcp:B?tables=D&x=1"));
        assert_eq!((n.settings.turn_iterations, n.settings.river_iterations, n.settings.blind), (100, 500, 0.2));
        let n = Named::parse("streets=river@call").unwrap();
        let stops = |x: &str| Named::parse(&format!("streets=flop+turn+river&live=98/16/s60&{x}@call")).map(|n| (n.settings.flop_target, n.settings.turn_target, n.settings.flop_iterations, n.settings.turn_iterations));
        assert_eq!(stops("stop=0.004&iters=500/600/700"), Ok((0.004, 0.004, 500, 600)));
        assert_eq!(stops("stop=0.004/0.01"), Ok((0.004, 0.01, 400, 300)));
        assert!(["stop=0", "stop=1", "stop=x", "stop=0.1/", "iters=1/2/3/4", "iters=0/2/3"].iter().all(|x| stops(x).is_err()));
        let gate = SixSettings::gate().two;
        assert_eq!((n.turn, n.menu, n.guess), (false, None, Guess::default()));
        assert_eq!((n.settings.turn_iterations, n.settings.river_iterations, n.settings.blind), (gate.turn_iterations, gate.river_iterations, 0.0));
        let n = Named::parse("streets=river&blind=0.1/0.4&odd=raise@call").unwrap();
        assert_eq!((n.settings.blind, n.guess), (0.1, Guess { any_raise: true, blind_odd: Some(0.4), ..Guess::default() }));
        let n = Named::parse("streets=river&safe=0.5@call").unwrap();
        assert_eq!((n.settings.blind, n.guess), (0.0, Guess { safe: Some(0.5), ..Guess::default() }));
        let late = |x: &str| Named::parse(&format!("{x}@call")).map(|n| (n.settings.blind, n.guess.blind_late));
        assert_eq!(late("streets=river&blind=0.2&blind-river=0.35"), Ok((0.2, [None, Some(0.35)])));
        assert_eq!(late("streets=turn+river&blind-river=0.35&blind-turn=0.25&blind=0.2"), Ok((0.2, [Some(0.25), Some(0.35)])));
        for bad in ["blind-river=0.35", "blind=0.2&blind-river=1", "blind=0.2&blind-river=x", "blind=0.2&blind-turn=0.3", "blind=0.2/0.4&blind-river=0.3", "safe=0.5&blind-river=0.3"] {
            assert!(late(&format!("streets=river&{bad}")).is_err(), "{bad}");
        }
        for bad in ["blind=0.1/2", "blind=0/0.4", "blind=0.1/", "odd=size", "safe=0", "safe=1", "safe=x", "safe=0.5&blind=0.2"] {
            assert!(Named::parse(&format!("streets=river&{bad}@call")).is_err(), "{bad}");
        }
        assert!(Named::parse("streets=turn+river&safe=0.5@call").is_err());
        let asks = Named::parse("streets=none&adviser=a.bps?tables=c&adviser-before=raised&adviser-streets=none@call").unwrap();
        assert!(asks.adviser.as_ref().is_some_and(|words| words.alone && words.before == Before::Raised) && !asks.flop && !asks.turn);
        assert!(!Named::parse("streets=river&adviser=a.bps?tables=c&adviser-before=raised@call").unwrap().adviser.unwrap().alone);
        for bad in ["", "&adviser=a.bps?tables=c", "&adviser=a.bps?tables=c&adviser-before=on&lean=0.5", "&adviser=a.bps?tables=c&adviser-many=only&known=0.01"] {
            assert!(Named::parse(&format!("streets=none{bad}@call")).is_err(), "{bad}");
        }
        for bad in ["streets=river", "@call", "blind=0.2@call", "streets=flop+river@call", "streets=river&streets=river@call", "streets=river&iters=100@call",
                    "streets=river&iters=0/100@call", "streets=river&blind=2@call", "streets=river&leaf=x@call"] {
            assert!(Named::parse(bad).is_err(), "{bad}");
        }
    }

    #[test]
    fn near_the_file_is_told_by_name() {
        let near = |x: &str| Named::parse(&format!("streets=river&{x}@call")).map(|n| n.near);
        assert_eq!(near("blind=0.2"), Ok(None));
        assert_eq!(near("step=0.5&blind=0.2"), Ok(Some(Near { way: Way::Step, heat: 0.5, of_pot: false, floor: 0.01, rule: Rule::default() })));
        assert_eq!(near("anchor=5%&floor=0.002"), Ok(Some(Near { way: Way::Solve, heat: 0.05, of_pot: true, floor: 0.002, rule: Rule::default() })));
        assert_eq!(near("known=0.01&blind=0.2"), Ok(Some(Near { way: Way::Known, heat: 0.0, of_pot: false, floor: 0.01, rule: Rule::default() })));
        let rule = |x: &str| near(x).map(|n| n.unwrap().rule);
        assert_eq!(rule("known=0.01&only=raises"), Ok(Rule { only: Only::Raises, ..Rule::default() }));
        assert_eq!(rule("upto=0.05&only=rest&known=0.01"), Ok(Rule { only: Only::Rest, upto: 0.05, ..Rule::default() }));
        assert_eq!(rule("known=0.01&unless=odd"), Ok(Rule { unless_odd: true, ..Rule::default() }));
        assert_eq!(rule("inside=river&known=0.01&only=raises"), Ok(Rule { inside: [false, false, true], only: Only::Raises, ..Rule::default() }));
        for bad in ["inside=river", "known=0.01&inside=yes", "known=0.01&inside=river+turn", "known=0.01&inside=turn+river", "known=0.01&inside=flop", "known=0.01&inside=river&unless=odd", "known=0.01&inside=river&upto=0.05", "known=0.01&inside=river&safe=0.5"] {
            assert!(near(bad).is_err(), "{bad}");
        }
        for good in ["river", "turn", "turn+river"] {
            assert!(Named::parse(&format!("streets=turn+river&known=0.01&inside={good}@call")).is_ok(), "{good}");
        }
        assert!(Named::parse("streets=turn+river&known=0.01&inside=flop+turn+river@call").is_err());
        assert!(Named::parse("streets=turn+river&known=0.01&inside=river@call").is_ok() && Named::parse("streets=turn+river&known=0.01&anchor=4&inside=river@call").is_err());
        let at = rule("known=0.01&at=lead+raised").unwrap().at;
        assert_eq!(Spot::ALL.map(|s| at.holds(s)), [true, false, false, false, false, true]);
        let guarded = Named::parse("streets=river&known=0.01&safe=0.5@call").unwrap();
        assert_eq!((guarded.guess.safe, guarded.near), (Some(0.5), near("known=0.01").unwrap()));
        for bad in ["only=raises", "upto=0.1", "step=1&only=rest", "known=0.01&only=calls", "unless=odd", "known=0.01&unless=even", "at=lead", "known=0.01&at=first", "known=0.01&at=", "known=0.01&upto=0", "known=0.01&upto=1", "known=0", "known=1", "known=0.01&step=1", "known=0.01&floor=0.01", "step=0", "step=1&anchor=1", "anchor=x", "floor=0.01", "step=1&floor=0", "step=1&safe=0.5"] {
            assert!(near(bad).is_err(), "{bad}");
        }
        // Beside `known=` it is the river's alone, and `floor=` is its own.
        let two = Named::parse("streets=turn+river&known=0.01&anchor=4&floor=0.0001@call").unwrap();
        assert_eq!((two.near, two.near_river), (near("known=0.01").unwrap(), near("anchor=4&floor=0.0001").unwrap()));
        for bad in ["streets=river&known=0.01&anchor=4@call", "streets=turn+river&known=0.01&anchor=4&step=1@call", "streets=turn+river&known=0.01&floor=0.1@call"] {
            assert!(Named::parse(bad).is_err(), "{bad}");
        }
        assert!(Named::parse("streets=turn+river&step=1@call").is_err());
        assert!(Named::parse("streets=turn+river&anchor=1@call").is_err());
        let all = Named::parse("streets=flop+turn+river&live=98/16/s60&blind=0.2&known=0.01@call").unwrap();
        assert_eq!((all.flop, all.turn, all.near.unwrap().way), (true, true, Way::Known));
        let all = Named::parse("streets=river&odd=all@call").unwrap().guess;
        assert_eq!(all, Guess { any_raise: true, every_raise: true, ..Guess::default() });
    }

    /// Bets half the pot with low cards and one and a half pots with high ones, up to twice a round, and mixes the rest.
    struct Toy;

    impl Strategy for Toy {
        fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
            let (legal, high) = (public.legal_actions(), (hole[0] / 4 + hole[1] / 4) as f64 / 24.0);
            let bets = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
            let mut left = 1.0;
            if let (Some(raise), true) = (legal.raise, bets < 2) {
                for (share, p) in [(0.5, 0.4 * (1.0 - high)), (1.5, 0.4 * high)] {
                    let to = public.max_bet() + (share * public.pot() as f64) as Chips;
                    out.push(Action::RaiseTo(to.clamp(raise.min_to, raise.max_to)), p);
                    left -= p;
                }
            }
            if legal.check {
                return out.push(Action::Check, left);
            }
            out.push(Action::Call, left * (0.3 + 0.7 * high));
            out.push(Action::Fold, left * (0.7 - 0.7 * high));
        }
    }

    /// Heads-up at a table of three, 40 big blinds: `raise` before the flop, a call, checks to the river.
    fn river(raise: Chips) -> nlhe::State {
        river_of(5, raise)
    }

    fn river_of(seed: u64, raise: Chips) -> nlhe::State {
        let mut s = nlhe::State::from_seed(&nlhe::Config::new(&[4_000; 3], 50, 100, 0, 0).unwrap(), seed);
        for a in [Action::RaiseTo(raise), Action::Fold, Action::Call] {
            s.apply(a).unwrap();
        }
        while s.street() != Street::River {
            s.apply(Action::Check).unwrap();
        }
        s
    }

    fn toy(options: &str) -> Over<Toy> {
        let named = Named::parse(&format!("streets=river&{options}@x")).unwrap();
        let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap());
        Over::new(Arc::new(Toy), menus, named.settings, Limit::default(), false).unwrap().guessing(named.guess).unwrap().staying(named.near).offering(named.more)
    }

    fn start(options: &str, state: &nlhe::State) -> Arc<TableRanges> {
        toy(options).start_ranges(&PublicState::new(state), Street::River, state.current_player().unwrap())
    }

    /// The toy's own sizes before the flop: 150 more and 75 more than a pot of 150 goes to 325 and 175.
    #[test]
    fn an_odd_raise_is_read_as_a_raise_and_a_known_one_as_before() {
        let (known, odd) = (river(325), river(240));
        let me = known.current_player().unwrap();
        let first = 0;
        assert_ne!(me, first, "the raiser is the other one");
        for state in [&known, &odd] {
            let public = PublicState::new(state);
            assert_eq!(odd_seats(&Toy, &public, public.history().len()), vec![state.committed()[0] == 240, false, false]);
        }
        assert_eq!(start("odd=raise", &known), start("iters=300/1000", &known));
        assert_ne!(start("odd=raise", &odd), start("iters=300/1000", &odd));
        // The toy raises with every hand equally often, only to other sizes. So a raise by itself says nothing.
        let r = start("odd=raise", &odd);
        let board = card_mask(odd.board());
        let w: Vec<f64> = (0..NUM_COMBOS).filter(|&c| !blocked(c, board)).map(|c| r.seat(first)[c]).collect();
        assert!(w.iter().all(|x| (x / w[0] - 1.0).abs() < 1e-9), "{:?}", &w[..5]);
    }

    #[test]
    fn any_raise_can_be_read_as_only_a_raise() {
        // The toy raises with every hand equally often, only to other sizes.
        let known = river(325);
        let board = card_mask(known.board());
        let r = start("odd=all", &known);
        let w: Vec<f64> = (0..NUM_COMBOS).filter(|&c| !blocked(c, board)).map(|c| r.seat(0)[c]).collect();
        assert!(w.iter().all(|x| (x / w[0] - 1.0).abs() < 1e-9));
        assert_ne!(r, start("odd=raise", &known));
        assert_eq!(start("odd=all", &river(240)), start("odd=raise", &river(240)));
    }

    /// The toy's chances with every live hand of the seat to act, and the searcher's.
    fn both(over: &Over<Toy>, state: &nlhe::State) -> Vec<[ActionProbs; 2]> {
        let public = PublicState::new(state);
        let board = card_mask(state.board());
        let ask = |c: usize| {
            let mut out = [ActionProbs::new(), ActionProbs::new()];
            Toy.action_probs(&public, combo_cards(c), &mut out[0]);
            over.action_probs(&public, combo_cards(c), &mut out[1]);
            out
        };
        (0..NUM_COMBOS).step_by(7).filter(|&c| !blocked(c, board)).map(ask).collect()
    }

    /// The largest difference in the chance to fold, check or call.
    fn apart(both: &[[ActionProbs; 2]]) -> f64 {
        let one = |x: &[ActionProbs; 2]| [Action::Fold, Action::Check, Action::Call].map(|a| (x[0].prob(a) - x[1].prob(a)).abs());
        both.iter().flat_map(one).fold(0.0, f64::max)
    }

    /// The one-blind question ([`crate::ask`]): the searcher goes on thinking after it, with the hands that it checks.
    #[test]
    fn a_tiny_bet_of_its_own_stands_for_its_check() {
        assert!(Named::parse("streets=river&tiny=bet@call").is_err());
        let after = |options: &str, bet: Chips, raise: Chips| {
            let (mut state, over) = (river(325), toy(options));
            [Action::RaiseTo(bet), Action::RaiseTo(raise)].into_iter().for_each(|a| state.apply(a).unwrap());
            (apart(&both(&over, &state)), over.counts().left)
        };
        let ((plain, all), (read, none)) = (after("blind=0.2", 100, 600), after("blind=0.2&tiny=check", 100, 600));
        assert!(plain == 0.0 && all > 100 && read > 0.1 && none == 0, "{plain} {all}, {read} {none}");
        // Another odd size of its own is no question.
        assert_eq!(after("blind=0.2&tiny=check", 437, 1_500).0, 0.0);

        // In the solve after it, its hands in the place of the bet are those that it checked.
        let state = river(325);
        let over = toy("blind=0.2&tiny=check");
        let mut asked = state.clone();
        [Action::RaiseTo(100), Action::RaiseTo(600)].into_iter().for_each(|a| asked.apply(a).unwrap());
        let (first, then) = (over.plan(&PublicState::new(&state)).unwrap(), over.plan(&PublicState::new(&asked)).unwrap());
        let of = |plan: &Plan| {
            let Kind::Decision { actions, .. } = &plan.solve.tree.nodes[0].kind else { unreachable!() };
            let at = |a: Action| actions.iter().position(|&x| x == a);
            (actions.len(), at(Action::Check).unwrap(), at(Action::RaiseTo(100)))
        };
        let ((n, check, None), (m, zero, Some(bet))) = (of(&first), of(&then)) else { panic!("only the second has the bet") };
        assert_eq!(m, n + 1);
        for pos in 0..first.solve.combos[first.player].len() {
            assert_eq!([first.solve.row(0, pos)[check], 0.0], [then.solve.row(0, pos)[bet], then.solve.row(0, pos)[zero]]);
        }
    }

    #[test]
    fn on_the_next_street_it_knows_its_own_hands_after_a_question_as_after_a_check() {
        let mine = |options: &str, bet: Action, answer: Action| {
            let named = Named::parse(&format!("streets=turn+river&iters=30/30&{options}@x")).unwrap();
            let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap());
            let over = Over::new(Arc::new(Toy), menus, named.settings, Limit::default(), true).unwrap().guessing(named.guess).unwrap();
            let mut s = nlhe::State::from_seed(&nlhe::Config::new(&[4_000; 3], 50, 100, 0, 0).unwrap(), 5);
            [Action::RaiseTo(325), Action::Fold, Action::Call, Action::Check, Action::Check].into_iter().for_each(|a| s.apply(a).unwrap());
            let me = s.current_player().unwrap();
            [bet, answer].into_iter().for_each(|a| s.apply(a).unwrap());
            assert_eq!(s.street(), Street::River);
            let r = over.ranges(&PublicState::new(&s), Street::River, me);
            let all: f64 = r.seat(me).iter().sum();
            r.seat(me).iter().map(|w| w / all).collect::<Vec<f64>>()
        };
        let far = |a: &[f64], b: &[f64]| a.iter().zip(b).map(|(x, y)| (x - y).abs()).sum::<f64>();
        let checked = mine("blind=0.2&tiny=check", Action::Check, Action::Check);
        assert!(far(&checked, &mine("blind=0.2&tiny=check", Action::RaiseTo(100), Action::Call)) < 1e-9);
        let lost = far(&checked, &mine("blind=0.2", Action::RaiseTo(100), Action::Call));
        assert!(lost > 0.05, "without the word it takes them for the hands before the bet: {lost}");
    }

    #[test]
    fn a_round_that_cant_be_solved_again_is_tried_once_for_all_hands() {
        // Our own bet had a size the solve hasn't, so the play of that decision doesn't fit the tree that has it.
        let (mut state, over) = (river(325), toy("blind=0.2"));
        let me = state.current_player();
        for a in [Action::RaiseTo(437), Action::RaiseTo(1_500)] {
            state.apply(a).unwrap();
        }
        assert_eq!(state.current_player(), me);
        let asked = both(&over, &state);
        assert!(asked.len() > 100 && apart(&asked) == 0.0, "the strategy plays");
        // The solve of the first decision, and one try at this one.
        assert_eq!((over.counts().solves, over.counts().searched), (2, 0));
    }

    #[test]
    fn a_large_heat_plays_the_file_also_over_a_bet_nobody_knows() {
        let first = river(325);
        let mut later = first.clone();
        for a in [Action::Check, Action::RaiseTo(410)] {
            later.apply(a).unwrap();
        }
        for way in ["step", "anchor"] {
            let near = |heat: &str| toy(&format!("{way}={heat}&blind=0.2")).staying(Named::parse(&format!("streets=river&{way}={heat}&floor=0.000001@x")).unwrap().near);
            for state in [&first, &later] {
                let (cold, hot) = (apart(&both(&near("1000000"), state)), apart(&both(&near("0.5"), state)));
                assert!(cold < 1e-3 && hot > 0.1, "{way}: {cold} {hot}");
            }
        }
    }

    #[test]
    fn moves_the_file_hardly_makes_are_left_out_and_nothing_else_changes() {
        ["blind=0.2", "safe=0.2"].iter().for_each(|guess| left_out_beside(guess));
    }

    fn left_out_beside(guess: &str) {
        let state = river(325);
        let play = |near: &str| {
            let name = Named::parse(&format!("streets=river{near}@x")).unwrap();
            // The file itself is played by a search that stays with it, which knows no safeguard.
            both(&toy(if near.contains("anchor") { "blind=0.2" } else { guess }).staying(name.near), &state)
        };
        // A large heat plays the file, on the moves of the solve's tree. The toy makes some moves with exactly 0.1, so the line is drawn beside that.
        let (solved, file, known) = (play(""), play("&anchor=1000000&floor=0.000000001"), play("&known=0.11"));
        let mut left_out = 0;
        for ((solved, file), known) in solved.iter().zip(&file).zip(&known) {
            let rare = |a: Action| file[1].prob(a) < 0.11;
            let kept: f64 = solved[1].as_slice().iter().filter(|x| !rare(x.0)).map(|x| x.1).sum();
            assert!((known[1].total() - 1.0).abs() < 1e-5);
            for &(a, p) in solved[1].as_slice() {
                let now = known[1].prob(a);
                if rare(a) {
                    assert_eq!(now, 0.0, "{a:?}");
                    left_out += (p > 0.01) as usize;
                } else if kept > 0.01 {
                    assert!((now - p / kept).abs() < 1e-4, "{a:?}: {now} for {p} of {kept}");
                }
            }
        }
        assert!(left_out > 0, "the solve makes no rare move here: the test says nothing");
    }

    /// `inside=river`: the same moves are left out as without the word, but the solve knew of it, so the others are not just what the free solve gave them.
    #[test]
    fn the_brake_inside_the_rivers_solve() {
        let state = river(325);
        let play = |near: &str| both(&toy("blind=0.2").staying(Named::parse(&format!("streets=river{near}@x")).unwrap().near), &state);
        let (free, file, after, inside) = (play(""), play("&anchor=1000000&floor=0.000000001"), play("&known=0.11"), play("&known=0.11&inside=river"));
        let (mut left_out, mut moved) = (0, 0.0f64);
        for (((free, file), after), inside) in free.iter().zip(&file).zip(&after).zip(&inside) {
            assert!((inside[1].total() - 1.0).abs() < 1e-5);
            for &(a, p) in free[1].as_slice() {
                let (cut, now) = (after[1].prob(a), inside[1].prob(a));
                if file[1].prob(a) < 0.11 {
                    assert_eq!((cut, now), (0.0, 0.0), "{a:?}");
                    left_out += usize::from(p > 0.01);
                }
                moved = moved.max((now - cut).abs());
            }
        }
        println!("{left_out} rare moves left out by both; the others differ by up to {moved:.3}");
        assert!(left_out > 100 && moved > 0.05, "{left_out} {moved}");
        // For bets and raises alone no rare one is left either.
        let raises = play("&known=0.11&only=raises&inside=river");
        let rare = |x: &(Action, f64), file: &ActionProbs| matches!(x.0, Action::RaiseTo(_)) && file.prob(x.0) < 0.11 && x.1 > 0.0;
        assert!(file.iter().zip(&raises).all(|(file, raises)| !raises[1].as_slice().iter().any(|x| rare(x, &file[1]))));
    }

    #[test]
    fn more_sizes_are_named_for_a_street() {
        let named = |options: &str| Named::parse(&format!("streets={options}@x"));
        let sizes = |text: &str| Sizes::parse(text).unwrap();
        assert_eq!(named("turn+river&more-turn=b0.25+r0.5&more-river=b2").unwrap().more, [sizes("b0.25+r0.5"), sizes("b2")]);
        assert_eq!(named("turn+river").unwrap().more, [Sizes::default(), Sizes::default()]);
        for wrong in ["river&more-turn=b0.25", "river&more-river=", "river&more-river=0.25", "river&more-river=b0.25&safe=0.5", "river&more-river=b0.25&step=1"] {
            assert!(named(wrong).is_err(), "{wrong}");
        }
    }

    /// The first bet on a river, for the one who is to act there: with each hand what the searcher does and what the toy does.
    fn first_bets(options: &str) -> (nlhe::State, Vec<(ActionProbs, ActionProbs)>) {
        let (state, over) = (river(325), toy(options));
        let (public, mask) = (PublicState::new(&state), card_mask(state.board()));
        let ask = |c: usize| {
            let (mut now, mut file) = (ActionProbs::new(), ActionProbs::new());
            over.action_probs(&public, combo_cards(c), &mut now);
            Toy.action_probs(&public, combo_cards(c), &mut file);
            (now, file)
        };
        let all = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).map(ask).collect();
        (state, all)
    }

    /// Below the file's smallest bet the nearest is that one, between two of its sizes a mix of both, and a hand that makes it often enough may
    /// make the new size, which the file never makes itself. No other hand may.
    #[test]
    fn a_size_the_file_does_not_know_is_as_rare_as_its_nearest() {
        for (word, lent) in [("b0.25", [1.0, 0.0]), ("b0.75", [9.0 / 14.0, 5.0 / 14.0])] {
            let (state, seen) = first_bets(&format!("blind=0.2&iters=300/300&known=0.17&more-river={word}"));
            let pot = state.pot();
            let share: f64 = word[1..].parse().unwrap();
            let [half, big, new] = [0.5, 1.5, share].map(|x| Action::RaiseTo((x * pot as f64).round() as Chips));
            let (mut made, mut held) = (0, 0);
            for (now, file) in &seen {
                assert_eq!(file.prob(new), 0.0);
                let chance = lent[0] * file.prob(half) + lent[1] * file.prob(big);
                if (chance - 0.17).abs() < 1e-3 {
                    continue;
                }
                made += (now.prob(new) > 0.01) as u32;
                held += (chance < 0.17) as u32;
                assert!(chance > 0.17 || now.prob(new) == 0.0, "{chance}: {now:?}");
                assert!((now.total() - 1.0).abs() < 1e-5);
            }
            assert!(made > 20 && held > 20, "{word}: {made} hands make it, {held} may not");
        }
    }

    /// The new size takes nothing from the others: a hand may still make every move of the file's that it could.
    #[test]
    fn a_lent_chance_takes_nothing_from_the_file_s_own_moves() {
        let over = toy("blind=0.2&known=0.11&more-river=b0.25");
        let (state, combos) = (river(325), [combo_index(12, 17), combo_index(40, 45)]);
        let new = over.wider(Street::River, state.current_player().unwrap()).only(&state);
        let tree = StreetTree::build(&state, &over.wider(Street::River, state.current_player().unwrap()), &[]);
        let Kind::Decision { actions, .. } = &tree.nodes[0].kind else { unreachable!() };
        assert_eq!(new.len(), 1);
        let file = over.file_rows(&tree, 0, &combos);
        let lent = over.with_the_lent(&file, &state, actions, &new, &combos).unwrap();
        let [at, half] = [new[0], Action::RaiseTo(state.pot() / 2)].map(|a| actions.iter().position(|b| *b == a).unwrap());
        for (file, lent) in file.chunks_exact(actions.len()).zip(lent.chunks_exact(actions.len())) {
            assert_eq!((file[at], lent[at]), (0.0, file[half]));
            assert!((0..actions.len()).filter(|&a| a != at).all(|a| file[a] == lent[a]));
        }
        assert!(over.with_the_lent(&file, &state, actions, &[], &combos).is_none(), "without a size of its own nothing is worked out");
    }

    /// After a bet of its own that the file doesn't know, called on the turn, the river is searched from the hands that really made it.
    #[test]
    fn the_next_street_follows_a_bet_the_file_does_not_know() {
        let over = |options: &str| {
            let named = Named::parse(&format!("streets=turn+river&iters=8/8&blind=0.2&{options}@x")).unwrap();
            let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap());
            Over::new(Arc::new(Toy), menus, named.settings, Limit::default(), true).unwrap().guessing(named.guess).unwrap().staying(named.near).offering(named.more)
        };
        let mut s = nlhe::State::from_seed(&nlhe::Config::new(&[4_000; 3], 50, 100, 0, 0).unwrap(), 5);
        [Action::RaiseTo(325), Action::Fold, Action::Call, Action::Check, Action::Check].into_iter().for_each(|a| s.apply(a).unwrap());
        let me = s.current_player().unwrap();
        let (searcher, plain) = (over("known=0.01&more-turn=b0.25&more-river=b0.25"), over("known=0.01"));
        let bet = searcher.wider(Street::Turn, me).only(&s)[0];
        let hands: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
        let (turn, mut chance) = (s.clone(), vec![0.0; NUM_COMBOS]);
        let before = searcher.ranges(&PublicState::new(&s), Street::Turn, me);
        let mask = card_mask(s.board());
        let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).collect();
        let asked: Vec<[Card; 2]> = live.iter().map(|&c| hands[c]).collect();
        let mut some = vec![0.0; live.len()];
        searcher.action_prob_for_range(&PublicState::new(&turn), bet, &asked, &mut some);
        live.iter().zip(&some).for_each(|(&c, &p)| chance[c] = p);
        assert!(some.iter().filter(|&&p| p > 0.05).count() > 20, "it makes the bet");
        [bet, Action::Call].into_iter().for_each(|a| s.apply(a).unwrap());
        assert_eq!(s.street(), Street::River);
        let public = PublicState::new(&s);
        let after = searcher.ranges(&public, Street::River, me);
        let mask = card_mask(s.board());
        let scale = |w: &[f64]| w.iter().sum::<f64>();
        let want: Vec<f64> = (0..NUM_COMBOS).map(|c| if blocked(c, mask) { 0.0 } else { before.seat(me)[c] * chance[c] }).collect();
        let (all, had) = (scale(&want), scale(after.seat(me)));
        assert!(want.iter().zip(after.seat(me)).all(|(x, y)| (x / all - y / had).abs() < 1e-9));
        // Whoever has no such bet in its solve has to take the file's word for it.
        let other = plain.ranges(&public, Street::River, me);
        let far: f64 = other.seat(me).iter().zip(&want).map(|(x, y)| (x / scale(other.seat(me)) - y / all).abs()).sum();
        assert!(far > 0.05, "{far}");
        // And the river is thought about, whoever is first to act there.
        if s.current_player() != Some(me) {
            s.apply(Action::Check).unwrap();
        }
        assert!(searcher.plan(&PublicState::new(&s)).is_some());
        assert_eq!(searcher.counts().left, 0);
    }

    /// Two side by side think once where they think alike, and each plays to the last digit as it does alone.
    #[test]
    fn two_that_differ_in_their_sizes_share_what_they_solved_before() {
        let over = |options: &str| {
            let named = Named::parse(&format!("streets=turn+river&iters=2/20&blind=0.2&known=0.01{options}@x")).unwrap();
            let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap());
            Over::new(Arc::new(Toy), menus, named.settings, Limit::default(), true).unwrap().guessing(named.guess).unwrap().staying(named.near).offering(named.more)
        };
        for (options, together) in [("&more-river=b0.25", 3), ("&more-turn=b0.25&more-river=b0.25", 4), ("&more-turn=b0.25", 4)] {
            let (plain, alone) = (over(""), over(options));
            let beside = plain.weighing(Named::parse(&format!("streets=turn+river{options}@x")).unwrap().more);
            // The first to act bets a size that the menu has, is called, and thinks about the river.
            let mut s = nlhe::State::from_seed(&nlhe::Config::new(&[4_000; 3], 50, 100, 0, 0).unwrap(), 5);
            [Action::RaiseTo(325), Action::Fold, Action::Call, Action::Check, Action::Check].into_iter().for_each(|a| s.apply(a).unwrap());
            for street in [Street::Turn, Street::River] {
                assert_eq!(s.street(), street);
                let public = PublicState::new(&s);
                for c in (0..NUM_COMBOS).step_by(5).filter(|&c| !blocked(c, card_mask(s.board()))) {
                    let play = |over: &Over<Toy>| {
                        let mut out = ActionProbs::new();
                        over.action_probs(&public, combo_cards(c), &mut out);
                        out
                    };
                    let (a, b, _) = (play(&beside), play(&alone), play(&plain));
                    assert_eq!(a.as_slice(), b.as_slice(), "{options}");
                }
                if street == Street::Turn {
                    [Action::RaiseTo(s.pot() / 2), Action::Call].into_iter().for_each(|a| s.apply(a).unwrap());
                }
            }
            assert_eq!(alone.counts().solves, 2);
            assert_eq!(plain.counts().solves + beside.counts().solves, together, "{options}");
        }
    }

    /// Whatever differs in their names, two that share their last solves ([`Solved`]) play to the last digit as each does alone, and think once where the question is the same.
    #[test]
    fn who_shares_the_last_solves_plays_as_alone() {
        let solved = Arc::new(Solved::default());
        let over = |options: &str, solved: Option<&Arc<Solved>>| {
            let named = Named::parse(&format!("streets=turn+river&iters=2/5&{options}@x")).unwrap();
            let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap());
            let over = Over::new(Arc::new(Toy), menus, named.settings, Limit::default(), true).unwrap().guessing(named.guess).unwrap();
            let over = over.staying(named.near).staying_on_the_river(named.near_river).offering(named.more);
            match solved {
                Some(solved) => over.remembering(Arc::clone(solved)),
                None => over,
            }
        };
        // Each with the solves it has to do itself after those before it: the turn's first, the turn's after the odd bet, the river's.
        let names = [
            ("blind=0.2&known=0.01", 3),
            // The rule rests after the odd bet, so other hands come to the river.
            ("blind=0.2&known=0.01&unless=odd", 1),
            // The same first solve, held to another rule: from then on it has checked with other hands.
            ("blind=0.2&known=0.11", 2),
            ("blind=0.2&known=0.01&more-river=b0.25", 1),
            ("blind=0.2&known=0.01&more-turn=b0.25", 3),
            ("blind=0.3&known=0.01", 3),
            // A river that holds on to the file is never shared.
            ("blind=0.2&known=0.01&step=1", 1),
        ];
        // It checks the turn, thinks again after a bet that no menu has, calls, and thinks about the river.
        let play = |over: &Over<Toy>| {
            let mut s = nlhe::State::from_seed(&nlhe::Config::new(&[4_000; 3], 50, 100, 0, 0).unwrap(), 5);
            [Action::RaiseTo(325), Action::Fold, Action::Call, Action::Check, Action::Check].into_iter().for_each(|a| s.apply(a).unwrap());
            let (me, mut said) = (s.current_player(), vec![]);
            for then in [vec![Action::Check, Action::RaiseTo(s.pot() * 2 / 5)], vec![Action::Call], vec![]] {
                assert_eq!(s.current_player(), me);
                for c in (0..NUM_COMBOS).step_by(9).filter(|&c| !blocked(c, card_mask(s.board()))) {
                    let mut out = ActionProbs::new();
                    over.action_probs(&PublicState::new(&s), combo_cards(c), &mut out);
                    said.push(out.as_slice().to_vec());
                }
                then.into_iter().for_each(|a| s.apply(a).unwrap());
            }
            assert_eq!(s.street(), Street::River);
            said
        };
        for (options, own) in names {
            let (alone, sharing) = (over(options, None), over(options, Some(&solved)));
            assert_eq!(play(&alone), play(&sharing), "{options}");
            assert_eq!((alone.counts().solves, sharing.counts().solves), (3, own), "{options}");
            // The same searcher for one hand, and in another gear, looks in the same place.
            let gear = sharing.other(&Named::parse("streets=turn+river&blind=0.05@x").unwrap()).unwrap();
            assert!([sharing.beside(None), gear].iter().all(|x| x.solved.as_ref().is_some_and(|x| Arc::ptr_eq(x, &solved))));
        }
    }

    /// With sizes that never fit (under the least bet) the searcher plays to the last digit as without the word, whole hands long.
    #[test]
    fn sizes_that_never_come_up_change_nothing() {
        let over = |options: &str| {
            let named = Named::parse(&format!("streets=turn+river&iters=2/3&blind=0.2&known=0.01{options}@x")).unwrap();
            let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap());
            Over::new(Arc::new(Toy), menus, named.settings, Limit::default(), true).unwrap().guessing(named.guess).unwrap().staying(named.near).offering(named.more)
        };
        let (plain, word, more) = (over(""), over("&more-turn=b0.0001&more-river=b0.0001+r500"), over("&more-turn=b0.25&more-river=b0.25"));
        let (mut thought, mut other) = (0, 0);
        for seed in 0..3 {
            let mut s = nlhe::State::from_seed(&nlhe::Config::new(&[4_000; 3], 50, 100, 0, 0).unwrap(), seed);
            let mut rng = nlhe::Rng::new(seed);
            [Action::RaiseTo(325), Action::Fold, Action::Call].into_iter().for_each(|a| s.apply(a).unwrap());
            while let Some(seat) = s.current_player() {
                let (public, mut chances) = (PublicState::new(&s), [ActionProbs::new(), ActionProbs::new(), ActionProbs::new()]);
                for (over, out) in [&plain, &word, &more].into_iter().zip(&mut chances) {
                    over.action_probs(&public, s.hole_cards(seat), out);
                }
                assert_eq!(chances[0].as_slice(), chances[1].as_slice(), "hand {seed}");
                other += (chances[0].as_slice() != chances[2].as_slice()) as u32;
                thought += 1;
                s.apply(chances[0].sample(rng.next_u64() as f64 / u64::MAX as f64).unwrap()).unwrap();
            }
        }
        assert!(thought > 8 && other > 2, "{thought} {other}");
    }

    /// `unless=odd`: the rule rests from the first raise of somebody else's that the toy wouldn't make there, before the round or in it.
    #[test]
    fn a_name_whose_rule_rests_leads_to_the_one_whose_rule_does_not() {
        let without = |name: &str| crate::agents::over_without_rest(name);
        assert_eq!(without("over:known=0.01&unless=odd@blueprint:F?tables=T&map=1").as_deref(), Some("over:known=0.01@blueprint:F?tables=T&map=1"));
        assert_eq!(without("over:streets=river&unless=odd&known=0.01@F").as_deref(), Some("over:streets=river&known=0.01@F"));
        assert_eq!((without("over:known=0.01@F"), without("blueprint:F")), (None, None));
    }

    #[test]
    fn the_rule_can_rest_after_somebody_elses_odd_raise() {
        let then = |raise: Chips, moves: &[Action]| {
            let mut s = river(raise);
            moves.iter().for_each(|&a| s.apply(a).unwrap());
            s
        };
        // Before the flop 325 is the toy's own size and 240 isn't. On the river, into 700, 350 and 1,050 are its own.
        // An odd bet of now comes after my own check, which was played by the rule and stays so: as if the rule held at the first move alone.
        let (rule, first, none) = ("&known=0.11", "&known=0.11&at=lead", "");
        let cases = [
            ("their usual raise before the flop", then(325, &[]), rule),
            ("their odd raise before the flop", then(240, &[]), none),
            ("my own odd raise before the flop", then(240, &[Action::Check]), rule),
            ("their usual bet now", then(325, &[Action::Check, Action::RaiseTo(350)]), rule),
            ("their odd bet now", then(325, &[Action::Check, Action::RaiseTo(100)]), first),
            ("their odd raise before the flop, and a usual bet now", then(240, &[Action::Check, Action::RaiseTo(265)]), none),
        ];
        for (what, state, same) in cases {
            let play = |near: &str| {
                let name = Named::parse(&format!("streets=river{near}@x")).unwrap();
                both(&toy("blind=0.2").staying(name.near), &state).iter().map(|p| p[1].as_slice().to_vec()).collect::<Vec<_>>()
            };
            let rests = play("&known=0.11&unless=odd");
            assert_eq!(rests, play(same), "{what}");
            // Beside the one whose rule doesn't rest, whoever of the two is asked first, it plays the same and thinks again only after an odd raise.
            for first in [0, 1] {
                let named = Named::parse("streets=river&known=0.11@x").unwrap();
                let usual = toy("blind=0.2").staying(named.near);
                let two = [&usual, &usual.resting().unwrap()];
                let mut said = [Vec::new(), Vec::new()];
                for i in [first, 1 - first] {
                    said[i] = both(two[i], &state).iter().map(|p| p[1].as_slice().to_vec()).collect::<Vec<_>>();
                }
                assert_eq!(said, [play(rule), rests.clone()], "{what}, {first} first");
                assert_eq!(two[1 - first].counts().solves > 0, same != rule, "{what}, {first} first: {:?}", two.map(|x| x.counts()));
            }
            // It is told apart from the other answer there could be.
            assert_ne!(rests, play(if same == rule { none } else { rule }), "{what}");
        }
    }

    #[test]
    fn the_rule_can_hold_for_bets_alone_for_the_rest_alone_or_softly() {
        let state = river(325);
        let play = |near: &str| {
            let name = Named::parse(&format!("streets=river{near}@x")).unwrap();
            both(&toy("blind=0.2").staying(name.near), &state)
        };
        let (solved, file) = (play(""), play("&anchor=1000000&floor=0.000000001"));
        // At the spot itself the rule holds as ever, named for another one it changes nothing here.
        let here = Spot::NAMES[Spot::ALL.iter().position(|s| *s == Spot::of(&PublicState::new(&state))).unwrap()];
        let shares = |x: &[[ActionProbs; 2]]| x.iter().map(|p| p[1].as_slice().to_vec()).collect::<Vec<_>>();
        assert_eq!(shares(&play(&format!("&known=0.11&at={here}"))), shares(&play("&known=0.11")));
        assert_eq!(shares(&play("&known=0.11&at=raised+over")), shares(&solved));
        assert_ne!(shares(&play("&known=0.11")), shares(&solved));
        for (word, only, upto) in [("&only=raises", Only::Raises, 0.0), ("&only=rest", Only::Rest, 0.0), ("&upto=0.05", Only::All, 0.05), ("&only=raises&upto=0.05", Only::Raises, 0.05)] {
            let ruled = play(&format!("&known=0.11{word}"));
            let (mut held, mut free) = (0, 0);
            for ((solved, file), ruled) in solved.iter().zip(&file).zip(&ruled) {
                let rare = |a: Action| only.holds(a) && file[1].prob(a) < 0.11;
                let row = solved[1].as_slice();
                let left: f64 = 1.0 - row.iter().filter(|x| rare(x.0)).map(|x| x.1.min(upto)).sum::<f64>();
                let kept: f64 = row.iter().filter(|x| !rare(x.0)).map(|x| x.1).sum();
                assert!((ruled[1].total() - 1.0).abs() < 1e-5);
                for &(a, p) in row {
                    let now = ruled[1].prob(a);
                    if rare(a) {
                        assert!((now - p.min(upto)).abs() < 1e-5, "{word} {a:?}: {now} for {p}");
                        held += (p > upto + 0.01) as usize;
                    } else if kept > 0.01 {
                        assert!((now - left * p / kept).abs() < 1e-4, "{word} {a:?}: {now} for {p} of {kept}");
                        free += (file[1].prob(a) < 0.11 && p > 0.01) as usize;
                    }
                }
            }
            assert!(held > 0 || only == Only::Rest, "{word}: nothing was held back");
            // The toy checks often with every hand, so only the raises can show what stays free.
            assert!(free > 0 || only != Only::Rest, "{word}: no rare raise was left alone");
        }
    }

    #[test]
    fn a_bet_nobody_knows_is_read_as_before_and_the_rows_stay_whole() {
        let mut state = river(325);
        let start = state.clone();
        state.apply(Action::Check).unwrap();
        let over = toy("step=1");
        let bet = Action::RaiseTo(410);
        let extras = extras_for(&start, &*over.menus, Vec::new(), &[Action::Check, bet]).unwrap();
        let tree = StreetTree::build(&start, &*over.menus, &extras);
        let id = tree.walk(&[Action::Check]).unwrap();
        let Kind::Decision { actions, .. } = &tree.nodes[id].kind else { panic!() };
        let at = actions.iter().position(|a| *a == bet).unwrap();
        let combos: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, card_mask(start.board()))).collect();
        let hands: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
        let mut chance = vec![0.0; hands.len()];
        nearest(&Toy, &PublicState::new(&state), bet, &hands, &mut chance);
        let rows = over.read_rows(&tree, &extras, id, &combos);
        for (row, p) in rows.chunks_exact(actions.len()).zip(chance) {
            assert!((row.iter().sum::<f64>() - 1.0).abs() < 1e-9 && row[at] == p && p > 0.0);
        }
        assert_ne!(rows, over.file_rows(&tree, id, &combos));
    }

    #[test]
    fn the_blind_share_goes_by_the_size_of_the_raise() {
        let (known, odd) = (river(325), river(240));
        assert_eq!(start("blind=0.1/0.4", &known), start("blind=0.1", &known));
        // The seat that raised, and the seat that only folded.
        let (both, more, less) = (start("blind=0.1/0.4", &odd), start("blind=0.4", &odd), start("blind=0.1", &odd));
        assert_eq!((both.seat(0), both.seat(1)), (more.seat(0), less.seat(1)));
        assert_ne!(more.seat(0), less.seat(0));
    }

    /// Always the same bet, more often with low cards: the toy's opposite.
    struct Low;

    impl Strategy for Low {
        fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
            let low = 1.0 - (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
            out.push(Action::RaiseTo(240), low);
            out.push(if public.legal_actions().check { Action::Check } else { Action::Fold }, 1.0 - low);
        }
    }

    /// Told who sits there, it reads the others by their own chances and itself by its file.
    #[test]
    fn told_who_the_others_are_it_reads_them_by_their_own_chances() {
        let state = river(240);
        let (me, raiser, board) = (state.current_player().unwrap(), 0, card_mask(state.board()));
        let read = |over: Over<Toy>| over.start_ranges(&PublicState::new(&state), Street::River, me);
        let (guessed, told) = (read(toy("iters=300/1000")), read(toy("iters=300/1000").told(Arc::new(Low))));
        assert_eq!(told.seat(me), guessed.seat(me), "its own hands stay its file's");
        assert_ne!(told.seat(raiser), guessed.seat(raiser));
        // One raise and three checks after it, each by the player's own chances.
        for c in (0..NUM_COMBOS).filter(|&c| !blocked(c, board)) {
            let [a, b] = combo_cards(c);
            let low = 1.0 - (a / 4 + b / 4) as f64 / 24.0;
            let moves = state.history().iter().filter(|m| m.seat as usize == raiser);
            let want: f64 = moves.map(|m| if matches!(m.action, Action::RaiseTo(_)) { low } else { 1.0 - low }).product();
            assert!((told.seat(raiser)[c] - want).abs() < 1e-12, "{c}: {} for {want}", told.seat(raiser)[c]);
        }
        // Told that it is the file itself, it reads as before.
        let sized = river(325);
        let read = |over: Over<Toy>| over.start_ranges(&PublicState::new(&sized), Street::River, me);
        assert_eq!(read(toy("iters=300/1000").told(Arc::new(Toy))), read(toy("iters=300/1000")));
        assert_eq!(Named::parse("streets=river&told=plcp:B?tables=D@call").unwrap().told.as_deref(), Some("plcp:B?tables=D"));
        assert!(["blind=0.2", "odd=raise", "safe=0.5"].iter().all(|x| Named::parse(&format!("streets=river&told=call&{x}@call")).is_err()));
    }

    /// The most each hand of the other player can win against the solve for these ranges, a mean over the searcher's hands, in pots. With `hold`
    /// against the file itself.
    fn most(state: &nlhe::State, ranges: &TableRanges, share: Option<f64>, hold: bool) -> Vec<f64> {
        let me = state.current_player().unwrap();
        let (seats, player) = (pot_seats(state), player_of(state, me));
        let every: Vec<usize> = (0..NUM_COMBOS).collect();
        let menus = abstract_game::TableMenus::by_name("six-lean").unwrap();
        let mut keep = [None; 2];
        keep[1 - player] = Some(&every[..]);
        let over = toy("iters=300/1000");
        let rows = |t: &StreetTree, id: usize, c: &[usize]| over.file_rows(t, id, c);
        let file = |t: &StreetTree, id: usize, c: &[usize]| match &t.nodes[id].kind {
            Kind::Decision { player: p, .. } if *p == player => Some((1.0, over.file_rows(t, id, c))),
            _ => None,
        };
        let mut extras = Extras { best_response: true, keep, ..Extras::default() };
        extras.safe = share.map(|share| Safe { share, file: &rows });
        if hold {
            extras.restrict = Some(&file);
        }
        let inputs = Inputs {
            start: state,
            board: state.board(),
            weights: [ranges.seat(seats[0]), ranges.seat(seats[1])],
            extras: Vec::new(),
            frozen: Vec::new(),
            searcher: player,
        };
        let settings = Settings { river_target: 0.001, river_iterations: 5000, ..Settings::default() };
        let solve = solve_late_street(&menus, &settings, &inputs, &extras).unwrap();
        // Their values are summed over this player's hands, by weight.
        let mine: f64 = live(&solve, ranges.seat(me), player) * state.pot() as f64;
        solve.best_response.unwrap()[1 - player].iter().map(|v| v / mine).collect()
    }

    /// How much more the luckiest hand wins from `a` than from `b`.
    fn worst(a: &[f64], b: &[f64]) -> f64 {
        a.iter().zip(b).map(|(x, y)| x - y).filter(|d| !d.is_nan()).fold(f64::NEG_INFINITY, f64::max)
    }

    /// With the safeguard no hand of the other player can win more than against the plain file, nearly. Without it many can.
    #[test]
    fn the_safeguard_gives_no_hand_more_than_the_file_does() {
        let state = river(240);
        let public = PublicState::new(&state);
        let me = state.current_player().unwrap();
        // A guess that is wrong: only hands with a low card of a low suit.
        let mut ranges = (*toy("iters=300/1000").start_ranges(&public, Street::River, me)).clone();
        ranges.seat_mut(0).iter_mut().enumerate().filter(|(c, _)| c % 7 != 0).for_each(|x| *x.1 = 0.0);
        let play = |share, hold| most(&state, &ranges, share, hold);
        let (file, guess, safe) = (play(None, true), play(None, false), play(Some(0.9), false));
        let (without, with) = (worst(&guess, &file), worst(&safe, &file));
        assert!(without > 0.03 && with < 0.005, "without {without}, with {with}, in pots");
    }

    /// The same on rivers and guesses that are drawn: whatever is guessed, whoever he is.
    #[test]
    fn on_any_river_and_with_any_guess_the_safeguard_gives_no_hand_more() {
        let (mut open, mut shut) = (0.0f64, 0.0f64);
        for seed in 1..=6u64 {
            let state = river_of(seed, [240, 325, 400][seed as usize % 3]);
            let (public, me, mut rng) = (PublicState::new(&state), state.current_player().unwrap(), nlhe::Rng::new(seed));
            let mut ranges = (*toy("iters=300/1000").start_ranges(&public, Street::River, me)).clone();
            // One hand of so many is guessed at all, and those by any weight.
            let one_of = 1 + rng.next_u64() % 9;
            for w in ranges.seat_mut(0).iter_mut() {
                *w = if rng.next_u64() % one_of == 0 { (rng.next_u64() % 1000) as f64 / 1000.0 } else { 0.0 };
            }
            let play = |share, hold| most(&state, &ranges, share, hold);
            let file = play(None, true);
            open = open.max(worst(&play(None, false), &file));
            shut = shut.max(worst(&play(Some(0.98), false), &file));
        }
        assert!(open > 0.05 && shut < 0.003, "without {open}, with {shut}, in pots");
    }

    fn live(solve: &StreetSolve, weights: &[f64], player: usize) -> f64 {
        let top = solve.combos[player].iter().map(|&c| weights[c]).fold(0.0, f64::max);
        solve.combos[player].iter().map(|&c| weights[c] / top).sum()
    }
}

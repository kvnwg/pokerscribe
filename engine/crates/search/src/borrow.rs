//! Where a lead sits: [`Borrow`] plays one of our files and, at decisions of one kind, asks another file
//! (`docs/research/runs/outside_bot/WHERE.md`). For measurements, not a way to play.
//!
//! By name (`search::agents`): `borrow:OURS|OTHER&when=KIND[&sizes=ours[:KIND]]`. OURS is a table strategy file as `blueprint:` opens it
//! (`blueprint:FILE?tables=DIR`), OTHER any agent that can say its chances.
//!
//! - **KIND** ([`Kind`]): one of the words of [`WORDS`]; `A+B` is either, `A.B` both, `!A` not A, `.` before `+`. `all` and
//!   `none` too. It is decided from what everybody can see, by our seat, at each decision.
//! - **Each file reads the real hand in its own way**, also the moves that the other one has made for our seat.
//! - **`sizes=ours`**: a bet that OTHER makes for us is moved to the nearest one of OURS's menu at the real situation, by its share of
//!   the pot; where that menu has no bet, to a check or call. With `when=all` this is OTHER without its own sizes.
//!   With `:KIND` only at decisions of that kind.
//! - **Under a searcher** (`over:...@borrow:...`) both are table strategy files and the loan ends at the flop: the hands that everybody brings there are
//!   read by the file that plays before it, each move as that file reads it ([`Reader`]), and all that follows is OURS's
//!   (`docs/research/runs/stack_sizes/README.md`).
//! - **The same hands**: at a borrowed decision the move is drawn as the outside bot draws its own, at the others as our files
//!   do. So `when=all` plays every hand of `plcp:` digit for digit, and `when=none` every hand of `blueprint:`.

use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::Arc;

use abstract_game::Offers;
use arena::{Agent, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State, Street};

use crate::quality::rest::oddness;
use crate::real::{config, rebuild};
use crate::table::ActionModel;
use crate::agents::visible_state;

pub const PREFIX: &str = "borrow:";

/// The words a kind is made of, in the order of the bits of [`Borrow::words`].
///
/// - `pre`, `flop`, `turn`, `river`: the street;
/// - `two`, `more`: after the flop, two players still in, or three and more;
/// - `blinds`: our seat is a blind;
/// - `foreign`: somebody else has bet or raised in this hand by a size our menu doesn't have there ([`oddness`]: not within 10% of
///   one of its bets, counted as what is added to a call);
/// - `odd-now`: the last raise of this street is such a one, and somebody else's;
/// - `limped`: somebody else has limped in this hand (called before the flop while nobody had raised);
/// - `unraised`: nobody has bet or raised on this street yet (the blinds don't count);
/// - about the first foreign raise of this hand by somebody else, always together with `foreign`: `met-pre` and `met-flop`, its
///   street; `met-small`, below every bet of our menu there, and `met-large`, above all of them but all in; `met-theirs`, the
///   outside bot's own menu has it there.
pub const WORDS: [&str; 16] = ["pre", "flop", "turn", "river", "two", "more", "blinds", "foreign", "odd-now", "limped", "unraised", "met-pre", "met-flop", "met-small", "met-large", "met-theirs"];
const FOREIGN: u32 = 1 << 7;
const ODD_NOW: u32 = 1 << 8;
const MET: u32 = 0b11111 << 11;

/// A kind of decision: any of these, each a list of words that must hold and one of words that must not (as bits).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Kind(Vec<(u32, u32)>);

impl Kind {
    pub fn parse(text: &str) -> Result<Kind, String> {
        match text {
            "all" => return Ok(Kind(vec![(0, 0)])),
            "none" => return Ok(Kind(vec![])),
            _ => {}
        }
        let one = |all: &str| {
            all.split('.').try_fold((0, 0), |(yes, no), w| {
                let (word, not) = w.strip_prefix('!').map_or((w, false), |w| (w, true));
                // The seats that aren't a blind have a word of their own.
                let (word, not) = if word == "others" { ("blinds", !not) } else { (word, not) };
                let i = WORDS.iter().position(|&x| x == word);
                let bit = 1 << i.ok_or_else(|| format!("{word}: a kind is made of {}, others, all or none", WORDS.join(", ")))?;
                Ok(if not { (yes, no | bit) } else { (yes | bit, no) })
            })
        };
        text.split('+').map(one).collect::<Result<_, String>>().map(Kind)
    }

    /// Whether a decision with these words is of this kind.
    pub fn holds(&self, words: u32) -> bool {
        self.0.iter().any(|&(yes, no)| words & yes == yes && words & no == 0)
    }

    /// Whether it holds before the flop alone.
    pub fn only_preflop(&self) -> bool {
        self.0.iter().all(|&(yes, _)| yes & 1 == 1)
    }

    /// Whether it asks about sizes, which takes a walk through the hand.
    fn asks_sizes(&self) -> bool {
        self.0.iter().any(|&(yes, no)| (yes | no) & (FOREIGN | ODD_NOW | MET) != 0)
    }
}

/// The words of [`WORDS`] that hold for the player to act, `sizes` those about sizes too.
pub fn words(public: &PublicState<'_>, menus: &dyn Offers, sizes: bool) -> u32 {
    let me = public.current_player().expect("someone is to act");
    let mut out = 1 << public.street().index();
    if public.street() != Street::Preflop {
        let within = (0..public.num_players()).filter(|&p| !public.is_folded(p)).count();
        out |= if within == 2 { 1 << 4 } else { 1 << 5 };
    }
    if [public.small_blind_seat(), public.big_blind_seat()].contains(&me) {
        out |= 1 << 6;
    }
    let raise = |a: Action| matches!(a, Action::RaiseTo(_));
    let unraised = public.history().iter().take_while(|m| m.street == Street::Preflop && !raise(m.action));
    if unraised.into_iter().any(|m| m.action == Action::Call && m.seat as usize != me) {
        out |= 1 << 9;
    }
    if !public.history().iter().any(|m| m.street == public.street() && raise(m.action)) {
        out |= 1 << 10;
    }
    if !sizes || !public.history().iter().any(|m| raise(m.action) && m.seat as usize != me) {
        return out;
    }
    let mut state = rebuild(&config(public), &[], public.board());
    let (mut known, mut now, mut street) = (Vec::new(), false, state.street());
    for m in public.history() {
        if state.street() != street {
            (street, now) = (state.street(), false);
        }
        if raise(m.action) {
            now = false;
            if m.seat as usize != me {
                known.clear();
                menus.offer(&state, &mut known);
                now = oddness(&PublicState::new(&state), m.action, known.iter().copied()) > 0;
                if now && out & FOREIGN == 0 {
                    out |= FOREIGN | met(&state, m.action, &known);
                }
            }
        }
        state.apply(m.action).expect("it was played");
    }
    if now && state.street() == street {
        out |= ODD_NOW;
    }
    out
}

/// The words about `raise`, made in `state`, where our menu has `known`.
fn met(state: &State, raise: Action, known: &[Action]) -> u32 {
    let Action::RaiseTo(to) = raise else { return 0 };
    let public = PublicState::new(state);
    let me = public.current_player().expect("someone raises");
    let most = public.bets()[me] + public.stacks()[me];
    let sizes = |a: &Action| if let Action::RaiseTo(x) = a { Some(*x) } else { None };
    let (all, bets) = (known.iter().filter_map(sizes), known.iter().filter_map(sizes).filter(|&x| x < most));
    let mut out = match public.street() {
        Street::Preflop => 1 << 11,
        Street::Flop => 1 << 12,
        _ => 0,
    };
    if all.min().is_none_or(|x| to < x) {
        out |= 1 << 13;
    } else if bets.max().is_none_or(|x| to > x) {
        out |= 1 << 14;
    }
    let (walk, real) = outside::plcp::walk::Walk::to(&public);
    if !walk.lost && oddness(&public, raise, walk.real_moves(&walk.moves(), &real).as_slice().iter().copied()) == 0 {
        out |= 1 << 15;
    }
    out
}

/// `action`, or if it is a raise the nearest one of `menus` in `state`, by its share of the pot after a call.
fn into_menu(state: &State, menus: &dyn Offers, action: Action) -> Action {
    let Action::RaiseTo(to) = action else { return action };
    let mut known = Vec::new();
    menus.offer(state, &mut known);
    // All shares are of the same pot, so the nearest in chips is the nearest.
    let raises = known.into_iter().filter_map(|a| match a {
        Action::RaiseTo(x) => Some(x),
        _ => None,
    });
    match raises.min_by_key(|x| x.abs_diff(to)) {
        Some(x) => Action::RaiseTo(x),
        None if state.legal_actions().check => Action::Check,
        None => Action::Call,
    }
}

/// One of our files, and another one asked at decisions of one kind ([module](self)).
pub struct Borrow {
    ours: Arc<dyn Strategy + Send + Sync>,
    other: Arc<dyn Strategy + Send + Sync>,
    menus: Arc<dyn Offers + Send + Sync>,
    when: Kind,
    our_sizes: Kind,
    asked: [AtomicU64; 2],
}

impl Borrow {
    /// `menus` are the bets of `ours`. `our_sizes` says at which borrowed decisions the bets are moved into them.
    pub fn new(
        ours: Arc<dyn Strategy + Send + Sync>,
        other: Arc<dyn Strategy + Send + Sync>,
        menus: Arc<dyn Offers + Send + Sync>,
        when: Kind,
        our_sizes: Kind,
    ) -> Borrow {
        Borrow { ours, other, menus, when, our_sizes, asked: Default::default() }
    }

    /// Whether the player to act asks the other file.
    pub fn borrows(&self, public: &PublicState<'_>) -> bool {
        self.is(&self.when, public)
    }

    fn is(&self, kind: &Kind, public: &PublicState<'_>) -> bool {
        kind.holds(words(public, &*self.menus, kind.asks_sizes()))
    }

    /// Decisions its seats have made, and how many of them were borrowed.
    pub fn counts(&self) -> [u64; 2] {
        [0, 1].map(|i| self.asked[i].load(Relaxed))
    }

    /// The other file's chances.
    fn borrowed(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if !self.is(&self.our_sizes, public) {
            return self.other.action_probs(public, hole, out);
        }
        let mut own = ActionProbs::new();
        self.other.action_probs(public, hole, &mut own);
        let state = rebuild(&config(public), public.history(), public.board());
        let mut moved: Vec<(Action, f64)> = Vec::new();
        for &(a, p) in own.as_slice() {
            let a = into_menu(&state, &*self.menus, a);
            match moved.iter_mut().find(|m| m.0 == a) {
                Some(m) => m.1 += p,
                None => moved.push((a, p)),
            }
        }
        moved.into_iter().for_each(|(a, p)| out.push(a, p));
    }
}

impl Strategy for Borrow {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        match self.borrows(public) {
            true => self.borrowed(public, hole, out),
            false => self.ours.action_probs(public, hole, out),
        }
    }

    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        match (self.borrows(public), self.is(&self.our_sizes, public)) {
            (false, _) => self.ours.action_prob_for_range(public, action, hands, out),
            (true, false) => self.other.action_prob_for_range(public, action, hands, out),
            (true, true) => {
                for (&hand, slot) in hands.iter().zip(out) {
                    let mut probs = ActionProbs::new();
                    self.borrowed(public, hand, &mut probs);
                    *slot = probs.prob(action);
                }
            }
        }
    }
}

/// What a searcher on top of a loan reads the others' moves with: at every decision the file that answers there, as it reads moves itself.
pub struct Reader {
    pub borrow: Arc<Borrow>,
    pub ours: Arc<dyn ActionModel + Send + Sync>,
    pub other: Arc<dyn ActionModel + Send + Sync>,
}

impl ActionModel for Reader {
    fn probs(&self, before: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let file = if self.borrow.borrows(before) { &self.other } else { &self.ours };
        file.probs(before, action, hands, out)
    }

    fn keeps_up(&self, at: &PublicState<'_>) -> bool {
        if self.borrow.borrows(at) { self.other.keeps_up(at) } else { self.ours.keeps_up(at) }
    }
}

/// `borrow` at the table: its borrowed moves drawn as the outside bot draws them, its own as our files' are.
pub fn agent(name: &str, borrow: Arc<Borrow>) -> Agent {
    Agent::new(name, move || Box::new(Seat { borrow: Arc::clone(&borrow), chances: Vec::new() }))
}

struct Seat {
    borrow: Arc<Borrow>,
    chances: Vec<(Action, f64)>,
}

impl Player for Seat {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        let (public, b, mut probs) = (PublicState::new(&state), &self.borrow, ActionProbs::new());
        let borrows = b.borrows(&public);
        b.asked[0].fetch_add(1, Relaxed);
        b.asked[1].fetch_add(u64::from(borrows), Relaxed);
        if borrows {
            b.borrowed(&public, view.hole(), &mut probs);
            self.chances = probs.as_slice().to_vec();
            return outside::plcp::reader::drawn_as_the_bot(view, &mut self.chances);
        }
        b.ours.action_probs(&public, view.hole(), &mut probs);
        self.chances = probs.as_slice().to_vec();
        let weights: Vec<f64> = self.chances.iter().map(|c| c.1).collect();
        self.chances[view.pick(&weights)].0
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(&self.chances)
    }
}

/// A version as the measuring programs name it: `KIND`, `KIND@sizes`, or `KIND@sizes:KIND` for where bets are moved into our menu.
pub fn version(text: &str) -> Result<(Kind, Kind), String> {
    let (kind, sizes) = match text.split_once("@sizes") {
        None => (text, "none"),
        Some((kind, "")) => (kind, "all"),
        Some((kind, at)) => (kind, at.strip_prefix(':').ok_or_else(|| format!("{text}: KIND@sizes or KIND@sizes:KIND"))?),
    };
    Ok((Kind::parse(kind)?, Kind::parse(sizes)?))
}

/// The name without its [`PREFIX`]: OURS, OTHER, the kind, and where bets are moved into our menu.
pub fn split(rest: &str) -> Result<(&str, &str, Kind, Kind), String> {
    let form = "borrow:OURS|OTHER&when=KIND[&sizes=ours[:KIND]]";
    let (files, options) = rest.rsplit_once("&when=").ok_or(form)?;
    let (kind, sizes) = match options.split_once("&sizes=") {
        None => (options, "none"),
        Some((kind, "ours")) => (kind, "all"),
        Some((kind, sizes)) => (kind, sizes.strip_prefix("ours:").ok_or_else(|| format!("sizes={sizes}: ours or ours:KIND"))?),
    };
    let (ours, other) = files.split_once('|').ok_or(form)?;
    Ok((ours, other, Kind::parse(kind)?, Kind::parse(sizes)?))
}

#[cfg(test)]
mod tests {
    use abstract_game::TableMenus;
    use arena::MatchConfig;
    use lbr::chumps::{CallOrRaise, UniformRandom};
    use nlhe::Config;

    use super::*;

    fn menus() -> Arc<TableMenus> {
        Arc::new(TableMenus::by_name("six-mwi").unwrap())
    }

    /// Seat 0 has the button, 1 and 2 the blinds, 3 is first to act.
    fn after(moves: &[Action]) -> State {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        let mut state = State::from_seed(&config, 1);
        moves.iter().for_each(|&a| state.apply(a).unwrap());
        state
    }

    fn is(kind: &str, state: &State) -> bool {
        let kind = Kind::parse(kind).unwrap();
        kind.holds(words(&PublicState::new(state), &*menus(), kind.asks_sizes()))
    }

    use Action::{Call, Check, Fold, RaiseTo};

    #[test]
    fn the_kinds_are_what_the_page_says() {
        let first = after(&[]);
        for (kind, answer) in [
            ("all", true), ("none", false), ("pre", true), ("flop", false), ("two", false), ("more", false), ("blinds", false),
            ("others", true), ("!others", false), ("foreign", false), ("!foreign", true), ("river+pre", true), ("pre.blinds", false),
            ("pre.!blinds", true), ("flop+pre.others", true), ("flop.pre+blinds", false),
        ] {
            assert_eq!(is(kind, &first), answer, "{kind}");
        }
        // The small blind, then a flop of three, then of two.
        assert!(is("blinds.pre", &after(&[Fold, Fold, Fold, Fold])));
        let three = [RaiseTo(250), Fold, Fold, Call, Fold, Call];
        assert!(is("flop.more.blinds", &after(&three)) && !is("two", &after(&three)));
        let two = [&three[..], &[Check, RaiseTo(400), Fold]].concat();
        assert!(!is("flop.two", &after(&two[..8])) && is("flop.two.blinds", &after(&two)));
        // Nobody has raised on the street: a limp and a check don't count, and each street starts anew.
        for (line, answer) in [(vec![Call], true), (vec![RaiseTo(250)], false), (two[..7].to_vec(), true), (two[..8].to_vec(), false)] {
            assert_eq!(is("unraised", &after(&line)), answer, "{line:?}");
        }
        for bad in ["", "rivers", "river+", "!", "all+river"] {
            assert!(Kind::parse(bad).is_err(), "{bad}");
        }
        for (kind, answer) in [("pre", true), ("pre.blinds+pre.limped", true), ("none", true), ("all", false), ("pre+flop", false), ("!flop", false)] {
            assert_eq!(Kind::parse(kind).unwrap().only_preflop(), answer, "{kind}");
        }
    }

    #[test]
    fn a_size_is_foreign_if_our_menu_doesnt_have_it() {
        // Ours opens to 2.5 only. 2.6 is within 10% (150 more than the big blind, or 160), 2.2 isn't.
        for (to, odd) in [(250, false), (260, false), (220, true), (350, true), (600, true), (10_000, false)] {
            let s = after(&[RaiseTo(to)]);
            assert_eq!((is("foreign", &s), is("odd-now", &s)), (odd, odd), "{to}");
        }
        // The first one that was met. The outside bot opens to 2, 2.5, 3.5 and 6; not to 3, and not to 9.
        for (to, small, theirs) in [(200, true, true), (300, false, false), (350, false, true), (900, false, false)] {
            let s = after(&[RaiseTo(to)]);
            assert!(is("foreign.met-pre", &s) && is("met-small", &s) == small && is("met-large", &s) != small, "{to}");
            assert_eq!(is("met-theirs", &s), theirs, "{to}");
        }
        // Later ones don't change it: half the pot on the flop after an open to 9.
        let line = after(&[RaiseTo(900), Fold, Fold, Fold, Fold, Call, Check, RaiseTo(925), Call]);
        assert!(is("foreign.met-pre.met-large.!met-theirs.!met-flop", &line));
        // A known open, then half the pot: between a third and three quarters, and the bot has it.
        let line = after(&[RaiseTo(250), Fold, Fold, Fold, Fold, Call, Check, RaiseTo(275)]);
        assert!(is("foreign.met-flop.met-theirs.!met-small.!met-large.!met-pre", &line));
        // A known raise over a foreign one: the foreign one is earlier. The one who made it hasn't met any.
        let s = after(&[RaiseTo(350), RaiseTo(1050)]);
        assert!(is("foreign.!odd-now", &s));
        let s = after(&[RaiseTo(350), RaiseTo(1050), Fold, Fold, Fold, Fold]);
        assert!(is("!foreign", &s));
        // The next street: the big blind, who is to act, met it before the flop, and faces nothing now.
        let line = [RaiseTo(350), Fold, Fold, Fold, Fold, Call];
        assert!(is("flop.foreign.!odd-now", &after(&line)));
        // Half the pot isn't one of our bets on a flop of two, a third of it is.
        let known = [RaiseTo(250), Fold, Fold, Fold, Fold, Call, Check];
        for (to, odd) in [(275, true), (182, false)] {
            assert_eq!(is("odd-now", &after(&[&known[..], &[RaiseTo(to)]].concat())), odd, "{to}");
        }
    }

    #[test]
    fn a_limp_is_a_call_before_any_raise_by_somebody_else() {
        for (line, answer) in [
            (vec![Fold], false), (vec![Call], true), (vec![RaiseTo(250), Call], false), (vec![Call, RaiseTo(400), Fold], true),
            // The one who limped is to act: nobody else has. Then the small blind's call counts for the big blind.
            (vec![Call, Fold, Fold, Fold, Fold, RaiseTo(400)], false), (vec![Fold, Fold, Fold, Fold, Call], true),
            // The big blind's check and calls after the flop are none.
            (vec![Fold, Fold, Fold, Fold, Call, Check, RaiseTo(100), Call], false),
        ] {
            assert_eq!(is("limped", &after(&line)), answer, "{line:?}");
        }
    }

    #[test]
    fn bets_are_moved_to_the_nearest_of_our_menu() {
        let menus = menus();
        let pre = after(&[]);
        for (from, to) in [(200, 250), (350, 250), (600, 250), (10_000, 10_000), (7_000, 10_000)] {
            assert_eq!(into_menu(&pre, &*menus, RaiseTo(from)), RaiseTo(to));
        }
        assert_eq!(into_menu(&pre, &*menus, Fold), Fold);
        // Four raises before the flop: our menu has no other but all in. After an all in in a pot of three, none at all.
        let line = after(&[RaiseTo(250), RaiseTo(750), RaiseTo(1700), RaiseTo(4000)]);
        assert_eq!(into_menu(&line, &*menus, RaiseTo(6400)), RaiseTo(10_000));
        // Its chances are added up, and a range is answered as each hand.
        let sized = Borrow::new(Arc::new(CallOrRaise), Arc::new(UniformRandom::Kinds), menus, Kind::parse("all").unwrap(), Kind::parse("pre").unwrap());
        let public = PublicState::new(&pre);
        let mut probs = ActionProbs::new();
        sized.action_probs(&public, [0, 1], &mut probs);
        assert!((probs.total() - 1.0).abs() < 1e-12);
        for &(a, p) in probs.as_slice() {
            let mut out = [0.0; 2];
            sized.action_prob_for_range(&public, a, &[[0, 1], [30, 40]], &mut out);
            assert!((out[0] - p).abs() < 1e-12 && matches!(a, Fold | Call | RaiseTo(250 | 10_000)));
        }
        // After the flop this one keeps the other's own bets.
        let flop = after(&[RaiseTo(250), Fold, Fold, Fold, Fold, Call]);
        let (public, mut kept, mut own) = (PublicState::new(&flop), ActionProbs::new(), ActionProbs::new());
        sized.action_probs(&public, [0, 1], &mut kept);
        UniformRandom::Kinds.action_probs(&public, [0, 1], &mut own);
        assert_eq!(kept.as_slice(), own.as_slice());
    }

    #[test]
    fn everything_borrowed_is_the_other_and_nothing_is_ours() {
        let borrow = |kind: &str| {
            Borrow::new(Arc::new(CallOrRaise), Arc::new(UniformRandom::Kinds), menus(), Kind::parse(kind).unwrap(), Kind::parse("none").unwrap())
        };
        let played = |seat: Agent| {
            let mut config = MatchConfig::new(&[0, 1, 1, 1, 1, 1], 200, 7);
            config.threads = 2;
            let r = arena::run_match(&config, &[seat, crate::agents::strategy_agent("rest", CallOrRaise)]).unwrap();
            serde_json::json!(r.results)
        };
        let ours = played(crate::agents::answering_strategy_agent("x", CallOrRaise));
        let other = played(outside::plcp::reader::agent_beside("x", Arc::new(UniformRandom::Kinds)));
        assert_ne!(ours, other);
        assert_eq!(played(agent("x", Arc::new(borrow("none")))), ours);
        assert_eq!(played(agent("x", Arc::new(borrow("all")))), other);
        // Three ways to say everything after the flop.
        let post = ["!pre", "flop+turn+river", "two+more"].map(|k| played(agent("x", Arc::new(borrow(k)))));
        assert!(post[0] == post[1] && post[1] == post[2] && post[0] != ours && post[0] != other);
    }

    #[test]
    fn a_name_says_the_two_files_and_the_kind() {
        let (ours, other, kind, sizes) = split("blueprint:a.bps?tables=t&read=never-all-in|plcp:b?tables=u&when=river&sizes=ours").unwrap();
        assert_eq!((ours, other), ("blueprint:a.bps?tables=t&read=never-all-in", "plcp:b?tables=u"));
        let parsed = |k: [&str; 2]| k.map(|k| Kind::parse(k).unwrap());
        assert_eq!([kind, sizes], parsed(["river", "all"]));
        for (name, kinds) in [("a|b&when=river", ["river", "none"]), ("a|b&when=all&sizes=ours:pre+flop", ["all", "pre+flop"])] {
            let (_, _, kind, sizes) = split(name).unwrap();
            assert_eq!([kind, sizes], parsed(kinds));
        }
        for (name, kinds) in [("flop", ["flop", "none"]), ("all@sizes", ["all", "all"]), ("all@sizes:pre", ["all", "pre"])] {
            let (kind, sizes) = version(name).unwrap();
            assert_eq!([kind, sizes], parsed(kinds));
        }
        assert!(version("all@sizespre").is_err() && version("all@sizes:").is_err());
        for bad in ["a|b", "a&when=river", "a|b&when=river&sizes=theirs", "a|b&when=river&sizes=ours:", "a|b&when=sometimes"] {
            assert!(split(bad).is_err(), "{bad}");
        }
    }
}

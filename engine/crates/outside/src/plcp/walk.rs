//! The bot's own game beside the real one.
//!
//! The bot knows a few bet sizes a street. It follows a hand in its own game, where every bet that isn't
//! one of its sizes is read as one that is, and its file is asked about the situation it has reached
//! there. Its moves there are turned back into chips by their share of the pot.
//!
//! How a bet is read ([`Walk::step`]):
//!
//! - A size is `(what the bet is raised to - the bet before) / (the pot after calling)`.
//! - The bot's own earlier raise is the size nearest to it.
//! - Someone else's raise is one of the two sizes around it: the smaller one if its pseudo-harmonic
//!   chance is at least half (Ganzfried and Sandholm, 2013). Below the smallest size it is the smallest.
//!   All in counts as a size only if the raise leaves at most half the pot behind.
//! - If that would leave the two games out of step (somebody else to act, another street, other players all in
//!   or out), it is the nearest move that keeps them in step. If there is none, the bot is **lost** for
//!   the rest of the hand and plays its rule ([`crate::plcp::rule`]).

use lbr::PublicState;
use nlhe::{Action, Config, Deal, State, Street};

/// The most moves a situation of the bot's game has: fold, call, four sizes and all in.
pub const MAX_MOVES: usize = 7;
/// Raises a street its game has at most.
const MAX_RAISES: [u32; 4] = [4, 3, 3, 3];
/// All in counts as a size when at most this share of the pot stays behind.
const ALL_IN_BEHIND: f64 = 0.5;

/// Its sizes for the first, second, third and later raise of a street. All in comes after them.
fn sizes(street: Street, raises: u32) -> &'static [f32] {
    match (street, raises) {
        (Street::Preflop, 0) => &[0.4, 0.6, 1.0, 2.0],
        (Street::Preflop, 1) => &[0.75, 1.25],
        (Street::Preflop, 2) => &[1.0],
        (Street::Preflop, _) => &[],
        (_, 0) => &[0.5, 1.0],
        _ => &[1.0],
    }
}

/// The moves of a situation, in the order the file counts them.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Moves {
    list: [Action; MAX_MOVES],
    n: usize,
}

impl Moves {
    /// No moves.
    pub fn none() -> Moves {
        Moves {
            list: [Action::Fold; MAX_MOVES],
            n: 0,
        }
    }

    fn push(&mut self, a: Action) {
        self.list[self.n] = a;
        self.n += 1;
    }

    pub fn as_slice(&self) -> &[Action] {
        &self.list[..self.n]
    }
}

/// What a raise is measured by: the pot after calling, and the bet before.
struct Pot {
    after_call: u32,
    bet: u32,
}

impl Pot {
    fn at(s: &State) -> Pot {
        let call = s.legal_actions().call.unwrap_or(0);
        Pot {
            after_call: s.pot() + call,
            bet: s.max_bet(),
        }
    }

    fn size(&self, to: u32) -> f64 {
        (to as f64 - self.bet as f64) / self.after_call as f64
    }
}

fn all_in(s: &State) -> u32 {
    let seat = s.current_player().expect("someone is to act");
    s.bets()[seat] + s.stacks()[seat]
}

/// Check, or call.
pub fn passive(s: &State) -> Action {
    if s.legal_actions().check {
        Action::Check
    } else {
        Action::Call
    }
}

/// The bot's moves in a situation of its game after `raises` raises on the street.
fn moves(s: &State, raises: u32) -> Moves {
    let legal = s.legal_actions();
    let mut out = Moves::none();
    if legal.fold {
        out.push(Action::Fold);
    }
    out.push(passive(s));
    let street = s.street();
    let Some(range) = legal.raise.filter(|_| raises < MAX_RAISES[street.index()]) else {
        return out;
    };
    let pot = Pot::at(s);
    let mut last = 0;
    for f in sizes(street, raises) {
        let to = pot.bet + (f * pot.after_call as f32).round() as u32;
        let to = to.clamp(range.min_to, range.max_to);
        if to != last {
            out.push(Action::RaiseTo(to));
            last = to;
        }
    }
    if last != range.max_to {
        out.push(Action::RaiseTo(range.max_to));
    }
    out
}

/// The key of the entry for the betting `line` and a card group.
#[inline(always)]
pub fn key(line: u64, group: usize) -> u64 {
    const GOLDEN: u64 = 0x9E37_79B9_7F4A_7C15;
    let mut z = line ^ (group as u64 + 1).wrapping_mul(GOLDEN);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    (z ^ (z >> 31)) | 1
}

/// The seats that are all in in `game` but not in `real`, one bit each.
fn short(game: &State, real: &State) -> u8 {
    let seats = (0..game.num_players()).filter(|&p| game.is_all_in(p) && !real.is_all_in(p));
    seats.fold(0, |m, p| m | 1 << p)
}

/// Where the bot is in its own game.
#[derive(Clone, Debug)]
pub struct Walk {
    /// Its own game.
    game: State,
    /// Raises on this street of its game.
    raises: u32,
    /// The number of the betting so far in its game, half of an entry's key.
    line: u64,
    /// A bet so far wasn't one of its sizes, or was read as another move.
    pub strange: bool,
    /// No move of its game keeps it in step with the real one any more.
    pub lost: bool,
    /// The first move of the hand that made it `strange`, and the one that lost it.
    pub strange_at: Option<usize>,
    pub lost_at: Option<usize>,
    /// Ours, not the bot's: seats that are all in in its game but not in the real one, one bit each. `None`: the
    /// bot as it is ([`Walk::with_shoves`]).
    shoved: Option<u8>,
    /// Shoves are read before the flop too.
    early: bool,
    /// For a measurement ([`Walk::blunt`]).
    blunt: [bool; 3],
}

impl Walk {
    fn new(start: State) -> Walk {
        Walk {
            game: start,
            raises: 0,
            line: 0x243F_6A88_85A3_08D3,
            strange: false,
            lost: false,
            strange_at: None,
            lost_at: None,
            shoved: None,
            early: false,
            blunt: [false; 3],
        }
    }

    /// The bot's place in its own game for the player to act in `public`, and the real game there.
    /// Every seat's place is its own, because its own raises are read in another way.
    pub fn to(public: &PublicState<'_>) -> (Walk, State) {
        Walk::through(public, None, false, [false; 3])
    }

    /// [`Walk::to`] of a bot that knows only one size of somebody else's first raise before the flop and one of the second, and all
    /// in: of its own sizes the one nearest to our trees' bet (2.5 big blinds, 3 from the small blind, 1.5 more a limper; three times
    /// the raise). `which` it misreads: first raises below that size, first raises
    /// above it, second raises. It answers the same as the bot where it reads the same. Only for a measurement
    /// (`docs/research/runs/outside_bot/FOREIGN_AT_WEAK_TABLES.md`).
    pub fn blunt(public: &PublicState<'_>, which: [bool; 3]) -> (Walk, State) {
        Walk::through(public, None, false, which)
    }

    /// [`Walk::to`], and where the bot would be lost because its game has no raise but all in, somebody else's
    /// raise is read as all in. Its call there is all in too. Before the flop only if `early`.
    pub fn with_shoves(public: &PublicState<'_>, early: bool) -> (Walk, State) {
        Walk::through(public, Some(0), early, [false; 3])
    }

    fn through(public: &PublicState<'_>, shoved: Option<u8>, early: bool, blunt: [bool; 3]) -> (Walk, State) {
        let own = public.current_player().expect("someone is to act");
        let config = Config::new(
            public.starting_stacks(),
            public.small_blind(),
            public.big_blind(),
            public.ante(),
            public.button(),
        )
        .expect("the public state's table");
        // The betting never reads the cards: any will do.
        let cards = |i: usize| [2 * i as u8, 2 * i as u8 + 1];
        let holes: Vec<[u8; 2]> = (0..public.num_players()).map(cards).collect();
        let deal = Deal::new(&holes, [47, 48, 49, 50, 51]).expect("different cards");
        let mut real = State::new(&config, deal).expect("different cards");
        let mut walk = Walk::new(real.clone());
        (walk.shoved, walk.early, walk.blunt) = (shoved, early, blunt);
        for (i, m) in public.history().iter().enumerate() {
            let mut after = real.clone();
            after.apply(m.action).expect("a hand that was played");
            walk.step(&real, m.action, &after, m.seat as usize == own);
            walk.strange_at = walk.strange_at.or(walk.strange.then_some(i));
            walk.lost_at = walk.lost_at.or(walk.lost.then_some(i));
            real = after;
        }
        (walk, real)
    }

    /// The bot's moves where it is.
    pub fn moves(&self) -> Moves {
        moves(&self.game, self.raises)
    }

    /// The key of the entry for a card group.
    #[inline]
    pub fn key(&self, group: usize) -> u64 {
        key(self.line, group)
    }

    /// The number of the betting so far (the same for every card group).
    pub fn line(&self) -> u64 {
        self.line
    }

    /// Follows a real move: `a` at `before`, which leads to `after`.
    fn step(&mut self, before: &State, a: Action, after: &State, own: bool) {
        if self.lost {
            return;
        }
        let list = self.moves();
        let (read, exact) = self.read(&list, before, a, own);
        let i = self.in_step(&list, before, a, after, read);
        let Some(i) = i.or_else(|| self.as_a_shove(&list, a, after, own)) else {
            self.lost = true;
            return;
        };
        self.strange |= !exact || i != read;
        self.play(i, list.as_slice()[i]);
        if let Some(shoved) = &mut self.shoved {
            *shoved = short(&self.game, after);
        }
    }

    /// Makes the move `m`, number `i` of [`Walk::moves`], in its own game.
    fn play(&mut self, i: usize, m: Action) {
        let line = (self.line.rotate_left(23) ^ (i as u64 + 1)).wrapping_mul(0x9E37_79B9_7F4A_7C15);
        self.line = line ^ (line >> 29);
        let street = self.game.street();
        self.game.apply(m).expect("a move of its own game");
        if self.game.street() != street {
            self.raises = 0;
        } else if matches!(m, Action::RaiseTo(_)) {
            self.raises += 1;
        }
    }

    /// The start of its own game: six seats of 100 big blinds.
    pub fn start() -> Walk {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("its table");
        Walk::new(State::from_seed(&config, 0))
    }

    /// Every place one move further in its own game where somebody is to act.
    pub fn next(&self) -> impl Iterator<Item = Walk> + '_ {
        let list = self.moves();
        (0..list.n).filter_map(move |i| {
            let mut walk = self.clone();
            walk.play(i, list.list[i]);
            (!walk.game.is_terminal()).then_some(walk)
        })
    }

    /// Its own game after move `i` of [`Walk::moves`], also when the hand ends there.
    pub fn after(&self, i: usize) -> Walk {
        let mut walk = self.clone();
        walk.play(i, self.moves().list[i]);
        walk
    }

    /// Its own game.
    pub fn game(&self) -> &State {
        &self.game
    }

    pub fn street(&self) -> Street {
        self.game.street()
    }

    /// Which of `list` a real move is read as, before looking whether the two games stay in step, and
    /// whether it is that move exactly.
    fn read(&self, list: &Moves, before: &State, a: Action, own: bool) -> (usize, bool) {
        let list = list.as_slice();
        let passive = usize::from(list[0] == Action::Fold);
        let to = match a {
            Action::Fold => return (0, passive == 1),
            Action::Check | Action::Call => return (passive, true),
            Action::RaiseTo(to) => to,
        };
        let pot = Pot::at(before);
        let x = pot.size(to);
        let here = Pot::at(&self.game);
        let raises = list.iter().enumerate().filter_map(|(i, m)| match m {
            Action::RaiseTo(to) => Some((i, *to)),
            _ => None,
        });
        if own {
            let mut best: Option<(usize, f64)> = None;
            for (i, to) in raises {
                let far = (here.size(to) - x).abs();
                if best.is_none_or(|b| far < b.1) {
                    best = Some((i, far));
                }
            }
            return best.map_or((passive, false), |b| (b.0, true));
        }
        let most = all_in(&self.game);
        let seat = before.current_player().expect("someone is to act");
        let one = self.one_size(before, seat, list);
        let raises = raises.filter(|&(_, to)| to == most || one.is_none_or(|(one, [less, more])| to == one || if to < one { !less } else { !more }));
        let left = (all_in(before) - to) as f64;
        let pot_after = (before.pot() + to - before.bets()[seat]) as f64;
        let all_in_counts =
            left <= ALL_IN_BEHIND * pot_after || raises.clone().all(|(_, to)| to == most);
        let (mut below, mut below_size) = (passive, 0.0);
        for (i, to) in raises {
            if to == most && !all_in_counts {
                continue;
            }
            let size = here.size(to);
            if (x - size).abs() < 1e-9 {
                return (i, true);
            }
            if x < size {
                if below == passive {
                    return (i, false);
                }
                let lower = ((size - x) * (1.0 + below_size)) / ((size - below_size) * (1.0 + x));
                return (if lower >= 0.5 { below } else { i }, false);
            }
            (below, below_size) = (i, size);
        }
        // Above the largest size.
        (below, true)
    }

    /// The size nearest to our trees' that a [`Walk::blunt`] bot knows for this raise by `seat`, and whether it doesn't know those
    /// below it and those above it; `None`: it knows all of its sizes.
    fn one_size(&self, before: &State, seat: usize, list: &[Action]) -> Option<(u32, [bool; 2])> {
        let [less, more, again] = self.blunt;
        let unknown = match self.raises {
            0 => [less, more],
            1 => [again; 2],
            _ => return None,
        };
        if self.game.street() != Street::Preflop || unknown == [false; 2] {
            return None;
        }
        let blind = before.big_blind();
        let ours = if self.raises == 0 {
            let limpers = before.history().iter().filter(|m| m.action == Action::Call).count() as u32;
            // The small blind's own call isn't a limp in front of it.
            let first = if seat == before.small_blind_seat() { 6 } else { 5 };
            blind * (first + 3 * limpers) / 2
        } else {
            3 * before.max_bet()
        };
        let (pot, here, most) = (Pot::at(before), Pot::at(&self.game), all_in(&self.game));
        let x = pot.size(ours);
        let far = |to: u32| (here.size(to) / x).ln().abs();
        let sizes = list.iter().filter_map(|m| match m {
            Action::RaiseTo(to) if *to != most => Some(*to),
            _ => None,
        });
        sizes.min_by(|&a, &b| far(a).total_cmp(&far(b))).map(|one| (one, unknown))
    }

    /// The all-in move, or the call of one, that `a` is read as (see [`Walk::with_shoves`]).
    fn as_a_shove(&self, list: &Moves, a: Action, after: &State, own: bool) -> Option<usize> {
        let before = self.shoved.filter(|_| !own && (self.early || self.game.street() != Street::Preflop))?;
        let seat = self.game.current_player().expect("someone is to act");
        let raise = |m: &Action| matches!(m, Action::RaiseTo(_));
        let i = match a {
            Action::RaiseTo(_) => list.as_slice().iter().rposition(raise)?,
            Action::Fold => 0,
            _ => usize::from(list.list[0] == Action::Fold),
        };
        if (a == Action::Fold) != (list.list[i] == Action::Fold) {
            return None;
        }
        let mut game = self.game.clone();
        game.apply(list.list[i]).expect("a move of its own game");
        let same = (0..game.num_players()).all(|p| game.is_folded(p) == after.is_folded(p) && (game.is_all_in(p) || !after.is_all_in(p)));
        let on = !game.is_terminal() && !after.is_terminal() && game.street() == after.street();
        let shoved = short(&game, after) & !(before | 1 << seat) == 0;
        (same && on && shoved && game.current_player() == after.current_player()).then_some(i)
    }

    /// `read` if it keeps the two games in step, else the nearest move that does.
    fn in_step(
        &self,
        list: &Moves,
        before: &State,
        a: Action,
        after: &State,
        read: usize,
    ) -> Option<usize> {
        let stays = |m: Action| {
            let mut game = self.game.clone();
            game.apply(m).expect("a move of its own game");
            game.is_terminal() == after.is_terminal()
                && (0..game.num_players()).all(|p| {
                    game.is_folded(p) == after.is_folded(p)
                        && game.is_all_in(p) == after.is_all_in(p)
                })
                && (game.is_terminal()
                    || (game.current_player() == after.current_player()
                        && game.street() == after.street()))
        };
        let list = list.as_slice();
        if stays(list[read]) {
            return Some(read);
        }
        let here = Pot::at(&self.game);
        let x = match a {
            Action::RaiseTo(to) => Pot::at(before).size(to),
            _ => 0.0,
        };
        let mut best: Option<(usize, f64)> = None;
        for (i, &m) in list.iter().enumerate() {
            if (m == Action::Fold) != (a == Action::Fold) || !stays(m) {
                continue;
            }
            let size = match m {
                Action::RaiseTo(to) => here.size(to),
                _ => 0.0,
            };
            let far = (size - x).abs();
            if best.is_none_or(|b| far < b.1) {
                best = Some((i, far));
            }
        }
        best.map(|b| b.0)
    }

    /// The bot's moves as moves of the real game, in the same order. Two may become the same one.
    pub fn real_moves(&self, list: &Moves, real: &State) -> Moves {
        let mut out = Moves::none();
        let legal = real.legal_actions();
        let (pot, here, most) = (Pot::at(real), Pot::at(&self.game), all_in(&self.game));
        for &m in list.as_slice() {
            out.push(match (m, legal.raise) {
                (Action::Fold, _) if legal.fold => Action::Fold,
                (Action::Call, Some(range)) if self.shoved.is_some_and(|s| s != 0) => Action::RaiseTo(range.max_to),
                (Action::RaiseTo(to), Some(range)) => Action::RaiseTo(if to == most {
                    range.max_to
                } else {
                    let chips = (here.size(to) * pot.after_call as f64).round() as u32;
                    (pot.bet + chips).clamp(range.min_to, range.max_to)
                }),
                _ => passive(real),
            });
        }
        out
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Six seats of 100 big blinds, the button in seat 0: seat 3 is first to act.
    fn start() -> State {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        State::from_seed(&config, 1)
    }

    fn after(actions: &[Action]) -> State {
        let mut s = start();
        actions.iter().for_each(|&a| s.apply(a).unwrap());
        s
    }

    fn at(actions: &[Action]) -> (Walk, State) {
        Walk::to(&PublicState::new(&after(actions)))
    }

    use Action::{Call, Check, Fold, RaiseTo};

    #[test]
    fn its_sizes_before_the_flop() {
        let (walk, real) = at(&[]);
        // 150 in the pot and 100 to call: 40%, 60%, 100% and 200% of 250 on top of 100.
        let first = [
            Fold,
            Call,
            RaiseTo(200),
            RaiseTo(250),
            RaiseTo(350),
            RaiseTo(600),
            RaiseTo(10_000),
        ];
        assert_eq!(walk.moves().as_slice(), first);
        assert_eq!(walk.real_moves(&walk.moves(), &real).as_slice(), first);
        assert!(!walk.strange && !walk.lost);
        // 40% of the pot is 200, the least a raise may be.
        let (walk, _) = at(&[RaiseTo(250)]);
        assert_eq!(
            walk.moves().as_slice(),
            [Fold, Call, RaiseTo(738), RaiseTo(1063), RaiseTo(10_000)]
        );
        assert!(!walk.strange);
    }

    #[test]
    fn a_strange_raise_is_read_as_the_nearer_size_and_its_answers_scale() {
        // 300 is 80% of the pot: between 60% and 100%, and nearer to 100% by the pseudo-harmonic rule.
        let lower = (1.0 - 0.8) * 1.6 / ((1.0 - 0.6) * 1.8);
        assert!(lower < 0.5);
        let (walk, real) = at(&[RaiseTo(300)]);
        assert!(walk.strange);
        assert_eq!(walk.line(), at(&[RaiseTo(350)]).0.line());
        // It thinks 350 has been bet, so 75% of the pot is 975 there. Here it is 300 + 0.75 x 750.
        let menu = walk.moves();
        assert_eq!(menu.as_slice()[2], RaiseTo(988));
        let share = (988.0 - 350.0) / 850.0;
        assert_eq!(
            walk.real_moves(&menu, &real).as_slice()[2],
            RaiseTo(300 + (share * 750.0f64).round() as u32)
        );
    }

    #[test]
    fn the_smallest_raise_is_never_read_as_a_call() {
        let hand = [Call, Fold, Fold, Fold, Fold, Check, RaiseTo(101)];
        let flop = after(&hand[..6]);
        assert_eq!(flop.street(), Street::Flop);
        let (walk, _) = at(&hand);
        let (smallest, _) = at(&[Call, Fold, Fold, Fold, Fold, Check, RaiseTo(125)]);
        assert!(walk.strange && !smallest.strange);
        assert_eq!(walk.line(), smallest.line());
    }

    #[test]
    fn its_own_raise_is_the_size_it_came_from() {
        // Seat 3 raised to 300 itself: its own size nearest to it is 350, and nothing is strange then.
        let hand = [RaiseTo(300), Fold, Fold, Fold, Fold, RaiseTo(1100)];
        let mut own = at(&hand[..5]).0;
        assert!(own.strange);
        own = Walk::new(start());
        let mut real = start();
        for &a in &hand[..5] {
            let mut next = real.clone();
            next.apply(a).unwrap();
            own.step(&real, a, &next, real.current_player() == Some(3));
            real = next;
        }
        assert!(!own.strange);
        assert_eq!(own.line(), at(&hand[..5]).0.line());
    }

    #[test]
    fn a_raise_it_has_no_move_for_loses_the_hand() {
        // After three raises only all in is left in its game. With two players, reading the fourth one as
        // a call would end the street, and as all in would end the betting.
        let mut on = vec![
            RaiseTo(200),
            Fold,
            Fold,
            Fold,
            Fold,
            RaiseTo(400),
            RaiseTo(700),
        ];
        assert!(!at(&on).0.lost);
        on.push(RaiseTo(1200));
        assert!(at(&on).0.lost);
        // It doesn't find back.
        on.extend([Call, RaiseTo(1200)]);
        assert!(at(&on).0.lost);
    }

    #[test]
    fn a_blunt_one_reads_every_open_as_one_size_and_every_re_raise_as_another() {
        let only = |which, on: &[Action]| Walk::blunt(&PublicState::new(&after(on)), which).0.line();
        let blunt = |on: &[Action]| only([true; 3], on);
        let line = |on: &[Action]| at(on).0.line();
        let open = line(&[RaiseTo(250)]);
        for to in [200, 250, 300, 350, 600, 900] {
            assert_eq!(blunt(&[RaiseTo(to)]), open, "{to}");
            assert!(to == 250 || line(&[RaiseTo(to)]) != open, "{to}");
        }
        assert_eq!(blunt(&[RaiseTo(10_000)]), line(&[RaiseTo(10_000)]));
        // From the small blind the size next to 3 big blinds: the whole pot, which is 3 there.
        let folds = [Fold; 4];
        let small_blind = |to| [&folds[..], &[RaiseTo(to)]].concat();
        assert_eq!(blunt(&small_blind(200)), line(&small_blind(300)));
        // A re-raise of 1.25 pots is read as the one of 0.75, which is about three times the raise.
        assert_eq!(blunt(&[RaiseTo(250), RaiseTo(1063)]), line(&[RaiseTo(250), RaiseTo(738)]));
        // One of the two alone.
        let both = [RaiseTo(200), RaiseTo(875)];
        assert_eq!(only([true, true, false], &both[..1]), open);
        assert_eq!(only([false, false, true], &both[..1]), line(&both[..1]));
        assert_eq!(only([true, true, false], &[RaiseTo(250), RaiseTo(1063)]), line(&[RaiseTo(250), RaiseTo(1063)]));
        assert_eq!(only([false, false, true], &[RaiseTo(250), RaiseTo(1063)]), line(&[RaiseTo(250), RaiseTo(738)]));
        for (to, less, more) in [(200, 250, 200), (350, 350, 250), (600, 600, 250), (250, 250, 250)] {
            assert_eq!(only([true, false, false], &[RaiseTo(to)]), line(&[RaiseTo(less)]), "{to}");
            assert_eq!(only([false, true, false], &[RaiseTo(to)]), line(&[RaiseTo(more)]), "{to}");
        }
        // The third raise and everything after the flop are read as ever, and so are its own raises.
        let third = [RaiseTo(250), RaiseTo(738), RaiseTo(2364)];
        assert_eq!(blunt(&third), line(&third));
        let own = [RaiseTo(600), Fold, Fold, Fold, Fold, Call, Check];
        assert_eq!(blunt(&own), line(&own));
    }

    #[test]
    fn with_shoves_that_raise_is_all_in_and_so_is_the_call() {
        let mut on = vec![RaiseTo(200), Fold, Fold, Fold, Fold, RaiseTo(400), RaiseTo(700)];
        let early = |on: &[Action], early| Walk::with_shoves(&PublicState::new(&after(on)), early);
        // Nothing changes before it.
        assert_eq!(early(&on, true).0.line(), at(&on).0.line());
        on.push(RaiseTo(1200));
        let (walk, real) = early(&on, true);
        assert!(walk.strange && !walk.lost);
        let moves = walk.real_moves(&walk.moves(), &real);
        assert_eq!(moves.as_slice(), [Fold, RaiseTo(10_000)]);
        // The same place in its game as a real shove, where the call is a call.
        on[7] = RaiseTo(10_000);
        let (shove, real) = at(&on);
        assert_eq!(shove.line(), walk.line());
        assert_eq!(shove.real_moves(&shove.moves(), &real).as_slice(), [Fold, Call]);
        // Only after the flop: lost, as the bot is.
        on[7] = RaiseTo(1200);
        assert!(early(&on, false).0.lost);
    }
}

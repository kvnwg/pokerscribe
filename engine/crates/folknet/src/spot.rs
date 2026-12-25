//! The spot a player decides in, as numbers for the network: where they sit, who has done what,
//! what it costs, how the board looks. Only what everybody at the table sees.
//!
//! The recorded hands don't say how deep the players sat, so nothing here is about stacks.

use arena::View;
use nlhe::{Action, Card, Street};

/// Numbers in a spot before the flop, and after it.
pub const BEFORE: usize = 40;
pub const AFTER: usize = 62;

/// Numbers for the player's own mood ([`crate::past`]).
pub const MOODS: usize = 6;

/// Kinds of bet: a first raise (in big blinds beyond one for each limper), a re-raise (times the
/// bet), a bet after the flop (times the pot), a raise after the flop (times the bet).
pub const SIZE_KINDS: usize = 4;

/// What happened so far, read from the moves.
struct Story {
    /// This street's raises (a bet is one), the calls since the last of them and the checks.
    raises: usize,
    callers: usize,
    checks: usize,
    limps: usize,
    /// Who raised last on this street, and on an earlier one.
    last: Option<usize>,
    led: Option<usize>,
    /// How big the last raise of this street was, as a part of the pot it was made into.
    push: f64,
    /// Raises on every street.
    on: [usize; 4],
    /// What the player to act did on every street: checked, called, raised.
    mine: [[bool; 3]; 4],
}

fn story(view: &View<'_>) -> Story {
    let (me, now) = (view.seat(), view.street());
    let mut s = Story {
        raises: 0,
        callers: 0,
        checks: 0,
        limps: 0,
        last: None,
        led: None,
        push: 0.0,
        on: [0; 4],
        mine: [[false; 3]; 4],
    };
    let blinds = [(view.small_blind_seat(), view.small_blind()), (view.big_blind_seat(), view.big_blind())];
    let mut bets = [0.0; nlhe::MAX_PLAYERS];
    blinds.iter().for_each(|&(seat, x)| bets[seat] = x as f64);
    let mut pot: f64 = bets.iter().sum();
    let mut street = Street::Preflop;
    for m in view.history() {
        if m.street != street {
            street = m.street;
            bets = [0.0; nlhe::MAX_PLAYERS];
            s.led = s.last.or(s.led);
            (s.raises, s.callers, s.checks, s.last, s.push) = (0, 0, 0, None, 0.0);
        }
        let (seat, added) = (m.seat as usize, m.added as f64);
        let high = bets.iter().fold(0.0f64, |a, &b| a.max(b));
        let i = street.index();
        match m.action {
            Action::RaiseTo(to) => {
                let owed = high - bets[seat];
                s.push = (to as f64 - high) / (pot + owed);
                (s.raises, s.callers, s.last) = (s.raises + 1, 0, Some(seat));
                s.on[i] += 1;
            }
            Action::Call if street == Street::Preflop && s.raises == 0 => s.limps += 1,
            Action::Call => s.callers += 1,
            Action::Check => s.checks += 1,
            Action::Fold => {}
        }
        if seat == me {
            match m.action {
                Action::Check => s.mine[i][0] = true,
                Action::Call => s.mine[i][1] = true,
                Action::RaiseTo(_) => s.mine[i][2] = true,
                Action::Fold => {}
            }
        }
        bets[seat] += added;
        pot += added;
    }
    if now != street {
        // The street has just begun: nobody has acted on it.
        s.led = s.last.or(s.led);
        (s.raises, s.callers, s.checks, s.last, s.push) = (0, 0, 0, None, 0.0);
    }
    s
}

/// `ln(1 + x)` near enough, from sums and products only, so it is the same on every machine:
/// 0 at 0, 1 at 1, 2 at 3, 3 at 7, straight lines between.
fn doublings(x: f64) -> f32 {
    let (mut y, mut n) = (1.0 + x.max(0.0), 0.0);
    while y >= 2.0 {
        y /= 2.0;
        n += 1.0;
    }
    (n + y - 1.0) as f32
}

/// Writes numbers one after the other.
struct Pen<'a> {
    out: &'a mut [f32],
    at: usize,
}

impl Pen<'_> {
    fn put(&mut self, x: f32) {
        self.out[self.at] = x;
        self.at += 1;
    }
    fn yes(&mut self, x: bool) {
        self.put(x as u8 as f32);
    }
    /// One of `n`, the last standing for everything above.
    fn one_of(&mut self, x: usize, n: usize) {
        (0..n).for_each(|i| self.yes(x.min(n - 1) == i));
    }
}

/// The spot before the flop.
pub fn before(view: &View<'_>, out: &mut [f32; BEFORE]) {
    let s = story(view);
    let (me, n) = (view.seat(), view.num_players());
    let bb = view.big_blind() as f64;
    // 0 the first to act, then on to the button, the small and the big blind.
    let place = |seat: usize| (seat + n - view.big_blind_seat() + n - 1) % n;
    let owed = view.to_call() as f64;
    let (pot, bet) = (view.pot() as f64, view.max_bet() as f64);
    let mut p = Pen { out, at: 0 };
    p.one_of(place(me), 6);
    p.one_of(s.raises, 5);
    p.yes(s.limps >= 1);
    p.yes(s.limps >= 2);
    p.yes(s.limps >= 3);
    p.yes(s.callers >= 1);
    p.yes(s.callers >= 2);
    p.yes(s.mine[0][1]);
    p.yes(s.mine[0][2]);
    p.yes(owed == 0.0);
    p.put(doublings(bet / bb - 1.0));
    p.put((owed / (pot + owed).max(1.0)) as f32 * 2.0);
    p.put(doublings(owed / bb));
    p.put(doublings(pot / bb));
    p.put(s.push.min(3.0) as f32);
    // Who raised last: their place, and whether they act after us once the flop is out.
    let raiser = s.last;
    let theirs = raiser.map_or(9, place);
    p.yes(theirs == 0);
    p.yes(theirs == 1);
    p.yes(theirs == 2);
    p.yes(theirs == 3);
    p.yes(theirs == 4 || theirs == 5);
    let after = |seat: usize| (seat + n - view.button() - 1) % n;
    p.yes(raiser.is_some_and(|r| after(r) > after(me)));
    // Who is still in, and who hasn't acted since the last raise.
    let live = (0..n).filter(|&q| !view.is_folded(q)).count();
    p.put(live as f32 / 3.0);
    let entered = (0..n).filter(|&q| q != me && !view.is_folded(q) && view.history().iter().any(|m| m.seat as usize == q)).count();
    p.put(entered as f32 / 2.0);
    // In a small raise is worth another look: the steps people see.
    p.yes(s.raises == 1 && bet < 2.6 * bb);
    p.yes(s.raises == 1 && bet >= 3.6 * bb);
    p.yes(s.raises == 1 && bet >= 5.5 * bb);
    debug_assert_eq!(p.at, BEFORE);
}

/// How the board looks.
fn texture(p: &mut Pen<'_>, board: &[Card]) {
    let mut on = [0u8; 13];
    let mut suits = [0u8; 4];
    for &c in board {
        on[(c / 4) as usize] += 1;
        suits[(c % 4) as usize] += 1;
    }
    let distinct = on.iter().filter(|&&k| k > 0).count();
    let flush = suits.iter().copied().max().unwrap_or(0);
    let window = |need: u32| {
        let set = on.iter().enumerate().filter(|x| *x.1 > 0).fold(0u16, |m, (r, _)| m | 2 << r);
        let set = set | (set >> 13 & 1);
        (0..10).any(|b| (set >> b & 31).count_ones() >= need)
    };
    let top = (0..13).rev().find(|&r| on[r] > 0).unwrap_or(0);
    p.yes(on.iter().any(|&k| k >= 2));
    p.yes(on.iter().any(|&k| k >= 3) || distinct + 2 <= board.len());
    p.yes(flush == 2 && board.len() < 5);
    p.yes(flush == 3);
    p.yes(flush >= 4);
    p.yes(window(3));
    p.yes(window(4));
    p.put(top as f32 / 12.0);
    p.yes(on[12] > 0);
    p.yes(on[11] > 0);
    p.put(on[8..].iter().filter(|&&k| k > 0).count() as f32 / 2.0);
    // What the last card did.
    let (last, old) = (board[board.len() - 1], &board[..board.len() - 1]);
    let late = board.len() > 3;
    p.yes(late && old.iter().all(|c| c / 4 < last / 4));
    p.yes(late && old.iter().any(|c| c / 4 == last / 4));
    p.yes(late && flush >= 3 && suits[(last % 4) as usize] == flush);
}

/// The spot after the flop.
pub fn after(view: &View<'_>, out: &mut [f32; AFTER]) {
    let s = story(view);
    let (me, n, street) = (view.seat(), view.num_players(), view.street().index());
    let bb = view.big_blind() as f64;
    let owed = view.to_call() as f64;
    let pot = view.pot() as f64;
    let turn = |seat: usize| (seat + n - view.button() - 1) % n;
    let live: Vec<usize> = (0..n).filter(|&q| !view.is_folded(q)).collect();
    let mut p = Pen { out, at: 0 };
    p.one_of(street - 1, 3);
    p.one_of(live.len().max(2) - 2, 3);
    p.yes(live.iter().all(|&q| turn(q) <= turn(me)));
    p.yes(live.iter().all(|&q| turn(q) >= turn(me)));
    p.one_of(s.raises, 4);
    p.put((owed / (pot + owed).max(1.0)) as f32 * 2.0);
    p.put(s.push.min(3.0) as f32);
    p.yes(s.raises == 1 && s.push < 0.3);
    p.yes(s.raises == 1 && s.push >= 0.6);
    p.yes(s.raises == 1 && s.push >= 0.9);
    p.yes(s.checks >= 1);
    p.yes(s.checks + 1 >= live.len());
    p.yes(s.callers >= 1);
    // Who led on the street before, or last raised before the flop.
    p.yes(s.led == Some(me));
    p.yes(s.led.is_some_and(|q| q != me && !view.is_folded(q)));
    p.yes(s.last.is_some() && s.last == s.led);
    p.yes(s.on[0] == 0);
    p.yes(s.on[0] >= 2);
    p.yes(s.mine[0][2]);
    // The streets between.
    p.yes(street >= 2 && s.on[1] == 0);
    p.yes(street >= 3 && s.on[2] == 0);
    p.yes(s.mine[1][2] && street > 1);
    p.yes(s.mine[1][1] && street > 1);
    p.yes(s.mine[2][2] && street > 2);
    p.yes(s.mine[2][1] && street > 2);
    p.yes(s.mine[street][0]);
    p.yes(s.mine[street][2]);
    p.yes(s.mine[street][1]);
    p.put(doublings(pot / bb));
    p.put(doublings(owed / bb));
    p.put(doublings(view.committed()[me] as f64 / bb));
    p.yes(street == 3 && s.raises == 1);
    p.yes(street == 2 && s.raises == 1);
    texture(&mut p, view.board());
    // The rest is kept for later.
    while p.at < AFTER {
        p.put(0.0);
    }
}

/// The kind of a raise made here.
pub fn size_kind(view: &View<'_>) -> usize {
    let raised = view.max_bet() > view.big_blind();
    match (view.street(), view.max_bet()) {
        (Street::Preflop, _) => raised as usize,
        (_, 0) => 2,
        _ => 3,
    }
}

/// How many players have limped in.
fn limps(view: &View<'_>) -> f64 {
    view.history().iter().filter(|m| m.action == Action::Call).count() as f64
}

/// The size of a raise to `to` in its kind's own measure.
pub fn measure(view: &View<'_>, to: f64) -> f64 {
    match size_kind(view) {
        0 => (to / view.big_blind() as f64 - limps(view)).max(1.0),
        2 => to / view.pot() as f64,
        _ => to / view.max_bet() as f64,
    }
}

/// The raise that measures `x`.
pub fn raise_of(view: &View<'_>, x: f64) -> f64 {
    match size_kind(view) {
        0 => (x + limps(view)) * view.big_blind() as f64,
        2 => (x * view.pot() as f64).max(view.big_blind() as f64),
        _ => x * view.max_bet() as f64,
    }
}

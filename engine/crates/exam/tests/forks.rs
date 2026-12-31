//! `exam::forks`: the sum over the forks is what the bot wins more than its plain file.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

use arena::{Agent, Player, View};
use cfr::{Game, Node};
use council::agent::{Council, Fixed, Options};
use exam::forks::{weak_chairs, Anew, Arm, Five, Hands, Job, New, Pile, Plays, Remembers, Rivers, Row, Shared, Sums, HERO};
use exam::minds::{Both, Noted};
use exam::moods::{Keeps, Sits};
use exam::tiny::Tiny;
use exam::Kind;
use lbr::{ActionProbs, PublicState, Strategy, NUM_COMBOS};
use lbr6::{Cut, Lbr6Config};
use nlhe::{Action, Card, Chips, Config, State, Street};
use toygames::{Kuhn, Leduc};

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl council::File for toy::Toy {}

/// Made-up chances for each move at a decision, by who plays.
fn mix_of(who: u64, key: u64, moves: usize) -> Vec<f64> {
    let mut rng = nlhe::Rng::new(arena::mix(who, key));
    let raw: Vec<f64> = (0..moves).map(|_| ((rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64).powi(3)).collect();
    raw.iter().map(|x| x / raw.iter().sum::<f64>()).collect()
}

/// What seat 0 wins from here, exactly, with these players in the seats; and, if `forks`, the sum of the forks of the seats that
/// `bots` marks, each priced with `plain` in those seats from there on.
fn walk<G: Game>(game: &G, state: &G::State, seats: &[u64], bots: &[bool], plain: Option<&[u64]>) -> f64 {
    let after = |a: u32| {
        let mut s = state.clone();
        game.apply(&mut s, a);
        s
    };
    match game.node(state) {
        Node::Terminal => plain.map_or_else(|| game.utility(state, 0), |_| 0.0),
        Node::Chance => {
            let mut out = vec![];
            game.chance_outcomes(state, &mut out);
            out.iter().map(|&(a, p)| p * walk(game, &after(a), seats, bots, plain)).sum()
        }
        Node::Player(seat) => {
            let mut moves = vec![];
            game.legal_actions(state, &mut moves);
            let key = game.info_key(state);
            let mine = mix_of(seats[seat], key, moves.len());
            let on: f64 = moves.iter().zip(&mine).map(|(&a, p)| p * walk(game, &after(a), seats, bots, plain)).sum();
            match plain {
                Some(old) if bots[seat] => {
                    let file = mix_of(old[seat], key, moves.len());
                    on + moves.iter().zip(mine.iter().zip(file)).map(|(&a, (p, q))| (p - q) * walk(game, &after(a), old, bots, None)).sum::<f64>()
                }
                _ => on,
            }
        }
    }
}

#[test]
fn on_small_games_the_forks_add_up_to_the_last_digit() {
    fn check<G: Game>(game: &G, times: u64) {
        let n = game.num_players();
        // The bot alone, one of the others alone among bots, a bot with an attacker who changes too, and a bot in every seat.
        for bots in [vec![true, false, false], vec![false, true, true], vec![true, true, false], vec![true, true, true]] {
            let bots = &bots[..n];
            for t in 0..times {
                let old: Vec<u64> = (0..n as u64).map(|s| 100 * t + s).collect();
                let new: Vec<u64> = old.iter().zip(bots).map(|(s, &b)| if b { s + 50 } else { *s }).collect();
                let gain = walk(game, &game.root(), &new, bots, None) - walk(game, &game.root(), &old, bots, None);
                let forks = walk(game, &game.root(), &new, bots, Some(&old));
                assert!((gain - forks).abs() < 1e-11, "{gain} {forks}");
                assert!(gain.abs() > 1e-4, "they do play differently");
            }
        }
    }
    check(&Kuhn::new(2), 20);
    check(&Kuhn::new(3), 20);
    check(&Leduc::new(2), 5);
}

/// How likely each note about a hand is: what the others write down when it ends.
fn notes<G: Game>(game: &G, state: &G::State, seats: &[u64], p: f64, out: &mut [f64]) {
    let mut next = |a: u32, q: f64| {
        let mut s = state.clone();
        game.apply(&mut s, a);
        notes(game, &s, seats, p * q, out);
    };
    let mut moves = vec![];
    match game.node(state) {
        Node::Terminal => out[if game.utility(state, 0) > 0.0 { 0 } else if game.utility(state, 0) < -1.0 { 1 } else { 2 }] += p,
        Node::Chance => {
            game.chance_outcomes(state, &mut moves);
            moves.iter().for_each(|&(a, q)| next(a, q));
        }
        Node::Player(seat) => {
            let mut legal = vec![];
            game.legal_actions(state, &mut legal);
            let mine = mix_of(seats[seat], game.info_key(state), legal.len());
            legal.iter().zip(mine).for_each(|(&a, q)| next(a, q));
        }
    }
}

#[test]
fn against_others_who_remember_one_term_is_missing_and_it_needs_the_file_alone() {
    fn check<G: Game>(game: &G) {
        let n = game.num_players();
        let root = game.root();
        for t in 0..10u64 {
            let old: Vec<u64> = (0..n as u64).map(|s| 100 * t + s).collect();
            let with = |first: u64, note: Option<usize>| -> Vec<u64> { (0..n).map(|s| if s == 0 { first } else { old[s] + note.map_or(0, |k| 10 * (k as u64 + 1)) }).collect() };
            let (file, bot) = (old[0], old[0] + 50);
            let mut bots = vec![false; n];
            bots[0] = true;
            let written = |first: u64| {
                let mut out = [0.0; 3];
                notes(game, &root, &with(first, None), 1.0, &mut out);
                out
            };
            let wins = |first: u64, note| walk(game, &root, &with(first, note), &bots, None);
            let forks = |note| walk(game, &root, &with(bot, note), &bots, Some(&with(file, note)));
            // Two hands, the others play the second by what they noted in the first.
            let both = |first: u64| wins(first, None) + (0..3).map(|k| written(first)[k] * wins(first, Some(k))).sum::<f64>();
            let inside = forks(None) + (0..3).map(|k| written(bot)[k] * forks(Some(k))).sum::<f64>();
            let term: f64 = (0..3).map(|k| (written(bot)[k] - written(file)[k]) * wins(file, Some(k))).sum();
            let gain = both(bot) - both(file);
            assert!((gain - inside - term).abs() < 1e-11, "{gain} {inside} {term}");
            assert!(term.abs() > 1e-6, "the notes do matter");
        }
    }
    check(&Kuhn::new(2));
    check(&Kuhn::new(3));
    check(&Leduc::new(2));
}

/// How likely each note about a hand of Leduc is if the bot may stop thinking when the table's card comes: with a chance of `rests` it plays
/// on as the file from there.
fn notes_of_a_hand(game: &Leduc, state: &<Leduc as Game>::State, seats: [&[u64]; 2], played: bool, rests: f64, p: f64, out: &mut [f64]) {
    match game.node(state) {
        Node::Terminal => out[if game.utility(state, 0) > 0.0 { 0 } else if game.utility(state, 0) < -1.0 { 1 } else { 2 }] += p,
        Node::Chance => {
            let mut cards = vec![];
            game.chance_outcomes(state, &mut cards);
            for (card, q) in cards {
                let mut s = state.clone();
                game.apply(&mut s, card);
                if played {
                    // The table's card: from here on the file or the bot, whole.
                    notes(game, &s, seats[1], p * q * rests, out);
                    notes(game, &s, seats[0], p * q * (1.0 - rests), out);
                } else {
                    notes_of_a_hand(game, &s, seats, played, rests, p * q, out);
                }
            }
        }
        Node::Player(seat) => {
            let mut legal = vec![];
            game.legal_actions(state, &mut legal);
            for (&a, q) in legal.iter().zip(mix_of(seats[0][seat], game.info_key(state), legal.len())) {
                let mut s = state.clone();
                game.apply(&mut s, a);
                notes_of_a_hand(game, &s, seats, true, rests, p * q, out);
            }
        }
    }
}

/// Two hands. The bot takes a note in the first and plays the second by it; the file and the other don't. Its forks add up to its gain if the note
/// comes from the bot's own play. If it rests now and then in the first, the note is another bot's, and the sum is off. A second hand that is
/// dealt beside the session, by the note as it stands, may be looked at as seldom as you like: nobody writes anything down there.
#[test]
fn a_bot_that_remembers_may_rest_only_where_nobody_writes_it_down() {
    let game = Leduc::new(2);
    let root = game.root();
    let mut furthest: f64 = 0.0;
    for t in 0..10u64 {
        let (file, bot) = (100 * t, 100 * t + 50);
        let seats = |who: u64| vec![who, 100 * t + 1];
        let by = |note: usize| bot + 10 * (note as u64 + 1);
        let wins = |who: u64| walk(&game, &root, &seats(who), &[true, false], None);
        let forks = |who: u64| walk(&game, &root, &seats(who), &[true, false], Some(&seats(file)));
        let written = |rests: f64| {
            let mut out = [0.0; 3];
            notes_of_a_hand(&game, &root, [&seats(bot), &seats(file)], false, rests, 1.0, &mut out);
            assert!((out.iter().sum::<f64>() - 1.0).abs() < 1e-12);
            out
        };
        let gain = wins(bot) + (0..3).map(|k| written(0.0)[k] * wins(by(k))).sum::<f64>() - 2.0 * wins(file);
        let counted = |rests: f64| forks(bot) + (0..3).map(|k| written(rests)[k] * forks(by(k))).sum::<f64>();
        assert!((gain - counted(0.0)).abs() < 1e-11, "whole: {gain} {}", counted(0.0));
        furthest = furthest.max((gain - counted(0.6)).abs());
        // Beside the session: looked at with a chance of 0.4, and then counted 1 / 0.4 times.
        let beside = forks(bot) + (0..3).map(|k| written(0.0)[k] * (0.4 * (forks(by(k)) / 0.4) + 0.6 * 0.0)).sum::<f64>();
        assert!((gain - beside).abs() < 1e-11, "beside: {gain} {beside}");
    }
    println!("resting in the session itself is off by up to {furthest:.4} chips in two hands");
    assert!(furthest > 1e-3, "{furthest}");
}

/// The same with the program's own code, for a bot whose notes change all it does: small pots are looked at less often in the hands beside the
/// session, and the mean stays that of the session looked at whole. Nothing is skipped in the session itself.
#[test]
fn hands_beside_the_session_have_the_same_mean() {
    let new = || Box::new(Grudge { angry: false, hands: 0 }) as Box<dyn Remembers>;
    for (five, lone) in [(Five::Weak(Kind::Learned), false), (Five::Strong(Arc::new(PLAIN)), true)] {
        let of = |side, whole_from| {
            let mut job = job(vec![Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: true }], five.clone(), lone);
            (job.pairs, job.side, job.whole_from) = (40, side, whole_from);
            job
        };
        let (whole, beside) = (of(0, 0.0), of(3, 20.0));
        let rows: Vec<(Sums, Sums)> = std::thread::scope(|s| {
            let one = |k| { let (a, b) = (&whole, &beside); s.spawn(move || (0..400).filter(|n| n % 4 == k).map(|n| (a.row(n).unwrap().arms[0], b.row(n).unwrap().arms[0])).collect::<Vec<_>>()) };
            let parts: Vec<_> = (0..4).map(one).collect();
            parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
        });
        let (a, b): (Vec<Sums>, Vec<Sums>) = rows.into_iter().unzip();
        assert!(a.iter().chain(&b).all(|s| s.odd == 0));
        let ((x, dx), (y, dy), (c, dc)) = (read(&a, |s| s.ways[2]), read(&b, |s| s.ways[2]), read(&a, |s| s.chips));
        println!("whole {x:.0} ± {dx:.0}, with hands beside it {y:.0} ± {dy:.0}, chips of the session {c:.0} ± {dc:.0}");
        assert!(y.abs() > 5.0 * dy, "there is something to see");
        assert!((x - y).abs() < 4.0 * dx.hypot(dy) && (c - y).abs() < 4.0 * dc.hypot(dy));
        // Looking less often adds noise of its own: how much is saved depends on the bot. It must not cost anything here.
        assert!(dy < dx, "no noisier than the session alone: {dy} after {dx}");
    }
}

/// Bets and calls by how high its cards are; after the flop it may like low cards instead.
#[derive(Clone, Copy)]
struct Cards {
    turned: bool,
    /// It is turned before the flop too.
    always: bool,
    /// It gives up more than it should after the flop.
    soft: bool,
}

const PLAIN: Cards = Cards { turned: false, always: false, soft: false };
const OTHER: Cards = Cards { turned: true, always: false, soft: false };

impl Strategy for Cards {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let high = (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
        let first = public.street() == Street::Preflop;
        let likes = if self.turned && (self.always || !first) { 1.0 - high } else { high };
        let mut left = 1.0;
        let bets = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
        if let (Some(raise), true) = (legal.raise, bets < 2) {
            let to = public.max_bet() + public.pot().max(200) / 2;
            let p = 0.6 * likes * likes;
            out.push(Action::RaiseTo(to.max(raise.min_to).min(raise.max_to)), p);
            left -= p;
        }
        if legal.check {
            return out.push(Action::Check, left);
        }
        let call = left * likes.powi(if first || self.soft { 4 } else { 1 });
        out.push(Action::Call, call);
        out.push(Action::Fold, left - call);
    }
}

fn job(arms: Vec<Arm>, five: Five, lone: bool) -> Job {
    Job {
        plain: Arc::new(PLAIN),
        arms,
        five,
        his: None,
        lone,
        players: 1_316_601,
        seed: 1_318_966,
        hands: 50,
        stacks: arena::Stacks::Equal,
        own: None,
        chairs: 6,
        pairs: 20,
        ways: Hands::WAYS.to_vec(),
        own_parts: 1,
        last_cards: 1,
        whole_from: 0.0,
        awake: false,
        from_three: false,
        from_new: false,
        until: Street::River,
        asked: None,
        side: 0,
        pile: None,
        rivers: None,
        turns: None,
    }
}

fn arm(plays: Cards) -> Arm {
    Arm { plays: Plays::Every(Arc::new(plays)), same_before_flop: true }
}

/// Added up by the kind of decision (here the street), nothing is lost and nothing counts twice.
#[test]
fn the_piles_add_up_to_the_whole() {
    let by_street = || -> Option<Pile> { Some(Box::new(|p| p.street().index())) };
    let mut job = job(vec![Arm { same_before_flop: false, ..arm(OTHER) }], Five::Weak(Kind::Formula), false);
    let plain = job.row(0).unwrap().arms[0];
    job.pile = by_street();
    let s = job.row(0).unwrap().arms[0];
    assert_eq!((s.chips, s.ways, s.streets), (plain.chips, plain.ways, plain.streets));
    assert_eq!(s.piles.iter().map(|h| [h.decisions, h.forks]).fold([0, 0], |a, b| [a[0] + b[0], a[1] + b[1]]), [s.decisions, s.forks]);
    assert!(s.forks > 0);
    for (h, street) in s.piles.iter().zip(s.streets) {
        assert!((h.value - street).abs() < 1e-6, "{} {street}", h.value);
        assert!(h.apart >= 0.0 && h.apart <= h.forks as f64 + 1e-9 && (h.apart > 0.0) == (h.forks > 0));
    }
}

#[test]
fn a_bot_that_changes_nothing_reads_zero() {
    for (five, lone) in [(Five::Weak(Kind::Formula), false), (Five::Strong(Arc::new(OTHER)), false), (Five::Strong(Arc::new(OTHER)), true)] {
        let row = job(vec![arm(PLAIN)], five, lone).row(0).unwrap();
        let s = row.arms[0];
        assert!(s.decisions > 0);
        assert_eq!((s.chips, s.ways, s.forks), (0.0, [0.0; 3], 0));
    }
}

/// The same count where nobody has 100 big blinds, and where every seat has its own stack.
#[test]
fn at_other_stacks_the_forks_give_what_the_chips_give() {
    let list = arena::Stacks::Drawn(vec![1_000, 3_000, 10_000, 25_000]);
    for stacks in [arena::Stacks::Seats(vec![2_000; 6]), list] {
        let of = |bot, five| Job { stacks: stacks.clone(), ..job(vec![arm(bot)], five, false) };
        agrees(&of(OTHER, Five::Strong(Arc::new(PLAIN))), 400);
        let same = of(PLAIN, Five::Weak(Kind::Formula)).row(0).unwrap().arms[0];
        assert!(same.decisions > 0);
        assert_eq!((same.chips, same.ways, same.forks), (0.0, [0.0; 3], 0));
    }
}

/// The same count where the bot brings another stack than the others, and an own stack of 100 blinds among others with 100 is the usual table.
#[test]
fn a_bot_with_its_own_stack_gives_what_the_chips_give() {
    for (stacks, own) in [(arena::Stacks::Equal, 2_000), (arena::Stacks::Drawn(vec![1_000, 3_000, 10_000, 25_000]), 20_000)] {
        let of = |bot, five, own| Job { stacks: stacks.clone(), own, ..job(vec![arm(bot)], five, false) };
        agrees(&of(OTHER, Five::Strong(Arc::new(PLAIN)), Some(own)), 400);
        let row = |own| of(OTHER, Five::Strong(Arc::new(PLAIN)), own).row(1).map(|r| (r.file, r.arms[0].chips, r.arms[0].ways)).unwrap();
        assert_ne!(row(Some(own)), row(None));
        if stacks.is_equal() {
            assert_eq!(row(Some(10_000)), row(None));
        }
    }
}

/// The same count with five, four and three at the table.
#[test]
fn with_empty_chairs_the_forks_give_what_the_chips_give() {
    for chairs in 3..=5 {
        let of = |bot, five| Job { chairs, ..job(vec![arm(bot)], five, false) };
        agrees(&of(OTHER, Five::Strong(Arc::new(PLAIN))), 400);
        for kind in Kind::ALL {
            let same = of(PLAIN, Five::Weak(kind)).row(0).unwrap().arms[0];
            assert!(same.decisions > 0);
            assert_eq!((same.chips, same.ways, same.forks), (0.0, [0.0; 3], 0));
        }
    }
    for chairs in [0, 1, 7] {
        assert!(Job { chairs, ..job(vec![arm(PLAIN)], Five::Weak(Kind::Formula), false) }.row(0).is_err());
    }
}

/// It plays as the file until somebody has shown it a bluff, and likes low cards for the rest of the table's hands: a bot that remembers.
struct Grudge {
    angry: bool,
    hands: u32,
}

impl Remembers for Grudge {
    fn begin_session(&mut self, _: u64) {
        self.angry = false;
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        assert_eq!(view.player_id(view.seat()), Some(view.seat() as u32));
        self.hands += 1;
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let mut out = ActionProbs::new();
        let state = search::agents::visible_state(view);
        if self.angry { OTHER } else { PLAIN }.action_probs(&PublicState::new(&state), view.hole(), &mut out);
        out.as_slice().to_vec()
    }
    fn this_hand(&self) -> Option<Shared> {
        Some(Arc::new(if self.angry { OTHER } else { PLAIN }))
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.angry |= self.hands > 5 && (0..view.num_players()).any(|s| s != view.seat() && view.shown(s).is_some_and(|h| h[0] / 4 + h[1] / 4 < 8));
    }
}

#[test]
fn the_forks_one_by_one_add_up_to_their_sum_and_say_what_was_played_for_what() {
    for side in [0, 2] {
        let mut job = job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), false);
        job.side = side;
        one_by_one(&job.row(3).unwrap());
    }
}

fn one_by_one(row: &Row) {
    let (sums, forks) = (&row.arms[0], &row.forks[0]);
    assert_eq!(sums.forks as usize, forks.len());
    assert!(forks.len() > 10);
    let all: f64 = forks.iter().map(|f| f.value).sum();
    assert!((all - sums.ways[2]).abs() < 1e-6, "{all} {}", sums.ways[2]);
    for f in forks {
        let parts: f64 = f.kinds.iter().flatten().sum();
        assert!((parts - f.value).abs() < 1e-6 && f.apart > 0.0 && f.players >= 2 && f.pot > 0.0 && f.deal / row.hands == 3, "{f:?}");
        // Nobody folds or calls when a check is free, and nobody checks a bet.
        let used = |k: usize| f.kinds.iter().enumerate().any(|(i, row)| row.iter().enumerate().any(|(j, x)| *x != 0.0 && (i == k || j == k)));
        assert!(if f.call == 0.0 { !used(0) && !used(2) } else { !used(1) }, "{f:?}");
    }
}

#[test]
fn a_bot_that_remembers_too() {
    let new = || Box::new(Grudge { angry: false, hands: 0 }) as Box<dyn Remembers>;
    for (five, lone) in [(Five::Weak(Kind::Learned), false), (Five::Strong(Arc::new(PLAIN)), true)] {
        let mut job = job(vec![Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: true }], five, lone);
        job.pairs = 40;
        agrees(&job, 400);
    }
}

/// One bot among five of another: every seat's forks count, whichever file the play-outs go on with, and also where the five keep notes.
#[test]
fn two_bots_against_each_other() {
    let soft = || arm(Cards { soft: true, ..PLAIN });
    let five = |arm| Five::Bot(Arc::new(arm));
    let grudge = || Arm { plays: Plays::Remembers(Arc::new(|| Box::new(Grudge { angry: false, hands: 0 }) as Box<dyn Remembers>)), same_before_flop: false };
    agrees(&job(vec![arm(OTHER)], five(soft()), false), 400);
    let mut noted = job(vec![arm(OTHER)], five(grudge()), false);
    noted.pairs = 40;
    agrees(&noted, 400);
    // Small pots looked at now and then: more noise, the same mean. Nobody thinks where nothing counts any more, and who has no notes is the only one left out.
    let small = |whole_from: f64| {
        let new = || Box::new(Grudge { angry: false, hands: 0 }) as Box<dyn Remembers>;
        let mut job = job(vec![Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: false }], five(arm(OTHER)), false);
        (job.pairs, job.whole_from) = (40, whole_from);
        let rows: Vec<Sums> = (0..150).map(|n| job.row(n).unwrap().arms[0]).collect();
        assert!(rows.iter().all(|s| s.odd == 0));
        (read(&rows, |s| s.ways[2]), rows.iter().map(|s| s.decisions).sum::<u64>())
    };
    let (((a, ea), all), ((b, eb), some)) = (small(0.0), small(20.0));
    assert!((a - b).abs() < 4.0 * ea.hypot(eb) && some < all, "{a} ± {ea}, {b} ± {eb}, {all} and {some}");
    // The five are the play-outs' file, or neither is: the same mean.
    let free = |c| Arm { plays: Plays::Every(Arc::new(c)), same_before_flop: false };
    let with = |plain: Cards| {
        let mut job = job(vec![free(OTHER)], five(free(Cards { soft: true, ..PLAIN })), false);
        job.plain = Arc::new(plain);
        let rows: Vec<Sums> = (0..400).map(|n| job.row(n).unwrap().arms[0]).collect();
        read(&rows, |s| s.ways[2])
    };
    let ((a, ea), (b, eb)) = (with(PLAIN), with(Cards { soft: true, ..PLAIN }));
    assert!((a - b).abs() < 4.0 * ea.hypot(eb), "{a} ± {ea}, {b} ± {eb}");
    // Among five of itself a bot wins nothing.
    let same = job(vec![soft()], five(soft()), false);
    let rows: Vec<Sums> = (0..200).map(|n| same.row(n).unwrap().arms[0]).collect();
    let (mean, error) = read(&rows, |s| s.ways[2]);
    assert!(error > 0.0 && mean.abs() < 4.0 * error, "{mean} ± {error}");
    // Another figure than among five files, and five files that are asked as a bot are five files.
    let row = |five| self::job(vec![arm(OTHER)], five, false).row(0).unwrap().arms[0];
    assert_ne!(row(five(soft())).ways, row(Five::Strong(Arc::new(PLAIN))).ways);
    assert_eq!(row(five(arm(PLAIN))).ways, row(Five::Strong(Arc::new(PLAIN))).ways);
}

/// It plays as the file, and counts how often it is asked to think after the one who sits alone has folded.
struct Counts {
    rests: bool,
    late: Arc<AtomicUsize>,
}

impl Remembers for Counts {
    fn begin_session(&mut self, _: u64) {}
    fn begin_hand(&mut self, _: &View<'_>) {
        self.rests = false;
    }
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let mut out = ActionProbs::new();
        let state = search::agents::visible_state(view);
        self.late.fetch_add(usize::from(!self.rests && state.is_folded(HERO)), Ordering::Relaxed);
        PLAIN.action_probs(&PublicState::new(&state), view.hole(), &mut out);
        out.as_slice().to_vec()
    }
    fn end_hand(&mut self, _: &View<'_>) {}
    fn rest(&mut self) {
        self.rests = true;
    }
}

/// Five bots that remember play the hand to its end among themselves. Nothing counts there, so they needn't think, unless every hand is to be played in full.
#[test]
fn nobody_thinks_where_nothing_counts_any_more() {
    for whole_from in [0.0, 20.0] {
        let late = Arc::new(AtomicUsize::new(0));
        let seen = Arc::clone(&late);
        let new = move || Box::new(Counts { rests: false, late: Arc::clone(&seen) }) as Box<dyn Remembers>;
        let mut job = job(vec![Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: true }], Five::Strong(Arc::new(PLAIN)), true);
        job.whole_from = whole_from;
        job.row(0).unwrap();
        assert_eq!(late.load(Ordering::Relaxed) == 0, whole_from > 0.0);
    }
}

/// The toy file after a little thought: it folds less often.
struct Stays;

impl Strategy for Stays {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut file = ActionProbs::new();
        toy::Toy.chances(public, hole, &mut file);
        let folds = if public.street() == Street::Preflop { 0.0 } else { file.prob(Action::Fold) };
        for &(action, chance) in file.as_slice() {
            out.push(action, chance + 0.4 * folds * f64::from(action == Action::Call) - 0.4 * folds * f64::from(action == Action::Fold));
        }
    }
}

/// The council at the table of weak players it is made for, with its notes and its gate, alone, with a searcher under it, and with one that rests where the council
/// is open.
fn councils() -> Job {
    // The file's own move is drawn at the table, as in the exam.
    let fixed = Fixed { home: false, ..Fixed::salted(1) };
    let council = Arc::new(Council::new(Arc::new(toy::Toy), Options { fixed: Some(fixed), notes: true, gate: true, ..Options::default() }));
    let both = Arc::new(search::both::Both::new(Arc::clone(&council), Arc::new(Stays)).unwrap());
    let rests = Arc::new(search::both::Both::new(Arc::clone(&council), Arc::new(Stays)).unwrap().resting(search::both::Rests::Open));
    let alone = Arc::clone(&council);
    let noted = move || Box::new(Noted::new(Arc::clone(&alone))) as Box<dyn Remembers>;
    let under = move || Box::new(Both::new(Arc::clone(&both))) as Box<dyn Remembers>;
    let mind = |new: Arc<dyn Fn() -> Box<dyn Remembers> + Send + Sync>| Arm { plays: Plays::Remembers(new), same_before_flop: false };
    let resting = move || Box::new(Both::new(Arc::clone(&rests))) as Box<dyn Remembers>;
    let mut job = job(vec![mind(Arc::new(noted)), mind(Arc::new(under)), mind(Arc::new(resting))], Five::Weak(Kind::Formula), false);
    job.plain = Arc::new(toy::Toy);
    job
}

/// Bots that come to the same fork share its price. So each has to win to the last digit what it wins when nobody sits beside it, and nothing is shared.
#[test]
fn what_a_bot_wins_doesnt_depend_on_who_else_is_asked() {
    for (five, lone) in [(Five::Weak(Kind::Formula), false), (Five::Weak(Kind::Learned), false), (Five::Strong(Arc::new(PLAIN)), false), (Five::Strong(Arc::new(PLAIN)), true)] {
        let table = || {
            let mut job = councils();
            (job.hands, job.pairs, job.lone, job.five) = (40, 10, lone, five.clone());
            job
        };
        let beside = table().row(1).unwrap();
        for a in 0..3 {
            let mut alone = table();
            alone.arms = vec![alone.arms.swap_remove(a)];
            let alone = alone.row(1).unwrap();
            let figures = |s: &Sums| (s.chips, s.ways, s.noise, s.streets, s.decisions, s.forks, s.odd);
            assert_eq!(figures(&beside.arms[a]), figures(&alone.arms[0]));
        }
        assert!(beside.arms.iter().all(|s| s.forks > 0));
    }
}

/// Its own hand is averaged too, and what it says about all its hands at once is never at odds with what it said at the table.
#[test]
fn a_council_with_notes_and_a_searcher_under_it() {
    let mut job = councils();
    (job.hands, job.pairs) = (40, 10);
    let rows: Vec<_> = (0..2).map(|n| job.row(n).unwrap().arms).collect();
    assert!(rows.iter().flatten().all(|s| s.odd == 0 && s.decisions > 0));
    assert!(rows.iter().any(|r| r[0].ways[0] != r[0].ways[2]), "another figure than with the hand it was dealt");
    assert!(rows.iter().any(|r| r[0].ways[2] != r[1].ways[2]), "the searcher does something");
    assert!(rows.iter().any(|r| r[1].ways[2] != r[2].ways[2]), "and less if it rests");
    assert!(rows.iter().any(|r| r[0].ways[2] != r[2].ways[2]), "but not nothing");
}

/// The toy file, but it never folds before the flop. So it comes to flops with hands that the file, and the council, would never hold there.
struct Strays;

impl Strategy for Strays {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut file = ActionProbs::new();
        toy::Toy.chances(public, hole, &mut file);
        let folds = if public.street() == Street::Preflop { file.prob(Action::Fold) } else { 0.0 };
        for &(action, chance) in file.as_slice() {
            match action {
                Action::Fold if folds > 0.0 => {}
                Action::Call => out.push(action, chance + folds),
                _ => out.push(action, chance),
            }
        }
    }
}

/// The searcher may bring a hand to where the council alone would hardly ever hold it. In a chair with its notes, as at the exam's tables, the bot says the same for that
/// hand when it is asked about all its hands at once as when it plays it. (Read as a strategy with open notes it once didn't: `search/tests/both.rs`.)
#[test]
fn a_searcher_goes_where_the_council_never_would() {
    let council = Council::new(Arc::new(toy::Toy), Options { fixed: Some(Fixed { home: false, ..Fixed::salted(1) }), notes: true, gate: true, ..Options::default() });
    let both = Arc::new(search::both::Both::new(Arc::new(council), Arc::new(Strays)).unwrap());
    let chair = move || Box::new(Both::new(Arc::clone(&both))) as Box<dyn Remembers>;
    let mut job = job(vec![Arm { plays: Plays::Remembers(Arc::new(chair)), same_before_flop: false }], Five::Weak(Kind::Formula), false);
    (job.plain, job.hands, job.pairs, job.ways) = (Arc::new(toy::Toy), 60, 1, vec![Hands::Own]);
    let rows: Vec<Sums> = (0..4).map(|n| job.row(n).unwrap().arms[0]).collect();
    assert_eq!(rows.iter().map(|s| s.odd).sum::<u64>(), 0);
    assert!(rows.iter().map(|s| s.decisions).sum::<u64>() > 500);
}

#[test]
#[ignore = "15 minutes"]
fn a_council_gives_what_the_chips_give() {
    agrees(&councils(), 160);
}

#[test]
#[ignore = "10 minutes"]
fn a_council_that_rests_in_small_pots_too() {
    let mut job = councils();
    job.whole_from = 20.0;
    agrees(&job, 160);
}

#[test]
fn an_attacker_wins_nothing_more_from_a_bot_that_changes_nothing() {
    for config in [Lbr6Config::fcpa6(), Lbr6Config::wide()] {
        let mut job = job(vec![arm(PLAIN)], Five::Attacker(Arc::new(config)), true);
        job.hands = 20;
        let s = job.row(0).unwrap().arms[0];
        assert!(s.decisions > 0);
        assert_eq!((s.chips, s.ways, s.forks), (0.0, [0.0; 3], 0));
    }
}

#[test]
fn an_attacker_who_knows_the_bot_too() {
    // He takes milliseconds a move, so fewer hands and play-outs.
    let mut job = job(vec![arm(Cards { soft: true, ..PLAIN })], Five::Attacker(Arc::new(Lbr6Config::fcpa6())), true);
    (job.hands, job.pairs, job.ways) = (10, 3, vec![Hands::All]);
    agrees(&job, 200);
}

/// What fcpa6 plays before the flop can be another file's play (`search lbr6 --play`): the same man in both halves of a sum.
#[test]
fn the_attackers_first_round_can_be_another_files() {
    let with = |his: Option<Cards>, config: Lbr6Config, bot: Cards| {
        let mut job = job(vec![arm(bot)], Five::Attacker(Arc::new(config)), true);
        (job.hands, job.pairs, job.ways) = (30, 3, vec![Hands::All]);
        job.his = his.map(|x| Arc::new(x) as exam::forks::Shared);
        job.row(0).unwrap().arms[0]
    };
    let told = |s: Sums| (s.chips, s.ways, s.decisions, s.forks);
    let soft = Cards { soft: true, ..PLAIN };
    let otherwise = Cards { turned: true, always: true, soft: false };
    let usual = told(with(None, Lbr6Config::fcpa6(), soft));
    assert_eq!(told(with(Some(PLAIN), Lbr6Config::fcpa6(), soft)), usual, "without a file of his own he plays the plain one");
    assert_ne!(told(with(Some(otherwise), Lbr6Config::fcpa6(), soft)), usual, "he comes to the flop with other hands");
    // Nothing that he plays himself makes a difference between a bot and its file where there is none.
    let same = with(Some(otherwise), Lbr6Config::fcpa6(), PLAIN);
    assert!(same.decisions > 0);
    assert_eq!((same.chips, same.ways, same.forks), (0.0, [0.0; 3], 0));
    // wide-T plays every round himself and never looks at it.
    assert_eq!(told(with(Some(otherwise), Lbr6Config::wide(), soft)), told(with(None, Lbr6Config::wide(), soft)));
}

#[test]
fn an_attacker_with_another_files_first_round_too() {
    let mut job = job(vec![arm(Cards { soft: true, ..PLAIN })], Five::Attacker(Arc::new(Lbr6Config::fcpa6())), true);
    (job.hands, job.pairs, job.ways) = (10, 3, vec![Hands::All]);
    job.his = Some(Arc::new(Cards { turned: true, always: true, soft: false }));
    agrees(&job, 500);
}

/// The exam's known bad file, as a thinker: rare moves are gone, the rest keep their shares.
#[test]
fn the_file_without_its_rare_moves() {
    struct Says(Vec<(Action, f64)>);
    impl Strategy for Says {
        fn action_probs(&self, _: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
            self.0.iter().for_each(|x| out.push(x.0, x.1));
        }
    }
    let config = nlhe::Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let state = nlhe::State::from_seed(&config, 1);
    let cut = |under: f64, moves: &[(Action, f64)]| {
        let mut out = ActionProbs::new();
        Cut { file: Arc::new(Says(moves.to_vec())), under }.action_probs(&PublicState::new(&state), [0, 1], &mut out);
        out.as_slice().to_vec()
    };
    let near = |a: Vec<(Action, f64)>, b: &[(Action, f64)]| a.len() == b.len() && a.iter().zip(b).all(|(x, y)| x.0 == y.0 && (x.1 - y.1).abs() < 1e-12);
    let (fold, call, raise) = (Action::Fold, Action::Call, Action::RaiseTo(300));
    assert!(near(cut(0.1, &[(fold, 0.05), (call, 0.6), (raise, 0.35)]), &[(call, 0.6 / 0.95), (raise, 0.35 / 0.95)]));
    assert!(near(cut(0.1, &[(fold, 0.1), (call, 0.9)]), &[(fold, 0.1), (call, 0.9)]), "10% itself stays");
    let short = [(fold, 0.1f32 as f64), (call, 0.9000001f32 as f64)];
    assert_eq!(cut(0.1, &short).len(), 2, "10% itself stays, also when the chances are short numbers that add up to a hair more than 1");
    assert!(near(cut(0.1, &[(call, 0.06), (fold, 0.88), (call, 0.06)]), &[(call, 0.06), (fold, 0.88), (call, 0.06)]), "one move that is named twice");
    assert!(near(cut(0.5, &[(fold, 0.3), (call, 0.4), (raise, 0.3)]), &[(call, 1.0)]), "the likeliest stays");
}

/// Small pots are looked at less often, and a hand that the bot left before the flop isn't one of them: its chips count once.
#[test]
fn a_hand_that_the_bot_left_before_the_flop_counts_once() {
    let folds = || Box::new(Leaves) as Box<dyn Remembers>;
    let left = |whole_from: f64| {
        let mut job = job(vec![Arm { plays: Plays::Remembers(Arc::new(folds)), same_before_flop: false }], Five::Strong(Arc::new(PLAIN)), false);
        job.whole_from = whole_from;
        // Without a pot at the flop it never decided there.
        job.row(0).unwrap().each[0].iter().filter(|h| h[4] == 0.0).map(|h| [h[3], h[5]]).collect::<Vec<_>>()
    };
    let every = left(0.0);
    assert!(every.iter().any(|h| h[0] != 0.0));
    // (With small pots skipped, a hand that isn't looked at after the flop has no pot there either: that one isn't in `every`.)
    let some = left(20.0);
    assert!(every.iter().all(|h| some.contains(h)), "{every:?}\n{some:?}");
}

/// The river can be left out: what the moves before it win stays the same to the last digit, and what those on it win is what is missing.
#[test]
fn the_river_can_be_left_out() {
    for ways in [vec![Hands::Own], vec![Hands::All]] {
        let mut whole = job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), false);
        (whole.hands, whole.pairs, whole.ways) = (150, 3, ways);
        let w = Hands::WAYS.iter().position(|w| whole.ways.contains(w)).unwrap();
        let all = whole.row(0).unwrap().arms[0];
        whole.until = Street::Turn;
        let short = whole.row(0).unwrap().arms[0];
        assert!(all.streets[1..].iter().all(|x| *x != 0.0) && short.forks < all.forks);
        assert_eq!(short.streets, [all.streets[0], all.streets[1], all.streets[2], 0.0]);
        assert!((short.ways[w] - (all.ways[w] - all.streets[3])).abs() < 1e-6);
        assert_eq!(short.chips, all.chips, "a bot without a memory plays the river as ever");
    }
}

/// One that remembers doesn't think on a street that isn't looked at, and every hand begins awake.
#[test]
fn who_remembers_rests_where_nobody_looks() {
    struct Awake(Arc<std::sync::Mutex<Vec<(usize, bool)>>>, bool);
    impl Remembers for Awake {
        fn begin_session(&mut self, _: u64) {}
        fn begin_hand(&mut self, _: &View<'_>) {
            self.1 = true;
        }
        fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
            self.0.lock().unwrap().push((view.street().index(), self.1));
            vec![(view.check_or_call(), 1.0)]
        }
        fn end_hand(&mut self, _: &View<'_>) {}
        fn rest(&mut self) {
            self.1 = false;
        }
    }
    let seen = Arc::new(std::sync::Mutex::new(vec![]));
    let new = { let seen = Arc::clone(&seen); move || Box::new(Awake(Arc::clone(&seen), true)) as Box<dyn Remembers> };
    let mut job = job(vec![Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: false }], Five::Strong(Arc::new(PLAIN)), false);
    (job.hands, job.pairs, job.until) = (40, 1, Street::Turn);
    job.row(0).unwrap();
    let seen = seen.lock().unwrap();
    assert!((0..4).all(|s| seen.iter().any(|x| x.0 == s)));
    assert!(seen.iter().all(|x| x.1 == (x.0 < 3)), "{seen:?}");
}

/// A strategy in a chair, which can say how it plays every hand.
struct Chair(Shared);

impl Remembers for Chair {
    fn begin_session(&mut self, _: u64) {}
    fn begin_hand(&mut self, _: &View<'_>) {}
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let mut probs = ActionProbs::new();
        self.0.action_probs(&PublicState::new(&search::real::rebuild(&view.config(), view.history(), view.board())), view.hole(), &mut probs);
        probs.as_slice().to_vec()
    }
    fn end_hand(&mut self, _: &View<'_>) {}
    fn this_hand(&self) -> Option<Shared> {
        Some(Arc::clone(&self.0))
    }
}

fn versus(a: Shared, b: Shared) -> Arm {
    let new = |s: Shared| -> New { Arc::new(move || Box::new(Chair(Arc::clone(&s)))) };
    Arm { plays: Plays::Versus([new(a), new(b)]), same_before_flop: false }
}

/// Asked about all hands at once, it says a little more on a raise and a little less on staying in than it says of one hand: chances that add up to 1 only nearly.
struct Rough(Cards, [f64; 2]);

impl Strategy for Rough {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out);
    }
    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.0.action_prob_for_range(public, action, hands, out);
        let more = match action {
            Action::RaiseTo(_) => self.1[0],
            Action::Check | Action::Call => -self.1[1],
            Action::Fold => 0.0,
        };
        out.iter_mut().filter(|p| **p > 0.0).for_each(|p| *p += more);
    }
}

/// A rounding is no fork. The chances of a hand that are asked by the range add up to 1 only nearly, so one of two bots that play alike can stand above the other on a raise
/// and below on nothing (seen on the real file: 6.33e-9 on one raise): that stopped the program, for there is no move that the other one plays more often.
#[test]
fn a_rounding_is_no_fork() {
    for up_and_down in [[6.33e-9, 0.0], [0.0, 6.33e-9], [9e-7, 0.0], [0.0, 9e-7], [3e-7, 2e-7]] {
        for (five, ways) in [(Five::Weak(Kind::Learned), vec![Hands::Own]), (Five::Strong(Arc::new(PLAIN)), vec![Hands::Own, Hands::All])] {
            let (file, other): (Shared, Shared) = (Arc::new(PLAIN), Arc::new(OTHER));
            let (rough, rough_other): (Shared, Shared) = (Arc::new(Rough(PLAIN, up_and_down)), Arc::new(Rough(OTHER, up_and_down)));
            let apart = |a: &Shared, b: &Shared| {
                let new = |s: &Shared| -> New { let s = Arc::clone(s); Arc::new(move || Box::new(Chair(Arc::clone(&s)))) };
                Arm { plays: Plays::Apart([new(a), new(b)]), same_before_flop: false }
            };
            let every = |a: &Shared| Arm { plays: Plays::Every(Arc::clone(a)), same_before_flop: false };
            let arms = vec![every(&rough), versus(Arc::clone(&rough), Arc::clone(&file)), apart(&rough, &file), versus(Arc::clone(&rough_other), Arc::clone(&other)), apart(&rough_other, &other), every(&rough_other), every(&other)];
            let strong = matches!(five, Five::Strong(_));
            let mut table = job(arms, five, false);
            (table.ways, table.pairs) = (ways, 5);
            let arms = table.row(0).unwrap().arms;
            assert!(arms.iter().all(|a| a.odd == 0 && a.decisions > 0), "the bot plays what it says");
            assert!(arms[..5].iter().all(|a| a.ways.iter().all(|x| x.abs() < 0.01)), "alike, so nothing between them");
            assert!(arms[2].chips == 0.0 && arms[4].chips == 0.0, "their own sessions are the same");
            let two_sided = up_and_down[0] > 0.0 && up_and_down[1] > 0.0;
            assert!(two_sided || arms[..3].iter().all(|a| a.forks == 0) && arms[5].forks == arms[6].forks);
            // Among strong files the others' hands are drawn by their chances, and in thousands of draws a rounding turns one into the hand beside it: there it is the same up to the noise.
            let noise = |w: usize| if strong { 4.0 * (arms[5].noise[w] + arms[6].noise[w]).sqrt() } else { 0.0 };
            let near = |w: usize| (arms[5].ways[w] - arms[6].ways[w]).abs() < 0.01 + 1e-3 * arms[6].ways[w].abs() + noise(w);
            assert!(arms[6].forks > 0 && (0..3).all(near), "where two bots do differ, a rounding stays one");
        }
    }
}

/// It never raises, so it can't be where the other one's raise leads.
struct Quiet(Cards);

impl Strategy for Quiet {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut all = ActionProbs::new();
        self.0.action_probs(public, hole, &mut all);
        let (raises, rest): (Vec<(Action, f64)>, Vec<_>) = all.as_slice().iter().copied().partition(|x: &(Action, f64)| matches!(x.0, Action::RaiseTo(_)) && public.street() != Street::Preflop);
        let raised: f64 = raises.iter().map(|x| x.1).sum();
        rest.iter().for_each(|x| out.push(x.0, x.1));
        if raised > 0.0 {
            out.push(if public.legal_actions().check { Action::Check } else { Action::Call }, raised);
        }
    }
}

/// Two that differ only where a street begins with three or more in: whoever leaves the hands in which nothing can count any more finds the same, to the last digit, and asks for less.
#[test]
fn hands_in_which_two_cannot_differ_are_left() {
    struct Crowd(Shared, Shared);
    impl Strategy for Crowd {
        fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
            let street = public.street();
            // Who hadn't folded when the street began: whoever hasn't by now, and whoever folded on it.
            let folded_here = public.history().iter().filter(|m| m.street == street && matches!(m.action, Action::Fold)).count();
            let inside = (0..public.num_players()).filter(|&s| !public.is_folded(s)).count() + folded_here;
            let other = street != Street::Preflop && inside > 2;
            if other { &self.0 } else { &self.1 }.action_probs(public, hole, out);
        }
    }
    let (other, plain): (Shared, Shared) = (Arc::new(OTHER), Arc::new(PLAIN));
    let crowd: Shared = Arc::new(Crowd(Arc::clone(&other), Arc::clone(&plain)));
    for five in [|| Five::Strong(Arc::new(Cards { soft: true, ..PLAIN })), || Five::Minds(Arc::new(Cards { soft: true, ..PLAIN }))] {
        let of = |from_three: bool| {
            let mut table = job(vec![versus(Arc::clone(&crowd), Arc::clone(&plain))], five(), false);
            (table.hands, table.ways, table.last_cards, table.own_parts, table.from_three) = (200, vec![Hands::Own, Hands::All], 4, 5, from_three);
            table.row(0).unwrap().arms[0]
        };
        let (all, some) = (of(false), of(true));
        assert!(some.forks > 20 && some.forks == all.forks && some.ways == all.ways, "{} forks, {:?} and {:?}", some.forks, some.ways, all.ways);
        assert!(some.odd == 0 && some.decisions < all.decisions, "{} decisions of {}", some.decisions, all.decisions);
    }
    // One bot by itself can't be alike with anybody.
    let mut alone = job(vec![arm(OTHER)], Five::Weak(Kind::Amateur), false);
    alone.from_three = true;
    assert!(alone.row(0).is_err());
}

/// He plays as the file, but instead of folding to an opener with nobody else in he raises by an amount that the file never raises to.
struct Newcomer;

impl Strategy for Newcomer {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        PLAIN.action_probs(public, hole, out);
        let raises = public.history().iter().filter(|m| matches!(m.action, Action::RaiseTo(_))).count();
        let called = public.history().iter().any(|m| m.action == Action::Call);
        if let (Street::Preflop, 1, false, Some(raise)) = (public.street(), raises, called, public.legal_actions().raise) {
            let mut new = ActionProbs::new();
            out.as_slice().iter().for_each(|&(a, p)| new.push(if a == Action::Fold { Action::RaiseTo(raise.min_to + 7) } else { a }, p));
            *out = new;
        }
    }
}

/// One among five of a bot, looked at only from his new moves on: what he wins more than the file in his chair, to the last digits that adding up leaves, and far fewer decisions are looked at.
#[test]
fn only_what_follows_a_new_move_counts() {
    let free = |s: Shared| Arm { plays: Plays::Every(s), same_before_flop: false };
    let five = || Five::Bot(Arc::new(arm(Cards { soft: true, ..OTHER })));
    let row = |arms: Vec<Arm>, from_new: bool| {
        let mut job = job(arms, five(), false);
        (job.hands, job.ways, job.from_new) = (300, vec![Hands::Own, Hands::All], from_new);
        job.row(0).unwrap()
    };
    let both = row(vec![free(Arc::new(Newcomer)), free(Arc::new(PLAIN))], false);
    let new = row(vec![free(Arc::new(Newcomer)), free(Arc::new(PLAIN))], true);
    let [he, file, his, none] = [both.arms[0], both.arms[1], new.arms[0], new.arms[1]];
    for way in 1..3 {
        let more = he.ways[way] - file.ways[way];
        assert!((his.ways[way] - more).abs() < 1e-6 * (he.ways[way].abs() + file.ways[way].abs()), "{more} and {}", his.ways[way]);
        assert!(his.ways[way] != 0.0);
    }
    assert!((his.chips - (he.chips - file.chips)).abs() < 1e-6, "{} and {}", his.chips, he.chips - file.chips);
    assert!(none.decisions == 0 && none.ways == [0.0; 3] && none.chips == 0.0, "the file has no new moves");
    assert!(his.odd == 0 && his.decisions * 3 < 2 * he.decisions && his.forks > 100, "{} decisions of {}, {} forks", his.decisions, he.decisions, his.forks);

    // Not for a table where the others are no bot, nor for one who makes a move of the file's more often than it does.
    let mut wrong = job(vec![free(Arc::new(Newcomer))], Five::Strong(Arc::new(OTHER)), false);
    wrong.from_new = true;
    assert!(wrong.row(0).is_err());
}

/// Two bots in one chair: what the first wins more than the second is what their chips say and what two counts say, only calmer. Two that play alike
/// leave nothing at all.
#[test]
fn two_bots_are_held_against_each_other_in_one_chair() {
    let (other, soft): (Shared, Shared) = (Arc::new(OTHER), Arc::new(Cards { soft: true, ..PLAIN }));
    let mut same = job(vec![versus(Arc::clone(&other), Arc::clone(&other))], Five::Weak(Kind::Amateur), false);
    same.ways = vec![Hands::Own];
    let s = same.row(0).unwrap().arms[0];
    assert!(s.decisions > 0 && s.odd == 0 && s.forks == 0 && s.ways == [0.0; 3]);

    // By the chips of who plays.
    let mut pair = job(vec![versus(Arc::clone(&other), Arc::clone(&soft))], Five::Strong(Arc::new(PLAIN)), false);
    (pair.pairs, pair.ways) = (3, vec![Hands::Own, Hands::All]);
    agrees(&pair, 600);

    // By two counts: one that can't always be where the other one leads, and two that hardly differ, which is far calmer in one chair.
    let count = |arms: Vec<Arm>, f: &(dyn Fn(&[Sums]) -> f64 + Sync)| {
        let mut job = job(arms, Five::Weak(Kind::Learned), false);
        (job.pairs, job.ways) = (10, vec![Hands::Own]);
        let job = &job;
        let x: Vec<f64> = std::thread::scope(|s| {
            let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (0..400).filter(|n| n % 4 == k).map(|n| f(&job.row(n).unwrap().arms)).collect::<Vec<_>>())).collect();
            parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
        });
        let mean = x.iter().sum::<f64>() / x.len() as f64;
        (mean, (x.iter().map(|y| (y - mean).powi(2)).sum::<f64>() / (x.len() - 1) as f64 / x.len() as f64).sqrt())
    };
    let quiet: Shared = Arc::new(Quiet(Cards { soft: true, ..PLAIN }));
    let near: Shared = Arc::new(Nearly(Arc::clone(&other), soft, 0.05));
    for (a, calmer) in [(quiet, 1.5), (near, 0.5)] {
        let every = |x: &Shared| Arm { plays: Plays::Every(Arc::clone(x)), same_before_flop: false };
        let (one, by_one) = count(vec![versus(Arc::clone(&a), Arc::clone(&other))], &|arms| {
            assert_eq!(arms[0].odd, 0);
            arms[0].ways[1]
        });
        let (two, by_two) = count(vec![every(&a), every(&other)], &|arms| arms[0].ways[1] - arms[1].ways[1]);
        println!("in one chair {one:.0} ± {by_one:.0}, by two counts {two:.0} ± {by_two:.0}");
        assert!((one - two).abs() < 4.0 * by_one.hypot(by_two));
        assert!(by_one < calmer * by_two);
    }
}

/// It plays by the first strategy until it has bet or raised after the first round in five hands of its own, and by the second from then on: a bot whose books are of
/// the hands it has played itself, as a council's account is.
struct Books {
    plays: [Shared; 2],
    bets: u32,
}

impl Books {
    fn now(&self) -> &Shared {
        &self.plays[(self.bets >= 5) as usize]
    }
}

impl Remembers for Books {
    fn begin_session(&mut self, _: u64) {
        self.bets = 0;
    }
    fn begin_hand(&mut self, _: &View<'_>) {}
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        Chair(Arc::clone(self.now())).chances(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.bets += view.history().iter().any(|m| m.seat as usize == view.seat() && m.street != Street::Preflop && matches!(m.action, Action::RaiseTo(_))) as u32;
    }
    fn this_hand(&self) -> Option<Shared> {
        Some(Arc::clone(self.now()))
    }
}

/// Two bots with books of their own hands. One chair for both hands them the same hands, half of them played by the other one, and is wrong. Each through its own session, and
/// every hand judged in one chair, is right: by the chips to the last digit, and by the forks as two counts say.
#[test]
fn two_bots_with_books_of_their_own_play_their_own_sessions() {
    let (file, bold): (Shared, Shared) = (Arc::new(PLAIN), Arc::new(Late(Arc::new(PLAIN), Arc::new(Bold))));
    let quiet: Shared = Arc::new(Quiet(PLAIN));
    let books = |first: &Shared, then: &Shared| -> New {
        let plays = [Arc::clone(first), Arc::clone(then)];
        Arc::new(move || Box::new(Books { plays: plays.clone(), bets: 0 }))
    };
    // The first bets every river while its books are open. The second never bets at all.
    let (a, b) = (books(&bold, &file), books(&quiet, &quiet));
    let of = |plays: Plays| Arm { plays, same_before_flop: false };
    let mut table = job(
        vec![of(Plays::Apart([Arc::clone(&a), Arc::clone(&b)])), of(Plays::Versus([Arc::clone(&a), Arc::clone(&b)])), of(Plays::Remembers(Arc::clone(&a))), of(Plays::Remembers(Arc::clone(&b)))],
        Five::Weak(Kind::Learned),
        false,
    );
    (table.hands, table.pairs, table.ways) = (100, 10, vec![Hands::Own]);
    let rows = many(&table, 1200);
    assert!(rows.iter().flatten().all(|s| s.odd == 0));
    assert!(rows.iter().all(|r| (r[0].chips - (r[2].chips - r[3].chips)).abs() < 1e-6), "each plays the session that it plays alone");
    let two = |r: &[Sums]| r[2].ways[1] - r[3].ways[1];
    let ((apart, by), (off, off_by), (one, one_by)) = (mean(&rows, &|r| r[0].ways[1]), mean(&rows, &|r| r[0].ways[1] - two(r)), mean(&rows, &|r| r[1].ways[1] - two(r)));
    println!("each its own session {apart:.0} ± {by:.0}, from two counts {off:.0} ± {off_by:.0}; one chair for both from two counts {one:.0} ± {one_by:.0}");
    assert!(off.abs() < 4.0 * off_by);
    assert!(one.abs() > 5.0 * one_by, "one chair for both is wrong here, and it shows");
}

/// Two without a memory have nothing to write down, so it is the same whether they share the session or not, digit for digit. And two that play alike leave nothing.
#[test]
fn without_books_their_own_sessions_change_nothing() {
    let (other, soft): (Shared, Shared) = (Arc::new(OTHER), Arc::new(Cards { soft: true, ..PLAIN }));
    let apart = |a: &Shared, b: &Shared| {
        let new = |s: &Shared| -> New { let s = Arc::clone(s); Arc::new(move || Box::new(Chair(Arc::clone(&s)))) };
        Arm { plays: Plays::Apart([new(a), new(b)]), same_before_flop: false }
    };
    for (five, ways) in [(Five::Weak(Kind::Formula), vec![Hands::Own]), (Five::Strong(Arc::new(PLAIN)), vec![Hands::Own, Hands::All])] {
        let mut table = job(vec![apart(&other, &soft), versus(Arc::clone(&other), Arc::clone(&soft)), apart(&soft, &soft)], five, false);
        (table.ways, table.rivers, table.whole_from) = (ways, WHOLE, 20.0);
        for n in 0..3 {
            let [a, v, same] = table.row(n).unwrap().arms[..] else { unreachable!() };
            assert!(a.forks > 0 && (a.ways, a.streets, a.forks, a.decisions, a.odd) == (v.ways, v.streets, v.forks, v.decisions, v.odd));
            assert!(same.forks == 0 && same.ways == [0.0; 3] && same.chips == 0.0);
        }
    }
    // The chips of the two hands say the same as the forks, where small pots are looked at only now and then.
    let mut pair = job(vec![apart(&other, &soft)], Five::Strong(Arc::new(PLAIN)), false);
    (pair.pairs, pair.ways, pair.whole_from) = (3, vec![Hands::Own, Hands::All], 20.0);
    let rows = many(&pair, 1200);
    for way in [1, 2] {
        let ((value, by), (off, off_by)) = (mean(&rows, &|r| r[0].ways[way]), mean(&rows, &|r| r[0].ways[way] - r[0].chips));
        println!("way {way}: {value:.0} ± {by:.0}, from the chips {off:.0} ± {off_by:.0}");
        assert!(value.abs() > 5.0 * by && off.abs() < 4.0 * off_by);
    }
}

/// The sums of this many sessions, on four threads.
fn many(job: &Job, numbers: u64) -> Vec<Vec<Sums>> {
    std::thread::scope(|s| {
        let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (0..numbers).filter(|n| n % 4 == k).map(|n| job.row(n).unwrap().arms).collect::<Vec<_>>())).collect();
        parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
    })
}

/// The mean over the sessions and its error.
fn mean(rows: &[Vec<Sums>], f: &dyn Fn(&[Sums]) -> f64) -> (f64, f64) {
    let x: Vec<f64> = rows.iter().map(|r| f(r)).collect();
    let m = x.iter().sum::<f64>() / x.len() as f64;
    (m, (x.iter().map(|y| (y - m).powi(2)).sum::<f64>() / (x.len() - 1) as f64 / x.len() as f64).sqrt())
}

/// A council that is awake thinks in the hands that nobody looks at too, and there alone.
#[test]
fn whoever_is_awake_thinks_where_nobody_looks() {
    struct Awake(Arc<std::sync::Mutex<[u64; 2]>>, bool);
    impl Remembers for Awake {
        fn begin_session(&mut self, _: u64) {}
        fn begin_hand(&mut self, _: &View<'_>) {
            self.1 = true;
        }
        fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
            self.0.lock().unwrap()[self.1 as usize] += 1;
            vec![(view.check_or_call(), 1.0)]
        }
        fn end_hand(&mut self, _: &View<'_>) {}
        fn this_hand(&self) -> Option<Shared> {
            Some(Arc::new(Calls))
        }
        fn rest(&mut self) {
            self.1 = false;
        }
    }
    let asked = |awake: bool| {
        let seen = Arc::new(std::sync::Mutex::new([0; 2]));
        let new = |seen: &Arc<std::sync::Mutex<[u64; 2]>>| -> New { let seen = Arc::clone(seen); Arc::new(move || Box::new(Awake(Arc::clone(&seen), true))) };
        let mut job = job(vec![Arm { plays: Plays::Apart([new(&seen), new(&seen)]), same_before_flop: false }], Five::Weak(Kind::Formula), false);
        (job.hands, job.pairs, job.whole_from, job.awake, job.ways) = (60, 1, 20.0, awake, vec![Hands::Own]);
        job.row(0).unwrap();
        let out = *seen.lock().unwrap();
        out
    };
    let ([asleep, thought], [never, always]) = (asked(false), asked(true));
    assert!(asleep > 0 && thought > 0 && never == 0 && always == asleep + thought, "{asleep} {thought} {never} {always}");
}

/// It checks and calls.
struct Calls;

impl Strategy for Calls {
    fn action_probs(&self, public: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
        out.push(if public.legal_actions().check { Action::Check } else { Action::Call }, 1.0);
    }
}

const WHOLE: Option<Rivers> = Some(Rivers { draws: 64, rare: 0.0 });

/// A river of two worked out over every hand of both gives what its forks give, one by one, with far less noise: against a file and against each kind of weak player,
/// for two who came there alike and for two who didn't. Here every hand of the others is averaged in the forks too, so the two counts share all but the play-outs.
#[test]
fn a_river_worked_out_whole_is_the_sum_of_its_forks() {
    // `RIVERS=1600`: a longer look, by hand.
    let count: u64 = std::env::var("RIVERS").map_or(80, |n| n.parse().expect("a number of tables"));
    let other: Shared = Arc::new(OTHER);
    let quiet: Shared = Arc::new(Quiet(Cards { soft: true, ..PLAIN }));
    // It plays as the file until the river, and there it bets whatever it holds.
    let late: Shared = Arc::new(Late(Arc::new(PLAIN), Arc::new(Bold)));
    let tables = [Five::Strong(Arc::new(PLAIN)), Five::Weak(Kind::Formula), Five::Weak(Kind::Amateur), Five::Weak(Kind::Learned)];
    for (five, name) in tables.into_iter().zip(["file", "formula", "amateur", "learned"]) {
        for (a, b, alike) in [(&late, &(Arc::new(PLAIN) as Shared), true), (&quiet, &other, false)] {
            let of = |rivers| {
                let mut job = job(vec![versus(Arc::clone(a), Arc::clone(b))], five.clone(), false);
                (job.pairs, job.ways, job.rivers) = (200, vec![Hands::All], rivers);
                job
            };
            let (forks, whole) = (of(None), of(WHOLE));
            let rows: Vec<[Sums; 2]> = std::thread::scope(|s| {
                let (forks, whole) = (&forks, &whole);
                let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (0..count).filter(|n| n % 4 == k).map(|n| [forks, whole].map(|j| j.row(n).unwrap().arms[0])).collect::<Vec<_>>())).collect();
                parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
            });
            let river = |s: &Sums| s.streets[3];
            assert!(rows.iter().flatten().all(|s| s.odd == 0));
            assert!(rows.iter().all(|[f, w]| f.streets[..3] == w.streets[..3] && f.chips == w.chips), "nothing changes before the river");
            let mean = |f: &dyn Fn(&[Sums; 2]) -> f64| {
                let x: Vec<f64> = rows.iter().map(f).collect();
                let m = x.iter().sum::<f64>() / x.len() as f64;
                (m, (x.iter().map(|y| (y - m).powi(2)).sum::<f64>() / (x.len() - 1) as f64 / x.len() as f64).sqrt())
            };
            let ((by_forks, _), (at_once, off), (apart, by)) = (mean(&|r| river(&r[0])), mean(&|r| river(&r[1])), mean(&|r| river(&r[1]) - river(&r[0])));
            println!("{name}, {}: its forks {by_forks:.0}, whole {at_once:.0} ± {off:.0}, {apart:.1} ± {by:.1} apart", if alike { "alike before the river" } else { "on two ways" });
            assert!(at_once.abs() > 4.0 * off || !alike, "there is something to see");
            assert!(by < 0.25 * at_once.abs() || !alike, "a quarter more or less would be seen");
            assert!(apart.abs() < 4.0 * by, "{name}: {apart} ± {by}");
        }
    }
}

/// And it is what the chips say. Two that play alike leave nothing at all.
#[test]
fn whole_rivers_give_what_the_chips_give() {
    let (other, soft): (Shared, Shared) = (Arc::new(OTHER), Arc::new(Cards { soft: true, ..PLAIN }));
    let mut same = job(vec![versus(Arc::clone(&other), Arc::clone(&other))], Five::Weak(Kind::Amateur), false);
    (same.ways, same.rivers) = (vec![Hands::Own], WHOLE);
    let s = same.row(0).unwrap().arms[0];
    assert!(s.decisions > 0 && s.odd == 0 && s.forks == 0 && s.ways == [0.0; 3]);
    let mut pair = job(vec![versus(other, soft)], Five::Strong(Arc::new(PLAIN)), false);
    (pair.pairs, pair.ways, pair.rivers) = (3, vec![Hands::Own, Hands::All], WHOLE);
    agrees(&pair, 600);
}

/// It bets the pot whenever it can, and calls everything.
struct Bold;

impl Strategy for Bold {
    fn action_probs(&self, public: &PublicState<'_>, _: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let bets = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
        match legal.raise {
            Some(raise) if bets < 2 => out.push(Action::RaiseTo((public.max_bet() + public.pot()).max(raise.min_to).min(raise.max_to)), 1.0),
            _ => out.push(if legal.check { Action::Check } else { Action::Call }, 1.0),
        }
    }
}

/// The first strategy, and the second on the river.
struct Late(Shared, Shared);

impl Strategy for Late {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        if public.street() == Street::River { &self.1 } else { &self.0 }.action_probs(public, hole, out)
    }
}

/// The first strategy, and this share of the second.
struct Nearly(Shared, Shared, f64);

impl Strategy for Nearly {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        for (s, share) in [(&self.0, 1.0 - self.2), (&self.1, self.2)] {
            let mut all = ActionProbs::new();
            s.action_probs(public, hole, &mut all);
            all.as_slice().iter().for_each(|x| out.push(x.0, x.1 / all.total() * share));
        }
    }
}

/// It folds whatever it is dealt, or checks where that is free.
struct Leaves;

impl Remembers for Leaves {
    fn begin_session(&mut self, _: u64) {}
    fn begin_hand(&mut self, _: &View<'_>) {}
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        vec![(view.check_or_fold(), 1.0)]
    }
    fn end_hand(&mut self, _: &View<'_>) {}
}

/// Five bots that don't play alike, as councils with notes of their own do: the attacker knows each of them. If they do play alike, nothing changes.
#[test]
fn each_seat_may_have_a_strategy_of_its_own() {
    let seats = |of: &dyn Fn(usize) -> Cards| Arm {
        plays: Plays::Seats(std::array::from_fn(|s| (s > 0).then(|| Arc::new(of(s)) as Shared))),
        same_before_flop: true,
    };
    // The attacker lives on who gives up too much; a plain player gains from low cards that are liked.
    for (five, bot) in [(Five::Attacker(Arc::new(Lbr6Config::fcpa6())), Cards { soft: true, ..PLAIN }), (Five::Strong(Arc::new(PLAIN)), OTHER)] {
        let mut same = job(vec![arm(bot), seats(&|_| bot), seats(&|_| PLAIN)], five.clone(), true);
        (same.hands, same.pairs, same.ways) = (20, 3, vec![Hands::All]);
        let arms = same.row(0).unwrap().arms;
        let figures = |s: &Sums| (s.chips, s.ways, s.noise, s.streets, s.decisions, s.forks, s.odd);
        assert!(arms[0].forks > 0);
        assert_eq!(figures(&arms[0]), figures(&arms[1]));
        assert_eq!((arms[2].chips, arms[2].ways, arms[2].forks), (0.0, [0.0; 3], 0));
        let mut mixed = job(vec![seats(&|s| if s == 3 { PLAIN } else { bot })], five, true);
        (mixed.hands, mixed.pairs, mixed.ways) = (10, 3, vec![Hands::All]);
        agrees(&mixed, 600);
    }
}

/// The mean of what `f` reads from a table number, and its error.
fn read(rows: &[Sums], f: impl Fn(&Sums) -> f64) -> (f64, f64) {
    let x: Vec<f64> = rows.iter().map(f).collect();
    let n = x.len() as f64;
    let mean = x.iter().sum::<f64>() / n;
    (mean, (x.iter().map(|y| (y - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}

/// Every way of counting gives what the chips give, and each is calmer than the one before it.
fn agrees(job: &Job, numbers: u64) {
    // More hands for a closer look: FORKS_TIMES=10.
    let numbers = numbers * std::env::var("FORKS_TIMES").map_or(1, |x| x.parse().unwrap());
    let rows: Vec<Vec<Sums>> = std::thread::scope(|s| {
        let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (0..numbers).filter(|n| n % 4 == k).map(|n| job.row(n).unwrap().arms).collect::<Vec<_>>())).collect();
        parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
    });
    assert!(rows.iter().flatten().all(|s| s.odd == 0));
    for a in 0..job.arms.len() {
        let rows: Vec<Sums> = rows.iter().map(|r| r[a]).collect();
        let (chips, off) = read(&rows, |s| s.chips);
        let last = Hands::WAYS.iter().rposition(|w| job.ways.contains(w)).unwrap();
        let (calm, by) = read(&rows, |s| s.ways[last]);
        assert!(calm.abs() > 5.0 * by, "there is something to see: {calm} ± {by}");
        let mut before = off;
        for w in (0..3).filter(|&w| job.ways.contains(&Hands::WAYS[w])) {
            let (value, error) = read(&rows, |s| s.ways[w]);
            let (apart, by) = read(&rows, |s| s.ways[w] - s.chips);
            println!("arm {a}: chips {chips:.0} ± {off:.0}, way {w} {value:.0} ± {error:.0}, apart {apart:.0} ± {by:.0}");
            assert!(apart.abs() < 4.0 * by, "way {w}: {value} against {chips}, apart {apart} ± {by}");
            assert!(error <= before * 1.02, "way {w}: {error} after {before}");
            before = error;
        }
        assert!((read(&rows, |s| s.streets.iter().sum::<f64>() - s.ways[last]).0).abs() < 1e-6);
    }
}

#[test]
fn among_copies_of_a_file_the_forks_give_what_the_chips_give() {
    agrees(&job(vec![arm(OTHER), Arm { plays: Plays::One(Arc::new(OTHER)), same_before_flop: true }], Five::Strong(Arc::new(PLAIN)), false), 400);
}

#[test]
fn alone_among_five_of_the_bot_too() {
    agrees(&job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), true), 400);
}

#[test]
fn among_weak_players_of_every_kind_too() {
    for kind in [Kind::Formula, Kind::Amateur, Kind::Learned] {
        agrees(&job(vec![arm(OTHER)], Five::Weak(kind), false), 400);
    }
}

/// The folk's open people for practice, five for a table number, as they are or with the trick of the tiny bet.
fn people(tiny: bool) -> Five {
    Five::People(Arc::new(move |number| {
        let seat = |p: folk::Person| if tiny { Agent::new("tiny", move || Box::new(Tiny(Box::new(p.clone())))) } else { Agent::of("still", p) };
        Ok(folk::persons(1_317_858, number, 5)?.into_iter().map(seat).collect())
    }))
}

/// People whose mood goes up and down with what happens to them.
#[test]
fn among_people_who_remember_too() {
    for tiny in [false, true] {
        let mut job = job(vec![Arm { plays: Plays::Every(Arc::new(Cards { turned: true, always: true, soft: false })), same_before_flop: false }], people(tiny), false);
        assert!(job.row(0).is_err_and(|e| e.contains("leave the way `all` out")));
        job.ways = vec![Hands::Dealt, Hands::Own];
        agrees(&job, 200);
    }
}

/// Five who go by feeling and also remember what they thought earlier in the hand.
#[test]
fn among_people_who_think_through_the_hand_too() {
    let five = Five::People(Arc::new(|number| Ok((0..5).map(|seat| Agent::of("gut", Anew(gut::Gut::new(gut::tables::traits(1_317_350, number, seat))))).collect())));
    let mut job = job(vec![Arm { plays: Plays::Every(Arc::new(Cards { turned: true, always: true, soft: false })), same_before_flop: false }], five, false);
    job.ways = vec![Hands::Dealt, Hands::Own];
    agrees(&job, 200);
}

/// Plays by its cards, and likes them more after a lost hand.
#[derive(Clone)]
struct Feels {
    lost: bool,
}

impl Feels {
    fn says(&self, view: &View<'_>) -> Vec<(Action, f64)> {
        let mut probs = ActionProbs::new();
        let state = search::real::rebuild(&view.config(), view.history(), view.board());
        Cards { soft: self.lost, ..PLAIN }.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
        probs.as_slice().iter().map(|x| (x.0, x.1 / probs.total())).collect()
    }
}

impl Player for Feels {
    fn act(&mut self, view: &View<'_>) -> Action {
        let says = self.says(view);
        says[view.pick(&says.iter().map(|x| x.1).collect::<Vec<_>>())].0
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.lost = view.net().is_some_and(|x| x < 0);
    }
}

/// The hands of people with moods can be averaged too, if they are asked what they do with each: the same mean, and calmer.
#[test]
fn people_can_be_asked_about_every_hand() {
    let seats = || Five::People(Arc::new(|_| Ok(vec![Agent::of("feels", Feels { lost: false }); 5])));
    for says in [true, false] {
        let new = move || -> Box<dyn Sits> {
            if says {
                Box::new(Keeps::new(Feels { lost: false }, |p| {
                    let p = p.clone();
                    Some(Arc::new(move |view: &View<'_>| p.says(view)))
                }))
            } else {
                Box::new(Keeps::new(Feels { lost: false }, |_| None))
            }
        };
        let mut job = job(vec![arm(OTHER)], seats(), false);
        job.asked = Some(Arc::new(move |_| Ok((0..5).map(|_| new()).collect())));
        (job.hands, job.pairs, job.ways) = (if says { 50 } else { 12 }, 5, vec![Hands::Own, Hands::All]);
        agrees(&job, 400);
    }
}

/// Asked as often as you like, it answers as at the first time, and goes on from hand to hand as before.
#[test]
fn who_decides_anew_is_not_changed_by_a_question() {
    /// Raises at its first question of a hand and checks or calls ever after; every hand makes the raise bigger.
    #[derive(Clone, Default)]
    struct Moody {
        asked: u32,
        hands: Chips,
    }
    impl Player for Moody {
        fn begin_hand(&mut self, _: &View<'_>) {
            self.asked = 0;
        }
        fn act(&mut self, view: &View<'_>) -> Action {
            self.asked += 1;
            if self.asked == 1 { Action::RaiseTo((3 + self.hands) * view.big_blind()) } else { Action::Call }
        }
        fn end_hand(&mut self, _: &View<'_>) {
            self.hands += 1;
        }
    }
    let state = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table"), 1);
    let view = View::new(&state, state.current_player().expect("somebody's turn"), 1);
    let (mut plain, mut anew) = (Moody::default(), Anew(Moody::default()));
    for hand in 0..3 {
        plain.begin_hand(&view);
        anew.begin_hand(&view);
        let first = Action::RaiseTo((3 + hand) * 100);
        assert_eq!([plain.act(&view), plain.act(&view)], [first, Action::Call]);
        assert_eq!([anew.act(&view), anew.act(&view)], [first, first]);
        plain.end_hand(&view);
        anew.end_hand(&view);
    }
}

/// Every bot meets the same people in the same moods: what one bot did to them changes nothing for the next, and the file under a second name reads 0.
#[test]
fn the_people_live_through_the_files_hands_alone() {
    let mut job = job(vec![arm(OTHER), arm(PLAIN), arm(OTHER)], people(true), false);
    job.ways = vec![Hands::Own];
    let row = job.row(0).unwrap();
    assert_eq!((row.arms[1].chips, row.arms[1].ways, row.arms[1].forks), (0.0, [0.0; 3], 0));
    assert!(row.arms[0].forks > 0);
    assert_eq!((row.arms[0].chips, row.arms[0].ways), (row.arms[2].chips, row.arms[2].ways));

    // And the moods are there: people who forget every hand play the same cards otherwise.
    struct Forgets(Box<dyn Player>);
    impl Player for Forgets {
        fn act(&mut self, view: &View<'_>) -> Action {
            self.0.act(view)
        }
    }
    let Five::People(seats) = people(true) else { unreachable!() };
    job.five = Five::People(Arc::new(move |number| Ok(seats(number)?.into_iter().map(|a| Agent::new("forgets", move || Box::new(Forgets(a.player())))).collect())));
    assert_ne!(job.row(0).unwrap().file, row.file);
}

/// Told the trick, they bet one big blind exactly where they would have checked after the flop, and do everything else as before.
#[test]
fn the_trick_of_the_tiny_bet() {
    struct Beside {
        as_ever: Box<dyn Player>,
        told: Tiny,
    }
    static BETS: AtomicUsize = AtomicUsize::new(0);
    impl Player for Beside {
        fn act(&mut self, view: &View<'_>) -> Action {
            let (a, b) = (self.as_ever.act(view), self.told.act(view));
            if a == Action::Check && view.street() != Street::Preflop {
                assert_eq!(b, Action::RaiseTo(view.big_blind()));
                BETS.fetch_add(1, Ordering::Relaxed);
            } else {
                assert_eq!(a, b);
            }
            b
        }
    }
    let Five::People(seats) = people(false) else { unreachable!() };
    let five = Five::People(Arc::new(move |number| {
        Ok(seats(number)?.into_iter().map(|a| Agent::new("beside", move || Box::new(Beside { as_ever: a.player(), told: Tiny(a.player()) }))).collect())
    }));
    let mut job = job(vec![], five, false);
    job.ways = vec![Hands::Own];
    job.row(0).unwrap();
    assert!(BETS.load(Ordering::Relaxed) > 20);
}

/// On a judging seed nobody looks into the weak players' books. The bot's own hand can be averaged without that.
#[test]
fn on_a_judging_seed_the_books_stay_closed() {
    let mut job = job(vec![arm(OTHER)], Five::Weak(Kind::Amateur), false);
    job.players = 1_316_701;
    assert!(job.row(0).is_err_and(|e| e.contains("nobody looks into those players")));
    // (Another reader of the same table, on a tuning seed: the figures don't change when the books stay closed.)
    job.players = 1_316_601;
    let whole = job.row(0).unwrap().arms[0];
    job.ways = vec![Hands::Own];
    let own = job.row(0).unwrap().arms[0];
    assert_eq!((own.chips, own.ways[1], own.forks), (whole.chips, whole.ways[1], whole.forks));
}

#[test]
fn a_bot_that_plays_otherwise_before_the_flop_too() {
    let mut job = job(vec![arm(Cards { turned: true, always: true, soft: false })], Five::Strong(Arc::new(PLAIN)), false);
    job.arms[0].same_before_flop = false;
    agrees(&job, 400);
}

#[test]
fn skipping_small_pots_changes_the_noise_and_not_the_mean() {
    let whole = job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), false);
    let mut some = job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), false);
    some.whole_from = 20.0;
    let rows = |job: &Job| (0..160).map(|n| job.row(n).unwrap().arms[0]).collect::<Vec<_>>();
    let (a, b) = (rows(&whole), rows(&some));
    let apart: Vec<Sums> = a.iter().zip(&b).map(|(x, y)| Sums { chips: x.chips - y.chips, ways: std::array::from_fn(|w| x.ways[w] - y.ways[w]), ..*x }).collect();
    let decisions = |r: &[Sums]| r.iter().map(|s| s.decisions).sum::<u64>();
    assert!(decisions(&b) * 3 < decisions(&a) * 2, "{} {}", decisions(&b), decisions(&a));
    for f in [(|s: &Sums| s.chips) as fn(&Sums) -> f64, |s| s.ways[0], |s| s.ways[2]] {
        let (mean, error) = read(&apart, f);
        assert!(mean.abs() < 4.0 * error, "{mean} ± {error}");
    }
}

/// Five that think play the hand as they are, and as the file in the play-outs: the chips are those of a table with them, and if they play as the
/// file does, so is everything else.
#[test]
fn five_that_think_play_the_hand_and_the_file_plays_it_on() {
    let row = |five: Five| job(vec![arm(OTHER)], five, false).row(3).unwrap().arms.remove(0);
    let (file, other) = (|| Arc::new(PLAIN) as Shared, || Arc::new(OTHER) as Shared);
    let what = |s: &Sums| (s.chips, s.ways, s.noise, s.streets, s.decisions, s.forks, s.odd);
    assert_eq!(what(&row(Five::Thinkers(file()))), what(&row(Five::Strong(file()))));
    let (think, strong) = (row(Five::Thinkers(other())), row(Five::Strong(other())));
    assert_eq!((think.chips, think.decisions, think.forks, think.odd), (strong.chips, strong.decisions, strong.forks, 0));
    assert!(think.forks > 0 && think.ways != strong.ways, "the play-outs are another's");
}

/// Five whose last street is worked out with their own play, and who think on to the end of a fork's street. If they play as the file from the next street on, that is
/// the whole truth, to the last digit; and on a last card it always is.
#[test]
fn five_that_think_to_the_end_of_the_street() {
    /// OTHER on one street, and the file elsewhere.
    struct On(Street);
    impl Strategy for On {
        fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
            (if public.street() == self.0 { OTHER } else { PLAIN }).action_probs(public, hole, out)
        }
    }
    let soft = || Arc::new(Cards { soft: true, ..PLAIN }) as Shared;
    let row = |two: Shared, five: Five, rivers| {
        let mut job = job(vec![versus(two, Arc::new(PLAIN))], five, false);
        job.rivers = rivers;
        job.row(3).unwrap().arms.remove(0)
    };
    let what = |s: &Sums| (s.chips, s.ways, s.noise, s.streets, s.decisions, s.forks, s.odd);
    for street in [Street::Turn, Street::River] {
        let five = || Arc::new(On(street)) as Shared;
        let two = || Arc::new(On(street)) as Shared;
        for rivers in [None, WHOLE] {
            let (minds, strong) = (row(two(), Five::Minds(five()), rivers), row(two(), Five::Strong(five()), rivers));
            assert!(strong.forks > 0);
            assert_eq!(what(&minds), what(&strong), "{street:?} {rivers:?}");
        }
        let thinkers = row(two(), Five::Thinkers(five()), None);
        assert_ne!(thinkers.ways, row(two(), Five::Strong(five()), None).ways, "the file answers for these");
    }
    let (minds, strong) = (row(soft(), Five::Minds(Arc::new(PLAIN)), WHOLE), row(soft(), Five::Strong(Arc::new(PLAIN)), WHOLE));
    assert_eq!(what(&minds), what(&strong));
}

/// In a hand that the bot has left nobody of these five thinks.
#[test]
fn five_that_think_rest_where_the_bot_is_out() {
    struct Counts(std::sync::atomic::AtomicU64);
    impl Strategy for Counts {
        fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
            self.0.fetch_add(public.is_folded(0) as u64, std::sync::atomic::Ordering::Relaxed);
            PLAIN.action_probs(public, hole, out)
        }
    }
    let asked = |five: fn(Shared) -> Five| {
        let counts = Arc::new(Counts(Default::default()));
        let row = job(vec![versus(Arc::new(OTHER), Arc::new(PLAIN))], five(counts.clone()), false).row(3).unwrap();
        (counts.0.load(std::sync::atomic::Ordering::Relaxed), row.arms[0].ways)
    };
    let (minds, thinkers) = (asked(Five::Minds), asked(Five::Thinkers));
    assert_eq!((minds.0, minds.1), (0, thinkers.1));
    assert!(thinkers.0 > 0);
}

/// Some weak and some strong at one table: the forks say what the chips say, however they are averaged.
#[test]
fn at_a_mixed_table_too() {
    let strong = || Arc::new(OTHER) as Shared;
    for (kind, weak) in [(Kind::Formula, 2), (Kind::Amateur, 3), (Kind::Learned, 2)] {
        agrees(&job(vec![arm(Cards { soft: true, ..PLAIN })], Five::Mixed(kind, weak, strong()), false), 400);
    }
    // Two in one chair, with whole rivers, small pots looked at now and then: the exam's own way.
    for (kind, weak) in [(Kind::Formula, 3), (Kind::Learned, 2)] {
        let new = |s: Cards| -> New { Arc::new(move || Box::new(Chair(Arc::new(s)))) };
        let pair = Arm { plays: Plays::Apart([new(OTHER), new(Cards { soft: true, ..PLAIN })]), same_before_flop: false };
        let mut pair = job(vec![pair], Five::Mixed(kind, weak, strong()), false);
        (pair.pairs, pair.ways, pair.rivers, pair.whole_from) = (3, vec![Hands::Own], WHOLE, 10.0);
        agrees(&pair, 1200);
    }
}

/// Counts the hands that it is asked about at once, and plays on as another strategy.
struct Counted(Shared, Arc<AtomicUsize>);

impl Strategy for Counted {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.action_probs(public, hole, out)
    }
    fn action_prob_for_range(&self, public: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.1.fetch_add(hands.len(), Ordering::Relaxed);
        self.0.action_prob_for_range(public, action, hands, out)
    }
}

/// Two bots are asked about one part of the hands that they could hold, the part of the hand they were dealt: every chip and move is the same to the last digit, the
/// mean is the same, and that costs a part of the questions. At a table of weak players, at a mixed one and among strong ones, with whole rivers and without.
#[test]
fn a_part_of_our_own_hands_says_the_same_with_fewer_questions() {
    let new = |s: Shared| -> New { Arc::new(move || Box::new(Chair(Arc::clone(&s)))) };
    let tables = [(Five::Weak(Kind::Formula), WHOLE), (Five::Weak(Kind::Amateur), None), (Five::Mixed(Kind::Learned, 2, Arc::new(OTHER)), WHOLE), (Five::Strong(Arc::new(PLAIN)), WHOLE)];
    for (five, rivers) in tables {
        let played = |own_parts: usize| {
            let asked = Arc::new(AtomicUsize::new(0));
            let bots = [OTHER, PLAIN].map(|c| new(Arc::new(Counted(Arc::new(c), Arc::clone(&asked)))));
            let mut table = job(vec![Arm { plays: Plays::Apart(bots), same_before_flop: false }], five.clone(), false);
            (table.pairs, table.ways, table.rivers, table.whole_from, table.own_parts) = (10, vec![Hands::Own], rivers, 10.0, own_parts);
            let rows = many(&table, 900);
            assert!(rows.iter().flatten().all(|s| s.odd == 0));
            (rows, asked.load(Ordering::Relaxed) as f64)
        };
        let (all, every) = played(1);
        for parts in [4, NUM_COMBOS] {
            let (some, few) = played(parts);
            assert!(all.iter().zip(&some).all(|(a, b)| (a[0].chips, a[0].decisions) == (b[0].chips, b[0].decisions)), "nobody plays another move");
            assert!((0.7..1.4).contains(&(few * parts as f64 / every)), "{few} of {every} hands asked about, one part in {parts}");
            let ((value, by), (off, off_by)) = (mean(&some, &|r| r[0].ways[1]), mean(&some, &|r| r[0].ways[1] - r[0].chips));
            let both: Vec<Vec<Sums>> = all.iter().zip(&some).map(|(a, b)| vec![a[0], b[0]]).collect();
            let ((apart, apart_by), (_, whole_by)) = (mean(&both, &|r| r[1].ways[1] - r[0].ways[1]), mean(&both, &|r| r[0].ways[1]));
            println!("one part in {parts}: {value:.0} ± {by:.0} (all hands: ± {whole_by:.0}), from all hands {apart:.0} ± {apart_by:.0}, from the chips {off:.0} ± {off_by:.0}");
            assert!(apart.abs() < 4.0 * apart_by && off.abs() < 4.0 * off_by);
            assert!(value.abs() > 4.0 * by, "there is something to see: {value} ± {by}");
        }
    }
}

/// A river of two played with several last cards: every chip and pot stays, the mean stays, on the flop and the turn to the last digit, and the river's figure gets calmer.
#[test]
fn more_last_cards_say_the_same_with_less_noise() {
    let new = |s: Shared| -> New { Arc::new(move || Box::new(Chair(Arc::clone(&s)))) };
    let table = |last_cards: usize, five: Five| {
        let mut table = job(vec![Arm { plays: Plays::Versus([OTHER, PLAIN].map(|c| new(Arc::new(c)))), same_before_flop: false }], five, false);
        (table.pairs, table.ways, table.own_parts, table.last_cards) = (10, vec![Hands::All], 4, last_cards);
        table
    };
    let once = many(&table(1, Five::Strong(Arc::new(PLAIN))), 900);
    let river = |r: &[Sums]| r[0].streets[3];
    let (value, by) = mean(&once, &river);
    for cards in [6, 99] {
        let more = many(&table(cards, Five::Strong(Arc::new(PLAIN))), 900);
        assert!(more.iter().flatten().all(|s| s.odd == 0));
        assert!(once.iter().zip(&more).all(|(a, b)| a[0].chips == b[0].chips && a[0].streets[..3] == b[0].streets[..3]), "nobody plays another move");
        let ((calm, calm_by), (off, off_by)) = (mean(&more, &river), mean(&once.iter().zip(&more).map(|(a, b)| vec![a[0], b[0]]).collect::<Vec<_>>(), &|r| r[1].streets[3] - r[0].streets[3]));
        println!("{cards} last cards: {calm:.0} ± {calm_by:.0}, one alone {value:.0} ± {by:.0}, apart {off:.0} ± {off_by:.0}");
        assert!(off.abs() < 4.0 * off_by && calm_by < 0.75 * by && calm.abs() > 4.0 * calm_by);
    }
    assert!(table(2, Five::Weak(Kind::Formula)).row(1).is_err(), "a weak player isn't asked for a hand that he plays once more");
}

/// Plays on as the first strategy, but on the turn it always bets or raises with the lowest hands, or with high ones, and on the river it checks high ones: by the switches.
struct Steps(Cards, [bool; 3]);

impl Strategy for Steps {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let at = out.as_slice().len();
        self.0.action_probs(public, hole, out);
        let (high, raise) = (hole[0] / 4 + hole[1] / 4, out.as_slice()[at..].iter().map(|x| x.0).find(|a| matches!(a, Action::RaiseTo(_))));
        let step = match (public.street(), raise) {
            (Street::Turn, Some(raise)) if (self.1[0] && high <= 3) || (self.1[1] && high >= 14) => raise,
            (Street::River, _) if self.1[2] && high >= 14 && public.legal_actions().check => Action::Check,
            _ => return,
        };
        assert_eq!(at, 0);
        out.clear();
        out.push(step, 1.0);
    }
}

/// Added up by the first step in which two bots differ with a hand, nothing is lost, each class is what a bot with that step alone wins, and what comes after a step counts to it.
#[test]
fn a_sum_by_first_steps_says_what_each_step_wins() {
    let new = |s: Shared| -> New { Arc::new(move || Box::new(Chair(Arc::clone(&s)))) };
    let soft = Cards { soft: true, ..PLAIN };
    let arm = |on: [bool; 3]| Arm { plays: Plays::Versus([new(Arc::new(Steps(soft, on))), new(Arc::new(soft))]), same_before_flop: false };
    let mut table = job(vec![arm([true, true, false]), arm([true, false, false]), arm([false, true, false]), arm([true, true, true])], Five::Strong(Arc::new(PLAIN)), false);
    (table.pairs, table.ways) = (20, vec![Hands::All]);
    let rows = many(&table, 400);
    // Street, then three for each kind of move: a raise that the other makes less than once in 100, or more than once in 10; a check on the river.
    let (rare, often, check) = ((2, 9), (2, 11), (3, 5));
    let at = |s: &Sums, class: (usize, usize)| s.first[class.0][class.1];
    for s in rows.iter().flatten() {
        assert!((s.first.iter().flatten().sum::<f64>() - s.ways[2]).abs() < 1e-6 * (1.0 + s.ways[2].abs()), "nothing is lost: {s:?}");
    }
    for row in &rows {
        for (s, on) in row.iter().zip([vec![rare, often], vec![rare], vec![often], vec![rare, often, check]]) {
            assert!((0..4).flat_map(|a| (0..12).map(move |b| (a, b))).all(|c| on.contains(&c) || at(s, c) == 0.0), "{s:?}");
        }
    }
    for (class, alone) in [(rare, 1), (often, 2)] {
        let (value, by) = mean(&rows, &|r| at(&r[0], class));
        let (off, off_by) = mean(&rows, &|r| at(&r[0], class) - r[alone].ways[2]);
        println!("{class:?}: {value:.1} ± {by:.1}, apart from the bot with that step alone {off:.1} ± {off_by:.1}");
        assert!(value != 0.0 && off.abs() < 4.0 * off_by, "{value} ± {by}, {off} ± {off_by}");
    }
    // Who raised on the turn and checks the river has the river's worth under the turn's step.
    let (late, by) = mean(&rows, &|r| r[3].streets[3] - at(&r[3], check));
    println!("the river's worth of hands that differed before it: {late:.1} ± {by:.1}");
    assert!(late != 0.0);
}

/// Notes which seats it was asked to play, and plays on as another strategy.
struct Asked(Shared, Arc<AtomicUsize>);

impl Strategy for Asked {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.1.fetch_or(1 << public.current_player().expect("somebody decides"), Ordering::Relaxed);
        self.0.action_probs(public, hole, out)
    }
}

/// Every chair is weak as often as any other, and the strong one plays in the others and nowhere else.
#[test]
fn at_a_mixed_table_the_weak_ones_move_on() {
    for weak in 1..5 {
        let all: Vec<[bool; 5]> = (0..5).map(|n| weak_chairs(weak, n)).collect();
        assert!(all.iter().all(|c| c.iter().filter(|w| **w).count() == weak));
        assert!((0..5).all(|k| all.iter().filter(|c| c[k]).count() == weak));
        for (n, chairs) in all.iter().enumerate() {
            let seen = Arc::new(AtomicUsize::new(0));
            let mut table = job(vec![arm(OTHER)], Five::Mixed(Kind::Formula, weak, Arc::new(Asked(Arc::new(PLAIN), Arc::clone(&seen)))), false);
            (table.pairs, table.ways) = (3, vec![Hands::Own]);
            table.row(n as u64).unwrap();
            let strong = (0..5).filter(|&k| !chairs[k]).map(|k| 1 << (k + 1)).sum::<usize>();
            assert_eq!(seen.load(Ordering::Relaxed), strong, "{weak} weak, number {n}");
        }
    }
    for (weak, lone) in [(0, false), (5, false), (2, true)] {
        assert!(job(vec![arm(OTHER)], Five::Mixed(Kind::Formula, weak, Arc::new(PLAIN)), lone).row(0).is_err());
    }
    assert!(Job { chairs: 5, ..job(vec![arm(OTHER)], Five::Mixed(Kind::Formula, 2, Arc::new(PLAIN)), false) }.row(0).is_err());
}

/// The tables from before the mixed ones, as the engine of before gave them (30 December 2026, e813b061): seating some of both changed none of them.
#[test]
fn the_old_tables_stay_as_they_were() {
    let strong = || Five::Strong(Arc::new(Cards { soft: true, ..PLAIN }));
    let new = |s: Cards| -> New { Arc::new(move || Box::new(Chair(Arc::new(s)))) };
    let mut out = vec![];
    for (five, lone, ways) in [
        (Five::Weak(Kind::Formula), false, Hands::WAYS.to_vec()),
        (Five::Weak(Kind::Amateur), false, vec![Hands::Own]),
        (Five::Weak(Kind::Learned), false, vec![Hands::Own]),
        (strong(), false, Hands::WAYS.to_vec()),
        (strong(), true, vec![Hands::Own]),
        (people(false), false, vec![Hands::Own]),
    ] {
        let two = Arm { plays: Plays::Apart([new(OTHER), new(PLAIN)]), same_before_flop: false };
        let mut table = job(if lone { vec![arm(OTHER)] } else { vec![arm(OTHER), two] }, five, lone);
        (table.ways, table.rivers, table.whole_from) = (ways, WHOLE, 10.0);
        let row = table.row(7).unwrap();
        out.push((row.file.round() as i64, row.arms.iter().map(|s| (s.chips.round() as i64, s.ways.map(|x| (x * 1e3).round() as i64), s.decisions, s.forks)).collect::<Vec<_>>()));
    }
    let was: Vec<(i64, Vec<(i64, [i64; 3], u64, u64)>)> = vec![
        (-307, vec![(-615, [-1817763, -19910, -113280], 6, 6), (-615, [-2773919, -244783, -487570], 54, 6)]),
        (-10520, vec![(6672, [0, 942041, 0], 13, 13), (6672, [0, -2317305, 0], 63, 12)]),
        (-2761, vec![(2750, [0, -1070710, 0], 6, 6), (2750, [0, -731854, 0], 60, 7)]),
        (3692, vec![(-4979, [-4321213, 1918034, -359291], 4, 4), (-4979, [-4321213, 1909241, 168113], 56, 4)]),
        (18400, vec![(-19076, [0, 677662, 0], 13, 13)]),
        (14288, vec![(-9619, [0, -2159172, 0], 9, 9), (-9619, [0, -2364549, 0], 62, 12)]),
    ];
    assert_eq!(out, was);
}

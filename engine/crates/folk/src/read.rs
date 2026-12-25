//! Reads recorded hands and writes what the trainer learns from (`train/`).
//!
//! `train/pull.py` turns the public files into lines. A line is replayed in the engine: a player
//! who is passed over although it is their turn must be all in, which gives the stacks the site
//! didn't record. From every hand comes what each player saw and did, the hands they may have held
//! and what they had won or lost before. None of it goes into the repo.

use std::collections::HashMap;
use std::fs::File;
use std::io::{BufWriter, Write};
use std::path::Path;

use arena::View;
use nlhe::cards::NO_CARD;
use nlhe::{Action, Card, Config, Deal, EvalRanker, HandRanker, State, MAX_PLAYERS};
use rayon::prelude::*;

use crate::habits::{count, Halves};
use crate::held::{kind, start, STARTS};
use crate::past::{Past, PAST};
use crate::spot::{after, before, measure, size_kind, AFTER, BEFORE};

/// How spots and hands are turned into numbers: the folk's way, or another learner's, so that both
/// can be tried on the very same hands.
#[derive(Clone, Copy)]
pub struct Eyes {
    /// Numbers for a spot before the flop and after it.
    pub widths: [usize; 2],
    pub look: fn(&View<'_>, &mut Vec<f32>),
    /// The kind of a hand on a board, below 255.
    pub kind: fn([Card; 2], &[Card]) -> usize,
}

/// The folk's own.
pub const FOLK: Eyes = Eyes {
    widths: [BEFORE, AFTER],
    look: |view, out| {
        if view.board().is_empty() {
            let mut x = [0.0; BEFORE];
            before(view, &mut x);
            out.extend(x);
        } else {
            let mut x = [0.0; AFTER];
            after(view, &mut x);
            out.extend(x);
        }
    },
    kind,
};

/// Chips in a big blind, and a stack nobody can lose.
const BB: u32 = 100;
const DEEP: u32 = 10_000_000;

#[derive(Clone, Copy, Debug, PartialEq)]
enum Step {
    /// The next street's cards.
    Board,
    Fold(usize),
    Call(usize),
    Raise(usize, u32),
}

/// One recorded hand. Seat 0 is the small blind.
pub struct Hand {
    pub time: u32,
    pub people: Vec<u32>,
    shown: Vec<Option<[Card; 2]>>,
    board: Vec<Card>,
    steps: Vec<Step>,
}

fn cards(text: &str) -> Option<Vec<Card>> {
    let two = |c: &[u8]| nlhe::parse_card(std::str::from_utf8(c).ok()?);
    text.as_bytes().chunks(2).map(two).collect()
}

/// A line of `pull.py`: `stake|hand|seconds|people|chairs|shown|board|moves`.
pub fn parse(line: &str, ids: &HashMap<&str, u32>) -> Option<Hand> {
    let f: Vec<&str> = line.split('|').collect();
    let step = |m: &str| -> Option<Step> {
        if m == "/" {
            return Some(Step::Board);
        }
        let seat = m.get(..1)?.parse().ok()?;
        match m.get(1..2)? {
            "f" => Some(Step::Fold(seat)),
            "c" => Some(Step::Call(seat)),
            _ => Some(Step::Raise(seat, m[2..].parse().ok()?)),
        }
    };
    let shown = f.get(5)?.split(' ').map(|x| match x {
        "--" => Some(None),
        x => Some(Some(cards(x)?.try_into().ok()?)),
    });
    let hand = Hand {
        time: f[2].parse().ok()?,
        people: f[3].split(' ').map(|p| ids.get(p).copied()).collect::<Option<_>>()?,
        shown: shown.collect::<Option<_>>()?,
        board: if f[6] == "-" { vec![] } else { cards(f[6])? },
        steps: f.get(7)?.split(' ').map(step).collect::<Option<_>>()?,
    };
    let known: Vec<Card> = hand.board.iter().chain(hand.shown.iter().flatten().flatten()).copied().collect();
    let n = hand.people.len();
    let whole = hand.shown.len() == n && (3..=6).contains(&n);
    (whole && hand.board.len() <= 5 && mask(&known).count_ones() as usize == known.len()).then_some(hand)
}

fn mask(cards: &[Card]) -> u64 {
    cards.iter().fold(0, |m, &c| m | 1 << c)
}

/// The cards of a hand, those nobody saw filled in with free ones.
fn deal(hand: &Hand) -> Deal {
    let known: Vec<Card> = hand.board.iter().chain(hand.shown.iter().flatten().flatten()).copied().collect();
    let used = mask(&known);
    let mut free = (0..52u8).filter(|c| used & (1 << c) == 0);
    let mut next = || free.next().expect("enough cards");
    let mut deal = Deal { hole: [[NO_CARD; 2]; MAX_PLAYERS], board: [0; 5] };
    for (seat, shown) in hand.shown.iter().enumerate() {
        deal.hole[seat] = shown.unwrap_or_else(|| [next(), next()]);
    }
    for i in 0..5 {
        deal.board[i] = hand.board.get(i).copied().unwrap_or_else(&mut next);
    }
    deal
}

/// Why a replay stopped.
enum Stop {
    /// This seat was passed over or bet less than it may: all in for so many chips.
    AllIn(usize, u32),
    /// The line can't be followed further.
    Broken,
}

/// Plays the moves; `told` hears every decision before it is made.
fn play(hand: &Hand, stacks: &[u32], deal: Deal, told: &mut dyn FnMut(&State, Action)) -> Result<State, Stop> {
    let n = stacks.len();
    let config = Config::new(stacks, BB / 2, BB, 0, n - 1).map_err(|_| Stop::Broken)?;
    let mut state = State::new(&config, deal).map_err(|_| Stop::Broken)?;
    let passed = |s: &State| match s.current_player() {
        Some(p) if s.committed()[p] > 0 && s.committed()[p] < s.starting_stacks()[p] => Stop::AllIn(p, s.committed()[p]),
        _ => Stop::Broken,
    };
    let mut open = 0;
    for &step in &hand.steps {
        if state.is_terminal() {
            break;
        }
        let (seat, what) = match step {
            Step::Board => {
                open = if open == 0 { 3 } else { open + 1 };
                if state.board().len() < open {
                    return Err(passed(&state));
                }
                continue;
            }
            Step::Fold(s) => (s, 'f'),
            Step::Call(s) => (s, 'c'),
            Step::Raise(s, _) => (s, 'r'),
        };
        if state.current_player() != Some(seat) {
            return Err(passed(&state));
        }
        let legal = state.legal_actions();
        let action = match (what, step) {
            ('f' | 'c', _) if legal.check => Action::Check,
            ('f', _) => Action::Fold,
            ('c', _) => Action::Call,
            (_, Step::Raise(_, to)) => {
                let raise = legal.raise.ok_or(Stop::Broken)?;
                if to > raise.max_to || to <= state.max_bet() {
                    return Err(Stop::Broken);
                }
                if to < raise.min_to && (to as f64) < 0.8 * raise.min_to as f64 {
                    let before = state.committed()[seat] - state.bets()[seat];
                    return Err(Stop::AllIn(seat, before + to));
                }
                Action::RaiseTo(to.max(raise.min_to))
            }
            _ => return Err(Stop::Broken),
        };
        told(&state, action);
        state.apply(action).map_err(|_| Stop::Broken)?;
    }
    if state.is_terminal() {
        Ok(state)
    } else {
        Err(passed(&state))
    }
}

/// The stacks that make the line work: [`DEEP`] for those who never were all in.
fn stacks(hand: &Hand, deal: Deal) -> Option<Vec<u32>> {
    let mut stacks = vec![DEEP; hand.people.len()];
    for _ in 0..12 {
        match play(hand, &stacks, deal, &mut |_, _| {}) {
            Ok(_) => return Some(stacks),
            Err(Stop::AllIn(p, x)) if x < stacks[p] => stacks[p] = x,
            _ => return None,
        }
    }
    None
}

/// Ranks hands, a mucked one below all others.
struct Mucked<'a>(&'a [[Card; 2]]);

impl HandRanker for Mucked<'_> {
    fn rank7(&self, cards: &[Card; 7]) -> u32 {
        let has = |c: Card| cards.contains(&c);
        if self.0.iter().any(|h| has(h[0]) && has(h[1])) {
            return 0;
        }
        EvalRanker.rank7(cards)
    }
}

/// One decision: the spot, what was possible, what was done.
struct Decision {
    street: u8,
    spot: Vec<f32>,
    /// 1 a call is possible, 2 a raise.
    can: u8,
    did: u8,
    size_kind: u8,
    size: f32,
}

/// What a player did in one hand.
struct Did {
    seat: usize,
    decisions: Vec<Decision>,
    /// The hands they may have held: starting hand, kinds on the flop, turn and river, how many
    /// ways. Empty when it is all of them and only the start matters.
    may: Vec<([u8; 4], u16)>,
    seen: u8,
}

/// A hand replayed.
struct Replayed {
    state: State,
    net: Vec<f32>,
    /// Chips for those who were all in, in big blinds; 0 for the others.
    all_in: Vec<f32>,
    /// Put chips in before the flop by choice; raised before the flop.
    entered: Vec<bool>,
    raised: Vec<bool>,
    did: Vec<Did>,
}

pub fn combos() -> Vec<[Card; 2]> {
    (0..52u8).flat_map(|a| (0..a).map(move |b| [a, b])).collect()
}

/// Replays a hand; `wanted[seat]` asks for that seat's decisions too.
fn replay(hand: &Hand, wanted: &[bool], all: &[[Card; 2]], eyes: &Eyes) -> Option<Replayed> {
    let deal = deal(hand);
    let stacks = stacks(hand, deal)?;
    let n = stacks.len();
    let mut decisions: Vec<Vec<Decision>> = (0..n).map(|_| Vec::new()).collect();
    let (mut entered, mut raised) = (vec![false; n], vec![false; n]);
    let state = play(hand, &stacks, deal, &mut |state, action| {
        let seat = state.current_player().expect("somebody acts");
        let street = state.street().index();
        let raise = matches!(action, Action::RaiseTo(_));
        if street == 0 {
            entered[seat] |= raise || action == Action::Call;
            raised[seat] |= raise;
        }
        if !wanted[seat] {
            return;
        }
        let view = View::new(state, seat, 0);
        let mut spot = Vec::new();
        (eyes.look)(&view, &mut spot);
        let legal = view.legal();
        let (did, size) = match action {
            Action::Fold | Action::Check => (0, 0.0),
            Action::Call => (1, 0.0),
            Action::RaiseTo(to) => (2, measure(&view, to as f64) as f32),
        };
        decisions[seat].push(Decision {
            street: street as u8,
            spot,
            can: legal.call.is_some() as u8 + 2 * legal.raise.is_some() as u8,
            did,
            size_kind: size_kind(&view) as u8,
            size,
        });
    })
    .ok()?;
    let showdown = state.active_mask().count_ones() >= 2;
    let live = |s: usize| state.active_mask() & 1 << s != 0;
    let mucks: Vec<[Card; 2]> = (0..n).filter(|&s| live(s) && hand.shown[s].is_none()).map(|s| deal.hole[s]).collect();
    let open = (0..n).any(|s| live(s) && hand.shown[s].is_some());
    let paid = state.payouts(&Mucked(if showdown && open { &mucks } else { &[] }))?;
    let best = (0..n)
        .filter(|&s| showdown && live(s) && hand.board.len() == 5)
        .filter_map(|s| hand.shown[s])
        .map(|h| seven(h, &hand.board))
        .max();
    // The kinds of every hand on each street somebody asks for.
    let mut kinds: [Option<Vec<u8>>; 3] = [None, None, None];
    let mut did = Vec::new();
    for (seat, d) in decisions.into_iter().enumerate() {
        if d.is_empty() {
            continue;
        }
        let last = d.iter().map(|x| x.street).max().unwrap_or(0) as usize;
        let mucked = hand.shown[seat].is_none() && showdown && live(seat) && best.is_some();
        let mut may = Vec::new();
        if last > 0 || mucked || hand.shown[seat].is_some() {
            let on: [bool; 3] = std::array::from_fn(|k| d.iter().any(|x| x.street as usize == k + 1));
            for k in 0..3 {
                if on[k] && kinds[k].is_none() {
                    let board = &hand.board[..3 + k];
                    let dead = mask(board);
                    kinds[k] = Some(all.iter().map(|&h| if dead & mask(&h) != 0 { 255 } else { (eyes.kind)(h, board) as u8 }).collect());
                }
            }
            let others: Vec<Card> = hand.shown.iter().enumerate().filter(|x| x.0 != seat).filter_map(|x| *x.1).flatten().collect();
            let dead = mask(&others) | mask(&hand.board);
            let tuple = |i: usize| -> [u8; 4] {
                std::array::from_fn(|k| match k {
                    0 => start(all[i]) as u8,
                    k if on[k - 1] => kinds[k - 1].as_ref().expect("just made")[i],
                    _ => 0,
                })
            };
            if let Some(h) = hand.shown[seat] {
                let i = all.iter().position(|&c| mask(&c) == mask(&h)).expect("a hand");
                may.push((tuple(i), 1));
            } else {
                let mut list: Vec<[u8; 4]> = (0..all.len())
                    .filter(|&i| dead & mask(&all[i]) == 0)
                    .filter(|&i| !mucked || best.is_none_or(|b| seven(all[i], &hand.board) < b))
                    .map(tuple)
                    .collect();
                list.sort_unstable();
                for t in list {
                    match may.last_mut() {
                        Some((u, c)) if *u == t => *c += 1,
                        _ => may.push((t, 1)),
                    }
                }
                if may.is_empty() {
                    continue;
                }
            }
        }
        let seen = hand.shown[seat].is_some() as u8 + 2 * (showdown && live(seat)) as u8 + 4 * mucked as u8;
        did.push(Did { seat, decisions: d, may, seen });
    }
    Some(Replayed {
        state,
        net: paid[..n].iter().map(|&x| x as f32 / BB as f32).collect(),
        all_in: stacks.iter().map(|&x| if x < DEEP { x as f32 / BB as f32 } else { 0.0 }).collect(),
        entered,
        raised,
        did,
    })
}

fn seven(hole: [Card; 2], board: &[Card]) -> u32 {
    EvalRanker.rank7(&[hole[0], hole[1], board[0], board[1], board[2], board[3], board[4]])
}

/// How the people with a weight play (hands with six players), each person's hands dealt into
/// two halves in turn.
pub fn watch(texts: &[String], ids: &HashMap<&str, u32>, weights: &[f64]) -> Vec<(f64, Halves)> {
    let mut hands: Vec<Hand> = texts.par_iter().flat_map_iter(|t| t.lines().filter_map(|l| parse(l, ids))).filter(|h| h.people.len() == 6).collect();
    hands.sort_by(|a, b| (a.time, &a.people).cmp(&(b.time, &b.people)));
    let all = combos();
    let ends: Vec<Option<(State, Vec<f32>)>> = hands.par_iter().map(|h| finished(h, &all)).collect();
    let mut out = vec![(0.0, Halves::default(), 0usize); weights.len()];
    for (h, end) in hands.iter().zip(&ends) {
        let Some((state, net)) = end else { continue };
        for (seat, &p) in h.people.iter().enumerate().filter(|x| weights[*x.1 as usize] > 0.0) {
            let o = &mut out[p as usize];
            count(state, seat, net[seat] > 0.0, &mut o.1[o.2 % 2]);
            o.0 = weights[p as usize];
            o.2 += 1;
        }
    }
    out.into_iter().filter(|o| o.0 > 0.0).map(|o| (o.0, o.1)).collect()
}

/// The hand at its end and what everybody won.
fn finished(hand: &Hand, all: &[[Card; 2]]) -> Option<(State, Vec<f32>)> {
    let r = replay(hand, &[false; 6][..hand.people.len()], all, &FOLK)?;
    Some((r.state, r.net))
}

/// A table a person sits at.
struct Table {
    time: u32,
    /// Who sat there in the last hand. (The site numbers the chairs anew in every hand.)
    around: Vec<u32>,
    past: Past,
}

/// A growing file of numbers.
struct Out(BufWriter<File>);

impl Out {
    fn new(folder: &Path, name: &str) -> std::io::Result<Out> {
        Ok(Out(BufWriter::new(File::create(folder.join(name))?)))
    }
    fn f32(&mut self, v: &[f32]) -> std::io::Result<()> {
        v.iter().try_for_each(|x| self.0.write_all(&x.to_le_bytes()))
    }
    fn u32(&mut self, v: &[u32]) -> std::io::Result<()> {
        v.iter().try_for_each(|x| self.0.write_all(&x.to_le_bytes()))
    }
    fn u8(&mut self, v: &[u8]) -> std::io::Result<()> {
        self.0.write_all(v)
    }
}

/// Reads the lines of `text` and writes the trainer's files into `folder`.
///
/// `ids` numbers every person; `wanted[id]` people are learned from (or foretold), with at most
/// `most` hands each, taken in runs of 20.
pub fn write(texts: &[String], ids: &HashMap<&str, u32>, wanted: &[bool], most: usize, eyes: &Eyes, folder: &Path) -> std::io::Result<()> {
    let all = combos();
    let mut hands: Vec<Hand> = texts.par_iter().flat_map_iter(|t| t.lines().filter_map(|l| parse(l, ids))).collect();
    hands.sort_by(|a, b| (a.time, &a.people).cmp(&(b.time, &b.people)));
    eprintln!("{} hands", hands.len());
    // Which of a wanted person's hands with six players are kept: runs of 20, spread evenly.
    let mut count = vec![0usize; wanted.len()];
    let six = |h: &Hand| h.people.len() == 6;
    for h in hands.iter().filter(|h| six(h)) {
        h.people.iter().for_each(|&p| count[p as usize] += 1);
    }
    let mut at = vec![0usize; wanted.len()];
    let keep: Vec<[bool; 6]> = hands
        .iter()
        .map(|h| {
            let mut out = [false; 6];
            if six(h) {
                for (o, &p) in out.iter_mut().zip(&h.people) {
                    let (p, runs) = (p as usize, |x: usize| x.div_ceil(20));
                    let (run, total, may) = (at[p] / 20, runs(count[p]), runs(most));
                    at[p] += 1;
                    *o = wanted[p] && (total <= may || run * may / total != (run + 1) * may / total);
                }
            }
            out
        })
        .collect();
    let mut sat: HashMap<u32, Vec<Table>> = HashMap::new();
    let mut light = [Out::new(folder, "all.f32")?, Out::new(folder, "all.u32")?];
    let mut rows = [Out::new(folder, "rows.f32")?, Out::new(folder, "rows.u32")?];
    let mut spots = [Out::new(folder, "before.f32")?, Out::new(folder, "after.f32")?];
    let mut acts = [Out::new(folder, "before.u8")?, Out::new(folder, "after.u8")?];
    let mut sizes = [Out::new(folder, "before.size")?, Out::new(folder, "after.size")?];
    let mut may = [Out::new(folder, "may.u8")?, Out::new(folder, "may.u32")?];
    let (mut made, mut held, mut broken, mut row) = ([0u32; 2], 0u32, 0, 0u32);
    for (part, keeps) in hands.chunks(20_000).zip(keep.chunks(20_000)) {
        let done: Vec<Option<Replayed>> = part.par_iter().zip(keeps).map(|(h, k)| replay(h, &k[..h.people.len()], &all, eyes)).collect();
        for ((h, r), keep) in part.iter().zip(done).zip(keeps) {
            let Some(r) = r else {
                broken += 1;
                continue;
            };
            let mut before = vec![[0.0f32; PAST]; h.people.len()];
            for (seat, &p) in h.people.iter().enumerate().filter(|x| wanted[*x.1 as usize]) {
                let tables = sat.entry(p).or_default();
                tables.retain(|t| h.time - t.time <= 400);
                // The same table: they and two others at least were there a moment ago.
                let same = |t: &Table| t.around.iter().filter(|a| h.people.contains(a)).count();
                let at = (0..tables.len()).max_by_key(|&i| (same(&tables[i]), tables[i].time));
                let at = at.filter(|&i| same(&tables[i]) >= 3).unwrap_or_else(|| {
                    tables.push(Table { time: h.time, around: vec![], past: Past::default() });
                    tables.len() - 1
                });
                let t = &mut tables[at];
                before[seat] = t.past.numbers();
                t.time = h.time;
                t.around = h.people.clone();
                t.past.add(r.net[seat], r.entered[seat]);
                light[1].u32(&[p, h.time, h.people.len() as u32, r.entered[seat] as u32 + 2 * r.raised[seat] as u32, seat as u32])?;
                light[0].f32(&[r.net[seat], r.all_in[seat]])?;
                light[0].f32(&before[seat])?;
            }
            for d in &r.did {
                debug_assert!(keep[d.seat]);
                let ends: [u32; 2] = std::array::from_fn(|k| made[k] + d.decisions.iter().filter(|x| (x.street > 0) as usize == k).count() as u32);
                rows[1].u32(&[h.people[d.seat], h.time, d.seat as u32, d.seen as u32, made[0], ends[0], made[1], ends[1], held, held + d.may.len() as u32])?;
                rows[0].f32(&[r.net[d.seat], r.all_in[d.seat]])?;
                rows[0].f32(&before[d.seat])?;
                for x in &d.decisions {
                    let k = (x.street > 0) as usize;
                    spots[k].f32(&x.spot)?;
                    acts[k].u8(&[x.street, x.can, x.did, x.size_kind])?;
                    sizes[k].f32(&[x.size])?;
                }
                made = ends;
                for (t, c) in &d.may {
                    may[0].u8(t)?;
                    may[1].u32(&[*c as u32])?;
                }
                held += d.may.len() as u32;
                row += 1;
            }
        }
    }
    eprintln!("{broken} hands couldn't be followed; {row} rows, {made:?} decisions, {held} hands they may have held");
    let shape = serde_json::json!({"rows": row, "before": made[0], "after": made[1], "may": held, "BEFORE": eyes.widths[0], "AFTER": eyes.widths[1], "PAST": PAST, "STARTS": STARTS});
    std::fs::write(folder.join("shape.json"), shape.to_string())
}

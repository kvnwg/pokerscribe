//! Fits the learned players ([`crate::people`]) to recorded hands.
//!
//! `tools/exam_hands.py` turns the public files into lines; [`read`] replays each line in the
//! engine and keeps, for every player, the situations they were in and what they did. [`fit`]
//! sorts the players into types by expectation-maximisation: a hand nobody showed is averaged
//! over every hand it could be, a shown one counts as itself, a player belongs to each type as
//! far as that type explains all their hands, and the types are then counted again.

use std::collections::HashMap;

use arena::View;
use nlhe::{Action, Card, Config, Deal, Move, State, Street};
use nlhe::cards::NO_CARD;
use rayon::prelude::*;

use crate::people::{People, Type, SIZES, SIZE_KINDS};
use crate::spot::{cell, kind_of_hand, row, start, PRE, ROWS, STARTS};

const BB: u32 = 100;
const SEATS: usize = 6;
const COMBOS: usize = 1326;

/// What a player did in one hand.
pub struct Row {
    /// Where the hand's board is in [`Hands::kinds`].
    hand: u32,
    player: u32,
    /// The hand they showed, as a combo's number.
    shown: Option<u16>,
    /// The cards of the board they saw.
    dead: u64,
    /// Situation, action (0 fold or check, 1 call, 2 bet or raise), street.
    did: Vec<(u16, u8, u8)>,
}

/// The kind of every combo on the flop, turn and river, where somebody acted there.
type Kinds = [Option<Box<[u8]>>; 3];

/// The recorded hands of a set of files.
#[derive(Default)]
pub struct Hands {
    pub rows: Vec<Row>,
    kinds: Vec<Kinds>,
    pub sizes: Vec<Vec<f32>>,
    /// Every kept hand's moves, for the shares.
    pub moves: Vec<Vec<Move>>,
}

fn combos() -> Vec<[Card; 2]> {
    (0..52u8).flat_map(|a| (0..a).map(move |b| [a, b])).collect()
}

fn mask(cards: &[Card]) -> u64 {
    cards.iter().fold(0, |m, &c| m | 1 << c)
}

/// One line: `file|six player numbers|six stacks in bb|six shown hands or --|board or -|moves`,
/// a move `seat:f`, `seat:c` or `seat:r:TO` with TO in hundredths of a big blind; seat 0 is the
/// small blind.
struct Line {
    players: Vec<u32>,
    stacks: Vec<f64>,
    shown: Vec<Option<[Card; 2]>>,
    board: Vec<Card>,
    moves: Vec<(usize, char, u32)>,
}

fn parse(line: &str) -> Option<Line> {
    let f: Vec<&str> = line.split('|').collect();
    let cards = |s: &str| -> Option<Vec<Card>> {
        let b = s.as_bytes();
        b.chunks(2).map(|c| nlhe::parse_card(std::str::from_utf8(c).ok()?)).collect()
    };
    let shown = f.get(3)?.split(' ').map(|x| match x {
        "--" => Some(None),
        x => Some(Some(cards(x)?.try_into().ok()?)),
    });
    let moves = f.get(5)?.split(' ').map(|m| {
        let w: Vec<&str> = m.split(':').collect();
        let to = w.get(2).map_or(Some(0), |x| x.parse().ok())?;
        Some((w[0].parse().ok()?, w.get(1)?.chars().next()?, to))
    });
    let out = Line {
        players: f[1].split(' ').map(|x| x.parse().ok()).collect::<Option<_>>()?,
        stacks: f[2].split(' ').map(|x| x.parse().ok()).collect::<Option<_>>()?,
        shown: shown.collect::<Option<_>>()?,
        board: if f[4] == "-" { vec![] } else { cards(f[4])? },
        moves: moves.collect::<Option<_>>()?,
    };
    let six = out.players.len() == SEATS && out.stacks.len() == SEATS && out.shown.len() == SEATS;
    let known: Vec<Card> = out.board.iter().copied().chain(out.shown.iter().flatten().flatten().copied()).collect();
    (six && out.board.len() <= 5 && mask(&known).count_ones() as usize == known.len()).then_some(out)
}

/// Reads lines and replays them at 100 big blinds. A player counts if they had `stacks` big
/// blinds; a hand is followed up to the first move the engine wouldn't allow or an all-in.
pub fn read(text: &str, stacks: (f64, f64)) -> Hands {
    let config = Config::new(&[100 * BB; SEATS], BB / 2, BB, 0, SEATS - 1).expect("a six-player table");
    let all = combos();
    let one = |line: &str| -> Option<(Vec<Row>, Kinds, Vec<(usize, f32)>, Vec<Move>)> {
        let hand = parse(line)?;
        let known = hand.board.iter().chain(hand.shown.iter().flatten().flatten());
        let used = mask(&known.copied().collect::<Vec<_>>());
        let mut free = (0..52u8).filter(|c| used & (1 << c) == 0);
        let mut next = || free.next().expect("enough cards");
        let mut deal = Deal { hole: [[NO_CARD; 2]; nlhe::MAX_PLAYERS], board: [0; 5] };
        for seat in 0..SEATS {
            deal.hole[seat] = hand.shown[seat].unwrap_or_else(|| [next(), next()]);
        }
        for i in 0..5 {
            deal.board[i] = hand.board.get(i).copied().unwrap_or_else(&mut next);
        }
        let mut state = State::new(&config, deal).ok()?;
        let mut did = vec![Vec::new(); SEATS];
        let (mut sizes, mut streets) = (Vec::new(), 0);
        for &(seat, what, to) in &hand.moves {
            if state.current_player() != Some(seat) || state.board().len() > hand.board.len() {
                break;
            }
            let legal = state.legal_actions();
            let street = state.street().index();
            let (action, code) = match what {
                'f' | 'c' if legal.check => (Action::Check, 0),
                'f' => (Action::Fold, 0),
                'c' => (Action::Call, 1),
                _ => {
                    let Some(raise) = legal.raise else { break };
                    if to >= 100 * BB || (to as f64) < 0.8 * raise.min_to as f64 {
                        break;
                    }
                    let to = to.clamp(raise.min_to, raise.max_to);
                    let (bet, bb, x) = (state.max_bet() as f64, BB as f64, to as f64);
                    sizes.push(if street == 0 && bet <= bb {
                        let limps = state.history().iter().filter(|m| m.action == Action::Call).count();
                        (0, (x / bb - limps as f64).max(2.0) as f32)
                    } else if street == 0 {
                        (1, (x / bet) as f32)
                    } else if bet == 0.0 {
                        (1 + street, (x / state.pot() as f64) as f32)
                    } else {
                        (5, (x / bet) as f32)
                    });
                    (Action::RaiseTo(to), 2)
                }
            };
            did[seat].push((cell(&View::new(&state, seat, 0)) as u16, code, street as u8));
            streets = streets.max(street);
            state.apply(action).ok()?;
        }
        let kinds = std::array::from_fn(|k| {
            let board = hand.board.get(..3 + k).filter(|_| k < streets)?;
            let dead = mask(board);
            Some(all.iter().map(|&h| if dead & mask(&h) != 0 { 0 } else { kind_of_hand(h, board) as u8 }).collect())
        });
        let rows = did.into_iter().enumerate().filter(|(s, d)| !d.is_empty() && (stacks.0..=stacks.1).contains(&hand.stacks[*s]));
        let rows = rows.map(|(seat, did)| {
            let last = did.iter().map(|d| d.2).max().expect("not empty") as usize;
            Row {
                hand: 0,
                player: hand.players[seat],
                shown: hand.shown[seat].map(|h| {
                    let (a, b) = (h[0].max(h[1]) as u16, h[0].min(h[1]) as u16);
                    a * (a - 1) / 2 + b
                }),
                dead: mask(&hand.board[..if last == 0 { 0 } else { 2 + last }]),
                did,
            }
        });
        Some((rows.collect(), kinds, sizes, state.history().to_vec()))
    };
    let lines: Vec<&str> = text.lines().collect();
    let read: Vec<_> = lines.par_iter().filter_map(|l| one(l)).collect();
    let mut out = Hands { sizes: vec![Vec::new(); SIZE_KINDS], ..Hands::default() };
    for (rows, kinds, sizes, moves) in read {
        let hand = out.kinds.len() as u32;
        out.rows.extend(rows.into_iter().map(|r| Row { hand, ..r }));
        out.kinds.push(kinds);
        sizes.into_iter().for_each(|(k, x)| out.sizes[k].push(x));
        out.moves.push(moves);
    }
    out
}

/// A type while it is being fitted: the chances of the three actions in every row.
type Table = Vec<[f32; 3]>;

fn table_of(t: &Type) -> Table {
    let chance = |c: &[u8; 2]| {
        let (call, raise) = (c[0] as f32 / 255.0, c[1] as f32 / 255.0);
        [(1.0 - call - raise).max(0.0), call, raise]
    };
    t.chances.iter().map(chance).collect()
}

struct Fitter<'a> {
    hands: &'a Hands,
    combos: Vec<[Card; 2]>,
    starts: Vec<usize>,
    /// How many combos each starting hand has.
    sizes: Vec<f64>,
}

impl Fitter<'_> {
    fn new(hands: &Hands) -> Fitter<'_> {
        let combos = combos();
        let starts: Vec<usize> = combos.iter().map(|&h| start(h)).collect();
        let mut sizes = vec![0.0; STARTS];
        starts.iter().for_each(|&s| sizes[s] += 1.0);
        Fitter { hands, combos, starts, sizes }
    }

    /// Whether a row is a hidden hand that ended before the flop. Only the starting hand
    /// matters there, so its weights are one a starting hand, not one a combo.
    fn early(r: &Row) -> bool {
        r.shown.is_none() && r.did.iter().all(|d| d.2 == 0)
    }

    /// The chance of a row's moves under a type, averaged over the hands the player can have
    /// had; `weights` gets every hand's part.
    fn chance(&self, table: &Table, r: &Row, weights: &mut [f64]) -> f64 {
        let kinds = &self.hands.kinds[r.hand as usize];
        let one = |i: usize| -> f64 {
            r.did.iter().fold(1.0, |p, &(c, a, street)| {
                let kind = match street {
                    0 => self.starts[i],
                    s => kinds[s as usize - 1].as_ref().expect("a street somebody acted on")[i] as usize,
                };
                p * table[row(c as usize, kind)][a as usize].max(1e-4) as f64
            })
        };
        weights.fill(0.0);
        if Self::early(r) {
            for (s, (w, n)) in weights.iter_mut().zip(&self.sizes).enumerate() {
                let p = |&(c, a, _): &(u16, u8, u8)| table[row(c as usize, s)][a as usize].max(1e-4) as f64;
                *w = n * r.did.iter().map(p).product::<f64>();
            }
            return weights[..STARTS].iter().sum::<f64>() / COMBOS as f64;
        }
        if let Some(i) = r.shown {
            weights[i as usize] = one(i as usize);
            return weights[i as usize];
        }
        let mut count = 0.0;
        for (i, w) in weights.iter_mut().enumerate() {
            if r.dead & mask(&self.combos[i]) == 0 {
                *w = one(i);
                count += 1.0;
            }
        }
        weights.iter().sum::<f64>() / count
    }
}

fn by_player(hands: &Hands) -> Vec<Vec<usize>> {
    let mut at = HashMap::new();
    let mut out: Vec<Vec<usize>> = Vec::new();
    for (i, r) in hands.rows.iter().enumerate() {
        let k = *at.entry(r.player).or_insert_with(|| {
            out.push(Vec::new());
            out.len() - 1
        });
        out[k].push(i);
    }
    out
}

/// The first guess: every situation's own shares, the better hands raising, the next calling.
fn first_guess(f: &Fitter<'_>) -> Table {
    let mut shares = vec![[0.5f64; 3]; crate::spot::PRE + crate::spot::POST];
    for (c, a, _) in f.hands.rows.iter().flat_map(|r| &r.did) {
        shares[*c as usize][*a as usize] += 1.0;
    }
    let mut out = vec![[0.0; 3]; ROWS];
    for (c, n) in shares.iter().enumerate() {
        let total: f64 = n.iter().sum();
        let (call, raise) = (n[1] / total, n[2] / total);
        // How good each kind is, best 1: before the flop by the amateurs' eye, after it as listed.
        let good: Vec<f64> = if c < PRE {
            let mut v = vec![0.0; STARTS];
            f.combos.iter().for_each(|&h| v[start(h)] = 1.0 - crate::amateur::rank(h));
            v
        } else {
            (0..crate::spot::KINDS).map(|k| (k as f64 + 0.5) / crate::spot::KINDS as f64).collect()
        };
        for (k, g) in good.iter().enumerate() {
            let soft = |cut: f64| 1.0 / (1.0 + (-(g - (1.0 - cut)) / 0.12).exp());
            let r = 0.7 * soft(raise) * (raise > 0.0) as u8 as f64 + 0.3 * raise;
            let on = (0.7 * soft(raise + call) + 0.3 * (raise + call)).max(r);
            let on = if n[1] < 1.0 { r } else { on };
            out[row(c, k)] = [(1.0 - on) as f32, (on - r) as f32, r as f32];
        }
    }
    out
}

/// Fits `count` types in `rounds` rounds and reports each round to `told`.
pub fn fit(hands: &Hands, count: usize, rounds: usize, told: &dyn Fn(usize, f64)) -> People {
    let f = Fitter::new(hands);
    let players = by_player(hands);
    let guess = first_guess(&f);
    let mut tables = vec![guess.clone(); count];
    let mut shares = vec![1.0 / count as f64; count];
    // Players start in the type of their looseness, and inside it of their aggression.
    let habits = |rows: &Vec<usize>| -> (f64, f64) {
        let did = || rows.iter().map(|&i| &hands.rows[i].did);
        let played = did().filter(|d| d.iter().any(|x| x.2 == 0 && x.1 > 0)).count() as f64;
        let of = |a: u8| did().flatten().filter(|x| x.1 == a).count() as f64;
        ((played + 0.5) / (rows.len() as f64 + 2.0), (of(2) + 1.0) / (of(1) + of(2) + 2.0))
    };
    let mut order: Vec<(usize, (f64, f64))> = players.iter().map(habits).enumerate().filter(|(p, _)| players[*p].len() >= 15).collect();
    order.sort_by(|a, b| a.1 .0.total_cmp(&b.1 .0));
    let mut first: Vec<Option<usize>> = vec![None; players.len()];
    let groups = count.div_ceil(2);
    let size = order.len().div_ceil(groups).max(1);
    for (g, part) in order.chunks_mut(size).enumerate() {
        part.sort_by(|a, b| a.1 .1.total_cmp(&b.1 .1));
        let half = part.len().div_ceil(2);
        part.iter().enumerate().for_each(|(i, x)| first[x.0] = Some((2 * g + i / half).min(count - 1)));
    }
    let mut seats = shares.clone();
    for round in 0..rounds {
        let empty = || (vec![vec![[0f64; 3]; ROWS]; count], vec![0.0; count], 0.0, vec![0.0; count]);
        let one = |mut sum: (Vec<Vec<[f64; 3]>>, Vec<f64>, f64, Vec<f64>), (p, rows): (usize, &Vec<usize>)| {
            let mut w = vec![vec![0.0; COMBOS]; count];
            // How far the player is each type.
            let belongs: Vec<f64> = if round == 0 && count > 1 {
                let rest = 0.1 / (count - 1) as f64;
                (0..count).map(|z| first[p].map_or(1.0 / count as f64, |q| if q == z { 0.9 } else { rest })).collect()
            } else {
                let logs: Vec<f64> = (0..count)
                    .map(|z| shares[z].max(1e-9).ln() + rows.iter().map(|&i| f.chance(&tables[z], &hands.rows[i], &mut w[z]).max(1e-30).ln()).sum::<f64>())
                    .collect();
                let top = logs.iter().copied().fold(f64::MIN, f64::max);
                let all: f64 = logs.iter().map(|x| (x - top).exp()).sum();
                sum.2 += top + all.ln();
                logs.iter().map(|x| (x - top).exp() / all).collect()
            };
            for z in 0..count {
                sum.1[z] += belongs[z];
                sum.3[z] += belongs[z] * rows.len() as f64;
                if belongs[z] < 0.005 {
                    continue;
                }
                for &i in rows {
                    let r = &hands.rows[i];
                    f.chance(&tables[z], r, &mut w[z]);
                    let scale = belongs[z] / w[z].iter().sum::<f64>();
                    if Fitter::early(r) {
                        for &(c, a, _) in &r.did {
                            let part = &mut sum.0[z][row(c as usize, 0)..row(c as usize, 0) + STARTS];
                            part.iter_mut().zip(&w[z]).for_each(|(x, w)| x[a as usize] += scale * w);
                        }
                        continue;
                    }
                    for &(c, a, street) in &r.did {
                        let kinds = (street > 0).then(|| hands.kinds[r.hand as usize][street as usize - 1].as_ref().expect("a street somebody acted on"));
                        for (h, x) in w[z].iter().enumerate().filter(|x| *x.1 > 0.0) {
                            let kind = kinds.map_or(f.starts[h], |k| k[h] as usize);
                            sum.0[z][row(c as usize, kind)][a as usize] += scale * x;
                        }
                    }
                }
            }
            sum
        };
        // Fixed blocks of players, added up in order: the same file on any number of threads.
        let blocks: Vec<_> = players
            .iter()
            .enumerate()
            .collect::<Vec<_>>()
            .par_chunks(players.len().div_ceil(16))
            .map(|part| part.iter().copied().fold(empty(), one))
            .collect();
        let mut sum = empty();
        for b in blocks {
            for z in 0..count {
                sum.0[z].iter_mut().flatten().zip(b.0[z].iter().flatten()).for_each(|(x, y)| *x += y);
                sum.1[z] += b.1[z];
                sum.3[z] += b.3[z];
            }
            sum.2 += b.2;
        }
        // Everyone together leans on the first guess, each type on everyone.
        for i in 0..ROWS {
            let lean = |n: [f64; 3], on: [f32; 3], by: f64| -> [f32; 3] {
                let total: f64 = n.iter().sum::<f64>() + by;
                std::array::from_fn(|a| ((n[a] + by * on[a] as f64) / total) as f32)
            };
            let all = std::array::from_fn(|a| sum.0.iter().map(|t| t[i][a]).sum());
            let everyone = lean(all, guess[i], 6.0);
            (0..count).for_each(|z| tables[z][i] = lean(sum.0[z][i], everyone, 12.0));
        }
        let people: f64 = sum.1.iter().sum();
        (0..count).for_each(|z| shares[z] = sum.1[z] / people);
        seats = sum.3.iter().map(|x| x / hands.rows.len() as f64).collect();
        told(round, -sum.2 / hands.rows.len() as f64 / std::f64::consts::LN_2);
    }
    let byte = |x: f32| (x * 255.0).round() as u8;
    let types = tables.iter().zip(&seats).map(|(t, &w)| Type {
        weight: w as f32,
        chances: t.iter().map(|x| [byte(x[1]), byte(x[2]).min(255 - byte(x[1]))]).collect(),
    });
    let sizes = hands.sizes.iter().map(|v| {
        let mut v = v.clone();
        v.sort_by(f32::total_cmp);
        (0..SIZES).map(|i| v.get((2 * i + 1) * v.len() / (2 * SIZES)).copied().unwrap_or(3.0)).collect()
    });
    People { types: types.collect(), sizes: sizes.collect() }
}

/// How well the types foretell the players of `hands`: bits a player's hand, lower is better.
/// Each player is one type, not known which.
pub fn score(hands: &Hands, people: &People) -> f64 {
    let f = Fitter::new(hands);
    let tables: Vec<Table> = people.types.iter().map(table_of).collect();
    let one = |rows: &Vec<usize>| -> f64 {
        let mut w = vec![0.0; COMBOS];
        let logs: Vec<f64> = tables
            .iter()
            .zip(&people.types)
            .map(|(t, ty)| (ty.weight as f64).max(1e-9).ln() + rows.iter().map(|&i| f.chance(t, &hands.rows[i], &mut w).max(1e-30).ln()).sum::<f64>())
            .collect();
        let top = logs.iter().copied().fold(f64::MIN, f64::max);
        top + logs.iter().map(|x| (x - top).exp()).sum::<f64>().ln()
    };
    let total: Vec<f64> = by_player(hands).par_iter().map(one).collect();
    -total.iter().sum::<f64>() / hands.rows.len() as f64 / std::f64::consts::LN_2
}

/// Players with at least `least` hands: how often each played, raised, and raised a raise, as
/// shares of their hands (sorted by the first).
pub fn habits(hands: &Hands, least: usize) -> Vec<[f64; 3]> {
    let raised = |r: &Row, from: u16| r.did.iter().any(|d| d.2 == 0 && d.1 == 2 && d.0 >= from);
    let one = |rows: &Vec<usize>| {
        let rows = || rows.iter().map(|&i| &hands.rows[i]);
        let n = rows().count() as f64;
        let played = rows().filter(|r| r.did.iter().any(|d| d.2 == 0 && d.1 > 0)).count() as f64;
        [played / n, rows().filter(|r| raised(r, 0)).count() as f64 / n, rows().filter(|r| raised(r, 18)).count() as f64 / n]
    };
    let mut out: Vec<_> = by_player(hands).iter().filter(|v| v.len() >= least).map(one).collect();
    out.sort_by(|a, b| a[0].total_cmp(&b[0]));
    out
}

/// Whether anybody bet on a street of the recorded hands (a check of the reading).
pub fn streets(hands: &Hands) -> [usize; 4] {
    let mut out = [0; 4];
    for m in &hands.moves {
        let last = m.iter().map(|m| m.street).max().unwrap_or(Street::Preflop);
        out[last.index()] += 1;
    }
    out
}

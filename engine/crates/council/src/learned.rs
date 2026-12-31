//! Types of player learned from recorded hands: for each kind of spot and each kind of hand, how
//! often such a player folded, checked, called and raised. Averages of many people, no single one
//! (`data/README.md`).

use nlhe::{Action, Card, State, Street};

use crate::cards::{kind, Starts, KINDS, STARTS};
use crate::dice::Dice;
use crate::doubles::Sizes;
use crate::invented::LEAST;
use crate::spot::{Did, Facts, Seen};

/// Kinds of spot before the flop and after it.
pub const BEFORE: usize = 62;
pub const AFTER: usize = 57;

/// One type of player: its chances of each action by spot and hand.
#[derive(Clone, Debug)]
pub struct Type {
    chances: Vec<[f32; 4]>,
}

/// The types of one file.
#[derive(Clone, Debug)]
pub struct Types {
    pub types: Vec<Type>,
    pub sizes: Sizes,
}

/// Reads little-endian numbers one after the other.
pub(crate) struct Reader<'a>(pub &'a [u8]);

impl Reader<'_> {
    fn take<const K: usize>(&mut self) -> Result<[u8; K], String> {
        let (head, tail) = self.0.split_first_chunk().ok_or("the file is cut short")?;
        self.0 = tail;
        Ok(*head)
    }
    pub fn count(&mut self) -> Result<usize, String> {
        self.take().map(|b| u32::from_le_bytes(b) as usize)
    }
    pub fn float(&mut self) -> Result<f32, String> {
        self.take().map(f32::from_le_bytes)
    }
    fn share(&mut self) -> Result<f32, String> {
        self.take().map(|b| u16::from_le_bytes(b) as f32 / 65535.0)
    }
    pub fn floats(&mut self, n: usize) -> Result<Vec<f32>, String> {
        (0..n).map(|_| self.float()).collect()
    }
    pub fn end(&self) -> Result<(), String> {
        match self.0.len() {
            0 => Ok(()),
            n => Err(format!("{n} bytes too many")),
        }
    }
}

impl Types {
    /// Types from rows of chances, as [`Type::row`] gives them: `row(type, cell, column)`. For programs that learn types of their own.
    pub fn of(count: usize, row: impl Fn(usize, usize, u8) -> [f32; 4], sizes: Sizes) -> Types {
        let of = |t: usize| {
            let cells = (0..BEFORE + AFTER).flat_map(|cell| (0..if cell < BEFORE { STARTS } else { KINDS }).map(move |column| (cell, column as u8)));
            Type { chances: cells.map(|(cell, column)| row(t, cell, column)).collect() }
        };
        Types { types: (0..count).map(of).collect(), sizes }
    }

    pub fn from_bytes(bytes: &[u8]) -> Result<Types, String> {
        let mut r = Reader(bytes);
        let types = (0..r.count()?)
            .map(|_| {
                r.float()?; // its share of the people, which the council doesn't use
                let rows = BEFORE * STARTS + AFTER * KINDS;
                let row = |_| Ok([r.share()?, r.share()?, r.share()?, r.share()?]);
                (0..rows).map(row).collect::<Result<_, String>>().map(|chances| Type { chances })
            })
            .collect::<Result<_, String>>()?;
        let sizes = Sizes::read(&mut r)?;
        r.end()?;
        Ok(Types { types, sizes })
    }
}

/// The kind of spot the player to act is in.
pub fn cell(s: &State) -> usize {
    let p = s.current_player().expect("somebody is to act");
    let n = s.num_players();
    let owed = (s.max_bet() - s.bets()[p]).min(s.stacks()[p]) as f64;
    let price = owed / (s.pot() as f64 + owed).max(1.0);
    // Which part of `bounds` the price falls in.
    let priced = |bounds: &[f64]| bounds.iter().filter(|b| price >= **b).count();
    if s.street() == Street::Preflop {
        let (mut raises, mut limps, mut callers, mut in_it, mut raised) = (0, 0, 0, false, false);
        for m in s.history() {
            let mine = m.seat as usize == p;
            match m.action {
                Action::RaiseTo(_) => {
                    raises += 1;
                    callers = 0;
                    raised |= mine;
                    in_it |= mine;
                }
                Action::Call => {
                    *if raises == 0 { &mut limps } else { &mut callers } += 1;
                    in_it |= mine;
                }
                _ => {}
            }
        }
        let from_button = (p + n - s.button()) % n;
        return match raises {
            0 => {
                let place = match from_button {
                    0 => 0,
                    1 => 4,
                    2 => 5,
                    r if r == n - 1 => 1,
                    r if r + 2 == n => 2,
                    _ => 3,
                };
                place * 3 + usize::min(limps, 2)
            }
            1 => {
                let bbs = s.max_bet() as f64 / s.big_blind() as f64;
                let size = [2.6, 3.6, 5.5].iter().filter(|b| bbs > **b).count();
                let who = match from_button {
                    _ if in_it => 2,
                    1 => 0,
                    2 => 1,
                    _ => 3,
                };
                18 + size * 8 + who * 2 + usize::min(callers, 1)
            }
            2 => 50 + raised as usize * 3 + priced(&[0.28, 0.36]),
            _ => 56 + raised as usize * 3 + priced(&[0.25, 0.36]),
        };
    }
    let (mut bets, mut checks, mut led) = (0, 0, false);
    for m in s.history() {
        match m.action {
            Action::RaiseTo(_) if m.street == s.street() => bets += 1,
            Action::Check if m.street == s.street() => checks += 1,
            Action::RaiseTo(_) => led = m.seat as usize == p,
            _ => {}
        }
    }
    let live = (0..n).filter(|&q| !s.is_folded(q)).count();
    let many = (live >= 3) as usize;
    let c = match bets {
        0 => (checks + 1 >= live) as usize * 4 + led as usize * 2 + many,
        1 => 8 + many + 2 * priced(&[0.18, 0.26, 0.32]),
        _ => 16 + priced(&[0.22, 0.32]),
    };
    BEFORE + (s.street().index() - 1) * 19 + c
}

/// The kind of hand, as a column of the tables.
pub fn column(hand: [Card; 2], board: &[Card]) -> u8 {
    if board.is_empty() {
        let starts = Starts::get();
        starts.start[starts.at(hand)]
    } else {
        kind(hand, board)
    }
}

impl Type {
    /// The chances as the file has them, in the order of [`Did`].
    pub fn row(&self, cell: usize, column: u8) -> &[f32; 4] {
        let c = column as usize;
        &self.chances[match cell.checked_sub(BEFORE) {
            None => cell * STARTS + c,
            Some(after) => BEFORE * STARTS + after * KINDS + c,
        }]
    }

    /// The chance of what was seen, with a hand of this column.
    pub fn chance(&self, o: &Seen, column: u8) -> f64 {
        self.does(o, o.did, column)
    }

    /// The chance of `did` at the spot of `o`.
    pub(crate) fn does(&self, o: &Seen, did: Did, column: u8) -> f64 {
        let row = self.row(o.cell, column);
        let mut p = row[did as usize];
        if !o.facts.can_raise && matches!(did, Did::Check | Did::Call) {
            p += row[Did::Raise as usize];
        }
        (p as f64).max(LEAST)
    }

    /// The chances of the four actions with a hand of this column. What isn't allowed: a fold becomes a check, anything else staying in.
    pub(crate) fn chances(&self, s: &State, column: u8) -> [f64; 4] {
        let row = self.row(cell(s), column);
        let legal = s.legal_actions();
        let along = if legal.check { Did::Check } else { Did::Call } as usize;
        let to = [
            if legal.fold && !legal.check { 0 } else { 1 },
            if legal.check { 1 } else { along },
            if legal.call.is_some() { 2 } else { along },
            if legal.raise.is_some() { 3 } else { along },
        ];
        let mut o = [0f64; 4];
        for (&c, to) in row.iter().zip(to) {
            o[to] += c as f64;
        }
        o
    }

    pub fn act(&self, sizes: &Sizes, s: &State, f: &Facts, column: u8, dice: &mut Dice) -> Action {
        let o = self.chances(s, column);
        let along = if s.legal_actions().check { Did::Check } else { Did::Call } as usize;
        let x = dice.unit() * o.iter().sum::<f64>();
        match crate::spot::drawn(&o, x, along) {
            0 => Action::Fold,
            1 => Action::Check,
            2 => Action::Call,
            _ => sizes.raise(s, f, dice),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn ours() -> Types {
        Types::from_bytes(include_bytes!("../data/types-small.bin")).unwrap()
    }

    #[test]
    fn types_come_back_from_their_rows() {
        let ours = ours();
        let again = Types::of(ours.types.len(), |t, cell, column| *ours.types[t].row(cell, column), ours.sizes.clone());
        assert_eq!(again.types.len(), ours.types.len());
        assert!(again.types.iter().zip(&ours.types).all(|(a, b)| a.chances == b.chances));
    }

    #[test]
    fn sizes_that_were_seen_come_back_as_sizes() {
        // Two sizes for one kind of bet, one twice as often. The other kinds never came up and stay ours.
        let mut seen: [Vec<f32>; 6] = Default::default();
        seen[2] = vec![1.0, 0.5, 0.5];
        let sizes = format!("{:?}", Sizes::of(seen, &ours().sizes));
        assert_eq!((sizes.matches("0.5,").count() >= 42, sizes.matches("1.0").count() >= 21), (true, true), "{sizes}");
        let nothing = Sizes::of(Default::default(), &ours().sizes);
        assert_eq!(format!("{nothing:?}"), format!("{:?}", ours().sizes));
    }
}

//! Players learned from recorded hands.
//!
//! A *type* of player is a table: the chance of calling and of raising (or betting) in every
//! kind of situation with every kind of hand ([`crate::spot`]); the rest is folding, or checking
//! when that is free. [`crate::learn`] fits a set of types to hands real people played. A
//! [`Person`] plays between two types of a set, so that no two tables are the same.
//!
//! The files hold only these averages: no hands, names or player numbers. What people did is an
//! observation, never a label of good play (CLAUDE.md).

use std::sync::OnceLock;

use arena::{Player, View};
use nlhe::{Action, Chips, Rng, Street};

use crate::spot::{cell, kind, row, ROWS};
use crate::tables::Range;

/// The first bytes of a file.
const MAGIC: &[u8; 8] = b"PEOPLE1\n";
/// Quantiles kept of each kind of bet size.
pub const SIZES: usize = 64;
/// Kinds of bet size: a first raise (in big blinds beyond one for each limper), a re-raise (times
/// the bet), a bet on the flop, turn or river (times the pot), a raise after the flop (times the
/// bet).
pub const SIZE_KINDS: usize = 6;

/// A type of player.
#[derive(Clone, Debug, PartialEq)]
pub struct Type {
    /// Its share of the seats: how often somebody of this type sat at a recorded table.
    pub weight: f32,
    /// The chances of calling and of raising in 255ths, a pair for every row of [`crate::spot`].
    pub chances: Vec<[u8; 2]>,
}

/// A set of types and the bet sizes their people used.
#[derive(Clone, Debug, PartialEq)]
pub struct People {
    pub types: Vec<Type>,
    /// [`SIZES`] quantiles for each of the [`SIZE_KINDS`].
    pub sizes: Vec<Vec<f32>>,
}

impl People {
    pub fn to_bytes(&self) -> Vec<u8> {
        let mut out = MAGIC.to_vec();
        out.extend((self.types.len() as u32).to_le_bytes());
        for t in &self.types {
            out.extend(t.weight.to_le_bytes());
            out.extend(t.chances.iter().flatten());
        }
        for x in self.sizes.iter().flatten() {
            out.extend(x.to_le_bytes());
        }
        out
    }

    pub fn from_bytes(bytes: &[u8]) -> Result<People, String> {
        let rest = bytes.strip_prefix(MAGIC).ok_or("not a file of learned players")?;
        let word = |at: usize| -> Option<[u8; 4]> { rest.get(at..at + 4)?.try_into().ok() };
        let count = u32::from_le_bytes(word(0).ok_or("cut short")?) as usize;
        let (one, tail) = (4 + 2 * ROWS, 4 * SIZES * SIZE_KINDS);
        if count == 0 || count > 1000 || rest.len() != 4 + count * one + tail {
            return Err(format!("{} bytes don't fit {count} types", bytes.len()));
        }
        let float = |at: usize| f32::from_le_bytes(word(at).expect("inside the file"));
        let types = (0..count).map(|t| 4 + t * one).map(|at| Type {
            weight: float(at),
            chances: rest[at + 4..at + one].chunks_exact(2).map(|x| [x[0], x[1]]).collect(),
        });
        let first = 4 + count * one;
        let sizes = (0..SIZE_KINDS).map(|k| (0..SIZES).map(|i| float(first + 4 * (k * SIZES + i))).collect());
        Ok(People {
            types: types.collect(),
            sizes: sizes.collect(),
        })
    }

    /// The people of a range. Each range has its own, fitted to files of its own
    /// (`data/README.md`).
    pub fn of(range: Range) -> &'static People {
        static SETS: [OnceLock<People>; 3] = [OnceLock::new(), OnceLock::new(), OnceLock::new()];
        let bytes: [&[u8]; 3] = [
            include_bytes!("../data/people-tuning.bin"),
            include_bytes!("../data/people-judging.bin"),
            include_bytes!("../data/people-sealed.bin"),
        ];
        let i = range as usize;
        SETS[i].get_or_init(|| People::from_bytes(bytes[i]).expect("the file in the repo is whole"))
    }

    /// One type, drawn by its share of the people.
    fn draw(&self, rng: &mut Rng) -> usize {
        let total: f64 = self.types.iter().map(|t| t.weight as f64).sum();
        let mut x = unit(rng) * total;
        for (i, t) in self.types.iter().enumerate() {
            x -= t.weight as f64;
            if x < 0.0 {
                return i;
            }
        }
        self.types.len() - 1
    }
}

/// A number in [0, 1).
pub(crate) fn unit(rng: &mut Rng) -> f64 {
    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// A person at a table: a point between two types.
#[derive(Clone, Copy)]
pub struct Person {
    people: &'static People,
    types: [usize; 2],
    /// The first type's part.
    part: f64,
}

impl Person {
    pub fn drawn(people: &'static People, rng: &mut Rng) -> Person {
        Person {
            people,
            types: [people.draw(rng), people.draw(rng)],
            part: unit(rng),
        }
    }

    /// The chances of folding (or checking), calling and raising.
    fn chances(&self, view: &View<'_>) -> [f64; 3] {
        self.chances_at(cell(view), kind(view.hole(), view.board()))
    }

    /// The same for a situation and a kind of hand.
    pub(crate) fn chances_at(&self, cell: usize, kind: usize) -> [f64; 3] {
        let r = row(cell, kind);
        let of = |t: usize, a: usize| self.people.types[t].chances[r][a] as f64 / 255.0;
        let mix = |a: usize| self.part * of(self.types[0], a) + (1.0 - self.part) * of(self.types[1], a);
        let (call, raise) = (mix(0), mix(1));
        [(1.0 - call - raise).max(0.0), call, raise]
    }

    /// The size of a bet or raise, one of the sizes people used at such a spot.
    fn size(&self, view: &View<'_>, rng: &mut Rng) -> Chips {
        let (bb, bet) = (view.big_blind() as f64, view.max_bet() as f64);
        let street = view.street();
        let kind = match (street, bet) {
            (Street::Preflop, b) if b <= bb => 0,
            (Street::Preflop, _) => 1,
            (_, 0.0) => 1 + street.index(),
            _ => 5,
        };
        let size = self.people.sizes[kind][rng.below(SIZES as u64) as usize] as f64;
        let to = match kind {
            0 => {
                let limps = view.history().iter().filter(|m| m.action == Action::Call).count();
                (size + limps as f64) * bb
            }
            1 | 5 => size * bet,
            _ => (size * view.pot() as f64).max(bb),
        };
        to.round() as Chips
    }
}

impl Player for Person {
    fn act(&mut self, view: &View<'_>) -> Action {
        let mut rng = view.rng();
        let [out, call, raise] = self.chances(view);
        let x = unit(&mut rng) * (out + call + raise);
        if x < raise && view.legal().raise.is_some() {
            let to = self.size(view, &mut rng);
            view.raise_to(to)
        } else if x < raise + call {
            view.check_or_call()
        } else {
            view.check_or_fold()
        }
    }
}

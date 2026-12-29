//! What is known of the players when the kinds of model speak about them, and a learned judge of what the kinds say.

use crate::surprise::Surprise;

/// What the notes know of one player still in beside us.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Player {
    /// Hands of the session before this one.
    pub hands: u32,
    /// How surely the player is unlike us, this hand included: the logarithm of the odds.
    pub sure: f64,
    /// What is left in the account, in big blinds.
    pub paid: f64,
    /// By kind: how many bits better than our own file it foretold the player, before this hand.
    pub told: Vec<f64>,
    /// By kind: how surprised it was, before this hand.
    pub surprises: Vec<Surprise>,
}

/// Kinds of model a judge can hear.
pub const KINDS: usize = 6;
/// A surprise is weighed as if so many quiet moves, or hands turned up, had been seen before.
const QUIET: [f64; 2] = [20.0, 5.0];

/// What a candidate is beside the file's move.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Sort {
    /// A bet or raise with a weak hand and no draw where the file makes none, and the same with a draw.
    Bluff,
    BluffWithDraw,
    /// A bet or raise with a good hand where the file makes none.
    Raise,
    Fold,
    /// A call where the file folds.
    Call,
    /// A check or call where the file bets or raises.
    Quiet,
    Bigger,
    Smaller,
}

/// The names of [`Sort`] in a judge's file, in its order.
const SORTS: [&str; 8] = ["bluff", "bluff with a draw", "raise", "fold", "call", "quiet", "bigger", "smaller"];
/// The other numbers of a judge's file. Each is multiplied with something in big blinds, and the sum is the gain it expects.
const NAMES: [&str; 11] =
    ["mean", "least", "error", "copies", "odd", "odd hands", "fitting", "fitting hands", "before the flop", "river", "several"];
const NUMBERS: usize = NAMES.len() + 2 * SORTS.len();

/// A learned judge: what it makes of the kinds' opinions ([`Opinion`]). A file of `name: number` lines, by `docs/research/runs/council/judge/fit.py`.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Judge {
    numbers: [f64; NUMBERS],
    /// Big blinds that a move must be expected to gain more than.
    pub margin: f64,
}

/// All that a judge hears about one candidate. Gains and chips in big blinds.
#[derive(Clone, Debug)]
pub struct Opinion<'a> {
    pub sort: Sort,
    /// By kind that was asked: what it says the move gains over the file's, and the error, after both looks; and its place in [`About::odd`].
    pub kinds: &'a [(usize, f64, f64)],
    /// The same gain if everybody still in is a copy of our file.
    pub copies: f64,
    pub about: &'a About,
}

/// What is the same for every candidate at a decision.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct About {
    pub street: usize,
    /// Players still in beside us.
    pub live: usize,
    /// In big blinds.
    pub pot: f64,
    /// By kind: surprise a move and a hand turned up, all players still in together ([`About::hear`]).
    pub odd: [[f64; 2]; KINDS],
}

impl About {
    /// With what the notes know of everybody still in.
    pub fn hear(mut self, players: &[Player]) -> About {
        self.live = players.len();
        for (kind, odd) in self.odd.iter_mut().enumerate() {
            let sum = |of: &dyn Fn(&Surprise) -> (f64, f64)| {
                players.iter().filter_map(|x| x.surprises.get(kind)).map(of).fold((0.0, 0.0), |a, b| (a.0 + b.0, a.1 + b.1))
            };
            let (moves, hands) = (sum(&|x| (x.moves.bits, x.moves.count)), sum(&|x| (x.hands.bits, x.hands.count)));
            *odd = [moves.0 / (moves.1 + QUIET[0]), hands.0 / (hands.1 + QUIET[1])];
        }
        self
    }
}

impl Judge {
    /// Reads `name: number` lines; `#` starts a remark. Every name has to be there once.
    pub fn of_text(text: &str) -> Result<Judge, String> {
        let mut lines: Vec<(String, f64)> = vec![];
        for line in text.lines().map(|x| x.split('#').next().unwrap_or("").trim()).filter(|x| !x.is_empty()) {
            // A name may hold a colon itself: `raise: pot`.
            let (name, number) = line.rsplit_once(':').ok_or(format!("judge: {line:?} is no `name: number`"))?;
            let number = number.trim().parse().ok().filter(|x: &f64| x.is_finite()).ok_or(format!("judge: {line:?} has no number"))?;
            if lines.iter().any(|x| x.0 == name) {
                return Err(format!("judge: {name:?} twice"));
            }
            lines.push((name.to_string(), number));
        }
        let mut take = |name: &str| {
            let at = lines.iter().position(|x| x.0 == name).ok_or(format!("judge: {name:?} is missing"))?;
            Ok::<f64, String>(lines.swap_remove(at).1)
        };
        let margin = take("margin")?;
        let mut numbers = [0.0; NUMBERS];
        let names = NAMES.iter().map(|x| x.to_string()).chain(SORTS.iter().flat_map(|x| [format!("{x}: mean"), format!("{x}: pot")]));
        for (number, name) in numbers.iter_mut().zip(names) {
            *number = take(&name)?;
        }
        match lines.first() {
            Some((name, _)) => Err(format!("judge: {name:?} is nothing it knows")),
            None => Ok(Judge { numbers, margin }),
        }
    }

    pub fn open(path: &std::path::Path) -> Result<Judge, String> {
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        Judge::of_text(&text).map_err(|e| format!("{}: {e}", path.display()))
    }

    /// The gain it expects of a candidate, in big blinds, [`Judge::margin`] taken off.
    pub fn expects(&self, x: &Opinion<'_>) -> f64 {
        let n = x.kinds.len() as f64;
        let mean = |of: &dyn Fn(&(usize, f64, f64)) -> f64| x.kinds.iter().map(of).sum::<f64>() / n;
        let gain = mean(&|k| k.1);
        let least = x.kinds.iter().map(|k| k.1).fold(f64::MAX, f64::min);
        let error = x.kinds.iter().map(|k| k.2 * k.2).sum::<f64>().sqrt() / n;
        let odd = [0, 1].map(|sort| mean(&|k| x.about.odd[k.0][sort]));
        let fitting = [0, 1].map(|sort| -mean(&|k| k.1 * (x.about.odd[k.0][sort] - odd[sort])));
        let only = |yes: bool| if yes { gain } else { 0.0 };
        let columns = [
            gain, least, error, x.copies, gain * odd[0], gain * odd[1], fitting[0], fitting[1],
            only(x.about.street == 0), only(x.about.street == 3), only(x.about.live > 1),
        ];
        let by_sort = &self.numbers[NAMES.len() + 2 * x.sort as usize..][..2];
        columns.iter().zip(&self.numbers).map(|(a, b)| a * b).sum::<f64>() + by_sort[0] * gain + by_sort[1] * x.about.pot - self.margin
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::surprise::Sum;

    /// Every number of the file alone, on one opinion worked out by hand.
    #[test]
    fn each_number_is_multiplied_with_what_its_name_says() {
        let seen = |moves: (f64, f64), hands: (f64, f64)| Surprise {
            moves: Sum { count: moves.0, bits: moves.1, ..Sum::default() },
            hands: Sum { count: hands.0, bits: hands.1, ..Sum::default() },
        };
        // Two players: 80 moves and 5 hands seen of both together.
        let one = Player { surprises: vec![seen((30.0, 8.0), (1.0, 1.0)), seen((30.0, 20.0), (1.0, 0.0))], ..Player::default() };
        let two = Player { surprises: vec![seen((50.0, 12.0), (4.0, 1.0)), seen((50.0, 40.0), (4.0, 4.0))], ..Player::default() };
        let about = About { street: 3, pot: 10.0, ..About::default() }.hear(&[one, two]);
        assert_eq!((about.live, about.odd[0], about.odd[1], about.odd[2]), (2, [0.2, 0.2], [0.6, 0.4], [0.0, 0.0]));
        let kinds = [(0, 3.0, 0.6), (1, 1.0, 0.8)];
        let x = Opinion { sort: Sort::Raise, kinds: &kinds, copies: -0.5, about: &about };
        let expected = [
            ("mean", 2.0), ("least", 1.0), ("error", 0.5), ("copies", -0.5), ("odd", 2.0 * 0.4), ("odd hands", 2.0 * 0.3), ("fitting", 0.2), ("fitting hands", 0.1),
            ("before the flop", 0.0), ("river", 2.0), ("several", 2.0), ("bluff: mean", 0.0), ("raise: mean", 2.0), ("raise: pot", 10.0), ("smaller: pot", 0.0), ("margin", -1.0),
        ];
        let names: Vec<String> = NAMES.iter().map(|x| x.to_string()).chain(SORTS.iter().flat_map(|x| [format!("{x}: mean"), format!("{x}: pot")])).chain(["margin".into()]).collect();
        for (name, says) in expected {
            assert!(names.iter().any(|x| x == name));
            let text: String = names.iter().map(|x| format!("{x}: {}\n", (x == name) as u8)).collect();
            let said = Judge::of_text(&text).expect("a judge").expects(&x);
            assert!((said - says).abs() < 1e-12, "{name}: {said}, not {says}");
        }
    }
}

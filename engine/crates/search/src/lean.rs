//! Leaning on several files (`docs/research/runs/lean_on_several/README.md`): a solve in which the other player, with a fixed chance, holds and plays what our files would,
//! and else plays as he likes.
//!
//! A solve of [`crate::over::Over`] asks what is best against somebody who makes no mistakes. An adviser ([`crate::adviser`]) asks what is best against somebody who plays as our
//! files do. This is both in one question: at each of his decisions the other player follows the files with chance [`Words::share`], and with the rest he answers as is
//! worst for us (Johanson, Zinkevich and Bowling's restricted Nash answer, in the form that Johanson and Bowling gave it in 2009, where the chance holds at every decision by itself;
//! [`subgame::Restriction`]). What comes out is a whole mixed strategy for the round, and the share is the dial between winning from files and being safe from everybody else.
//!
//! - **What the files say.** Each file by itself says which hands somebody who plays as it does brings to the round, by all his moves so far, and how he plays each of them on. Every
//!   file counts the same at the start of the round. From there on the mean is that of one player who is one of the files and doesn't say which: a file whose player would
//!   hardly have come to a decision with a hand has little to say about that hand there ([`Lean::rows`]).
//! - **His hands** are today's guess (the doubt of `blind=` in it) with the weight 1 - share, and the mean of the files' with the weight share.
//! - **Our own file is always one of them.** `lean=0.5` alone leans on it and nobody else.
//! - A bet of a file that the solve's tree hasn't counts as the nearest that it has, and one that was really made and that a file never makes is read as that file reads
//!   it, as everywhere in [`crate::over`].
//! - A file by which nobody would have come here isn't asked. If that is so for all of them, the solve is today's.
//! - Where a helper knows the others' hands ([`crate::over::Over::helped_by`]), and where our file can't follow the hand, nobody leans. With `lean-when=shut` nor where the council is
//!   open, as with `adviser-when=shut`.
//! - On the flop and the turn the other player follows the files only in the moves of the round that is solved. What the hand is worth at the round's end is priced as in today's solve:
//!   our file plays on there, and he chooses freely among his ways to go on.
//!
//! **Whom he plays like** (`lean-weigh=`, `docs/research/runs/lean_on_whom/README.md`). As it stands every file counts the same at the start of a round, whoever sits there
//! (`same`). With `hand` each counts by how likely his moves of this hand so far are by it, over all hands that he could hold; with `notes` his earlier hands of the
//! session count too ([`Lean::likely`]), for a bot that sits beside a council (`both:COUNCIL|SEARCHER`), which knows who is who. A move counts by its kind (fold, check, call, raise), as the
//! council's notes count it, and never as less likely than [`LEAST`]: no single move decides. **No file ever goes under a floor**, `lean-floor=SHARE` of what it would have if all counted
//! the same (default [`FLOOR`]). So somebody who plays like one file to steer us finds the others still there. Somebody who is none of them is no more than most like one of them, and the
//! likelihoods don't know that. `only:K` puts all but the floors on the K-th file (0 is our own, then as `lean-on=` names them): what the weights look like when somebody has
//! steered them as far as they go, for working out what that is worth to him.
//!
//! By name, in `over:` ([`crate::over`]): `lean=SHARE`, over 0 and up to 1, and beside it `lean-on=FILE?tables=CARDS`, once for each file more, read as our own is;
//! `lean-streets=river` (or any of `flop`, `turn` and `river` in their order with a `+` between them, such as `turn+river`); `lean-weigh=same` (or `hand`, `notes`, `only:K`) and `lean-floor=SHARE`; `lean-known=SHARE`, the brake of the leaning solves in place of `known=`, 0 for none; `lean-when=always` (or `shut`).

use lbr::{PublicState, Strategy};
use nlhe::{Action, Street};

use crate::adviser::{a_file, reach, Them};
use crate::cards::{blocked, card_mask, combo_cards, NUM_COMBOS};
use crate::over::rows_as_read;
use crate::real::{config, rebuild};
use crate::street::{Extra, Kind, StreetTree};

/// The least chance that a file gives a move, as in the council's notes.
pub const LEAST: f64 = 0.002;
/// The least that a file counts, as a share of what it would count if all did the same.
pub const FLOOR: f64 = 0.25;

/// How much each file counts at the start of a round.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Weigh {
    /// All the same.
    #[default]
    Same,
    /// By his moves of this hand.
    Hand,
    /// By his moves of this hand and of the session's earlier ones.
    Notes,
    /// This one, and the others at the floor.
    Only(usize),
}

/// The words of a name.
#[derive(Clone, Debug, PartialEq)]
pub struct Words {
    /// How often the other player follows the files.
    pub share: f64,
    /// The files beside our own, each with its card groups.
    pub on: Vec<(String, String)>,
    /// The flop, the turn, the river.
    pub streets: [bool; 3],
    /// The brake of these solves, if it isn't the searcher's own ([`crate::anchor::Way::Known`]); 0 for none.
    pub known: Option<f64>,
    /// Only while the council beside it isn't open against those still in.
    pub shut_only: bool,
    pub weigh: Weigh,
    /// The least that a file counts, as a share of what it would if all did the same.
    pub floor: f64,
}

impl Words {
    /// `SHARE`, the other words at their defaults.
    pub fn parse(value: &str) -> Result<Words, String> {
        let share = value.parse::<f64>().ok().filter(|x| *x > 0.0 && *x <= 1.0).ok_or(format!("{value}: a share over 0 and up to 1, such as 0.5"))?;
        Ok(Words { share, on: vec![], streets: [false, false, true], known: None, shut_only: false, weigh: Weigh::Same, floor: FLOOR })
    }

    /// One of the words beside it, `key` without its `lean-`.
    pub fn read(&mut self, key: &str, value: &str) -> Result<(), String> {
        match key {
            "on" => self.on.push(a_file(value)?),
            "streets" => {
                let named = ["flop", "turn", "river"].map(|x| value.split('+').any(|y| y == x));
                let whole: Vec<&str> = ["flop", "turn", "river"].into_iter().zip(named).filter(|x| x.1).map(|x| x.0).collect();
                if value.is_empty() || whole.join("+") != value {
                    return Err(format!("{value}: river, or any of flop, turn and river in their order with a + between them"));
                }
                self.streets = named;
            }
            "known" => self.known = Some(value.parse().ok().filter(|x| (0.0..0.2).contains(x)).ok_or(format!("{value}: a share under 0.2, such as 0.01, or 0"))?),
            "when" => self.shut_only = match value { "always" => false, "shut" => true, _ => return Err(format!("{value}: always or shut")) },
            "weigh" => self.weigh = match value {
                "same" => Weigh::Same,
                "hand" => Weigh::Hand,
                "notes" => Weigh::Notes,
                _ => Weigh::Only(value.strip_prefix("only:").and_then(|k| k.parse().ok()).ok_or(format!("{value}: same, hand, notes or only:K"))?),
            },
            "floor" => self.floor = value.parse().ok().filter(|x| (0.0..=1.0).contains(x)).ok_or(format!("{value}: a share up to 1, such as 0.25"))?,
            _ => return Err("the words are lean=, lean-on=, lean-streets=, lean-known=, lean-when=, lean-weigh= and lean-floor=".into()),
        }
        Ok(())
    }

    /// Whether the solves of `street` lean.
    pub fn on_street(&self, street: Street) -> bool {
        match street {
            Street::Preflop => false,
            Street::Flop => self.streets[0],
            Street::Turn => self.streets[1],
            Street::River => self.streets[2],
        }
    }
}

/// Our own file and those beside it ([module](self)).
pub struct Lean {
    words: Words,
    /// Our own first.
    files: Vec<Them>,
}

/// What the files say about one player's hands at the start of a round: for each file that says something at all how much it counts, 1 on average, and a weight for each of the
/// 1,326 combos, 1 in all.
pub struct Hands(Vec<(usize, f64, Vec<f64>)>);

impl Hands {
    /// The files that say something, by their place (0 is our own), and how much each counts, 1 on average.
    pub fn counts(&self) -> Vec<(usize, f64)> {
        self.0.iter().map(|x| (x.0, x.1)).collect()
    }
}

impl Lean {
    pub fn new(words: Words, ours: Them, others: Vec<Them>) -> Lean {
        assert_eq!(others.len(), words.on.len(), "as many files as the words name");
        assert!(!matches!(words.weigh, Weigh::Only(k) if k > others.len()), "lean-weigh=only: names a file that isn't there");
        Lean { words, files: std::iter::once(ours).chain(others).collect() }
    }

    pub fn words(&self) -> &Words {
        &self.words
    }

    /// For each file the logarithm of how likely the moves of `seat` in this hand of poker are by it, over all hands that he could hold: each move by its kind, over the hands that this
    /// file's player would still have there. Nobody's cards are looked at. What a player's hands of a session say about him is the sum of theirs.
    pub fn likely(&self, public: &PublicState<'_>, seat: usize) -> Vec<f64> {
        self.files.iter().map(|file| likely(public, seat, &*file.plays)).collect()
    }

    /// How much each of these files counts, 1 on average: what `lean-weigh=` says after `before`, the sums of [`Lean::likely`] over his earlier hands.
    fn counts(&self, files: &[usize], start: &PublicState<'_>, seat: usize, before: Option<&[f64]>) -> Vec<f64> {
        let (n, floor) = (files.len() as f64, self.words.floor);
        let above = |share: f64| floor + (1.0 - floor) * n * share;
        let all: Vec<f64> = match self.words.weigh {
            Weigh::Only(k) if files.contains(&k) => return files.iter().map(|&i| above(f64::from(i == k))).collect(),
            Weigh::Same | Weigh::Only(_) => return vec![1.0; files.len()],
            Weigh::Hand => files.iter().map(|&i| likely(start, seat, &*self.files[i].plays)).collect(),
            Weigh::Notes => files.iter().map(|&i| likely(start, seat, &*self.files[i].plays) + before.map_or(0.0, |b| b[i])).collect(),
        };
        let most = all.iter().copied().fold(f64::MIN, f64::max);
        let mut shares: Vec<f64> = all.iter().map(|x| (x - most).exp()).collect();
        normal(&mut shares);
        shares.into_iter().map(above).collect()
    }

    /// The hands of `seat` at `start`, where a round begins, `before` what his earlier hands of the session say ([`Lean::likely`]), if anybody kept count.
    /// `None`: by no file would anybody have come here.
    pub fn hands(&self, start: &PublicState<'_>, seat: usize, before: Option<&[f64]>) -> Option<Hands> {
        let mask = card_mask(start.board());
        let says = self.files.iter().enumerate().filter_map(|(i, file)| {
            let mut w = reach(start, &|s| s == seat, file).swap_remove(seat);
            w.iter_mut().enumerate().filter(|x| blocked(x.0, mask)).for_each(|x| *x.1 = 0.0);
            (w.iter().sum::<f64>() > 1e-9 && normal(&mut w)).then_some((i, w))
        });
        let says: Vec<_> = says.collect();
        let counts = self.counts(&says.iter().map(|x| x.0).collect::<Vec<_>>(), start, seat, before);
        (!says.is_empty()).then(|| Hands(says.into_iter().zip(counts).map(|((i, w), much)| (i, much, w)).collect()))
    }

    /// `today`'s hands of that player with the files' in them.
    pub fn mixed(&self, today: &[f64], hands: &Hands) -> Vec<f64> {
        let mut all = today.to_vec();
        if !normal(&mut all) {
            all.fill(0.0);
        }
        let each = self.words.share / hands.0.len() as f64;
        (0..NUM_COMBOS).map(|c| (1.0 - self.words.share) * all[c] + each * hands.0.iter().map(|h| h.1 * h.2[c]).sum::<f64>()).collect()
    }

    /// How somebody who is one of the files plays: for each of `player`'s decisions in the tree a row for each of `combos`, by node; nothing at the others.
    /// `hands` are his at the tree's start, and `extras` the bets in it that were really made.
    pub fn rows(&self, tree: &StreetTree, extras: &[Extra], player: usize, combos: &[usize], hands: &Hands) -> Vec<Vec<f64>> {
        let mut out: Vec<Vec<f64>> = tree.nodes.iter().map(|n| match &n.kind {
            Kind::Decision { player: p, actions, .. } if *p == player => vec![0.0; combos.len() * actions.len()],
            _ => vec![],
        }).collect();
        // By node and hand: how much all files together weigh there, and the plain sum of their rows for a hand that none of them brings.
        let mut weight: Vec<Vec<f64>> = out.iter().map(|x| if x.is_empty() { vec![] } else { vec![0.0; combos.len()] }).collect();
        let mut plain = out.clone();
        for (i, much, w) in &hands.0 {
            let file = &self.files[*i];
            // By node, what is left of the file's hands there. Parents come first.
            let mut left: Vec<Vec<f64>> = vec![vec![]; tree.nodes.len()];
            left[0] = combos.iter().map(|&c| much * w[c]).collect();
            for (id, node) in tree.nodes.iter().enumerate() {
                let Kind::Decision { player: p, actions, children } = &node.kind else { continue };
                let here = std::mem::take(&mut left[id]);
                if *p != player {
                    children.iter().for_each(|&child| left[child] = here.clone());
                    continue;
                }
                let rows = rows_as_read(&*file.plays, file.reads.as_deref().map(|r| r as _), tree, extras, id, combos);
                for (h, row) in rows.chunks_exact(actions.len()).enumerate() {
                    weight[id][h] += here[h];
                    for (a, &x) in row.iter().enumerate() {
                        out[id][h * actions.len() + a] += here[h] * x;
                        plain[id][h * actions.len() + a] += x;
                    }
                }
                for (a, &child) in children.iter().enumerate() {
                    left[child] = here.iter().enumerate().map(|(h, x)| x * rows[h * actions.len() + a]).collect();
                }
            }
        }
        for (id, node) in tree.nodes.iter().enumerate().filter(|x| !weight[x.0].is_empty()) {
            let Kind::Decision { actions, .. } = &node.kind else { unreachable!("only decisions have a weight") };
            for (h, row) in out[id].chunks_exact_mut(actions.len()).enumerate() {
                if weight[id][h] <= 1e-15 {
                    row.copy_from_slice(&plain[id][h * actions.len()..][..actions.len()]);
                }
                normal(row);
            }
        }
        out
    }
}

/// [`Lean::likely`] for one file.
fn likely(public: &PublicState<'_>, seat: usize, file: &dyn Strategy) -> f64 {
    let mut at = rebuild(&config(public), &[], public.board());
    let (mut range, mut sum) = (vec![1.0; NUM_COMBOS], 0.0);
    for m in public.history() {
        if m.seat as usize == seat {
            let mask = card_mask(at.board());
            range.iter_mut().enumerate().filter(|x| blocked(x.0, mask)).for_each(|x| *x.1 = 0.0);
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| range[c] > 0.0).collect();
            let cards: Vec<_> = live.iter().map(|&c| combo_cards(c)).collect();
            let chance = |action: Action| {
                let mut p = vec![0.0; live.len()];
                file.action_prob_for_range(&PublicState::new(&at), action, &cards, &mut p);
                p
            };
            let free = at.max_bet() == at.bets()[seat];
            let kind = match m.action {
                Action::RaiseTo(_) => {
                    let mut rest = vec![1.0; live.len()];
                    for other in if free { &[Action::Check][..] } else { &[Action::Fold, Action::Call] } {
                        rest.iter_mut().zip(chance(*other)).for_each(|(x, p)| *x -= p);
                    }
                    rest
                }
                other => chance(other),
            };
            let before: f64 = live.iter().map(|&c| range[c]).sum();
            live.iter().zip(kind).for_each(|(&c, p)| range[c] *= p.clamp(LEAST, 1.0));
            sum += (live.iter().map(|&c| range[c]).sum::<f64>() / before).ln();
        }
        at.apply(m.action).expect("it was played");
    }
    sum
}

/// Makes `w` sum to 1; `false` if there is nothing in it.
fn normal(w: &mut [f64]) -> bool {
    let sum: f64 = w.iter().sum();
    if sum.is_nan() || sum <= 0.0 {
        return false;
    }
    w.iter_mut().for_each(|x| *x /= sum);
    true
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_words_are_read_and_wrong_ones_refused() {
        let mut words = Words::parse("0.5").unwrap();
        assert_eq!(words, Words { share: 0.5, on: vec![], streets: [false, false, true], known: None, shut_only: false, weigh: Weigh::Same, floor: 0.25 });
        for (key, value) in [("on", "a/second.bps?tables=cards/k60"), ("on", "b?tables=c"), ("streets", "turn+river"), ("known", "0"), ("when", "shut")] {
            words.read(key, value).unwrap();
        }
        let on = vec![("a/second.bps".to_string(), "cards/k60".to_string()), ("b".into(), "c".into())];
        assert_eq!(words, Words { share: 0.5, on, streets: [false, true, true], known: Some(0.0), shut_only: true, weigh: Weigh::Same, floor: 0.25 });
        assert_eq!([Street::Preflop, Street::Flop, Street::Turn, Street::River].map(|s| words.on_street(s)), [false, false, true, true]);
        for (value, streets) in [("flop", [true, false, false]), ("flop+river", [true, false, true]), ("flop+turn+river", [true; 3])] {
            words.read("streets", value).unwrap();
            assert_eq!(words.streets, streets, "{value}");
        }
        for (value, weigh) in [("hand", Weigh::Hand), ("notes", Weigh::Notes), ("only:2", Weigh::Only(2)), ("same", Weigh::Same)] {
            words.read("weigh", value).unwrap();
            assert_eq!(words.weigh, weigh, "{value}");
        }
        words.read("floor", "0.5").unwrap();
        assert_eq!(words.floor, 0.5);
        for wrong in ["", "0", "-0.5", "1.1", "half"] {
            assert!(Words::parse(wrong).is_err(), "{wrong:?}");
        }
        for (key, value) in [("on", "second.bps"), ("streets", "preflop"), ("streets", "river+turn"), ("streets", "turn+turn"), ("streets", ""), ("known", "0.5"), ("known", "-1"), ("when", "open"), ("off", "1"), ("weigh", "only"), ("weigh", "only:x"), ("weigh", ""), ("floor", "1.1"), ("floor", "-0.1")] {
            assert!(words.read(key, value).is_err(), "{key}={value}");
        }
    }
}

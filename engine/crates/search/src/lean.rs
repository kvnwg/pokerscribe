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
//!   both choose freely among four ways to go on by our file ([`crate::solve::LeafChoice`]). With `lean-ends=on` he goes on as our file does with the same chance, and chooses with the
//!   rest (`docs/research/runs/lean_on_several/ENDS.md`). With `lean-ends=files` he goes on as the file does that he is: each file plays the rest of the hand by its own card groups, on
//!   our file's betting, and counts for a hand as much as it brought that hand to this end (`docs/research/runs/lean_on_several/FLOP.md`); where he chooses, the files' ways are open to
//!   him too. What changes is his side alone: we choose among our file's four ways in all three.
//! - With `lean-ends=hand` he is one of the files for the whole round, by one throw at its start, and free with the rest of the chance: he brings that file's hands and plays and goes on as it
//!   does. What he pays at the ends of the round is then known before the solve, and it is worked out for every hand of ours by itself and against his very hands, where the other three ask
//!   tables that hold some twenty hands in a class (`docs/research/runs/lean_on_several/BY_HAND.md`, [`crate::solve::Beside`]).
//! - `lean-pick=LEAST`: of the moves that the solve mixes with a hand, each at least so often, we make the one that wins the most if he is surely one of the files, never all in
//!   ([`crate::solve::Choose`]). The mixed moves are about equally good against the solve, and somebody who knows the files says which of them is the best against him. It is the rule of
//!   `adviser-form=mean&adviser-among=LEAST` (`docs/research/runs/lean_on_several/EQUALS.md`) without play-outs: worked out in the game of the solve, for all hands at once, at the price of one
//!   more look at the tree. Our own hands are read by the solve's mixes, as if nothing had been chosen.
//!
//! By name, in `over:` ([`crate::over`]): `lean=SHARE`, over 0 and up to 1, and beside it `lean-on=FILE?tables=CARDS`, once for each file more, read as our own is;
//! `lean-streets=river` (or any of `flop`, `turn` and `river` in their order with a `+` between them, such as `turn+river`); `lean-known=SHARE`, the brake of the leaning solves in place of `known=`, 0 for none; `lean-when=always` (or `shut`); `lean-ends=on` or `files`;
//! `lean-pick=0.01`, which goes with `lean-known=0`. Both of the last two can name rounds: `lean-pick=0.01:flop+turn`.

use std::sync::Arc;

use lbr::PublicState;
use nlhe::Street;

use crate::adviser::{a_file, reach, Them};
use crate::cards::{blocked, card_mask, NUM_COMBOS};
use crate::flop::WAYS;
use crate::leaf::CHOICES;
use crate::live::GoesOn;
use crate::over::rows_as_read;
use crate::street::{Extra, Kind, StreetTree};

/// The words of a name.
#[derive(Clone, Debug, PartialEq)]
pub struct Words {
    /// How often the other player follows the files.
    pub share: f64,
    /// `lean-share=0.5:flop`: another share on the flop, the turn or the river ([`Words::share_at`]); once for each that is named.
    pub shares: [Option<f64>; 3],
    /// The files beside our own, each with its card groups.
    pub on: Vec<(String, String)>,
    /// The flop, the turn, the river.
    pub streets: [bool; 3],
    /// The brake of these solves, if it isn't the searcher's own ([`crate::anchor::Way::Known`]); 0 for none.
    pub known: Option<f64>,
    /// Only while the council beside it isn't open against those still in.
    pub shut_only: bool,
    /// `lean-lost=out`: a file that can't follow the hand to a decision is left out there. Without the word it counts as somebody who checks or calls with
    /// everything (`docs/research/runs/review_2026_12_31/REPORT.md`, B1). Where no file can follow, all are read as without the word.
    pub lost_out: bool,
    /// `lean-blank=today`: where a leaning solve says nothing about a hand of ours, because nobody whom it expects comes there against that hand, the same round thought through without leaning
    /// answers. Without the word every move is then as likely as any other, and only a brake keeps the worst of them away
    /// (`docs/research/runs/lean_on_several/BY_HAND.md`).
    pub blank: bool,
    /// `lean-least=`: a move that a leaning solve makes more rarely than that with a hand isn't made; its chance goes to the hand's other moves as they share the rest. What a solve makes now
    /// and then is mostly left over from its first rounds. For the flop, the turn and the river (`lean-least=0.05:flop`: for one of them alone); 0: every move is made as the solve says.
    pub least: [f64; 3],
    /// How he plays on from the end of the flop and from that of the turn, with the same chance ([`crate::solve::Extras::ends`]).
    pub ends: [Later; 2],
    /// `lean-pick=`, for the flop, the turn and the river: of the moves that the leaning solve makes at least so often with a hand, the one that wins the most against the files alone is made
    /// ([`crate::solve::Choose`]). `lean-pick=0.01:flop+turn` says it for those rounds alone.
    pub pick: [Option<f64>; 3],
}

/// `lean-ends=`: how the other player goes on from the end of a round that is thought through, as often as he follows the files in it. `lean-ends=files:flop` says it for that round alone.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Later {
    /// `free`: he picks freely among his ways, always.
    Free,
    /// `on`: as our own file does.
    Ours,
    /// `files`: as the file does that he is, each with its own card groups ([`crate::live::GoesOn`]).
    Files,
    /// `hand`: he is one of the files for the whole round, and what he pays is worked out for every hand of ours ([`crate::solve::Beside`]).
    Hand,
}

impl Words {
    /// `SHARE`, the other words at their defaults.
    pub fn parse(value: &str) -> Result<Words, String> {
        let share = value.parse::<f64>().ok().filter(|x| *x > 0.0 && *x <= 1.0).ok_or(format!("{value}: a share over 0 and up to 1, such as 0.5"))?;
        Ok(Words { share, shares: [None; 3], on: vec![], streets: [false, false, true], known: None, shut_only: false, lost_out: false, blank: false, least: [0.0; 3], ends: [Later::Free; 2], pick: [None; 3] })
    }

    /// One of the words beside it, `key` without its `lean-`.
    pub fn read(&mut self, key: &str, value: &str) -> Result<(), String> {
        match key {
            "on" => self.on.push(a_file(value)?),
            "streets" => self.streets = streets_named(value)?,
            "known" => self.known = Some(value.parse().ok().filter(|x| (0.0..0.2).contains(x)).ok_or(format!("{value}: a share under 0.2, such as 0.01, or 0"))?),
            "pick" => {
                let (least, named) = by_round(value, "flop+turn+river")?;
                let least = least.parse::<f64>().ok().filter(|x| (0.0..0.5).contains(x)).ok_or(format!("{value}: a share under 0.5, such as 0.01"))?;
                self.pick.iter_mut().zip(named).filter(|x| x.1).for_each(|(pick, _)| *pick = Some(least));
            }
            "when" => self.shut_only = match value { "always" => false, "shut" => true, _ => return Err(format!("{value}: always or shut")) },
            "blank" => self.blank = match value { "even" => false, "today" => true, _ => return Err(format!("{value}: even or today")) },
            "share" => {
                let (what, named) = by_round(value, "")?;
                let share = what.parse::<f64>().ok().filter(|x| *x > 0.0 && *x <= 1.0).ok_or(format!("{value}: a share over 0 and up to 1, a colon and its rounds, such as 0.5:flop"))?;
                for (slot, _) in self.shares.iter_mut().zip(named).filter(|x| x.1) {
                    if slot.replace(share).is_some() {
                        return Err(format!("{value}: that round has a share already"));
                    }
                }
            }
            "least" => {
                let (least, named) = by_round(value, "flop+turn+river")?;
                let least = least.parse().ok().filter(|x| (0.0..0.5).contains(x)).ok_or(format!("{value}: a share under a half, such as 0.05"))?;
                self.least.iter_mut().zip(named).filter(|x| x.1).for_each(|(slot, _)| *slot = least);
            }
            "lost" => self.lost_out = match value { "calls" => false, "out" => true, _ => return Err(format!("{value}: calls or out")) },
            "ends" => {
                let (how, named) = by_round(value, "flop+turn")?;
                if named[2] {
                    return Err(format!("{value}: nothing comes after the river"));
                }
                let later = match how { "free" => Later::Free, "on" => Later::Ours, "files" => Later::Files, "hand" => Later::Hand, _ => return Err(format!("{value}: free, on, files or hand")) };
                self.ends.iter_mut().zip(named).filter(|x| x.1).for_each(|(ends, _)| *ends = later);
            }
            _ => return Err("the words are lean=, lean-on=, lean-streets=, lean-known=, lean-when=, lean-lost=, lean-ends= and lean-pick=".into()),
        }
        Ok(())
    }

    /// Whether the solves of `street` lean.
    pub fn on_street(&self, street: Street) -> bool {
        is_named(&self.streets, street)
    }

    /// The least chance of a move that is chosen on `street`, if one is chosen there.
    pub fn picks_at(&self, street: Street) -> Option<f64> {
        match street {
            Street::Flop => self.pick[0],
            Street::Turn => self.pick[1],
            Street::River => self.pick[2],
            Street::Preflop => None,
        }
    }

    /// How often he follows the files on `street`.
    pub fn share_at(&self, street: Street) -> f64 {
        street.index().checked_sub(1).and_then(|i| self.shares[i]).unwrap_or(self.share)
    }

    /// How rare a move has to be on `street` not to be made at all; 0: every move is made.
    pub fn least_at(&self, street: Street) -> f64 {
        street.index().checked_sub(1).map_or(0.0, |i| self.least[i])
    }

    /// How he goes on from the end of `street`.
    pub fn ends_at(&self, street: Street) -> Later {
        match street {
            Street::Flop => self.ends[0],
            Street::Turn => self.ends[1],
            _ => Later::Free,
        }
    }
}

/// `WHAT:ROUNDS`, or `WHAT` alone for `all` the rounds it can be for.
fn by_round<'a>(value: &'a str, all: &'a str) -> Result<(&'a str, [bool; 3]), String> {
    let (what, rounds) = value.split_once(':').unwrap_or((value, all));
    Ok((what, streets_named(rounds)?))
}

/// The flop, the turn and the river that `value` names.
pub(crate) fn streets_named(value: &str) -> Result<[bool; 3], String> {
    let named = ["flop", "turn", "river"].map(|x| value.split('+').any(|y| y == x));
    let whole: Vec<&str> = ["flop", "turn", "river"].into_iter().zip(named).filter(|x| x.1).map(|x| x.0).collect();
    if value.is_empty() || whole.join("+") != value {
        return Err(format!("{value}: river, or any of flop, turn and river in their order with a + between them"));
    }
    Ok(named)
}

/// Whether `street` is among the flop, the turn and the river that are named.
pub(crate) fn is_named(streets: &[bool; 3], street: Street) -> bool {
    match street {
        Street::Preflop => false,
        Street::Flop => streets[0],
        Street::Turn => streets[1],
        Street::River => streets[2],
    }
}

/// Our own file and those beside it ([module](self)).
pub struct Lean {
    words: Words,
    /// Our own first.
    files: Vec<Them>,
    /// Those beside our own as they go on from a round's end, in the same order ([`Later::Files`]).
    later: Vec<Arc<dyn GoesOn + Send + Sync>>,
}

/// What the files say about one player's hands at the start of a round: for each file that says something at all, a weight for each of the 1,326 combos, 1 in all.
pub struct Hands(Vec<(usize, Vec<f64>)>);

impl Lean {
    pub fn new(words: Words, ours: Them, others: Vec<Them>) -> Lean {
        assert_eq!(others.len(), words.on.len(), "as many files as the words name");
        Lean { words, files: std::iter::once(ours).chain(others).collect(), later: vec![] }
    }

    /// With what `lean-ends=files` needs: the files beside our own once more, as they go on from a round's end.
    pub fn going_on_by(mut self, later: Vec<Arc<dyn GoesOn + Send + Sync>>) -> Lean {
        assert!(later.len() == self.words.on.len() && later.len() <= CHOICES, "each of the files beside our own, and {CHOICES} at most");
        self.later = later;
        self
    }

    /// The files beside our own by which he goes on from the end of a round, if the words say so.
    pub fn later(&self) -> Vec<&dyn GoesOn> {
        self.later.iter().map(|f| &**f as &dyn GoesOn).collect()
    }

    pub fn words(&self) -> &Words {
        &self.words
    }

    /// The hands of `seat` at `start`, where a round begins. `None`: by no file would anybody have come here.
    pub fn hands(&self, start: &PublicState<'_>, seat: usize) -> Option<Hands> {
        let mask = card_mask(start.board());
        let says = self.files.iter().enumerate().filter_map(|(i, file)| {
            if self.words.lost_out && !keeps_up(file, start) {
                return None;
            }
            let mut w = reach(start, &|s| s == seat, file).swap_remove(seat);
            w.iter_mut().enumerate().filter(|x| blocked(x.0, mask)).for_each(|x| *x.1 = 0.0);
            (w.iter().sum::<f64>() > 1e-9 && normal(&mut w)).then_some((i, w))
        });
        let says: Vec<_> = says.collect();
        (!says.is_empty()).then_some(Hands(says))
    }

    /// That player's hands if he is surely one of the files, each as likely as the next.
    pub fn alone(&self, hands: &Hands) -> Vec<f64> {
        (0..NUM_COMBOS).map(|c| hands.0.iter().map(|h| h.1[c]).sum::<f64>() / hands.0.len() as f64).collect()
    }

    /// `today`'s hands of that player with the files' in them.
    pub fn mixed(&self, today: &[f64], hands: &Hands, street: Street) -> Vec<f64> {
        let mut all = today.to_vec();
        if !normal(&mut all) {
            all.fill(0.0);
        }
        let share = self.words.share_at(street);
        let each = share / hands.0.len() as f64;
        (0..NUM_COMBOS).map(|c| (1.0 - share) * all[c] + each * hands.0.iter().map(|h| h.1[c]).sum::<f64>()).collect()
    }

    /// How often `player` gets to every node of a solve's tree with each of `combos` as each of the files, our own first (`[file][node][combo]`): its `hands` at the start of the round times its own
    /// play from there on, every file as often as any other. A file whose hands say nothing is nowhere. With `lean-lost=out` a file that can't follow the hand to a decision plays that one as the
    /// others do with the same cards on average, if any of them can.
    pub fn there(&self, tree: &StreetTree, extras: &[Extra], player: usize, combos: &[usize], hands: &Hands) -> Vec<Vec<Vec<f64>>> {
        let mut out = vec![vec![vec![0.0; combos.len()]; tree.nodes.len()]; self.files.len()];
        for (i, w) in &hands.0 {
            out[*i][0] = combos.iter().map(|&c| w[c]).collect();
        }
        for (id, node) in tree.nodes.iter().enumerate() {
            let Kind::Decision { player: p, actions, children } = &node.kind else { continue };
            let rows = if *p == player { self.each_by_itself(tree, extras, id, combos, hands) } else { vec![None; self.files.len()] };
            for (file, rows) in out.iter_mut().zip(&rows) {
                for (a, &child) in children.iter().enumerate() {
                    file[child] = match rows {
                        Some(rows) => file[id].iter().enumerate().map(|(h, x)| x * rows[h * actions.len() + a]).collect(),
                        None => file[id].clone(),
                    };
                }
            }
        }
        out
    }

    /// What each file does at the decision `id` with these combos, `None` for one that says nothing about the hands ([`Lean::there`]).
    fn each_by_itself(&self, tree: &StreetTree, extras: &[Extra], id: usize, combos: &[usize], hands: &Hands) -> Vec<Option<Vec<f64>>> {
        let at = PublicState::new(&tree.nodes[id].state);
        let mut out: Vec<Option<Vec<f64>>> = vec![None; self.files.len()];
        let (lost, here): (Vec<usize>, Vec<usize>) = hands.0.iter().map(|x| x.0).partition(|&i| self.words.lost_out && !keeps_up(&self.files[i], &at));
        let (ask, mean) = if here.is_empty() { (&lost, &here) } else { (&here, &lost) };
        for &i in ask {
            let file = &self.files[i];
            out[i] = Some(rows_as_read(&*file.plays, file.reads.as_deref().map(|r| r as _), tree, extras, id, combos));
        }
        let all: Vec<&Vec<f64>> = ask.iter().filter_map(|&i| out[i].as_ref()).collect();
        let together: Vec<f64> = (0..all.first().map_or(0, |x| x.len())).map(|x| all.iter().map(|rows| rows[x]).sum::<f64>() / all.len() as f64).collect();
        mean.iter().for_each(|&i| out[i] = Some(together.clone()));
        out
    }

    /// How somebody who is one of the files plays: for each of `player`'s decisions in the tree a row for each of `combos`, by node; nothing at the others.
    /// `hands` are his at the tree's start, and `extras` the bets in it that were really made. With [`Later::Files`] also at every end: for each hand how likely he is each of the files
    /// there, `[combo][`[`WAYS`]`]`, our own first and the others after our own file's four ways.
    pub fn rows(&self, tree: &StreetTree, extras: &[Extra], player: usize, combos: &[usize], hands: &Hands) -> Vec<Vec<f64>> {
        let mut out: Vec<Vec<f64>> = tree.nodes.iter().map(|n| match &n.kind {
            Kind::Decision { player: p, actions, .. } if *p == player => vec![0.0; combos.len() * actions.len()],
            _ => vec![],
        }).collect();
        let by_file = self.words.ends_at(tree.nodes[0].state.street()) == Later::Files;
        // By node and hand: how much all files together weigh there, and the plain sum of their rows for a hand that none of them brings.
        let mut weight: Vec<Vec<f64>> = out.iter().map(|x| if x.is_empty() { vec![] } else { vec![0.0; combos.len()] }).collect();
        let mut plain = out.clone();
        // By node: which of the files in `hands` can't follow the hand there, unless none can.
        let mut lost: Vec<Vec<bool>> = vec![vec![]; tree.nodes.len()];
        for id in (0..out.len()).filter(|&id| self.words.lost_out && !out[id].is_empty()) {
            let at = PublicState::new(&tree.nodes[id].state);
            lost[id] = hands.0.iter().map(|(i, _)| !keeps_up(&self.files[*i], &at)).collect();
            if lost[id].iter().all(|&x| x) {
                lost[id].clear();
            }
        }
        for (nth, (i, w)) in hands.0.iter().enumerate() {
            let file = &self.files[*i];
            // By node, what is left of the file's hands there. Parents come first.
            let mut left: Vec<Vec<f64>> = vec![vec![]; tree.nodes.len()];
            left[0] = combos.iter().map(|&c| w[c]).collect();
            for (id, node) in tree.nodes.iter().enumerate() {
                let here = std::mem::take(&mut left[id]);
                let Kind::Decision { player: p, actions, children } = &node.kind else {
                    if by_file && matches!(node.kind, Kind::End) {
                        let way = if *i == 0 { 0 } else { CHOICES + i - 1 };
                        out[id].resize(combos.len() * WAYS, 0.0);
                        here.iter().enumerate().for_each(|(h, x)| out[id][h * WAYS + way] += x);
                    }
                    continue;
                };
                if *p != player {
                    children.iter().for_each(|&child| left[child] = here.clone());
                    continue;
                }
                let rows = rows_as_read(&*file.plays, file.reads.as_deref().map(|r| r as _), tree, extras, id, combos);
                for (h, row) in rows.chunks_exact(actions.len()).enumerate().filter(|_| lost[id].get(nth) != Some(&true)) {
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
        for (id, _) in tree.nodes.iter().enumerate().filter(|x| matches!(x.1.kind, Kind::End)) {
            // A hand that no file brings here goes on as ours does.
            for row in out[id].chunks_exact_mut(WAYS) {
                if !normal(row) {
                    row[0] = 1.0;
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

fn keeps_up(file: &Them, at: &PublicState<'_>) -> bool {
    file.reads.as_ref().is_none_or(|r| r.keeps_up(at))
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
        assert_eq!(words, Words { share: 0.5, shares: [None; 3], on: vec![], streets: [false, false, true], known: None, shut_only: false, lost_out: false, blank: false, least: [0.0; 3], ends: [Later::Free; 2], pick: [None; 3] });
        for (key, value) in [("on", "a/second.bps?tables=cards/k60"), ("on", "b?tables=c"), ("streets", "turn+river"), ("known", "0"), ("when", "shut"), ("lost", "out"), ("blank", "today"), ("least", "0.05"), ("share", "0.9:flop"), ("share", "0.25:river"), ("ends", "on")] {
            words.read(key, value).unwrap();
        }
        let on = vec![("a/second.bps".to_string(), "cards/k60".to_string()), ("b".into(), "c".into())];
        assert_eq!([Street::Flop, Street::Turn, Street::River].map(|s| words.share_at(s)), [0.9, 0.5, 0.25]);
        assert_eq!(words, Words { share: 0.5, shares: [Some(0.9), None, Some(0.25)], on, streets: [false, true, true], known: Some(0.0), shut_only: true, lost_out: true, blank: true, least: [0.05; 3], ends: [Later::Ours; 2], pick: [None; 3] });
        assert_eq!([Street::Preflop, Street::Flop, Street::Turn, Street::River].map(|s| words.on_street(s)), [false, false, true, true]);
        for (value, streets) in [("flop", [true, false, false]), ("flop+river", [true, false, true]), ("flop+turn+river", [true; 3])] {
            words.read("streets", value).unwrap();
            assert_eq!(words.streets, streets, "{value}");
        }
        // For one round alone; the other one keeps what it had.
        words.read("ends", "files:flop").unwrap();
        assert_eq!([Street::Flop, Street::Turn, Street::River].map(|s| words.ends_at(s)), [Later::Files, Later::Ours, Later::Free]);
        words.read("ends", "free:turn").unwrap();
        assert_eq!(words.ends, [Later::Files, Later::Free]);
        words.read("pick", "0.01").unwrap();
        words.read("pick", "0.1:turn").unwrap();
        assert_eq!([Street::Flop, Street::Turn, Street::River].map(|s| words.picks_at(s)), [Some(0.01), Some(0.1), Some(0.01)]);
        words.read("least", "0.1:turn").unwrap();
        assert_eq!([Street::Preflop, Street::Flop, Street::Turn, Street::River].map(|s| words.least_at(s)), [0.0, 0.05, 0.1, 0.05]);
        for wrong in ["", "0", "-0.5", "1.1", "half"] {
            assert!(Words::parse(wrong).is_err(), "{wrong:?}");
        }
        for (key, value) in [("on", "second.bps"), ("streets", "preflop"), ("streets", "river+turn"), ("streets", "turn+turn"), ("streets", ""), ("known", "0.5"), ("known", "-1"), ("when", "open"), ("lost", "in"), ("ends", "files:river"), ("pick", "0.01:river+flop"), ("pick", "0.01:"), ("pick", "0.5"), ("pick", "-0.1"), ("pick", ":flop"), ("pick", "on"), ("ends", "files:"), ("share", "0.5"), ("share", "0:flop"), ("share", "0.5:flop"), ("share", "0.5:"), ("least", "0.5"), ("least", "0.05:"), ("least", ":flop"), ("least", "-0.1:flop"), ("blank", "on"), ("ends", "later"), ("off", "1")] {
            assert!(words.read(key, value).is_err(), "{key}={value}");
        }
    }
}

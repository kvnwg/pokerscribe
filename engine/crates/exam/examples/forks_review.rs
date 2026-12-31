//! The reviewer's own check of `exam::forks` against chips (`docs/research/runs/exam/thinker/REVIEW.md`), written before its tests were read.
//!
//! Two made-up strategies with wild, hand-dependent mixes: a "file" and a "bot" that differs from it before the flop and after it, with a bet size
//! the file never uses, so that a hand often holds several changed moves. They cost nothing to ask, so chips can be played by the tens of millions.
//!
//! ```text
//! forks_review CASE SEED NUMBERS HANDS PAIRS WHOLE_FROM [THREADS] [ARMS] [WAYS]     (FIRST=n: from this table number on)     CASE: strong lone copies lone-copies formula amateur learned fcpa6
//! ```
use std::sync::Arc;

use arena::{mix, View};
use exam::forks::{Arm, Five, Hands, Job, Plays, Remembers, Shared};
use exam::Kind;
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::Lbr6Config;
use nlhe::{Action, Card, Street};
use rayon::prelude::*;

/// `salt` makes the mixes; `bold` shifts them; `mood` is what a memory would change.
#[derive(Clone, Copy)]
struct Wild {
    salt: u64,
    bold: f64,
    loose: f64,
    odd_size: bool,
    mood: u64,
}

fn quality(hole: [Card; 2], board: &[Card]) -> usize {
    let r = [hole[0] / 4, hole[1] / 4];
    let mut q = if r[0] == r[1] { 3 } else { 0 };
    q += r.iter().filter(|&&x| x >= 8).count();
    q += 2 * board.iter().filter(|&&b| r.contains(&(b / 4))).count();
    q.min(6)
}

fn jitter(x: u64) -> f64 {
    (mix(x, 77) >> 11) as f64 / (1u64 << 53) as f64
}

impl Wild {
    fn probs(&self, street: Street, board: &[Card], pot: u32, max_bet: u32, own_bet: u32, legal: nlhe::LegalActions, raises: usize, hole: [Card; 2], out: &mut ActionProbs) {
        let q = quality(hole, board);
        let cell = (q as u64) | (street.index() as u64) << 4 | (raises.min(3) as u64) << 8 | ((max_bet > own_bet) as u64) << 12 | self.mood << 16;
        let j = |k: u64| jitter(mix(mix(self.salt, cell), k));
        let good = q as f64 / 6.0;
        let mut raise = (0.03 + 0.3 * good * j(1) + self.bold * j(2)).min(0.8);
        let (mut quit, mut stay);
        if max_bet > own_bet {
            let base = if street == Street::Preflop { 1.1 } else { 0.8 };
            quit = (base - 0.75 * good - 0.3 * j(3) - self.loose).clamp(0.02, 0.95);
            raise *= if raises >= 2 { 0.05 } else { 0.35 };
            quit *= 1.0 - raise;
            stay = 1.0 - raise - quit;
        } else {
            quit = 0.0;
            stay = 1.0 - raise;
        }
        let Some(range) = legal.raise else {
            stay += raise;
            if legal.fold { out.push(Action::Fold, quit); } else { stay += quit; }
            out.push(if legal.check { Action::Check } else { Action::Call }, stay);
            return;
        };
        if legal.fold { out.push(Action::Fold, quit); }
        out.push(if legal.check { Action::Check } else { Action::Call }, stay);
        let after = pot + (max_bet - own_bet);
        let to = |share: f64| Action::RaiseTo((max_bet + (share * after as f64) as u32).clamp(range.min_to, range.max_to));
        let big = 0.3 + 0.4 * j(4);
        let sizes = if self.odd_size && street != Street::Preflop { [(to(0.37), 1.0 - 0.3 * big), (to(1.3), 0.3 * big)] } else { [(to(0.5), 1.0 - 0.3 * big), (to(1.0), 0.3 * big)] };
        if sizes[0].0 == sizes[1].0 {
            out.push(sizes[0].0, raise);
        } else {
            sizes.iter().for_each(|x| out.push(x.0, raise * x.1));
        }
    }
}

fn raises(history: &[nlhe::Move], street: Street) -> usize {
    history.iter().filter(|m| m.street == street && matches!(m.action, Action::RaiseTo(_))).count()
}

impl Strategy for Wild {
    fn action_probs(&self, p: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let seat = p.current_player().expect("a decision");
        self.probs(p.street(), p.board(), p.pot(), p.max_bet(), p.bets()[seat], p.legal_actions(), raises(p.history(), p.street()), hole, out);
    }

    /// The same numbers for many hands: the mix hangs on seven classes alone.
    fn action_prob_for_range(&self, p: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        let mut of = [f64::NAN; 7];
        let mut probs = ActionProbs::new();
        for (h, slot) in hands.iter().zip(out) {
            let q = quality(*h, p.board());
            if of[q].is_nan() {
                probs.clear();
                self.action_probs(p, *h, &mut probs);
                of[q] = probs.prob(action);
            }
            *slot = of[q];
        }
    }
}

/// Plays as the first, and as the second after the flop in pots of two: what a searcher with `multi=off` does.
struct InPairs(Wild, Wild);

impl InPairs {
    fn who(&self, p: &PublicState<'_>) -> &Wild {
        let two = (0..p.num_players()).filter(|&s| !p.is_folded(s)).count() == 2;
        if two && p.street() != Street::Preflop { &self.1 } else { &self.0 }
    }
}

impl Strategy for InPairs {
    fn action_probs(&self, p: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.who(p).action_probs(p, hole, out)
    }

    fn action_prob_for_range(&self, p: &PublicState<'_>, action: Action, hands: &[[Card; 2]], out: &mut [f64]) {
        self.who(p).action_prob_for_range(p, action, hands, out)
    }
}

/// The same bot with notes: how many of the session's hands somebody else won without its folding first, and whether it lost a big one lately.
struct Moody {
    base: Wild,
    seen: u64,
    hurt: bool,
}

impl Remembers for Moody {
    fn begin_session(&mut self, _: u64) {
        (self.seen, self.hurt) = (0, false);
    }
    fn begin_hand(&mut self, _: &View<'_>) {}
    fn chances(&mut self, v: &View<'_>) -> Vec<(Action, f64)> {
        let mut out = ActionProbs::new();
        let who = Wild { mood: self.seen % 3 + 4 * self.hurt as u64, loose: if self.hurt { 0.8 } else { 0.4 - 0.1 * (self.seen % 3) as f64 }, ..self.base };
        who.probs(v.street(), v.board(), v.pot(), v.max_bet(), v.bets()[v.seat()], v.legal(), raises(v.history(), v.street()), v.hole(), &mut out);
        out.as_slice().to_vec()
    }
    fn end_hand(&mut self, v: &View<'_>) {
        // What others did in this hand, and its own result: both go into later hands.
        self.seen += v.history().iter().filter(|m| m.seat as usize != v.seat() && matches!(m.action, Action::RaiseTo(_))).count() as u64;
        self.hurt = v.net().unwrap_or(0) < -500;
    }
}

fn stats(x: &[f64]) -> (f64, f64) {
    let n = x.len() as f64;
    let m = x.iter().sum::<f64>() / n;
    (m, (x.iter().map(|y| (y - m) * (y - m)).sum::<f64>() / (n - 1.0) / n).sqrt())
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let num = |i: usize| a[i].parse::<f64>().expect("a number");
    let (case, seed, numbers, hands, pairs, whole) = (a[0].as_str(), num(1) as u64, num(2) as u64, num(3) as u64, num(4) as usize, num(5));
    let file: Shared = Arc::new(Wild { salt: 11, bold: 0.05, loose: 0.0, odd_size: false, mood: 0 });
    let way = |k: &str, usual: f64| std::env::var(k).map_or(usual, |x| x.parse().expect("a number"));
    let base = Wild { salt: 12, bold: way("BOLD", 0.12), loose: way("LOOSE", 0.4), odd_size: true, mood: 0 };
    let bot: Shared = Arc::new(base);
    let stranger: Shared = Arc::new(Wild { salt: 13, bold: 0.02, loose: 0.0, odd_size: false, mood: 0 });
    let arm = |plays| Arm { plays, same_before_flop: false };
    let mut names = vec!["every", "pairs"];
    let pairs_only = InPairs(Wild { salt: 11, bold: 0.05, loose: 0.0, odd_size: false, mood: 0 }, base);
    let mut arms = vec![arm(Plays::Every(Arc::clone(&bot))), arm(Plays::Every(Arc::new(pairs_only)))];
    if case != "fcpa6" {
        names.push("one");
        arms.push(arm(Plays::One(Arc::clone(&bot))));
        if whole == 0.0 {
            names.push("notes");
            arms.push(arm(Plays::Remembers(Arc::new(move || Box::new(Moody { base, seen: 0, hurt: false }) as Box<dyn Remembers>))));
        }
        names.push("same");
        arms.push(arm(Plays::Every(Arc::clone(&file))));
    }
    let wanted: Vec<&str> = a.get(7).map_or(names.clone(), |x| x.split(',').collect());
    let arms: Vec<Arm> = arms.into_iter().zip(&names).filter(|x| wanted.contains(x.1)).map(|x| x.0).collect();
    names.retain(|n| wanted.contains(n));
    let ways: Vec<Hands> = (0..3).filter(|&w| a.get(8).is_none_or(|x| x.split(',').any(|y| y == ["dealt", "own", "all"][w]))).map(|w| Hands::WAYS[w]).collect();
    let five = match case {
        "strong" | "lone" => Five::Strong(stranger),
        "copies" | "lone-copies" => Five::Strong(Arc::clone(&file)),
        "fcpa6" => Five::Attacker(Arc::new(Lbr6Config::fcpa6())),
        k => Five::Weak(Kind::named(k).expect("a kind")),
    };
    let job = Job { plain: file, arms, five, his: None, lone: matches!(case, "lone" | "lone-copies" | "fcpa6"), players: 1_316_601, seed, hands, stacks: arena::Stacks::Equal, own: None, chairs: 6, pairs, ways, own_parts: 1, last_cards: 1, whole_from: whole, awake: false, from_three: false, from_new: false, until: nlhe::Street::River, asked: None, side: 0, pile: None, rivers: None, turns: None };
    let pool = rayon::ThreadPoolBuilder::new().num_threads(a.get(6).map_or(4, |x| x.parse().expect("threads"))).build().expect("threads");
    let from = std::time::Instant::now();
    let first = way("FIRST", 0.0) as u32;
    let rows: Vec<_> = pool.install(|| (first..first + numbers as u32).into_par_iter().with_max_len(1).map(|n| job.row(n as u64).expect("a row")).collect());
    println!("{case} whole_from {whole}: {} hands, {:.0} s", numbers * hands, from.elapsed().as_secs_f64());
    for (i, name) in names.iter().enumerate() {
        let of = |f: &dyn Fn(&exam::forks::Sums) -> f64| stats(&rows.iter().map(|r| f(&r.arms[i]) / hands as f64).collect::<Vec<_>>());
        let (c, ce) = of(&|s| s.chips);
        let odd: u64 = rows.iter().map(|r| r.arms[i].odd).sum();
        let forks: u64 = rows.iter().map(|r| r.arms[i].forks).sum();
        let spread = |e: f64| e * ((numbers * hands) as f64).sqrt() / 100.0;
        print!("  {name:6} chips {c:+9.2} ± {ce:.2} (spread {:.2} bb a hand, all averaged {:.2})  forks a hand {:.3} odd {odd}", spread(ce), spread(of(&|s| s.ways[2]).1), forks as f64 / (numbers * hands) as f64);
        for w in 0..3 {
            let ((m, e), (d, de)) = (of(&|s| s.ways[w]), of(&|s| s.ways[w] - s.chips));
            print!(" | {} {m:+.2} ± {e:.2}, minus chips {d:+.2} ± {de:.2} ({:+.1})", ["dealt", "own", "all"][w], if de > 0.0 { d / de } else { 0.0 });
        }
        let (d, de) = of(&|s| s.ways[2] - s.ways[1]);
        println!(" | all minus own {d:+.2} ± {de:.2}");
    }
}

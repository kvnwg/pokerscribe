//! Play that moves away from the plain file only where that pays (`docs/research/runs/anchored/README.md`). The river, pots of two.
//!
//! A new solution of the river throws the file's mix away even where nothing is to be won, on the strength of a guess of the other
//! player's hands that may be wrong. Here leaving the file costs something, and `heat` (in chips) says how little: a move that is worth
//! `heat` more than another is played e times as often, measured from how often the file plays the two. Two ways:
//!
//! - [`Way::Step`], the audit's quick thinker ([`crate::think`]) without dice. At each decision, for every hand: what is each move worth
//!   if everybody plays the file afterwards? The file's chances times e to the power of (value / heat). The other player's hands are
//!   the guess, his moves on this river read by the file. One pass over the tree.
//! - [`Way::Solve`]: the river solved with a price on leaving the file. At each of its decisions a player pays `heat` times the distance
//!   (Kullback and Leibler) of its mix from the file's, and both know that both do. As in piKL (Jacob and others 2022; Bakhtin and
//!   others 2022). Heat near 0 is the ordinary solve, a large heat the file.
//!
//! A move that the file plays more rarely than [`Anchor::floor`] with a hand counts as played that often, so that it can be found at all.
//!
//! And the plainest of all, [`Way::Known`]: the ordinary solve, but a move that the file plays more rarely than `floor` with a hand isn't
//! played ([`known`]). It doesn't need the river: [`crate::over::Over`] does it on every street it searches, after the solve.
//!
//! **The solve.** At a decision the best mix against fixed values Q is known: file x e^(Q / heat). Each round plays that against the mean
//! of the values so far (later rounds count more), one player after the other, and the answer is the mean of the rounds, as in CFR.
//! It stops when nobody could win more than `target` pots by another way of playing, his price counted ([`gap`]).

use nlhe::Street;
use subgame::tree::NodeKind;
use subgame::Game;

use crate::quality::rest::Spot;
use crate::solve::FileRows;
use crate::street::{Kind, StreetTree};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Way {
    Step,
    Solve,
    Known,
}

/// What `step=`, `anchor=` and `known=` in an `over:` name ask for.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Near {
    pub way: Way,
    /// In big blinds, or as a share of the pot at the river's start.
    pub heat: f64,
    pub of_pot: bool,
    pub floor: f64,
    /// [`Way::Known`] only.
    pub rule: Rule,
}

/// Which moves [`Way::Known`] holds back, and how far. The default: every rare move, wholly.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Rule {
    pub only: Only,
    /// How much of a hand's play each rare move may still have.
    pub upto: f64,
    pub at: Spots,
    /// The rule rests at every decision before which somebody else has raised, in this hand, by a size that the strategy doesn't make there
    /// (`quality::rest::oddness`): its chances are then those of another bet and don't say what is rare.
    pub unless_odd: bool,
    /// The rule rests at every decision that the file's own game can't follow (somebody has called what it takes for an all-in, and the hand goes on). There
    /// the file only checks or calls, which says nothing about what is rare (`docs/research/runs/stack_sizes/README.md`). With other stacks than the file was
    /// trained at the rule rests there without this word; it is for the file's own stacks. A step on the river ([`Way::Step`]) and the second file ([`crate::adviser`]) rest where it does.
    pub unless_lost: bool,
    /// `inside=river`, `inside=turn+river`: on these of the flop, the turn and the river the moves held back don't exist for the hand while the solve runs, so
    /// that the rest of its play is worked out for their absence. Elsewhere they are cut out of a finished solve and nothing else changes, which leaves the play
    /// open to somebody who knows it (`docs/research/runs/lean_on_several/INSIDE.md`).
    pub inside: [bool; 3],
}

impl Rule {
    pub fn is_inside(&self, street: Street) -> bool {
        crate::lean::is_named(&self.inside, street)
    }
}

/// The spots at which a [`Rule`] holds, a bit for each of [`Spot::ALL`]. None named: at all of them.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Spots(u8);

impl Spots {
    /// `lead+raised` ([`Spot::NAMES`]).
    pub fn parse(value: &str) -> Result<Spots, String> {
        let bit = |name: &str| Spot::NAMES.iter().position(|n| *n == name).map(|i| 1 << i).ok_or(format!("at={value}: {}", Spot::NAMES.join("+")));
        value.split('+').map(bit).try_fold(0, |all, b| b.map(|b| all | b)).map(Spots)
    }

    pub fn holds(self, spot: Spot) -> bool {
        self.0 == 0 || Spot::ALL.iter().position(|s| *s == spot).is_some_and(|i| self.0 >> i & 1 == 1)
    }
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Only {
    #[default]
    All,
    /// Bets and raises. Checks, calls and folds are search's own.
    Raises,
    /// Checks, calls and folds. Bets and raises are search's own.
    Rest,
}

impl Only {
    pub fn parse(value: &str) -> Result<Only, String> {
        match value {
            "raises" => Ok(Only::Raises),
            "rest" => Ok(Only::Rest),
            _ => Err(format!("only={value}: raises or rest")),
        }
    }

    pub fn holds(self, action: nlhe::Action) -> bool {
        match self {
            Only::All => true,
            Only::Raises => matches!(action, nlhe::Action::RaiseTo(_)),
            Only::Rest => !matches!(action, nlhe::Action::RaiseTo(_)),
        }
    }
}

/// The least the file's chance of a move counts as, unless `floor=` says otherwise. The quick thinker's.
pub const FLOOR: f64 = 0.01;

impl Near {
    /// `0.5` (big blinds) or `5%` (of the pot).
    pub fn parse(way: Way, value: &str) -> Result<Near, String> {
        let (number, of_pot) = value.strip_suffix('%').map_or((value, false), |x| (x, true));
        let heat = number.parse::<f64>().ok().filter(|h| h.is_finite() && *h > 0.0);
        let heat = heat.ok_or(format!("{value}: a heat in big blinds, such as 0.5, or of the pot, such as 5%"))?;
        Ok(Near { way, heat: if of_pot { heat / 100.0 } else { heat }, of_pot, floor: FLOOR, rule: Rule::default() })
    }

    /// [`Way::Known`]: `0.01` leaves out what the file plays less than 1 time in 100.
    pub fn known(value: &str) -> Result<Near, String> {
        let share = value.parse::<f64>().ok().filter(|x| *x > 0.0 && *x < 0.2);
        Ok(Near { way: Way::Known, heat: 0.0, of_pot: false, floor: share.ok_or(format!("{value}: a share, such as 0.01"))?, rule: Rule::default() })
    }

    pub fn chips(&self, pot: f64, big_blind: f64) -> f64 {
        self.heat * if self.of_pot { pot } else { big_blind }
    }
}

/// What a river solve needs to stay near the file ([`crate::solve::Extras::anchor`]).
#[derive(Clone, Copy)]
pub struct Anchor<'a> {
    pub way: Way,
    /// In chips.
    pub heat: f64,
    pub floor: f64,
    /// The file's play at a decision node, both players': `[combo][action]` rows for these combos.
    pub file: &'a FileRows<'a>,
}

/// How the river is played, by the game's nodes: `[combo][action]` rows at the decisions.
pub struct Played {
    pub strategy: subgame::Strategy,
    pub iterations: u32,
    /// [`gap`] as a share of the pot. A step has none.
    pub gap: f64,
}

/// The least chance of a move of the other player in a step. It keeps a hand alive only where every hand's chance was 0.
const HARDLY: f64 = 1e-6;

/// The first round after which the gap is looked at.
const FIRST_LOOK: u32 = 24;

/// Plays `game`, the river of `tree`, whose node i is the game's `ids[i]`. `me`: who thinks. At most `most` rounds, or until the gap is
/// `target` pots.
#[allow(clippy::too_many_arguments)]
pub fn play(game: &Game, ids: &[usize], tree: &StreetTree, combos: &[Vec<usize>; 2], me: usize, anchor: &Anchor<'_>, most: u32, target: f64) -> Played {
    let mut file: Vec<Vec<f64>> = vec![Vec::new(); game.tree.nodes.len()];
    for (id, node) in tree.nodes.iter().enumerate() {
        if let Kind::Decision { player, .. } = &node.kind {
            file[ids[id]] = (anchor.file)(tree, id, &combos[*player]);
        }
    }
    match anchor.way {
        Way::Step => step(game, file, me, anchor.heat, anchor.floor),
        Way::Solve => solve(game, file, anchor.heat, anchor.floor, most, target),
        Way::Known => unreachable!("an ordinary solve, and `known` afterwards"),
    }
}

/// [`Way::Known`]: what a solve plays (`[hand][move]` rows of `k` moves) without the moves that the file plays more rarely than `least`
/// with the hand. Their share goes to the hand's other moves as the solve has them, or as the file has them if the solve plays none of
/// those. A hand for which the file has no such move at all keeps the solve's.
pub fn known(solved: &mut [f32], file: &[f64], k: usize, least: f64) {
    known_by(solved, file, &vec![true; k], least, 0.0);
}

/// [`known`] with a [`Rule`]: only the moves that are `held` can be too rare, and one that is keeps up to `upto` of the hand's play.
pub fn known_by(solved: &mut [f32], file: &[f64], held: &[bool], least: f64, upto: f64) {
    known_as(solved, file, file, held, least, upto)
}

/// [`known_by`], but how rare a move is `chance` says, and `file` only what the file plays: a size that the file doesn't know has a chance lent to it
/// ([`crate::over`], `more-river=`), and none in the file's play.
pub fn known_as(solved: &mut [f32], file: &[f64], chance: &[f64], held: &[bool], least: f64, upto: f64) {
    let k = held.len();
    for ((row, file), chance) in solved.chunks_exact_mut(k).zip(file.chunks_exact(k)).zip(chance.chunks_exact(k)) {
        let allowed = |a: usize| !held[a] || chance[a] >= least;
        let kept: f64 = (0..k).filter(|&a| allowed(a)).map(|a| row[a] as f64).sum();
        let own: f64 = (0..k).filter(|&a| allowed(a)).map(|a| file[a]).sum();
        if own <= 0.0 {
            continue;
        }
        let rare: Vec<f64> = (0..k).map(|a| if allowed(a) { 0.0 } else { (row[a] as f64).min(upto) }).collect();
        let left = 1.0 - rare.iter().sum::<f64>().min(1.0);
        for a in 0..k {
            row[a] = match allowed(a) {
                false => rare[a] as f32,
                true if kept > 1e-6 => (left * row[a] as f64 / kept) as f32,
                true => (left * file[a] / own) as f32,
            };
        }
    }
}

/// [`Way::Step`] with the file's rows given, by the game's nodes. Only `me`'s decisions are thought about.
pub fn step(game: &Game, mut file: Vec<Vec<f64>>, me: usize, heat: f64, floor: f64) -> Played {
    for (node, rows) in game.tree.nodes.iter().zip(&mut file).filter(|x| x.0.player() == Some(1 - me)) {
        rows.chunks_exact_mut(node.actions().len()).for_each(|r| raise_to(r, HARDLY));
    }
    let mut out = file.clone();
    look_on(game, &file, me, heat, floor, 0, &game.weights[1 - me], &mut out);
    for (id, rows) in out.iter_mut().enumerate() {
        if let Some(frozen) = game.frozen_at(id) {
            rows.copy_from_slice(frozen);
        }
    }
    Played { strategy: subgame::Strategy { probs: out }, iterations: 1, gap: 0.0 }
}

/// [`Way::Solve`] with the file's rows given, by the game's nodes.
pub fn solve(game: &Game, mut file: Vec<Vec<f64>>, heat: f64, floor: f64, most: u32, target: f64) -> Played {
    for (node, rows) in game.tree.nodes.iter().zip(&mut file).filter(|x| x.0.player().is_some()) {
        rows.chunks_exact_mut(node.actions().len()).for_each(|r| raise_to(r, floor));
    }
    let mut solver = Solver::new(game, file, heat);
    let mut look = FIRST_LOOK;
    loop {
        solver.iterate();
        let last = solver.rounds >= most.max(1);
        if last || solver.rounds >= look {
            look = solver.rounds + (solver.rounds / 4).max(8);
            let strategy = solver.average();
            let gap = gap(game, &solver.file, &strategy, heat) / game.spot.pot;
            if last || gap <= target {
                return Played { strategy, iterations: solver.rounds, gap };
            }
        }
    }
}

/// A row with every chance at least `least`, adding up to 1 again.
fn raise_to(row: &mut [f64], least: f64) {
    let mut total = 0.0;
    row.iter_mut().for_each(|p| {
        *p = p.max(least);
        total += *p;
    });
    row.iter_mut().for_each(|p| *p /= total);
}

/// What `me`'s hands win from node `id` on if both play `file`, against the hands `reach`. At each of `me`'s decisions the thinker's
/// mix goes into `out`.
#[allow(clippy::too_many_arguments)]
fn look_on(game: &Game, file: &[Vec<f64>], me: usize, heat: f64, floor: f64, id: usize, reach: &[f64], out: &mut [Vec<f64>]) -> Vec<f64> {
    let (node, n) = (&game.tree.nodes[id], game.n(me));
    let mut sum = vec![0.0; n];
    let NodeKind::Decision { player, children, .. } = &node.kind else {
        game.terminal_values(node, me, reach, &mut sum);
        return sum;
    };
    let k = children.len();
    if *player != me {
        for (a, &child) in children.iter().enumerate() {
            let next: Vec<f64> = reach.iter().zip(file[id].chunks_exact(k)).map(|(r, row)| r * row[a]).collect();
            let values = look_on(game, file, me, heat, floor, child, &next, out);
            sum.iter_mut().zip(values).for_each(|(s, v)| *s += v);
        }
        return sum;
    }
    let values: Vec<Vec<f64>> = children.iter().map(|&child| look_on(game, file, me, heat, floor, child, reach, out)).collect();
    let mut meets = vec![0.0; n];
    game.meets(me, reach, &mut meets);
    for h in 0..n {
        let row = &file[id][h * k..(h + 1) * k];
        sum[h] = (0..k).map(|a| row[a] * values[a][h]).sum();
        if meets[h] > 0.0 {
            let top = values.iter().map(|v| v[h]).fold(f64::MIN, f64::max);
            let mix = &mut out[id][h * k..(h + 1) * k];
            (0..k).for_each(|a| mix[a] = row[a].max(floor) * ((values[a][h] - top) / (meets[h] * heat)).exp());
            let total: f64 = mix.iter().sum();
            mix.iter_mut().for_each(|p| *p /= total);
        }
    }
    sum
}

/// e to the power of every number of `x`, none above 0 by more than a little. Written so that the compiler does several at once;
/// right to about 1 part in 10^10, and 0 below -700.
fn exps(x: &mut [f64]) {
    const SHIFT: f64 = 6_755_399_441_055_744.0;
    const HI: f64 = 0.693_147_180_369_123_8;
    const LO: f64 = 1.908_214_929_270_587_7e-10;
    for v in x {
        let y = if *v < -700.0 { -700.0 } else { *v };
        let k = y * std::f64::consts::LOG2_E + SHIFT;
        let n = k - SHIFT;
        let r = (y - n * HI) - n * LO;
        // 1 + r + ... + r^9 / 9!
        let p = 1.0 + r * (1.0 + r * (0.5 + r * (1.0 / 6.0 + r * (1.0 / 24.0 + r * (1.0 / 120.0 + r * (1.0 / 720.0 + r * (1.0 / 5040.0 + r * (1.0 / 40320.0 + r / 362880.0))))))));
        let e = p * f64::from_bits(k.to_bits().wrapping_add(1023) << 52);
        *v = if *v < -700.0 { 0.0 } else { e };
    }
}

/// One decision of a solve. Everything is by move, then hand.
#[derive(Default)]
struct Point {
    file: Vec<f64>,
    /// The values of the moves so far, and how many of the other player's hands they were counted against.
    values: Vec<f64>,
    met: Vec<f64>,
    /// The rounds' mixes, by how often the player came here.
    mixes: Vec<f64>,
}

struct Solver<'a> {
    game: &'a Game,
    heat: f64,
    file: Vec<Vec<f64>>,
    points: Vec<Point>,
    rounds: u32,
}

/// The mix at a decision, by move, then hand, and for each hand its distance from the file's in e-folds.
struct Mix {
    chance: Vec<f64>,
    far: Vec<f64>,
}

impl<'a> Solver<'a> {
    fn new(game: &'a Game, file: Vec<Vec<f64>>, heat: f64) -> Solver<'a> {
        let point = |(id, node): (usize, &subgame::Node)| match &node.kind {
            NodeKind::Decision { player, children, .. } => {
                let (n, k) = (game.n(*player), children.len());
                let rows = game.frozen_at(id).unwrap_or(&file[id]);
                let turned = (0..n * k).map(|i| rows[(i % n) * k + i / n]).collect();
                Point { file: turned, values: vec![0.0; n * k], met: vec![0.0; n], mixes: vec![0.0; n * k] }
            }
            _ => Point::default(),
        };
        let points = game.tree.nodes.iter().enumerate().map(point).collect();
        Solver { game, heat, file, points, rounds: 0 }
    }

    /// The best mix against the mean of the values so far. Before there is one, the file.
    fn mix(&self, id: usize) -> Mix {
        let point = &self.points[id];
        let n = point.met.len();
        if self.game.frozen_at(id).is_some() {
            return Mix { chance: point.file.clone(), far: vec![0.0; n] };
        }
        let mut top = vec![f64::MIN; n];
        for row in point.values.chunks_exact(n) {
            top.iter_mut().zip(row).for_each(|(t, &v)| *t = if v > *t { v } else { *t });
        }
        let per: Vec<f64> = point.met.iter().map(|&m| if m > 0.0 { 1.0 / (m * self.heat) } else { 0.0 }).collect();
        let mut chance = vec![0.0; point.values.len()];
        let (mut total, mut far) = (vec![0.0; n], vec![0.0; n]);
        for ((row, values), file) in chance.chunks_exact_mut(n).zip(point.values.chunks_exact(n)).zip(point.file.chunks_exact(n)) {
            for h in 0..n {
                row[h] = (values[h] - top[h]) * per[h];
            }
            let up = row.to_vec();
            exps(row);
            for h in 0..n {
                row[h] *= file[h];
                total[h] += row[h];
                far[h] += row[h] * up[h];
            }
        }
        for row in chance.chunks_exact_mut(n) {
            row.iter_mut().zip(&total).for_each(|(p, t)| *p /= t);
        }
        far.iter_mut().zip(&total).for_each(|(f, t)| *f = *f / t - t.ln());
        Mix { chance, far }
    }

    fn iterate(&mut self) {
        self.rounds += 1;
        for p in 0..2 {
            let (mine, theirs) = (self.game.weights[p].clone(), self.game.weights[1 - p].clone());
            self.walk(0, p, &mine, &theirs);
        }
    }

    /// What each hand of `p` wins from here on in this round, its price taken off, against the hands `theirs`; learns on the way.
    fn walk(&mut self, id: usize, p: usize, mine: &[f64], theirs: &[f64]) -> Vec<f64> {
        let game = self.game;
        let (node, n) = (&game.tree.nodes[id], game.n(p));
        let mut sum = vec![0.0; n];
        let NodeKind::Decision { player, children, .. } = &node.kind else {
            game.terminal_values(node, p, theirs, &mut sum);
            return sum;
        };
        let mix = self.mix(id);
        if *player != p {
            for (chance, &child) in mix.chance.chunks_exact(theirs.len()).zip(children) {
                let next: Vec<f64> = theirs.iter().zip(chance).map(|(r, c)| r * c).collect();
                let values = self.walk(child, p, mine, &next);
                sum.iter_mut().zip(values).for_each(|(s, v)| *s += v);
            }
            return sum;
        }
        let weight = self.rounds as f64;
        let learns = game.frozen_at(id).is_none();
        let mut met = vec![0.0; n];
        if learns {
            game.meets(p, theirs, &mut met);
        }
        for (a, (chance, &child)) in mix.chance.chunks_exact(n).zip(children).enumerate() {
            let next: Vec<f64> = mine.iter().zip(chance).map(|(r, c)| r * c).collect();
            let values = self.walk(child, p, &next, theirs);
            let point = &mut self.points[id];
            for h in 0..n {
                sum[h] += chance[h] * values[h];
                point.values[a * n + h] += weight * values[h];
                point.mixes[a * n + h] += weight * next[h];
            }
        }
        if learns {
            let point = &mut self.points[id];
            for h in 0..n {
                sum[h] -= self.heat * met[h] * mix.far[h];
                point.met[h] += weight * met[h];
            }
        }
        sum
    }

    /// The mean of the rounds, as rows. A hand that never came to a decision plays the file there.
    fn average(&self) -> subgame::Strategy {
        let rows = |(id, point): (usize, &Point)| {
            if let Some(frozen) = self.game.frozen_at(id) {
                return frozen.to_vec();
            }
            let n = point.met.len();
            let k = point.values.len() / n.max(1);
            let mut out = vec![0.0; n * k];
            for (h, row) in out.chunks_exact_mut(k.max(1)).enumerate() {
                let total: f64 = (0..k).map(|a| point.mixes[a * n + h]).sum();
                (0..k).for_each(|a| row[a] = if total > 0.0 { point.mixes[a * n + h] / total } else { point.file[a * n + h] });
            }
            out
        };
        subgame::Strategy { probs: self.points.iter().enumerate().map(rows).collect() }
    }
}

/// How much more the two players could win together, in chips a deal, if each found the best way to play against `played`, the price of
/// leaving `file` counted on both sides. 0 when both play as well as they can.
pub fn gap(game: &Game, file: &[Vec<f64>], played: &subgame::Strategy, heat: f64) -> f64 {
    let both = [0, 1].map(|p| {
        let [best, now] = worth(game, file, played, heat, p, 0, &game.weights[1 - p]);
        best.iter().zip(&now).zip(&game.weights[p]).map(|((b, v), w)| w * (b - v)).sum::<f64>()
    });
    (both[0] + both[1]) / game.total
}

/// For each hand of `p`: what the best way to play from here on wins against `played`, and what `played` itself wins, both after the price.
fn worth(game: &Game, file: &[Vec<f64>], played: &subgame::Strategy, heat: f64, p: usize, id: usize, theirs: &[f64]) -> [Vec<f64>; 2] {
    let (node, n) = (&game.tree.nodes[id], game.n(p));
    let mut out = [vec![0.0; n], vec![0.0; n]];
    let NodeKind::Decision { player, children, .. } = &node.kind else {
        game.terminal_values(node, p, theirs, &mut out[0]);
        out[1] = out[0].clone();
        return out;
    };
    let (k, rows) = (children.len(), &played.probs[id]);
    if *player != p {
        for (a, &child) in children.iter().enumerate() {
            let next: Vec<f64> = theirs.iter().zip(rows.chunks_exact(k)).map(|(r, row)| r * row[a]).collect();
            let values = worth(game, file, played, heat, p, child, &next);
            out.iter_mut().zip(values).for_each(|(s, v)| s.iter_mut().zip(v).for_each(|(s, v)| *s += v));
        }
        return out;
    }
    let values: Vec<[Vec<f64>; 2]> = children.iter().map(|&child| worth(game, file, played, heat, p, child, theirs)).collect();
    let mut met = vec![0.0; n];
    game.meets(p, theirs, &mut met);
    for h in 0..n {
        let (row, file) = (&rows[h * k..(h + 1) * k], file[id].get(h * k..(h + 1) * k));
        let price = heat * met[h];
        let follow = |w: usize| (0..k).map(|a| row[a] * values[a][w][h]).sum::<f64>();
        if game.frozen_at(id).is_some() || met[h] <= 0.0 {
            [out[0][h], out[1][h]] = [follow(0), follow(1)];
            continue;
        }
        let file = file.expect("the file's row");
        let far: f64 = (0..k).filter(|&a| row[a] > 0.0).map(|a| row[a] * (row[a] / file[a]).ln()).sum();
        out[1][h] = follow(1) - price * far;
        let top = values.iter().map(|v| v[0][h]).fold(f64::MIN, f64::max);
        let sum: f64 = (0..k).map(|a| file[a] * ((values[a][0][h] - top) / price).exp()).sum();
        out[0][h] = top + price * sum.ln();
    }
    out
}

#[cfg(test)]
mod tests {
    use nlhe::Rng;
    use subgame::spot::BetSizes;
    use subgame::{Combo, Spot, SolveConfig, Strategy};

    use super::*;

    #[test]
    fn a_heat_is_told_by_its_name() {
        let near = |x| Near::parse(Way::Step, x);
        assert_eq!(near("0.5").unwrap(), Near { way: Way::Step, heat: 0.5, of_pot: false, floor: FLOOR, rule: Rule::default() });
        assert_eq!((near("0.5").unwrap().chips(3000.0, 100.0), near("5%").unwrap().chips(3000.0, 100.0)), (50.0, 150.0));
        assert!(["", "0", "-1", "x", "inf", "%"].iter().all(|x| near(x).is_err()));
    }

    #[test]
    fn the_share_of_a_rare_move_goes_to_the_others() {
        // Hands: the solve mixes, it plays only what is left out, and the file has nothing that may be played.
        let mut solved = [0.2f32, 0.6, 0.2, 0.0, 1.0, 0.0, 0.3, 0.7, 0.0];
        let file = [0.5, 0.005, 0.495, 0.7, 0.0, 0.3, 0.0, 0.0, 0.0];
        known(&mut solved, &file, 3, 0.01);
        let want = [0.5, 0.0, 0.5, 0.7, 0.0, 0.3, 0.3, 0.7, 0.0];
        assert!(solved.iter().zip(want).all(|(x, y)| (x - y).abs() < 1e-6), "{solved:?}");
    }

    #[test]
    fn a_rule_may_hold_for_some_moves_only_and_leave_a_share() {
        // Fold, call, raise. The file never calls with the first hand and never raises with the second.
        let file = [0.9, 0.0, 0.1, 0.5, 0.5, 0.0];
        let solved = [0.2f32, 0.6, 0.2, 0.1, 0.1, 0.8];
        let play = |only: Only, upto: f64| {
            let mut out = solved;
            let held = [nlhe::Action::Fold, nlhe::Action::Call, nlhe::Action::RaiseTo(400)].map(|a| only.holds(a));
            known_by(&mut out, &file, &held, 0.01, upto);
            out
        };
        for (only, upto, want) in [
            (Only::All, 0.0, [0.5, 0.0, 0.5, 0.5, 0.5, 0.0]),
            (Only::Raises, 0.0, [0.2, 0.6, 0.2, 0.5, 0.5, 0.0]),
            (Only::Rest, 0.0, [0.5, 0.0, 0.5, 0.1, 0.1, 0.8]),
            (Only::All, 0.1, [0.45, 0.1, 0.45, 0.45, 0.45, 0.1]),
            (Only::Raises, 0.1, [0.2, 0.6, 0.2, 0.45, 0.45, 0.1]),
            (Only::All, 1.0, [0.2, 0.6, 0.2, 0.1, 0.1, 0.8]),
        ] {
            let out = play(only, upto);
            assert!(out.iter().zip(want).all(|(x, y)| (x - y).abs() < 1e-6), "{only:?} {upto}: {out:?}");
        }
    }

    #[test]
    fn the_quick_exponents_are_right() {
        let x: Vec<f64> = (0..4000).map(|i| -0.17 * i as f64).chain([0.0, -1e-9, -699.9, -800.0, f64::NEG_INFINITY]).collect();
        let mut y = x.clone();
        exps(&mut y);
        for (x, y) in x.iter().zip(y) {
            let want = if *x < -700.0 { 0.0 } else { x.exp() };
            assert!((y - want).abs() <= 1e-9 * want, "e^{x}: {y} for {want}");
        }
    }

    /// A river with a pot of 100 and 150 behind, about every `every`th hand for each player, and a made-up file for it.
    fn river(every: usize) -> (Game, Vec<Vec<f64>>) {
        let cards = |x: &str| x.split(' ').map(|c| subgame::cards::parse_card(c).unwrap()).collect::<Vec<_>>();
        let board = cards("Ks 9h 6d 4c 2s");
        let deck = subgame::cards::deck_left(&board);
        let mut dice = Rng::new(7);
        let mut unit = || (dice.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
        let ranges = [0, 1].map(|p| {
            let pairs = (0..deck.len()).flat_map(|a| (0..a).map(move |b| (a, b)));
            let some: Vec<Combo> = pairs.map(|(a, b)| Combo::new(deck[a], deck[b]).unwrap()).skip(p).step_by(every).collect();
            some.into_iter().map(|c| (c, 0.1 + 0.9 * unit())).collect()
        });
        let sizes = || BetSizes { bets: vec![0.5, 1.0], raises: vec![1.0], allin: true };
        let spot = Spot {
            id: "test".into(),
            street: subgame::Street::River,
            board,
            pot: 100.0,
            stacks: [150.0, 150.0],
            max_raises: 2,
            sizes: std::array::from_fn(|_| sizes()),
            river_sizes: None,
            ranges,
            expected: vec![],
            sha256: String::new(),
        };
        let game = Game::new(spot).unwrap();
        let rows = |node: &subgame::Node| {
            let k = node.actions().len();
            let mut rows: Vec<f64> = (0..node.player().map_or(0, |p| game.n(p) * k)).map(|_| unit().powi(3)).collect();
            rows.chunks_exact_mut(k.max(1)).for_each(|r| raise_to(r, 0.0));
            rows
        };
        let file = game.tree.nodes.iter().map(rows).collect();
        (game, file)
    }

    /// What player `me` wins with one hand against one other from a node on if both play `file`.
    fn one(game: &Game, file: &[Vec<f64>], me: usize, id: usize, hands: [usize; 2]) -> f64 {
        let node = &game.tree.nodes[id];
        let NodeKind::Decision { player, children, .. } = &node.kind else {
            let mut reach = vec![0.0; game.n(1 - me)];
            reach[hands[1 - me]] = 1.0;
            return game.terminal_values_naive(node, me, &reach)[hands[me]];
        };
        let k = children.len();
        children.iter().enumerate().map(|(a, &child)| file[id][hands[*player] * k + a] * one(game, file, me, child, hands)).sum()
    }

    #[test]
    fn a_step_weighs_each_move_by_what_it_wins_against_the_file() {
        let (game, file) = river(97);
        for me in [0, 1] {
            let played = step(&game, file.clone(), me, 20.0, 0.01).strategy.probs;
            for (id, node) in game.tree.nodes.iter().enumerate().filter(|x| x.1.player() == Some(me)) {
                // The other player's chance to have come here with each hand.
                let mut reach = game.weights[1 - me].clone();
                let mut at = 0;
                while at != id {
                    let up = &game.tree.nodes[at];
                    let a = up.children().iter().rposition(|&c| c <= id).unwrap();
                    if up.player() == Some(1 - me) {
                        reach.iter_mut().enumerate().for_each(|(h, r)| *r *= file[at][h * up.actions().len() + a]);
                    }
                    at = up.children()[a];
                }
                let k = node.actions().len();
                for h in 0..game.n(me) {
                    let free = |o: usize| !game.combos[me][h].indices().iter().any(|c| game.combos[1 - me][o].indices().contains(c));
                    let all: f64 = (0..reach.len()).filter(|&o| free(o)).map(|o| reach[o]).sum();
                    let worth = |child: usize| {
                        let of = |o: usize| reach[o] * one(&game, &file, me, child, if me == 0 { [h, o] } else { [o, h] });
                        (0..reach.len()).filter(|&o| free(o)).map(of).sum::<f64>() / all
                    };
                    let weights: Vec<f64> = (0..k).map(|a| file[id][h * k + a].max(0.01) * (worth(node.children()[a]) / 20.0).exp()).collect();
                    let sum: f64 = weights.iter().sum();
                    for a in 0..k {
                        assert!((played[id][h * k + a] - weights[a] / sum).abs() < 1e-3, "node {id}, hand {h}, move {a}");
                    }
                }
            }
        }
    }

    fn far(a: &Strategy, b: &Strategy) -> f64 {
        a.probs.iter().flatten().zip(b.probs.iter().flatten()).map(|(x, y)| (x - y).abs()).fold(0.0, f64::max)
    }

    #[test]
    fn a_large_heat_is_the_file_and_a_small_one_the_solve() {
        let (game, file) = river(5);
        let floored = Solver::new(&game, file.clone(), 1.0).average();
        for played in [step(&game, file.clone(), 0, 1e9, 1e-9), solve(&game, file.clone(), 1e9, 1e-9, 50, 1e-6)] {
            assert!(far(&played.strategy, &floored) < 1e-4);
        }
        // A perfect opponent, no prices counted, in shares of the pot. The less leaving the file costs, the less he wins.
        let lost = |s: &Strategy| subgame::exploit::exploitability_share(&game, s, false);
        let solved: Vec<Played> = [50.0, 10.0, 2.0, 0.4].map(|heat| solve(&game, file.clone(), heat, 0.01, 4000, 0.001)).into();
        assert!(solved.iter().all(|p| p.gap <= 0.001), "{:?}", solved.iter().map(|p| (p.iterations, p.gap)).collect::<Vec<_>>());
        let line: Vec<f64> = std::iter::once(&floored).chain(solved.iter().map(|p| &p.strategy)).map(lost).collect();
        assert!(line.windows(2).all(|w| w[1] < w[0]) && line[4] < 0.004, "{line:?}");
        let plain = subgame::solve(&game, &SolveConfig::default());
        assert!(lost(&plain.strategy) <= 0.002);
    }

    /// Two players who can only win by changing nothing: no gap. And one who plays badly has one.
    #[test]
    fn the_gap_counts_the_price() {
        let (game, file) = river(11);
        let solved = solve(&game, file.clone(), 5.0, 0.01, 3000, 1e-4);
        assert!(solved.gap <= 1e-4, "{} after {}", solved.gap, solved.iterations);
        let mut floored = file;
        for (node, rows) in game.tree.nodes.iter().zip(&mut floored).filter(|x| x.0.player().is_some()) {
            rows.chunks_exact_mut(node.actions().len()).for_each(|r| raise_to(r, 0.01));
        }
        let at = |s: &Strategy, heat: f64| gap(&game, &floored, s, heat) / 100.0;
        assert!(at(&Strategy::uniform(&game), 5.0) > 0.05);
        let same = Strategy { probs: floored.clone() };
        assert!(at(&same, 5.0) > 0.05 && at(&same, 1e6) < 1e-4, "leaving is dear, so staying is best");
    }
}

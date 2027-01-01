//! The rest of a river of two players, worked out over every hand of both: what several ways of playing it are worth
//! against somebody whose hands and habits are known. No cards are dealt, so there is no luck in it.
//!
//! Made for one question (`docs/research/runs/search_next/river/TRUTH.md`): does search on the river lose because it guesses the
//! others' hands wrongly? The ways are then the plain file, today's search, and search that is told the truth.
//!
//! **How it is worked out.** Every line of play is followed from the river's start. At the other player's decisions all its
//! moves are taken, each with its chance for every hand. At the seat's decisions each way of playing has its own chances, and
//! asks its own solve where it has one. At the end the hands are compared. The cards of the players who folded are left out,
//! as search leaves them out.
//!
//! **Where a difference comes from** ([`Worked::parts`]). The difference between two ways is the sum over the seat's decisions
//! of: how often the first way gets there, times what its move there is worth more than the other's, if the
//! other way plays on. That is exact, so the parts add up to the difference. Each decision belongs to the oddest bet the other
//! player made on this river before it ([`oddness`]).

use lbr::{card_mask, ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, State};

use crate::cards::{blocked, combo_cards, eval_card, NUM_COMBOS};

/// Somebody at a decision: every move made there, and its chance with each hand.
pub trait Moves: Sync {
    /// The moves of the player to act at `public`, each with its chance for each of `hands`. A hand of weight 0 in `weights`
    /// may be left at 0 everywhere.
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)>;
}

/// [`Moves::moves`] of anybody who answers hand by hand.
pub fn by_hand(hands: &[[Card; 2]], weights: &[f64], ask: &mut dyn FnMut([Card; 2], &mut ActionProbs)) -> Vec<(Action, Vec<f64>)> {
    let mut out: Vec<(Action, Vec<f64>)> = Vec::new();
    let mut probs = ActionProbs::new();
    for (h, &hand) in hands.iter().enumerate() {
        if weights[h] <= 0.0 {
            continue;
        }
        probs.clear();
        ask(hand, &mut probs);
        for &(action, p) in probs.as_slice().iter().filter(|x| x.1 > 0.0) {
            let at = out.iter().position(|x| x.0 == action).unwrap_or_else(|| {
                out.push((action, vec![0.0; hands.len()]));
                out.len() - 1
            });
            out[at].1[h] += p;
        }
    }
    out
}

/// A strategy's moves, asked hand by hand.
pub struct Asked<'a, S: ?Sized>(pub &'a S);

impl<S: Strategy + ?Sized> Moves for Asked<'_, S> {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        by_hand(hands, weights, &mut |hand, out| self.0.action_probs(public, hand, out))
    }
}

/// A strategy's moves with every hand, asked move by move for all hands at once: the same as [`Asked`], and much faster for a file.
pub struct AtOnce<'a, S: ?Sized>(pub &'a S);

impl<S: Strategy + ?Sized> Moves for AtOnce<'_, S> {
    fn moves(&self, public: &PublicState<'_>, hands: &[[Card; 2]], weights: &[f64]) -> Vec<(Action, Vec<f64>)> {
        let (mut out, mut told): (Vec<(Action, Vec<f64>)>, _) = (Vec::new(), vec![0.0; hands.len()]);
        let mut probs = ActionProbs::new();
        for h in 0..hands.len() {
            if weights[h] <= 0.0 || told[h] > 1.0 - 1e-9 {
                continue;
            }
            // This hand makes a move that none before it made.
            probs.clear();
            self.0.action_probs(public, hands[h], &mut probs);
            for &(action, p) in probs.as_slice() {
                if p > 0.0 && out.iter().all(|m| m.0 != action) {
                    let mut all = vec![0.0; hands.len()];
                    self.0.action_prob_for_range(public, action, hands, &mut all);
                    told.iter_mut().zip(&all).for_each(|(t, p)| *t += p);
                    out.push((action, all));
                }
            }
            if (told[h] - 1.0).abs() >= 1e-6 {
                // What it says about one hand isn't what it says about all of them: hand by hand, then.
                return Asked(self.0).moves(public, hands, weights);
            }
        }
        out
    }
}

/// What the seat `me` wins from `state` on, a river of two, with each of `hands` that `ours` gives any chance: summed over the hands of the other, `theirs`, that it can meet, less what it had put in, chips.
/// It plays on as `file` does, the other as `them`. No dice.
pub fn plays_on(hands: &Hands, state: &State, me: usize, file: &dyn Moves, them: &dyn Moves, theirs: &[f64], ours: &[f64]) -> Vec<f64> {
    let Some(seat) = state.current_player() else { return hands.end(state, me, theirs) };
    let public = PublicState::new(state);
    let mut sum = vec![0.0; hands.list.len()];
    for (action, p) in if seat == me { file.moves(&public, &hands.list, ours) } else { them.moves(&public, &hands.list, theirs) } {
        let on = times(if seat == me { ours } else { theirs }, &p);
        if on.iter().all(|&x| x <= 0.0) {
            continue;
        }
        let mut next = state.clone();
        next.apply(action).expect("a legal move");
        if seat == me {
            let won = plays_on(hands, &next, me, file, them, theirs, &on);
            sum.iter_mut().zip(p.iter().zip(won)).for_each(|(s, (p, w))| *s += p * w);
        } else {
            sum.iter_mut().zip(plays_on(hands, &next, me, file, them, &on, ours)).for_each(|(s, w)| *s += w);
        }
    }
    sum
}

/// The hands a full board leaves, by strength.
pub struct Hands {
    pub list: Vec<[Card; 2]>,
    /// Their places in the list of all 1,326 ([`combo_cards`]).
    pub combos: Vec<usize>,
    /// Places in `list`, weakest first, and where each group of equal hands ends.
    order: Vec<usize>,
    ends: Vec<usize>,
}

impl Hands {
    pub fn on(board: &[Card]) -> Hands {
        assert_eq!(board.len(), 5, "a river");
        let mask = card_mask(board);
        let combos: Vec<usize> = (0..NUM_COMBOS).filter(|&c| !blocked(c, mask)).collect();
        let list: Vec<[Card; 2]> = combos.iter().map(|&c| combo_cards(c)).collect();
        let on = board.iter().fold(eval::Hand::new(), |h, &c| h.add(eval_card(c)));
        let rank: Vec<u32> = list.iter().map(|&[a, b]| on.add(eval_card(a)).add(eval_card(b)).eval().value() as u32).collect();
        let mut order: Vec<usize> = (0..list.len()).collect();
        order.sort_by_key(|&h| rank[h]);
        let ends = (1..=order.len()).filter(|&i| i == order.len() || rank[order[i]] != rank[order[i - 1]]).collect();
        Hands { list, combos, order, ends }
    }

    /// For each hand, how much of `reach` it can meet: the hands that share no card with it.
    pub fn meets(&self, reach: &[f64]) -> Vec<f64> {
        let (mut total, mut card) = (0.0, [0.0; 52]);
        for (&[a, b], &x) in self.list.iter().zip(reach) {
            total += x;
            card[a as usize] += x;
            card[b as usize] += x;
        }
        self.list.iter().zip(reach).map(|(&[a, b], &x)| total - card[a as usize] - card[b as usize] + x).collect()
    }

    /// For each hand, how much of `reach` it beats and how much it splits with.
    pub fn against(&self, reach: &[f64]) -> (Vec<f64>, Vec<f64>) {
        let (mut wins, mut ties) = (vec![0.0; self.list.len()], vec![0.0; self.list.len()]);
        let (mut below, mut below_card) = (0.0, [0.0; 52]);
        let mut from = 0;
        for &to in &self.ends {
            let group = &self.order[from..to];
            let (mut same, mut same_card) = (0.0, [0.0; 52]);
            for &h in group {
                let [a, b] = self.list[h].map(|c| c as usize);
                wins[h] = below - below_card[a] - below_card[b];
                same += reach[h];
                same_card[a] += reach[h];
                same_card[b] += reach[h];
            }
            for &h in group {
                let [a, b] = self.list[h].map(|c| c as usize);
                ties[h] = same - same_card[a] - same_card[b] + reach[h];
            }
            below += same;
            for (x, y) in below_card.iter_mut().zip(same_card) {
                *x += y;
            }
            from = to;
        }
        (wins, ties)
    }

    /// At the end of a hand of two: what each hand of the seat `me` wins against `theirs`, summed over those it can meet, less what it had put in.
    pub fn end(&self, state: &State, me: usize, theirs: &[f64]) -> Vec<f64> {
        let (pot, paid) = (state.pot() as f64, state.committed()[me] as f64);
        let meets = self.meets(theirs);
        if state.is_folded(me) {
            return meets.iter().map(|m| -paid * m).collect();
        }
        if (0..state.num_players()).all(|s| s == me || state.is_folded(s)) {
            return meets.iter().map(|m| (pot - paid) * m).collect();
        }
        let (wins, ties) = self.against(theirs);
        let his = (0..state.num_players()).find(|&s| s != me && !state.is_folded(s)).map_or(paid, |him| state.committed()[him] as f64);
        // Where one of them was all in for less, the other gets back what wasn't called.
        let (pot, paid) = if his == paid { (pot, paid) } else { (pot - (his - paid).abs(), paid.min(his)) };
        (0..meets.len()).map(|h| pot * (wins[h] + 0.5 * ties[h]) - paid * meets[h]).collect()
    }
}

/// How odd a bet is: known, near, far.
pub const ODDS: usize = 3;
/// Up to how many times a known size, larger or smaller, a bet still counts as known, and as near.
pub const WITHIN: [f64; 2] = [1.1, 1.5];

/// How odd a bet or raise to `to` is for somebody who would know the sizes `known` there: 0 within 10% of one, 1 within 50%,
/// 2 beyond. A size is what it adds to a call. Moves that aren't bets are never odd.
pub fn oddness(public: &PublicState<'_>, action: Action, known: impl Iterator<Item = Action>) -> usize {
    let Action::RaiseTo(to) = action else { return 0 };
    let call = public.max_bet();
    let more = |to: Chips| to.saturating_sub(call).max(1) as f64;
    let off = |known: Action| match known {
        Action::RaiseTo(x) => Some((more(to) / more(x)).ln().abs().exp()),
        _ => None,
    };
    let off = known.filter_map(off).fold(f64::INFINITY, f64::min);
    WITHIN.iter().filter(|&&w| off > w + 1e-9).count()
}

/// The oddest bet anybody but `me` made before the river, by what `file` knows ([`oddness`]).
pub fn odd_before(start: &State, me: usize, file: &dyn Moves, hands: &Hands) -> usize {
    let mut state = crate::real::rebuild(&crate::real::config(&PublicState::new(start)), &[], start.board());
    let all = vec![1.0; hands.list.len()];
    let mut worst = 0;
    for m in start.history() {
        if m.seat as usize != me && matches!(m.action, Action::RaiseTo(_)) {
            let before = PublicState::new(&state);
            let known = file.moves(&before, &hands.list, &all);
            worst = worst.max(oddness(&before, m.action, known.iter().map(|x| x.0)));
        }
        state.apply(m.action).expect("it was played");
    }
    worst
}

/// One river: who plays what.
pub struct Rest<'a> {
    pub hands: &'a Hands,
    pub me: usize,
    /// The ways to play the seat. The first is the plain file, whose bet sizes are the known ones.
    pub ways: &'a [&'a dyn Moves],
    pub them: &'a dyn Moves,
    /// Pairs of ways whose difference is split into its parts.
    pub pairs: &'a [(usize, usize)],
    /// Lines that come up more rarely than this are played on by the file, in every way: it saves their solves.
    pub rare: f64,
}

/// What came out, in chips a river.
#[derive(Clone, Debug, PartialEq)]
pub struct Worked {
    /// What each way wins from here on, less what the seat had put in.
    pub values: Vec<f64>,
    /// For each pair, the difference by the oddest bet of the other player on this river before the decision.
    pub parts: Vec<[f64; ODDS]>,
    /// For each way, how often the oddest bet of the other player on this river is of each kind.
    pub odd: Vec<[f64; ODDS]>,
    /// The share of play in lines too rare for a solve.
    pub rare: f64,
}

struct Walk<'a> {
    rest: &'a Rest<'a>,
    /// All pairs of hands that can meet, weighted.
    all: f64,
    out: Worked,
}

/// Where the walk is: the other player's chance to get here with each hand, the seat's in each way, and an upper bound of it over
/// all mixtures of the ways.
struct At {
    theirs: Vec<f64>,
    mine: Vec<Vec<f64>>,
    most: Vec<f64>,
    odd: usize,
    /// Every way is the file here.
    file: bool,
}

fn times(a: &[f64], b: &[f64]) -> Vec<f64> {
    a.iter().zip(b).map(|(x, y)| x * y).collect()
}

fn dot(a: &[f64], b: &[f64]) -> f64 {
    a.iter().zip(b).map(|(x, y)| x * y).sum()
}

impl Rest<'_> {
    /// Works out the river that starts at `start`, `mine` and `theirs` the chances of both players' hands there (any scale).
    /// `None` if no two hands can meet.
    pub fn work(&self, start: &State, mine: &[f64], theirs: &[f64]) -> Option<Worked> {
        let all = dot(mine, &self.hands.meets(theirs));
        if all <= 0.0 {
            return None;
        }
        let ways = self.ways.len();
        let mut odd = vec![[0.0; ODDS]; ways];
        odd.iter_mut().for_each(|o| o[0] = 1.0);
        let out = Worked { values: Vec::new(), parts: vec![[0.0; ODDS]; self.pairs.len()], odd, rare: 0.0 };
        let mut walk = Walk { rest: self, all, out };
        let at = At { theirs: theirs.to_vec(), mine: vec![mine.to_vec(); ways], most: mine.to_vec(), odd: 0, file: false };
        let values = walk.go(start, at);
        walk.out.values = values.iter().map(|v| dot(v, mine) / all).collect();
        Some(walk.out)
    }
}

/// An attacker on this river: somebody who knows how the seat plays in one way and answers best with every hand he may hold.
pub struct Attack<'a> {
    pub hands: &'a Hands,
    /// The seat that is attacked.
    pub me: usize,
    pub way: &'a dyn Moves,
    /// The plain file. Its bet sizes are those the attacker tries, beside the pot and all in.
    pub file: &'a dyn Moves,
    /// Lines the seat gets into more rarely than this are played on by the file: it saves their solves.
    pub rare: f64,
    /// More bets that he tries, in shares of the pot.
    pub extra: &'a [f64],
    /// He bets and raises only sizes of this kind. `None`: all of them.
    pub only: Option<Size>,
}

/// How large a bet or raise is beside the pot, a call counted into it.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Size {
    /// Up to a third.
    Tiny,
    /// Up to the pot and a tenth.
    Usual,
    Over,
}

impl Size {
    pub fn of(share: f64) -> Size {
        match share {
            x if x <= 0.34 => Size::Tiny,
            x if x <= 1.1 => Size::Usual,
            _ => Size::Over,
        }
    }

    /// The size of a raise to `to` by the player to act.
    pub fn raise(public: &PublicState<'_>, to: Chips) -> Size {
        let seat = public.current_player().expect("somebody to act");
        let (bet, own) = (public.max_bet(), public.bets()[seat]);
        Size::of(to.saturating_sub(bet) as f64 / (public.pot() + bet - own) as f64)
    }
}

/// Where the seat stands at a decision of its own on the river.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Spot {
    /// First to act.
    Lead,
    /// The other player checked.
    Checked,
    /// It hasn't bet, and faces a bet of this size.
    Facing(Size),
    /// Its bet was raised.
    Raised,
}

impl Spot {
    pub const ALL: [Spot; 6] = [Spot::Lead, Spot::Checked, Spot::Facing(Size::Tiny), Spot::Facing(Size::Usual), Spot::Facing(Size::Over), Spot::Raised];
    /// What they are called in a name (`at=`, [`crate::over`]).
    pub const NAMES: [&'static str; 6] = ["lead", "checked", "tiny", "usual", "over", "raised"];

    pub fn of(public: &PublicState<'_>) -> Spot {
        let seat = public.current_player().expect("somebody to act");
        let (bet, own) = (public.max_bet(), public.bets()[seat]);
        if bet == own {
            let first = public.history().last().is_none_or(|m| m.street != public.street());
            return if first { Spot::Lead } else { Spot::Checked };
        }
        match own {
            0 => Spot::Facing(Size::of(bet as f64 / (public.pot() - bet) as f64)),
            _ => Spot::Raised,
        }
    }
}

impl Attack<'_> {
    /// For each hand of the attacker, what he wins from here on, less what he had put in, against the seat's hands `mine` at the
    /// river's start: summed over the hands he can meet. Hand by hand he takes his best move, so his own range plays no part in it.
    pub fn work(&self, start: &State, mine: &[f64]) -> Vec<f64> {
        self.go(start, mine.to_vec(), mine.iter().sum::<f64>() * self.rare, false)
    }

    /// The moves the attacker may make.
    fn tries(&self, public: &PublicState<'_>) -> Vec<Action> {
        let legal = public.legal_actions();
        let mut out = Vec::new();
        if legal.check {
            out.push(Action::Check);
        } else {
            out.push(Action::Fold);
        }
        if legal.call.is_some() {
            out.push(Action::Call);
        }
        let mut sizes: Vec<Action> = self.file.moves(public, &self.hands.list, &vec![1.0; self.hands.list.len()]).into_iter().map(|m| m.0).collect();
        if let Some(raise) = legal.raise {
            let seat = public.current_player().expect("somebody to act");
            let bet = public.max_bet();
            let pot = bet + public.pot() + (bet - public.bets()[seat]);
            let more = self.extra.iter().map(|s| bet + (s * (pot - bet) as f64).round() as Chips);
            sizes.extend(more.chain([pot]).map(|to| Action::RaiseTo(to.clamp(raise.min_to, raise.max_to))));
            sizes.push(Action::RaiseTo(raise.max_to));
        }
        for a in sizes {
            let Action::RaiseTo(to) = a else { continue };
            if !out.contains(&a) && self.only.is_none_or(|only| Size::raise(public, to) == only) {
                out.push(a);
            }
        }
        out
    }

    fn go(&self, state: &State, mine: Vec<f64>, rare: f64, file: bool) -> Vec<f64> {
        let n = self.hands.list.len();
        let after = |a: Action| {
            let mut next = state.clone();
            next.apply(a).expect("a legal move");
            next
        };
        let Some(seat) = state.current_player() else { return self.end(state, &mine) };
        let public = PublicState::new(state);
        if seat != self.me {
            let mut best = vec![f64::NEG_INFINITY; n];
            for a in self.tries(&public) {
                let v = self.go(&after(a), mine.clone(), rare, file);
                best.iter_mut().zip(v).for_each(|(b, v)| *b = b.max(v));
            }
            return best;
        }
        let file = file || mine.iter().sum::<f64>() < rare;
        let mut sum = vec![0.0; n];
        for (a, p) in if file { self.file } else { self.way }.moves(&public, &self.hands.list, &mine) {
            let mine = times(&mine, &p);
            if mine.iter().any(|&x| x > 0.0) {
                sum.iter_mut().zip(self.go(&after(a), mine, rare, file)).for_each(|(s, v)| *s += v);
            }
        }
        sum
    }

    fn end(&self, state: &State, mine: &[f64]) -> Vec<f64> {
        let him = (0..state.num_players()).find(|&s| s != self.me && !state.is_folded(s));
        let meets = self.hands.meets(mine);
        let pot = state.pot() as f64;
        // Somebody who folded has lost what he put in, and it is the last thing he did here.
        let Some(him) = him else {
            let last = state.history().last().expect("a fold").seat as usize;
            return meets.iter().map(|m| -(state.committed()[last] as f64) * m).collect();
        };
        let paid = state.committed()[him] as f64;
        if state.is_folded(self.me) {
            return meets.iter().map(|m| (pot - paid) * m).collect();
        }
        let (wins, ties) = self.hands.against(mine);
        (0..meets.len()).map(|h| pot * (wins[h] + 0.5 * ties[h]) - paid * meets[h]).collect()
    }
}

impl Walk<'_> {
    /// For each way, what the seat's hands win from here on, against the hands `at.theirs`.
    fn go(&mut self, state: &State, at: At) -> Vec<Vec<f64>> {
        let (ways, hands) = (self.rest.ways.len(), self.rest.hands);
        let Some(seat) = state.current_player() else {
            return vec![self.end(state, &at.theirs); ways];
        };
        let public = PublicState::new(state);
        let mut sum = vec![vec![0.0; hands.list.len()]; ways];
        if seat != self.rest.me {
            let moves = self.rest.them.moves(&public, &hands.list, &at.theirs);
            let known = match moves.iter().any(|m| matches!(m.0, Action::RaiseTo(_))) {
                true => self.rest.ways[0].moves(&public, &hands.list, &vec![1.0; hands.list.len()]),
                false => Vec::new(),
            };
            for (action, p) in moves {
                let theirs = times(&at.theirs, &p);
                if theirs.iter().all(|&x| x <= 0.0) {
                    continue;
                }
                let odd = at.odd.max(oddness(&public, action, known.iter().map(|k| k.0)));
                if odd > at.odd {
                    let meets = hands.meets(&theirs);
                    for (mine, seen) in at.mine.iter().zip(&mut self.out.odd) {
                        let here = dot(mine, &meets) / self.all;
                        seen[at.odd] -= here;
                        seen[odd] += here;
                    }
                }
                let next = At { theirs, mine: at.mine.clone(), most: at.most.clone(), odd, file: at.file };
                let values = self.after(state, action, next);
                for (s, v) in sum.iter_mut().zip(values) {
                    s.iter_mut().zip(v).for_each(|(s, v)| *s += v);
                }
            }
            return sum;
        }
        let share = dot(&at.most, &hands.meets(&at.theirs)) / self.all;
        let file = at.file || share < self.rest.rare;
        if file && !at.file {
            self.out.rare += share;
        }
        let plays: Vec<Vec<(Action, Vec<f64>)>> = match file {
            true => vec![self.rest.ways[0].moves(&public, &hands.list, &at.most); 1],
            false => self.rest.ways.iter().map(|w| w.moves(&public, &hands.list, &at.most)).collect(),
        };
        let nothing = vec![0.0; hands.list.len()];
        let mut actions: Vec<Action> = Vec::new();
        for a in plays.iter().flatten().map(|m| m.0) {
            if !actions.contains(&a) {
                actions.push(a);
            }
        }
        for action in actions {
            let chance = |w: usize| {
                let play = &plays[if file { 0 } else { w }];
                play.iter().find(|m| m.0 == action).map_or(&nothing, |m| &m.1)
            };
            let chances: Vec<&Vec<f64>> = (0..ways).map(chance).collect();
            let top: Vec<f64> = (0..nothing.len()).map(|h| chances.iter().map(|c| c[h]).fold(0.0, f64::max)).collect();
            let most = times(&at.most, &top);
            if most.iter().all(|&x| x <= 0.0) {
                continue;
            }
            let mine = at.mine.iter().zip(&chances).map(|(m, c)| times(m, c)).collect();
            let values = self.after(state, action, At { theirs: at.theirs.clone(), mine, most, odd: at.odd, file });
            for (s, (c, v)) in sum.iter_mut().zip(chances.iter().zip(&values)) {
                s.iter_mut().zip(c.iter().zip(v)).for_each(|(s, (c, v))| *s += c * v);
            }
            if !file {
                for (part, &(x, y)) in self.out.parts.iter_mut().zip(self.rest.pairs) {
                    let gain = |h: usize| at.mine[x][h] * (chances[x][h] - chances[y][h]) * values[y][h];
                    part[at.odd] += (0..nothing.len()).map(gain).sum::<f64>() / self.all;
                }
            }
        }
        sum
    }

    fn after(&mut self, state: &State, action: Action, at: At) -> Vec<Vec<f64>> {
        let mut next = state.clone();
        next.apply(action).expect("a legal move");
        self.go(&next, at)
    }

    /// What each hand of the seat wins at the end of the hand.
    fn end(&self, state: &State, theirs: &[f64]) -> Vec<f64> {
        self.rest.hands.end(state, self.rest.me, theirs)
    }
}

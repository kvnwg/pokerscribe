//! LBR6 at one seat of one hand: the opponents' ranges and the local decision.
//!
//! **Ranges.** Every opponent starts equally likely to hold any two cards LBR6 does not hold.
//! After each of its actions, each hand's weight is multiplied by the probability its
//! strategy gives that action with that hand (Bayes' rule, as `lbr`); hands that share a card
//! with the board are dropped as the board comes. Each opponent's range is updated by its own
//! actions only: the ranges are independent of one another, as Pluribus kept them.
//!
//! **Values** (Lisy and Bowling's Figure 1, extended to a table). For each option (check or
//! call, then each bet from small to large) LBR6 applies it to the hand and lets the players
//! still to answer it do so, in turn: each folds with the probability its strategy gives
//! folding, averaged over its range, and otherwise calls (a raise counts as a call, as in
//! `lbr`); the next player answers knowing what the ones before did. Every pattern of folds
//! and calls is a branch, so with `k` players to answer there are up to `2^k` branches and
//! `2^k - 1` questions to the strategies. A branch ends when the betting round would close,
//! when the next player may check (the hand is then checked down: nobody bets again), or when
//! everyone else has folded. Its value is LBR6's expected chips from the pots (side pots and
//! the rake included) against the ranges still in (each caller's range narrowed to the hands
//! that call), less what LBR6 added. Folding is worth 0.
//!
//! **The choice**: the option of highest value if it is above 0, otherwise fold (or check when
//! checking is free); among equal values, the first of: check or call, then bets from small
//! to large. As in `lbr`, this is a legal way to play, so what LBR6 wins is a lower bound on
//! what a perfect opponent could win.
//!
//! **Approximations** beyond `lbr`'s: in a pot of three or more, the opponents' answers to a
//! bet are independent given the public actions (their hands' shared cards are ignored), and
//! at a showdown so are their hands. With one opponent LBR6 is `lbr`'s rule exactly
//! (`tests/heads_up.rs`).

use std::sync::Arc;

use lbr::{card_mask, combo_cards, ActionProbs, PublicState, Range, Strategy};
use nlhe::{Action, Card, Chips, RaiseRange, Rake, Rng, State, Street, MAX_PLAYERS};

use crate::config::{Bet, Lbr6Config, StreetPolicy};
use crate::showdown::{multiway_receipts, Boards, Sparse, ValuePot};

/// An opponent's strategy, shared between seats and threads.
pub type Shared = Arc<dyn Strategy + Send + Sync>;

/// What LBR6 worked out at one decision.
#[derive(Clone, Debug, PartialEq)]
pub struct Evaluation {
    /// The action taken.
    pub action: Action,
    /// Each option weighed with its value in chips (fold is 0): check or call first, then
    /// the bets from small to large. Empty when the street's policy is not local.
    pub options: Vec<(Action, f64)>,
    /// Opponents still in the hand at the decision.
    pub opponents_in: usize,
    /// Questions asked of the strategies for the options (one per player answering a bet in
    /// each branch).
    pub questions: u64,
}

/// Where a branch's range for a seat comes from.
#[derive(Clone, Copy, Debug, PartialEq)]
enum Src {
    /// Folded, or LBR6 itself.
    Out,
    /// The seat's range at the decision.
    Now,
    /// The hands of the seat's range that answered a bet by calling (an index into the
    /// branch vectors).
    Called(usize),
}

/// One seat of one hand, played by LBR6. A copy plays on from where the hand stands.
#[derive(Clone)]
pub struct Lbr6 {
    config: Arc<Lbr6Config>,
    /// The strategy of the player in each seat (`None` for LBR6's own seat).
    strategies: Vec<Option<Shared>>,
    seat: usize,
    hole: [Card; 2],
    ranges: Vec<Range>,
    rake: Rake,
    rng: Rng,
    /// The boards of the last decision, for the board length they were made for.
    boards: Option<(usize, Arc<Boards>)>,
    /// Observations a strategy gave no probability with any hand of the range (the range
    /// was then left as it was).
    unexplained: u64,
    /// The seat whose lightest hands it forgets after each of its moves, and how much of the
    /// range that may be ([`Lbr6::forgetting`]).
    forgets: Option<(usize, f64)>,
    // Buffers.
    live: Vec<u16>,
    hands: Vec<[Card; 2]>,
    probs: Vec<f64>,
}

/// Per decision: the ranges at the decision, the branch vectors and their board sums.
struct Walk {
    me: usize,
    street: Street,
    /// LBR6's chips in the hand at the decision.
    start: Chips,
    /// Each seat's range now, sparse, and its board sums once worked out.
    now: Vec<Vec<(u16, f64)>>,
    now_sums: Vec<Option<Vec<[f64; 3]>>>,
    /// The ranges of callers, and their board sums once worked out.
    called: Vec<Vec<(u16, f64)>>,
    called_sums: Vec<Option<Vec<[f64; 3]>>>,
    /// The boards counted with two or more opponents (`None`: all).
    which: Option<Vec<u32>>,
    questions: u64,
}

impl Lbr6 {
    /// LBR6 in `seat` holding `hole`, the other seats playing `strategies[seat]` (`None` at
    /// LBR6's own seat; a seat at the table without a strategy is not allowed). Every
    /// opponent starts equally likely to hold any hand without LBR6's cards. `seed` drives
    /// the boards drawn before the flop.
    pub fn new(
        config: Arc<Lbr6Config>,
        strategies: Vec<Option<Shared>>,
        seat: usize,
        hole: [Card; 2],
        seed: u64,
    ) -> Lbr6 {
        let n = strategies.len();
        Lbr6::with_ranges(
            config,
            strategies,
            seat,
            hole,
            vec![Range::uniform(); n],
            seed,
        )
    }

    /// As [`Lbr6::new`], each opponent starting from its entry of `ranges` (less the hands
    /// holding one of LBR6's cards). For play from the middle of a hand.
    pub fn with_ranges(
        config: Arc<Lbr6Config>,
        strategies: Vec<Option<Shared>>,
        seat: usize,
        hole: [Card; 2],
        mut ranges: Vec<Range>,
        seed: u64,
    ) -> Lbr6 {
        let n = strategies.len();
        assert!((2..=MAX_PLAYERS).contains(&n), "2 to 6 seats");
        assert!(
            seat < n && strategies[seat].is_none(),
            "LBR6's seat has no strategy"
        );
        assert_eq!(ranges.len(), n, "one range per seat");
        for (s, strategy) in strategies.iter().enumerate() {
            assert!(s == seat || strategy.is_some(), "seat {s} has no strategy");
        }
        for range in &mut ranges {
            range.remove_cards(card_mask(&hole));
            range.normalize();
        }
        Lbr6 {
            config,
            strategies,
            seat,
            hole,
            ranges,
            rake: Rake::NONE,
            rng: Rng::new(seed),
            boards: None,
            unexplained: 0,
            forgets: None,
            live: Vec::new(),
            hands: Vec::new(),
            probs: Vec::new(),
        }
    }

    /// The same player at a table with `rake`: every value is after the house's chips.
    pub fn with_rake(mut self, rake: Rake) -> Lbr6 {
        self.rake = rake;
        self
    }

    /// The same player, but after each move of `seat` it forgets the lightest hands of its range
    /// that together make up less than `part` of it. LBR as it is defined forgets none; this is
    /// for a strategy that takes long to answer, which is asked about every hand of the range.
    pub fn forgetting(mut self, seat: usize, part: f64) -> Lbr6 {
        assert!((0.0..0.5).contains(&part), "a small part");
        self.forgets = Some((seat, part));
        self
    }

    /// The lightest hands of `seat` that together make up less than `part` of its range go.
    fn forget(&mut self, seat: usize, part: f64) {
        let weights = self.ranges[seat].weights_mut();
        let mut order: Vec<usize> = (0..weights.len()).filter(|&i| weights[i] > 0.0).collect();
        order.sort_by(|&a, &b| weights[a].total_cmp(&weights[b]).then(a.cmp(&b)));
        let mut left = part * order.iter().map(|&i| weights[i]).sum::<f64>();
        for i in order {
            left -= weights[i];
            if left < 0.0 {
                break;
            }
            weights[i] = 0.0;
        }
    }

    /// New random numbers for the boards drawn before the flop (a seed per decision keeps
    /// a match repeatable).
    pub fn reseed(&mut self, seed: u64) {
        self.rng = Rng::new(seed);
    }

    pub fn seat(&self) -> usize {
        self.seat
    }

    pub fn hole(&self) -> [Card; 2] {
        self.hole
    }

    pub fn config(&self) -> &Lbr6Config {
        &self.config
    }

    /// The range LBR6 holds for `seat` (weights, not normalized after every update).
    pub fn range(&self, seat: usize) -> &Range {
        &self.ranges[seat]
    }

    /// Observations no hand of the range could explain.
    pub fn unexplained(&self) -> u64 {
        self.unexplained
    }

    /// Drops the hands of `seat`'s range that the board has made impossible and lists the
    /// rest in `live` and `hands`.
    fn list_live(&mut self, seat: usize, board: &[Card]) {
        let range = &mut self.ranges[seat];
        if range.remove_cards(card_mask(board)) {
            range.normalize();
        }
        self.live.clear();
        self.hands.clear();
        for (i, _) in range.live() {
            self.live.push(i as u16);
            self.hands.push(combo_cards(i));
        }
        self.probs.resize(self.hands.len(), 0.0);
    }

    /// Bayes' rule: the player to act in `state` took `action`. Call it before applying the
    /// action. LBR6's own actions are ignored. If the strategy gives the action no
    /// probability with any hand of the range, the range is left as it was (counted in
    /// [`Lbr6::unexplained`]).
    pub fn observe(&mut self, state: &State, action: Action) {
        let Some(seat) = state.current_player() else {
            return;
        };
        if seat == self.seat {
            return;
        }
        self.list_live(seat, state.board());
        if self.hands.is_empty() {
            return;
        }
        let strategy = self.strategies[seat]
            .clone()
            .expect("an opponent's strategy");
        strategy.action_prob_for_range(
            &PublicState::new(state),
            action,
            &self.hands,
            &mut self.probs,
        );
        let weights = self.ranges[seat].weights_mut();
        let total: f64 = self
            .live
            .iter()
            .zip(&self.probs)
            .map(|(&i, &p)| weights[i as usize] * p)
            .sum();
        if total > 0.0 {
            for (&i, &p) in self.live.iter().zip(&self.probs) {
                weights[i as usize] *= p / total;
            }
            if let Some((_, part)) = self.forgets.filter(|x| x.0 == seat) {
                self.forget(seat, part);
            }
        } else {
            self.unexplained += 1;
        }
    }

    /// The boards for the board as it stands: every way to finish it after the flop, a
    /// sample before it.
    fn prepare_boards(&mut self, board: &[Card]) {
        if self
            .boards
            .as_ref()
            .is_some_and(|(len, _)| *len == board.len())
        {
            return;
        }
        let boards = if board.is_empty() {
            Boards::sampled(
                self.hole,
                board,
                self.config.equity.preflop_boards.max(1),
                &mut self.rng,
            )
        } else {
            Boards::exact(self.hole, board)
        };
        self.boards = Some((board.len(), Arc::new(boards)));
    }

    /// LBR6's action at `state`, where it is LBR6's turn and its street's policy is local.
    pub fn act(&mut self, state: &State) -> Action {
        self.evaluate(state).action
    }

    /// LBR6's action with the value of every option. On a street that is not local it
    /// checks or calls (a played street is the caller's: see `Lbr6Player`).
    pub fn evaluate(&mut self, state: &State) -> Evaluation {
        let me = self.seat;
        assert_eq!(state.current_player(), Some(me), "it is not LBR6's turn");
        let legal = state.legal_actions();
        let passive = if legal.check {
            Action::Check
        } else {
            Action::Call
        };
        let n = state.num_players();
        let opponents_in = (0..n).filter(|&s| s != me && !state.is_folded(s)).count();
        let config = Arc::clone(&self.config);
        let StreetPolicy::Local { bets } = &config.streets[state.street().index()] else {
            return Evaluation {
                action: passive,
                options: Vec::new(),
                opponents_in,
                questions: 0,
            };
        };

        let board: Vec<Card> = state.board().to_vec();
        self.prepare_boards(&board);
        let mut walk = Walk {
            me,
            street: state.street(),
            start: state.committed()[me],
            now: vec![Vec::new(); n],
            now_sums: vec![None; n],
            called: Vec::new(),
            called_sums: Vec::new(),
            which: None,
            questions: 0,
        };
        for s in 0..n {
            if s != me && !state.is_folded(s) {
                self.list_live(s, &board);
                let w = self.ranges[s].weights();
                walk.now[s] = self.live.iter().map(|&i| (i, w[i as usize])).collect();
            }
        }
        if board.len() == 3 {
            if let Some(k) = self.config.equity.flop_boards {
                let total = self.boards.as_ref().expect("boards").1.len();
                if (k as usize) < total {
                    let mut all: Vec<u32> = (0..total as u32).collect();
                    for j in 0..k as usize {
                        let pick = j + self.rng.below((total - j) as u64) as usize;
                        all.swap(j, pick);
                    }
                    all.truncate(k as usize);
                    walk.which = Some(all);
                }
            }
        }

        let mut actions = vec![passive];
        if let Some(range) = legal.raise {
            let mut targets = Vec::new();
            raise_targets(bets, state, me, range, &mut targets);
            actions.extend(targets.into_iter().map(Action::RaiseTo));
        }
        let mut options = Vec::with_capacity(actions.len());
        for &action in &actions {
            let mut next = state.clone();
            next.apply(action).expect("a legal option");
            let mut live = [Src::Out; MAX_PLAYERS];
            for s in 0..n {
                if s != me && !state.is_folded(s) {
                    live[s] = Src::Now;
                }
            }
            let value = self.walk(&mut walk, &next, 1.0, live);
            options.push((action, value));
        }

        let mut best = options[0];
        for &option in &options[1..] {
            if option.1 > best.1 {
                best = option;
            }
        }
        let action = if best.1 > 0.0 {
            best.0
        } else if legal.fold {
            Action::Fold
        } else {
            passive
        };
        Evaluation {
            action,
            options,
            opponents_in,
            questions: walk.questions,
        }
    }

    /// The expected value of a branch reached with probability `prob`, times `prob`.
    fn walk(&mut self, walk: &mut Walk, state: &State, prob: f64, live: [Src; MAX_PLAYERS]) -> f64 {
        if prob <= 0.0 {
            return 0.0;
        }
        let ends = state.is_terminal()
            || state.street() != walk.street
            || state.current_player() == Some(walk.me)
            || state.legal_actions().check;
        if ends {
            return prob * self.leaf(walk, state, &live);
        }
        let p = state.current_player().expect("someone is to act");
        let range: Vec<(u16, f64)> = match live[p] {
            Src::Now => walk.now[p].clone(),
            // A player answers once per branch (only folds and calls follow), so this is a
            // safety net.
            Src::Called(id) => walk.called[id].clone(),
            Src::Out => unreachable!("a folded seat is never to act"),
        };
        self.hands.clear();
        self.hands
            .extend(range.iter().map(|&(i, _)| combo_cards(i as usize)));
        self.probs.resize(self.hands.len(), 0.0);
        let strategy = self.strategies[p].clone().expect("an opponent's strategy");
        strategy.action_prob_for_range(
            &PublicState::new(state),
            Action::Fold,
            &self.hands,
            &mut self.probs,
        );
        walk.questions += 1;
        let (mut total, mut folds) = (0.0, 0.0);
        let mut calls = Vec::with_capacity(range.len());
        for (&(i, w), &q) in range.iter().zip(&self.probs) {
            let q = q.clamp(0.0, 1.0);
            total += w;
            folds += w * q;
            if q < 1.0 {
                calls.push((i, w * (1.0 - q)));
            }
        }
        let fold_p = if total > 0.0 { folds / total } else { 0.0 };
        let mut value = 0.0;
        if fold_p > 0.0 {
            let mut next = state.clone();
            next.apply(Action::Fold)
                .expect("folding is legal facing a bet");
            let mut l = live;
            l[p] = Src::Out;
            value += self.walk(walk, &next, prob * fold_p, l);
        }
        if fold_p < 1.0 {
            let id = walk.called.len();
            walk.called.push(calls);
            walk.called_sums.push(None);
            let mut next = state.clone();
            next.apply(Action::Call)
                .expect("calling is legal facing a bet");
            let mut l = live;
            l[p] = Src::Called(id);
            value += self.walk(walk, &next, prob * (1.0 - fold_p), l);
        }
        value
    }

    /// The value of a branch's end: LBR6's expected chips from the pots, less what it added
    /// since the decision.
    fn leaf(&mut self, walk: &mut Walk, state: &State, live: &[Src; MAX_PLAYERS]) -> f64 {
        let me = walk.me;
        let n = state.num_players();
        let mut committed = [0 as Chips; MAX_PLAYERS];
        committed[..n].copy_from_slice(state.committed());
        if !state.is_terminal() && state.street() == walk.street {
            // The round is still open (the next player may check): the part of the largest
            // bet nobody matched goes back, as the rules engine does when the round closes.
            let bets = state.bets();
            let (mut first, mut second, mut top) = (0, 0, 0);
            for s in 0..n {
                if bets[s] > first {
                    second = first;
                    first = bets[s];
                    top = s;
                } else if bets[s] > second {
                    second = bets[s];
                }
            }
            committed[top] -= first - second;
        }
        let total: Chips = committed[..n].iter().sum();
        let added = committed[me] as f64 - walk.start as f64;
        let mut contenders = 1u8 << me;
        let mut in_showdown = Vec::new();
        for s in 0..n {
            if live[s] != Src::Out {
                contenders |= 1 << s;
                in_showdown.push(s);
            }
        }
        if in_showdown.is_empty() {
            let saw_flop = walk.street != Street::Preflop;
            let rake = self.rake.amount(total, saw_flop);
            return (total - rake) as f64 - added;
        }

        // The pots standing with every player still in, and the rake taken from them.
        let pots = form_pots(&committed[..n], contenders);
        let rake = self.rake.amount(total, true);
        let mut amounts = [0 as Chips; MAX_PLAYERS + 1];
        for (a, p) in amounts.iter_mut().zip(&pots) {
            *a = p.0;
        }
        let mut shares = [0 as Chips; MAX_PLAYERS + 1];
        nlhe::rake::split(rake, &amounts[..pots.len()], &mut shares);
        let value_pots: Vec<ValuePot> = pots
            .iter()
            .zip(shares)
            .map(|(&(amount, eligible), r)| ValuePot {
                net: (amount - r) as f64,
                eligible,
            })
            .collect();

        let boards = &self.boards.as_ref().expect("boards for the decision").1;
        let receipts = if in_showdown.len() == 1 {
            let s = in_showdown[0];
            let eq = boards.equity(source(walk, s, live[s]));
            value_pots
                .iter()
                .filter(|p| p.eligible & (1 << me) != 0)
                .map(|p| {
                    if p.eligible & (1 << s) != 0 {
                        p.net * eq
                    } else {
                        p.net
                    }
                })
                .sum()
        } else {
            let mut sums: Vec<Vec<[f64; 3]>> = Vec::with_capacity(in_showdown.len());
            for &s in &in_showdown {
                let cached = match live[s] {
                    Src::Now => walk.now_sums[s].take(),
                    Src::Called(id) => walk.called_sums[id].take(),
                    Src::Out => None,
                };
                let v = cached.unwrap_or_else(|| {
                    let mut out = Vec::new();
                    boards.sums(source(walk, s, live[s]), walk.which.as_deref(), &mut out);
                    out
                });
                sums.push(v);
            }
            let refs: Vec<&[[f64; 3]]> = sums.iter().map(|v| v.as_slice()).collect();
            let receipts = multiway_receipts(me, &in_showdown, &refs, &value_pots);
            for (&s, v) in in_showdown.iter().zip(sums) {
                match live[s] {
                    Src::Now => walk.now_sums[s] = Some(v),
                    Src::Called(id) => walk.called_sums[id] = Some(v),
                    Src::Out => {}
                }
            }
            receipts
        };
        receipts - added
    }
}

/// The range of seat `s` in a branch.
fn source(walk: &Walk, s: usize, src: Src) -> &Sparse {
    match src {
        Src::Now => &walk.now[s],
        Src::Called(id) => &walk.called[id],
        Src::Out => &[],
    }
}

/// The pots by contribution level, with `contenders` as the seats that can win: each level's
/// chips go to the contenders who paid it, and neighbouring levels with the same contenders
/// are one pot (the rules engine's and the arena's rule). `(chips, eligible)`, main pot
/// first.
pub fn form_pots(committed: &[Chips], contenders: u8) -> Vec<(Chips, u8)> {
    let n = committed.len();
    let mut levels: Vec<Chips> = committed.to_vec();
    levels.sort_unstable();
    levels.dedup();
    let mut out: Vec<(Chips, u8)> = Vec::new();
    let mut previous = 0;
    for &level in &levels {
        if level == 0 {
            continue;
        }
        let mut amount = 0;
        let mut eligible = 0u8;
        for s in 0..n {
            if committed[s] >= level {
                amount += level - previous;
                if contenders & (1 << s) != 0 {
                    eligible |= 1 << s;
                }
            }
        }
        while let Some(&(chips, e)) = out.last() {
            if e != eligible {
                break;
            }
            amount += chips;
            out.pop();
        }
        if amount > 0 {
            out.push((amount, eligible));
        }
        previous = level;
    }
    out
}

/// The amounts to raise to for `bets`, inside the legal range, in rising order, each once.
pub fn raise_targets(
    bets: &[Bet],
    state: &State,
    me: usize,
    range: RaiseRange,
    out: &mut Vec<Chips>,
) {
    out.clear();
    let to_call = (state.max_bet() - state.bets()[me]) as f64;
    let pot_after_call = state.pot() as f64 + to_call;
    let clamp = |to: f64| to.round().clamp(range.min_to as f64, range.max_to as f64) as Chips;
    let unopened = state.street() == Street::Preflop
        && !state
            .history()
            .iter()
            .any(|m| matches!(m.action, Action::RaiseTo(_)));
    for bet in bets {
        let to = match *bet {
            Bet::AllIn => range.max_to,
            Bet::MinRaise => range.min_to,
            Bet::Pot(fraction) => clamp(state.max_bet() as f64 + fraction * pot_after_call),
            Bet::OpenBb(x) => {
                if !unopened {
                    continue;
                }
                clamp(x * state.big_blind() as f64)
            }
            Bet::BetPot(fraction) => {
                if state.street() == Street::Preflop || state.max_bet() > 0 {
                    continue;
                }
                clamp(fraction * pot_after_call)
            }
        };
        out.push(to);
    }
    out.sort_unstable();
    out.dedup();
}

/// The action a strategy plays for `hole` at `state`, drawn with `u` in `[0, 1)`; check or
/// call if it gives none.
pub fn draw_action(strategy: &dyn Strategy, state: &State, hole: [Card; 2], u: f64) -> Action {
    let mut probs = ActionProbs::new();
    strategy.action_probs(&PublicState::new(state), hole, &mut probs);
    probs.sample(u).unwrap_or_else(|| {
        if state.legal_actions().check {
            Action::Check
        } else {
            Action::Call
        }
    })
}

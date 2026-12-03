//! LBR6's values against brute force, in spots where its local choice is the true best
//! response: the river (or the turn checked down), opponents who only fold or call facing a
//! bet and check otherwise, and ranges that share no card (so the independence LBR6 assumes
//! holds exactly). Every option's value must equal the exact expectation, worked out by
//! playing every combination of the opponents' hands, every pattern of folds and calls and
//! every river card through the rules engine, to 1e-9 of the chips at stake.

#![allow(clippy::needless_range_loop)]

mod common;

use std::sync::Arc;

use common::{cards, hand, mix, unit, FoldCall};
use lbr::{ActionProbs, PublicState, Range, Strategy};
use lbr6::{bets_fcpa, Lbr6, Lbr6Config, Shared};
use nlhe::{Action, Card, Chips, Config, Deal, EvalRanker, State};

/// A spot: the table, LBR6's seat and cards, the board (`known` cards face up), the betting
/// up to LBR6's decision, and for each opponent still in, the cards its hand comes from
/// with a weight for each hand.
struct Spot {
    stacks: Vec<Chips>,
    button: usize,
    me: usize,
    hole: [Card; 2],
    board: Vec<Card>,
    history: Vec<Action>,
    /// Per seat: the hands it may hold with their weights (empty: LBR6 or folded).
    ranges: Vec<Vec<([Card; 2], f64)>>,
    strategies: Vec<Option<Arc<FoldCall>>>,
}

const SB: Chips = 60;
const BB: Chips = 120;

/// Every hand of `group` with a weight drawn from `seed` (about a fifth of them 0).
fn weighted(group: &[Card], seed: u64) -> Vec<([Card; 2], f64)> {
    let mut out = Vec::new();
    for i in 0..group.len() {
        for j in i + 1..group.len() {
            let u = unit(mix(seed) ^ (i * 64 + j) as u64);
            let w = if u < 0.2 { 0.0 } else { u };
            out.push(([group[i], group[j]], w));
        }
    }
    out
}

/// The cards not in `used`, in order.
fn free(used: &[Card]) -> Vec<Card> {
    (0..52u8).filter(|c| !used.contains(c)).collect()
}

impl Spot {
    fn n(&self) -> usize {
        self.stacks.len()
    }

    fn config(&self) -> Config {
        Config::new(&self.stacks, SB, BB, 0, self.button).unwrap()
    }

    /// The state with `holes` for the players and `river` as the fifth board card when only
    /// four are known.
    fn state_with(&self, holes: &[[Card; 2]], river: Option<Card>) -> State {
        let mut board = [0 as Card; 5];
        board[..self.board.len()].copy_from_slice(&self.board);
        if self.board.len() == 4 {
            board[4] = river.expect("a river card");
        }
        let deal = Deal::new(holes, board).expect("distinct cards");
        let mut s = State::new(&self.config(), deal).unwrap();
        for &a in &self.history {
            s.apply(a).unwrap();
        }
        s
    }

    /// The state LBR6 decides in: its own cards, and for the others (and a fifth board card
    /// on the turn) the lowest cards not in sight. LBR6 must not look at them.
    fn placeholder(&self) -> State {
        let mut used: Vec<Card> = self.hole.to_vec();
        used.extend(&self.board);
        let spare = free(&used);
        let mut k = 0;
        let holes: Vec<[Card; 2]> = (0..self.n())
            .map(|s| {
                if s == self.me {
                    self.hole
                } else {
                    k += 2;
                    [spare[k - 2], spare[k - 1]]
                }
            })
            .collect();
        let river = (self.board.len() == 4).then(|| spare[k]);
        self.state_with(&holes, river)
    }

    fn lbr6(&self, config: Lbr6Config) -> Lbr6 {
        let strategies: Vec<Option<Shared>> = self
            .strategies
            .iter()
            .map(|s| s.as_ref().map(|s| Arc::clone(s) as Shared))
            .collect();
        let ranges: Vec<Range> = (0..self.n())
            .map(|s| {
                if self.ranges[s].is_empty() {
                    Range::uniform()
                } else {
                    let mut r = Range::empty();
                    for &(h, w) in &self.ranges[s] {
                        r.set(h, w);
                    }
                    r
                }
            })
            .collect();
        Lbr6::with_ranges(Arc::new(config), strategies, self.me, self.hole, ranges, 7)
    }

    /// The exact value of `option` for LBR6: its expected stack at the end less its stack
    /// now, over every hand of the opponents' (independent) ranges and every river.
    fn brute_force(&self, option: Action) -> f64 {
        let seats: Vec<usize> = (0..self.n())
            .filter(|&s| !self.ranges[s].is_empty())
            .collect();
        let totals: Vec<f64> = seats
            .iter()
            .map(|&s| self.ranges[s].iter().map(|x| x.1).sum())
            .collect();
        // Folded players hold cards nobody else can.
        let mut used: Vec<Card> = self.hole.to_vec();
        used.extend(&self.board);
        for r in &self.ranges {
            for (h, _) in r {
                used.extend(h);
            }
        }
        let spare = free(&used);
        let committed_now = self.placeholder().committed()[self.me] as f64;

        let mut value = 0.0;
        let mut pick = vec![0usize; seats.len()];
        loop {
            // One combination of hands.
            let mut weight = 1.0;
            let mut holes = vec![[0 as Card; 2]; self.n()];
            let mut k = 0;
            for s in 0..self.n() {
                if s == self.me {
                    holes[s] = self.hole;
                } else if self.ranges[s].is_empty() {
                    holes[s] = [spare[k], spare[k + 1]];
                    k += 2;
                }
            }
            for (j, &s) in seats.iter().enumerate() {
                let (h, w) = self.ranges[s][pick[j]];
                holes[s] = h;
                weight *= w / totals[j];
            }
            if weight > 0.0 {
                let rivers: Vec<Option<Card>> = if self.board.len() == 5 {
                    vec![None]
                } else {
                    let mut dead: Vec<Card> = holes.iter().flatten().copied().collect();
                    dead.extend(&self.board);
                    free(&dead).into_iter().map(Some).collect()
                };
                let share = weight / rivers.len() as f64;
                for river in rivers {
                    let mut s = self.state_with(&holes, river);
                    s.apply(option).unwrap();
                    value += share * self.play_out(&s, &holes, committed_now);
                }
            }
            // The next combination.
            let mut j = 0;
            loop {
                if j == seats.len() {
                    return value;
                }
                pick[j] += 1;
                if pick[j] < self.ranges[seats[j]].len() {
                    break;
                }
                pick[j] = 0;
                j += 1;
            }
        }
    }

    /// LBR6's stack at the end less its stack at the decision, the opponents answering as
    /// their strategies do with their real hands and everyone checking when they can.
    fn play_out(&self, state: &State, holes: &[[Card; 2]], committed_now: f64) -> f64 {
        if state.is_terminal() {
            let net = state.payouts(&EvalRanker).unwrap()[self.me] as f64;
            return net + committed_now;
        }
        let p = state.current_player().unwrap();
        let legal = state.legal_actions();
        if legal.check {
            let mut next = state.clone();
            next.apply(Action::Check).unwrap();
            return self.play_out(&next, holes, committed_now);
        }
        assert_ne!(p, self.me, "LBR6 never faces a bet after its decision here");
        let strategy = self.strategies[p].as_ref().unwrap();
        let mut probs = ActionProbs::new();
        strategy.action_probs(&PublicState::new(state), holes[p], &mut probs);
        let fold = probs.prob(Action::Fold);
        let mut value = 0.0;
        for (action, chance) in [(Action::Fold, fold), (Action::Call, 1.0 - fold)] {
            if chance > 0.0 {
                let mut next = state.clone();
                next.apply(action).unwrap();
                value += chance * self.play_out(&next, holes, committed_now);
            }
        }
        value
    }

    /// Checks every option of LBR6's evaluation against brute force (all options, or only
    /// check or call with `passive_only`) and that its choice is the best of them.
    fn check(&self, passive_only: bool) {
        let mut lbr6 = self.lbr6(Lbr6Config::local_from(&bets_fcpa(), 0));
        let state = self.placeholder();
        let e = lbr6.evaluate(&state);
        assert!(e.options.len() >= 2, "a bet to weigh");
        let scale = self.stacks.iter().copied().max().unwrap() as f64;
        for (k, &(action, got)) in e.options.iter().enumerate() {
            if passive_only && k > 0 {
                break;
            }
            let want = self.brute_force(action);
            assert!(
                (got - want).abs() <= 1e-9 * scale,
                "{action:?}: LBR6 {got}, exact {want}"
            );
        }
        if !passive_only {
            let best = e
                .options
                .iter()
                .fold(e.options[0], |b, &o| if o.1 > b.1 { o } else { b });
            let legal = state.legal_actions();
            let want = if best.1 > 0.0 {
                best.0
            } else if legal.fold {
                Action::Fold
            } else {
                Action::Check
            };
            assert_eq!(e.action, want);
        }
    }
}

fn fold_call(salt: u64, scale: f64) -> Option<Arc<FoldCall>> {
    Some(Arc::new(FoldCall { salt, scale }))
}

/// Preflop: everyone calls the big blind and the big blind checks; then everyone checks on
/// the flop and the turn (and the river up to `river` actions).
fn limped(n: usize, button: usize, river: &[Action], streets_checked: usize) -> Vec<Action> {
    let mut h = Vec::new();
    // Preflop: n - 1 calls (the small blind completes), then the big blind checks.
    if n == 2 {
        h.push(Action::Call);
        h.push(Action::Check);
    } else {
        for _ in 0..n - 1 {
            h.push(Action::Call);
        }
        h.push(Action::Check);
    }
    let _ = button;
    for _ in 0..streets_checked {
        for _ in 0..n {
            h.push(Action::Check);
        }
    }
    h.extend_from_slice(river);
    h
}

#[test]
fn heads_up_river_last_to_act() {
    let hole = hand("Ah Td");
    let board = cards("Kh 9h 4c 2s Ts");
    let mut used = hole.to_vec();
    used.extend(&board);
    let spot = Spot {
        stacks: vec![12_000, 9_000],
        button: 0,
        me: 0,
        hole,
        board,
        // Heads-up the button is the small blind: it calls, the big blind checks; after the
        // flop the big blind acts first.
        history: limped(2, 0, &[Action::Check], 2),
        ranges: vec![vec![], weighted(&free(&used), 11)],
        strategies: vec![None, fold_call(1, 1.0)],
    };
    spot.check(false);
}

#[test]
fn three_players_river_with_side_pots() {
    // LBR6 on the button acts last after the flop; the blinds have 3,000 and 6,000. Jack-ten
    // ties with the second opponent's.
    let hole = hand("Js Ts");
    let board = cards("Qh 8c 5d 5s Jc");
    let spot = Spot {
        stacks: vec![12_000, 3_000, 6_000],
        button: 0,
        me: 0,
        hole,
        board,
        history: limped(3, 0, &[Action::Check, Action::Check], 2),
        ranges: vec![
            vec![],
            weighted(&cards("Ac Ad Kc Kd 9c 9d 7h 6h"), 21),
            weighted(&cards("As Ah Ks Kh Jd Td 8h 8d"), 22),
        ],
        strategies: vec![None, fold_call(2, 1.0), fold_call(3, 1.0)],
    };
    spot.check(false);
}

#[test]
fn four_players_river_facing_a_bet_in_the_middle() {
    // Button 0, blinds 1 and 2, seat 3 first before the flop. LBR6 is the big blind (seat
    // 2): after the flop seat 1 acts first and bets the river; LBR6 answers with seats 3 and
    // 0 still to act behind it.
    let hole = hand("Jh Th");
    let board = cards("9h 8h 2c 3d Kc");
    let river = vec![Action::RaiseTo(240)];
    let spot = Spot {
        stacks: vec![12_000, 9_000, 12_000, 4_200],
        button: 0,
        me: 2,
        hole,
        board,
        history: limped(4, 0, &river, 2),
        ranges: vec![
            weighted(&cards("As Ks Qs Js 7c 6c 5c"), 31),
            weighted(&cards("Ad Kd Qd Jd 7d 6d 5h"), 32),
            vec![],
            weighted(&cards("Ac Qc Jc Tc 9c 7s 6s"), 33),
        ],
        strategies: vec![
            fold_call(4, 1.0),
            fold_call(5, 1.0),
            None,
            fold_call(6, 1.0),
        ],
    };
    spot.check(false);
}

#[test]
fn five_players_river_first_to_act() {
    // LBR6 is the small blind (seat 1), first to act after the flop, with four players
    // behind it.
    let hole = hand("Ac Kc");
    let board = cards("Kd 7s 7c 3h 2d");
    let spot = Spot {
        stacks: vec![12_000, 12_000, 6_000, 12_000, 2_400],
        button: 0,
        me: 1,
        hole,
        board,
        history: limped(5, 0, &[], 2),
        ranges: vec![
            weighted(&cards("As Ah Qs Qh Js"), 41),
            vec![],
            weighted(&cards("Kh Ks 9s 9h 8s"), 42),
            weighted(&cards("Ad Qd Jd Td 9d"), 43),
            weighted(&cards("7d 7h 6s 5s 4s"), 44),
        ],
        strategies: vec![
            fold_call(7, 1.0),
            None,
            fold_call(8, 1.0),
            fold_call(9, 1.0),
            fold_call(10, 1.0),
        ],
    };
    spot.check(false);
}

#[test]
fn heads_up_turn_checked_down() {
    // LBR6 in the big blind acts first after the flop; the hand is checked down after the
    // turn's betting, over every river.
    let hole = hand("8s 7s");
    let board = cards("9s 6d 2s Kh");
    let mut used = hole.to_vec();
    used.extend(&board);
    let spot = Spot {
        stacks: vec![12_000, 12_000],
        button: 0,
        me: 1,
        hole,
        board,
        history: limped(2, 0, &[], 1),
        ranges: vec![weighted(&free(&used), 51), vec![]],
        strategies: vec![fold_call(11, 1.0), None],
    };
    spot.check(false);
}

#[test]
fn three_players_turn_board_by_board() {
    // Two opponents on the turn: LBR6's showdown values multiply the opponents' chances
    // board by board. With opponents who never fold every option is exact; with folds the
    // check is (LBR6 ignores a folded hand's cards, the approximation it states).
    let hole = hand("Td 9d");
    let board = cards("Jd 8c 2d Qs");
    for (scale, passive_only) in [(0.0, false), (1.0, true)] {
        let spot = Spot {
            stacks: vec![12_000, 3_000, 6_000],
            button: 0,
            me: 0,
            hole,
            board: board.clone(),
            history: limped(3, 0, &[Action::Check, Action::Check], 1),
            ranges: vec![
                vec![],
                weighted(&cards("Ac Ad Kc Kd 7h 6h"), 61),
                weighted(&cards("As Ah Qc Qd Th 3c"), 62),
            ],
            strategies: vec![None, fold_call(12, scale), fold_call(13, scale)],
        };
        spot.check(passive_only);
    }
}

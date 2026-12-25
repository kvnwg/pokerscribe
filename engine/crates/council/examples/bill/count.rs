//! The bill of one hand: what each player won more in it because our council played and not our file, on average exactly right, whoever the
//! players are (`docs/research/runs/council/cheaper_safety/README.md`).
//!
//! Nobody sees our cards, so one course of a hand is asked of all the cards we could have held. With `c(h)` and `f(h)` the chances that our own moves
//! in it are those of the council and of the file with the cards `h`, and `u(h)` what the player then wins:
//!
//! ```text
//! bill = sum over h of (c(h) - f(h)) u(h) / sum over h of c(h)
//! ```
//!
//! Its mean over the courses that the council's play leads to is the council's worth to the player less the file's. To calm it, a guess of what each
//! of our moves is worth to the player is taken out at each decision and its mean put back in; the guess may be wrong, that only costs calm. A line
//! that the council never plays and the file does is the one place where the guess itself counts.
//! Only what the whole table has seen at the end of the hand is used: the moves, the board and the cards turned up.

use arena::equity::{all_in_runout, Pots};
use council::cards::{mask, Starts, HANDS};
use council::dice::{mix, Dice};
use council::rule::moves;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State};

const SEATS: usize = 6;
/// Boards drawn for a guess before the river, and for an all-in without the rest of its cards.
const BOARDS: usize = 24;

/// One of our decisions.
pub struct Decision {
    /// Moves of the hand before it.
    pub index: usize,
    pub at: State,
    pub did: Action,
    /// Whether the council plays any of the hands we may hold otherwise than the file.
    pub differs: bool,
    /// The council's chances less the file's with the cards we hold: fold, check or call, raise.
    pub mine: [f64; 3],
    /// Half the sum of the differences by move, sizes counted: the chance that the council changed our move here.
    pub changed: f64,
    /// The same over all hands we may hold.
    pub range: f64,
    acts: Vec<Action>,
    ours: Vec<Vec<f64>>,
    file: Vec<Vec<f64>>,
}

/// The bills if the council played only from decision `from` on, by seat, in big blinds.
pub struct Bill {
    pub from: usize,
    /// Without the guesses.
    pub raw: [f64; SEATS],
    pub calm: [f64; SEATS],
    /// 1 less the file's chance of our moves over the council's: its mean is the file's chance of courses that the council never takes.
    pub lines: f64,
}

fn class(a: Action) -> usize {
    match a {
        Action::Fold => 0,
        Action::Check | Action::Call => 1,
        Action::RaiseTo(_) => 2,
    }
}

fn rank(hole: [Card; 2], board: &[Card]) -> u32 {
    let cards = hole.iter().chain(board);
    let add = |h: eval::Hand, &c: &Card| h.add(eval::Card::from_index(c).expect("a card"));
    cards.fold(eval::Hand::new(), add).eval7().value() as u32
}

/// Our decisions in the hand that ended at `end`. `free` are the hands we may have held for all anybody knows.
pub fn decisions(end: &State, us: usize, council: &dyn Strategy, file: &dyn Strategy, free: &[bool]) -> Vec<Decision> {
    let hands = &Starts::get().hands;
    let config = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), end.ante(), end.button()).expect("a table");
    let mut at = State::new(&config, *end.deal()).expect("the same cards");
    let mut reach = vec![1.0; HANDS];
    let me = Starts::get().at(end.hole_cards(us));
    let mut out = vec![];
    for (index, m) in end.history().iter().enumerate() {
        if m.seat as usize == us {
            let public = PublicState::new(&at);
            let mut acts = moves(&at);
            let mut probs = ActionProbs::new();
            for k in 0..40 {
                let hand = hands[(k * 331 + 17) % HANDS];
                if mask(&hand) & mask(at.board()) == 0 {
                    probs.clear();
                    file.action_probs(&public, hand, &mut probs);
                    probs.as_slice().iter().for_each(|x| if !acts.contains(&x.0) { acts.push(x.0) });
                }
            }
            if !acts.contains(&m.action) {
                acts.push(m.action);
            }
            let ask = |who: &dyn Strategy| -> Vec<Vec<f64>> {
                let one = |&a: &Action| {
                    let mut out = vec![0.0; HANDS];
                    who.action_prob_for_range(&public, a, hands, &mut out);
                    out
                };
                acts.iter().map(one).collect()
            };
            let (ours, theirs) = (ask(council), ask(file));
            let apart = |h: usize| 0.5 * ours.iter().zip(&theirs).map(|(c, f)| (c[h] - f[h]).abs()).sum::<f64>();
            let (mut sum, mut all) = (0.0, 0.0);
            for h in (0..HANDS).filter(|&h| free[h]) {
                sum += reach[h] * apart(h);
                all += reach[h];
            }
            let mut mine = [0.0; 3];
            acts.iter().enumerate().for_each(|(a, &x)| mine[class(x)] += ours[a][me] - theirs[a][me]);
            let did = acts.iter().position(|&a| a == m.action).expect("it is there");
            reach.iter_mut().zip(&ours[did]).for_each(|(r, c)| *r *= c);
            let range = if all > 0.0 { sum / all } else { 0.0 };
            out.push(Decision { index, at: at.clone(), did: m.action, differs: range > 1e-9, mine, changed: apart(me), range, acts, ours, file: theirs });
        }
        at.apply(m.action).expect("a legal move");
    }
    out
}

/// The hands that share no card with cards that were turned up or with the board, run-outs aside.
pub fn free(end: &State, us: usize) -> Vec<bool> {
    let shown = end.active_mask().count_ones() >= 2;
    let turned = (0..end.num_players()).filter(|&p| p != us && shown && !end.is_folded(p));
    let board = all_in_runout(end).map_or(end.board(), |known| &end.board()[..known]);
    let dead = turned.fold(mask(board), |x, p| x | mask(&end.hole_cards(p)));
    Starts::get().hands.iter().map(|h| dead & mask(h) == 0).collect()
}

/// What `p` wins in the end with each of our hands, in chips.
fn worth(end: &State, us: usize, free: &[bool], seed: u64) -> Vec<[f64; SEATS]> {
    let hands = &Starts::get().hands;
    let n = end.num_players();
    let pots = Pots::of(end);
    let committed = end.committed();
    let net = |won: [u32; SEATS]| -> [f64; SEATS] { std::array::from_fn(|p| if p < n { won[p] as f64 - committed[p] as f64 } else { 0.0 }) };
    let live = end.active_mask().count_ones();
    if live < 2 || end.is_folded(us) {
        // Our cards don't count any more. All-in equity in place of the run-outs, as everywhere.
        let one = arena::all_in_equity(end, Some((2000, seed))).unwrap_or_else(|| {
            let x = end.payouts(&nlhe::EvalRanker).expect("the hand is over");
            std::array::from_fn(|p| x[p] as f64)
        });
        return vec![one; HANDS];
    }
    let known = all_in_runout(end).unwrap_or(5);
    let others: Vec<usize> = (0..n).filter(|&p| p != us && !end.is_folded(p)).collect();
    let base = others.iter().fold(mask(&end.deal().board[..known]), |x, &p| x | mask(&end.hole_cards(p)));
    let boards = if known == 5 { 1 } else { 4 * BOARDS };
    let mut dice = Dice::new(mix(seed, 5));
    let mut sum = vec![[0.0; SEATS]; HANDS];
    let mut count = vec![0.0; HANDS];
    for _ in 0..boards {
        let (mut board, mut used) = (end.deal().board, base);
        board[known..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let drawn = mask(&board[known..]);
        let mut ranks = [0u32; nlhe::MAX_PLAYERS];
        others.iter().for_each(|&p| ranks[p] = rank(end.hole_cards(p), &board));
        for h in (0..HANDS).filter(|&h| free[h] && drawn & mask(&hands[h]) == 0) {
            ranks[us] = rank(hands[h], &board);
            let won = pots.winnings(&ranks);
            let won = net(std::array::from_fn(|p| won[p]));
            (0..n).for_each(|p| sum[h][p] += won[p]);
            count[h] += 1.0;
        }
    }
    sum.iter_mut().zip(count).filter(|x| x.1 > 0.0).for_each(|(x, n)| x.iter_mut().for_each(|x| *x /= n));
    sum
}

/// The share of a pot that `p` takes from each of our hands on the board of `s`, with all it may hold by `weights` and with the better half of them.
fn shares(board: &[Card], weights: &[f64], seed: u64) -> [Vec<f64>; 2] {
    let hands = &Starts::get().hands;
    let boards = if board.len() == 5 { 1 } else { BOARDS };
    let mut dice = Dice::new(mix(seed, 9));
    let known = mask(board);
    let mut place = vec![0.0; HANDS];
    let mut ranks: Vec<Vec<u32>> = vec![];
    for _ in 0..boards {
        let (mut full, mut used) = ([0; 5], known);
        full[..board.len()].copy_from_slice(board);
        full[board.len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let ranks_: Vec<u32> = hands.iter().map(|h| if used & mask(h) == 0 { rank(*h, &full) } else { 0 }).collect();
        ranks.push(ranks_);
    }
    // The shares against a set of weights: sorted once for each board.
    let against = |w: &[f64]| -> Vec<f64> {
        let (mut sum, mut count) = (vec![0.0; HANDS], vec![0.0; HANDS]);
        for r in &ranks {
            let mut order: Vec<usize> = (0..HANDS).filter(|&h| r[h] > 0).collect();
            order.sort_unstable_by_key(|&h| r[h]);
            let total: f64 = order.iter().map(|&h| w[h]).sum();
            if total <= 0.0 {
                continue;
            }
            let (mut below, mut i) = (0.0, 0);
            while i < order.len() {
                let mut j = i;
                let mut same = 0.0;
                while j < order.len() && r[order[j]] == r[order[i]] {
                    same += w[order[j]];
                    j += 1;
                }
                let better = (total - below - 0.5 * same) / total;
                for &h in &order[i..j] {
                    sum[h] += better;
                    count[h] += 1.0;
                }
                below += same;
                i = j;
            }
        }
        sum.iter().zip(count).map(|(s, n)| if n > 0.0 { s / n } else { 0.5 }).collect()
    };
    let uniform: Vec<f64> = hands.iter().map(|h| (known & mask(h) == 0) as u8 as f64).collect();
    let beaten = against(&uniform);
    place.iter_mut().zip(&beaten).for_each(|(p, b)| *p = 1.0 - b);
    let mut order: Vec<usize> = (0..HANDS).filter(|&h| weights[h] > 0.0).collect();
    order.sort_by(|&a, &b| place[b].total_cmp(&place[a]));
    let half = 0.5 * order.iter().map(|&h| weights[h]).sum::<f64>();
    let (mut top, mut sum) = (vec![0.0; HANDS], 0.0);
    for h in order {
        if sum >= half {
            break;
        }
        top[h] = weights[h];
        sum += weights[h];
    }
    [against(weights), against(&top)]
}

/// A guess of what `p` wins, in chips, after our move `a` at `at` with each hand.
fn guess(at: &State, us: usize, p: usize, a: Action, share: &[Vec<f64>; 2]) -> Vec<f64> {
    let live = (0..at.num_players()).filter(|&q| q != us && !at.is_folded(q)).count() as f64;
    let (pot, his) = (at.pot() as f64, at.committed()[p] as f64);
    // Of several, `p` takes an equal part of what we don't take.
    let part = |x: f64| (1.0 - (1.0 - x).powf(live)) / live;
    let owed = (at.max_bet() - at.bets()[us]) as f64;
    match a {
        Action::Fold => vec![pot / live - his; HANDS],
        Action::Check => share[0].iter().map(|&x| part(x) * pot - his).collect(),
        Action::Call => share[0].iter().map(|&x| part(x) * (pot + owed) - his).collect(),
        Action::RaiseTo(to) => {
            let costs = to.saturating_sub(at.bets()[p]) as f64;
            let costs = costs.min(at.stacks()[p] as f64);
            let more = to.saturating_sub(at.max_bet()) as f64;
            let after = pot + (to - at.bets()[us]) as f64;
            let folds = (more / (pot + owed + more)).min(0.9);
            share[1].iter().map(|&x| folds * -his + (1.0 - folds) * (part(x) * (after + costs) - his - costs)).collect()
        }
    }
}

/// The bills of the hand, for the council from each of our decisions on that makes a difference.
pub fn bills(end: &State, us: usize, ours: &[Decision], free: &[bool], file: &dyn Strategy, seed: u64) -> Vec<Bill> {
    if ours.iter().all(|x| !x.differs) {
        return vec![];
    }
    let (n, bb) = (end.num_players(), end.big_blind() as f64);
    let first = ours.iter().position(|x| x.differs).expect("one differs");
    let last = ours.iter().rposition(|x| x.differs).expect("one differs");
    let worth = worth(end, us, free, seed);
    // What everybody may hold at each of our decisions: as the file would act, but everything stays possible.
    let hands = &Starts::get().hands;
    let config = Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), end.ante(), end.button()).expect("a table");
    let mut at = State::new(&config, *end.deal()).expect("the same cards");
    let mut held = vec![vec![1.0f64; HANDS]; n];
    let mut folded = vec![usize::MAX; n];
    let mut guessed: Vec<Vec<Option<[Vec<f64>; 2]>>> = vec![];
    for (index, m) in end.history().iter().enumerate() {
        let p = m.seat as usize;
        if index > ours[ours.len() - 1].index && m.action != Action::Fold {
            // nothing more is asked
        } else if p == us {
            let place = guessed.len();
            let need = place >= first;
            let of = |q: usize| {
                (need && q != us && !at.is_folded(q)).then(|| {
                    let dead = mask(at.board());
                    let w: Vec<f64> = held[q].iter().zip(hands).map(|(w, h)| if dead & mask(h) == 0 { *w } else { 0.0 }).collect();
                    shares(at.board(), &w, mix(seed, index as u64))
                })
            };
            guessed.push((0..n).map(of).collect());
        } else if m.action != Action::Fold {
            let public = PublicState::new(&at);
            let mut chance = vec![0.0; HANDS];
            let mut one = vec![0.0; HANDS];
            let kinds: &[Action] = match m.action {
                Action::Check => &[Action::Check],
                Action::Call => &[Action::Call],
                _ if at.max_bet() > at.bets()[p] => &[Action::Fold, Action::Call],
                _ => &[Action::Check],
            };
            for &a in kinds {
                file.action_prob_for_range(&public, a, hands, &mut one);
                chance.iter_mut().zip(&one).for_each(|(s, x)| *s += x);
            }
            let raised = matches!(m.action, Action::RaiseTo(_));
            held[p].iter_mut().zip(chance).for_each(|(w, x)| *w *= (if raised { 1.0 - x } else { x }).max(0.1));
        }
        if m.action == Action::Fold {
            folded[p] = index;
        }
        at.apply(m.action).expect("a legal move");
    }
    let mut out = vec![];
    for from in first..=last {
        if from > first && !ours[from - 1].differs {
            continue; // the same as from the decision before
        }
        let mut start: Vec<f64> = free.iter().map(|&x| x as u8 as f64).collect();
        for d in &ours[..from] {
            let did = d.acts.iter().position(|&a| a == d.did).expect("it is there");
            start.iter_mut().zip(&d.file[did]).for_each(|(r, x)| *r *= x);
        }
        if start.iter().sum::<f64>() <= 0.0 {
            continue; // the file never comes here
        }
        let mut bill = Bill { from, raw: [0.0; SEATS], calm: [0.0; SEATS], lines: 0.0 };
        let (mut c, mut f) = (start.clone(), start.clone());
        for d in &ours[from..] {
            let did = d.acts.iter().position(|&a| a == d.did).expect("it is there");
            c.iter_mut().zip(&d.ours[did]).for_each(|(r, x)| *r *= x);
            f.iter_mut().zip(&d.file[did]).for_each(|(r, x)| *r *= x);
        }
        bill.lines = 1.0 - f.iter().sum::<f64>() / c.iter().sum::<f64>();
        for p in (0..n).filter(|&p| p != us) {
            let mine = ours[from..].iter().enumerate().take_while(|x| x.1.index < folded[p]);
            let (mut c, mut f) = (start.clone(), start.clone());
            let mut calm = 0.0;
            for (k, d) in mine {
                let share = guessed[from + k][p].as_ref().expect("still in");
                let before: f64 = c.iter().sum();
                let did = d.acts.iter().position(|&a| a == d.did).expect("it is there");
                let mut mean = 0.0;
                let mut own = vec![];
                for (a, &act) in d.acts.iter().enumerate() {
                    let value = guess(&d.at, us, p, act, share);
                    mean += (0..HANDS).map(|h| (c[h] * d.ours[a][h] - f[h] * d.file[a][h]) * value[h]).sum::<f64>();
                    if a == did {
                        own = value;
                    }
                }
                c.iter_mut().zip(&d.ours[did]).for_each(|(r, x)| *r *= x);
                f.iter_mut().zip(&d.file[did]).for_each(|(r, x)| *r *= x);
                let after: f64 = c.iter().sum();
                if after <= 0.0 {
                    break;
                }
                calm += mean / before - (0..HANDS).map(|h| (c[h] - f[h]) * own[h]).sum::<f64>() / after;
            }
            let all: f64 = c.iter().sum();
            if all <= 0.0 {
                continue;
            }
            let raw = (0..HANDS).map(|h| (c[h] - f[h]) * worth[h][p]).sum::<f64>() / all;
            bill.raw[p] = raw / bb;
            bill.calm[p] = (raw + calm) / bb;
        }
        out.push(bill);
    }
    out
}

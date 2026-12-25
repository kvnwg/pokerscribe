//! `exam::forks`: the sum over the forks is what the bot wins more than its plain file.

use std::sync::Arc;

use cfr::{Game, Node};
use exam::forks::{Arm, Five, Job, Sums};
use exam::Kind;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};
use toygames::{Kuhn, Leduc};

/// Made-up chances for each move at a decision, by who plays.
fn mix_of(who: u64, key: u64, moves: usize) -> Vec<f64> {
    let mut rng = nlhe::Rng::new(arena::mix(who, key));
    let raw: Vec<f64> = (0..moves).map(|_| ((rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64).powi(3)).collect();
    raw.iter().map(|x| x / raw.iter().sum::<f64>()).collect()
}

/// What seat 0 wins from here, exactly, with these players in the seats; and, if `forks`, the sum of the forks of the seats that
/// `bots` marks, each priced with `plain` in those seats from there on.
fn walk<G: Game>(game: &G, state: &G::State, seats: &[u64], bots: &[bool], plain: Option<&[u64]>) -> f64 {
    let after = |a: u32| {
        let mut s = state.clone();
        game.apply(&mut s, a);
        s
    };
    match game.node(state) {
        Node::Terminal => plain.map_or_else(|| game.utility(state, 0), |_| 0.0),
        Node::Chance => {
            let mut out = vec![];
            game.chance_outcomes(state, &mut out);
            out.iter().map(|&(a, p)| p * walk(game, &after(a), seats, bots, plain)).sum()
        }
        Node::Player(seat) => {
            let mut moves = vec![];
            game.legal_actions(state, &mut moves);
            let key = game.info_key(state);
            let mine = mix_of(seats[seat], key, moves.len());
            let on: f64 = moves.iter().zip(&mine).map(|(&a, p)| p * walk(game, &after(a), seats, bots, plain)).sum();
            match plain {
                Some(old) if bots[seat] => {
                    let file = mix_of(old[seat], key, moves.len());
                    on + moves.iter().zip(mine.iter().zip(file)).map(|(&a, (p, q))| (p - q) * walk(game, &after(a), old, bots, None)).sum::<f64>()
                }
                _ => on,
            }
        }
    }
}

#[test]
fn on_small_games_the_forks_add_up_to_the_last_digit() {
    fn check<G: Game>(game: &G, times: u64) {
        let n = game.num_players();
        // The bot alone, one of the others alone among bots, and a bot with an attacker who changes too.
        for bots in [vec![true, false, false], vec![false, true, true], vec![true, true, false]] {
            let bots = &bots[..n];
            for t in 0..times {
                let old: Vec<u64> = (0..n as u64).map(|s| 100 * t + s).collect();
                let new: Vec<u64> = old.iter().zip(bots).map(|(s, &b)| if b { s + 50 } else { *s }).collect();
                let gain = walk(game, &game.root(), &new, bots, None) - walk(game, &game.root(), &old, bots, None);
                let forks = walk(game, &game.root(), &new, bots, Some(&old));
                assert!((gain - forks).abs() < 1e-11, "{gain} {forks}");
                assert!(gain.abs() > 1e-4, "they do play differently");
            }
        }
    }
    check(&Kuhn::new(2), 20);
    check(&Kuhn::new(3), 20);
    check(&Leduc::new(2), 5);
}

/// Bets and calls by how high its cards are; after the flop it may like low cards instead.
#[derive(Clone, Copy)]
struct Cards {
    turned: bool,
    /// It is turned before the flop too.
    always: bool,
}

const PLAIN: Cards = Cards { turned: false, always: false };
const OTHER: Cards = Cards { turned: true, always: false };

impl Strategy for Cards {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let high = (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
        let first = public.street() == Street::Preflop;
        let likes = if self.turned && (self.always || !first) { 1.0 - high } else { high };
        let mut left = 1.0;
        let bets = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
        if let (Some(raise), true) = (legal.raise, bets < 2) {
            let to = public.max_bet() + public.pot().max(200) / 2;
            let p = 0.6 * likes * likes;
            out.push(Action::RaiseTo(to.max(raise.min_to).min(raise.max_to)), p);
            left -= p;
        }
        if legal.check {
            return out.push(Action::Check, left);
        }
        let call = left * likes.powi(if first { 4 } else { 1 });
        out.push(Action::Call, call);
        out.push(Action::Fold, left - call);
    }
}

fn job(arms: Vec<Arm>, five: Five, lone: bool) -> Job {
    Job {
        plain: Arc::new(PLAIN),
        arms,
        five,
        lone,
        players: 1_316_601,
        seed: 1_318_966,
        hands: 50,
        pairs: 20,
        same_before_flop: true,
        whole_from: 0.0,
        last_way: false,
        pile: None,
    }
}

fn arm(plays: Cards) -> Arm {
    Arm { plays: Arc::new(plays), one_hand: false }
}

#[test]
fn a_bot_that_changes_nothing_reads_zero() {
    for (five, lone) in [(Five::Weak(Kind::Formula), false), (Five::Strong(Arc::new(OTHER)), false), (Five::Strong(Arc::new(OTHER)), true)] {
        let row = job(vec![arm(PLAIN)], five, lone).row(0).unwrap();
        let s = row.arms[0];
        assert!(s.decisions > 0);
        assert_eq!((s.chips, s.ways, s.forks), (0.0, [0.0; 3], 0));
    }
}

/// The mean of what `f` reads from a table number, and its error.
fn read(rows: &[Sums], f: impl Fn(&Sums) -> f64) -> (f64, f64) {
    let x: Vec<f64> = rows.iter().map(f).collect();
    let n = x.len() as f64;
    let mean = x.iter().sum::<f64>() / n;
    (mean, (x.iter().map(|y| (y - mean).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}

/// Every way of counting gives what the chips give, and each is calmer than the one before it.
fn agrees(job: &Job, numbers: u64) {
    // More hands for a closer look: FORKS_TIMES=10.
    let numbers = numbers * std::env::var("FORKS_TIMES").map_or(1, |x| x.parse().unwrap());
    let rows: Vec<Vec<Sums>> = std::thread::scope(|s| {
        let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (0..numbers).filter(|n| n % 4 == k).map(|n| job.row(n).unwrap().arms).collect::<Vec<_>>())).collect();
        parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
    });
    for a in 0..job.arms.len() {
        let rows: Vec<Sums> = rows.iter().map(|r| r[a]).collect();
        let (chips, off) = read(&rows, |s| s.chips);
        let (calm, by) = read(&rows, |s| s.ways[2]);
        assert!(calm.abs() > 5.0 * by, "there is something to see: {calm} ± {by}");
        let mut before = off;
        for w in 0..3 {
            let (value, error) = read(&rows, |s| s.ways[w]);
            let (apart, by) = read(&rows, |s| s.ways[w] - s.chips);
            println!("arm {a}: chips {chips:.0} ± {off:.0}, way {w} {value:.0} ± {error:.0}, apart {apart:.0} ± {by:.0}");
            assert!(apart.abs() < 4.0 * by, "way {w}: {value} against {chips}, apart {apart} ± {by}");
            assert!(error <= before * 1.02, "way {w}: {error} after {before}");
            before = error;
        }
        assert!((read(&rows, |s| s.streets.iter().sum::<f64>() - s.ways[2]).0).abs() < 1e-6);
    }
}

#[test]
fn among_copies_of_a_file_the_forks_give_what_the_chips_give() {
    agrees(&job(vec![arm(OTHER), Arm { plays: Arc::new(OTHER), one_hand: true }], Five::Strong(Arc::new(PLAIN)), false), 400);
}

#[test]
fn alone_among_five_of_the_bot_too() {
    agrees(&job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), true), 400);
}

#[test]
fn among_weak_players_of_every_kind_too() {
    for kind in [Kind::Formula, Kind::Amateur, Kind::Learned] {
        agrees(&job(vec![arm(OTHER)], Five::Weak(kind), false), 400);
    }
}

#[test]
fn a_bot_that_plays_otherwise_before_the_flop_too() {
    let mut job = job(vec![arm(Cards { turned: true, always: true })], Five::Strong(Arc::new(PLAIN)), false);
    job.same_before_flop = false;
    agrees(&job, 400);
}

#[test]
fn skipping_small_pots_changes_the_noise_and_not_the_mean() {
    let whole = job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), false);
    let mut some = job(vec![arm(OTHER)], Five::Strong(Arc::new(PLAIN)), false);
    some.whole_from = 20.0;
    let rows = |job: &Job| (0..160).map(|n| job.row(n).unwrap().arms[0]).collect::<Vec<_>>();
    let (a, b) = (rows(&whole), rows(&some));
    let apart: Vec<Sums> = a.iter().zip(&b).map(|(x, y)| Sums { chips: x.chips - y.chips, ways: std::array::from_fn(|w| x.ways[w] - y.ways[w]), ..*x }).collect();
    let decisions = |r: &[Sums]| r.iter().map(|s| s.decisions).sum::<u64>();
    assert!(decisions(&b) * 3 < decisions(&a) * 2, "{} {}", decisions(&b), decisions(&a));
    for f in [(|s: &Sums| s.chips) as fn(&Sums) -> f64, |s| s.ways[0], |s| s.ways[2]] {
        let (mean, error) = read(&apart, f);
        assert!(mean.abs() < 4.0 * error, "{mean} ± {error}");
    }
}


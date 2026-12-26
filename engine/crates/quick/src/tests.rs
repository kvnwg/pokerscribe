//! Tests on made-up card groups: the real ones take minutes to make.
use std::sync::{Arc, OnceLock};

use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use lbr6::Cut;
use nlhe::{Action, Config, EvalRanker, State};

use crate::brain::{Brain, From, Seen, Ways, BEST};
use crate::cards::*;
use crate::game::*;
use crate::groups::Tables;
use crate::river::Solver;
use crate::train::{export, train, Policy, Recipe};
use crate::Quick;

/// A few thousand rounds of training on rough card groups.
fn small() -> &'static Quick {
    static MADE: OnceLock<Quick> = OnceLock::new();
    MADE.get_or_init(|| {
        let dir = std::env::temp_dir().join(format!("quick-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let path = |x: &str| dir.join(x).to_str().unwrap().to_string();
        Tables::rough(20, &path("groups"));
        let recipe = Recipe { rounds: 30_000, cells: 12_000_000, snaps: vec![30], ..Recipe::default() };
        train(&path("groups"), &path("sums"), &recipe).unwrap();
        assert!(std::path::Path::new(&path("sums.s30")).exists());
        export(&path("groups"), &path("sums"), &path("all"), 10.0, 10.0, true).unwrap();
        export(&path("groups"), &path("sums"), &path("file"), 10.0, 10.0, false).unwrap();
        let river = |f: &str| Policy::load(&path(f), 20).unwrap().len();
        assert!(river("all") > river("file"));
        assert!(Policy::load(&path("file"), 21).is_err());
        let made = Quick::named(&format!("{}?groups={}", path("file"), path("groups"))).unwrap();
        std::fs::remove_dir_all(&dir).unwrap();
        made
    })
}

/// Hands played at random, and what `f` finds at each decision.
fn walk(hands: u64, seed: u64, mut f: impl FnMut(&State, &Hand, &[Act])) {
    let config = |b| Config::new(&[STACK as u32; N], SB as u32, BB as u32, 0, b).unwrap();
    let mut r = Rng::new(seed);
    for n in 0..hands {
        let mut s = State::from_seed(&config(n as usize % N), n);
        let mut h = Hand::new([STACK; N]);
        let mut played = vec![];
        while let Some(seat) = s.current_player() {
            assert_eq!(h.actor as usize, (seat + N - s.button()) % N);
            f(&s, &h, &played);
            let l = s.legal_actions();
            assert_eq!(l.raise.map(|r| (r.min_to as i32, r.max_to as i32)), h.raise_range());
            let (a, b) = match (r.below(8), h.raise_range()) {
                (0..=2, _) if l.fold && h.live().count_ones() > 2 => (Act::Fold, Action::Fold),
                (3, Some((lo, hi))) => {
                    let to = lo + r.below(((hi - lo) / 8 + 1) as usize) as i32;
                    (Act::To(to), Action::RaiseTo(to as u32))
                }
                _ => (Act::Call, if l.check { Action::Check } else { Action::Call }),
            };
            h.apply(a);
            played.push(a);
            s.apply(b).unwrap();
        }
        assert!(h.over);
        let d = s.deal();
        let eval = &small().brain.t.eval;
        let board = card_mask(&d.board);
        let at = |i: usize| (i + s.button()) % N;
        let rank: [u32; N] = std::array::from_fn(|i| eval.rank(board | card_mask(&d.hole[at(i)])));
        let won = s.payouts(&EvalRanker).unwrap();
        // the odd chips of a split pot all go to one seat there
        (0..N).for_each(|i| assert!((h.result(i, &rank, &[STACK; N]) - won[at(i)] as f32).abs() < 5.0));
    }
}

#[test]
fn five_card_counts_and_hand_numbers() {
    let e = Eval::new();
    let mut n = [0; 9];
    for a in 0..52u64 { for b in 0..a { for c in 0..b { for d in 0..c { for f in 0..d {
        n[(e.rank(1 << a | 1 << b | 1 << c | 1 << d | 1 << f) >> 26) as usize] += 1;
    }}}}}
    assert_eq!(n, [1302540, 1098240, 123552, 54912, 10200, 5108, 3744, 624, 40]);
    let c = Combos::new();
    for i in 0..NUM_COMBOS {
        let [a, b] = c.cards[i];
        assert_eq!(combo_index(a, b), i);
    }
}

#[test]
fn every_answer_is_legal_and_whole_and_the_same_hand_by_hand() {
    let bot = small();
    let mut seen = [0; 3];
    walk(300, 5, |s, _, _| {
        let public = PublicState::new(s);
        let every = bot.every(&public);
        let dead = card_mask(public.board());
        let hands: Vec<[u8; 2]> = (0..NUM_COMBOS).map(combo_cards).filter(|h| card_mask(h) & dead == 0).collect();
        let mut sum = vec![0.0; hands.len()];
        let mut column = vec![0.0; hands.len()];
        let mut actions: Vec<Action> = vec![Action::Fold, Action::Check, Action::Call];
        for h in hands.iter().step_by(97) {
            let mut p = ActionProbs::new();
            bot.action_probs(&public, *h, &mut p);
            assert!((p.total() - 1.0).abs() < 1e-5, "{public:?} {p:?}");
            for (a, _) in p.as_slice() {
                assert!(s.legal_actions().allows(*a), "{a} {public:?}");
            }
        }
        actions.extend(every.moves.iter().filter_map(|a| match a { Act::To(x) => Some(Action::RaiseTo(*x as u32)), _ => None }));
        for a in actions {
            bot.action_prob_for_range(&public, a, &hands, &mut column);
            for ((h, c), sum) in hands.iter().zip(&column).zip(&mut sum) {
                *sum += c;
                if *c > 0.0 && h[0] == 0 {
                    let mut p = ActionProbs::new();
                    bot.action_probs(&public, *h, &mut p);
                    assert_eq!(p.prob(a), *c);
                }
            }
        }
        assert!(sum.iter().all(|x| (x - 1.0).abs() < 1e-5));
        for f in &every.from {
            seen[match f { From::Trained => 0, From::River => 1, _ => 2 }] += 1;
        }
    });
    assert!(seen.iter().all(|&n| n > 1000), "{seen:?}");
}

/// The river solve that answers for all hands gives a hand that is really in play what it had without the guests.
#[test]
fn guests_change_nobodys_play() {
    let t = &small().brain.t;
    let mut h = Hand::new([STACK; N]);
    for a in [Act::To(250), Act::Fold, Act::Fold, Act::Fold, Act::Fold, Act::Call, Act::Call, Act::To(400), Act::Call, Act::Call, Act::Call] {
        h.apply(a);
    }
    assert_eq!((h.street, h.live().count_ones()), (3, 2));
    let board = [2u8, 17, 30, 33, 51];
    let mask = card_mask(&board);
    let mut r = Rng::new(8);
    let ranges: [Vec<f32>; 2] = std::array::from_fn(|_| (0..NUM_COMBOS).map(|_| if r.below(4) == 0 { r.f() } else { 0.0 }).collect());
    let seats = [h.actor as usize, (0..N).find(|&j| j != h.actor as usize && h.folded >> j & 1 == 0).unwrap()];
    let solve = |asked: usize| {
        let mut s = Solver::new(&t.eval, &t.combos, mask, &h, seats, [&ranges[0], &ranges[1]], &[], asked);
        s.solve();
        s.answers(&[]).unwrap()
    };
    // With the second player's guests the first one's hands are only those in play: the solve without guests of his.
    let ((moves, all), (same, few)) = (solve(0), solve(1));
    assert_eq!(moves, same);
    assert_eq!(all.len(), (0..NUM_COMBOS).filter(|&i| card_mask(&combo_cards(i)) & mask == 0).count());
    assert!(few.len() < all.len() / 2);
    let mut far = 0.0f32;
    for (hand, p) in &few {
        let q = &all.iter().find(|x| x.0 == *hand).unwrap().1;
        far += p.iter().zip(q).map(|(a, b)| (a - b).abs()).sum::<f32>() / 2.0;
    }
    assert!(far / (few.len() as f32) < 0.01, "{}", far / few.len() as f32);
}

#[test]
fn rare_moves_go_and_the_likeliest_stays() {
    let bot = small();
    let plain = Quick::new(Brain { t: Tables::load_same(&bot.brain.t), p: bot.brain.p.clone() }, Ways { clean: 0.0, river: false });
    let plain: Arc<dyn Strategy + Send + Sync> = Arc::new(plain);
    let cut = Cut { file: Arc::clone(&plain), under: 0.2 };
    let own = Quick::new(Brain { t: Tables::load_same(&bot.brain.t), p: bot.brain.p.clone() }, Ways { river: false, ..BEST });
    let mut fewer = 0;
    walk(40, 6, |s, _, _| {
        let public = PublicState::new(s);
        let hole = s.hole_cards(s.current_player().unwrap());
        let ask = |x: &dyn Strategy| {
            let mut p = ActionProbs::new();
            x.action_probs(&public, hole, &mut p);
            p
        };
        let (a, b, c) = (ask(&*plain), ask(&cut), ask(&own));
        fewer += a.len() - b.len();
        // The wrapper and the bot's own rule are the same rule.
        for (m, p) in a.as_slice() {
            assert!((b.prob(*m) - c.prob(*m)).abs() < 1e-5);
            // chances are kept in short numbers, so a whole is 1 to seven digits
            assert!(b.prob(*m) == 0.0 || b.prob(*m) >= *p - 1e-6);
        }
        assert!((b.total() - 1.0).abs() < 1e-9);
    });
    assert!(fewer > 10);
    assert!(Cut::split("0.2:call").is_ok() && Cut::split("2:call").is_err() && Cut::split("call").is_err());
}

#[test]
fn names_are_checked_and_a_situation_is_worked_out_once() {
    assert!(Quick::named("no-such-file").is_err());
    assert!(Quick::named("no-such-file?clean=0.1").err().unwrap().contains("groups="));
    assert!(Quick::named("no-such-file?groups=nowhere").err().unwrap().contains("quick groups"));
    let bot = small();
    // The same situation asked twice is worked out once.
    let config = Config::new(&[STACK as u32; N], SB as u32, BB as u32, 0, 0).unwrap();
    let s = State::from_seed(&config, 1);
    let (a, b) = (bot.every(&PublicState::new(&s)), bot.every(&PublicState::new(&s)));
    assert!(std::rc::Rc::ptr_eq(&a, &b));
    let seen = Seen { stacks: [STACK; N], board: &[], played: &[] };
    assert_eq!(bot.brain.every(&seen, BEST).chances, a.chances);
}

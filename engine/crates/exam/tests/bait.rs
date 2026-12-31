//! Somebody who folds to the one-blind question on purpose: so many folds an evening, only of hands as bad as he was told, and raises from then on.

use std::collections::BTreeMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionSeen, View};
use exam::bait::{After, Bait, Baits};
use exam::forks::{Arm, Five, Hands, Job, New, Plays, Remembers, Shared, Sums};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};

const BLIND: u32 = 100;

/// Raises to three blinds and a half before the flop and calls everything, and asks wherever he can.
fn asker() -> Agent {
    Agent::new("asker", || {
        Box::new(|view: &View<'_>| {
            let late = matches!(view.street(), Street::Turn | Street::River);
            if view.street() == Street::Preflop && view.max_bet() == BLIND {
                return view.raise_to(350);
            }
            if late && view.max_bet() == 0 && view.pot() >= 7 * BLIND { view.raise_to(BLIND) } else { view.check_or_call() }
        }) as Box<dyn Player>
    })
}

/// The answers of player 1 by evening, against five of whom he alone baits.
fn answers(folds: u32, under: f64, after: After) -> Vec<Vec<Action>> {
    let caller = || Agent::new("caller", || Box::new(|view: &View<'_>| if view.to_call() > 4 * BLIND { Action::Fold } else { view.check_or_call() }) as Box<dyn Player>);
    let bait = Agent::new("bait", move || Box::new(Bait { who: caller().player(), folds, under, after, done: 0 }) as Box<dyn Player>);
    let folder = Agent::new("folder", || Box::new(|view: &View<'_>| view.check_or_fold()) as Box<dyn Player>);
    let five = [bait, folder.clone(), folder.clone(), folder.clone(), folder];
    let config = SessionConfig { hands: 60, threads: 2, ..SessionConfig::new(1_321_299, 6) };
    let all: Mutex<Vec<(u64, u64, Action)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let end = &x.hand.state;
        let mut s = State::new(&Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), 0, end.button()).unwrap(), end.deal().clone()).unwrap();
        let mut open = false;
        for m in end.history() {
            if open && x.ids[m.seat as usize] == 1 {
                all.lock().unwrap().push((x.session, x.number, m.action));
            }
            open = matches!(s.street(), Street::Turn | Street::River) && s.max_bet() == 0 && m.action == Action::RaiseTo(BLIND) && s.pot() >= 7 * BLIND;
            s.apply(m.action).unwrap();
        }
    };
    let rows = play_sessions(&config, &[asker()], &|_| five.to_vec(), &seen).unwrap();
    assert!(rows.iter().all(|r| r.illegal[0] == 0));
    let mut all = all.into_inner().unwrap();
    all.sort_by_key(|x| (x.0, x.1));
    (0..6).map(|evening| all.iter().filter(|x| x.0 == evening).map(|x| x.2).collect()).collect()
}

#[test]
fn he_folds_so_often_and_raises_from_then_on() {
    for (after, folds) in [(After::Pot, 3), (After::Least, 1), (After::Himself, 2)] {
        for evening in answers(folds, 1.0, after) {
            assert!(evening.len() > 12, "he was asked {} times", evening.len());
            let (first, rest) = evening.split_at(folds as usize);
            assert!(first.iter().all(|x| *x == Action::Fold), "{evening:?}");
            let right = |x: &Action| match after {
                After::Pot => matches!(x, Action::RaiseTo(to) if *to >= 9 * BLIND),
                After::Least => *x == Action::RaiseTo(2 * BLIND),
                After::Himself => *x == Action::Call,
            };
            assert!(rest.iter().all(right), "{after:?} {evening:?}");
        }
    }
}

#[test]
fn he_can_keep_his_good_hands() {
    let evenings = answers(3, 0.3, After::Least);
    let first_three_folded = evenings.iter().filter(|x| x[..3].iter().all(|a| *a == Action::Fold)).count();
    assert!(first_three_folded < 6, "sometimes he has a good hand first");
    for evening in evenings {
        assert!(evening.iter().filter(|a| **a == Action::Fold).count() <= 3, "{evening:?}");
        assert!(evening.contains(&Action::Call) || evening.contains(&Action::Fold));
    }
}

#[test]
fn his_words() {
    assert_eq!(Bait::named("3<0.3:himself:blueprint:x:y").unwrap(), (3, 0.3, After::Himself, "blueprint:x:y"));
    assert_eq!(Bait::named("2:pot:same").unwrap(), (2, 1.0, After::Pot, "same"));
    for bad in ["3:pot", "x:pot:a", "3:never:a", "3<x:least:a"] {
        assert!(Bait::named(bad).is_err(), "{bad}");
    }
}

/// It likes high cards. The other one asks as well: where it would check on the turn or the river in a pot of seven blinds or more, it bets one.
#[derive(Clone, Copy)]
struct Cards {
    asks: bool,
}

impl Strategy for Cards {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let high = (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
        let bets = public.history().iter().filter(|m| m.street == public.street() && matches!(m.action, Action::RaiseTo(_))).count();
        let mut left = 1.0;
        if let (Some(raise), true) = (legal.raise, bets < 2) {
            let p = 0.5 * high * high;
            out.push(Action::RaiseTo((public.max_bet() + public.pot().max(300)).clamp(raise.min_to, raise.max_to)), p);
            left -= p;
        }
        if legal.check {
            let asks = self.asks && matches!(public.street(), Street::Turn | Street::River) && public.max_bet() == 0 && public.pot() >= 7 * BLIND && legal.raise.is_some_and(|r| r.min_to == BLIND);
            return out.push(if asks { Action::RaiseTo(BLIND) } else { Action::Check }, left);
        }
        let call = left * high.sqrt();
        out.push(Action::Call, call);
        out.push(Action::Fold, left - call);
    }
}

type Answers = Arc<Mutex<BTreeMap<(usize, u64), Vec<(usize, Action)>>>>;

/// One of the two, who writes down under its name what everybody answered to its questions, evening by evening.
struct Chair {
    plays: Cards,
    name: usize,
    evening: u64,
    answers: Answers,
}

impl Remembers for Chair {
    fn begin_session(&mut self, session: u64) {
        self.evening = session;
    }
    fn begin_hand(&mut self, _: &View<'_>) {}
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let mut out = ActionProbs::new();
        let state = search::agents::visible_state(view);
        self.plays.action_probs(&PublicState::new(&state), view.hole(), &mut out);
        out.as_slice().to_vec()
    }
    fn this_hand(&self) -> Option<Shared> {
        Some(Arc::new(self.plays))
    }
    fn end_hand(&mut self, view: &View<'_>) {
        let mut asked = None;
        for m in view.history() {
            if asked == Some(m.street) && m.seat as usize != view.seat() {
                self.answers.lock().unwrap().entry((self.name, self.evening)).or_default().push((m.seat as usize, m.action));
            }
            asked = match m.action {
                Action::RaiseTo(BLIND) if m.seat as usize == view.seat() && matches!(m.street, Street::Turn | Street::River) => Some(m.street),
                Action::RaiseTo(_) => None,
                _ => asked,
            };
        }
    }
}

fn chair(asks: bool, name: usize, answers: &Answers) -> New {
    let answers = Arc::clone(answers);
    Arc::new(move || Box::new(Chair { plays: Cards { asks }, name, evening: 0, answers: Arc::clone(&answers) }))
}

fn table(arms: Vec<Plays>, baits: Baits) -> Job {
    Job {
        plain: Arc::new(Cards { asks: false }),
        arms: arms.into_iter().map(|plays| Arm { plays, same_before_flop: false }).collect(),
        five: Five::Baits(Arc::new(baits)),
        his: None,
        lone: false,
        players: 1_316_601,
        seed: 1_321_298,
        hands: 60,
        own: None,
        stacks: arena::Stacks::Equal,
        chairs: 6,
        pairs: 20,
        ways: Hands::WAYS.to_vec(),
        own_parts: 1,
        last_cards: 1,
        whole_from: 0.0,
        awake: false,
        until: Street::River,
        asked: None,
        side: 0,
        pile: None,
        rivers: None,
        turns: None,
    }
}

fn read(rows: &[Sums], x: impl Fn(&Sums) -> f64) -> (f64, f64) {
    let n = rows.len() as f64;
    let m = rows.iter().map(&x).sum::<f64>() / n;
    (m, (rows.iter().map(|r| (x(r) - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}

/// In the forks he does the same: so many folds in every bot's own evening, whoever else is measured beside it, and a raise from then on.
#[test]
fn at_the_forks_every_bot_has_its_own_evening_with_him() {
    let file: Shared = Arc::new(Cards { asks: false });
    let answers = Answers::default();
    let arms = vec![Plays::Remembers(chair(true, 0, &answers)), Plays::Apart([chair(true, 1, &answers), chair(false, 2, &answers)]), Plays::Apart([chair(false, 3, &answers), chair(true, 4, &answers)])];
    let job = table(arms, Baits::new(Arc::clone(&file), 2, 2, 1.0, After::Pot));
    let rows: Vec<_> = (0..12).map(|n| job.row(n).unwrap().arms).collect();
    let all = answers.lock().unwrap();
    let mut later = 0;
    for ((name, evening), answers) in all.iter() {
        assert!([0, 1, 4].contains(name), "the others ask nothing");
        for seat in (1..6).filter(|s| (*s as u64 - 1 + evening) % 5 < 2) {
            let his: Vec<Action> = answers.iter().filter(|x| x.0 == seat).map(|x| x.1).collect();
            let (first, rest) = his.split_at(his.len().min(2));
            assert!(first.iter().all(|a| *a == Action::Fold) && rest.iter().all(|a| matches!(a, Action::RaiseTo(_) | Action::Call)), "{name} {evening} {his:?}");
            later += rest.len();
        }
    }
    assert!(later > 20, "{later}");
    // The same bot lives the same evening, alone or as one of two, and wins the same, from either side.
    for evening in 0..12 {
        assert_eq!(all.get(&(0, evening)), all.get(&(1, evening)));
        assert_eq!(all.get(&(0, evening)), all.get(&(4, evening)));
    }
    for row in rows {
        assert_eq!((row[0].chips, row[1].chips), (row[1].chips, -row[2].chips));
    }
}

/// And the forks give what the chips give, with him in every phase.
#[test]
fn at_the_forks_he_costs_what_the_chips_say() {
    let mut calm = vec![];
    for (folds, under, after, numbers) in [(1000, 1.0, After::Pot, 200), (0, 1.0, After::Pot, 400), (2, 0.5, After::Least, 1200)] {
        let answers = Answers::default();
        let arms = vec![Plays::Remembers(chair(true, 0, &answers)), Plays::Apart([chair(true, 1, &answers), chair(false, 2, &answers)])];
        let job = table(arms, Baits::new(Arc::new(Cards { asks: false }), 5, folds, under, after));
        let rows: Vec<Vec<Sums>> = std::thread::scope(|s| {
            let job = &job;
            let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (0..numbers).filter(|n| n % 4 == k).map(|n| job.row(n).unwrap().arms).collect::<Vec<_>>())).collect();
            parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
        });
        for a in 0..2 {
            let rows: Vec<Sums> = rows.iter().map(|r| r[a]).collect();
            assert!(rows.iter().all(|r| r.odd == 0));
            for w in 0..3 {
                let ((value, by), (off, error)) = (read(&rows, |s| s.ways[w]), read(&rows, |s| s.ways[w] - s.chips));
                println!("{folds} {after:?}, arm {a}, way {w}: {value:.0} ± {by:.0}, apart {off:.0} ± {error:.0}");
                assert!(off.abs() < 4.0 * error, "{off} ± {error}");
            }
            calm.push(read(&rows, |s| s.ways[2]));
        }
    }
    assert!(calm[0].0 > 5.0 * calm[0].1 && calm[2].0 < -5.0 * calm[2].1, "who only folds pays, who only raises is paid: {calm:?}");
}

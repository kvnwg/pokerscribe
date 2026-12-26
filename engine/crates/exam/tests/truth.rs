//! `exam::truth`: what a wrong guess of the others' hands costs search on the river.

use std::sync::Arc;

use arena::{mix, Agent, Player, View};
use exam::truth::{grouped, Five, Job, River, Shared, Weak, PAIRS};
use exam::{table, Kind};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::over::{Named, Over};
use search::quality::rest::{Hands, Moves};
use search::six::Limit;

/// Bets and calls by how high its two cards are. `turned`: it likes low cards instead.
#[derive(Clone, Copy)]
struct Cards {
    turned: bool,
}

impl Cards {
    fn likes(self, hole: [Card; 2]) -> f64 {
        let high = (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
        if self.turned { 1.0 - high } else { high }
    }
}

impl Strategy for Cards {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let (legal, likes) = (public.legal_actions(), self.likes(hole));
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
        let call = left * likes.powi(if public.street() == Street::Preflop { 4 } else { 1 });
        out.push(Action::Call, call);
        out.push(Action::Fold, left - call);
    }
}

fn over(blind: &str) -> Arc<Over<dyn Strategy + Send + Sync>> {
    let named = Named::parse(&format!("streets=river&iters=100/200{blind}@x")).unwrap();
    let menus = Arc::new(abstract_game::TableMenus::by_name("six-lean").unwrap());
    let base: Shared = Arc::new(Cards { turned: false });
    Arc::new(Over::new(base, menus, named.settings, Limit::default(), false).unwrap())
}

fn rivers(over: Arc<Over<dyn Strategy + Send + Sync>>, five: Five, numbers: u64, draws: u64) -> Vec<River> {
    beside(over, &[], five, numbers, draws)
}

/// The same with other searchers on the same rivers, by their options.
fn beside(over: Arc<Over<dyn Strategy + Send + Sync>>, others: &[&str], five: Five, numbers: u64, draws: u64) -> Vec<River> {
    beside_and_told(over, others, &[], five, numbers, draws)
}

/// And with others that know the real chances of the other player's hands.
fn beside_and_told(over: Arc<Over<dyn Strategy + Send + Sync>>, others: &[&str], told: &[&str], five: Five, numbers: u64, draws: u64) -> Vec<River> {
    let all = |x: &[&str]| x.iter().map(|o| over.other(&Named::parse(&format!("streets=river&iters=100/200&{o}@")).unwrap()).unwrap()).collect();
    let (others, told) = (all(others), all(told));
    let job = Job { over, others, told, five, players: 1_316_660, seed: 1_316_660, hands: 20, draws, rare: 0.002 };
    (0..numbers).flat_map(|n| job.row(n).unwrap().rivers).collect()
}

#[test]
fn a_searcher_that_is_told_the_hands_is_the_third_way() {
    let five = Five::Strong(Arc::new(Cards { turned: true }));
    let all = beside_and_told(over("&blind=0.2"), &["blind=0.2"], &["blind=0.2", "anchor=1&blind=0.2"], five, 3, 1);
    assert!(all.len() >= 3, "{}", all.len());
    for r in &all {
        let v = &r.worked.values;
        assert_eq!((v.len(), v[3], v[4]), (6, v[1], v[2]));
    }
    assert!(all.iter().any(|r| r.worked.values[1] != r.worked.values[2] && r.worked.values[5] != r.worked.values[2]));
}

#[test]
fn among_its_copies_the_guess_without_blind_share_is_the_truth() {
    let same = rivers(over(""), Five::Strong(Arc::new(Cards { turned: false })), 4, 1);
    assert!(same.len() >= 5, "{}", same.len());
    for r in &same {
        assert!((r.worked.values[1] - r.worked.values[2]).abs() < 1e-9, "{:?}", r.worked.values);
        assert!(r.worked.parts[0].iter().all(|p| p.abs() < 1e-9));
        assert_eq!((r.before, r.silent), (0, 0), "its own sizes are known");
    }
    // With a blind share it isn't.
    let blind = rivers(over("&blind=0.2"), Five::Strong(Arc::new(Cards { turned: false })), 4, 1);
    assert!(blind.iter().any(|r| (r.worked.values[1] - r.worked.values[2]).abs() > 1.0));
    // The search that knows the truth takes no blind share. Only the hands of nearly no weight, which the solve cuts without one, differ.
    for (a, b) in blind.iter().zip(&same) {
        assert_eq!((a.deal, a.worked.values[0]), (b.deal, b.worked.values[0]));
        assert!((a.worked.values[2] - b.worked.values[2]).abs() < 0.01 * a.pot as f64);
    }
}

#[test]
fn the_truth_is_worth_a_lot_where_the_others_hold_the_opposite_hands() {
    let r = rivers(over("&blind=0.2"), Five::Strong(Arc::new(Cards { turned: true })), 6, 1);
    let mean = |f: &dyn Fn(&River) -> f64| r.iter().map(f).sum::<f64>() / r.len() as f64;
    let pot = mean(&|r| r.pot as f64);
    let gain = mean(&|r| r.worked.values[2] - r.worked.values[1]);
    assert!(r.len() >= 5 && gain > 0.05 * pot, "{} rivers, pot {pot}, gain {gain}", r.len());
    for r in &r {
        for (parts, (x, y)) in r.worked.parts.iter().zip(PAIRS) {
            assert!((parts.iter().sum::<f64>() - (r.worked.values[x] - r.worked.values[y])).abs() < 1e-6);
        }
    }
}

/// A player that says nothing about its chances: it raises with `Cards`' chances, to one of many sizes.
struct Silent(Cards);

impl Player for Silent {
    fn act(&mut self, view: &View<'_>) -> Action {
        let mut rng = view.rng();
        let mut unit = || (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
        let mut probs = ActionProbs::new();
        let state = search::agents::visible_state(view);
        self.0.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
        match probs.sample(unit()).unwrap() {
            Action::RaiseTo(_) => view.raise_to(view.max_bet() + view.pot() / 2 + (unit() * view.pot() as f64) as u32),
            a => a,
        }
    }
}

/// A river of two, the first to act having 100 big blinds behind.
fn river() -> State {
    let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 77);
    for a in [Action::Fold, Action::Fold, Action::Fold, Action::Fold, Action::Call] {
        s.apply(a).unwrap();
    }
    while s.street() != Street::River {
        s.apply(Action::Check).unwrap();
    }
    s
}

#[test]
fn a_player_asked_many_times_shows_its_chances() {
    let state = river();
    let public = PublicState::new(&state);
    let hands = Hands::on(state.board());
    let silent = Weak::new(Agent::new("silent", || Box::new(Silent(Cards { turned: false }))), 400, 5);
    let all = vec![1.0; hands.list.len()];
    let moves = silent.moves(&public, &hands.list, &all);
    // A check, and three sizes for all the many.
    assert_eq!(moves.len(), 4, "{:?}", moves.iter().map(|m| m.0).collect::<Vec<_>>());
    let mut off = 0.0;
    for (h, &hand) in hands.list.iter().enumerate() {
        let sum: f64 = moves.iter().map(|m| m.1[h]).sum();
        assert!((sum - 1.0).abs() < 1e-9);
        let likes = Cards { turned: false }.likes(hand);
        let raise = 1.0 - moves[0].1[h];
        assert!((raise - 0.6 * likes * likes).abs() < 5.0 * (0.25f64 / 400.0).sqrt(), "{hand:?} {raise}");
        off += raise - 0.6 * likes * likes;
    }
    assert!((off / hands.list.len() as f64).abs() < 0.003, "no bias: {off}");
    // Another set of draws gives other noise, the same set the same.
    let other = Weak::new(Agent::new("silent", || Box::new(Silent(Cards { turned: false }))), 400, 6);
    let raise = |w: &Weak| w.chances(&public, Action::RaiseTo(500), &hands.list, &all);
    assert_ne!(raise(&silent), raise(&other));
    assert_eq!(raise(&silent), raise(&silent));
    // A hand of weight 0 isn't asked.
    let mut some = all.clone();
    some[7] = 0.0;
    assert_eq!(silent.chances(&public, Action::Check, &hands.list, &some)[7], 0.0);
}

#[test]
fn many_sizes_become_three_and_keep_their_shares() {
    assert_eq!(grouped(&[(100, 1.0), (300, 3.0)]), vec![(100, 0.25), (300, 0.75)]);
    let many: Vec<(u32, f64)> = (1..=9).map(|k| (100 * k, 2.0)).collect();
    let three = grouped(&many);
    assert_eq!(three.iter().map(|s| s.0).collect::<Vec<_>>(), [200, 500, 800]);
    // One size with nearly all the bets stays one.
    let one = grouped(&[(100, 0.01), (200, 9.0), (300, 0.01), (400, 0.01)]);
    assert_eq!(one.len(), 1);
    assert!((one[0].1 - 1.0).abs() < 1e-9 && one[0].0 == 200);
}

/// The plan rests on it: none of the three kinds lets its hand show in the size of a bet, only in whether it bets.
#[test]
fn the_size_of_a_weak_players_bet_says_nothing_about_its_hand() {
    let state = river();
    let mut flop = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 78);
    for a in [Action::Fold, Action::Fold, Action::Fold, Action::RaiseTo(300), Action::Call, Action::Fold, Action::RaiseTo(200)] {
        flop.apply(a).unwrap();
    }
    let open = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 79);
    let mut told = 0;
    for kind in Kind::ALL {
        for (n, state) in [&state, &flop, &open].into_iter().enumerate() {
            let seat = state.current_player().unwrap();
            for number in 0..12 {
                let agent = &table(kind, 1_316_660, number).unwrap()[0];
                // The sizes it raises to with high cards and with low ones: the same list, as often.
                let mut sizes: [Vec<f64>; 2] = [Vec::new(), Vec::new()];
                for k in 0..3000u64 {
                    let deal = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), mix(k, 3)).deal().hole[seat];
                    if deal.iter().any(|c| state.board().contains(c)) {
                        continue;
                    }
                    let mut known = [None; 6];
                    known[seat] = Some(deal);
                    let public = PublicState::new(state);
                    let shown = search::real::rebuild_seen(&search::real::config(&public), state.history(), state.board(), &known);
                    let view = View::new(&shown, seat, mix(k, 9));
                    if let Action::RaiseTo(to) = agent.player().act(&view) {
                        sizes[(deal[0] / 4 + deal[1] / 4 > 13) as usize].push(to as f64);
                    }
                }
                let [low, high] = &sizes;
                if low.len() < 40 || high.len() < 40 {
                    continue;
                }
                told += 1;
                let mean = |x: &[f64]| x.iter().sum::<f64>() / x.len() as f64;
                let var = |x: &[f64]| x.iter().map(|v| (v - mean(x)).powi(2)).sum::<f64>() / x.len() as f64;
                let se = (var(low) / low.len() as f64 + var(high) / high.len() as f64).sqrt();
                assert!((mean(low) - mean(high)).abs() <= 4.0 * se + 1e-9, "{} {n} {number}: {} {}", kind.name(), mean(low), mean(high));
            }
        }
    }
    assert!(told > 30, "{told}");
}

#[test]
fn other_searchers_are_played_on_the_same_rivers() {
    let opposite = || Five::Strong(Arc::new(Cards { turned: true }) as Shared);
    let r = beside(over("&blind=0.2"), &["blind=0.2", "safe=0.6", "blind=0.2&odd=raise"], opposite(), 6, 1);
    assert!(r.len() >= 5);
    let mean = |f: &dyn Fn(&River) -> f64| r.iter().map(f).sum::<f64>() / r.len() as f64;
    let [file, guess, truth, again, safe, odd] = std::array::from_fn(|w| mean(&|r| r.worked.values[w]));
    let pot = mean(&|r| r.pot as f64);
    for r in &r {
        // The same searcher again is the same, and so is one that reads odd sizes otherwise, where all sizes are known.
        assert_eq!((r.worked.values[3], r.worked.values[5]), (r.worked.values[1], r.worked.values[1]));
        assert_eq!(r.worked.parts.len(), PAIRS.len() + 3);
        assert!((r.worked.parts[4].iter().sum::<f64>() - (r.worked.values[4] - r.worked.values[1])).abs() < 1e-6);
    }
    // Where the guess is as wrong as can be, the safeguard wins back a good part of what it costs.
    assert!(safe > guess + 0.01 * pot && truth > guess, "{file} {guess} {truth} {again} {safe} {odd}, pot {pot}");
    let alone = rivers(over("&blind=0.2"), opposite(), 6, 1);
    for (a, b) in alone.iter().zip(&r) {
        assert_eq!((a.deal, a.worked.values[0]), (b.deal, b.worked.values[0]));
    }
}

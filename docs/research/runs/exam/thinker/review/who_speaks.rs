//! Where a council that knows nobody says something else than its file: `who_speaks BOTH_NAME SEED DEALS`.
use std::sync::Arc;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State};
use search::both::same;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let both = search::agents::both_named(&a[1], 0).expect("both:").expect("opens");
    let readable = council::strategy::Readable::new(Arc::clone(both.council()), None);
    let (seed, deals): (u64, u64) = (a[2].parse().unwrap(), a[3].parse().unwrap());
    let (mut after, mut after_bad, mut explained) = (0u64, 0u64, 0u64);
    let (mut spots, mut hands, mut speaks, mut bad_spots) = (0u64, 0u64, 0u64, 0u64);
    let mut shown = 0;
    for number in 0..deals {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).unwrap();
        let mut s = State::from_seed(&config, seed * 1000 + number);
        for turn in 0.. {
            let Some(seat) = s.current_player() else { break };
            let public = PublicState::new(&s);
            let mut probs = ActionProbs::new();
            if seat != 0 {
                let mut here = 0;
                let free: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(5).collect();
                // As an attacker does: a range question first.
                readable.action_prob_for_range(&public, Action::Fold, &free, &mut vec![0.0; free.len()]);
                for &h in &free {
                    probs.clear();
                    readable.action_probs(&public, h, &mut probs);
                    let file = both.file(&public, h);
                    hands += 1;
                    if !same(probs.as_slice(), &file) {
                        here += 1;
                        let turned = council::fixed::turned(&s);
                        explained += same(probs.as_slice(), &both.file(&PublicState::new(&turned), h)) as u64;
                        if shown < 1 { shown += 1; println!("deal {number} {:?} pot {} hand {h:?}: council {:?} file {:?}", s.street(), s.pot(), probs.as_slice(), file); }
                    }
                }
                if !s.board().is_empty() { after += 1; after_bad += (here > 0) as u64; }
                spots += 1; speaks += here; bad_spots += (here > 0) as u64;
                probs.clear();
                both.council().file().chances(&public, s.hole_cards(seat), &mut probs);
                let u = arena::mix(number, turn) % 10_000;
                s.apply(probs.sample(u as f64 / 10_000.0).expect("a move")).expect("legal");
            } else {
                // The attacker: folds never before the flop, calls or bets fcpa sizes.
                let l = s.legal_actions();
                let passive = if l.check { Action::Check } else { Action::Call };
                let u = arena::mix(number ^ 77, turn) % 100;
                let action = match (u, l.raise) {
                    (0..=59, _) | (_, None) => passive,
                    (60..=94, Some(r)) => { let to_call = s.max_bet() - s.bets()[0]; Action::RaiseTo((s.max_bet() + s.pot() + to_call).clamp(r.min_to, r.max_to)) }
                    (_, Some(r)) => Action::RaiseTo(r.max_to),
                };
                s.apply(action).expect("legal");
            }
        }
    }
    println!("after the flop {after} spots, {after_bad} such; of the {speaks} hands {explained} are the file's answer with the button in the first chair");
    println!("{spots} spots, {bad_spots} of them with a hand for which the council says something else; {speaks} of {hands} hands");
}

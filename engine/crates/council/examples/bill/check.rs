//! Whether the bill is what it says: a toy council against a toy file, the same cards played both ways, and the mean of the bills beside what the
//! others really won more. No strategy file is needed.

use council::cards::{mask, Starts};
use council::dice::{mix, Dice};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, EvalRanker, State};
use rayon::prelude::*;

use super::count::{bills, decisions, free};

/// Plays by its start and its pairs with the board. `loose` moves the lines, `bluffs` raises that part of the hands it would throw away.
struct Toy {
    loose: f64,
    bluffs: f64,
}

impl Strategy for Toy {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let legal = public.legal_actions();
        let starts = Starts::get();
        let pairs = public.board().iter().map(|c| hole.iter().filter(|h| *h / 4 == c / 4).count()).sum::<usize>();
        let good = 1.0 - starts.place[starts.at(hole)] + 0.35 * pairs as f64 - if public.board().is_empty() { 0.0 } else { 0.25 };
        let to = public.max_bet() + public.pot().max(2 * public.big_blind()) / 2;
        let raise = legal.raise.map(|r| Action::RaiseTo(to.clamp(r.min_to, r.max_to)));
        let (stay, go) = ((8.0 * (good - 0.62 + self.loose)).clamp(0.0, 1.0), (6.0 * (good - 0.85 + self.loose)).clamp(0.02, 0.9));
        let go = if raise.is_some() { go } else { 0.0 };
        let passive = if legal.check { Action::Check } else { Action::Call };
        let stay = if legal.check { 1.0 } else { stay };
        let bluff = if raise.is_some() { self.bluffs * (1.0 - stay * (1.0 - go) - go).max(0.0) } else { 0.0 };
        let raised = go * stay + bluff;
        out.push(passive, stay * (1.0 - go));
        if let Some(raise) = raise {
            out.push(raise, raised);
        }
        if legal.fold {
            out.push(Action::Fold, 1.0 - stay * (1.0 - go) - raised);
        }
    }
}

/// Changes something only when few are left, as a council does.
struct Late(Toy, Toy);

impl Strategy for Late {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let live = (0..public.num_players()).filter(|&p| !public.is_folded(p)).count();
        if live <= 3 { self.1.action_probs(public, hole, out) } else { self.0.action_probs(public, hole, out) }
    }
}

fn played(deal: Deal, config: &Config, us: usize, who: &dyn Strategy, file: &dyn Strategy, seed: u64) -> State {
    let mut s = State::new(config, deal).expect("different cards");
    let mut probs = ActionProbs::new();
    while let Some(p) = s.current_player() {
        probs.clear();
        let strategy = if p == us { who } else { file };
        strategy.action_probs(&PublicState::new(&s), s.hole_cards(p), &mut probs);
        let action = probs.sample(Dice::new(mix(seed, s.history().len() as u64)).unit()).expect("a move");
        s.apply(action).expect("a legal move");
    }
    s
}

pub fn check(seed: u64, hands: u64, players: usize) {
    let (file, council) = (Toy { loose: 0.0, bluffs: 0.05 }, Late(Toy { loose: 0.0, bluffs: 0.05 }, Toy { loose: 0.2, bluffs: 0.4 }));
    let one = |k: u64| -> Vec<[f64; 4]> {
        let seed = mix(seed, k);
        let (mut dice, mut used) = (Dice::new(seed), 0);
        let hole: Vec<[Card; 2]> = (0..players).map(|_| [dice.card(&mut used), dice.card(&mut used)]).collect();
        let deal = Deal::new(&hole, std::array::from_fn(|_| dice.card(&mut used))).expect("different cards");
        debug_assert!(mask(&deal.board) & mask(&hole[0]) == 0);
        let (us, config) = (0, Config::new(&vec![10_000; players], 50, 100, 0, k as usize % players).expect("a table"));
        let won = |s: &State| s.payouts(&EvalRanker).expect("over");
        let end = played(deal, &config, us, &council, &file, seed);
        let (ours, his) = (won(&end), won(&played(deal, &config, us, &file, &file, seed)));
        let free = free(&end, us);
        let mine = decisions(&end, us, &council, &file, &free);
        let bills = bills(&end, us, &mine, &free, &file, seed);
        let whole = bills.first();
        (1..players).map(|p| [(ours[p] - his[p]) as f64 / 100.0, whole.map_or(0.0, |x| x.raw[p]), whole.map_or(0.0, |x| x.calm[p]), whole.map_or(0.0, |x| x.calm[p] + x.cards[p])]).collect()
    };
    let rows: Vec<Vec<[f64; 4]>> = (0..hands).into_par_iter().map(one).collect();
    let read = |x: Vec<f64>| {
        let mean = x.iter().sum::<f64>() / x.len() as f64;
        let sd = (x.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / x.len() as f64).sqrt();
        format!("{mean:+.4} ± {:.4} (sd {sd:.2})", sd / (x.len() as f64).sqrt())
    };
    for p in 0..=players - 1 {
        let of = |k: usize| read(rows.iter().map(|x| if p == 0 { x.iter().map(|x| x[k]).sum() } else { x[p - 1][k] }).collect());
        println!("{}: really more {} | bill, raw {} | calm {} | and the cards {}", if p == 0 { "all others".into() } else { format!("player {p}  ") }, of(0), of(1), of(2), of(3));
    }
    println!("bills in {} of {hands} hands", rows.iter().filter(|x| x.iter().any(|x| x[2] != 0.0)).count());
}

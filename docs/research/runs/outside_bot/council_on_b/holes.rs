//! For COUNCIL_ON_B.md, on #351's council (put it in engine/crates/council/examples): what a file with holes, filled by a rule, does to the notes. Everybody at the table plays the formula file;
//! ours is the same file, or the same with a hole after the flop in pots nobody raised before it.
use std::sync::{Arc, Mutex};
use arena::{play_sessions, Agent, SessionConfig};
use council::agent::{agent, heard, Council, Named};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Street};
#[path = "../tests/common/toy.rs"]
mod toy;
use toy::Toy;
impl File for Toy {}
struct Holed(bool);
fn in_hole(p: &PublicState<'_>) -> bool {
    p.street() != Street::Preflop && !p.history().iter().any(|m| m.street == Street::Preflop && matches!(m.action, Action::RaiseTo(_)))
}
type Places = std::collections::HashMap<Vec<Card>, std::rc::Rc<Vec<f64>>>;
thread_local!(static KEPT: std::cell::RefCell<Places> = Default::default());
fn at([a, b]: [Card; 2]) -> usize { let (a, b) = (a.max(b) as usize, a.min(b) as usize); a * (a - 1) / 2 + b }
/// Better than this share of all hands on the board (hands that share a card with ours count too).
fn beats(hand: [Card; 2], board: &[Card]) -> f64 {
    let places = KEPT.with(|kept| {
        let mut kept = kept.borrow_mut();
        if kept.len() > 200 { kept.clear(); }
        kept.entry(board.to_vec()).or_insert_with(|| {
            let mut all = vec![];
            for a in 1..52u8 { for b in 0..a { if !board.contains(&a) && !board.contains(&b) {
                let v = [a, b].iter().chain(board).fold(eval::Hand::new(), |x, &c| x.add(eval::Card::from_index(c).unwrap())).eval().value();
                all.push((v, at([a, b])));
            } } }
            all.sort_unstable();
            let mut out = vec![0.0; 1326];
            let n = all.len();
            let mut i = 0;
            while i < n {
                let mut j = i; while j < n && all[j].0 == all[i].0 { j += 1; }
                all[i..j].iter().for_each(|x| out[x.1] = (i + j) as f64 / 2.0 / n as f64);
                i = j;
            }
            std::rc::Rc::new(out)
        }).clone()
    });
    places[at(hand)]
}
impl Strategy for Holed {
    fn action_probs(&self, p: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        if !in_hole(p) { return Toy.chances(p, hand, out); }
        let legal = p.legal_actions();
        let me = p.current_player().unwrap();
        let owed = (p.max_bet() - p.bets()[me]).min(p.stacks()[me]);
        let x = beats(hand, p.board());
        let price = owed as f64 / (p.pot() + owed) as f64;
        let bet = legal.raise.filter(|_| x > 0.75).map(|r| Action::RaiseTo((p.max_bet() + p.pot() + owed).clamp(r.min_to, r.max_to)));
        let action = bet.unwrap_or(if legal.check { Action::Check } else if x > price { Action::Call } else { Action::Fold });
        out.push(action, 1.0);
    }
}
impl File for Holed {
    fn stored(&self, p: &PublicState<'_>) -> bool { !self.0 || !in_hole(p) }
}
fn main() {
    let sessions: u64 = std::env::args().nth(1).unwrap().parse().unwrap();
    let loud = std::env::args().nth(2).unwrap_or_default();
    let plain = |f: Arc<dyn File>, n| agent(n, Arc::new(Council::new(f, Named::parse("x?kinds=none&salt=1&home=seat").unwrap().options)));
    for (name, ours, others, told) in [("no hole, against copies", false, false, false), ("hole, against copies", true, true, false), ("hole, against the player without", true, false, false), ("hole TOLD, against the player without", true, false, true), ("hole TOLD, against copies", true, true, true)] {
        let file: Arc<dyn File> = if ours { Arc::new(Holed(told)) } else { Arc::new(Toy) };
        let text = format!("x?salt=1&home=seat{loud}");
        let council = Council::new(file, Named::parse(&text).unwrap().options);
        let kinds = council.library().len();
        let at = [1u32, 10, 25, 50, 100, 150, 300];
        let open: Arc<Mutex<[(u64, u64); 7]>> = Arc::default();
        let o = Arc::clone(&open);
        let listener: council::agent::Listener = Arc::new(move |_, hands, _, notes| {
            if let Some(k) = at.iter().position(|&x| x == hands) {
                for n in notes.values() {
                    let odds = (0..kinds).map(|k| n.odds(k)).sum::<f64>() / kinds as f64;
                    let mut o = open.lock().unwrap();
                    o[k].0 += (odds >= 19.0) as u64; o[k].1 += 1;
                }
            }
        });
        let arm = heard("council", Arc::new(council), Some(listener));
        let base = plain(if ours { Arc::new(Holed(false)) } else { Arc::new(Toy) }, "plain");
        let config = SessionConfig { hands: 300, threads: 4, ..SessionConfig::new(1_316_935, sessions) };
        let five = |_: u64| -> Vec<Agent> { (0..5).map(|_| plain(if others { Arc::new(Holed(false)) } else { Arc::new(Toy) }, "other")).collect() };
        let out = play_sessions(&config, &[arm, base], &five, &|_| {}).unwrap();
        let d: Vec<f64> = out.iter().map(|r| r.bb_per_100[0] - r.bb_per_100[1]).collect();
        let n = d.len() as f64; let m = d.iter().sum::<f64>() / n;
        let se = (d.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt();
        let o = o.lock().unwrap();
        println!("{name}: council minus plain {m:+.2} +- {se:.2}; open after {}", at.iter().zip(o.iter()).map(|(h, x)| format!("{h}: {:.1}%", 100.0 * x.0 as f64 / x.1 as f64)).collect::<Vec<_>>().join(", "));
    }
}

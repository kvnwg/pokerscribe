//! The log of every candidate at every open decision (`council::ledger`), as `room --log` and `robbed` write it and `log.py` reads it.

use council::cards::{OnBoard, Starts, NO_DRAW};
use council::ledger;
use nlhe::{Action, State};

/// Whether nobody still in acts after us from the flop on.
fn last(s: &State, us: usize) -> bool {
    let (n, order) = (s.num_players(), |p: usize| (p + s.num_players() - s.button() - 1) % s.num_players());
    (0..n).all(|p| p == us || s.is_folded(p) || order(p) < order(us))
}

/// A page of the log, in big blinds: a line `D` for the decision, and a line `C` for each candidate.
pub fn paged(page: &ledger::Page, whose: &str, at: &State, us: usize, prices: &[f64], worths: Option<&[ledger::Gain]>, bb: f64) -> String {
    let starts = Starts::get();
    let hand = starts.at(at.hole_cards(us));
    let (beats, draw) = match at.board() {
        [] => (1.0 - starts.place[hand], 0),
        board => {
            let on = OnBoard::new(board);
            (on.place[hand] as f64, (board.len() < 5 && on.draw[hand] != NO_DRAW) as u8)
        }
    };
    let live = (0..6).filter(|&p| p != us && !at.is_folded(p)).count();
    let mut text = format!(
        "D,{whose},{},{},{live},{},{},{},{},{},{},{:.3},{:.3},{draw},{},{:.6}",
        page.at, at.street().index(), at.pot(), at.max_bet(), at.bets()[us], at.stacks()[us], word(page.home), word(page.chosen),
        page.bold.map_or(-1, |x| x as i32), page.paid, last(at, us) as u8, beats
    );
    for x in &page.players {
        text += &format!(";{},{:.2},{:.2}", x.hands, x.sure, x.paid);
        for (told, x) in x.told.iter().zip(&x.surprises) {
            text += &format!(",{told:.2}");
            [x.moves, x.hands].iter().for_each(|x| text += &format!(",{},{:.3},{:.3}", x.count, x.bits, x.variance));
        }
    }
    for (k, x) in page.lines.iter().enumerate() {
        text += &format!("\nC,{},{:.4},{:.4},{:.4}", word(x.action), prices.get(k).copied().unwrap_or(f64::NAN) / bb, x.copies / bb, x.file);
        let (gain, error) = worths.map_or((f64::NAN, f64::NAN), |x| x[k + 1]);
        text += &format!(",{:.4},{:.4}", gain / bb, error / bb);
        x.kinds.iter().flatten().for_each(|(gain, error)| text += &format!(",{:.4},{:.4}", gain / bb, error / bb));
    }
    text
}

/// F, X, C, or R with the chips it raises to.
pub fn word(action: Action) -> String {
    match action {
        Action::Fold => "F".into(),
        Action::Check => "X".into(),
        Action::Call => "C".into(),
        Action::RaiseTo(to) => format!("R{to}"),
    }
}

//! Recorded hands (`examples/players/recorded.rs`), on hands that nobody played.

use council::cards::{mask, Starts, HANDS};
use council::people::Moods;
use council::spot::Did;
use nlhe::Action;

#[allow(dead_code)] // The program uses all of it.
#[path = "../examples/players/recorded.rs"]
mod recorded;
use recorded::{leaves, moods, size, still_in, Look, Recorded};

/// Seat 3 raises, seat 5 with `stack` calls, and on the flop seat 3 bets two pots.
fn line(stack: u32, shown: &str, board: &str, won: &str, rest: &str) -> String {
    format!("a1|00000100|b2|1 2 3 4 5 6|10000 10000 10000 10000 10000 {stack}|50|{shown}|{board}|{won}|2:f 3:r:300 4:f 5:c 0:f 1:f {rest}")
}

const HIDDEN: &str = "-- -- -- -- -- --";

/// (seat, street, players still in, size, what they did) for each decision against a bet.
fn faced(hand: &Recorded) -> Vec<(usize, usize, usize, f64, Did)> {
    let mut all = vec![];
    hand.follow(|_, s, action| {
        if let Some(x) = size(s) {
            all.push((s.current_player().unwrap(), s.street().index(), still_in(s), x, Did::of(action)));
        }
    });
    all
}

#[test]
fn a_bet_is_as_big_as_what_it_asks_over_the_pot_before_it() {
    let hand = Recorded::of_line(&line(10_000, HIDDEN, "2c7dJh", "-", "3:r:1500 5:f")).unwrap();
    let all = faced(&hand);
    // One big blind where only the small blind lay before it, then three where the blinds lay, and at last 1,500 into 750.
    assert_eq!(all[0], (2, 0, 6, 100.0 / 50.0, Did::Fold));
    assert_eq!(all[3], (5, 0, 4, 300.0 / 150.0, Did::Call));
    assert_eq!(*all.last().unwrap(), (5, 1, 2, 2.0, Did::Fold));
    assert_eq!(all.len(), 7);
    // The bet comes back, the blinds are won.
    assert_eq!(hand.nets, [-0.5, -1.0, 0.0, 4.5, 0.0, -3.0]);
    assert_eq!(hand.entered, [false, false, false, true, false, true]);
}

#[test]
fn only_chips_that_can_be_lost_count() {
    let hand = Recorded::of_line(&line(500, HIDDEN, "2c7dJh", "-", "3:r:1500 5:c")).unwrap();
    assert_eq!(*faced(&hand).last().unwrap(), (5, 1, 2, 200.0 / 750.0, Did::Call));
    // Nobody turned cards up and the record has no winner: the callers count as even, the others as down.
    assert_eq!(hand.nets, [-0.5, -1.0, 0.0, 0.0, 0.0, 0.0]);
    let hand = Recorded::of_line(&line(500, HIDDEN, "2c7dJh", "0 0 0 1140 0 0", "3:r:1500 5:c")).unwrap();
    assert_eq!(hand.nets, [-0.5, -1.0, 0.0, 6.4, 0.0, -5.0]);
}

#[test]
fn a_hand_against_the_rules_is_left_out() {
    let why = |board: &str, rest: &str| Recorded::of_line(&line(10_000, HIDDEN, board, "-", rest)).err();
    assert_eq!(why("2c7dJh", "3:f 5:c"), Some("a fold for free"));
    assert_eq!(why("2c7dJh", "5:c 3:c"), Some("somebody else's turn"));
    assert_eq!(why("-", "3:c 5:c"), Some("a street without its cards"));
    assert_eq!(why("2c7dJh", "3:r:1500 5:r:1600"), Some("a raise of no allowed size"));
    assert_eq!(why("2c7dJh", "3:c"), Some("not played to the end"));
    assert_eq!(why("2c2cJh", "3:r:1500 5:f"), Some("a card twice"));
    // A chip or two are rounding, and then it is all in.
    let hand = Recorded::of_line(&line(500, HIDDEN, "2c7dJh", "-", "3:c 5:r:199 3:f")).unwrap();
    assert!(matches!(hand.moves[hand.moves.len() - 2], Action::RaiseTo(200)));
}

#[test]
fn notes_see_only_what_the_table_saw() {
    let up = "-- -- -- AsAh -- KdKc";
    let hand = Recorded::of_line(&line(10_000, up, "2c7dJh", "-", "3:r:1500 5:f")).unwrap();
    let look = |seat| Look::at(&hand, seat, &Moods::default());
    assert_eq!(look(3).seen.iter().map(|o| o.did).collect::<Vec<_>>(), [Did::Raise, Did::Raise]);
    assert!(look(3).shown.is_some() && look(3).board.len() == 3);
    // Whoever folds shows nothing, even if the record has the cards, and before the flop either.
    assert!(look(5).shown.is_none() && look(0).shown.is_none() && look(0).seen.len() == 1);
    // Twice this hand: seat 5 is six big blinds down, and entered both times.
    let now = moods([&hand, &hand].into_iter(), 6);
    assert_eq!((now[2], now[5]), (0.06, 0.0));
}

#[test]
fn a_hand_is_rarer_when_somebody_else_likely_holds_its_cards() {
    let hands = &Starts::get().hands;
    let weights: Vec<f64> = (0..HANDS).map(|i| ((i * 7919) % 13) as f64).collect();
    let (quick, all) = (leaves(&weights), weights.iter().sum::<f64>());
    for i in (0..HANDS).step_by(97) {
        let slow: f64 = hands.iter().zip(&weights).filter(|(h, _)| mask(&h[..]) & mask(&hands[i]) == 0).map(|x| x.1).sum();
        assert!((quick[i] - slow / all).abs() < 1e-12);
    }
}

//! Hands are read the way people read them.

use folk::held::{draw, kind, made, start, DRAWS, DRAW_NAMES, KINDS, MADE_NAMES, STARTS};
use nlhe::{parse_card, Card};

fn cards(text: &str) -> Vec<Card> {
    let two = |i: usize| parse_card(&text[2 * i..2 * i + 2]).unwrap();
    (0..text.len() / 2).map(two).collect()
}

fn read(hole: &str, board: &str) -> (&'static str, &'static str) {
    let (h, b) = (cards(hole), cards(board));
    let m = made([h[0], h[1]], &b);
    let turned = kind([h[1], h[0]], &b);
    assert_eq!(turned, kind([h[0], h[1]], &b), "the order of the two cards doesn't matter");
    (MADE_NAMES[m], DRAW_NAMES[draw([h[0], h[1]], &b, m)])
}

#[test]
fn made_hands() {
    for (hole, board, what) in [
        ("7c2d", "KsTh5c", "nothing"),
        ("Jc2d", "Ts7h5c", "one card over the board"),
        ("QcJd", "Ts7h5c", "two cards over the board"),
        ("Ac3d", "KsTh5c", "ace high"),
        ("AcQd", "KsTh5c", "ace high, good kicker"),
        ("3c3d", "KsTh5c", "pocket pair under the board"),
        ("5c4d", "KsTh5h", "bottom pair"),
        ("5c4d", "KsTh5h2c", "third pair"),
        ("Tc4d", "KsTh5h", "second pair"),
        ("TcAd", "KsTh5h", "second pair, good kicker"),
        ("Kc4d", "KsTh5h", "top pair, weak kicker"),
        ("Kc9d", "KsTh5h", "top pair, fair kicker"),
        ("KcQd", "KsTh5h", "top pair, good kicker"),
        ("9c9d", "8sTh5h", "second pair, good kicker"),
        ("9c9d", "8s7h5h", "pair over the board, to tens"),
        ("AcAd", "KsTh5h", "pair over the board, jacks up"),
        ("Tc5d", "KsTh5h", "two pair"),
        ("KcTd", "KsTh5h", "top two pair"),
        ("Tc5d", "KsThTd", "trips, weak kicker"),
        ("TcAd", "KsThTd", "trips, good kicker"),
        ("5c5d", "KsTh5h", "a set"),
        ("6c5d", "7s8h9h", "a straight"),
        ("JcTd", "7s8h9h", "the best straight"),
        ("Ac2d", "3s4h5h", "a straight"),
        ("8h2h", "KhTh5h", "a low flush"),
        ("Jh2h", "KhTh5h", "a high flush"),
        ("Ah2h", "KhTh5h", "the best flush"),
        ("7c7d", "KsKh7h", "a small full house"),
        ("KcTd", "KsThKh", "a full house"),
        ("KcKd", "KsThKh", "four of a kind or better"),
        ("7c2d", "KsQhJcTd9s", "the board's own"),
        ("Ac2d", "KsQhJcTd9s", "the best straight"),
        ("7c2d", "KsKhKcThTd", "the board's own"),
        ("7c2d", "AhKhQh9h3h", "the board's own"),
    ] {
        assert_eq!(read(hole, board).0, what, "{hole} on {board}");
    }
}

#[test]
fn draws() {
    for (hole, board, what) in [
        ("9c8d", "7s6h2c", "an open straight draw"),
        ("9c8d", "6s5h2c", "a gutshot"),
        ("Qh2h", "KhTh5c", "a flush draw"),
        ("Ah2h", "KhTh5c", "the best flush draw"),
        ("QhJh", "KhTh5c", "a flush and a straight draw"),
        ("Qh2h", "Kh8c5c", "three to a flush"),
        ("Qh2h", "Kh8c5c4d", "no draw"),
        ("9c8d", "7s6h2cKdKs", "no draw"),
        ("Ac2d", "KsQhJc3d", "a gutshot"),
        ("7c2d", "KsQhJc", "no draw"),
    ] {
        assert_eq!(read(hole, board).1, what, "{hole} on {board}");
    }
}

#[test]
fn every_kind_has_a_number() {
    let mut starts = vec![0; STARTS];
    for a in 0..52u8 {
        for b in 0..a {
            starts[start([a, b])] += 1;
        }
    }
    assert!(starts.iter().all(|n| [4, 6, 12].contains(n)));
    // Every hand on some boards has a kind in range, and the river has no draws.
    let mut rng = nlhe::Rng::new(3);
    for _ in 0..3000 {
        let mut deck: Vec<Card> = (0..52).collect();
        rng.shuffle(&mut deck);
        for n in 3..=5 {
            let k = kind([deck[0], deck[1]], &deck[2..2 + n]);
            assert!(k < KINDS && (n < 5 || k % DRAWS == 0));
        }
    }
}

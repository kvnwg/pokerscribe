//! `exam::recorded`: hands from somewhere else, with every card known. What goes in comes out again, nobody behind a chair sees a card that wasn't turned
//! up, and the guess that is scored is the guess the thinker really makes.

mod strangers;

use std::sync::Arc;

use arena::Agent;
use council::agent::{Council, Fixed, Options};
use council::File;
use exam::recorded::{foresee, gifts, guesses, session, side, told, turned_up, watch, Played, KINDS, SEATS, SHARES};
use exam::tables::Kind;
use exam::truth::Shared;
use lbr::{card_mask, combo_index, PublicState, NUM_COMBOS};
use search::council_river::Mix;
use strangers::{over, Cards};

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const SEED: u64 = 1_316_606;

fn weak() -> Vec<Played> {
    let file: Shared = Arc::new(toy::Toy);
    session(&file, &exam::table(Kind::Formula, SEED, 0).unwrap(), SEED, 0, 0, 60)
}

fn council() -> Arc<Council> {
    let fixed = Fixed { home: false, ..Fixed::salted(1) };
    Arc::new(Council::new(Arc::new(toy::Toy), Options { fixed: Some(fixed), notes: true, gate: true, ..Options::default() }))
}

#[test]
fn a_hand_comes_back_as_it_was_written() {
    let hands = weak();
    for hand in &hands {
        let line = hand.line();
        let again = Played::of_line(&line).unwrap();
        assert_eq!(again.line(), line);
        assert_eq!((again.end.history(), again.up, again.seen), (hand.end.history(), hand.up, hand.seen));
        let mut moves = 0;
        again.follow(|s, seat, action| {
            assert_eq!((s.current_player(), s.history().len()), (Some(seat), moves));
            assert_eq!(again.end.history()[moves].action, action);
            moves += 1;
        });
        assert_eq!(moves, hand.end.history().len());
        // Other stacks than the ones that were written down are found out, and so is a move too few.
        let mut v: serde_json::Value = serde_json::from_str(&line).unwrap();
        v["end"][0] = (v["end"][0].as_u64().unwrap() + 1).into();
        assert!(Played::of_line(&v.to_string()).is_err());
        let mut v: serde_json::Value = serde_json::from_str(&line).unwrap();
        v["moves"].as_array_mut().unwrap().pop();
        assert!(Played::of_line(&v.to_string()).is_err());
    }
    assert!(hands.iter().any(|h| h.seen < 5) && hands.iter().any(|h| h.showdown() != 0));
}

/// Chairs 0 and 1 go to a showdown on 2c 7d 9h Jc 3s, the button in chair 5, with these cards and these moves on the river.
fn river(hole: [&str; 2], moves: &[&str]) -> u8 {
    let mut all = vec!["f"; 4];
    all.extend(["c", "c"]);
    all.extend(["c"; 4]);
    all.extend(moves);
    let hand = serde_json::json!({
        "session": 0, "place": 0, "ids": [0, 1, 2, 3, 4, 5], "button": 5, "hole": [hole[0], hole[1], "4c4d", "5c5d", "6c6d", "8c8d"], "board": "2c7d9hJc3s",
        "moves": all, "up": [false, false, false, false, false, false],
    });
    turned_up(&Played::of_line(&hand.to_string()).unwrap().end)
}

#[test]
fn only_who_has_to_turns_the_cards_up() {
    // Nobody bet: the first from the button on shows, the next only if the hand is as good.
    assert_eq!(river(["AsAh", "KsKh"], &["c", "c"]), 0b01);
    assert_eq!(river(["KsKh", "AsAh"], &["c", "c"]), 0b11);
    assert_eq!(river(["AsKh", "AdKc"], &["c", "c"]), 0b11);
    // The one who bet shows first.
    assert_eq!(river(["KsKh", "AsAh"], &["c", "r100", "c"]), 0b10);
    assert_eq!(river(["AsAh", "KsKh"], &["c", "r100", "c"]), 0b11);
    // Everybody shows if somebody is all in, and nobody if there was no showdown.
    assert_eq!(river(["AsAh", "KsKh"], &["r9900", "c"]), 0b11);
    assert_eq!(river(["AsAh", "KsKh"], &["r100", "f"]), 0b00);
}

#[test]
fn a_guess_is_scored_against_any_hand() {
    let dead = (1u64 << 20) - 1;
    let n = 32 * 31 / 2;
    let (real, wrong) = (combo_index(40, 41), combo_index(42, 43));
    let flat = vec![0.3; NUM_COMBOS];
    let (bits, believed, hands) = told(&flat, dead, real);
    assert!(bits.abs() < 1e-9 && believed.abs() < 1e-9 && hands == n);
    let mut sure = vec![0.0; NUM_COMBOS];
    sure[real] = 2.0;
    // A hand that can't be there doesn't count, whatever it is given.
    sure[combo_index(3, 4)] = 5.0;
    let (bits, believed, _) = told(&sure, dead, real);
    assert!((bits - (n as f64).log2()).abs() < 1e-9 && (believed - bits).abs() < 1e-9);
    let missed = told(&sure, dead, wrong).0;
    assert!((missed - (n as f64 * 1e-6).log2()).abs() < 1e-9, "{missed}");
    assert_eq!(told(&vec![0.0; NUM_COMBOS], dead, real), (0.0, 0.0, n));
}

/// With a share of 20% the scored guess is, hand for hand, the one the thinker starts its solve from.
#[test]
fn the_guess_is_the_thinkers_own() {
    let (plain, today) = (over("&blind=0"), over("&blind=0.2"));
    let share = SHARES.iter().position(|&x| x == 0.2).unwrap();
    let mut checked = [0; 3];
    for hand in weak() {
        let all = guesses(&hand, &plain);
        let mut left = all.iter();
        let mut street = nlhe::Street::Preflop;
        hand.follow(|s, _, _| {
            if s.street() == street {
                return;
            }
            street = s.street();
            for guess in left.clone().take_while(|g| g.street == street.index()) {
                left.next();
                let ranges = today.guess_at(&PublicState::new(s), street, guess.me);
                let theirs = s.hole_cards(guess.other);
                let dead = card_mask(s.board()) | card_mask(&s.hole_cards(guess.me));
                let (bits, believed, hands) = told(ranges.seat(guess.other), dead, combo_index(theirs[0], theirs[1]));
                assert!((bits - guess.told[share]).abs() < 1e-9 && (believed - guess.believed[share]).abs() < 1e-9 && hands == guess.hands, "{guess:?} {bits} {believed}");
                checked[street.index() - 1] += 1;
            }
        });
        assert!(left.next().is_none());
    }
    assert!(checked.iter().all(|&n| n >= 10), "{checked:?}");
}

/// Every hand once more, with other cards for everybody who never turned them up. `None`: the hand ends as it did, and nobody hid anything.
fn others_cards(hand: &Played, me: usize) -> Option<Played> {
    let known = |seat: usize| seat == me || hand.up >> seat & 1 == 1;
    let s = &hand.end;
    let keep = (0..SEATS).filter(|&x| known(x)).fold(card_mask(&s.board()[..hand.seen]), |m, x| m | card_mask(&s.hole_cards(x)));
    let mut v: serde_json::Value = serde_json::from_str(&hand.line()).unwrap();
    v.as_object_mut().unwrap().remove("end");
    // The cards of all who hid them, handed round by one.
    let hidden: Vec<usize> = (0..SEATS).filter(|&x| !known(x)).collect();
    let cards: Vec<String> = hidden.iter().map(|&x| v["hole"][x].as_str().unwrap().to_string()).collect();
    for (k, &seat) in hidden.iter().enumerate() {
        v["hole"][seat] = cards[(k + 1) % cards.len()].clone().into();
    }
    let out = Played::of_line(&v.to_string()).unwrap();
    assert_eq!(keep & (0..SEATS).filter(|&x| !known(x)).fold(0, |m, x| m | card_mask(&out.end.hole_cards(x))), 0);
    // What the chair won has to stay the same, or it did see something.
    let net = |h: &Played| h.end.payouts(&nlhe::EvalRanker).unwrap()[me];
    (hidden.len() > 1 && net(&out) == net(hand)).then_some(out)
}

#[test]
fn nobody_behind_a_chair_sees_a_card_that_was_not_turned_up() {
    let (council, hands) = (council(), weak());
    let mixes = [Mix::parse("posterior").unwrap()];
    let (mut changed, mut guessed) = (0, 0);
    for me in 0..SEATS {
        let other: Vec<Played> = hands.iter().map(|h| others_cards(h, me).inspect(|_| changed += 1).unwrap_or_else(|| h.clone())).collect();
        let (a, guess_a) = watch(&hands, &[me], &council, false, &mixes);
        let (b, guess_b) = watch(&other, &[me], &council, false, &mixes);
        assert_eq!(a, b);
        assert_eq!(guess_a.len(), guess_b.len());
        guessed += guess_a.len();
        for (x, y) in guess_a.iter().zip(&guess_b) {
            assert_eq!((x.place, x.street, x.other, &x.believed), (y.place, y.street, y.other, &y.believed));
        }
        // It opened against somebody, or this test would say nothing; and with every showdown seen it has other notes.
        let open: u32 = a.pairs.iter().flatten().map(|row| row[1]).sum();
        assert!(open > 0);
        assert_ne!(a.last, watch(&hands, &[me], &council, true, &mixes).0.last);
    }
    assert!(changed > 200 && guessed > 10, "{changed} hands with other cards, {guessed} guesses");
}

/// The onlooker is the bot itself: at a table where it plays, it says the moves that it made.
#[test]
fn the_onlooker_would_do_what_the_council_does() {
    let council = council();
    let file: Shared = Arc::new(toy::Toy);
    let copies: Vec<Agent> = vec![search::play::strategy_agent("copy", Arc::clone(&file)); SEATS - 1];
    let hands = session(&file, &copies, SEED, 1, 0, 40);
    // Among copies of its own file it never opens.
    let (seen, guessed) = watch(&hands, &[0, 1, 2, 3, 4, 5], &council, true, &[]);
    assert!(guessed.is_empty());
    assert_eq!(seen.pairs.iter().flatten().map(|row| row[0]).sum::<u32>(), 40 * 30);
    assert_eq!(seen.pairs.iter().flatten().map(|row| row[1]).sum::<u32>(), 0);
    let decisions: f64 = seen.decisions.iter().map(|row| row[0]).sum();
    assert_eq!(decisions as usize, hands.iter().map(|h| h.end.history().len()).sum::<usize>());
    assert!(seen.decisions.iter().all(|row| row[1..] == [0.0; 3]));
    assert_eq!([0, 1].map(|x| seen.last[x][0]), [5.0, 25.0]);
}

#[test]
fn a_file_foresees_its_own_moves_as_well_as_it_expects() {
    let file: Shared = Arc::new(Cards { turned: false });
    let other: Shared = Arc::new(Cards { turned: true });
    let copies: Vec<Agent> = vec![search::play::strategy_agent("copy", Arc::clone(&file)); SEATS - 1];
    let hands = session(&file, &copies, SEED, 2, 0, 400);
    let rows: Vec<_> = hands.iter().flat_map(|h| foresee(h, &[Arc::clone(&file), Arc::clone(&other)])).collect();
    assert_eq!(rows.len(), hands.iter().map(|h| h.end.history().len()).sum::<usize>());
    let n = rows.len() as f64;
    for (what, expects) in [(0, 1), (2, 3)] {
        let gaps: Vec<f64> = rows.iter().map(|r| r.by[0][what] - r.by[0][expects]).collect();
        let mean = gaps.iter().sum::<f64>() / n;
        let error = (gaps.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / n / n).sqrt();
        assert!(mean.abs() < 4.0 * error, "{mean} +- {error}");
        // Another file foresees them worse, and worse than it expects.
        let away = rows.iter().map(|r| r.by[1][what] - r.by[1][expects]).sum::<f64>() / n;
        assert!(away < -0.05, "{away}");
        assert!(rows.iter().map(|r| r.by[0][what] - r.by[1][what]).sum::<f64>() / n > 0.05);
    }
    assert!((0..KINDS).all(|k| rows.iter().any(|r| r.kind == k)));
    assert!(rows.iter().all(|r| r.by[0][0] >= r.by[0][2] - 1e-9), "the size of a raise can only make it harder");
}

#[test]
fn everybody_at_a_showdown_gets_an_account() {
    let council = council();
    let hands = weak();
    let all: Vec<_> = hands.iter().flat_map(|h| gifts(h, &council)).collect();
    assert_eq!(all.len(), hands.iter().map(|h| h.showdown().count_ones() as usize).sum::<usize>());
    assert_eq!(all.iter().filter(|x| x.1).count(), hands.iter().map(|h| h.up.count_ones() as usize).sum::<usize>());
    assert!(all.iter().any(|x| x.2 != 0.0));
    assert_eq!((side(0), side(1), side(5)), (0, 1, 1));
}

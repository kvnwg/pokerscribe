//! Models that fold to big bets more often than they say (`council::shy`).

use council::agent::{corrected, Named, Trial};
use council::cards::{OnBoard, Starts, HANDS};
use council::dice::Dice;
use council::models::{library, Boards, Kind, Memo, Model};
use council::shy::{left, size, ByKind, SIZES};
use council::spot::{Did, Facts, Seen};
use nlhe::{card, Action, Config, Deal, State};

#[allow(dead_code)] // Other programs use the rest.
#[path = "../examples/players/recorded.rs"]
mod recorded;

/// Heads up on a flop of 2c 7d Jh, 6 big blinds in the middle, seat 0 has bet `bet`, and seat 1 with `stack` in all is to act.
fn facing(bet: u32, stack: u32) -> State {
    let deal = Deal::new(&[[0, 1], [2, 3]], [card(0, 0) + 4, card(5, 1), card(9, 2), card(3, 3), card(4, 3)]).unwrap();
    let mut s = State::new(&Config::new(&[20_000, stack], 50, 100, 0, 1).unwrap(), deal).unwrap();
    while s.board().is_empty() {
        let me = s.current_player().unwrap();
        let go = if s.bets()[me] == 300 || s.max_bet() == 300 { Action::Call } else { Action::RaiseTo(300) };
        s.apply(go).unwrap();
    }
    if s.current_player() == Some(1) {
        s.apply(Action::Check).unwrap();
    }
    s.apply(Action::RaiseTo(bet)).unwrap();
    s
}

fn shy() -> ByKind {
    ByKind::of_words("0:0:1:2:3:4").unwrap()
}

#[test]
fn a_size_is_what_the_recorded_hands_call_it() {
    for (bet, stack, class) in [(200, 20_000, 0), (360, 20_000, 0), (600, 20_000, 1), (900, 20_000, 2), (1_200, 20_000, 3), (1_800, 20_000, 3), (3_600, 20_000, 4), (3_700, 20_000, 5), (9_000, 700, 1)] {
        let s = facing(bet, stack);
        assert_eq!(s.current_player(), Some(1));
        let x = recorded::size(&s).unwrap();
        assert_eq!(size(&Facts::of(&s)), Some(class), "{x} pots");
        assert_eq!([0.61, 1.01, 1.51, 3.01, 6.01].iter().filter(|e| x >= **e).count(), class);
    }
}

#[test]
fn it_folds_more_to_big_bets_and_the_worst_hands_first() {
    let kinds = Kind::ALL;
    let plain = library(&kinds, 1, None);
    let models = corrected(plain.clone(), &kinds, &shy());
    for (bet, c) in [(600, None), (2_400, Some(3.0))] {
        let s = facing(bet, 20_000);
        let on = OnBoard::new(s.board());
        let mut boards = Boards::default();
        boards.see(s.board());
        let seen = |did| Seen { did, ..Seen::new(&s, Action::Fold) };
        for (before, after) in plain.iter().zip(&models).flat_map(|(a, b)| a.iter().zip(b).step_by(23)) {
            let ask = |m: &Model, did| {
                let mut w = vec![1.0; HANDS];
                w[7] = 0.0;
                m.weigh(&boards, &seen(did), &mut w);
                w
            };
            let [was, now] = [before, after].map(|m| [Did::Fold, Did::Call, Did::Raise].map(|did| ask(m, did)));
            for i in (0..HANDS).step_by(11).filter(|&i| i != 7 && on.place[i] > 0.0) {
                let stays = c.map_or(1.0, |c| left(c, on.place[i] as f64));
                assert!((now[1][i] - was[1][i] * stays).abs() < 1e-12 && (now[2][i] - was[2][i] * stays).abs() < 1e-12);
                assert!((now[0][i] - (1.0 - (1.0 - was[0][i]) * stays)).abs() < 1e-12);
                // One hand and all hands say the same, as nearly as they do for the model as it was.
                for (did, (was, now)) in [Did::Fold, Did::Call, Did::Raise].into_iter().zip(was.iter().zip(&now)) {
                    let off = |m: &Model, w: &[f64]| (m.chance(&boards, &seen(did), i) - w[i]).abs();
                    assert!(off(after, now) <= off(before, was) + 1e-9, "{before:?} {did:?}: {} {}", off(after, now), off(before, was));
                }
            }
            assert_eq!(now[0][7], 0.0);
        }
    }
    assert_eq!((left(3.0, 1.0), left(0.0, 0.2)), (1.0, 1.0));
}

#[test]
fn it_plays_as_it_says() {
    let kinds = [Kind::Amateurs, Kind::Doubles];
    let models = corrected(library(&kinds, 1, None), &kinds, &shy());
    let s = facing(2_400, 20_000);
    let on = OnBoard::new(s.board());
    let mut boards = Boards::default();
    boards.see(s.board());
    // A hand in the upper middle, and one of the best.
    let starts = Starts::get();
    let hand = |from: f32| (0..HANDS).filter(|&i| starts.hands[i].iter().all(|c| !s.board().contains(c))).filter(|&i| on.place[i] >= from).min_by(|&a, &b| on.place[a].total_cmp(&on.place[b])).unwrap();
    for i in [hand(0.75), hand(0.97)] {
        for model in models.iter().flat_map(|x| x.iter().step_by(40)) {
            let says = 1.0 - model.chance(&boards, &Seen::new(&s, Action::Fold), i);
            let n = 4_000;
            let stays = (0..n).filter(|&k| model.act(&s, starts.hands[i], &mut Memo::default(), &mut Dice::new(k)) != Action::Fold).count() as f64 / n as f64;
            // It guesses its place from twenty hands, so a little is off.
            assert!((stays - says).abs() < 0.08, "{stays} and {says}");
        }
    }
}

#[test]
fn it_is_off_unless_a_name_asks_for_it() {
    assert_eq!(Trial::default().shy, None);
    let (trial, rest) = Trial::split("salt=1&shy=G0:0:1:2:3:4_R1:1:1:1:1:1&pays=0.15").unwrap();
    assert_eq!(rest, "salt=1&pays=0.15");
    let shy = trial.shy.unwrap();
    assert_eq!(shy.of(Kind::Invented).0, [0.0, 0.0, 1.0, 2.0, 3.0, 4.0]);
    assert_eq!((shy.of(Kind::Amateurs).0, shy.of(Kind::Doubles).0, shy.of(Kind::Learned).0), ([1.0; SIZES], [0.0; SIZES], [0.0; SIZES]));
    for wrong in ["shy=", "shy=1:2", "shy=X0:0:0:0:0:0", "shy=-1:0:0:0:0:0", "shy=P1:1:1:1:1:1"] {
        assert!(Trial::split(wrong).is_err(), "{wrong}");
    }
    // A name may ask for it too, beside all the other words of the next version. Without the word it is the council as it was.
    let named = |words: &str| Named::parse(words).map(|x| x.trial);
    let all = "file?salt=1&pays=0.15&agree=off&bluffs=agree&debts=on&shy=G0.49:1.1:1.75:2.86:3.74:7.89_R1:1:1:1:1:1";
    let got = named(all).unwrap();
    assert!(!got.agree && got.debts && got.shy.unwrap().of(Kind::Invented).0[5] == 7.89);
    assert_eq!(named("file?salt=1&pays=0.15").unwrap().shy, None);
    assert!(named("file?shy=1:1:1:1:1:1").is_err(), "a fixed council only");
    // Kinds without a correction are the very same models.
    let kinds = [Kind::Doubles, Kind::Amateurs];
    let models = corrected(library(&kinds, 1, None), &kinds, &shy);
    assert!(matches!(models[0][0], Model::Double(0)) && matches!(models[1][0], Model::Shy(..)));
}

//! The open books say what the exam's weak players do, exactly.

use arena::{mix, Player, View};
use exam::open_book::{hands, Open};
use exam::{table, Kind};
use nlhe::{Action, Config, Deal, State};

const SEED: u64 = 1_316_605;

fn game(button: usize) -> Config {
    Config::new(&[10_000; 6], 50, 100, 0, button).expect("a table")
}

/// The states of a hand between the five of a table and a player who calls.
fn spots(kind: Kind, number: u64) -> Vec<(State, usize)> {
    let mut five: Vec<Box<dyn Player>> = table(kind, SEED, number / 4).unwrap().iter().map(|a| a.player()).collect();
    let mut s = State::from_seed(&game(number as usize % 6), mix(SEED, number));
    let mut out = vec![];
    while let Some(p) = s.current_player() {
        let view = View::new(&s, p, mix(number, p as u64));
        let action = if p == 5 { view.check_or_call() } else { five[p].act(&view) };
        if p != 5 {
            out.push((s.clone(), p));
        }
        s.apply(action).expect("a legal move");
    }
    out
}

fn which(action: Action) -> usize {
    match action {
        Action::Fold => 0,
        Action::Check => 1,
        Action::Call => 2,
        Action::RaiseTo(_) => 3,
    }
}

/// The same five sit there, and each makes the same move with the same dice.
#[test]
fn an_open_book_is_the_player_at_the_table() {
    for kind in Kind::ALL {
        for number in 0..60 {
            let mut five: Vec<Box<dyn Player>> = table(kind, SEED, number / 4).unwrap().iter().map(|a| a.player()).collect();
            let open = Open::table(kind, SEED, number / 4).unwrap();
            for (s, p) in spots(kind, number) {
                for dice in 0..4 {
                    let view = View::new(&s, p, dice);
                    assert_eq!(open[p].act(&view), five[p].act(&view), "{kind:?} {number}");
                }
            }
        }
    }
}

/// The chances add up to 1, and they are those of the player who is asked many times.
#[test]
fn the_chances_are_the_players_own() {
    const ASKED: u64 = 1500;
    for kind in Kind::ALL {
        let (mut compared, mut mixed, mut off) = (0, 0, 0.0);
        for number in 0..24 {
            let open = Open::table(kind, SEED, number / 4).unwrap();
            for (i, (s, p)) in spots(kind, number).into_iter().enumerate() {
                // The hand that is held, and another one.
                let free = |h: &[u8; 2]| s.deal().hole.iter().take(6).enumerate().all(|(q, x)| q == p || !(x.contains(&h[0]) || x.contains(&h[1])))
                    && !s.deal().board.contains(&h[0]) && !s.deal().board.contains(&h[1]);
                let other = *hands().iter().cycle().skip(mix(number, i as u64) as usize % 1326).find(|h| free(h)).unwrap();
                for hand in [s.hole_cards(p), other] {
                    let mut hole = s.deal().hole;
                    hole[p] = hand;
                    let s = s.with_deal(Deal { hole, board: s.deal().board }).expect("different cards");
                    let view = View::new(&s, p, 0);
                    let said = open[p].chances(&view, hand);
                    assert!((said.iter().sum::<f64>() - 1.0).abs() < 1e-9, "{said:?}");
                    let mut did = [0u64; 4];
                    (0..ASKED).for_each(|dice| did[which(open[p].act(&View::new(&s, p, mix(7, dice))))] += 1);
                    let did = did.map(|n| n as f64 / ASKED as f64);
                    for (x, y) in said.iter().zip(did) {
                        assert!((x - y).abs() < 0.065, "{kind:?}: said {said:?}, did {did:?}, at {:?} with {hand:?}", s.history());
                        let spread = x * (1.0 - x) / ASKED as f64;
                        if spread > 0.0 {
                            mixed += 1;
                            off += (x - y).powi(2) / spread;
                        } else {
                            assert_eq!(*x, y, "never or always means it");
                        }
                    }
                    compared += 1;
                }
            }
        }
        // The squares of so many standard numbers average 1.
        let average = off / mixed as f64;
        println!("{kind:?}: {compared} hands, {mixed} mixed chances, {average:.3}");
        assert!(compared > 200 && mixed > 100 && (0.8..1.2).contains(&average), "{kind:?}: {average}");
    }
}

/// Only tuning tables are opened, and the loosest amateurs are what their name says.
#[test]
fn judging_tables_stay_shut() {
    for seed in [1_316_701, 1_316_800, 1_316_801, 1_316_900, 5] {
        assert!(Open::table(Kind::Formula, seed, 0).is_err());
        assert!(Open::loose_table(seed, 0).is_err());
    }
    for number in 0..20 {
        for x in Open::loose_table(SEED, number).unwrap() {
            let Open::Amateur(x) = x else { panic!("an amateur") };
            assert!(x.plays >= 0.5 && x.pays[1] >= 0.29);
        }
    }
}

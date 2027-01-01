//! How files play, each alone among five of the same file: `docs/research/runs/strong_map/library/README.md`, line 4. A look, no strength.
//!
//! `style SEED SESSIONS HANDS THREADS TABLE NAME=AGENT...`: a JSON line for each. TABLE and AGENT are agents by name (`blueprint:...`). All files get the same cards.
//! Of a hand on the river: its chance to beat any hand (equity against every other pair of cards alike). A bluff is a bet with less than 0.35 of it, for value one with more than 0.7.
use std::sync::Mutex;

use arena::{play_sessions, SessionConfig, SessionSeen};
use nlhe::{Action, Config, State, Street};
use serde_json::json;

fn strength(hole: [nlhe::Card; 2], board: &[nlhe::Card]) -> f64 {
    let dead: u64 = hole.iter().chain(board).fold(0, |m, &c| m | 1 << c);
    let card = |c: nlhe::Card| eval::Card::from_index(c).expect("a card");
    let laid = board.iter().fold(eval::Hand::new(), |h, &c| h.add(card(c)));
    let of = |a: nlhe::Card, b: nlhe::Card| laid.add(card(a)).add(card(b)).eval7();
    let ours = of(hole[0], hole[1]);
    let (mut won, mut all) = (0.0, 0.0);
    for a in 0..52u8 {
        for b in a + 1..52 {
            if dead >> a & 1 == 0 && dead >> b & 1 == 0 {
                let his = of(a as nlhe::Card, b as nlhe::Card);
                all += 1.0;
                won += if ours > his { 1.0 } else if ours == his { 0.5 } else { 0.0 };
            }
        }
    }
    won / all
}

/// hands, played, raised before the flop, flop seen, shown; then by street 0 to 3 four each: a raise or bet faced, folded to it, called, raised; then by street after the flop two each: could bet, did;
/// then the river: bets, of them bluffs, of them for value, the sum of size over pot of all bets after the flop, their number.
/// At the end, before and after the flop three each: raised back after a raise or bet of his own on this street, folded to it, called.
/// Then on the river, with nothing to call yet, two each: held a hand that is weak (would be a bluff), bet it; held a strong one (would be for value), bet it.
const N: usize = 5 + 16 + 6 + 3 + 2 + 6 + 4;

fn count(s: &State, seat: usize, c: &mut [f64; N]) {
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let (mut played, mut raised, mut gone, mut bold) = (false, false, false, [false; 4]);
    for m in s.history() {
        if m.seat as usize == seat {
            let street = at.board().len().saturating_sub(2).min(3);
            let raises = matches!(m.action, Action::RaiseTo(_));
            if at.street() == Street::Preflop {
                played |= raises || m.action == Action::Call;
                raised |= raises;
            }
            // Before the flop the big blind alone is no raise.
            let faces = at.max_bet() > if street == 0 { at.big_blind() } else { at.bets()[seat] };
            gone |= at.street() == Street::Preflop && m.action == Action::Fold;
            if faces && bold[street] {
                let k = if street == 0 { 32 } else { 35 };
                c[k] += 1.0;
                c[k + 1] += (m.action == Action::Fold) as u8 as f64;
                c[k + 2] += (m.action == Action::Call) as u8 as f64;
            }
            bold[street] |= raises;
            if faces {
                let k = 5 + 4 * street;
                c[k] += 1.0;
                c[k + 1] += (m.action == Action::Fold) as u8 as f64;
                c[k + 2] += (m.action == Action::Call) as u8 as f64;
                c[k + 3] += raises as u8 as f64;
            } else if street > 0 {
                let k = 21 + 2 * (street - 1);
                c[k] += 1.0;
                c[k + 1] += raises as u8 as f64;
                let x = if street == 3 { strength(s.hole_cards(seat), at.board()) } else { 0.5 };
                if x < 0.35 || x > 0.7 {
                    let k = if x < 0.35 { 38 } else { 40 };
                    c[k] += 1.0;
                    c[k + 1] += raises as u8 as f64;
                }
                if let Action::RaiseTo(to) = m.action {
                    c[30] += to as f64 / at.pot() as f64;
                    c[31] += 1.0;
                    if street == 3 {
                        c[27] += 1.0;
                        c[28] += (x < 0.35) as u8 as f64;
                        c[29] += (x > 0.7) as u8 as f64;
                    }
                }
            }
        }
        at.apply(m.action).expect("a legal move");
    }
    let flop = s.board().len() >= 3 && !gone;
    c[0] += 1.0;
    c[1] += played as u8 as f64;
    c[2] += raised as u8 as f64;
    c[3] += flop as u8 as f64;
    c[4] += (flop && !s.is_folded(seat) && s.active_mask().count_ones() >= 2) as u8 as f64;
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let ([seed, sessions, hands, threads, table], who) = a.split_first_chunk().expect("five words and the files");
    let named = |x: &str| search::agents::agent(x, 0, &nlhe::Rake::NONE).unwrap_or_else(|e| panic!("{x}: {e}"));
    let five = named(table);
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    for x in who {
        let (name, agent) = x.split_once('=').expect("NAME=AGENT");
        let counts = Mutex::new([0.0; N]);
        let seen = |x: SessionSeen<'_>| {
            let seat = x.ids.iter().position(|&id| id == 0).expect("it sits somewhere");
            count(&x.hand.state, seat, &mut counts.lock().expect("no thread has died"));
        };
        let rows = play_sessions(&config, &[named(agent)], &|_| vec![five.clone(); 5], &seen).expect("a table");
        let c = counts.into_inner().expect("no thread has died");
        let won: Vec<f64> = rows.iter().map(|r| r.bb_per_100[0]).collect();
        let (n, mean) = (won.len() as f64, won.iter().sum::<f64>() / won.len() as f64);
        let error = (won.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / (n - 1.0).max(1.0) / n).sqrt();
        let part = |a: usize, b: usize| (1000.0 * c[a] / c[b].max(1.0)).round() / 10.0;
        let faced = |s: usize| json!({"faced": c[5 + 4 * s], "folds": part(6 + 4 * s, 5 + 4 * s), "calls": part(7 + 4 * s, 5 + 4 * s), "raises": part(8 + 4 * s, 5 + 4 * s)});
        println!("{}", json!({"name": name, "hands": c[0], "plays": part(1, 0), "raises_first": part(2, 0), "flops": part(3, 0), "shows": part(4, 3), "against_a_raise": faced(0), "against_a_bet": [faced(1), faced(2), faced(3)],
            "bets": [part(22, 21), part(24, 23), part(26, 25)], "raised_back": [{"faced": c[32], "folds": part(33, 32), "calls": part(34, 32)}, {"faced": c[35], "folds": part(36, 35), "calls": part(37, 35)}],
            "river_weak": [c[38], part(39, 38)], "river_strong": [c[40], part(41, 40)], "river_bets": c[27], "river_bluffs": part(28, 27), "river_for_value": part(29, 27), "size_of_a_bet": (1000.0 * c[30] / c[31].max(1.0)).round() / 1000.0, "bb_per_100": [(mean * 100.0).round() / 100.0, (error * 100.0).round() / 100.0]}));
    }
}

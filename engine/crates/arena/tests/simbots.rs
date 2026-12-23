//! The simulator's bots against the Python they are a port of: the decisions recorded by
//! `tools/pin_simbots.py`, the random numbers included (`app/tests/test_simbots_pinned.py` asks
//! the same file of the Python), and the tables by name.

use std::collections::BTreeMap;

use arena::simbots::{self, decide, SimBot};
use arena::{run_match, MatchConfig, View};
use nlhe::{parse_card, Action, Card, Chips, Config, Deal, State};

fn cards(text: &str) -> Vec<Card> {
    (0..text.len() / 2).map(|i| parse_card(&text[2 * i..2 * i + 2]).unwrap()).collect()
}

/// Asks every question of `text`; the decisions by style and the ones answered differently.
fn ask(text: &str) -> (BTreeMap<String, usize>, Vec<String>) {
    let (mut asked, mut wrong) = (BTreeMap::new(), Vec::new());
    for (no, line) in text.lines().enumerate().filter(|(_, l)| !l.starts_with('#')) {
        let f: Vec<&str> = line.split('|').collect();
        let stacks: Vec<Chips> = f[0].split(',').map(|x| x.parse().unwrap()).collect();
        let hole: Vec<[Card; 2]> = cards(f[2]).chunks(2).map(|c| [c[0], c[1]]).collect();
        // The cards the hand never turned up are made up.
        let mut board = cards(f[3]);
        for c in 0..52 {
            if board.len() < 5 && !board.contains(&c) && !hole.iter().any(|h| h.contains(&c)) {
                board.push(c);
            }
        }
        let bots: Vec<&str> = f[4].split(',').collect();
        let hand: u64 = f[5].parse().unwrap();
        let config = Config::new(&stacks, 50, 100, 0, f[1].parse().unwrap()).unwrap();
        let deal = Deal::new(&hole, board.try_into().unwrap()).unwrap();
        let mut state = State::new(&config, deal).unwrap();
        for m in f[6].split(' ') {
            let (body, draws) = m.split_once('~').map_or((m, None), |(b, d)| (b, Some(d)));
            let seat: usize = body[..1].parse().unwrap();
            assert_eq!(state.current_player(), Some(seat), "line {}: {m}", no + 1);
            let recorded = match &body[1..2] {
                "f" => Action::Fold,
                "x" => Action::Check,
                "c" => Action::Call,
                _ => Action::RaiseTo(body[2..].parse().unwrap()),
            };
            if let Some(draws) = draws {
                let mut left = draws.split(',').filter(|x| !x.is_empty()).map(|x| x.parse().unwrap());
                let bot = SimBot::named(bots[seat]).unwrap().at_hand(hand);
                let mut extra = 0;
                let said = decide(&bot.style(), &View::new(&state, seat, 0), &mut || {
                    left.next().unwrap_or_else(|| {
                        extra += 1;
                        0.5
                    })
                });
                *asked.entry(bots[seat].split('#').next().unwrap().to_string()).or_insert(0) += 1;
                if said != recorded || extra > 0 || left.next().is_some() {
                    wrong.push(format!("line {}: {} at {m} says {said:?}", no + 1, bots[seat]));
                }
            }
            state.apply(recorded).unwrap();
        }
    }
    (asked, wrong)
}

#[test]
fn every_style_repeats_a_thousand_pinned_decisions() {
    // Another file of the same form (`tools/pin_simbots.py --path`) can be asked by hand.
    let path = std::env::var("SIMBOTS_PINNED")
        .unwrap_or_else(|_| concat!(env!("CARGO_MANIFEST_DIR"), "/tests/data/simbots_pinned.txt").into());
    let (asked, wrong) = ask(&std::fs::read_to_string(path).unwrap());
    assert!(wrong.is_empty(), "{} differ:\n{}", wrong.len(), wrong[..wrong.len().min(20)].join("\n"));
    let styles = simbots::TUNING.iter().map(|(n, _)| *n).chain(simbots::HELD_OUT);
    for style in styles {
        assert!(asked[style] >= 1_000, "{style}: only {:?}", asked.get(style));
    }
}

#[test]
fn a_raise_that_adds_no_chip_is_a_call() {
    // The audit's one odd decision of 10,583: a maniac's AK of spades wants to raise a bet of all its
    // chips. The simulator's fractions leave it 0.00000000000003 chips to raise with; here it calls.
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
    let mut state = State::new(&config, Deal::from_seed(1, 6, 0)).unwrap();
    state.apply(Action::RaiseTo(10_000)).unwrap();
    let view = View::new(&state, 4, 0).imagine(4, [parse_card("As").unwrap(), parse_card("Ks").unwrap()]);
    let maniac = SimBot::named("maniac").unwrap().style();
    assert_eq!(decide(&maniac, &view, &mut || 0.5), Action::Call);
}

#[test]
fn the_tables_play_and_unknown_names_are_refused() {
    for (name, styles) in simbots::TABLES {
        let (bots, held_out) = simbots::table(name).unwrap();
        assert_eq!(bots.len(), 5);
        assert_eq!(held_out, simbots::HELD_OUT.contains(&styles[0]), "{name}");
    }
    assert!(simbots::table("nobody").is_none());
    assert!(simbots::agent("sim:nobody").unwrap_err().contains("fish247"));
    assert!(simbots::agent("sim:wildcard#5").is_err());
    // Checking and calling loses to maniacs, as the simulator has it (-1,389 ± 38 bb/100 there).
    let mut agents = vec![arena::bots::builtin("call").unwrap()];
    agents.extend(simbots::table("maniacs").unwrap().0);
    let report = run_match(&MatchConfig::new(&[0, 1, 2, 3, 4, 5], 4_000, 1), &agents).unwrap();
    let call = report.result("call").unwrap();
    assert!((call.bb_per_100 + 1_389.0).abs() < 2.5 * 38.0_f64.hypot(call.se.unwrap()), "{call:?}");
    assert_eq!(report.results.iter().map(|r| r.illegal_actions).sum::<u64>(), 0);
}

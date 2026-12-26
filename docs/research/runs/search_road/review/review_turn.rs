//! REVIEW, LAB: what the turn gives up when it stops at the river card with leaf values made on the spot (`live-turn=`), against the
//! turn solved to the end of the hand (`docs/research/runs/search_road/REVIEW_1.md`). Copy to `engine/crates/search/examples`.
//!
//! For each turn in a pot of two (copies of the file): the turn and every river are solved exactly. Then each way's turn play is held
//! fast for one player, all the rest is free (the other's whole play and both rivers), and solved again. What the player gets
//! less than in the free game is what the way gives up, in % of the pot. Ways: `48/16/c200` and so on, `end`: solved to the end of the
//! hand, as the searcher did until now, `file`: the file's own play. `WAY@TARGET`: stopped at this share of the pot instead of the
//! searcher's own (0.02), 1,000 rounds at most instead of 300. `--exact T`: how fine the judge's own solves are (0.0015).
//! `--fixed 1`: beside it `against_fixed`, what the page's check A asks (`search quality --checks a`): the same play against the exact solve's other
//! player, who can't adapt. Two more exact solves a turn.
use std::collections::HashMap;
use std::path::PathBuf;
use std::time::Instant;

use lbr::PublicState;
use nlhe::Street;
use search::cards::combo_cards;
use search::live::How;
use search::quality::hands::file_probs;
use search::quality::spots::{collect, SpotKind};
use search::six::{Search6, SixSettings};
use search::solve::{solve_street_values, solve_street_with, Extras, Inputs, Score, StreetSolve};
use search::street::{pot_seats, Kind};
use search::Load;
use serde_json::{json, Value};

/// The share of the pot that each player gets.
fn shares(s: &StreetSolve, w: [&[f64]; 2]) -> [f64; 2] {
    let v = s.root_values.as_ref().unwrap();
    let max = w.map(|w| w.iter().copied().fold(0.0, f64::max));
    let sum = [0, 1].map(|p| s.combos[p].iter().zip(&v[p]).map(|(&c, x)| w[p][c] / max[p] * x).sum::<f64>());
    sum.map(|x| 100.0 * x / (sum[0] + sum[1]))
}

fn main() {
    let mut o = HashMap::new();
    let mut it = std::env::args().skip(1);
    while let Some(k) = it.next() {
        o.insert(k.trim_start_matches("--").to_string(), it.next().expect("a value"));
    }
    let get = |k: &str, d: u64| o.get(k).map_or(d, |v| v.parse().unwrap());
    let read = blueprint::ReadRules::parse("never-all-in+near-all-in").unwrap();
    let mut settings = SixSettings::gate();
    settings.two.blind = 0.2;
    let two = settings.two.clone();
    let agent = Search6::open_without_leaf(&PathBuf::from(&o["file"]), Some(&PathBuf::from(&o["tables"])), [false, false, true], read, settings, Load::Map).unwrap();
    let seed = get("seed", 1_318_313);
    let ways: Vec<String> = o["ways"].split(',').map(str::to_string).collect();
    for spot in collect(&agent.bp, SpotKind::Turn2, get("spots", 6) as usize, seed, 1_000_000, Some("copies")) {
        let state = &spot.state;
        let pot = state.pot() as f64;
        if !(get("least", 0)..=get("most", 1_000_000)).contains(&(pot as u64)) {
            continue;
        }
        let public = PublicState::new(state);
        let ranges = agent.start_ranges_for(&public, Street::Turn, 0, state.hole_cards(0));
        let seats = pot_seats(state);
        let w = [ranges.seat(seats[0]), ranges.seat(seats[1])];
        let me = usize::from(seats[1] == 0);
        let menus = agent.bp.game().menus();
        let mut fine = two.clone();
        (fine.turn_target, fine.turn_iterations) = (o.get("exact").map_or(0.0015, |x| x.parse().unwrap()), 1_000);
        let inputs = |frozen| Inputs { start: state, board: public.board(), weights: w, extras: Vec::new(), frozen, searcher: me };
        let t0 = Instant::now();
        let exact = solve_street_values(menus, &fine, &inputs(Vec::new())).unwrap();
        let (free, exact_s) = (shares(&exact, w), t0.elapsed().as_secs_f64());
        let mut lines = serde_json::Map::new();
        let mut plays: Vec<(String, Vec<Vec<f32>>)> = Vec::new();
        for way in ["exact".to_string()].iter().chain(&ways) {
            let t0 = Instant::now();
            let (strategy, leaves): (Vec<Vec<f32>>, [usize; 2]) = match way.as_str() {
                "exact" => (exact.strategy.clone(), [0, 0]),
                "file" => {
                    let rows = exact.tree.nodes.iter().map(|n| match &n.kind {
                        Kind::Decision { player, actions, .. } => exact.combos[*player]
                            .iter()
                            .flat_map(|&c| {
                                let mut row = vec![0f32; actions.len()];
                                for &(a, p) in file_probs(&agent.bp, &n.state, combo_cards(c)).as_slice() {
                                    row[actions.iter().position(|&x| x == a).unwrap_or(0)] += p as f32;
                                }
                                row
                            })
                            .collect(),
                        _ => Vec::new(),
                    });
                    (rows.collect(), [0, 0])
                }
                name => {
                    let mut live = two.clone();
                    live.turn_iterations = 300;
                    let (how, target) = name.split_once('@').unwrap_or((name, ""));
                    if !target.is_empty() {
                        (live.turn_target, live.turn_iterations) = (target.parse().unwrap(), 1_000);
                    }
                    live.live_turn = (how != "end").then(|| How::parse(how).unwrap());
                    let extras = Extras { live: Some(&*agent.bp), ..Extras::default() };
                    let s = solve_street_with(&*agent.bp, None, &extras, menus, &live, &inputs(Vec::new()), None).unwrap();
                    assert_eq!(s.combos, exact.combos);
                    assert_eq!(s.tree.nodes.len(), exact.tree.nodes.len());
                    let counts = [s.table_leaves, s.equity_leaves];
                    (s.strategy, counts)
                }
            };
            let way_s = t0.elapsed().as_secs_f64();
            let up = [0, 1].map(|p| {
                let frozen = exact.tree.nodes.iter().enumerate().filter(|(_, n)| matches!(&n.kind, Kind::Decision { player, .. } if *player == p));
                let frozen: Vec<_> = frozen.map(|(id, n)| (n.path.clone(), strategy[id].clone())).collect();
                let held = solve_street_values(menus, &fine, &inputs(frozen)).unwrap();
                free[p] - shares(&held, w)[p]
            });
            eprintln!("  {way}: gives up {up:.2?} in {way_s:.2} s, {leaves:?} leaves by table and checked down");
            lines.insert(way.clone(), json!({"gives_up": up, "seconds": way_s, "leaves": leaves}));
            plays.push((way.clone(), strategy));
        }
        if get("fixed", 0) == 1 {
            // A row of the other player's nodes isn't read, and the solve is the exact one again.
            let all: Vec<Vec<Vec<f32>>> = plays.iter().map(|p| p.1.clone()).collect();
            let lost = [0, 1].map(|player| {
                let extras = Extras { score: Some(Score { player, plays: &all }), ..Extras::default() };
                let s = solve_street_with(&*agent.bp, None, &extras, menus, &fine, &inputs(Vec::new()), None).unwrap().scores.unwrap();
                s.plays.iter().map(|x| 100.0 * (s.best - x) / pot).collect::<Vec<f64>>()
            });
            for (i, (way, _)) in plays.iter().enumerate() {
                let two = [lost[0][i], lost[1][i]];
                eprintln!("  {way}: against a fixed opponent {two:.2?}");
                lines[way]["against_fixed"] = json!(two);
            }
        }
        let line: Value = json!({"deal": spot.deal, "pot": pot, "searcher": me, "exact_seconds": exact_s, "exact_iterations": exact.iterations,
            "exact_exploitability": exact.exploitability, "shares": free, "ways": lines});
        println!("{line}");
    }
}

//! LOCAL. One strong stranger among five of ours, the exam's other seating: how often does any of the five play the second file, and what does the stranger win?
//! turned FILE STRANGER SEED FIRST SESSIONS OUT PLAY-OUTS COUNCIL [COUNCIL ...]     (the plain file always plays too, on the same cards)
//! Priced as `room` does it, seen from the stranger: what he wins more by each move that one of the five changed (`priced`), and by each hand that the second file
//! played, from its first decision (`switched`). Everybody else plays on by the file that plays his hand.
use std::collections::{BTreeMap, HashMap};
use std::sync::{Arc, Mutex};
use arena::{mix, play_sessions, Agent, SessionConfig, SessionSeen, View};
use council::agent::{agent, Council, Named};
use council::dice::Dice;
use council::{cards::mask, second};
use lbr::ActionProbs;
use nlhe::{Action, Config, EvalRanker, State};

const PLAIN: &str = "salt=1&home=seat&kinds=none&notes=off&gate=off";

#[derive(Clone, Copy, Default)]
struct Row { won: f64, seconds: usize, opens: usize, changed: usize, priced: f64, switched: f64 }

/// What the stranger wins at `s` after each of two moves, or if each of two files makes this one too: chips a play-out.
fn price(s: &State, moves: [Option<Action>; 2], ours: [&Council; 2], files: &[&Council], stranger: usize, seeds: u64, n: u64) -> [f64; 2] {
    let us = s.current_player().unwrap();
    let mut probs = ActionProbs::new();
    let mut all = [0i64; 2];
    for k in 0..n {
        let seed = mix(seeds, k);
        let mut dice = Dice::new(seed);
        let mut deal = *s.deal();
        let mut used = deal.hole.iter().fold(mask(s.board()), |m, h| m | mask(h));
        deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let dealt = s.with_deal(deal).unwrap();
        for which in 0..2 {
            let mut at = dealt.clone();
            if let Some(a) = moves[which] { at.apply(a).unwrap(); }
            while let Some(p) = at.current_player() {
                let view = View::new(&at, p, mix(seed, 7 + p as u64));
                let a = if p == us { ours[which] } else { files[p] }.home(&view, &at, &mut probs);
                at.apply(a).unwrap();
            }
            all[which] += at.payouts(&EvalRanker).unwrap()[stranger] as i64;
        }
    }
    all.map(|x| x as f64 / n as f64)
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let open = |name: &str| Named::open_on_trial(name).unwrap_or_else(|e| panic!("{name}: {e}"));
    let alone = |name: &str| Arc::new(open(&format!("{name}&{PLAIN}")));
    let (strong, other, n) = (alone(&a[0]), alone(&a[1]), a[6].parse::<u64>().unwrap());
    let stranger = agent("stranger", Arc::clone(&other));
    let mut text = "arm,session,hand,won,seconds,opens,changed,priced,switched\n".to_string();
    for (arm, words) in [PLAIN.to_string()].iter().chain(&a[7..]).enumerate() {
        let from = std::time::Instant::now();
        let ours: Agent = agent("ours", Arc::new(open(&format!("{}&{words}", a[0]))));
        let practised = words.split('&').find_map(|x| x.strip_prefix("second=")).map(|p| alone(&format!("{p}?{}", a[0].split_once('?').unwrap().1)));
        let config = SessionConfig { hands: 300, threads: 4, first: a[3].parse().unwrap(), ..SessionConfig::new(a[2].parse().unwrap(), a[4].parse().unwrap()) };
        let game = Config::new(&[config.stack; 6], config.small_blind, config.big_blind, 0, 0).unwrap();
        let bb = config.big_blind as f64;
        let rows: Mutex<HashMap<(u64, u64), Row>> = Mutex::default();
        play_sessions(&config, &[stranger.clone()], &|_| vec![ours.clone(); 5], &|x: SessionSeen<'_>| {
            let played: Vec<second::Played> = (0..6).map(|id| second::take(id).unwrap_or_default()).collect();
            let mut row = Row { won: x.won / bb, ..Row::default() };
            row.seconds = played.iter().filter(|p| p.second).count();
            row.opens = played.iter().filter(|p| p.open).count();
            if row.opens + row.seconds > 0 {
                let him = x.ids.iter().position(|&id| id == 0).unwrap();
                // Whose moves were the home moves of this hand, by seat
                let files: Vec<&Council> = x.ids.iter().map(|&id| if id == 0 { &*other } else if played[id as usize].second { &**practised.as_ref().unwrap() } else { &*strong }).collect();
                let (mut at, mut probs, mut asked) = (State::new(&game, *x.hand.state.deal()).unwrap(), ActionProbs::new(), [false; 6]);
                for (k, m) in x.hand.state.history().iter().enumerate() {
                    let p = m.seat as usize;
                    if p != him {
                        if played[x.ids[p] as usize].second && !std::mem::replace(&mut asked[p], true) {
                            let v = price(&at, [None; 2], [files[p], &strong], &files, him, mix(mix(x.seeds[p], 61), k as u64), n);
                            row.switched += (v[0] - v[1]) / bb;
                        }
                        let home = files[p].home(&View::new(&at, p, x.seeds[p]), &at, &mut probs);
                        if home != m.action {
                            row.changed += 1;
                            let v = price(&at, [Some(m.action), Some(home)], [files[p]; 2], &files, him, mix(mix(x.seeds[p], 60), k as u64), n);
                            row.priced += (v[0] - v[1]) / bb;
                        }
                    }
                    at.apply(m.action).unwrap();
                }
            }
            rows.lock().unwrap().insert((x.session, x.number), row);
        }).unwrap();
        let rows: BTreeMap<_, _> = rows.into_inner().unwrap().into_iter().collect();
        // By session, in bb/100
        let of = |f: &dyn Fn(&Row) -> f64| {
            let mut by: BTreeMap<u64, f64> = BTreeMap::new();
            rows.iter().for_each(|(k, r)| *by.entry(k.0).or_default() += f(r) / 3.0);
            let (n, m) = (by.len() as f64, by.values().sum::<f64>() / by.len() as f64);
            (m, (by.values().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
        };
        let show = |f: &dyn Fn(&Row) -> f64| { let x = of(f); format!("{:+.2} ± {:.2}", x.0, x.1) };
        let hands = rows.len() as f64;
        println!("{words}\n   he wins {}, more by changed moves {}, by the second file {}, both {}; second file in {:.3}% of the hands of one of us, open {:.3}%, {} moves changed; {:.0} s",
            show(&|r| r.won), show(&|r| r.priced), show(&|r| r.switched), show(&|r| r.priced + r.switched), 20.0 * rows.values().map(|r| r.seconds as f64).sum::<f64>() / hands,
            20.0 * rows.values().map(|r| r.opens as f64).sum::<f64>() / hands, rows.values().map(|r| r.changed).sum::<usize>(), from.elapsed().as_secs_f64());
        for (k, x) in rows { text += &format!("{arm},{},{},{:.3},{},{},{},{:.4},{:.4}\n", k.0, k.1, x.won, x.seconds, x.opens, x.changed, x.priced, x.switched); }
    }
    std::fs::write(&a[5], text).unwrap();
}

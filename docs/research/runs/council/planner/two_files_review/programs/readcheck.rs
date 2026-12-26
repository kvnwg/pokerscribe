//! LOCAL, never committed. On real files: is every move of a council with a second file one that an attacker with its notes expects, is the file the
//! same one, and does the bill add up?
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{heard, Council, Known, Named};
use council::fixed::turned;
use council::notes::Notes;
use council::second::{self, Played};
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, State};

struct Hand { end: State, ids: Vec<u32>, played: Option<Played>, after: HashMap<u32, Notes> }

fn ours(hand: &Hand) -> Vec<(State, Action)> {
    let us = hand.ids.iter().position(|&id| id == 0).unwrap();
    let config = Config::new(hand.end.starting_stacks(), hand.end.small_blind(), hand.end.big_blind(), hand.end.ante(), hand.end.button()).unwrap();
    let mut at = State::new(&config, *hand.end.deal()).unwrap();
    let mut out = vec![];
    for m in hand.end.history() {
        if m.seat as usize == us { out.push((at.clone(), m.action)); }
        at.apply(m.action).unwrap();
    }
    out
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (file, words, kind, sessions, hands) = (&a[0], &a[1], &a[2], a[3].parse::<u64>().unwrap(), a[4].parse::<u32>().unwrap());
    let council: Arc<Council> = Arc::new(Named::open_on_trial(&format!("{file}&{words}")).unwrap());
    let number = |word: &str| words.split('&').find_map(|x| x.strip_prefix(word)).map(|x| x.parse::<f64>().unwrap());
    let (whole, credit) = (number("pays="), number("credit=").unwrap());
    let told: Arc<Mutex<HashMap<(u64, u32), HashMap<u32, Notes>>>> = Arc::default();
    let write = Arc::clone(&told);
    let us = heard("council", Arc::clone(&council), Some(Arc::new(move |s: u64, h: u32, me: u32, n: &HashMap<u32, Notes>| { if me == 0 { write.lock().unwrap().insert((s, h), n.clone()); } })));
    let kind = exam::Kind::named(kind).expect("a kind");
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_318_691, sessions) };
    let all: Mutex<HashMap<(u64, u64), Hand>> = Mutex::default();
    let table = |s: u64| -> Vec<Agent> { exam::table(kind, 1_316_627, s).unwrap() };
    play_sessions(&config, &[us], &table, &|x: SessionSeen<'_>| {
        all.lock().unwrap().insert((x.session, x.number), Hand { end: x.hand.state.clone(), ids: x.ids.to_vec(), played: second::take(0), after: HashMap::new() });
    }).unwrap();
    let mut all = all.into_inner().unwrap();
    let mut told = told.lock().unwrap();
    all.iter_mut().for_each(|((s, n), hand)| hand.after = told.remove(&(*s, *n as u32 + 1)).unwrap());
    let sum = Mutex::new([0u64; 12]);
    let keys: Vec<(u64, u64)> = all.keys().copied().collect();
    std::thread::scope(|scope| for part in keys.chunks(keys.len().div_ceil(4)) {
        let (all, council, sum) = (&all, &council, &sum);
        scope.spawn(move || {
            let mut c = [0u64; 12];
            for &(s, n) in part {
                let hand = &all[&(s, n)];
                let empty = HashMap::new();
                let before = if n == 0 { &empty } else { &all[&(s, n - 1)].after };
                let us = hand.ids.iter().position(|&id| id == 0).unwrap();
                let played = hand.played.unwrap();
                let known: Known = std::array::from_fn(|seat| before.get(&hand.ids[seat]));
                c[0] += 1; c[1] += played.second as u64; c[2] += played.open as u64;
                // the bill, worked out apart from the program: the gate and the account before the hand
                let like = |p: usize| council.open_against(6, us, &known)[p].is_none() && council.second_against(6, us, &known)[p].is_none();
                let _ = like;
                let (p_open, c_open) = (council.open_against(6, us, &known), council.second_against(6, us, &known));
                let mut cost = 0.0; let mut change = 0.0; let mut sank = false; let mut charged = [0u8; 2];
                for seat in (0..6).filter(|&p| p != us) {
                    let is = hand.after[&hand.ids[seat]].paid();
                    change += is - known[seat].map_or(credit, Notes::paid);
                    sank |= is == 0.0;
                    if let Some(x) = p_open[seat].filter(|_| whole.is_some()) { cost += x; charged[0] += 1 } else if let Some(x) = c_open[seat] { cost += x; charged[1] += 1 }
                }
                if charged == played.charged && !sank { c[3] += 1; c[4] += ((played.booked - cost - change).abs() > 1e-9) as u64; }
                c[5] += (played.charged[0] + played.charged[1] < charged[0] + charged[1]) as u64;
                c[11] += (charged != played.charged) as u64;
                if n == 0 { continue }
                // the notes as a file of notes has them
                let text: String = (1..6).map(|k| Frozen::line(s, n as u32, 5, k - 1, &before[&hand.ids[(us + k as usize) % 6]])).collect();
                let frozen = match Frozen::of_lines(&text, s, n as u32, 5, council) { Ok(x) => x, Err(e) => panic!("{e}") };
                let readable = Readable::new(Arc::clone(council), Some(frozen));
                for (at, action) in ours(hand) {
                    let chairs: Known = std::array::from_fn(|k| known[(k + at.button()) % 6]);
                    c[6] += 1;
                    c[7] += (council.takes_second(&turned(&at), &chairs) != played.second) as u64;
                    let mut probs = ActionProbs::new();
                    readable.action_probs(&PublicState::new(&at), at.hole_cards(us), &mut probs);
                    c[8] += (probs.prob(action) <= 0.0) as u64;
                    if played.second {
                        // would somebody who only knows the strong file have expected it?
                        let mut strong = ActionProbs::new();
                        council.file().chances(&PublicState::new(&at), at.hole_cards(us), &mut strong);
                        c[9] += 1; c[10] += (strong.prob(action) <= 1e-4) as u64;
                    }
                }
            }
            let mut sum = sum.lock().unwrap();
            sum.iter_mut().zip(c).for_each(|(x, y)| *x += y);
        });
    });
    let c = sum.into_inner().unwrap();
    println!("{} hands: second file {}, open {}; bills to the last chip {} (wrong: {}), charged too few {}, charged otherwise within the hand {}; decisions {}: other file than played {}, a move the attacker rules out {}; {} on the second file, of them {} moves that the strong file never makes",
        c[0], c[1], c[2], c[3], c[4], c[5], c[11], c[6], c[7], c[8], c[9], c[10]);
}

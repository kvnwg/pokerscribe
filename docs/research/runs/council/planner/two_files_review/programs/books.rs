//! LOCAL. One council that never pays and never changes a move at the weak tables: for each hand, what it would take to know when it opens at any price.
//! books FILE WORDS KIND TABLES SEED FIRST SESSIONS OUT
//! Rows: session,hand,first (gate open to everybody still in at our first decision),any (at one of our decisions), then for each of the five: gate open before the hand, still in at our first decision, booked
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{heard, Council, Listener, Named};
use council::notes::Notes;
use council::second;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let council: Arc<Council> = Arc::new(Named::open_on_trial(&format!("{}&{}", a[0], a[1])).unwrap());
    let (kind, tables, seed, first, sessions) = (a[2].clone(), a[3].parse::<u64>().unwrap(), a[4].parse::<u64>().unwrap(), a[5].parse::<u64>().unwrap(), a[6].parse::<u64>().unwrap());
    let told: Arc<Mutex<HashMap<(u64, u32), Vec<(f64, f64)>>>> = Arc::default();
    let hear: Listener = {
        let (told, council) = (Arc::clone(&told), Arc::clone(&council));
        Arc::new(move |s: u64, h: u32, _: u32, notes: &HashMap<u32, Notes>| {
            let kinds = council.library().len();
            let all = (1..6).map(|id| { let x = &notes[&id]; ((0..kinds).map(|k| x.odds(k)).sum::<f64>() / kinds as f64, x.paid()) }).collect();
            told.lock().unwrap().insert((s, h), all);
        })
    };
    let us = heard("ours", Arc::clone(&council), Some(hear));
    let table = |s: u64| -> Vec<Agent> {
        match kind.as_str() {
            "gut" => gut::table(tables, s),
            "folk" => folk::table(tables, s).unwrap(),
            _ => exam::table(exam::Kind::named(&kind).unwrap(), tables, s).unwrap(),
        }
    };
    let rows: Mutex<Vec<(u64, u64, String)>> = Mutex::default();
    let config = SessionConfig { hands: 300, threads: 4, first, ..SessionConfig::new(seed, sessions) };
    let live: Mutex<HashMap<(u64, u64), [bool; 5]>> = Mutex::default();
    play_sessions(&config, &[us], &table, &|x: SessionSeen<'_>| {
        let p = second::take(0).unwrap();
        let mine = x.ids.iter().position(|&id| id == 0).unwrap();
        let mut out = [false; 6];
        let mut acted = false;
        for m in x.hand.state.history() {
            if m.seat as usize == mine { acted = true; break }
            if m.action == nlhe::Action::Fold { out[m.seat as usize] = true }
        }
        let still: [bool; 5] = std::array::from_fn(|k| { let seat = x.ids.iter().position(|&id| id as usize == k + 1).unwrap(); acted && !out[seat] });
        live.lock().unwrap().insert((x.session, x.number), still);
        rows.lock().unwrap().push((x.session, x.number, format!("{},{}", p.second as u8, p.open as u8)));
    }).unwrap();
    let (told, live, mut rows) = (told.lock().unwrap(), live.into_inner().unwrap(), rows.into_inner().unwrap());
    rows.sort_unstable();
    let mut text = String::from("session,hand,first,any,gate1,in1,booked1,gate2,in2,booked2,gate3,in3,booked3,gate4,in4,booked4,gate5,in5,booked5\n");
    for (s, h, start) in &rows {
        let (before, after) = (if *h == 0 { None } else { told.get(&(*s, *h as u32)) }, &told[&(*s, *h as u32 + 1)]);
        text += &format!("{s},{h},{start}");
        for k in 0..5 {
            let (odds, paid) = before.map_or((1.0, 900.0), |x| x[k]);
            let open = odds.is_infinite() || odds / (1.0 + odds) >= 0.95;
            text += &format!(",{},{},{:.4}", open as u8, live[&(*s, *h)][k] as u8, after[k].1 - paid);
        }
        text.push('\n');
    }
    std::fs::write(&a[7], text).unwrap();
}

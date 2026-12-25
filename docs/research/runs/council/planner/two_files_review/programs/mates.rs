//! LOCAL. Two of ours with four weak players (or `none`: six of ours): how often is each surely unlike us to the other, by the notes before a hand?
//! mates FILE COUNCIL KIND TABLES SEED SESSIONS HANDS
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{heard, Council, Known, Listener, Named};
use council::notes::Notes;
use council::second;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let council: Arc<Council> = Arc::new(Named::open_on_trial(&format!("{}&{}", a[0], a[1])).unwrap());
    let (kind, tables, seed, sessions, hands) = (&a[2], a[3].parse::<u64>().unwrap(), a[4].parse::<u64>().unwrap(), a[5].parse::<u64>().unwrap(), a[6].parse::<u32>().unwrap());
    // by session, hands, me, about: how sure it is that the player isn't like our strong file, and whether the gate and account are open to them
    let told: Arc<Mutex<HashMap<(u64, u32, u32, u32), (f64, bool)>>> = Arc::default();
    let hear: Listener = {
        let (told, council) = (Arc::clone(&told), Arc::clone(&council));
        Arc::new(move |s: u64, h: u32, me: u32, notes: &HashMap<u32, Notes>| {
            let known: Known = std::array::from_fn(|id| notes.get(&(id as u32)));
            let (p, c) = (council.open_against(6, me as usize, &known), council.second_against(6, me as usize, &known));
            let mut told = told.lock().unwrap();
            for (&about, x) in notes {
                let kinds = council.library().len();
                let sure = ((0..kinds).map(|k| x.odds(k)).sum::<f64>() / kinds as f64).ln();
                told.insert((s, h, me, about), (sure, p[about as usize].is_some() || c[about as usize].is_some()));
            }
        })
    };
    let us = heard("ours", Arc::clone(&council), Some(hear));
    let mates = if kind == "none" { 6 } else { 2 };
    let table = |s: u64| -> Vec<Agent> {
        let weak: Vec<Agent> = match kind.as_str() {
            "none" => vec![],
            "folk" => folk::table(tables, s).unwrap(),
            _ => exam::table(exam::Kind::named(kind).unwrap(), tables, s).unwrap(),
        };
        let mut all = vec![us.clone(); mates - 1];
        all.extend(weak.into_iter().take(6 - mates));
        all
    };
    let played: Mutex<(u64, u64)> = Mutex::default();
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(seed, sessions) };
    play_sessions(&config, &[us.clone()], &table, &|_: SessionSeen<'_>| {
        let x = second::take(0).unwrap();
        let mut p = played.lock().unwrap();
        *p = (p.0 + 1, p.1 + x.second as u64);
    }).unwrap();
    let told = told.lock().unwrap();
    let gate = 19f64.ln();
    let (mut all, mut open, mut covered) = (0u64, 0u64, 0u64);
    let mut end: Vec<f64> = vec![];
    for (&(_, h, me, about), &(sure, is)) in told.iter().filter(|x| (x.0 .2 as usize) < mates && (x.0 .3 as usize) < mates) {
        let _ = me; let _ = about;
        all += 1; open += (sure >= gate) as u64; covered += is as u64;
        if h == hands { end.push(sure) }
    }
    end.sort_by(f64::total_cmp);
    let p = played.into_inner().unwrap();
    println!("{kind}: second file plays {:.1}% of our hands | surely unlike us to each other: {:.2}% of the looks, at the end {:.1}% of {} | open to each other {:.2}% | log odds at the end: middle {:+.1}, highest {:+.1}",
        100.0 * p.1 as f64 / p.0 as f64, 100.0 * open as f64 / all as f64, 100.0 * end.iter().filter(|&&x| x >= gate).count() as f64 / end.len() as f64, end.len(), 100.0 * covered as f64 / all as f64, end[end.len() / 2], end[end.len() - 1]);
}

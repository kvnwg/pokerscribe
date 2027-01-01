//! Books before the flop (`search::book_maker`, `docs/research/runs/book/README.md`).
//!
//! ```text
//! book lean   --file FILE --mates 'NAME;NAME;...' --p 0.5 --seed N --minutes M [--rounds N] [--least 1000] [--trust 1000] [--late 0] [--often 10] --out BOOK [--report 10] [--threads 4]
//! book ask    --file FILE --mates ... --seed N --minutes M [--least 300] [--errors 1] [--lead X] [--out BOOK] [--raised BOOK] [--leads SHARE] [--keep N]
//! book join   --file FILE --leads 'SHARE;SHARE;...' [--least 300] [--errors 1] [--lead X] [--out BOOK] [--raised BOOK]
//! book attack --file FILE --mates ... --plays 'file;BOOK;...' --seed N --rounds N [--alone yes] [--least 300] [--hands N] [--first N] [--rows FILE] [--out STEM]
//! book value  --file FILE --mates ... --plays 'file;BOOK;...' --seed N --hands N [--first N] [--rows FILE] [--each yes]
//! book table  --file FILE --plays 'file;BOOK;...' --others NAME --seed N --hands N [--first N] [--rows FILE]
//! book rows   --names 'NAME;NAME;...' --rows FILE
//! ```
//! FILE: one of our files, as `blueprint:FILE?...` names it; the mates: what each of the others may be.
//!
//! - `lean`: our whole play before the flop, learned where each of the others is one of the mates with chance `--p` and else learns to beat us. A line every `--report` minutes, where the book is saved as it stands.
//!   `places`: tried, tried at least `--least` times, and with lists of their own, which a place gets from its 10th visit on (`--often`). `memory`: the program's own, in GB.
//!   `--trust`: how long it stays with the file's play; `--late 1`: a round counts in the average by its number, so that what was played early fades.
//! - `ask`: what asking the mates with no end of play-outs would play: with each hand the move with the largest mean lead, if that is more than `--errors` of its errors and at least `--lead` big blinds.
//!   `--raised`: the same, but only where somebody has raised. `--leads`: keeps the sums, so that the mates, and shares of one mate on other cards (another `--seed`), can be asked on several machines.
//!   It holds the places that were tried at least `--keep` times (`--least` if not given), some 5 kB each; with several shares of one mate, `--keep` has to be smaller than the `--least` of the join.
//! - `join`: the books from such shares.
//! - `attack`: for each play, somebody who learns to beat it, always from the same deals; then what he wins, bb/100, from five of it (`--alone yes`: from one of it among four of the mates, whose chair he knows), and how much more than the file in his chair; and what one of ours wins with the file in his chair, and how much more (less) with him there.
//! - `value`: what each play wins alone among five of the mates, and more than the first. `--each yes`: also among five of each.
//! - `table`: what our file wins with each of these plays before the flop, alone at the real table among five of NAME, who bets his own sizes; and more than the first.
//! - `rows`: for every spot of a row of the strong map (`strong_map --part before`) what each of these strategies does with its hand there: a JSON list for each line, by strategy, then move.
//!
//! `attack`, `value` and `table` play the hands `--first` (a whole number of thousands) and so many on. `--rows FILE` of theirs: a line for every 1,000 hands with what each play won in them, in big blinds.
//! The same seed deals the same cards on every machine, so plays from different machines can be compared block by block.

use std::collections::HashMap;
use std::fs::File;
use std::io::{BufReader, BufWriter, Write};
use std::path::Path;
use std::sync::atomic::Ordering::Relaxed;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use blueprint::Book;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, Deal, State};
use search::book_maker::{Cards, Fixed, Leads, Learned, Room, BLOCK, SEATS};
use serde_json::{json, Value};

const WHAT: &str = "lean, ask, join, attack, value, table or rows";

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let (what, rest) = words.split_first().ok_or(WHAT)?;
    let args: HashMap<&str, &str> = rest.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: Option<f64>| match args.get(key) {
        Some(x) => x.replace('_', "").parse::<f64>().map_err(|_| format!("{key}: a number")),
        None => usual.ok_or(format!("{key} is missing")),
    };
    if what == "rows" {
        return rows(need("--names")?, need("--rows")?);
    }
    let ours = search::agents::strategy(need("--file")?)?.table.ok_or("--file: one of our files, blueprint:FILE")?;
    let names: Vec<String> = args.get("--mates").copied().unwrap_or("").split(';').filter(|x| !x.is_empty()).map(String::from).collect();
    let began = Instant::now();
    let room = Room::named(ours, &names)?;
    let n = room.places.len();
    let room = if args.get("--boards") != Some(&"no") && what != "table" && what != "join" { room.with_rows(number("--threads", Some(4.0))? as usize) } else { room };
    eprintln!("{n} places before the flop, mates with our tree: {:?}, after {:.0} s", room.alike(), began.elapsed().as_secs_f64());
    let (seed, threads) = (number("--seed", if what == "join" { Some(0.0) } else { None })? as u64, number("--threads", Some(4.0))? as usize);
    let (trust, often) = (number("--trust", Some(1000.0))? as f32, number("--often", Some(f64::from(search::book_maker::OFTEN)))? as u32);
    let late = number("--late", Some(0.0))? as f32;
    let learner = || Learned::new(n, trust).from_visit(often).late(late);
    let first = number("--first", Some(0.0))? as u64;
    if first % BLOCK != 0 {
        return Err(format!("--first: a whole number of {BLOCK}"));
    }
    let told = args.get("--rows").map(|path| File::create(path).map(|f| Mutex::new(BufWriter::new(f))).map_err(|e| format!("{path}: {e}"))).transpose()?;
    // A line for a block: what it is about, and each play's sum.
    let tell = |about: Value, names: &[String], block: u64, sums: &[f64]| {
        let mut line = about;
        line["block"] = json!(block);
        line["won"] = names.iter().cloned().zip(sums.iter().map(|x| json!(round(*x)))).collect::<serde_json::Map<_, _>>().into();
        if let Some(out) = &told {
            let mut out = out.lock().unwrap();
            writeln!(out, "{line}").and_then(|()| out.flush()).expect("the rows are written");
        }
    };
    let books = |leads: &[Leads]| -> Result<(), String> {
        for (key, raised) in [("--out", false), ("--raised", true)] {
            if let Some(out) = args.get(key) {
                let play = room.asking(leads, number("--errors", Some(1.0))?, number("--lead", Some(0.0))?, raised, number("--least", Some(300.0))? as u32);
                let book = room.book(&play);
                book.save(Path::new(out)).map_err(|e| e.to_string())?;
                println!("{}", json!({"book": out, "places": book.len()}));
            }
        }
        Ok(())
    };
    let minutes = |x: f64| Duration::from_secs_f64(60.0 * x);
    let forever = Duration::from_secs(1 << 30);
    let plays = || -> Result<Vec<(String, Arc<Fixed>)>, String> {
        need("--plays")?.split(';').filter(|x| !x.is_empty()).map(|name| {
            if name == "file" {
                return Ok((name.into(), Arc::clone(&room.file)));
            }
            let book = Book::load(Path::new(name)).map_err(|e| e.to_string())?;
            if !book.fits(room.ours.game().tree(), 169) {
                return Err(format!("{name}: a book of another file"));
            }
            Ok((Path::new(name).file_stem().map_or(name.into(), |s| s.to_string_lossy().into_owned()), Arc::new(room.read(&book))))
        }).collect()
    };
    let hundred = |(mean, error): (f64, f64)| json!([round(100.0 * mean), round(100.0 * error)]);
    match what.as_str() {
        "lean" => {
            let (p, least) = (number("--p", None)?, number("--least", Some(1000.0))? as u32);
            let (hero, free): (Learned, Vec<Learned>) = (learner(), (0..SEATS).map(|_| learner()).collect());
            let (rounds, all, every) = (number("--rounds", Some(1e15))? as u64, minutes(number("--minutes", Some(60.0))?), minutes(number("--report", Some(10.0))?));
            let (from, mut done) = (Instant::now(), 0);
            while done < rounds && from.elapsed() < all {
                done = room.lean(&hero, &free, p, seed, done, rounds - done, every.min(all.saturating_sub(from.elapsed())), threads);
                let play = hero.average(least, &room.file);
                room.book(&play).save(Path::new(need("--out")?)).map_err(|e| e.to_string())?;
                println!("{}", json!({"seconds": from.elapsed().as_secs(), "rounds": done, "flops": room.played.load(Relaxed), "places": hero.places(least), "free": free.iter().map(|f| f.places(least)).collect::<Vec<_>>(),
                    "memory": memory(), "regret": round(hero.regret(done as f64 / if p < 1.0 { 2.0 } else { 1.0 }))}));
            }
        }
        "ask" => {
            let leads: Vec<Leads> = (0..names.len()).map(|m| Leads::new(n, room.print(m)).from_visit(often)).collect();
            let each = minutes(number("--minutes", Some(30.0))? / names.len() as f64);
            for (m, its) in leads.iter().enumerate() {
                let done = room.leads(its, m, seed, 0, 1 << 60, each, threads);
                println!("{}", json!({"mate": m, "print": format!("{:016x}", its.mate()), "rounds": done, "places": its.places(), "memory": memory(), "seconds": began.elapsed().as_secs()}));
            }
            if let Some(path) = args.get("--leads") {
                let keep = number("--keep", Some(number("--least", Some(300.0))?))? as u32;
                let save = || {
                    let mut out = BufWriter::new(File::create(path)?);
                    out.write_all(MAGIC)?;
                    leads.iter().try_for_each(|l| l.write(&mut out, keep))?;
                    out.flush()
                };
                save().map_err(|e| format!("{path}: {e}"))?;
            }
            books(&leads)?;
        }
        "join" => {
            let mut all: Vec<Leads> = Vec::new();
            for path in need("--leads")?.split(';').filter(|x| !x.is_empty()) {
                let wrong = |e: &dyn std::fmt::Display| format!("{path}: {e}");
                let mut from = BufReader::new(File::open(path).map_err(|e| wrong(&e))?);
                let mut magic = [0; 8];
                std::io::Read::read_exact(&mut from, &mut magic).map_err(|e| wrong(&e))?;
                if &magic != MAGIC {
                    return Err(wrong(&"not a share of the asking"));
                }
                while let Some(its) = Leads::read(&mut from, n).map_err(|e| wrong(&e))? {
                    match all.iter_mut().find(|l| l.mate() == its.mate()) {
                        Some(mine) => mine.join(its).map_err(|e| wrong(&e))?,
                        None => all.push(its),
                    }
                }
            }
            println!("{}", json!({"mates": all.iter().map(|l| json!({"print": format!("{:016x}", l.mate()), "places": l.places()})).collect::<Vec<_>>(), "memory": memory()}));
            books(&all)?;
        }
        "attack" => {
            let (rounds, hands) = (number("--rounds", None)? as u64, number("--hands", Some(2e6))? as u64);
            let (alone, least) = (args.get("--alone") == Some(&"yes"), number("--least", Some(300.0))? as u32);
            for (name, play) in plays()? {
                let him: Vec<Learned> = (0..if alone { SEATS } else { 1 }).map(|_| learner()).collect();
                let from = Instant::now();
                room.attack(&him, &play, alone, seed, 0, rounds, forever, threads);
                let knows: Vec<Fixed> = him.iter().map(|h| h.average(least, &room.file)).collect();
                let files: Vec<Fixed> = him.iter().map(|_| Fixed::with(&room.file, HashMap::new())).collect();
                let arms = [&files, &knows];
                let say = |block: u64, won: &[f64]| tell(json!({"from": name, "alone": alone}), &["the file".into(), "he".into()], block, won);
                let won = room.value(2, |dice, a| room.attacked(dice, arms[a], &play, alone), Cards { seed: seed ^ 0xffff_0000, first, rounds: hands, tell: Some(&say) }, threads);
                let say = |block: u64, won: &[f64]| tell(json!({"from": name, "alone": alone, "chair": "ours"}), &["with the file".into(), "with him".into()], block, won);
                let ours = room.value(2, |dice, a| room.facing(dice, arms[a], &play, alone), Cards { seed: seed ^ 0xfffe_0000, first, rounds: hands, tell: Some(&say) }, threads);
                if let Some(stem) = args.get("--out") {
                    room.book(&knows[0]).save(Path::new(&format!("{stem}-{name}.book"))).map_err(|e| e.to_string())?;
                }
                println!("{}", json!({"from": name, "alone": alone, "rounds": rounds, "hands": hands, "he wins": hundred(won[1][0]), "the file wins": hundred(won[0][0]), "he wins more": hundred(won[1][1]), "ours wins with the file": hundred(ours[0][0]), "ours wins more with him": hundred(ours[1][1]),
                    "places": him.iter().map(|h| h.places(least)).collect::<Vec<_>>(), "memory": memory(), "seconds": from.elapsed().as_secs()}));
            }
        }
        "value" => {
            let (plays, hands) = (plays()?, number("--hands", Some(2e6))? as u64);
            let tables: Vec<Option<usize>> = std::iter::once(None).chain((0..if args.get("--each") == Some(&"yes") { names.len() } else { 0 }).map(Some)).collect();
            let called: Vec<String> = plays.iter().map(|p| p.0.clone()).collect();
            for only in tables {
                let among: String = only.map_or("all kinds".into(), |m| names[m].clone());
                let say = |block: u64, won: &[f64]| tell(json!({"among": among}), &called, block, won);
                let won = room.value(plays.len(), |dice, a| room.among(dice, &plays[a].1, only), Cards { seed, first, rounds: hands, tell: Some(&say) }, threads);
                println!("{}", json!({"among": among, "hands": hands, "memory": memory(),
                    "wins": plays.iter().zip(&won).map(|(p, w)| (p.0.clone(), json!({"wins": hundred(w[0]), "more": hundred(w[1])}))).collect::<HashMap<_, _>>()}));
            }
        }
        "table" => {
            let (name, hands) = (need("--file")?, number("--hands", Some(1e6))? as u64);
            // `read=` stands before `map=`.
            let booked = |book: &str| match name.split_once("read=") {
                Some((a, b)) => format!("{a}read=book:{book}+{b}"),
                None => format!("{name}{}read=book:{book}", if name.contains('?') { "&" } else { "?" }),
            };
            let plays: Vec<&str> = need("--plays")?.split(';').filter(|x| !x.is_empty()).collect();
            let arms = plays.iter().map(|p| search::agents::strategy(&if *p == "file" { name.to_string() } else { booked(p) })?.table.ok_or(format!("{p}: one of our files"))).collect::<Result<Vec<_>, String>>()?;
            let (called, others): (Vec<String>, _) = (plays.iter().map(|p| p.to_string()).collect(), need("--others")?);
            let say = |block: u64, won: &[f64]| tell(json!({"others": others}), &called, block, won);
            let won = room.table(&arms, &search::agents::strategy(others)?.strategy, Cards { seed, first, rounds: hands, tell: Some(&say) }, threads);
            println!("{}", json!({"others": others, "hands": hands, "memory": memory(), "seconds": began.elapsed().as_secs(), "wins": plays.iter().zip(&won).map(|(p, w)| (p.to_string(), json!({"wins": hundred(w[0]), "more": hundred(w[1])}))).collect::<HashMap<_, _>>()}));
        }
        _ => return Err(WHAT.into()),
    }
    Ok(())
}

const MAGIC: &[u8; 8] = b"PSLEAD01";

/// The program's own memory (without the files that are mapped), in GB.
fn memory() -> f64 {
    let all = std::fs::read_to_string("/proc/self/status").unwrap_or_default();
    let own = all.lines().find_map(|l| l.strip_prefix("RssAnon:")?.trim().strip_suffix(" kB")?.trim().parse::<f64>().ok());
    (own.unwrap_or(0.0) / 1e4).round() / 1e2
}

fn round(x: f64) -> f64 {
    (x * 1e4).round() / 1e4
}

fn card(text: &str) -> u8 {
    let at = |of: &str, c: char| of.find(c).expect("a card") as u8;
    let mut c = text.chars();
    4 * at("23456789TJQKA", c.next().expect("a rank")) + at("cdhs", c.next().expect("a suit"))
}

fn rows(names: &str, path: &str) -> Result<(), String> {
    let who = names.split(';').map(|n| search::agents::strategy(n).map(|o| o.strategy)).collect::<Result<Vec<_>, String>>()?;
    for line in std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))?.lines() {
        let x: Value = serde_json::from_str(line).map_err(|e| e.to_string())?;
        if x["done"] == json!(true) {
            continue;
        }
        let action = |word: &str| match word {
            "f" => Action::Fold,
            "x" => Action::Check,
            "c" => Action::Call,
            r => Action::RaiseTo(r[1..].parse().expect("a size")),
        };
        // Seat 0 is ours; `at`: how many places after the button it sits.
        let (at, text) = (x["at"].as_u64().ok_or("at")? as usize, x["cards"].as_str().ok_or("cards")?);
        let own = [card(&text[..2]), card(&text[2..])];
        let cfg = Config::new(&[10_000; SEATS], 50, 100, 0, (SEATS - at) % SEATS).map_err(|e| format!("{e:?}"))?;
        let free: Vec<u8> = (0..52).filter(|c| !own.contains(c)).collect();
        let hole: Vec<[u8; 2]> = (0..SEATS).map(|s| if s == 0 { own } else { [free[2 * s], free[2 * s + 1]] }).collect();
        let mut state = State::new(&cfg, Deal::new(&hole, [free[20], free[21], free[22], free[23], free[24]]).map_err(|e| format!("{e:?}"))?).map_err(|e| format!("{e:?}"))?;
        for word in x["line"].as_str().ok_or("line")?.split(' ').filter(|w| !w.is_empty()) {
            state.apply(action(word)).map_err(|e| format!("{line}: {e:?}"))?;
        }
        if state.current_player() != Some(0) {
            return Err(format!("not our turn: {line}"));
        }
        let moves: Vec<Action> = x["moves"].as_array().ok_or("moves")?.iter().map(|m| action(m.as_str().expect("a move"))).collect();
        let all: Vec<Vec<f64>> = who.iter().map(|s| {
            let mut probs = ActionProbs::new();
            s.action_probs(&PublicState::new(&state), own, &mut probs);
            moves.iter().map(|&m| round(probs.prob(m))).collect()
        }).collect();
        println!("{}", json!(all));
    }
    Ok(())
}

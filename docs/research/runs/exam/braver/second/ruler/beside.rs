
/// The exam's whole way at its weak tables, all at once: two bots with books of their own, `apart`, small pots looked at now and then, rivers of two worked out whole, only the
/// bot's own hand averaged. Beside it the plain chips of the same sessions, and the same hands with every river's forks priced one by one.
#[test]
#[ignore = "a long look, by hand: SESSIONS=2000 KIND=formula"]
fn the_exams_ruler_beside_the_chips() {
    let get = |k: &str, usual: &str| std::env::var(k).unwrap_or(usual.into());
    let (n, first, forks): (u64, u64, bool) = (get("SESSIONS", "400").parse().unwrap(), get("FIRST", "0").parse().unwrap(), get("FORKS", "no") == "yes");
    let (file, bold): (Shared, Shared) = (Arc::new(PLAIN), Arc::new(Late(Arc::new(PLAIN), Arc::new(Bold))));
    let other: Shared = Arc::new(OTHER);
    let quiet: Shared = Arc::new(Quiet(PLAIN));
    let books = |a: &Shared, b: &Shared| -> New { let plays = [Arc::clone(a), Arc::clone(b)]; Arc::new(move || Box::new(Books { plays: plays.clone(), bets: 0 })) };
    let apart = |a: New, b: New| Arm { plays: Plays::Apart([a, b]), same_before_flop: false };
    for name in get("KIND", "formula,amateur,learned").split(',') {
        let kind = Kind::named(name).unwrap();
        let of = |rivers| {
            let mut t = job(vec![apart(books(&bold, &file), books(&quiet, &file)), apart(books(&other, &bold), books(&file, &quiet))], Five::Weak(kind), false);
            (t.hands, t.pairs, t.ways, t.rivers, t.whole_from) = (100, get("PAIRS", "4").parse().unwrap(), vec![Hands::Own], rivers, if name == "amateur" { 5.0 } else { 10.0 });
            t
        };
        let play = |t: Job| -> Vec<Vec<Sums>> {
            std::thread::scope(|s| {
                let t = &t;
                let parts: Vec<_> = (0..4).map(|k| s.spawn(move || (first..first + n).filter(|x| x % 4 == k).map(|x| t.row(x).unwrap().arms).collect::<Vec<_>>())).collect();
                parts.into_iter().flat_map(|p| p.join().unwrap()).collect()
            })
        };
        // Chips a session of 100 hands are hundredths of a big blind in 100 hands.
        let show = |(m, e): (f64, f64)| format!("{:+.2} ± {:.2}", m / 100.0, e / 100.0);
        let whole = play(of((get("WHOLE", "yes") == "yes").then_some(Rivers { draws: 64, rare: 0.002 })));
        assert!(whole.iter().flatten().all(|s| s.odd == 0));
        for a in 0..2 {
            println!("{name} pair {a}: {n} sessions, ruler {}, chips {}, ruler less chips {}, river {}", show(mean(&whole, &|r| r[a].ways[1])), show(mean(&whole, &|r| r[a].chips)),
                show(mean(&whole, &|r| r[a].ways[1] - r[a].chips)), show(mean(&whole, &|r| r[a].streets[3])));
        }
        if forks {
            let one = play(of(None));
            let both: Vec<Vec<Sums>> = whole.iter().zip(&one).map(|(w, o)| { assert!(w.iter().zip(o).all(|(x, y)| x.streets[..3] == y.streets[..3] && x.chips == y.chips)); w.iter().chain(o).copied().collect() }).collect();
            for a in 0..2 {
                println!("{name} pair {a}: rivers whole less one by one {}", show(mean(&both, &|r| r[a].streets[3] - r[a + 2].streets[3])));
            }
        }
    }
}

//! Our own table for trying the bot: against simple players, and against versions of itself.
use crate::bot::*;
use crate::cards::*;
use crate::game::*;
use crate::train::Deal;
use std::collections::BTreeMap;
use std::sync::atomic::*;
use std::sync::Mutex;

#[derive(Clone, Copy, Debug)]
pub enum Who {
    Bot(Ways, usize),
    Calls,
    Folds,
    Wild,
    Random,
    /// Plays good cards only, and bets when its hand is good.
    Tight,
}
pub fn who(name: &str) -> Who {
    match name {
        "calls" => Who::Calls,
        "folds" => Who::Folds,
        "wild" => Who::Wild,
        "random" => Who::Random,
        "tight" => Who::Tight,
        n => {
            // bot[:river=on][:clean=0.1][:file=1]
            let (mut w, mut f) = (BEST, 0);
            for p in n.split(':').skip(1) {
                match p.split_once('=').unwrap() {
                    ("river", x) => w.river = x == "on",
                    ("clean", x) => w.clean = x.parse().unwrap(),
                    ("file", x) => f = x.parse().unwrap(),
                    _ => panic!("{p}"),
                }
            }
            Who::Bot(w, f)
        }
    }
}

pub fn act(w: Who, brains: &[Brain], s: &Seen, h: &Hand, rng: &mut Rng) -> (Act, &'static str) {
    let menu = h.menu(1.0);
    let has = |k: usize| menu[k].is_some();
    let or_call = |k: usize| menu[k].unwrap_or(Act::Call);
    let a = match w {
        Who::Bot(ways, f) => {
            let (v, from) = brains[f].decide(s, ways);
            let mut x = rng.f();
            let mut a = v[0].0;
            for (m, p) in v {
                if p > 0.0 {
                    a = m;
                    x -= p;
                    if x < 0.0 {
                        break;
                    }
                }
            }
            return (a, from);
        }
        Who::Calls => Act::Call,
        Who::Folds => if has(0) && rng.f() < 0.8 { Act::Fold } else if rng.f() < 0.1 { or_call(2) } else { Act::Call },
        Who::Wild => if rng.f() < 0.55 { or_call([2, 3, 3, 5][rng.below(4)]) } else if has(0) && rng.f() < 0.2 { Act::Fold } else { Act::Call },
        Who::Random => loop {
            if rng.below(3) == 0 {
                break Act::Call;
            }
            if let Some(a) = menu[rng.below(MOVES)] {
                break a;
            }
        },
        Who::Tight => {
            let b = &brains[0];
            let e = b.strength(s.board, s.hole).powf(((h.live().count_ones() - 1) as f32).min(2.0).max(1.0).sqrt());
            let c = h.to_call() as f32;
            let price = c / (c + h.pot() as f32);
            let good = if h.street == 0 { 0.6 } else { 0.72 };
            if e > good + 0.1 * (h.raises.max(h.bumps) as f32) { or_call(3) } else if c > 0.0 && e < (price + 0.15).max(if h.street == 0 { 0.55 } else { 0.0 }) { Act::Fold } else { Act::Call }
        }
    };
    (a, "")
}

/// One `a` among five `b` in every seat on the same cards; bb/100 of `a` with one standard error.
pub fn play(brains: &[Brain], a: Who, b: Who, deals: usize, seed: u64, worst: usize) {
    let next = AtomicUsize::new(0);
    let all = Mutex::new((vec![], BTreeMap::<String, (u64, f64, f64)>::new(), Vec::<(f32, String)>::new()));
    std::thread::scope(|s| {
        for _ in 0..4 {
            s.spawn(|| {
                let (mut mine, mut from, mut logs) = (vec![], BTreeMap::<String, (u64, f64, f64)>::new(), vec![]);
                loop {
                    let d = next.fetch_add(1, Ordering::Relaxed);
                    if d >= deals {
                        break;
                    }
                    let mut rng = Rng::new(seed.wrapping_mul(1 << 32) + d as u64);
                    let deal = Deal::new(&brains[0].t, &mut rng);
                    let mut sum = 0.0;
                    for me in 0..N {
                        let mut h = Hand::new([STACK; N]);
                        let mut played = vec![];
                        let mut rngs: Vec<Rng> = (0..N).map(|j| Rng::new(seed ^ (d * 6 + j) as u64)).collect();
                        while !h.over {
                            let i = h.actor as usize;
                            let n = [0, 3, 4, 5][h.street as usize];
                            let seen = Seen { stacks: [STACK; N], hole: deal.hole[i], board: &deal.board[..n], played: &played };
                            let t = std::time::Instant::now();
                            let (m, f) = act(if i == me { a } else { b }, brains, &seen, &h, &mut rngs[i]);
                            if i == me {
                                let e = from.entry(format!("{} {}", ["before", "flop", "turn", "river"][h.street as usize], f)).or_default();
                                let ms = t.elapsed().as_secs_f64() * 1e3;
                                *e = (e.0 + 1, e.1 + ms, e.2.max(ms));
                            }
                            if let Act::To(x) = m {
                                let (lo, hi) = h.raise_range().expect("a raise is legal");
                                assert!(lo <= x && x <= hi);
                            }
                            played.push(m);
                            h.apply(m);
                        }
                        let r = h.result(me, &deal.strength, &[STACK; N]);
                        sum += r as f64;
                        if worst > 0 {
                            logs.push((r, tell(&deal, me, &played)));
                            if logs.len() > 4 * worst + 100 {
                                logs.sort_by(|x, y| x.0.total_cmp(&y.0));
                                logs.truncate(worst);
                            }
                        }
                    }
                    mine.push(sum / 6.0);
                }
                let mut g = all.lock().unwrap();
                g.0.extend(mine);
                g.2.extend(logs);
                for (k, v) in from {
                    let e = g.1.entry(k).or_default();
                    *e = (e.0 + v.0, e.1 + v.1, e.2.max(v.2));
                }
            });
        }
    });
    let (v, from, mut logs) = all.into_inner().unwrap();
    let n = v.len() as f64;
    let m = v.iter().sum::<f64>() / n;
    let sd = (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0)).sqrt();
    println!("{a:?} among five {b:?}: {m:+.1} +- {:.1} bb/100, {} hands", sd / n.sqrt(), v.len() * 6);
    for (k, (n, ms, top)) in from {
        println!("  {k}: {n} moves, {:.2} ms on average, {top:.0} at most", ms / n as f64);
    }
    logs.sort_by(|x, y| x.0.total_cmp(&y.0));
    for (r, l) in logs.iter().take(worst) {
        println!("{:+.1} bb  {l}", r / 100.0);
    }
}

pub fn tell(d: &Deal, me: usize, played: &[Act]) -> String {
    let cards = |c: &[u8]| c.iter().map(|&c| show(c)).collect::<String>();
    let names = ["BTN", "SB", "BB", "UTG", "HJ", "CO"];
    let mut h = Hand::new([STACK; N]);
    let mut t = format!("{} {} |", names[me], cards(&d.hole[me]));
    let mut street = 0;
    for a in played {
        if h.street != street {
            street = h.street;
            let n = [0, 3, 4, 5][street as usize];
            t += &format!(" | {} ({}):", cards(&d.board[if n == 3 { 0 } else { n - 1 }..n]), h.pot() as f32 / 100.0);
        }
        let i = h.actor as usize;
        let what = match a {
            Act::Fold => "f".to_string(),
            Act::Call => if h.to_call() == 0 { "x".into() } else { "c".into() },
            Act::To(x) => format!("r{}", *x as f32 / 100.0),
        };
        if !(street == 0 && *a == Act::Fold && i != me) {
            t += &format!(" {}{}{}", names[i], if i == me { "* " } else { " " }, what);
        }
        h.apply(*a);
    }
    for j in 0..N {
        if j != me && h.folded >> j & 1 == 0 {
            t += &format!(" ; {} had {}", names[j], cards(&d.hole[j]));
        }
    }
    t + &format!(" ; board {}", cards(&d.board))
}

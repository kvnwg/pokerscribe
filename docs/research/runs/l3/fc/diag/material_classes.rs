// A diagnostic after FC-A's stop. Build it as the main.rs of a crate that depends on
// engine/crates/oppmodel (by path) and serde_json; pass it the .psbook files.
// BARS="0.8,0.95 0.9,0.98": the sign ramps to read. Share of six-max postflop classes in pots of two that are material (l3.json's ramps, n_eff >= 10)
// in each bot's model of a book, weighted by the class's decisions, and the feature that makes them so.
use oppmodel::notes::{normal_cdf, FEATURE_NAMES};
use oppmodel::*;
fn ramp(x: f64, r: (f64, f64)) -> f64 { ((x - r.0) / (r.1 - r.0)).clamp(0.0, 1.0) }
fn main() {
    let bars: Vec<(f64, f64)> = std::env::var("BARS").unwrap_or("0.8,0.95".into()).split(' ').map(|b| { let (x, y) = b.split_once(',').unwrap(); (x.parse().unwrap(), y.parse().unwrap()) }).collect();
    for bar in bars { println!("sign ramp {bar:?}"); read(bar); }
}
fn read(bar: (f64, f64)) {
    let sig = SigmaStar { file_sha256: "f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b".into(),
        read_rules: "never-all-in+near-all-in".into(), tables: "k10".into() };
    let mut total: std::collections::BTreeMap<String, (f64, f64, f64, f64, [f64; 6], usize)> = Default::default();
    for f in std::env::args().skip(1) {
        let b = Book::load(std::path::Path::new(&f), &Environment::from_name("simulator").unwrap(), &sig).unwrap();
        let name = std::path::Path::new(&f).file_stem().unwrap().to_str().unwrap().to_string();
        let parts: Vec<&str> = name.split('-').collect();
        let key = if parts[0].len() == 2 { format!("{}@300", parts[1]) } else { format!("{}-{}@{}", parts[0], parts[1], parts[parts.len() - 1]) };
        let e = total.entry(key).or_default();
        for p in 0..b.players() {
            let m = b.store().snapshot(p);
            let fmt = b.store().format();
            e.5 += 1;
            for l4 in 0..fmt.level_len()[4] {
                let per3 = l4 / (fmt.positions() * 4);
                let (multi, l2) = (per3 % 2, per3 / 2 / 4);
                if multi == 1 || l2 / 4 == 0 { continue; }
                let st = fmt.level_start();
                let path = |l5| ClassPath { dense: [st[0] as u32, (st[1] + l2 / 4) as u32, (st[2] + l2) as u32,
                    (st[3] + per3) as u32, (st[4] + l4) as u32], l5 };
                let w = m.dense[st[4] + l4].decisions as f64;
                if w == 0.0 { continue; }
                for t in 0..24u32 {
                    let ev = m.evidence(&path(Some(l4 as u32 * 24 + t)));
                    let w = w / 24.0;
                    e.0 += w;
                    if ev.n_eff < 10.0 { continue; }
                    e.1 += w;
                    let (mut best, mut arg) = (0.0, 0);
                    for i in 0..6 {
                        let mu = ev.mean[i].abs();
                        let v = ramp(normal_cdf(mu / ev.sd[i]), bar) * ramp(mu, (0.25, 0.5));
                        if v > best { best = v; arg = i; }
                    }
                    if best > 0.0 { e.2 += w; e.3 += w * best; e.4[arg] += w; }
                }
            }
        }
    }
    println!("book@hands: bots, decisions a bot in seen classes, share with n_eff>=10, share material, mean m where material, by feature");
    for (k, e) in total {
        let by: Vec<String> = (0..6).map(|i| format!("{} {:.0}%", FEATURE_NAMES[i], 100.0 * e.4[i] / e.2.max(1e-9))).collect();
        println!("{k}: {} bots, {:.1}, {:.1}%, {:.1}%, {:.2}, {}", e.5, e.0 / e.5 as f64, 100.0 * e.1 / e.0, 100.0 * e.2 / e.0, e.3 / e.2.max(1e-9), by.join(", "));
    }
}

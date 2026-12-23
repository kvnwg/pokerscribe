// Which average does "seat by seat" bot mixing keep? 3-player Leduc, external sampling, each other
// seat a bot with probability RHO. Four averages of the SAME run:
//  A   opponents' nodes only (plain adds)       B   the learner's own nodes, own reach x (n-1)
//  AB  both, as the patched trainer does        X   the true average: own reach only, read on a
//      grid of iterations by a full walk, same linear weights
use cfr::{child, Action, Game, Node, Rng};
use std::collections::HashMap;
use toygames::Leduc;
const N: usize = 3;
#[derive(Clone, Default)]
struct Set { v: [f64; 3], r: [f64; 3], a: [f64; 3], b: [f64; 3], x: [f64; 3], n: usize }
struct T { g: Leduc, m: HashMap<u64, Set>, bots: Vec<[f64; 4]>, seed: u64, w: f64, adv: bool }
fn hash(mut z: u64) -> f64 { z = z.wrapping_add(0x9e3779b97f4a7c15); z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9); z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb); ((z ^ (z >> 31)) >> 11) as f64 / (1u64 << 53) as f64 }
fn rm(r: &[f64; 3], n: usize) -> [f64; 3] {
    let s: f64 = r[..n].iter().map(|x| x.max(0.0)).sum();
    let mut p = [0.0; 3];
    for i in 0..n { p[i] = if s > 0.0 { r[i].max(0.0) / s } else { 1.0 / n as f64 } }
    p
}
fn norm(s: &[f64; 3], n: usize) -> [f64; 3] { rm(s, n) }
impl T {
    // a style's fixed play at an information set: random tilt to fold/call/raise, moved by the set
    fn bot(&self, k: usize, key: u64, acts: &[Action]) -> [f64; 3] {
        let st = self.bots[k];
        let mut p = [0.0; 3];
        let mut s = 0.0;
        for (i, &a) in acts.iter().enumerate() {
            let e = hash(self.seed ^ key.wrapping_mul(31) ^ ((k as u64) << 50) ^ a as u64);
            p[i] = (st[a as usize] * (0.3 + 1.4 * e)).powf(st[3]);
            s += p[i];
        }
        p.iter_mut().for_each(|x| *x /= s);
        p
    }
    fn ext(&mut self, s: &<Leduc as Game>::State, me: usize, ty: &[usize; N], reach: f64, ag: usize, rng: &mut Rng) -> f64 {
        match self.g.node(s) {
            Node::Terminal => self.g.utility(s, me),
            Node::Chance => { let mut v = vec![]; let a = self.g.sample_chance(s, rng, &mut v); let c = child(&self.g, s, a); self.ext(&c, me, ty, reach, ag, rng) }
            Node::Player(q) => {
                let mut acts = vec![]; self.g.legal_actions(s, &mut acts); let n = acts.len(); let key = self.g.info_key(s);
                if q != me && ty[q] > 0 {
                    let p = self.bot(ty[q] - 1, key, &acts);
                    let i = rng.sample(&p[..n]);
                    let c = child(&self.g, s, acts[i]);
                    return self.ext(&c, me, ty, reach, ag, rng);
                }
                let w = self.w;
                let e = self.m.entry(key).or_default(); e.n = n;
                let free = ag != 9 && q != ag;
                let p = rm(if free { &e.v } else { &e.r }, n);
                if q == me {
                    if (0..N).all(|k| k == me || ty[k] > 0) && reach > 0.0 { let k = if ag == 9 { N - 1 } else { 1 } as f64; for i in 0..n { e.b[i] += w * reach * k * p[i] } }
                    let mut u = [0.0; 3]; let mut v = 0.0;
                    for i in 0..n { let c = child(&self.g, s, acts[i]); u[i] = self.ext(&c, me, ty, reach * p[i], ag, rng); v += p[i] * u[i]; }
                    let e = self.m.get_mut(&key).unwrap();
                    for i in 0..n { let d = w * (u[i] - v); if free { e.v[i] += d } else { e.r[i] += d } }
                    v
                } else {
                    if !free { for i in 0..n { e.a[i] += w * p[i] } }
                    let i = rng.sample(&p[..n]); let c = child(&self.g, s, acts[i]);
                    self.ext(&c, me, ty, reach, ag, rng)
                }
            }
        }
    }
    // own reach of every set, from the player's own earlier choices: walk all histories once a set
    fn exact(&mut self, own: &HashMap<u64, Vec<(u64, usize)>>) {
        let mut out = vec![];
        for (k, path) in own { if let Some(e) = self.m.get(k) {
            let mut r = 1.0; for (j, i) in path { r *= self.m.get(j).map_or(1.0 / 2.0, |e| rm(&e.r, e.n)[*i]); }
            out.push((*k, r, rm(&e.r, e.n)));
        } }
        for (k, r, p) in out { let w = self.w; let e = self.m.get_mut(&k).unwrap(); for i in 0..3 { e.x[i] += w * r * p[i] } }
    }
    fn paths(&self, s: &<Leduc as Game>::State, own: &mut [Vec<(u64, usize)>; N], out: &mut HashMap<u64, Vec<(u64, usize)>>) {
        match self.g.node(s) {
            Node::Terminal => {}
            Node::Chance => { let mut v = vec![]; self.g.chance_outcomes(s, &mut v); for (a, _) in v { self.paths(&child(&self.g, s, a), own, out) } }
            Node::Player(q) => { let mut acts = vec![]; self.g.legal_actions(s, &mut acts); let key = self.g.info_key(s);
                out.entry(key).or_insert_with(|| own[q].clone());
                for (i, &a) in acts.iter().enumerate() { own[q].push((key, i)); self.paths(&child(&self.g, s, a), own, out); own[q].pop(); } }
        }
    }
    fn pol(&self, which: usize, key: u64, n: usize) -> [f64; 3] {
        match self.m.get(&key) { None => rm(&[0.0; 3], n), Some(e) => match which {
            0 => norm(&e.a, n), 1 => norm(&e.b, n), 2 => { let mut s = e.a; for i in 0..3 { s[i] += e.b[i] } norm(&s, n) }, _ => norm(&e.x, n) } }
    }
    // exact value of seat `me` playing average `which`; the others: types ty (0 = plays average X)
    fn val(&self, s: &<Leduc as Game>::State, me: usize, which: usize, ty: &[usize; N], ) -> f64 {
        match self.g.node(s) {
            Node::Terminal => self.g.utility(s, me),
            Node::Chance => { let mut v = vec![]; self.g.chance_outcomes(s, &mut v); v.iter().map(|&(a, p)| p * self.val(&child(&self.g, s, a), me, which, ty)).sum() }
            Node::Player(q) => { let mut acts = vec![]; self.g.legal_actions(s, &mut acts); let key = self.g.info_key(s); let n = acts.len();
                let p = if q != me && ty[q] > 0 { self.bot(ty[q] - 1, key, &acts) } else { self.pol(if q == me { which } else { 3 }, key, n) };
                (0..n).filter(|&i| p[i] > 0.0).map(|i| p[i] * self.val(&child(&self.g, s, acts[i]), me, which, ty)).sum() }
        }
    }
    // the most a best response wins against the other two playing `which` (self-play tables)
    fn vs(&self, s: &<Leduc as Game>::State, me: usize, o: &T, ty: &[usize; N]) -> f64 {
        match self.g.node(s) {
            Node::Terminal => self.g.utility(s, me),
            Node::Chance => { let mut v = vec![]; self.g.chance_outcomes(s, &mut v); v.iter().map(|&(a, p)| p * self.vs(&child(&self.g, s, a), me, o, ty)).sum() }
            Node::Player(q) => { let mut acts = vec![]; self.g.legal_actions(s, &mut acts); let key = self.g.info_key(s); let n = acts.len();
                let p = if q == me { self.pol(2, key, n) } else if ty[q] > 0 { self.bot(ty[q] - 1, key, &acts) } else { o.pol(2, key, n) };
                (0..n).filter(|&i| p[i] > 0.0).map(|i| p[i] * self.vs(&child(&self.g, s, acts[i]), me, o, ty)).sum() }
        }
    }
    fn br(&self, me: usize, which: usize) -> f64 {
        struct P<'a>(&'a T, usize);
        impl cfr::Policy for P<'_> { fn action_probs(&self, key: u64, out: &mut [f64]) { let n = out.len(); out.copy_from_slice(&self.0.pol(self.1, key, n)[..n]); } }
        cfr::best_response_value(&self.g, &P(self, which), me)
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (seed, iters, rho): (u64, u64, f64) = (a[1].parse().unwrap(), a[2].parse().unwrap(), a[3].parse().unwrap());
    let k = 40;
    let mut rng = Rng::new(seed);
    let bots: Vec<[f64; 4]> = (0..k).map(|_| [0.05 + 0.9 * rng.next_f64(), 0.3 + rng.next_f64(), 0.05 + rng.next_f64(), 0.7 + 1.5 * rng.next_f64()]).collect();
    let root = Leduc::new(3).root();
    let mut all = vec![];
    for (name, rho, adv, seat, mult) in [("E", 0.0, false, false, 2), ("T", rho, false, false, 1), ("S", rho, false, true, 1), ("R", rho, true, false, 1)] {
        let iters = iters * mult;
        let mut rng = Rng::new(seed * 1000 + 7);
        let mut t = T { g: Leduc::new(3), m: HashMap::new(), bots: bots.clone(), seed, w: 1.0, adv };
        let mut own = HashMap::new(); t.paths(&root, &mut [vec![], vec![], vec![]], &mut own);
        let until = iters * 55 / 100;
        for it in 1..=iters {
            t.w = (it.min(until) as f64) / until as f64;
            for p in 0..N {
                let mut ty = [0; N];
                let same = rng.next_f64() < 0.5; let one = 1 + rng.below(k) as usize; let whole = rng.next_f64() < rho;
                for s in 0..N { if s != p && (if seat { rng.next_f64() < rho } else { whole }) { ty[s] = if same { one } else { 1 + rng.below(k) as usize } } }
                if t.adv {
                    let j = rng.below(N - 1); let agent = if j >= p { j + 1 } else { j };
                    t.ext(&root, p, &[0; N], 1.0, agent, &mut rng);
                }
                let ag = if t.adv { p } else { 9 };
                t.ext(&root, p, &ty, 1.0, ag, &mut rng);
            }
            if it % (iters / 200) == 0 { t.exact(&own); }
        }
        all.push((name, t));
    }
    let tys: Vec<[usize; 3]> = (0..8).map(|i| [1 + i, 1 + (i * 7 + 3) % k, 1 + (i * 11 + 5) % k]).collect();
    let avg = |x: &T, o: &T, ty: &[usize; 3]| (0..N).map(|p| x.vs(&root, p, o, ty)).sum::<f64>() / N as f64;
    println!("arm  vs bots   one of it among E   one E among it   best response against copies: kept average, true average");
    for (name, t) in &all {
        let bots = tys.iter().map(|ty| avg(t, t, ty)).sum::<f64>() / tys.len() as f64;
        let br = |w| (0..N).map(|p| t.br(p, w)).sum::<f64>() / N as f64;
        println!("{name}   {:+.4}   {:+.4}             {:+.4}          {:.4}  {:.4}", bots, avg(t, &all[0].1, &[0; 3]), avg(&all[0].1, t, &[0; 3]), br(2), br(3));
    }
}

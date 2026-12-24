//! For COUNCIL_ON_B.md, on #351's council (put it in engine/crates/council/examples): what a council on an outside bot asks, decision by decision. One thread.
use std::sync::{Arc, Mutex};
use std::time::Instant;
use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{agent, Council, Named};
use council::File;
use exam::tables::{table, Kind};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card};
use outside::strategy::{parse, Asked};

#[derive(Default, Clone, Copy)]
struct Use { range_calls: u64, range_q: u64, one_calls: u64, one_q: u64, ms: f64 }
struct Counted { bot: Asked, used: Arc<Mutex<Use>> }
impl Counted {
    fn asked(&self) -> u64 { self.bot.counts().lock().unwrap().asked }
}
impl Strategy for Counted {
    fn action_probs(&self, p: &PublicState<'_>, h: [Card; 2], out: &mut ActionProbs) {
        let (a, t) = (self.asked(), Instant::now());
        self.bot.action_probs(p, h, out);
        let mut u = self.used.lock().unwrap();
        u.one_calls += 1; u.one_q += self.asked() - a; u.ms += t.elapsed().as_secs_f64() * 1e3;
    }
    fn action_prob_for_range(&self, p: &PublicState<'_>, x: Action, hs: &[[Card; 2]], out: &mut [f64]) {
        let (a, t) = (self.asked(), Instant::now());
        self.bot.action_prob_for_range(p, x, hs, out);
        let mut u = self.used.lock().unwrap();
        u.range_calls += 1; u.range_q += self.asked() - a; u.ms += t.elapsed().as_secs_f64() * 1e3;
    }
}
impl File for Counted {}
struct Watched { inner: Box<dyn Player>, used: Arc<Mutex<Use>>, rows: Arc<Mutex<Vec<(Use, f64)>>>, end: Arc<Mutex<Use>> }
impl Player for Watched {
    fn begin_session(&mut self, s: u64) { self.inner.begin_session(s) }
    fn begin_hand(&mut self, v: &View<'_>) { self.inner.begin_hand(v) }
    fn act(&mut self, v: &View<'_>) -> Action {
        *self.used.lock().unwrap() = Use::default();
        let t = Instant::now();
        let a = self.inner.act(v);
        self.rows.lock().unwrap().push((*self.used.lock().unwrap(), t.elapsed().as_secs_f64() * 1e3));
        a
    }
    fn end_hand(&mut self, v: &View<'_>) {
        *self.used.lock().unwrap() = Use::default();
        self.inner.end_hand(v);
        let u = *self.used.lock().unwrap();
        let mut e = self.end.lock().unwrap();
        e.range_q += u.range_q; e.one_q += u.one_q; e.ms += u.ms;
    }
}
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (at, options, sessions) = (&a[0], &a[1], a[2].parse::<u64>().unwrap());
    for kind in [Kind::Formula, Kind::Amateur, Kind::Learned] {
        let (settings, suits) = parse(at).unwrap();
        let used: Arc<Mutex<Use>> = Arc::default();
        let file: Arc<dyn File> = Arc::new(Counted { bot: Asked::new(settings, suits).unwrap(), used: Arc::clone(&used) });
        let name = format!("x?{options}");
        let council = agent("council", Arc::new(Council::new(file, Named::parse(&name).unwrap().options)));
        let (rows, end): (Arc<Mutex<Vec<(Use, f64)>>>, Arc<Mutex<Use>>) = Default::default();
        let (r, e) = (Arc::clone(&rows), Arc::clone(&end));
        let arm = Agent::new("watched", move || Box::new(Watched { inner: council.player(), used: Arc::clone(&used), rows: Arc::clone(&r), end: Arc::clone(&e) }));
        let config = SessionConfig { hands: 300, threads: 1, ..SessionConfig::new(1_316_935, sessions) };
        let five = |s| table(kind, 1_316_640, s).unwrap();
        let t = Instant::now();
        let out = play_sessions(&config, &[arm], &five, &|_| {}).unwrap();
        let rows = rows.lock().unwrap(); let end = *end.lock().unwrap();
        let n = rows.len() as f64;
        let hedged: Vec<_> = rows.iter().filter(|x| x.0.one_calls > 1).collect();
        let sum = |f: &dyn Fn(&(Use, f64)) -> f64| rows.iter().map(f).sum::<f64>();
        let mut qs: Vec<u64> = rows.iter().map(|x| x.0.range_q + x.0.one_q).collect(); qs.sort_unstable();
        let q = |p: f64| qs[((qs.len() - 1) as f64 * p) as usize];
        println!("{kind:?} {options}: illegal {:?}, bb/100 {:.1?}, decisions {n} ({:.2} a hand), hedged {} ({:.1}%), questions {} = range {} + single {} + after the hand {}; a hedge {:.0} single; a decision middle {} 90% {} 99% {} most {}; seconds {:.0}, in the bot {:.0}",
            out.iter().map(|r| r.illegal[0]).sum::<u64>(), out.iter().map(|r| r.bb_per_100[0]).collect::<Vec<_>>(), n / (300.0 * sessions as f64), hedged.len(), 100.0 * hedged.len() as f64 / n,
            sum(&|x| (x.0.range_q + x.0.one_q) as f64) + (end.range_q + end.one_q) as f64, sum(&|x| x.0.range_q as f64), sum(&|x| x.0.one_q as f64), end.range_q + end.one_q,
            hedged.iter().map(|x| x.0.one_q).sum::<u64>() as f64 / hedged.len().max(1) as f64, q(0.5), q(0.9), q(0.99), q(1.0), t.elapsed().as_secs_f64(), (sum(&|x| x.0.ms) + end.ms) / 1e3);
    }
}

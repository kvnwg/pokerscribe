//! `Store`: one per agent, one entry per opponent (plan, section 1.5).
//!
//! Decisions read a consistent snapshot of a player's model and never wait for an update: an
//! update builds the player's new entry beside the old one (a copy, into the spare buffer
//! when no reader still holds it, so no allocation) and swaps a pointer. The same layout is
//! the file format: a version header, then the arrays.

use std::io::{self, Read, Write};
use std::sync::{Arc, Mutex, RwLock};

use crate::changes::{Change, Detector, SIGNALS};
use crate::class::{Format, FEATURES};
use crate::config::ModelConfig;
use crate::linalg::SYM;
use crate::model::{Image, ImageNode, L5Table, Node, PlayerModel, Showdown, Tally};
use crate::obs::HandObs;
use crate::update::{Scratch, UpdateInfo};

/// A player's index in a store.
pub type PlayerId = usize;

struct Slot {
    current: RwLock<Arc<PlayerModel>>,
    spare: Mutex<Option<Arc<PlayerModel>>>,
}

/// The mean of the players' L0 numbers, learned online in one run (one store) only.
#[derive(Clone, Debug, Default)]
struct Population {
    contrib: Vec<Option<[f64; FEATURES]>>,
}

impl Population {
    fn mean(&self, prior: f64) -> [f32; FEATURES] {
        let mut sum = [0.0; FEATURES];
        let mut n = 0.0;
        for c in self.contrib.iter().flatten() {
            for f in 0..FEATURES {
                sum[f] += c[f];
            }
            n += 1.0;
        }
        sum.map(|s| (s / (n + prior)) as f32)
    }
}

pub struct Store {
    cfg: ModelConfig,
    format: Format,
    slots: Vec<Slot>,
    population: Mutex<Population>,
}

impl PlayerModel {
    /// Makes `self` a copy of `other`, reusing `self`'s buffers.
    pub fn copy_from(&mut self, other: &PlayerModel) {
        self.format = other.format;
        self.hands = other.hands;
        self.dense.clone_from(&other.dense);
        self.tallies.clone_from(&other.tallies);
        self.l5.copy_from(&other.l5);
        self.detector.run.clone_from(&other.detector.run);
        self.detector.ones.clone_from(&other.detector.ones);
        self.detector.zeros.clone_from(&other.detector.zeros);
        self.detector.hands = other.detector.hands;
        self.detector.last_declared = other.detector.last_declared;
        self.detector.changes.clone_from(&other.detector.changes);
        self.image.copy_from(&other.image);
        self.showdowns.clone_from(&other.showdowns);
        self.showdown_head = other.showdown_head;
        self.change_hand = other.change_hand;
        self.population = other.population;
        self.tau2 = other.tau2;
        self.n0 = other.n0;
        self.ln_rho = other.ln_rho;
        self.floor = other.floor;
    }
}

impl Store {
    pub fn new(format: Format, cfg: ModelConfig) -> Store {
        Store {
            cfg,
            format,
            slots: Vec::new(),
            population: Mutex::new(Population::default()),
        }
    }

    pub fn config(&self) -> &ModelConfig {
        &self.cfg
    }

    pub fn format(&self) -> Format {
        self.format
    }

    pub fn players(&self) -> usize {
        self.slots.len()
    }

    /// A new player, at the population's current numbers.
    pub fn add_player(&mut self) -> PlayerId {
        let pop = self.population();
        let model = PlayerModel::new(self.format, &self.cfg, pop);
        self.slots.push(Slot {
            current: RwLock::new(Arc::new(model)),
            spare: Mutex::new(None),
        });
        self.population.lock().unwrap().contrib.push(None);
        self.slots.len() - 1
    }

    /// The population's numbers now (the mean of the players' L0 numbers, shrunk toward 0).
    pub fn population(&self) -> [f32; FEATURES] {
        self.population.lock().unwrap().mean(self.cfg.population_prior)
    }

    /// The player's model as it stands: a snapshot that later updates don't change.
    #[inline]
    pub fn snapshot(&self, player: PlayerId) -> Arc<PlayerModel> {
        Arc::clone(&self.slots[player].current.read().unwrap())
    }

    /// Learns from one hand: the update runs on a copy beside the current model, which is
    /// then swapped in. Readers holding a snapshot keep theirs.
    pub fn update(&self, player: PlayerId, obs: &HandObs, scratch: &mut Scratch) -> UpdateInfo {
        let slot = &self.slots[player];
        let current = self.snapshot(player);
        let spare = slot.spare.lock().unwrap().take();
        let mut next = match spare {
            Some(mut a) => match Arc::get_mut(&mut a) {
                Some(m) => {
                    m.copy_from(&current);
                    a
                }
                None => Arc::new((*current).clone()),
            },
            None => Arc::new((*current).clone()),
        };
        let pop = self.population();
        let model = Arc::get_mut(&mut next).expect("the new entry is ours alone");
        let info = model.update(obs, &self.cfg, pop, scratch);
        let contrib = (model.dense[0].n_eff as f64 >= self.cfg.population_min).then(|| model.root_mean().map(|x| x as f64));
        self.population.lock().unwrap().contrib[player] = contrib;
        drop(current);
        let old = std::mem::replace(&mut *slot.current.write().unwrap(), next);
        *slot.spare.lock().unwrap() = Some(old);
        info
    }

    /// Bytes held for a player (its model; the spare buffer, when there is one, doubles it).
    pub fn player_bytes(&self, player: PlayerId) -> usize {
        self.snapshot(player).bytes()
    }

    // ----- the file -----

    pub fn save(&self, w: &mut impl Write) -> io::Result<()> {
        let mut out = Out::default();
        out.bytes(MAGIC);
        out.u32(VERSION);
        out.u8(self.format.code());
        let json = self.cfg.to_json();
        out.u32(json.len() as u32);
        out.bytes(json.as_bytes());
        out.u32(self.slots.len() as u32);
        let pop = self.population.lock().unwrap().clone();
        for (i, _) in self.slots.iter().enumerate() {
            match pop.contrib[i] {
                Some(c) => {
                    out.u8(1);
                    for x in c {
                        out.f64(x);
                    }
                }
                None => out.u8(0),
            }
            write_model(&mut out, &self.snapshot(i));
        }
        let sum = fnv1a(&out.buf);
        out.u64(sum);
        w.write_all(&out.buf)
    }

    pub fn load(r: &mut impl Read) -> io::Result<Store> {
        let mut buf = Vec::new();
        r.read_to_end(&mut buf)?;
        if buf.len() < MAGIC.len() + 8 {
            return Err(bad("too short"));
        }
        let (body, tail) = buf.split_at(buf.len() - 8);
        if fnv1a(body).to_le_bytes() != tail {
            return Err(bad("checksum"));
        }
        let mut inp = In { buf: body, at: 0 };
        if inp.take(MAGIC.len())? != MAGIC {
            return Err(bad("not an opponent store"));
        }
        let version = inp.u32()?;
        if version != VERSION {
            return Err(bad("unknown version"));
        }
        let format = Format::from_code(inp.u8()?).ok_or_else(|| bad("format"))?;
        let n = inp.u32()? as usize;
        let cfg = ModelConfig::from_json(std::str::from_utf8(inp.take(n)?).map_err(|_| bad("config"))?)
            .map_err(|_| bad("config"))?;
        let players = inp.u32()? as usize;
        let mut store = Store::new(format, cfg);
        for _ in 0..players {
            let contrib = match inp.u8()? {
                0 => None,
                _ => {
                    let mut c = [0.0; FEATURES];
                    for x in c.iter_mut() {
                        *x = inp.f64()?;
                    }
                    Some(c)
                }
            };
            let model = read_model(&mut inp, format, &store.cfg)?;
            store.slots.push(Slot {
                current: RwLock::new(Arc::new(model)),
                spare: Mutex::new(None),
            });
            store.population.lock().unwrap().contrib.push(contrib);
        }
        if inp.at != body.len() {
            return Err(bad("trailing bytes"));
        }
        Ok(store)
    }
}

const MAGIC: &[u8] = b"PSOPPMD\n";
const VERSION: u32 = 1;

fn bad(what: &str) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, format!("opponent store: {what}"))
}

fn fnv1a(bytes: &[u8]) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for &b in bytes {
        h ^= b as u64;
        h = h.wrapping_mul(0x0000_0100_0000_01b3);
    }
    h
}

#[derive(Default)]
struct Out {
    buf: Vec<u8>,
}

impl Out {
    fn bytes(&mut self, b: &[u8]) {
        self.buf.extend_from_slice(b);
    }
    fn u8(&mut self, x: u8) {
        self.buf.push(x);
    }
    fn u32(&mut self, x: u32) {
        self.buf.extend_from_slice(&x.to_le_bytes());
    }
    fn u64(&mut self, x: u64) {
        self.buf.extend_from_slice(&x.to_le_bytes());
    }
    fn f32(&mut self, x: f32) {
        self.buf.extend_from_slice(&x.to_le_bytes());
    }
    fn f64(&mut self, x: f64) {
        self.buf.extend_from_slice(&x.to_le_bytes());
    }
    fn node(&mut self, n: &Node) {
        for x in n.b {
            self.f32(x);
        }
        self.f32(n.n_eff);
        self.u32(n.last_hand);
        self.u32(n.decisions);
        self.u32(n.showdowns);
        for x in n.a {
            self.f32(x);
        }
        self.f32(n.spare);
    }
    fn image_node(&mut self, n: &ImageNode) {
        for x in n.mean.iter().chain(&n.prec) {
            self.f32(*x);
        }
        self.f32(n.n_eff);
        self.u32(n.last_hand);
    }
}

struct In<'a> {
    buf: &'a [u8],
    at: usize,
}

impl<'a> In<'a> {
    fn take(&mut self, n: usize) -> io::Result<&'a [u8]> {
        if self.at + n > self.buf.len() {
            return Err(bad("truncated"));
        }
        let s = &self.buf[self.at..self.at + n];
        self.at += n;
        Ok(s)
    }
    fn u8(&mut self) -> io::Result<u8> {
        Ok(self.take(1)?[0])
    }
    fn u32(&mut self) -> io::Result<u32> {
        Ok(u32::from_le_bytes(self.take(4)?.try_into().unwrap()))
    }
    fn f32(&mut self) -> io::Result<f32> {
        Ok(f32::from_le_bytes(self.take(4)?.try_into().unwrap()))
    }
    fn f64(&mut self) -> io::Result<f64> {
        Ok(f64::from_le_bytes(self.take(8)?.try_into().unwrap()))
    }
    fn node(&mut self) -> io::Result<Node> {
        let mut b = [0.0; FEATURES];
        for x in b.iter_mut() {
            *x = self.f32()?;
        }
        let n_eff = self.f32()?;
        let last_hand = self.u32()?;
        let decisions = self.u32()?;
        let showdowns = self.u32()?;
        let mut a = [0.0; SYM];
        for x in a.iter_mut() {
            *x = self.f32()?;
        }
        let spare = self.f32()?;
        Ok(Node {
            b,
            n_eff,
            last_hand,
            decisions,
            showdowns,
            a,
            spare,
        })
    }
    fn image_node(&mut self) -> io::Result<ImageNode> {
        let mut n = ImageNode::prior(1.0);
        for x in n.mean.iter_mut().chain(n.prec.iter_mut()) {
            *x = self.f32()?;
        }
        n.n_eff = self.f32()?;
        n.last_hand = self.u32()?;
        Ok(n)
    }
    fn count(&mut self, limit: usize) -> io::Result<usize> {
        let n = self.u32()? as usize;
        if n > limit {
            return Err(bad("count out of range"));
        }
        Ok(n)
    }
}

fn write_model(out: &mut Out, m: &PlayerModel) {
    out.u32(m.hands);
    out.u32(m.change_hand);
    for x in &m.population {
        out.f32(*x);
    }
    out.u32(m.dense.len() as u32);
    for n in &m.dense {
        out.node(n);
    }
    for t in &m.tallies {
        for x in t.v {
            out.f32(x);
        }
    }
    out.u32(m.l5.len() as u32);
    for (code, n) in m.l5.codes.iter().zip(&m.l5.nodes) {
        out.u32(*code);
        out.node(n);
    }
    let d = &m.detector;
    out.u32(d.run.len() as u32);
    for r in 0..d.run.len() {
        out.f32(d.run[r]);
        for k in 0..SIGNALS {
            out.f32(d.ones[r][k]);
            out.f32(d.zeros[r][k]);
        }
    }
    out.u32(d.hands);
    out.u32(d.last_declared);
    out.u32(d.changes.len() as u32);
    for c in &d.changes {
        out.u32(c.declared);
        out.u32(c.at);
        for x in c.after.iter().chain(&c.before) {
            out.f32(*x);
        }
    }
    let im = &m.image;
    out.u32(im.ring.len() as u32);
    out.bytes(&im.ring);
    out.u32(im.head as u32);
    out.u32(im.hands);
    out.u32(im.aggressive);
    out.f32(im.iota[0]);
    out.f32(im.iota[1]);
    out.image_node(&im.nodes[0]);
    out.image_node(&im.nodes[1]);
    out.u32(m.showdowns.len() as u32);
    out.u32(m.showdown_head as u32);
    for s in &m.showdowns {
        out.u32(s.hand);
        out.bytes(&s.cards);
        out.bytes(&s.board);
        out.u8(s.board_len);
        out.u8(s.line_len);
        out.bytes(&s.line);
    }
}

fn read_model(inp: &mut In<'_>, format: Format, cfg: &ModelConfig) -> io::Result<PlayerModel> {
    let mut m = PlayerModel::new(format, cfg, [0.0; FEATURES]);
    m.hands = inp.u32()?;
    m.change_hand = inp.u32()?;
    for x in m.population.iter_mut() {
        *x = inp.f32()?;
    }
    if inp.count(format.dense_nodes())? != format.dense_nodes() {
        return Err(bad("dense nodes"));
    }
    for n in m.dense.iter_mut() {
        *n = inp.node()?;
    }
    for t in m.tallies.iter_mut() {
        let mut v = [0.0; 16];
        for x in v.iter_mut() {
            *x = inp.f32()?;
        }
        *t = Tally { v };
    }
    let l5 = inp.count(format.l5_classes())?;
    m.l5 = L5Table::with_capacity(2 * l5);
    for _ in 0..l5 {
        let code = inp.u32()?;
        let node = inp.node()?;
        if code as usize >= format.l5_classes() || m.l5.find(code).is_some() {
            return Err(bad("L5 code"));
        }
        m.l5.get_or_insert(code, node);
    }
    let runs = inp.count(1 << 20)?;
    let mut d = Detector::new(cfg);
    d.run = vec![0.0; runs];
    d.ones = vec![[0.0; SIGNALS]; runs];
    d.zeros = vec![[0.0; SIGNALS]; runs];
    for r in 0..runs {
        d.run[r] = inp.f32()?;
        for k in 0..SIGNALS {
            d.ones[r][k] = inp.f32()?;
            d.zeros[r][k] = inp.f32()?;
        }
    }
    d.hands = inp.u32()?;
    d.last_declared = inp.u32()?;
    let changes = inp.count(1 << 16)?;
    for _ in 0..changes {
        let mut c = Change {
            declared: inp.u32()?,
            at: inp.u32()?,
            ..Change::default()
        };
        for x in c.after.iter_mut().chain(c.before.iter_mut()) {
            *x = inp.f32()?;
        }
        d.changes.push(c);
    }
    m.detector = d;
    let mut im = Image::new(cfg);
    let ring = inp.count(1 << 20)?;
    im.ring = inp.take(ring)?.to_vec();
    im.head = inp.u32()? as usize;
    im.hands = inp.u32()?;
    im.aggressive = inp.u32()?;
    im.iota = [inp.f32()?, inp.f32()?];
    im.nodes = [inp.image_node()?, inp.image_node()?];
    m.image = im;
    let shown = inp.count(1 << 24)?;
    m.showdown_head = inp.u32()? as usize;
    for _ in 0..shown {
        let hand = inp.u32()?;
        let mut s = Showdown {
            hand,
            cards: [0; 2],
            board: [0; 5],
            board_len: 0,
            line_len: 0,
            line: [0; 35],
        };
        s.cards.copy_from_slice(inp.take(2)?);
        s.board.copy_from_slice(inp.take(5)?);
        s.board_len = inp.u8()?;
        s.line_len = inp.u8()?;
        s.line.copy_from_slice(inp.take(35)?);
        m.showdowns.push(s);
    }
    Ok(m)
}

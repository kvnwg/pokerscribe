//! The update after a hand (plan, sections 1.2 and 1.5): the hand's likelihood under the
//! tilt (the hand known when shown at a showdown, summed over every hand the player could
//! hold when not), a few Newton steps on the hand's classes together, then each class's
//! evidence goes into the tree (online Laplace, [`crate::model`]).
//!
//! θ_c for a decision's class c is `y_c` (the class's number in the tree) plus each image
//! feature times its coefficient node. With z the stacked `y_c` and image coefficients, and
//! (m_n, P_n) their current posterior means and precisions (for `y_c`, from the tree down
//! the class's path):
//!
//! f(z) = log L(θ(z)) - ½ Σ_n (z_n - m_n)ᵀ P_n (z_n - m_n)
//!
//! For a hidden hand log L = log Σ_h w_h Π_t π_θ(a_t | b_t(h)), whose Hessian is
//! E_r[∇² log p_h] + Cov_r[∇ log p_h] (r the posterior over the hands): the information a
//! shown hand would give, less what hiding the hand takes away. At the mode z*, class c's
//! evidence is the Gaussian term with information `H_c` (its block of minus the Hessian,
//! kept positive semi-definite) and natural mean `H_c z*_c + g_c` (`g_c` the likelihood's
//! gradient there); it is absorbed at the class's deepest node and passed up the path. The
//! blocks between two classes of the same hand are left out. An image coefficient keeps
//! its own mean and precision.

use crate::class::{ClassPath, DENSE_LEVELS, FEATURES};
use crate::config::ModelConfig;
use crate::linalg::{cholesky, cholesky_solve, inverse6, pack, psd_clamp, sym_index, unpack, Mat6, SYM};
use crate::model::{tally, Node, PlayerModel, Showdown, Tally};
use crate::obs::{ActionKind, HandObs};
use crate::tilt::{bucket_terms, floored_row, strength_from_weights, tilt, BucketTerms};

/// What an update did.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct UpdateInfo {
    pub decisions: usize,
    /// Distinct classes and nodes the Newton steps solved together.
    pub classes: usize,
    pub nodes: usize,
    /// Newton steps that fell back to the complete-data information (the full Hessian was
    /// not negative definite).
    pub fallbacks: usize,
    /// The hand's log-likelihood at the start and at the end.
    pub log_lik_before: f64,
    pub log_lik_after: f64,
    /// The hand was skipped (no hand possible, or the likelihood not finite).
    pub skipped: bool,
    /// A change was declared at this hand.
    pub change: bool,
}

/// Buffers an update reuses from hand to hand.
#[derive(Default)]
pub struct Scratch {
    // Per decision.
    off: Vec<usize>,
    sig_off: Vec<usize>,
    sig: Vec<f64>,
    s: Vec<f64>,
    solid_w: Vec<f64>,
    terms: Vec<BucketTerms>,
    resp: Vec<f64>,
    pi: Vec<f64>,
    class_of: Vec<usize>,
    // Per combo.
    rw: Vec<f64>,
    ell: Vec<f64>,
    r: Vec<f64>,
    live: Vec<u32>,
    // Classes and variables.
    classes: Vec<ClassPath>,
    l5_slot: Vec<Option<usize>>,
    incidence: Vec<Vec<(usize, f64)>>,
    images: Vec<usize>,
    z: Vec<f64>,
    m: Vec<f64>,
    p: Vec<Mat6>,
    theta: Vec<[f64; FEATURES]>,
    gc: Vec<f64>,
    hc: Vec<f64>,
    hc_complete: Vec<f64>,
    gz: Vec<f64>,
    hz: Vec<f64>,
    hz_complete: Vec<f64>,
    a: Vec<f64>,
    delta: Vec<f64>,
    trial: Vec<f64>,
    g_h: Vec<f64>,
}

impl Scratch {
    pub fn new() -> Scratch {
        Scratch::default()
    }
}

impl PlayerModel {
    /// Learns from one finished hand. `population` is the store's current population mean
    /// (where L0 relaxes to if a change is declared).
    pub fn update(&mut self, obs: &HandObs, cfg: &ModelConfig, population: [f32; FEATURES], sc: &mut Scratch) -> UpdateInfo {
        let now = self.hands + 1;
        let mut info = UpdateInfo {
            decisions: obs.decisions.len(),
            ..UpdateInfo::default()
        };
        if !obs.decisions.is_empty() {
            self.learn(obs, cfg, now, sc, &mut info);
        }
        self.hands = now;
        // The change detector, the image, the showdowns.
        if let Some(_change) = self.detector.observe(obs.signals(), cfg) {
            self.relax_all(cfg.relax, now, population, cfg.tau_image);
            info.change = true;
        }
        self.image.push(obs.image, cfg);
        if let Some(c) = obs.shown {
            self.keep_showdown(obs, c as usize, now, cfg);
        }
        info
    }

    fn keep_showdown(&mut self, obs: &HandObs, c: usize, now: u32, cfg: &ModelConfig) {
        let mut sd = Showdown {
            hand: now,
            cards: obs.combos[c].cards,
            board: [0; 5],
            board_len: obs.board.len().min(5) as u8,
            line_len: 0,
            line: [0; 35],
        };
        sd.board[..sd.board_len as usize].copy_from_slice(&obs.board[..sd.board_len as usize]);
        for d in obs.decisions.iter().take(35) {
            let a = obs.actions_of(d)[d.taken as usize];
            sd.line[sd.line_len as usize] = d.situation.street << 6 | (d.situation.facing as u8) << 4 | a.code().min(15);
            sd.line_len += 1;
        }
        if self.showdowns.len() < cfg.showdowns_kept.max(1) {
            self.showdowns.push(sd);
        } else {
            self.showdowns[self.showdown_head] = sd;
            self.showdown_head = (self.showdown_head + 1) % self.showdowns.len();
        }
    }

    /// The model's predictive log-probability of the opponent's actions in a hand, summed
    /// over every hand they could hold (as in play: the cards shown afterwards are not
    /// used). With `solid` the tilt is off: σ* (floored) as the predictor.
    pub fn predictive_log_lik(&self, obs: &HandObs, cfg: &ModelConfig, solid: bool, sc: &mut Scratch) -> f64 {
        if obs.decisions.is_empty() {
            return 0.0;
        }
        sc.classes.clear();
        sc.class_of.clear();
        for d in &obs.decisions {
            let path = d.situation.path(self.format);
            let k = match sc.classes.iter().position(|c| *c == path) {
                Some(k) => k,
                None => {
                    sc.classes.push(path);
                    sc.classes.len() - 1
                }
            };
            sc.class_of.push(k);
        }
        sc.theta.clear();
        for path in &sc.classes {
            let t = if solid { [0.0; FEATURES] } else { self.read(path).theta.map(|x| x as f64) };
            sc.theta.push(t);
        }
        prepare(obs, cfg, sc);
        evaluate(obs, sc, false, true)
    }

    fn learn(&mut self, obs: &HandObs, cfg: &ModelConfig, now: u32, sc: &mut Scratch, info: &mut UpdateInfo) {
        let format = self.format;
        // Classes.
        sc.classes.clear();
        sc.class_of.clear();
        for d in &obs.decisions {
            let path = d.situation.path(format);
            let k = match sc.classes.iter().position(|c| *c == path) {
                Some(k) => k,
                None => {
                    sc.classes.push(path);
                    sc.classes.len() - 1
                }
            };
            sc.class_of.push(k);
        }
        let k_count = sc.classes.len();
        // Every node on the paths brought up to date; each class's prior from the tree.
        sc.l5_slot.clear();
        sc.m.clear();
        sc.p.clear();
        for k in 0..k_count {
            let path = sc.classes[k];
            for l in 0..DENSE_LEVELS {
                self.refresh_dense(path.dense[l] as usize, now);
            }
            let slot = path.l5.map(|code| {
                let i = self.l5.get_or_insert(code, Node::empty(now));
                self.refresh_l5(i, now);
                i
            });
            sc.l5_slot.push(slot);
            let (mean, cov) = self.class_posterior(&path);
            let Some(prec) = inverse6(&cov) else {
                info.skipped = true;
                return;
            };
            sc.m.extend_from_slice(&mean);
            sc.p.push(prec);
        }
        // The image coefficients where a feature is non-zero.
        sc.images.clear();
        for j in 0..2 {
            if self.image.iota[j] != 0.0 {
                self.refresh_image(j, now, cfg.tau_image);
                sc.images.push(j);
                let node = &self.image.nodes[j];
                sc.m.extend(node.mean.iter().map(|&x| x as f64));
                sc.p.push(unpack(&node.prec));
            }
        }
        sc.incidence.resize_with(k_count, Vec::new);
        for k in 0..k_count {
            let inc = &mut sc.incidence[k];
            inc.clear();
            inc.push((k, 1.0));
            for (v, &j) in sc.images.iter().enumerate() {
                inc.push((k_count + v, self.image.iota[j] as f64));
            }
        }
        let n_vars = k_count + sc.images.len();
        info.classes = k_count;
        info.nodes = n_vars;
        prepare(obs, cfg, sc);
        if sc.live.is_empty() {
            info.skipped = true;
            return;
        }
        // Newton.
        let dim = n_vars * FEATURES;
        sc.z.clear();
        sc.z.extend_from_slice(&sc.m);
        class_thetas(sc);
        let mut f = evaluate(obs, sc, true, false);
        info.log_lik_before = f;
        if !f.is_finite() {
            info.skipped = true;
            return;
        }
        for _step in 0..cfg.newton_steps {
            map_to_nodes(sc, n_vars);
            // The system: (P - H) delta = g - P (z - m).
            sc.a.clear();
            sc.a.resize(dim * dim, 0.0);
            sc.delta.clear();
            sc.delta.resize(dim, 0.0);
            let mut fallback = false;
            for attempt in 0..2 {
                let h = if attempt == 0 { &sc.hz } else { &sc.hz_complete };
                for i in 0..dim {
                    for j in 0..dim {
                        sc.a[i * dim + j] = -h[i * dim + j];
                    }
                }
                for n in 0..n_vars {
                    for i in 0..FEATURES {
                        for j in 0..FEATURES {
                            sc.a[(n * FEATURES + i) * dim + n * FEATURES + j] += sc.p[n][i][j];
                        }
                    }
                }
                if cholesky(&mut sc.a, dim) {
                    fallback = attempt == 1;
                    break;
                }
                if attempt == 1 {
                    // Cannot happen with positive definite priors; leave the nodes as they are.
                    info.skipped = true;
                    return;
                }
            }
            if fallback {
                info.fallbacks += 1;
            }
            for n in 0..n_vars {
                for i in 0..FEATURES {
                    let mut pz = 0.0;
                    for j in 0..FEATURES {
                        pz += sc.p[n][i][j] * (sc.z[n * FEATURES + j] - sc.m[n * FEATURES + j]);
                    }
                    sc.delta[n * FEATURES + i] = sc.gz[n * FEATURES + i] - pz;
                }
            }
            cholesky_solve(&sc.a, dim, &mut sc.delta);
            // Backtracking on f(z) = log L - prior penalty.
            let base = f - penalty(&sc.p, &sc.m, &sc.z);
            let mut step = 1.0;
            let mut accepted = false;
            sc.trial.clear();
            sc.trial.extend_from_slice(&sc.z);
            for _ in 0..8 {
                for i in 0..dim {
                    sc.trial[i] = sc.z[i] + step * sc.delta[i];
                }
                std::mem::swap(&mut sc.z, &mut sc.trial);
                class_thetas(sc);
                let value = evaluate(obs, sc, false, false) - penalty(&sc.p, &sc.m, &sc.z);
                if value.is_finite() && value >= base - 1e-12 {
                    accepted = true;
                    break;
                }
                std::mem::swap(&mut sc.z, &mut sc.trial);
                step *= 0.5;
            }
            if !accepted {
                class_thetas(sc);
                f = evaluate(obs, sc, true, false);
                break;
            }
            // The gradient and Hessian at the new point (also what the last step keeps).
            f = evaluate(obs, sc, true, false);
        }
        info.log_lik_after = f;
        // Gradient and Hessian at the final point (evaluate left them there).
        map_to_nodes(sc, n_vars);
        let block = |sc: &Scratch, n: usize| -> Mat6 {
            let mut m = [[0.0; FEATURES]; FEATURES];
            for i in 0..FEATURES {
                for j in 0..FEATURES {
                    m[i][j] = -sc.hz[(n * FEATURES + i) * dim + n * FEATURES + j];
                }
            }
            psd_clamp(&m)
        };
        // Each class's evidence into the tree: at its deepest node, then up the path.
        for k in 0..k_count {
            let hk = block(sc, k);
            let mut dh = [0.0; FEATURES];
            for i in 0..FEATURES {
                dh[i] = sc.gz[k * FEATURES + i];
                for j in 0..FEATURES {
                    dh[i] += hk[i][j] * sc.z[k * FEATURES + j];
                }
            }
            let path = sc.classes[k];
            let mut dj = hk;
            if let Some(i) = sc.l5_slot[k] {
                let node = &mut self.l5.nodes[i];
                node.decisions += 1;
                (dj, dh) = node.absorb(self.tau2[5] as f64, &dj, &dh);
            }
            for l in (0..DENSE_LEVELS).rev() {
                let node = &mut self.dense[path.dense[l] as usize];
                node.decisions += 1;
                (dj, dh) = node.absorb(self.tau2[l] as f64, &dj, &dh);
            }
        }
        // The image coefficients: the mode, and their precision plus this hand's information.
        for (v, &j) in sc.images.iter().enumerate() {
            let n = k_count + v;
            let hb = block(sc, n);
            let mut prec = sc.p[n];
            for i in 0..FEATURES {
                for jj in 0..FEATURES {
                    prec[i][jj] += hb[i][jj];
                }
            }
            let node = &mut self.image.nodes[j];
            for f in 0..FEATURES {
                node.mean[f] = sc.z[n * FEATURES + f] as f32;
            }
            node.prec = pack(&prec);
            node.n_eff += obs.decisions.len() as f32;
        }
        // Counts on every node of each path: decisions (the absorbs above counted one a
        // class), the effective count, and showdowns (once a node a hand).
        let shown = obs.shown.is_some() as u32;
        for k in 0..k_count {
            let path = sc.classes[k];
            let count = sc.class_of.iter().filter(|&&c| c == k).count() as u32;
            for l in 0..DENSE_LEVELS {
                let d = path.dense[l] as usize;
                let seen = sc.classes[..k].iter().any(|c| c.dense[l] == path.dense[l]);
                let node = &mut self.dense[d];
                node.decisions += count - 1;
                node.n_eff += count as f32;
                if !seen {
                    node.showdowns += shown;
                }
            }
            if let Some(i) = sc.l5_slot[k] {
                let node = &mut self.l5.nodes[i];
                node.decisions += count - 1;
                node.n_eff += count as f32;
                node.showdowns += shown;
            }
        }
        self.tally(obs, sc);
    }

    /// The notes' counts for this hand, on the dense nodes of each decision's path.
    fn tally(&mut self, obs: &HandObs, sc: &mut Scratch) {
        let shown = obs.shown.map(|c| obs.combos[c as usize]);
        for (t, d) in obs.decisions.iter().enumerate() {
            let acts = obs.actions_of(d);
            let na = acts.len();
            let taken = acts[d.taken as usize];
            let fold_on = acts.contains(&ActionKind::Fold);
            let raise_on = acts.iter().any(|a| a.is_raise());
            let theta = sc.theta[sc.class_of[t]];
            let off = sc.off[t];
            let soff = sc.sig_off[t];
            let mut add = Tally::default();
            let mut pi = [0.0f64; 64];
            // Expected folds and raises, solid and model, over the posterior on the hand.
            let (mut fs, mut fm, mut rs, mut rm) = (0.0, 0.0, 0.0, 0.0);
            for b in 0..d.buckets as usize {
                let r = sc.resp[off + b];
                if r <= 0.0 {
                    continue;
                }
                let sig = &sc.sig[soff + b * na..soff + (b + 1) * na];
                tilt(sig, acts, sc.s[off + b], &theta, &mut pi[..na]);
                for (a, &kind) in acts.iter().enumerate() {
                    if kind == ActionKind::Fold {
                        fs += r * sig[a];
                        fm += r * pi[a];
                    } else if kind.is_raise() {
                        rs += r * sig[a];
                        rm += r * pi[a];
                    }
                }
            }
            if fold_on {
                add.v[tally::FACED] = 1.0;
                add.v[tally::FOLDS] = (taken == ActionKind::Fold) as u8 as f32;
                add.v[tally::FOLDS_SOLID] = fs as f32;
                add.v[tally::FOLDS_MODEL] = fm as f32;
            }
            if raise_on {
                add.v[tally::RAISE_OFFERED] = 1.0;
                add.v[tally::RAISES] = taken.is_raise() as u8 as f32;
                add.v[tally::RAISES_SOLID] = rs as f32;
                add.v[tally::RAISES_MODEL] = rm as f32;
            }
            if let Some(c) = shown {
                let b = c.bucket[d.situation.street as usize] as usize;
                let s = sc.s[off + b];
                if taken.is_raise() {
                    add.v[tally::SHOWN_RAISES] = 1.0;
                    add.v[tally::SHOWN_RAISES_WEAK] = (s < 1.0 / 3.0) as u8 as f32;
                    // The weak share of solid play's bets here, over solid play's range.
                    let (mut weak, mut all) = (0.0, 0.0);
                    for bb in 0..d.buckets as usize {
                        let w = sc.solid_w[off + bb];
                        if w <= 0.0 {
                            continue;
                        }
                        let sig = &sc.sig[soff + bb * na..soff + (bb + 1) * na];
                        let raise: f64 = acts.iter().zip(sig).filter(|(k, _)| k.is_raise()).map(|(_, p)| p).sum();
                        all += w * raise;
                        if sc.s[off + bb] < 1.0 / 3.0 {
                            weak += w * raise;
                        }
                    }
                    add.v[tally::SHOWN_RAISES_WEAK_SOLID] = if all > 0.0 { (weak / all) as f32 } else { 0.0 };
                    if taken.size_position() > 0.0 {
                        add.v[tally::SHOWN_BIG] = 1.0;
                        add.v[tally::SHOWN_BIG_STRONG] = (s >= 2.0 / 3.0) as u8 as f32;
                    }
                }
                if raise_on && s >= 5.0 / 6.0 {
                    let sig = &sc.sig[soff + b * na..soff + (b + 1) * na];
                    add.v[tally::SHOWN_STRONG] = 1.0;
                    add.v[tally::SHOWN_STRONG_RAISED] = taken.is_raise() as u8 as f32;
                    add.v[tally::SHOWN_STRONG_RAISED_SOLID] =
                        acts.iter().zip(sig).filter(|(k, _)| k.is_raise()).map(|(_, p)| *p).sum::<f64>() as f32;
                }
            }
            let path = sc.classes[sc.class_of[t]];
            for l in 0..DENSE_LEVELS {
                let tl = &mut self.tallies[path.dense[l] as usize];
                for i in 0..16 {
                    tl.v[i] += add.v[i];
                }
            }
        }
    }
}

/// ½ Σ (z - m)ᵀ P (z - m).
fn penalty(p: &[Mat6], m: &[f64], z: &[f64]) -> f64 {
    let mut total = 0.0;
    for (n, p) in p.iter().enumerate() {
        let mut d = [0.0; FEATURES];
        for f in 0..FEATURES {
            d[f] = z[n * FEATURES + f] - m[n * FEATURES + f];
        }
        for i in 0..FEATURES {
            for j in 0..FEATURES {
                total += d[i] * p[i][j] * d[j];
            }
        }
    }
    0.5 * total
}

/// θ for each class from z.
fn class_thetas(sc: &mut Scratch) {
    sc.theta.clear();
    for inc in sc.incidence.iter().take(sc.classes.len()) {
        let mut t = [0.0; FEATURES];
        for &(m, w) in inc {
            for f in 0..FEATURES {
                t[f] += w * sc.z[m * FEATURES + f];
            }
        }
        sc.theta.push(t);
    }
}

/// Per decision: the floored σ*, the solid range's weights by bucket and each bucket's
/// strength; the hands still possible.
fn prepare(obs: &HandObs, cfg: &ModelConfig, sc: &mut Scratch) {
    let nd = obs.decisions.len();
    sc.off.clear();
    sc.sig_off.clear();
    let mut total = 0;
    let mut stotal = 0;
    for d in &obs.decisions {
        sc.off.push(total);
        sc.sig_off.push(stotal);
        total += d.buckets as usize;
        stotal += d.buckets as usize * d.actions as usize;
    }
    sc.sig.clear();
    sc.sig.resize(stotal, 0.0);
    for (t, d) in obs.decisions.iter().enumerate() {
        let na = d.actions as usize;
        let src = obs.sigma_of(d);
        for b in 0..d.buckets as usize {
            let o = sc.sig_off[t] + b * na;
            floored_row(&src[b * na..(b + 1) * na], cfg.floor, &mut sc.sig[o..o + na]);
        }
    }
    // The hands still possible, and the solid range along the line.
    sc.live.clear();
    sc.rw.clear();
    for (i, c) in obs.combos.iter().enumerate() {
        if c.weight > 0.0 {
            sc.live.push(i as u32);
            sc.rw.push(c.weight as f64);
        }
    }
    sc.solid_w.clear();
    sc.solid_w.resize(total, 0.0);
    sc.s.clear();
    sc.s.resize(total, 0.0);
    for t in 0..nd {
        let d = &obs.decisions[t];
        let street = d.situation.street as usize;
        let na = d.actions as usize;
        let off = sc.off[t];
        for (j, &c) in sc.live.iter().enumerate() {
            let b = obs.combos[c as usize].bucket[street] as usize;
            sc.solid_w[off + b] += sc.rw[j];
        }
        let (w, s) = (&sc.solid_w[off..off + d.buckets as usize], &mut sc.s[off..off + d.buckets as usize]);
        strength_from_weights(w, s);
        let taken = d.taken as usize;
        for (j, &c) in sc.live.iter().enumerate() {
            let b = obs.combos[c as usize].bucket[street] as usize;
            sc.rw[j] *= sc.sig[sc.sig_off[t] + b * na + taken];
        }
    }
    sc.terms.clear();
    sc.terms.resize(total, BucketTerms::default());
    sc.resp.clear();
    sc.resp.resize(total, 0.0);
}

/// The hand's log-likelihood at the current class θs; with `hessian`, also its gradient
/// and Hessian in class space (`gc`, `hc`, and `hc_complete` without the hidden-hand term).
/// `marginal` ignores the hand shown (the predictive, as in play).
fn evaluate(obs: &HandObs, sc: &mut Scratch, hessian: bool, marginal: bool) -> f64 {
    let nd = obs.decisions.len();
    let kc = sc.classes.len();
    let dim = kc * FEATURES;
    // Per decision and bucket in use: the terms.
    for t in 0..nd {
        let d = &obs.decisions[t];
        let na = d.actions as usize;
        let acts = obs.actions_of(d);
        let theta = sc.theta[sc.class_of[t]];
        let off = sc.off[t];
        let soff = sc.sig_off[t];
        sc.pi.resize(na.max(sc.pi.len()), 0.0);
        for b in 0..d.buckets as usize {
            if sc.solid_w[off + b] <= 0.0 {
                continue;
            }
            let sig = &sc.sig[soff + b * na..soff + (b + 1) * na];
            let s = sc.s[off + b];
            tilt(sig, acts, s, &theta, &mut sc.pi[..na]);
            sc.terms[off + b] = bucket_terms(&sc.pi[..na], acts, s, d.taken as usize, hessian);
        }
    }
    sc.resp.iter_mut().for_each(|x| *x = 0.0);
    let shown = if marginal { None } else { obs.shown };
    let log_lik;
    if let Some(c) = shown {
        let combo = &obs.combos[c as usize];
        let mut ll = 0.0;
        for t in 0..nd {
            let b = combo.bucket[obs.decisions[t].situation.street as usize] as usize;
            ll += sc.terms[sc.off[t] + b].logp;
            sc.resp[sc.off[t] + b] = 1.0;
        }
        log_lik = ll;
    } else {
        sc.ell.clear();
        let mut max = f64::NEG_INFINITY;
        for &c in &sc.live {
            let combo = &obs.combos[c as usize];
            let mut l = (combo.weight as f64).ln();
            for t in 0..nd {
                let b = combo.bucket[obs.decisions[t].situation.street as usize] as usize;
                l += sc.terms[sc.off[t] + b].logp;
            }
            sc.ell.push(l);
            max = max.max(l);
        }
        let mut sum = 0.0;
        sc.r.clear();
        for &l in &sc.ell {
            let e = (l - max).exp();
            sc.r.push(e);
            sum += e;
        }
        let total_w: f64 = sc.live.iter().map(|&c| obs.combos[c as usize].weight as f64).sum();
        log_lik = max + sum.ln() - total_w.ln();
        for x in sc.r.iter_mut() {
            *x /= sum;
        }
        for (j, &c) in sc.live.iter().enumerate() {
            let combo = &obs.combos[c as usize];
            for t in 0..nd {
                let b = combo.bucket[obs.decisions[t].situation.street as usize] as usize;
                sc.resp[sc.off[t] + b] += sc.r[j];
            }
        }
    }
    if !hessian {
        return log_lik;
    }
    // Gradient and Hessian in class space.
    sc.gc.clear();
    sc.gc.resize(dim, 0.0);
    sc.hc.clear();
    sc.hc.resize(dim * dim, 0.0);
    for t in 0..nd {
        let d = &obs.decisions[t];
        let k = sc.class_of[t];
        let off = sc.off[t];
        for b in 0..d.buckets as usize {
            let r = sc.resp[off + b];
            if r <= 0.0 {
                continue;
            }
            let term = &sc.terms[off + b];
            for f in 0..FEATURES {
                sc.gc[k * FEATURES + f] += r * term.grad[f];
            }
            for i in 0..FEATURES {
                for j in 0..FEATURES {
                    sc.hc[(k * FEATURES + i) * dim + k * FEATURES + j] -= r * term.cov[sym_index(i, j)];
                }
            }
        }
    }
    sc.hc_complete.clear();
    sc.hc_complete.extend_from_slice(&sc.hc);
    if shown.is_none() {
        // + E_r[G Gᵀ] - Ḡ Ḡᵀ, G the gradient of one hand's log-probability.
        sc.g_h.clear();
        sc.g_h.resize(dim, 0.0);
        let rmax = sc.r.iter().cloned().fold(0.0, f64::max);
        for (j, &c) in sc.live.iter().enumerate() {
            let r = sc.r[j];
            if r < 1e-10 * rmax {
                continue;
            }
            let combo = &obs.combos[c as usize];
            sc.g_h.iter_mut().for_each(|x| *x = 0.0);
            for t in 0..nd {
                let b = combo.bucket[obs.decisions[t].situation.street as usize] as usize;
                let k = sc.class_of[t];
                let g = &sc.terms[sc.off[t] + b].grad;
                for f in 0..FEATURES {
                    sc.g_h[k * FEATURES + f] += g[f];
                }
            }
            for i in 0..dim {
                let gi = r * sc.g_h[i];
                if gi == 0.0 {
                    continue;
                }
                for jj in i..dim {
                    sc.hc[i * dim + jj] += gi * sc.g_h[jj];
                }
            }
        }
        for i in 0..dim {
            for jj in i..dim {
                sc.hc[i * dim + jj] -= sc.gc[i] * sc.gc[jj];
                sc.hc[jj * dim + i] = sc.hc[i * dim + jj];
            }
        }
    }
    log_lik
}

/// The gradient and Hessians in node space: `gz = Aᵀ gc`, `hz = Aᵀ hc A`.
fn map_to_nodes(sc: &mut Scratch, n_nodes: usize) {
    let dim = n_nodes * FEATURES;
    let cdim = sc.classes.len() * FEATURES;
    sc.gz.clear();
    sc.gz.resize(dim, 0.0);
    sc.hz.clear();
    sc.hz.resize(dim * dim, 0.0);
    sc.hz_complete.clear();
    sc.hz_complete.resize(dim * dim, 0.0);
    let kc = sc.classes.len();
    for k in 0..kc {
        for &(m, w) in &sc.incidence[k] {
            for f in 0..FEATURES {
                sc.gz[m * FEATURES + f] += w * sc.gc[k * FEATURES + f];
            }
        }
    }
    for k in 0..kc {
        for k2 in 0..kc {
            for &(m, w) in &sc.incidence[k] {
                for &(m2, w2) in &sc.incidence[k2] {
                    let ww = w * w2;
                    for i in 0..FEATURES {
                        let row = (k * FEATURES + i) * cdim + k2 * FEATURES;
                        let out = (m * FEATURES + i) * dim + m2 * FEATURES;
                        for j in 0..FEATURES {
                            sc.hz[out + j] += ww * sc.hc[row + j];
                        }
                        if k == k2 {
                            for j in 0..FEATURES {
                                sc.hz_complete[out + j] += ww * sc.hc_complete[row + j];
                            }
                        }
                    }
                }
            }
        }
    }
}

/// [`SYM`] is re-exported for callers that build information blocks.
pub const PACKED: usize = SYM;

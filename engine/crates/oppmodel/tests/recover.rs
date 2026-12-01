//! The model on synthetic hands whose player is known: a player who plays the tilt with a
//! known θ is recovered; a player who plays σ* itself is found to deviate by nothing; the
//! model predicts a deviating player better than σ* does. Also the store: snapshots don't
//! move under updates, and the file round-trips.

use oppmodel::class::Situation;
use oppmodel::tilt::{features, floored_row, strength_from_weights, tilt};
use oppmodel::{ActionKind, Combo, Facing, Format, HandObs, ModelConfig, Scratch, Store};

const BUCKETS: usize = 20;
const HANDS: usize = 400;

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> f64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 >> 11) as f64 / (1u64 << 53) as f64
    }
    fn pick(&mut self, p: &[f64]) -> usize {
        let mut u = self.next() * p.iter().sum::<f64>();
        for (i, &x) in p.iter().enumerate() {
            if u < x {
                return i;
            }
            u -= x;
        }
        p.len() - 1
    }
}

const FACING: [ActionKind; 4] = [
    ActionKind::Fold,
    ActionKind::Passive,
    ActionKind::Raise { index: 0, count: 2 },
    ActionKind::Raise { index: 1, count: 2 },
];
const OPEN: [ActionKind; 3] = [
    ActionKind::Passive,
    ActionKind::Raise { index: 0, count: 2 },
    ActionKind::Raise { index: 1, count: 2 },
];

fn situation(street: u8, facing: Facing) -> Situation {
    Situation {
        street,
        facing,
        pot_type: 1,
        multiway: false,
        position: 1,
        depth: 1,
        texture: 2,
        size: if facing == Facing::Bet { 1 } else { 0 },
    }
}

/// σ* for a spot: stronger buckets bet and call more, weaker fold more.
fn solid(actions: &[ActionKind], salt: u64) -> Vec<f32> {
    let mut rng = Rng(0x9E37_79B9 ^ salt);
    let mut out = Vec::new();
    for b in 0..BUCKETS {
        let s = (b as f64 + 0.5) / BUCKETS as f64;
        for a in actions {
            let base = match a {
                ActionKind::Fold => 1.2 - s,
                ActionKind::Passive => 0.6,
                ActionKind::Raise { index, .. } => 0.1 + s * s * (0.6 + 0.2 * *index as f64),
            };
            out.push((base * (0.7 + 0.6 * rng.next())) as f32);
        }
    }
    out
}

/// A player playing the tilt with `theta` (per spot) at two spots: the flop facing a bet,
/// then (if they didn't fold) the turn checked to. Returns the hands as observations.
fn play(theta: [[f64; 6]; 2], seed: u64, n: usize, show_share: f64) -> Vec<HandObs> {
    let mut rng = Rng(seed);
    let combos: Vec<Combo> = (0..HANDS)
        .map(|i| Combo {
            cards: [(i % 52) as u8, ((i / 52) % 52) as u8],
            weight: 1.0,
            bucket: [0, (i * 7 % BUCKETS) as u16, (i * 13 % BUCKETS) as u16, 0],
        })
        .collect();
    let spots: [(&[ActionKind], Situation, Vec<f32>); 2] = [
        (&FACING, situation(1, Facing::Bet), solid(&FACING, 1)),
        (&OPEN, situation(2, Facing::CheckedTo), solid(&OPEN, 2)),
    ];
    let floor = ModelConfig::default().floor;
    let mut out = Vec::new();
    for _ in 0..n {
        let h = (rng.next() * HANDS as f64) as usize;
        let mut obs = HandObs::default();
        obs.combos = combos.clone();
        // The solid range along the line, for s(b).
        let mut rw = vec![1.0f64; HANDS];
        for (k, (actions, sit, sigma)) in spots.iter().enumerate() {
            let street = sit.street as usize;
            let na = actions.len();
            let mut w = vec![0.0; BUCKETS];
            for (j, c) in combos.iter().enumerate() {
                w[c.bucket[street] as usize] += rw[j];
            }
            let mut s = vec![0.0; BUCKETS];
            strength_from_weights(&w, &mut s);
            let b = combos[h].bucket[street] as usize;
            let mut sig = vec![0.0; na];
            floored_row(&sigma[b * na..(b + 1) * na], floor, &mut sig);
            let mut pi = vec![0.0; na];
            tilt(&sig, actions, s[b], &theta[k], &mut pi);
            let a = rng.pick(&pi);
            obs.push_decision(*sit, actions, a, sigma);
            for (j, c) in combos.iter().enumerate() {
                let bb = c.bucket[street] as usize;
                let mut sg = vec![0.0; na];
                floored_row(&sigma[bb * na..(bb + 1) * na], floor, &mut sg);
                rw[j] *= sg[a];
            }
            if actions[a] == ActionKind::Fold {
                break;
            }
        }
        if rng.next() < show_share {
            obs.shown = Some(h as u32);
        }
        out.push(obs);
    }
    out
}

fn learn(hands: &[HandObs]) -> Store {
    let mut store = Store::new(Format::HeadsUp, ModelConfig::default());
    let p = store.add_player();
    let mut sc = Scratch::new();
    for h in hands {
        let info = store.update(p, h, &mut sc);
        assert!(!info.skipped, "{info:?}");
    }
    store
}

#[test]
fn a_known_tilt_is_recovered() {
    let truth = [[0.9, -1.2, 0.6, 0.0, 0.5, 0.0], [-0.8, 0.0, 0.0, 0.0, -0.4, 0.0]];
    let hands = play(truth, 7, 3_000, 0.3);
    let store = learn(&hands);
    let m = store.snapshot(0);
    for (k, sit) in [situation(1, Facing::Bet), situation(2, Facing::CheckedTo)].iter().enumerate() {
        let read = m.read(&sit.path(Format::HeadsUp));
        for f in [0usize, 1, 4] {
            if k == 1 && f == 1 {
                continue; // no fold on offer
            }
            let err = read.theta[f] as f64 - truth[k][f];
            assert!(err.abs() < 0.35, "spot {k} feature {f}: read {:?}, truth {:?}", read.theta, truth[k]);
        }
        assert!(read.w > 0.5, "confidence after 3,000 hands: {}", read.w);
    }
}

/// A player who plays σ* itself: the numbers the hands identify well (aggression, folding,
/// size) stay near 0; the others (bluffing, trapping, size tell, which only the strength
/// profile of the actions separates) stay within three posterior standard deviations of 0;
/// and the notes claim at most one confident deviation.
#[test]
fn a_solid_player_deviates_by_nothing() {
    let hands = play([[0.0; 6]; 2], 11, 3_000, 0.3);
    let store = learn(&hands);
    let m = store.snapshot(0);
    for sit in [situation(1, Facing::Bet), situation(2, Facing::CheckedTo)] {
        let path = sit.path(Format::HeadsUp);
        let read = m.read(&path);
        let (_, cov) = m.class_posterior(&path);
        for f in 0..6 {
            if f == 1 && sit.facing != Facing::Bet {
                continue; // no fold on offer
            }
            let sd = cov[f][f].sqrt();
            assert!((read.theta[f] as f64).abs() < 3.0 * sd, "feature {f}: θ̂ {:?}, sd {sd:.3}", read.theta);
            if [0, 1, 4].contains(&f) {
                assert!(read.theta[f].abs() < 0.25, "feature {f}: θ̂ {:?}", read.theta);
            }
        }
    }
    let notes = oppmodel::notes(&m, store.config(), &oppmodel::NoteConfig::default());
    let confident = notes.iter().filter(|n| n.confidence == oppmodel::Confidence::Confident).count();
    assert!(confident <= 1, "confident notes about a solid player: {notes:#?}");
}

#[test]
fn the_model_predicts_a_deviating_player_better_than_solid_play() {
    let truth = [[1.0, -1.5, 0.0, 0.0, 0.0, 0.0], [-1.0, 0.0, 0.0, 0.0, 0.0, 0.0]];
    let hands = play(truth, 23, 600, 0.3);
    let mut store = Store::new(Format::HeadsUp, ModelConfig::default());
    let p = store.add_player();
    let mut sc = Scratch::new();
    let (mut model, mut base) = (0.0, 0.0);
    for (i, h) in hands.iter().enumerate() {
        if i >= 500 {
            let m = store.snapshot(p);
            model += m.predictive_log_lik(h, store.config(), false, &mut sc);
            base += m.predictive_log_lik(h, store.config(), true, &mut sc);
        }
        store.update(p, h, &mut sc);
    }
    assert!(model > base + 10.0, "model {model:.1}, solid {base:.1} over 100 hands");
}

#[test]
fn snapshots_hold_still_and_the_file_round_trips() {
    let truth = [[0.5, -0.5, 0.0, 0.0, 0.0, 0.0], [0.0; 6]];
    let hands = play(truth, 5, 200, 0.5);
    let mut store = Store::new(Format::HeadsUp, ModelConfig::default());
    let a = store.add_player();
    let b = store.add_player();
    let mut sc = Scratch::new();
    for h in &hands[..100] {
        store.update(a, h, &mut sc);
        store.update(b, h, &mut sc);
    }
    let held = store.snapshot(a);
    let copy = (*held).clone();
    for h in &hands[100..] {
        store.update(a, h, &mut sc);
    }
    assert_eq!(*held, copy, "a snapshot never changes");
    assert_ne!(*store.snapshot(a), copy, "updates land in the store");
    let mut bytes = Vec::new();
    store.save(&mut bytes).unwrap();
    let loaded = Store::load(&mut bytes.as_slice()).unwrap();
    assert_eq!(loaded.players(), 2);
    assert_eq!(*loaded.snapshot(a), *store.snapshot(a));
    assert_eq!(*loaded.snapshot(b), *store.snapshot(b));
    assert_eq!(loaded.population(), store.population());
    // A damaged file is refused.
    let mut bad = bytes.clone();
    bad[100] ^= 1;
    assert!(Store::load(&mut bad.as_slice()).is_err());
    // The features of the tilt are what the model reads.
    assert_eq!(features(ActionKind::Fold, 0.3)[1], 1.0);
}

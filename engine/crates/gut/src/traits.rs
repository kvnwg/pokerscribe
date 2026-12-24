//! What makes one gut player differ from another.
//!
//! Every trait is about how somebody thinks or feels, none is a rule for a kind of hand. A number
//! from 0 to 1, how weak the player is, pushes each trait from its mild end to its bad end; luck
//! of the trait's own does the rest, so two players who are equally weak are weak in their own ways.

use nlhe::{Card, Rng};

/// A number in [0, 1).
pub(crate) fn unit(rng: &mut Rng) -> f64 {
    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// One player.
#[derive(Clone, Debug, PartialEq)]
pub struct Traits {
    /// How weak, from 0 (mildly) to 1 (very).
    pub weakness: f64,

    // ----- what they picture -----
    /// How many hands of the other player they picture.
    pub pictures: usize,
    /// The chance of imagining a lost run-out once more.
    pub wish: f64,
    /// The chance that a bet makes a pictured hand better; below 0, that it makes it worse
    /// ("he's bluffing").
    pub hears: f64,
    /// How much of a hope they had stays when the board or the betting has ended it.
    pub clings: f64,
    /// How much every player beyond the first dims the hope (1: as it should, roughly).
    pub crowd: f64,

    // ----- how money feels -----
    /// How much more a loss weighs than a win.
    pub hurt: f64,
    /// How feelings grow with the sum: 1 in step, less than 1 ever slower.
    pub bend: f64,
    /// How much of the evening's result is in every decision.
    pub carry: f64,
    /// Sums around this many big blinds feel like small change.
    pub change: f64,
    /// What they imagine winning later in the hand, in pots, and what they imagine losing.
    pub dream: f64,
    pub dread: f64,

    // ----- the evening -----
    /// The fun of being in a hand, and how much of it is left after the flop.
    pub itch: f64,
    pub curious: f64,
    /// How much more fun when nothing was played for a while, and after a big loss.
    pub bored: f64,
    pub sting: f64,

    // ----- betting -----
    /// How often they think a bet of the pot scares one player off.
    pub scares: f64,
    /// Their dislike of raising before the flop and of betting after it.
    pub shy: [f64; 2],
    /// The pull to go on betting after having bet.
    pub fires_on: f64,
    /// The first raise in big blinds.
    pub open: f64,
    /// The usual bet: a share of the pot, or (some players) a number of big blinds.
    pub bet: f64,
    pub in_blinds: bool,
    /// The usual raise, times the bet.
    pub again: f64,

    /// How far the choice strays from what feels best.
    pub wobble: f64,
    /// How much they like each starting hand: the share of all hands they like less.
    pub likes: Likes,
}

/// The share of hands liked less, for each of the 169 starting hands ([`start`]).
#[derive(Clone, PartialEq)]
pub struct Likes(pub(crate) std::sync::Arc<[f32; 169]>);

impl std::fmt::Debug for Likes {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "Likes(aces {:.2}, 7-2 {:.2})", self.0[12 * 13 + 12], self.0[5 * 13])
    }
}

/// The number of a starting hand: pairs and suited hands `low * 13 + high`, others `high * 13 + low`.
pub fn start(hole: [Card; 2]) -> usize {
    let (a, b) = ((hole[0] / 4) as usize, (hole[1] / 4) as usize);
    let (high, low) = (a.max(b), a.min(b));
    if hole[0] % 4 == hole[1] % 4 {
        low * 13 + high
    } else {
        high * 13 + low
    }
}

/// What somebody sees in two cards, in points.
#[derive(Clone, Copy)]
pub struct Tastes {
    pub ace: f64,
    pub faces: f64,
    pub suited: f64,
    pub neighbours: f64,
    pub pairs: f64,
    /// How strong the pet hands and the hated ones are.
    pub pets: f64,
}

impl Tastes {
    /// What most people agree on.
    pub const COMMON: Tastes = Tastes { ace: 3.0, faces: 2.5, suited: 3.0, neighbours: 2.0, pairs: 12.0, pets: 0.0 };
}

impl Likes {
    pub fn new(tastes: &Tastes, rng: &mut Rng) -> Likes {
        let mut points = [(0.0f64, 0usize, 0.0f64); 169];
        for (i, slot) in points.iter_mut().enumerate() {
            let (a, b) = (i / 13, i % 13);
            let (high, low) = (a.max(b) as f64, a.min(b) as f64);
            let (pair, suited) = (a == b, a < b);
            let near = (4.0 - (high - low)).max(0.0) / 3.0;
            let mut x = high + 0.6 * low;
            if pair {
                x += tastes.pairs + 0.4 * low;
            } else {
                x += if high == 12.0 { tastes.ace } else { 0.0 };
                x += if low >= 8.0 { tastes.faces } else { 0.0 };
                x += tastes.neighbours * near + if suited { tastes.suited } else { 0.0 };
            }
            // Two draws, so that most hands are nobody's pet and a few stand out.
            x += tastes.pets * 4.0 * (unit(rng) - 0.5) * unit(rng);
            *slot = (x, i, if pair { 6.0 } else if suited { 4.0 } else { 12.0 });
        }
        points.sort_by(|x, y| x.0.total_cmp(&y.0));
        let mut likes = [0.0; 169];
        let mut below = 0.0;
        for (_, i, count) in points {
            likes[i] = ((below + 0.5 * count) / 1326.0) as f32;
            below += count;
        }
        Likes(std::sync::Arc::new(likes))
    }

    /// The common taste.
    pub fn common() -> &'static Likes {
        static ONE: std::sync::OnceLock<Likes> = std::sync::OnceLock::new();
        ONE.get_or_init(|| Likes::new(&Tastes::COMMON, &mut Rng::new(0)))
    }

    #[inline]
    pub fn of(&self, hole: [Card; 2]) -> f64 {
        self.0[start(hole)] as f64
    }
}

impl Traits {
    /// A player somewhere between mildly and very weak.
    pub fn drawn(rng: &mut Rng) -> Traits {
        let weakness = unit(rng);
        Traits::of(weakness, rng)
    }

    /// A player of the given weakness, 0 to 1.
    pub fn of(weakness: f64, rng: &mut Rng) -> Traits {
        // From `mild` to `bad`: half the way is the player's weakness, half the trait's own luck.
        let mut t = |mild: f64, bad: f64| mild + (bad - mild) * (0.5 * weakness + 0.5 * unit(rng));
        let itch = t(-0.04, 0.14);
        let wish = t(0.05, 0.45);
        let hears = t(1.4, 0.2);
        let clings = t(0.0, 0.4);
        let crowd = t(0.8, 0.2);
        let hurt = t(1.2, 2.2);
        let bend = t(1.0, 0.80);
        let carry = t(0.0, 0.6);
        let change = t(0.0, 1.5);
        let dream = t(0.5, 1.2);
        let dread = t(0.5, 0.15);
        let curious = t(0.0, 0.4);
        let bored = t(0.0, 0.08);
        let sting = t(0.0, 0.08);
        let scares = t(0.45, 0.65);
        let wobble = t(0.03, 0.08);
        let pictures = t(8.0, 2.5).round() as usize;
        // Some of the weak ones take every bet for a bluff.
        let hears = if unit(rng) < 0.2 * weakness { -0.4 * unit(rng) } else { hears };
        // These have no bad end: weak people differ both ways.
        let mut u = |a: f64, b: f64| a + (b - a) * unit(rng);
        let shy = [u(-0.12, 0.20), u(-0.14, 0.13)];
        let fires_on = u(0.0, 0.15);
        let in_blinds = u(0.0, 1.0) < 0.25;
        let tastes = Tastes {
            ace: u(1.0, 6.0),
            faces: u(1.0, 5.0),
            suited: u(1.0, 6.0),
            neighbours: u(0.5, 4.0),
            pairs: u(8.0, 17.0),
            pets: 1.0 + 3.0 * weakness,
        };
        let (open, again) = (u(2.0, 5.0), u(2.0, 3.6));
        let bet = if in_blinds { u(3.0, 12.0).round() } else { u(0.5, 1.25) };
        Traits {
            weakness,
            pictures,
            wish,
            hears,
            clings,
            crowd,
            hurt,
            bend,
            carry,
            change,
            dream,
            dread,
            itch,
            curious,
            bored,
            sting,
            scares,
            shy,
            fires_on,
            open,
            bet,
            in_blinds,
            again,
            wobble,
            likes: Likes::new(&tastes, rng),
        }
    }
}

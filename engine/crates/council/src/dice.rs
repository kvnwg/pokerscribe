//! The random numbers of the play-outs: SplitMix64, as in the audit's program, so that the two can
//! be compared move for move.

#[derive(Clone, Copy, Debug)]
pub struct Dice(u64);

impl Dice {
    pub fn new(seed: u64) -> Dice {
        Dice(seed)
    }

    pub fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }

    /// A number in [0, 1).
    pub fn unit(&mut self) -> f64 {
        (self.next() >> 11) as f64 / (1u64 << 53) as f64
    }

    /// A number between `low` and `high`.
    pub fn between(&mut self, low: f64, high: f64) -> f64 {
        low + (high - low) * self.unit()
    }

    /// One of 0 to `n - 1`.
    pub fn below(&mut self, n: usize) -> usize {
        ((self.next() as u128 * n as u128) >> 64) as usize
    }

    /// A card that isn't in `used`, which then holds it.
    pub fn card(&mut self, used: &mut u64) -> u8 {
        loop {
            let c = self.below(52) as u8;
            if *used & (1 << c) == 0 {
                *used |= 1 << c;
                return c;
            }
        }
    }

    /// [`Dice::hand`] so many times. Every fourth try or so is thrown away, and nobody can tell which: so nothing waits for the answer.
    pub fn hands<const COUNT: usize>(&mut self, used: u64) -> [[u8; 2]; COUNT] {
        let mut hands = [[0; 2]; COUNT];
        let mut n = 0;
        while n < COUNT {
            let (a, b) = (self.below(52) as u8, self.below(52) as u8);
            hands[n] = [a, b];
            n += (a != b && used & (1 << a | 1 << b) == 0) as usize;
        }
        hands
    }

    /// Two cards that aren't in `used`.
    pub fn hand(&mut self, used: u64) -> [u8; 2] {
        loop {
            let (a, b) = (self.below(52) as u8, self.below(52) as u8);
            if a != b && used & (1 << a | 1 << b) == 0 {
                return [a, b];
            }
        }
    }
}

/// Two numbers mixed into one seed.
pub fn mix(a: u64, b: u64) -> u64 {
    Dice::new(a ^ b.wrapping_mul(0xD6E8_FEB8_6659_FD93)).next()
}

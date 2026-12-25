//! Sums that come out the same on every machine. The standard library's `exp` and `ln` are the
//! system's own and may differ in the last digit between two of them; these use only additions,
//! products and divisions, which don't.

use nlhe::Rng;

const LN2: f64 = std::f64::consts::LN_2;

/// e to the x, right to about 14 digits.
pub fn exp(x: f64) -> f64 {
    if x < -700.0 {
        return 0.0;
    }
    let x = x.min(700.0);
    let k = (x / LN2).round();
    let r = x - k * LN2;
    // Taylor's series on [-0.35, 0.35].
    let (mut term, mut sum) = (1.0, 1.0);
    for i in 1..14 {
        term *= r / i as f64;
        sum += term;
    }
    sum * f64::from_bits(((1023 + k as i64) as u64) << 52)
}

/// [`exp`] of eight numbers from -60 to 60 at once, as good to 13 digits and the same on every machine.
#[inline(always)]
pub fn exp8(x: &mut [f64; 8]) {
    let k: [f64; 8] = std::array::from_fn(|j| (x[j] / LN2).round());
    let r: [f64; 8] = std::array::from_fn(|j| x[j] - k[j] * LN2);
    const PART: [f64; 14] = {
        let (mut x, mut i) = ([0.0; 14], 1);
        while i < 14 {
            x[i] = 1.0 / i as f64;
            i += 1;
        }
        x
    };
    let (mut term, mut sum) = ([1.0; 8], [1.0; 8]);
    for part in &PART[1..] {
        for j in 0..8 {
            term[j] *= r[j] * part;
            sum[j] += term[j];
        }
    }
    for j in 0..8 {
        x[j] = sum[j] * f64::from_bits(((1023 + k[j] as i32) as u64) << 52);
    }
}

/// The natural logarithm of a positive number, right to about 14 digits.
pub fn ln(x: f64) -> f64 {
    let bits = x.to_bits();
    let mut k = ((bits >> 52) & 0x7ff) as i64 - 1023;
    let mut m = f64::from_bits(bits & 0x000f_ffff_ffff_ffff | 1023 << 52);
    if m > std::f64::consts::SQRT_2 {
        m /= 2.0;
        k += 1;
    }
    let y = (m - 1.0) / (m + 1.0);
    let (y2, mut power, mut sum) = (y * y, y, 0.0);
    for i in 0..16 {
        sum += power / (2 * i + 1) as f64;
        power *= y2;
    }
    2.0 * sum + k as f64 * LN2
}

/// A number in [0, 1).
pub fn unit(rng: &mut Rng) -> f64 {
    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// A draw from the bell curve with mean 0 and spread 1 (Marsaglia's polar method).
pub fn bell(rng: &mut Rng) -> f64 {
    loop {
        let (u, v) = (2.0 * unit(rng) - 1.0, 2.0 * unit(rng) - 1.0);
        let s = u * u + v * v;
        if s > 0.0 && s < 1.0 {
            // The square root is exact to the last digit everywhere, as the standard for numbers asks.
            return u * (-2.0 * ln(s) / s).sqrt();
        }
    }
}

/// An index drawn by its weight.
pub fn pick(weights: &[f64], rng: &mut Rng) -> usize {
    pick_at(weights, unit(rng))
}

/// The same with a number in [0, 1) that is there already.
pub fn pick_at(weights: &[f64], x: f64) -> usize {
    let mut x = x * weights.iter().sum::<f64>();
    let mut last = 0;
    for (i, &w) in weights.iter().enumerate() {
        if w > 0.0 {
            if x < w {
                return i;
            }
            x -= w;
            last = i;
        }
    }
    last
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn they_agree_with_the_library() {
        for i in -400..400 {
            let x = i as f64 / 13.7;
            assert!((exp(x) / x.exp() - 1.0).abs() < 1e-13, "{x}");
            assert!((ln(exp(x)) - x).abs() < 1e-12 * (1.0 + x.abs()), "{x}");
        }
        assert_eq!(exp(0.0), 1.0);
        assert_eq!(ln(1.0), 0.0);
        assert_eq!(exp(-1e9), 0.0);
    }

    #[test]
    fn eight_at_once_agree_with_one_by_one() {
        for i in -3000..3000 {
            let x: [f64; 8] = std::array::from_fn(|j| ((i * 8 + j as i32) as f64 / 401.3).clamp(-60.0, 60.0));
            let mut y = x;
            exp8(&mut y);
            assert!(x.iter().zip(y).all(|(x, y)| (y / exp(*x) - 1.0).abs() < 1e-13), "{x:?}");
        }
    }

    #[test]
    fn the_bell_has_its_spread() {
        let mut rng = Rng::new(5);
        let v: Vec<f64> = (0..200_000).map(|_| bell(&mut rng)).collect();
        let mean = v.iter().sum::<f64>() / v.len() as f64;
        let spread = v.iter().map(|x| x * x).sum::<f64>() / v.len() as f64;
        assert!(mean.abs() < 0.01 && (spread - 1.0).abs() < 0.015, "{mean} {spread}");
    }
}

//! Small dense linear algebra: packed 6 by 6 symmetric matrices, Cholesky, and the
//! symmetric eigen-decomposition used to keep information blocks positive semi-definite.

use crate::class::FEATURES;

/// Numbers in the upper triangle of a 6 by 6 symmetric matrix.
pub const SYM: usize = FEATURES * (FEATURES + 1) / 2;

/// Where `(i, j)` (`i <= j`) sits in a packed upper triangle, rows in order.
#[inline(always)]
pub const fn sym_index(i: usize, j: usize) -> usize {
    let (i, j) = if i <= j { (i, j) } else { (j, i) };
    i * FEATURES - i * i.saturating_sub(1) / 2 + (j - i)
}

pub type Mat6 = [[f64; FEATURES]; FEATURES];

pub fn unpack(p: &[f32; SYM]) -> Mat6 {
    let mut m = [[0.0; FEATURES]; FEATURES];
    for i in 0..FEATURES {
        for j in i..FEATURES {
            let v = p[sym_index(i, j)] as f64;
            m[i][j] = v;
            m[j][i] = v;
        }
    }
    m
}

pub fn pack(m: &Mat6) -> [f32; SYM] {
    let mut p = [0.0f32; SYM];
    for i in 0..FEATURES {
        for j in i..FEATURES {
            p[sym_index(i, j)] = (0.5 * (m[i][j] + m[j][i])) as f32;
        }
    }
    p
}

pub fn identity_scaled(s: f64) -> Mat6 {
    let mut m = [[0.0; FEATURES]; FEATURES];
    for (i, row) in m.iter_mut().enumerate() {
        row[i] = s;
    }
    m
}

/// Cholesky factor `L` (lower, row-major `n x n`) of `a` in place. False when `a` is not
/// positive definite (a pivot at or below `1e-12` times the largest diagonal).
pub fn cholesky(a: &mut [f64], n: usize) -> bool {
    let scale = (0..n).map(|i| a[i * n + i].abs()).fold(0.0, f64::max).max(1e-300);
    for j in 0..n {
        let mut d = a[j * n + j];
        for k in 0..j {
            d -= a[j * n + k] * a[j * n + k];
        }
        if !(d > 1e-12 * scale) {
            return false;
        }
        let d = d.sqrt();
        a[j * n + j] = d;
        for i in j + 1..n {
            let mut s = a[i * n + j];
            for k in 0..j {
                s -= a[i * n + k] * a[j * n + k];
            }
            a[i * n + j] = s / d;
        }
        for k in j + 1..n {
            a[j * n + k] = 0.0;
        }
    }
    true
}

/// Solves `L L^T x = b` in place, `l` from [`cholesky`].
pub fn cholesky_solve(l: &[f64], n: usize, b: &mut [f64]) {
    for i in 0..n {
        let mut s = b[i];
        for k in 0..i {
            s -= l[i * n + k] * b[k];
        }
        b[i] = s / l[i * n + i];
    }
    for i in (0..n).rev() {
        let mut s = b[i];
        for k in i + 1..n {
            s -= l[k * n + i] * b[k];
        }
        b[i] = s / l[i * n + i];
    }
}

/// The inverse of a symmetric positive definite 6 by 6 matrix, or `None`.
pub fn inverse6(m: &Mat6) -> Option<Mat6> {
    let mut a = [0.0; FEATURES * FEATURES];
    for i in 0..FEATURES {
        for j in 0..FEATURES {
            a[i * FEATURES + j] = m[i][j];
        }
    }
    if !cholesky(&mut a, FEATURES) {
        return None;
    }
    let mut out = [[0.0; FEATURES]; FEATURES];
    for c in 0..FEATURES {
        let mut e = [0.0; FEATURES];
        e[c] = 1.0;
        cholesky_solve(&a, FEATURES, &mut e);
        for r in 0..FEATURES {
            out[r][c] = e[r];
        }
    }
    Some(out)
}

/// `m` with its negative eigenvalues set to 0 (cyclic Jacobi). Already positive
/// semi-definite matrices are returned as they are (checked by a Cholesky with a small
/// shift first, so the common case costs one factorisation).
pub fn psd_clamp(m: &Mat6) -> Mat6 {
    let mut a = [0.0; FEATURES * FEATURES];
    let mut trace = 0.0;
    for i in 0..FEATURES {
        trace += m[i][i].abs();
        for j in 0..FEATURES {
            a[i * FEATURES + j] = m[i][j];
        }
    }
    let shift = 1e-9 * trace.max(1e-12);
    for i in 0..FEATURES {
        a[i * FEATURES + i] += shift;
    }
    if cholesky(&mut a, FEATURES) {
        return *m;
    }
    let (values, vectors) = jacobi_eigen(m);
    let mut out = [[0.0; FEATURES]; FEATURES];
    for k in 0..FEATURES {
        let v = values[k].max(0.0);
        if v == 0.0 {
            continue;
        }
        for i in 0..FEATURES {
            for j in 0..FEATURES {
                out[i][j] += v * vectors[i][k] * vectors[j][k];
            }
        }
    }
    out
}

/// `a x + b` for a packed symmetric `a`, in f32: what a decision computes at each level of
/// a class path (36 multiply-adds).
#[inline(always)]
pub fn sym_affine(a: &[f32; SYM], x: &[f32; FEATURES], b: &[f32; FEATURES]) -> [f32; FEATURES] {
    let [x0, x1, x2, x3, x4, x5] = *x;
    [
        b[0] + a[0] * x0 + a[1] * x1 + a[2] * x2 + a[3] * x3 + a[4] * x4 + a[5] * x5,
        b[1] + a[1] * x0 + a[6] * x1 + a[7] * x2 + a[8] * x3 + a[9] * x4 + a[10] * x5,
        b[2] + a[2] * x0 + a[7] * x1 + a[11] * x2 + a[12] * x3 + a[13] * x4 + a[14] * x5,
        b[3] + a[3] * x0 + a[8] * x1 + a[12] * x2 + a[15] * x3 + a[16] * x4 + a[17] * x5,
        b[4] + a[4] * x0 + a[9] * x1 + a[13] * x2 + a[16] * x3 + a[18] * x4 + a[19] * x5,
        b[5] + a[5] * x0 + a[10] * x1 + a[14] * x2 + a[17] * x3 + a[19] * x4 + a[20] * x5,
    ]
}

pub fn mul(a: &Mat6, b: &Mat6) -> Mat6 {
    let mut out = [[0.0; FEATURES]; FEATURES];
    for i in 0..FEATURES {
        for k in 0..FEATURES {
            let aik = a[i][k];
            if aik == 0.0 {
                continue;
            }
            for j in 0..FEATURES {
                out[i][j] += aik * b[k][j];
            }
        }
    }
    out
}

pub fn mul_vec(a: &Mat6, x: &[f64; FEATURES]) -> [f64; FEATURES] {
    std::array::from_fn(|i| (0..FEATURES).map(|k| a[i][k] * x[k]).sum())
}

/// Solves `m X = R` in place for seven right-hand sides (the columns of `r`), `m` a general
/// 6 by 6 matrix, by elimination with partial pivoting. False when `m` is singular.
pub fn solve6(m: &Mat6, r: &mut [[f64; FEATURES + 1]; FEATURES]) -> bool {
    let mut a = *m;
    for col in 0..FEATURES {
        let mut piv = col;
        for i in col + 1..FEATURES {
            if a[i][col].abs() > a[piv][col].abs() {
                piv = i;
            }
        }
        if !(a[piv][col].abs() > 1e-300) {
            return false;
        }
        a.swap(col, piv);
        r.swap(col, piv);
        let inv = 1.0 / a[col][col];
        for i in col + 1..FEATURES {
            let f = a[i][col] * inv;
            if f == 0.0 {
                continue;
            }
            for j in col..FEATURES {
                a[i][j] -= f * a[col][j];
            }
            for j in 0..=FEATURES {
                r[i][j] -= f * r[col][j];
            }
        }
    }
    for i in (0..FEATURES).rev() {
        for j in 0..=FEATURES {
            let mut s = r[i][j];
            for k in i + 1..FEATURES {
                s -= a[i][k] * r[k][j];
            }
            r[i][j] = s / a[i][i];
        }
    }
    true
}

/// Eigenvalues and eigenvectors (columns) of a symmetric 6 by 6 matrix.
pub fn jacobi_eigen(m: &Mat6) -> ([f64; FEATURES], Mat6) {
    let mut a = *m;
    let mut v = identity_scaled(1.0);
    for _sweep in 0..50 {
        let mut off = 0.0;
        for i in 0..FEATURES {
            for j in i + 1..FEATURES {
                off += a[i][j] * a[i][j];
            }
        }
        if off < 1e-24 {
            break;
        }
        for p in 0..FEATURES {
            for q in p + 1..FEATURES {
                if a[p][q].abs() < 1e-300 {
                    continue;
                }
                let theta = (a[q][q] - a[p][p]) / (2.0 * a[p][q]);
                let t = theta.signum() / (theta.abs() + (theta * theta + 1.0).sqrt());
                let t = if theta == 0.0 { 1.0 } else { t };
                let c = 1.0 / (t * t + 1.0).sqrt();
                let s = t * c;
                for k in 0..FEATURES {
                    let akp = a[k][p];
                    let akq = a[k][q];
                    a[k][p] = c * akp - s * akq;
                    a[k][q] = s * akp + c * akq;
                }
                for k in 0..FEATURES {
                    let apk = a[p][k];
                    let aqk = a[q][k];
                    a[p][k] = c * apk - s * aqk;
                    a[q][k] = s * apk + c * aqk;
                }
                for k in 0..FEATURES {
                    let vkp = v[k][p];
                    let vkq = v[k][q];
                    v[k][p] = c * vkp - s * vkq;
                    v[k][q] = s * vkp + c * vkq;
                }
            }
        }
    }
    let mut values = [0.0; FEATURES];
    for i in 0..FEATURES {
        values[i] = a[i][i];
    }
    (values, v)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn packed_indices_cover_the_triangle_once() {
        let mut seen = [false; SYM];
        for i in 0..FEATURES {
            for j in i..FEATURES {
                let k = sym_index(i, j);
                assert!(!seen[k]);
                seen[k] = true;
                assert_eq!(sym_index(j, i), k);
            }
        }
        assert!(seen.iter().all(|&s| s));
        assert_eq!(sym_index(0, 0), 0);
        assert_eq!(sym_index(1, 1), 6);
        assert_eq!(sym_index(5, 5), 20);
    }

    #[test]
    fn cholesky_solves_and_inverts() {
        let mut m = identity_scaled(2.0);
        m[0][1] = 0.5;
        m[1][0] = 0.5;
        m[3][5] = -0.3;
        m[5][3] = -0.3;
        let inv = inverse6(&m).unwrap();
        for i in 0..FEATURES {
            for j in 0..FEATURES {
                let s: f64 = (0..FEATURES).map(|k| m[i][k] * inv[k][j]).sum();
                assert!((s - (i == j) as u8 as f64).abs() < 1e-12);
            }
        }
    }

    #[test]
    fn the_affine_map_and_the_solver_agree_with_plain_arithmetic() {
        let mut m = identity_scaled(1.5);
        m[0][3] = 0.4;
        m[3][0] = 0.4;
        m[2][5] = -0.2;
        m[5][2] = -0.2;
        m[1][4] = 0.3;
        m[4][1] = 0.3;
        let p = pack(&m);
        let x = [0.5f32, -1.0, 0.25, 2.0, -0.75, 1.5];
        let b = [0.1f32, 0.2, 0.3, 0.4, 0.5, 0.6];
        let y = sym_affine(&p, &x, &b);
        let xd = x.map(|v| v as f64);
        let want = mul_vec(&m, &xd);
        for i in 0..FEATURES {
            assert!((y[i] as f64 - want[i] - b[i] as f64).abs() < 1e-5);
        }
        // A general (non-symmetric) system.
        let mut g = m;
        g[0][1] = 0.9;
        g[5][0] = -0.6;
        let mut r = [[0.0; FEATURES + 1]; FEATURES];
        for i in 0..FEATURES {
            r[i][i] = 1.0;
            r[i][FEATURES] = xd[i];
        }
        assert!(solve6(&g, &mut r));
        let inv: Mat6 = std::array::from_fn(|i| std::array::from_fn(|j| r[i][j]));
        let id = mul(&g, &inv);
        for i in 0..FEATURES {
            for j in 0..FEATURES {
                assert!((id[i][j] - (i == j) as u8 as f64).abs() < 1e-12);
            }
        }
        let sol: [f64; FEATURES] = std::array::from_fn(|i| r[i][FEATURES]);
        let back = mul_vec(&g, &sol);
        for i in 0..FEATURES {
            assert!((back[i] - xd[i]).abs() < 1e-12);
        }
    }

    #[test]
    fn clamp_removes_negative_eigenvalues_only() {
        let mut m = identity_scaled(1.0);
        m[2][2] = -0.5;
        m[0][4] = 0.2;
        m[4][0] = 0.2;
        let c = psd_clamp(&m);
        let (values, _) = jacobi_eigen(&c);
        assert!(values.iter().all(|&v| v > -1e-9));
        let p = identity_scaled(3.0);
        assert_eq!(psd_clamp(&p), p);
        let (values, vectors) = jacobi_eigen(&m);
        // V diag V^T == m
        for i in 0..FEATURES {
            for j in 0..FEATURES {
                let s: f64 = (0..FEATURES).map(|k| values[k] * vectors[i][k] * vectors[j][k]).sum();
                assert!((s - m[i][j]).abs() < 1e-10);
            }
        }
    }
}

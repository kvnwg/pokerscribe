//! Suit renaming: the 24 ways to rename the four suits are the same game, so a public belief
//! state (a board and both ranges) is put in a standard naming before the network sees it,
//! and the values are named back.
//!
//! The standard naming (version [`SUIT_RENAMING`]) is a function of the state's class, so
//! every renaming of a state gives the network the same input, bit for bit:
//!
//! 1. of the 24 renamings (suit `s` becomes `perm[s]`, in lexicographic order of `perm`),
//!    keep those whose board, its card numbers sorted from low to high, is the smallest
//!    (compared number by number);
//! 2. of those, keep the one whose renamed range of player 0, then of player 1, is the
//!    smallest, compared combo by combo in combo order with `f32::total_cmp`.
//!
//! When more than one renaming gives the same input (a renaming that leaves the board and
//! both ranges as they are), the network's values are averaged over those renamings
//! ([`stabilizer`]), so that hands the state can't tell apart get the same value.
//!
//! A card is `rank * 4 + suit` (2c is 0, As is 51); a combo of cards `lo < hi` is
//! `hi * (hi - 1) / 2 + lo` (lbr's numbering).

use std::sync::OnceLock;

/// The version of the standard naming, written in a network's file.
pub const SUIT_RENAMING: u32 = 1;

pub const NUM_COMBOS: usize = 1326;

/// The combo of two different cards.
pub fn combo_index(a: u8, b: u8) -> usize {
    let (lo, hi) = if a < b { (a, b) } else { (b, a) };
    debug_assert!(lo != hi && hi < 52);
    hi as usize * (hi as usize - 1) / 2 + lo as usize
}

/// The two cards of a combo, low first.
pub fn combo_cards(index: usize) -> [u8; 2] {
    combos()[index]
}

fn combos() -> &'static [[u8; 2]; NUM_COMBOS] {
    static TABLE: OnceLock<[[u8; 2]; NUM_COMBOS]> = OnceLock::new();
    TABLE.get_or_init(|| {
        let mut t = [[0u8; 2]; NUM_COMBOS];
        for hi in 1..52u8 {
            for lo in 0..hi {
                t[combo_index(lo, hi)] = [lo, hi];
            }
        }
        t
    })
}

/// The 24 renamings, `perm[s]` the new suit of suit `s`, in lexicographic order.
pub fn perms() -> &'static [[u8; 4]; 24] {
    static TABLE: OnceLock<[[u8; 4]; 24]> = OnceLock::new();
    TABLE.get_or_init(|| {
        let mut out = [[0u8; 4]; 24];
        let mut k = 0;
        for a in 0..4u8 {
            for b in 0..4u8 {
                for c in 0..4u8 {
                    for d in 0..4u8 {
                        let p = [a, b, c, d];
                        let mut seen = [false; 4];
                        if p.iter().all(|&s| !std::mem::replace(&mut seen[s as usize], true)) {
                            out[k] = p;
                            k += 1;
                        }
                    }
                }
            }
        }
        assert_eq!(k, 24);
        out
    })
}

/// Card `c` renamed by `perm`.
pub fn rename_card(perm: &[u8; 4], c: u8) -> u8 {
    c / 4 * 4 + perm[(c % 4) as usize]
}

/// For each renaming, where each combo goes: `maps()[k][h]` is combo `h` renamed by
/// `perms()[k]`.
pub fn maps() -> &'static Vec<Vec<u16>> {
    static TABLE: OnceLock<Vec<Vec<u16>>> = OnceLock::new();
    TABLE.get_or_init(|| {
        perms()
            .iter()
            .map(|p| {
                (0..NUM_COMBOS)
                    .map(|h| {
                        let [a, b] = combo_cards(h);
                        combo_index(rename_card(p, a), rename_card(p, b)) as u16
                    })
                    .collect()
            })
            .collect()
    })
}

/// The renamed board, its card numbers sorted from low to high.
pub fn renamed_board(perm: &[u8; 4], board: &[u8]) -> Vec<u8> {
    let mut out: Vec<u8> = board.iter().map(|&c| rename_card(perm, c)).collect();
    out.sort_unstable();
    out
}

/// `values` renamed by renaming `k`: `out[maps[k][h]] = values[h]`.
pub fn rename_range(k: usize, values: &[f32]) -> Vec<f32> {
    let map = &maps()[k];
    let mut out = vec![0f32; NUM_COMBOS];
    for (h, &v) in values.iter().enumerate() {
        out[map[h] as usize] = v;
    }
    out
}

fn cmp_ranges(a: &[f32], b: &[f32]) -> std::cmp::Ordering {
    for (x, y) in a.iter().zip(b) {
        match x.total_cmp(y) {
            std::cmp::Ordering::Equal => continue,
            other => return other,
        }
    }
    std::cmp::Ordering::Equal
}

/// The standard naming of a state: the renaming chosen (an index into [`perms`]) and the
/// renamed board and ranges.
#[derive(Clone, Debug)]
pub struct Standard {
    pub perm: usize,
    pub board: Vec<u8>,
    pub ranges: [Vec<f32>; 2],
}

/// The standard naming of the state with `board` and `ranges` (1,326 values each).
pub fn standard(board: &[u8], ranges: [&[f32]; 2]) -> Standard {
    let all = perms();
    let boards: Vec<Vec<u8>> = all.iter().map(|p| renamed_board(p, board)).collect();
    let least = boards.iter().min().expect("24 renamings").clone();
    let mut best: Option<Standard> = None;
    for (k, b) in boards.iter().enumerate() {
        if *b != least {
            continue;
        }
        let r = [rename_range(k, ranges[0]), rename_range(k, ranges[1])];
        let better = match &best {
            None => true,
            Some(s) => {
                let o = cmp_ranges(&r[0], &s.ranges[0]).then(cmp_ranges(&r[1], &s.ranges[1]));
                o == std::cmp::Ordering::Less
            }
        };
        if better {
            best = Some(Standard {
                perm: k,
                board: b.clone(),
                ranges: r,
            });
        }
    }
    best.expect("a renaming")
}

/// The renamings that leave a standard state as it is (the board as a set and both ranges
/// exactly): always the identity, more on boards with suits the board can't tell apart and
/// ranges that can't either.
pub fn stabilizer(s: &Standard) -> Vec<usize> {
    let all = perms();
    (0..24)
        .filter(|&k| {
            renamed_board(&all[k], &s.board) == s.board
                && (0..2).all(|q| rename_range(k, &s.ranges[q]) == s.ranges[q])
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn combos_number_as_lbr_does() {
        assert_eq!(combo_index(0, 1), 0);
        assert_eq!(combo_index(51, 50), NUM_COMBOS - 1);
        for h in 0..NUM_COMBOS {
            let [a, b] = combo_cards(h);
            assert!(a < b);
            assert_eq!(combo_index(a, b), h);
        }
    }

    #[test]
    fn each_renaming_moves_every_combo_to_a_different_one() {
        for map in maps() {
            let mut seen = vec![false; NUM_COMBOS];
            for &m in map {
                assert!(!std::mem::replace(&mut seen[m as usize], true));
            }
        }
        assert_eq!(perms()[0], [0, 1, 2, 3]);
    }

    #[test]
    fn every_renaming_of_a_state_has_the_same_standard_naming() {
        // A monotone flop (many renamings keep the board) and ranges with ties.
        let board = [4 * 12 + 1, 4 * 9 + 1, 4 * 3 + 1];
        let mut x = 7u64;
        let mut r: [Vec<f32>; 2] = [vec![0.0; NUM_COMBOS], vec![0.0; NUM_COMBOS]];
        for q in 0..2 {
            for (h, v) in r[q].iter_mut().enumerate() {
                let [a, b] = combo_cards(h);
                if board.contains(&a) || board.contains(&b) {
                    continue;
                }
                x = x.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
                *v = ((x >> 40) % 4) as f32 / 4.0;
            }
        }
        let s = standard(&board, [&r[0], &r[1]]);
        for k in 0..24 {
            let b: Vec<u8> = board.iter().map(|&c| rename_card(&perms()[k], c)).collect();
            let rr = [rename_range(k, &r[0]), rename_range(k, &r[1])];
            let t = standard(&b, [&rr[0], &rr[1]]);
            assert_eq!(t.board, s.board);
            assert_eq!(t.ranges, s.ranges);
        }
    }
}

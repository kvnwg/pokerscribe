//! Two-dimensional arrays in numpy's `.npy` format (version 1.0, little-endian, C order), for
//! the files `tools/valuenet` reads with `numpy.load` (`mmap_mode="r"` works on them).
//!
//! Only what Phase 9's files use: `f4` (f32), `u1` (u8), `u4` (u32) and `i8` (i64).

use std::io::{BufWriter, Read, Write};
use std::path::Path;

/// An element type with its numpy name.
pub trait Element: Copy + Default {
    const DESCR: &'static str;
    const SIZE: usize;
    fn put(self, out: &mut Vec<u8>);
    fn get(bytes: &[u8]) -> Self;
}

impl Element for f32 {
    const DESCR: &'static str = "<f4";
    const SIZE: usize = 4;
    fn put(self, out: &mut Vec<u8>) {
        out.extend_from_slice(&self.to_le_bytes());
    }
    fn get(b: &[u8]) -> f32 {
        f32::from_le_bytes(b.try_into().unwrap())
    }
}

impl Element for u8 {
    const DESCR: &'static str = "|u1";
    const SIZE: usize = 1;
    fn put(self, out: &mut Vec<u8>) {
        out.push(self);
    }
    fn get(b: &[u8]) -> u8 {
        b[0]
    }
}

impl Element for u32 {
    const DESCR: &'static str = "<u4";
    const SIZE: usize = 4;
    fn put(self, out: &mut Vec<u8>) {
        out.extend_from_slice(&self.to_le_bytes());
    }
    fn get(b: &[u8]) -> u32 {
        u32::from_le_bytes(b.try_into().unwrap())
    }
}

impl Element for i64 {
    const DESCR: &'static str = "<i8";
    const SIZE: usize = 8;
    fn put(self, out: &mut Vec<u8>) {
        out.extend_from_slice(&self.to_le_bytes());
    }
    fn get(b: &[u8]) -> i64 {
        i64::from_le_bytes(b.try_into().unwrap())
    }
}

fn header(descr: &str, rows: usize, cols: usize) -> Vec<u8> {
    let dict = format!("{{'descr': '{descr}', 'fortran_order': False, 'shape': ({rows}, {cols}), }}");
    // Magic (6), version (2), length (2), the dict, spaces, a newline: a multiple of 64.
    let unpadded = 10 + dict.len() + 1;
    let pad = (64 - unpadded % 64) % 64;
    let len = dict.len() + pad + 1;
    let mut h = Vec::with_capacity(10 + len);
    h.extend_from_slice(b"\x93NUMPY\x01\x00");
    h.extend_from_slice(&(len as u16).to_le_bytes());
    h.extend_from_slice(dict.as_bytes());
    h.extend(std::iter::repeat(b' ').take(pad));
    h.push(b'\n');
    h
}

/// Writes `rows x cols` values (row-major) to `path`, through a file next to it renamed when
/// whole, so a reader never sees half a file.
pub fn write<T: Element>(path: &Path, rows: usize, cols: usize, data: &[T]) -> std::io::Result<()> {
    assert_eq!(data.len(), rows * cols, "{rows} x {cols} values");
    let tmp = path.with_extension("npy.part");
    {
        let mut f = BufWriter::new(std::fs::File::create(&tmp)?);
        f.write_all(&header(T::DESCR, rows, cols))?;
        let mut buf = Vec::with_capacity(T::SIZE * 4096);
        for chunk in data.chunks(4096) {
            buf.clear();
            for &x in chunk {
                x.put(&mut buf);
            }
            f.write_all(&buf)?;
        }
        f.flush()?;
    }
    std::fs::rename(&tmp, path)
}

fn bad(path: &Path, msg: &str) -> std::io::Error {
    std::io::Error::new(
        std::io::ErrorKind::InvalidData,
        format!("{}: {msg}", path.display()),
    )
}

/// Reads a two-dimensional array of `T` written by [`write`] or by numpy: `(rows, cols,
/// values)`. A one-dimensional array reads as one column.
pub fn read<T: Element>(path: &Path) -> std::io::Result<(usize, usize, Vec<T>)> {
    let mut bytes = Vec::new();
    std::fs::File::open(path)?.read_to_end(&mut bytes)?;
    if bytes.len() < 10 || &bytes[..6] != b"\x93NUMPY" {
        return Err(bad(path, "not a .npy file"));
    }
    let (len, at) = match bytes[6] {
        1 => (u16::from_le_bytes([bytes[8], bytes[9]]) as usize, 10),
        2 | 3 if bytes.len() >= 12 => (
            u32::from_le_bytes(bytes[8..12].try_into().unwrap()) as usize,
            12,
        ),
        _ => return Err(bad(path, "an unknown .npy version")),
    };
    if bytes.len() < at + len {
        return Err(bad(path, "the header is cut short"));
    }
    let dict = std::str::from_utf8(&bytes[at..at + len]).map_err(|_| bad(path, "the header"))?;
    let field = |key: &str| -> Option<&str> {
        let i = dict.find(&format!("'{key}':"))? + key.len() + 3;
        Some(dict[i..].trim_start())
    };
    let descr = field("descr").ok_or_else(|| bad(path, "no descr"))?;
    let want = format!("'{}'", T::DESCR);
    // numpy writes `|u1` for bytes; accept `<u1` too.
    let alt = format!("'{}'", T::DESCR.replace('|', "<"));
    if !(descr.starts_with(&want) || descr.starts_with(&alt)) {
        return Err(bad(path, &format!("holds {descr:.6}, not {}", T::DESCR)));
    }
    if !field("fortran_order")
        .ok_or_else(|| bad(path, "no fortran_order"))?
        .starts_with("False")
    {
        return Err(bad(path, "Fortran order"));
    }
    let shape = field("shape").ok_or_else(|| bad(path, "no shape"))?;
    let inner = &shape[1..shape.find(')').ok_or_else(|| bad(path, "the shape"))?];
    let dims: Vec<usize> = inner
        .split(',')
        .map(str::trim)
        .filter(|s| !s.is_empty())
        .map(|s| s.parse().map_err(|_| bad(path, "the shape")))
        .collect::<Result<_, _>>()?;
    let (rows, cols) = match dims[..] {
        [n] => (n, 1),
        [n, m] => (n, m),
        _ => return Err(bad(path, "not one or two dimensions")),
    };
    let data = &bytes[at + len..];
    if data.len() != rows * cols * T::SIZE {
        return Err(bad(path, &format!("{} bytes of data for {rows} x {cols}", data.len())));
    }
    Ok((rows, cols, data.chunks_exact(T::SIZE).map(T::get).collect()))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn arrays_read_back_as_written_with_a_header_numpy_reads() {
        let dir = std::env::temp_dir().join(format!("valuenet-npy-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let f: Vec<f32> = (0..15).map(|i| i as f32 * 0.5 - 3.0).collect();
        let p = dir.join("f.npy");
        write(&p, 3, 5, &f).unwrap();
        assert_eq!(read::<f32>(&p).unwrap(), (3, 5, f));
        let raw = std::fs::read(&p).unwrap();
        let len = u16::from_le_bytes([raw[8], raw[9]]) as usize;
        assert_eq!((10 + len) % 64, 0);
        assert_eq!(raw[10 + len - 1], b'\n');
        assert!(std::str::from_utf8(&raw[10..10 + len])
            .unwrap()
            .starts_with("{'descr': '<f4', 'fortran_order': False, 'shape': (3, 5), }"));
        let u: Vec<u8> = (0..6).collect();
        write(&dir.join("u.npy"), 2, 3, &u).unwrap();
        assert_eq!(read::<u8>(&dir.join("u.npy")).unwrap(), (2, 3, u));
        let e: Vec<i64> = vec![-1, 1 << 40];
        write(&dir.join("e.npy"), 2, 1, &e).unwrap();
        assert_eq!(read::<i64>(&dir.join("e.npy")).unwrap(), (2, 1, e));
        // The wrong type, and a file cut short, are refused.
        assert!(read::<u8>(&p).is_err());
        std::fs::write(&p, &raw[..raw.len() - 1]).unwrap();
        assert!(read::<f32>(&p).is_err());
        std::fs::remove_dir_all(&dir).unwrap();
    }
}

//! Where a strategy's probabilities live while it plays: in memory, read from the strategy
//! file, or memory-mapped from it (`docs/research/IDEAS.md`, A4).
//!
//! A decision reads one information set's block, a few numbers next to each other, and a
//! decision point's blocks for every bucket sit together in the file. So a mapped strategy
//! needs only the pages its decisions touch: the operating system reads them from the file
//! when they are first touched and may drop them again under memory pressure (they are
//! clean: the file holds them). A 5.9 GB six-max file then plays in tens of megabytes of
//! resident memory, and the heads-up 0.5 GB file in less.
//!
//! The numbers are the file's, read as little-endian `u16`, so a mapped strategy plays the
//! same as one in memory, bit for bit. The file format is unchanged. A file in the small form
//! ([`crate::small`]) stays small in both, and its rows are worked out when they are asked.
//!
//! A strategy file must not be changed in place while it is mapped. The crate never does:
//! [`crate::StrategyFile::save`] writes a new file and renames it over the old one, which
//! leaves a mapping of the old file as it was.

use std::fs;
use std::io;
use std::path::Path;

use memmap2::{Advice, Mmap};

use crate::file::Layout;
use crate::small::Small;

/// How a file that plays (a strategy file, or the search's leaf tables) is opened.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash)]
pub enum Load {
    /// Read whole into memory (the default, as before mapping existed).
    #[default]
    Read,
    /// Memory-mapped: only the pages that are touched are read, and the operating system
    /// can drop them again. The same play, bit for bit.
    Map,
}

impl Load {
    pub fn named(name: &str) -> Option<Load> {
        match name {
            "off" | "read" => Some(Load::Read),
            "on" | "map" => Some(Load::Map),
            _ => None,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            Load::Read => "read",
            Load::Map => "map",
        }
    }

    pub fn is_map(self) -> bool {
        self == Load::Map
    }
}

/// The most numbers a block read from an unaligned mapping is copied for at once.
const BLOCK: usize = 256;

/// A strategy's probabilities, `u16` each ([`crate::file::ONE`] an information set), in
/// memory or mapped from the strategy file.
pub struct Probs {
    store: Store,
}

enum Store {
    Memory(Vec<u16>),
    Mapped {
        map: Mmap,
        /// Where the first probability starts in the file.
        start: usize,
        len: usize,
    },
    Small(Box<Small>),
}

impl From<Small> for Probs {
    fn from(small: Small) -> Probs {
        Probs {
            store: Store::Small(Box::new(small)),
        }
    }
}

impl From<Vec<u16>> for Probs {
    fn from(v: Vec<u16>) -> Probs {
        Probs {
            store: Store::Memory(v),
        }
    }
}

impl std::fmt::Debug for Probs {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match &self.store {
            Store::Memory(v) => write!(f, "Probs::Memory({} numbers)", v.len()),
            Store::Mapped { len, .. } => write!(f, "Probs::Mapped({len} numbers)"),
            Store::Small(s) => write!(f, "Probs::Small({} numbers)", s.header.slots),
        }
    }
}

impl Probs {
    /// `len` probabilities starting at byte `start` of a mapped file.
    pub(crate) fn mapped(map: Mmap, start: usize, len: usize) -> Probs {
        assert!(
            start + 2 * len <= map.len(),
            "the probabilities are in the file"
        );
        Probs {
            store: Store::Mapped { map, start, len },
        }
    }

    /// How many probabilities.
    pub fn len(&self) -> usize {
        match &self.store {
            Store::Memory(v) => v.len(),
            Store::Mapped { len, .. } => *len,
            Store::Small(s) => s.header.slots as usize,
        }
    }

    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }

    /// Whether they are mapped from the file rather than held in memory.
    pub fn is_mapped(&self) -> bool {
        match &self.store {
            Store::Memory(_) => false,
            Store::Mapped { .. } => true,
            Store::Small(s) => s.is_mapped(),
        }
    }

    /// Whether they are in the small form ([`crate::small`]).
    pub fn is_small(&self) -> bool {
        matches!(self.store, Store::Small(_))
    }

    /// Whether a small file's blocks are those of `layout`. The other forms have only a length.
    pub(crate) fn check_shape(&self, layout: &Layout) -> Result<(), String> {
        match &self.store {
            Store::Small(s) => s.check_shape(layout),
            _ => Ok(()),
        }
    }

    /// Calls `f` with the probabilities of block `block` for a hand in `bucket`, one an action.
    /// `layout` is the file's ([`crate::OpenFile::check_game`]).
    #[inline]
    pub fn set<R>(&self, layout: &Layout, block: u32, bucket: u64, f: impl FnOnce(&[u16]) -> R) -> R {
        match &self.store {
            Store::Small(s) => s.set(block, bucket, f),
            _ => self.with(layout.block_start(block, bucket), layout.block_actions(block), f),
        }
    }

    /// Calls `f` with the `n` probabilities from slot `start` of a plain file: a slice of the strategy in
    /// memory, of the mapping when it is aligned for `u16` on a little-endian machine, or
    /// else a copy decoded from the file's little-endian bytes. Panics outside the strategy,
    /// as slicing does.
    #[inline]
    fn with<R>(&self, start: usize, n: usize, f: impl FnOnce(&[u16]) -> R) -> R {
        match &self.store {
            Store::Memory(v) => f(&v[start..start + n]),
            Store::Mapped {
                map,
                start: at,
                len,
            } => {
                assert!(start + n <= *len, "slots {start}..{} of {len}", start + n);
                let bytes = &map[at + 2 * start..at + 2 * (start + n)];
                if let Some(s) = as_u16s(bytes) {
                    return f(s);
                }
                assert!(n <= BLOCK, "{n} numbers in one information set");
                let mut buf = [0u16; BLOCK];
                for (o, c) in buf.iter_mut().zip(bytes.chunks_exact(2)) {
                    *o = u16::from_le_bytes([c[0], c[1]]);
                }
                f(&buf[..n])
            }
            Store::Small(_) => unreachable!("a small file is asked by block"),
        }
    }

    /// Every probability, as a vector in memory (a copy).
    pub fn to_vec(&self) -> Vec<u16> {
        match &self.store {
            Store::Memory(v) => v.clone(),
            Store::Mapped { map, start, len } => map[*start..*start + 2 * len]
                .chunks_exact(2)
                .map(|c| u16::from_le_bytes([c[0], c[1]]))
                .collect(),
            Store::Small(s) => s.plain().probs,
        }
    }
}

/// `bytes` as `u16`s in place, when the machine is little-endian (the file's order) and the
/// bytes are aligned for `u16`.
#[inline]
fn as_u16s(bytes: &[u8]) -> Option<&[u16]> {
    if cfg!(target_endian = "little") && (bytes.as_ptr() as usize).is_multiple_of(2) {
        // SAFETY: the pointer is aligned for u16 (checked), the length is a whole number of
        // u16s (callers take bytes in pairs), every bit pattern is a valid u16, and on a
        // little-endian machine the native order is the file's. The bytes are borrowed for
        // the slice's lifetime.
        Some(unsafe { std::slice::from_raw_parts(bytes.as_ptr() as *const u16, bytes.len() / 2) })
    } else {
        None
    }
}

/// Maps `file` read-only, with `advice` for how its pages will be read.
pub fn map_file(file: &fs::File, advice: Advice) -> io::Result<Mmap> {
    // SAFETY: the mapping is read-only, and the files mapped here (strategy files and leaf
    // tables) are never written in place: they are written whole under another name and
    // renamed. A mapping of a file that is replaced keeps the old file.
    let map = unsafe { Mmap::map(file)? };
    // Advice only changes how pages are read ahead, never what they hold: an error is
    // ignored (not every system takes every advice).
    let _ = map.advise(advice);
    Ok(map)
}

/// Opens `path` for a read that should not fill the file cache, where the system can do
/// that (macOS: `F_NOCACHE`). A checksum read of a mapped file goes through it, so checking
/// a 5.9 GB file doesn't push 5.9 GB of other files out of the cache. Elsewhere it is a
/// plain open: the pages read are cached as usual and the system can drop them.
pub fn open_uncached(path: &Path) -> io::Result<fs::File> {
    let file = fs::File::open(path)?;
    #[cfg(target_os = "macos")]
    {
        use std::os::fd::AsRawFd;
        // SAFETY: fcntl on a file descriptor this function owns; F_NOCACHE takes an int.
        // A failure only means the read is cached, so it is ignored.
        unsafe {
            libc::fcntl(file.as_raw_fd(), libc::F_NOCACHE, 1);
        }
    }
    Ok(file)
}

/// The process's memory now, in bytes, where the system reports it (Linux): everything
/// resident, the private part (`RssAnon`: what must stay in memory) and the part that is
/// mapped files (`RssFile`: pages the system can drop and read again). `None` elsewhere.
pub fn resident_split() -> Option<ResidentSplit> {
    let status = fs::read_to_string("/proc/self/status").ok()?;
    let kb = |key: &str| -> Option<u64> {
        let line = status.lines().find(|l| l.starts_with(key))?;
        line.split_whitespace()
            .nth(1)?
            .parse::<u64>()
            .ok()
            .map(|k| k * 1024)
    };
    Some(ResidentSplit {
        resident: kb("VmRSS:")?,
        peak: kb("VmHWM:")?,
        anon: kb("RssAnon:")?,
        file: kb("RssFile:")?,
    })
}

/// [`resident_split`]'s figures.
#[derive(Clone, Copy, Debug, PartialEq, Eq, serde::Serialize)]
pub struct ResidentSplit {
    /// Resident now: private memory and mapped file pages.
    pub resident: u64,
    /// The most resident at any time (both kinds together).
    pub peak: u64,
    /// Private memory now.
    pub anon: u64,
    /// Mapped file pages resident now.
    pub file: u64,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn load_names() {
        for l in [Load::Read, Load::Map] {
            assert_eq!(Load::named(l.name()), Some(l));
        }
        assert_eq!(Load::named("on"), Some(Load::Map));
        assert_eq!(Load::named("off"), Some(Load::Read));
        assert_eq!(Load::named("maybe"), None);
        assert_eq!(Load::default(), Load::Read);
    }

    #[test]
    fn unaligned_and_aligned_mappings_read_the_same_numbers() {
        let dir = std::env::temp_dir().join(format!("probs-test-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let numbers: Vec<u16> = (0..1000u32).map(|i| (i * 7919 % 65_536) as u16).collect();
        for pad in 0..4usize {
            let path = dir.join(format!("p{pad}"));
            let mut bytes = vec![0xABu8; pad];
            bytes.extend(numbers.iter().flat_map(|q| q.to_le_bytes()));
            fs::write(&path, &bytes).unwrap();
            let map = map_file(&fs::File::open(&path).unwrap(), Advice::Random).unwrap();
            let p = Probs::mapped(map, pad, numbers.len());
            assert!(p.is_mapped());
            assert_eq!(p.len(), numbers.len());
            assert_eq!(p.to_vec(), numbers);
            for start in [0, 1, 17, 500, 990] {
                for n in [1, 2, 7, 10] {
                    p.with(start, n, |s| assert_eq!(s, &numbers[start..start + n]));
                }
            }
            p.with(999, 1, |s| assert_eq!(s[0], numbers[999]));
            let mem = Probs::from(numbers.clone());
            assert!(!mem.is_mapped());
            mem.with(3, 5, |s| assert_eq!(s, &numbers[3..8]));
        }
        fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    #[should_panic]
    fn a_read_past_the_end_panics() {
        let dir = std::env::temp_dir().join(format!("probs-end-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let path = dir.join("p");
        fs::write(&path, [0u8; 20]).unwrap();
        let map = map_file(&fs::File::open(&path).unwrap(), Advice::Random).unwrap();
        let _ = fs::remove_dir_all(&dir);
        Probs::mapped(map, 0, 10).with(8, 3, |_| ());
    }
}

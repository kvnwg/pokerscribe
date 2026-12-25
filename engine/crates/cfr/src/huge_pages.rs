//! Transparent huge pages for the big arrays.
//!
//! A training run reads and writes its regrets, strategy sums and key index at random, tens of
//! gigabytes of them in a six-max game. With 4 KiB pages nearly every access misses the TLB;
//! with 2 MiB pages far fewer do. On Linux every array of 2 MiB or more that this crate
//! allocates for a solver (a segment of regrets or sums, a shard's table of keys) is marked
//! `MADV_HUGEPAGE` before anything is written to it, so the kernel backs it with huge pages
//! where it can. That needs transparent huge pages set to `always` or `madvise` in
//! `/sys/kernel/mm/transparent_hugepage/enabled` ([`system_setting`]); with `never` the mark
//! does nothing. Elsewhere than Linux nothing is done.
//!
//! The Phase 6 heads-up run measured 1.145 times the speed with glibc's tunable that does the
//! same for every large allocation (`GLIBC_TUNABLES=glibc.malloc.hugetlb=1`,
//! `docs/research/runs/phase6/calibration/huge-pages.md`). Marking the arrays here needs no
//! setting on the machine and leaves the rest of the process alone.
//!
//! A huge page is backed whole once any byte of it is touched, so an array can take up to
//! 2 MiB more than the pages it uses; the arrays fill from the front, so that is at most
//! 2 MiB an array. [`set_enabled`]`(false)` turns the marking off for arrays allocated
//! afterwards, for measuring the difference.
//!
//! **Written first.** The dense arrays are read before they are written. On Linux before 6.13 that
//! costs them their huge pages: the read maps the system's page of zeros, and the first write
//! then splits it into 4 KiB pages. (Debian 12 has 6.1: a run there had 1 GB of its 103 in huge
//! pages.) [`Mccfr::write_first`](crate::Mccfr::write_first) has the system back the arrays
//! before anything reads them. They then take their whole size in memory from the start.

use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};

/// The size of a huge page on x86-64 and on AArch64 with 4 KiB base pages.
pub const HUGE_PAGE: usize = 2 << 20;
/// Arrays smaller than this are left as they are.
pub const MIN_BYTES: usize = HUGE_PAGE;

static ENABLED: AtomicBool = AtomicBool::new(true);
static ADVISED: AtomicUsize = AtomicUsize::new(0);
static REFUSED: AtomicUsize = AtomicUsize::new(0);

/// Whether arrays allocated from now on are marked (true unless turned off).
pub fn set_enabled(on: bool) {
    ENABLED.store(on, Ordering::Relaxed);
}

pub fn enabled() -> bool {
    ENABLED.load(Ordering::Relaxed)
}

/// Bytes marked for huge pages so far, over the whole process.
pub fn advised_bytes() -> usize {
    ADVISED.load(Ordering::Relaxed)
}

/// Arrays the kernel refused to mark (no transparent huge pages in it), over the process.
pub fn refused() -> usize {
    REFUSED.load(Ordering::Relaxed)
}

/// The system's transparent huge page setting, the word in brackets of
/// `/sys/kernel/mm/transparent_hugepage/enabled` (`always`, `madvise` or `never`), or `None`
/// where there is no such file.
pub fn system_setting() -> Option<String> {
    let text = std::fs::read_to_string("/sys/kernel/mm/transparent_hugepage/enabled").ok()?;
    let start = text.find('[')? + 1;
    let end = start + text[start..].find(']')?;
    Some(text[start..end].to_string())
}

/// Whether the system gives huge pages to marked arrays.
pub fn system_allows() -> bool {
    matches!(system_setting().as_deref(), Some("always" | "madvise"))
}

/// The huge-page-aligned part of `bytes` bytes from `start`: its first address and length.
fn aligned(start: usize, bytes: usize) -> Option<(usize, usize)> {
    let first = start.checked_add(HUGE_PAGE - 1)? & !(HUGE_PAGE - 1);
    let end = start.checked_add(bytes)? & !(HUGE_PAGE - 1);
    (end > first).then(|| (first, end - first))
}

#[cfg(target_os = "linux")]
mod sys {
    use std::ffi::{c_int, c_void};

    /// `MADV_HUGEPAGE` from `<asm-generic/mman-common.h>`, the same on every Linux
    /// architecture Rust builds for.
    pub const MADV_HUGEPAGE: c_int = 14;
    /// `MADV_POPULATE_WRITE`, Linux 5.14 on: backs the range as a write to each page would,
    /// its contents unchanged.
    pub const MADV_POPULATE_WRITE: c_int = 23;

    extern "C" {
        pub fn madvise(addr: *mut c_void, len: usize, advice: c_int) -> c_int;
    }
}

/// Marks the huge-page-aligned part of the `bytes` bytes at `ptr` for huge pages, if marking
/// is on and the array is big enough. True if the kernel took the mark. Call it before the
/// memory is written: pages already backed stay small until the kernel's background
/// collapse gets to them.
pub(crate) fn advise(ptr: *const u8, bytes: usize) -> bool {
    if bytes < MIN_BYTES || !enabled() {
        return false;
    }
    let Some((first, len)) = aligned(ptr as usize, bytes) else {
        return false;
    };
    #[cfg(target_os = "linux")]
    {
        // SAFETY: `first..first + len` lies inside the caller's allocation and is aligned to
        // the page size. `MADV_HUGEPAGE` changes how the range is backed, never its contents.
        let r = unsafe { sys::madvise(first as *mut _, len, sys::MADV_HUGEPAGE) };
        if r == 0 {
            ADVISED.fetch_add(len, Ordering::Relaxed);
            true
        } else {
            REFUSED.fetch_add(1, Ordering::Relaxed);
            false
        }
    }
    #[cfg(not(target_os = "linux"))]
    {
        let _ = (first, len);
        false
    }
}

/// Bytes a thread asks for at a time.
const PIECE: usize = 64 * HUGE_PAGE;

/// Has the system back the whole huge pages of `cells` with memory now, their contents
/// unchanged, on `threads` threads. Returns their bytes: 0 for a small array, or elsewhere than
/// on Linux. Where the system doesn't know the request (before Linux 5.14), one atomic write of
/// nothing into each huge page does the same.
pub(crate) fn write_first<T: crate::store::Cell>(cells: &[T], threads: usize) -> usize {
    use std::sync::atomic::AtomicU8;
    let bytes = std::mem::size_of_val(cells);
    let Some((first, len)) = aligned(cells.as_ptr() as usize, bytes).filter(|_| bytes >= MIN_BYTES)
    else {
        return 0;
    };
    if cfg!(not(target_os = "linux")) {
        return 0;
    }
    let next = AtomicUsize::new(0);
    std::thread::scope(|scope| {
        for _ in 0..threads.clamp(1, len.div_ceil(PIECE)) {
            scope.spawn(|| loop {
                let at = next.fetch_add(PIECE, Ordering::Relaxed);
                if at >= len {
                    break;
                }
                let n = PIECE.min(len - at);
                #[cfg(target_os = "linux")]
                // SAFETY: the range is whole pages inside `cells`, and the request leaves what
                // is in them as it is.
                if unsafe { sys::madvise((first + at) as *mut _, n, sys::MADV_POPULATE_WRITE) } == 0
                {
                    continue;
                }
                for page in (at..at + n).step_by(HUGE_PAGE) {
                    // SAFETY: a byte inside `cells`, whose memory is atomics: any thread may
                    // write to it through an atomic.
                    let byte = unsafe { &*((first + page) as *const AtomicU8) };
                    byte.fetch_or(0, Ordering::Relaxed);
                }
            });
        }
    });
    len
}

/// `len` zeroed 64-bit words, marked for huge pages if big enough. The allocator's zeroed
/// memory for a big array is fresh pages from the system, so the mark comes before any page
/// is backed.
pub(crate) fn zeroed_words(len: usize) -> Box<[u64]> {
    let words: Box<[u64]> = vec![0u64; len].into_boxed_slice();
    advise(words.as_ptr() as *const u8, std::mem::size_of_val(&*words));
    words
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_whole_huge_pages_are_marked() {
        assert_eq!(aligned(0, HUGE_PAGE), Some((0, HUGE_PAGE)));
        assert_eq!(aligned(16, HUGE_PAGE), None);
        assert_eq!(aligned(16, 3 * HUGE_PAGE), Some((HUGE_PAGE, 2 * HUGE_PAGE)));
        assert_eq!(
            aligned(HUGE_PAGE - 4096, 5 * HUGE_PAGE),
            Some((HUGE_PAGE, 4 * HUGE_PAGE))
        );
        assert_eq!(aligned(usize::MAX - 10, 100), None);
    }

    #[test]
    fn small_arrays_are_left_alone() {
        let small = zeroed_words(1024);
        assert!(!advise(small.as_ptr() as *const u8, 8 * 1024));
        assert!(small.iter().all(|&w| w == 0));
    }
}

//! From the bot's file to the one kept by line ([`make`]), and the check of one against the other ([`check`]).
//!
//! The bot's file is only ever read from front to back, twice, and never kept: it may come from a program's
//! output (a download) on a machine that has no room for it. In between, everything is matched by sorting: the
//! new file's entries are put in the order of the old file's keys, a part at a time, and the two are compared one
//! by one. So the result is exact, though the walk before it only knows 44 of the 64 bits of each key.

use std::fs::File;
use std::io::{self, BufWriter, Read, Seek, SeekFrom, Write};
use std::ops::Range;
use std::path::Path;
use std::process::{Child, Command, Stdio};

use serde_json::{json, Value};

use super::lines::{likely_lines, lines, Line, Prints};
use super::{record_bytes, which_bytes, Lines, FIRST_BITS, INDEX_BYTES, KIND_BITS, MARKER, MOVES_BITS, REST_BYTES};
use crate::plcp::walk::{key, MAX_MOVES};

/// Entries put in order at once.
const AT_ONCE: usize = 40_000_000;
/// Every part of the new file starts at a multiple of this.
const PAGE: usize = 4096;

fn wrong(what: impl std::fmt::Display) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, what.to_string())
}

/// Where the bot's file comes from: a path, or `|COMMAND` whose output it is.
pub struct Source(pub String);

/// One pass over it, from front to back.
struct Pass {
    from: Box<dyn Read>,
    /// The file itself, when it is one.
    file: Option<File>,
    command: Option<Child>,
    at: usize,
    head: Head,
    buffer: Vec<u8>,
    used: usize,
}

#[derive(Clone, Copy, Debug, PartialEq)]
struct Head {
    n: usize,
    keys: usize,
    moves: usize,
    blob: usize,
    blob_len: usize,
    trained: u64,
    size: usize,
}

impl Source {
    fn open(&self) -> io::Result<Pass> {
        let (from, file, command): (Box<dyn Read>, _, _) = match self.0.strip_prefix('|') {
            Some(line) => {
                let mut c = Command::new("sh").args(["-c", line]).stdout(Stdio::piped()).spawn()?;
                (Box::new(c.stdout.take().expect("its output")), None, Some(c))
            }
            None => {
                let f = File::open(&self.0)?;
                (Box::new(f.try_clone()?), Some(f), None)
            }
        };
        let head = Head { n: 0, keys: 0, moves: 0, blob: 0, blob_len: 0, trained: 0, size: 0 };
        let mut pass = Pass { from, file, command, at: 0, head, buffer: Vec::new(), used: 0 };
        let mut h = [0usize; 15];
        for (i, slot) in h.iter_mut().enumerate() {
            let word: [u8; 8] = pass.take(8)?.try_into().expect("8 bytes");
            if i == 0 && word != *super::super::MARKER {
                return Err(wrong(format!("{}: not a PLCP1 file", self.0)));
            }
            *slot = u64::from_le_bytes(word) as usize;
        }
        let [_, n, _, blob_len, _, keys, moves, _, blob, trained, .., size] = h;
        pass.head = Head { n, keys, moves, blob, blob_len, trained: trained as u64, size };
        Ok(pass)
    }
}

impl Pass {
    /// The next `n` bytes, at most a few thousand.
    #[inline]
    fn take(&mut self, n: usize) -> io::Result<&[u8]> {
        if self.buffer.len() - self.used < n {
            self.fill(n)?;
        }
        self.at += n;
        self.used += n;
        Ok(&self.buffer[self.used - n..self.used])
    }

    #[cold]
    fn fill(&mut self, n: usize) -> io::Result<()> {
        self.buffer.drain(..self.used);
        self.used = 0;
        let mut have = self.buffer.len();
        self.buffer.resize(4 << 20, 0);
        while have < n {
            match self.from.read(&mut self.buffer[have..])? {
                0 => return Err(wrong(format!("the bot's file ends at byte {}", self.at + have))),
                k => have += k,
            }
        }
        self.buffer.truncate(have);
        Ok(())
    }

    fn to(&mut self, place: usize) -> io::Result<()> {
        let ahead = place.checked_sub(self.at).ok_or_else(|| wrong("the bot's file has its parts in another order"))?;
        let have = self.buffer.len() - self.used;
        if ahead <= have {
            self.used += ahead;
        } else {
            self.used = self.buffer.len();
            match &mut self.file {
                Some(f) => drop(f.seek(SeekFrom::Start(place as u64))?),
                None => {
                    let left = (ahead - have) as u64;
                    if io::copy(&mut (&mut self.from).take(left), &mut io::sink())? != left {
                        return Err(wrong("the bot's file ends too soon"));
                    }
                }
            }
        }
        self.at = place;
        Ok(())
    }

    fn key(&mut self) -> io::Result<u64> {
        Ok(u64::from_le_bytes(self.take(8)?.try_into().expect("8 bytes")))
    }

    fn byte(&mut self) -> io::Result<usize> {
        Ok(self.take(1)?[0] as usize)
    }

    /// The next entry's chances.
    fn chances(&mut self, moves: usize) -> io::Result<[u8; MAX_MOVES]> {
        if !(2..=MAX_MOVES).contains(&moves) {
            return Err(wrong(format!("an entry with {moves} moves")));
        }
        let mut out = [0; MAX_MOVES];
        out[..moves].copy_from_slice(self.take(moves)?);
        Ok(out)
    }
}

impl Drop for Pass {
    fn drop(&mut self) {
        if let Some(c) = &mut self.command {
            // It may have more to say than was asked for.
            let _ = c.kill();
            let _ = c.wait();
        }
    }
}

/// Entries that can be gone through as often as needed: a key each, and a number that says what it is.
trait Items: Sync {
    /// The parts [`Items::each`] can be asked for.
    fn parts(&self) -> usize;
    fn each(&self, parts: Range<usize>, use_it: impl FnMut(u64, u64));
}

/// Gives all `n` items to `each` in the order of their keys, some at a time. Those with the same key come together.
fn in_order(
    items: &impl Items,
    n: usize,
    threads: usize,
    mut each: impl FnMut(&[(u64, u64)]) -> io::Result<()>,
) -> io::Result<()> {
    let rounds = n.div_ceil(AT_ONCE).next_power_of_two();
    let lists = threads.next_power_of_two();
    let bits = (rounds * lists).trailing_zeros();
    let list_of = |key: u64| key.checked_shr(64 - bits).unwrap_or(0) as usize;
    let step = items.parts().div_ceil(threads).max(1);
    for round in 0..rounds {
        let mine = round * lists..(round + 1) * lists;
        let mut found: Vec<Vec<Vec<(u64, u64)>>> = std::thread::scope(|scope| {
            let work = |t: usize| {
                let (mine, parts) = (mine.clone(), t * step..((t + 1) * step).min(items.parts()));
                scope.spawn(move || {
                    let mut out = vec![Vec::new(); lists];
                    if !parts.is_empty() {
                        items.each(parts, |key, what| {
                            let list = list_of(key);
                            if mine.contains(&list) {
                                out[list - mine.start].push((key, what));
                            }
                        });
                    }
                    out
                })
            };
            let all: Vec<_> = (0..threads).map(work).collect();
            all.into_iter().map(|t| t.join().expect("a sorter")).collect()
        });
        let sorted: Vec<Vec<(u64, u64)>> = std::thread::scope(|scope| {
            let work = |list: usize| {
                let parts: Vec<_> = found.iter_mut().map(|f| std::mem::take(&mut f[list])).collect();
                scope.spawn(move || {
                    let mut out = Vec::with_capacity(parts.iter().map(Vec::len).sum());
                    parts.into_iter().for_each(|p| out.extend(p));
                    out.sort_unstable();
                    out
                })
            };
            let all: Vec<_> = (0..lists).map(work).collect();
            all.into_iter().map(|t| t.join().expect("a sorter")).collect()
        });
        for list in sorted {
            each(&list)?;
        }
    }
    Ok(())
}

/// The entries of lines, each with what `what` makes of its line, its card group and how many of the line's come
/// before it.
struct OfLines<'a, F> {
    lines: &'a [Line],
    what: F,
}

impl<F: Fn(usize, usize, usize) -> u64 + Sync> Items for OfLines<'_, F> {
    fn parts(&self) -> usize {
        self.lines.len()
    }

    #[inline]
    fn each(&self, parts: Range<usize>, mut use_it: impl FnMut(u64, u64)) {
        for i in parts {
            let (l, mut before) = (&self.lines[i], 0);
            l.groups.each(|g| {
                use_it(key(l.line, g), (self.what)(i, g, before));
                before += 1;
            });
        }
    }
}

/// An entry no line explains.
#[derive(Clone, Copy, Debug)]
struct Other {
    key: u64,
    moves: usize,
    chances: [u8; MAX_MOVES],
}

/// Everything in rising order of its key, the lines' entries and the others: which it is, by its key.
struct Others<'a> {
    list: &'a mut Vec<Other>,
    next: usize,
}

impl Others<'_> {
    /// The next of the others if it comes before `key`.
    fn before(&mut self, key: Option<u64>) -> Option<&mut Other> {
        let o = self.list.get_mut(self.next).filter(|o| key.is_none_or(|k| o.key < k))?;
        self.next += 1;
        Some(o)
    }
}

fn groups_of(tables: &Path) -> io::Result<[usize; 4]> {
    super::super::counts(tables)
}

/// How much memory this program used at most, in bytes (Linux only).
fn most_memory() -> Option<u64> {
    let text = std::fs::read_to_string("/proc/self/status").ok()?;
    let line = text.lines().find_map(|l| l.strip_prefix("VmHWM:"))?;
    line.trim().strip_suffix(" kB")?.parse::<u64>().ok().map(|k| k * 1024)
}

/// Reads the bot's file `old` and writes the same strategy, kept by line, to `new`. `tables`: the folder of its
/// card groups. Returns what it found.
pub fn make(old: &Source, new: &Path, tables: &Path, threads: usize) -> io::Result<Value> {
    let counts = groups_of(tables)?;
    let started = std::time::Instant::now();
    let say = |what: &str| eprintln!("{:6.0} s  {what}", started.elapsed().as_secs_f64());

    say("the first pass over the bot's file: its keys");
    let mut pass = old.open()?;
    let head = pass.head;
    let mut prints = Prints::new(head.n);
    pass.to(head.keys)?;
    for _ in 0..head.n {
        prints.push(pass.key()?);
    }
    drop(pass);
    prints.done();

    say("the walk over its game");
    let mut found = likely_lines(prints, counts, threads);
    let empty = found.empty;
    let lines = &mut found.lines;
    let entries = |lines: &[Line]| lines.iter().map(|l| l.groups.count()).sum::<usize>();
    let place = |l: &Line, i: usize, g: usize| ((i as u64) << 8 | g as u64) << MOVES_BITS | l.moves as u64;
    let line_and_group = |what: u64| ((what >> (8 + MOVES_BITS)) as usize, (what >> MOVES_BITS & 255) as usize);

    say("the second pass: which entries are really there");
    let mut pass = old.open()?;
    if pass.head != head {
        return Err(wrong("the bot's file isn't the same the second time"));
    }
    pass.to(head.keys)?;
    let (mut others, mut not_there, mut twice) = (Vec::new(), Vec::new(), 0usize);
    {
        let other = |key| Other { key, moves: 0, chances: [0; MAX_MOVES] };
        let (mut left, mut last) = (head.n, None);
        let mut next = |pass: &mut Pass| -> io::Result<Option<u64>> {
            if left == 0 {
                return Ok(None);
            }
            left -= 1;
            let k = pass.key()?;
            if last.is_some_and(|l| l >= k) {
                return Err(wrong("the bot's keys aren't in rising order"));
            }
            last = Some(k);
            Ok(last)
        };
        let mut here = next(&mut pass)?;
        let items = OfLines { lines, what: |i: usize, g: usize, _: usize| place(&lines[i], i, g) };
        in_order(&items, entries(lines), threads, |list| {
            for same in list.chunk_by(|a, b| a.0 == b.0) {
                while let Some(k) = here.filter(|&k| k < same[0].0) {
                    others.push(other(k));
                    here = next(&mut pass)?;
                }
                if here == Some(same[0].0) {
                    twice += same.len() - 1;
                    here = next(&mut pass)?;
                } else {
                    not_there.extend(same.iter().map(|s| s.1));
                }
            }
            Ok(())
        })?;
        while let Some(k) = here {
            others.push(other(k));
            here = next(&mut pass)?;
        }
    }
    let unexplained = others.len();
    let guessed = not_there.len();
    for what in not_there.drain(..) {
        let (i, g) = line_and_group(what);
        lines[i].groups.clear(g);
    }

    say("how many moves they have");
    pass.to(head.moves)?;
    let mut others_too = Vec::new();
    {
        let mut rest = Others { list: &mut others, next: 0 };
        let items = OfLines { lines, what: |i: usize, g: usize, _: usize| place(&lines[i], i, g) };
        in_order(&items, entries(lines), threads, |list| {
            for same in list.chunk_by(|a, b| a.0 == b.0) {
                while let Some(o) = rest.before(Some(same[0].0)) {
                    o.moves = pass.byte()?;
                }
                let moves = pass.byte()?;
                let fits = |s: &&(u64, u64)| s.1 & ((1 << MOVES_BITS) - 1) == moves as u64;
                not_there.extend(same.iter().filter(|s| !fits(s)).map(|s| s.1));
                if !same.iter().any(|s| fits(&s)) {
                    others_too.push(Other { key: same[0].0, moves, chances: [0; MAX_MOVES] });
                }
            }
            Ok(())
        })?;
        while let Some(o) = rest.before(None) {
            o.moves = pass.byte()?;
        }
    }
    let other_moves = others_too.len();
    others.append(&mut others_too);
    others.sort_unstable_by_key(|o| o.key);
    for what in not_there {
        let (i, g) = line_and_group(what);
        lines[i].groups.clear(g);
    }
    let walked = lines.len();
    lines.retain(|l| l.groups.count() > 0);

    say("their chances");
    let mut starts = Vec::with_capacity(lines.len());
    let mut records = Vec::new();
    {
        let size = |l: &Line| record_bytes(l.groups.count(), counts[l.street as usize], l.moves as usize);
        records.resize(lines.iter().map(size).sum(), 0u8);
        let mut at = 0;
        for l in lines.iter() {
            starts.push(at as u64);
            let (c, groups) = (l.groups.count(), counts[l.street as usize]);
            records[at] = c as u8;
            let which = &mut records[at + 1..at + 1 + which_bytes(c, groups)];
            if c < groups.div_ceil(8) {
                let mut i = 0;
                l.groups.each(|g| {
                    which[i] = g as u8;
                    i += 1;
                });
            } else {
                let n = which.len();
                which.copy_from_slice(&l.groups.0[..n]);
            }
            at += size(l);
        }
    }
    pass.to(head.blob)?;
    {
        let mut rest = Others { list: &mut others, next: 0 };
        let what = |i: usize, _: usize, before: usize| {
            let l: &Line = &lines[i];
            let first = starts[i] as usize + 1 + which_bytes(records[starts[i] as usize] as usize, counts[l.street as usize]);
            ((first + before * (l.moves as usize - 1)) as u64) << MOVES_BITS | l.moves as u64
        };
        // Where each goes is worked out from the records' first bytes, which stay as they are.
        let firsts: Vec<u64> = (0..lines.len()).map(|i| what(i, 0, 0)).collect();
        let items = OfLines {
            lines,
            what: |i: usize, _: usize, before: usize| firsts[i] + ((before as u64 * (lines[i].moves as u64 - 1)) << MOVES_BITS),
        };
        in_order(&items, entries(lines), threads, |list| {
            for same in list.chunk_by(|a, b| a.0 == b.0) {
                while let Some(o) = rest.before(Some(same[0].0)) {
                    o.chances = pass.chances(o.moves)?;
                }
                let moves = (same[0].1 & ((1 << MOVES_BITS) - 1)) as usize;
                let chances = pass.chances(moves)?;
                if chances.iter().map(|&q| q as u32).sum::<u32>() != 255 {
                    return Err(wrong(format!("the entry of key {} doesn't add up to 255", same[0].0)));
                }
                for s in same {
                    let at = (s.1 >> MOVES_BITS) as usize;
                    records[at..at + moves - 1].copy_from_slice(&chances[..moves - 1]);
                }
            }
            Ok(())
        })?;
        while let Some(o) = rest.before(None) {
            o.chances = pass.chances(o.moves)?;
        }
    }
    if pass.at != head.blob + head.blob_len {
        return Err(wrong("the bot's file has more chances than its entries need"));
    }
    drop(pass);

    say("writing");
    let mut order: Vec<u32> = (0..lines.len() as u32).collect();
    order.sort_unstable_by_key(|&i| lines[i as usize].line);
    if order.windows(2).any(|w| lines[w[0] as usize].line == lines[w[1] as usize].line) {
        return Err(wrong("two betting lines have the same number"));
    }
    if records.len() >= 1 << (40 - KIND_BITS) {
        return Err(wrong("more chances than this format has room for"));
    }
    let next = |at: usize, len: usize| (at + len).next_multiple_of(PAGE);
    let directory = PAGE;
    let index = next(directory, ((1 << FIRST_BITS) + 1) * 4);
    let records_at = next(index, lines.len() * INDEX_BYTES);
    let rest_at = next(records_at, records.len());
    let rest_len = 8 + others.len() * (8 + REST_BYTES);
    let size = rest_at + rest_len;
    let part = new.with_extension("part");
    let mut out = Out { to: BufWriter::with_capacity(4 << 20, File::create(&part)?), at: 0 };
    out.put(MARKER)?;
    let facts = [counts[0], counts[1], counts[2], counts[3], lines.len(), directory, index, records_at, rest_at, records.len(), rest_len, size];
    for x in [head.n, head.trained as usize].iter().chain(&facts) {
        out.put(&(*x as u64).to_le_bytes())?;
    }
    out.pad(directory)?;
    let mut i = 0;
    for first in 0..=1u64 << FIRST_BITS {
        while i < order.len() && lines[order[i] as usize].line >> (64 - FIRST_BITS) < first {
            i += 1;
        }
        out.put(&(i as u32).to_le_bytes())?;
    }
    out.pad(index)?;
    for &i in &order {
        let l = &lines[i as usize];
        out.put(&l.line.to_le_bytes()[..5])?;
        let kind = (l.street as u64) << MOVES_BITS | l.moves as u64;
        out.put(&(starts[i as usize] << KIND_BITS | kind).to_le_bytes()[..5])?;
    }
    out.pad(records_at)?;
    out.put(&records)?;
    out.pad(rest_at)?;
    out.put(&(others.len() as u64).to_le_bytes())?;
    for o in &others {
        out.put(&o.key.to_le_bytes())?;
    }
    for o in &others {
        out.put(&[o.moves as u8])?;
        out.put(&o.chances)?;
    }
    out.to.into_inner().map_err(|e| e.into_error())?.sync_all()?;
    std::fs::rename(&part, new)?;
    say("done");
    let mut by_street = [0usize; 4];
    lines.iter().for_each(|l| by_street[l.street as usize] += 1);
    Ok(json!({
        "entries": head.n,
        "lines": lines.len(),
        "lines_by_street": by_street,
        "entries_of_lines": entries(lines),
        "entries_two_lines_share": twice,
        "rest": others.len(),
        "rest_no_line": unexplained,
        "rest_other_moves": other_moves,
        "lines_walked": walked,
        "lines_asked_with_nothing": empty,
        "wrongly_guessed_entries": guessed,
        "bytes_old": head.size,
        "bytes_new": size,
        "seconds": started.elapsed().as_secs(),
        "most_memory": most_memory(),
    }))
}

struct Out {
    to: BufWriter<File>,
    at: usize,
}

impl Out {
    fn put(&mut self, bytes: &[u8]) -> io::Result<()> {
        self.at += bytes.len();
        self.to.write_all(bytes)
    }

    fn pad(&mut self, to: usize) -> io::Result<()> {
        self.put(&vec![0; to - self.at])
    }
}

/// An entry's chances and moves in one number.
fn packed(chances: &[u8; MAX_MOVES], moves: usize) -> u64 {
    let mut b = [0; 8];
    b[..MAX_MOVES].copy_from_slice(chances);
    b[MAX_MOVES] = moves as u8;
    u64::from_le_bytes(b)
}

/// Everything the new file's lines answer, asked the way the reader asks it.
struct Answers<'a>(&'a Lines);

impl Items for Answers<'_> {
    fn parts(&self) -> usize {
        self.0.counts().0
    }

    fn each(&self, parts: Range<usize>, mut use_it: impl FnMut(u64, u64)) {
        self.0.each_line(parts, |line, street, moves| {
            let mut out = [None; 256];
            let out = &mut out[..self.0.groups[street]];
            self.0.all(line, street, moves, out);
            for (g, s) in out.iter().enumerate() {
                if let Some(s) = s {
                    use_it(key(line, g), packed(s, moves));
                }
            }
        });
    }
}

/// Compares every entry of the bot's file with the new one: the same chances for each, and nothing in the new file
/// that isn't in the old one. An error says where they differ.
pub fn check(old: &Source, new: &Path, threads: usize) -> io::Result<Value> {
    let started = std::time::Instant::now();
    let file = Lines::open(new)?;
    // Its lines that a walk over the bot's game comes to, through lines with entries only.
    let reached = lines(&file, threads).lines.len();
    let (in_index, in_rest) = file.counts();
    let (mut keys, mut moves, mut blob) = (old.open()?, old.open()?, old.open()?);
    let head = keys.head;
    keys.to(head.keys)?;
    moves.to(head.moves)?;
    blob.to(head.blob)?;
    let mut rest = (0..in_rest).map(|i| file.rest(i)).peekable();
    let (mut compared, mut in_lines) = (0usize, 0usize);
    let mut same_as = |key: u64, what: u64, compared: &mut usize| -> io::Result<()> {
        if *compared == head.n {
            return Err(wrong(format!("the new file has an entry for key {key}, after the bot's last one")));
        }
        let k = keys.key()?;
        let m = moves.byte()?;
        let theirs = packed(&blob.chances(m)?, m);
        if (k, theirs) != (key, what) {
            return Err(wrong(format!("entry {compared}: the bot's file has key {k} with {theirs:x}, the new one key {key} with {what:x}")));
        }
        *compared += 1;
        Ok(())
    };
    in_order(&Answers(&file), head.n, threads, |list| {
        for same in list.chunk_by(|a, b| a.0 == b.0) {
            while let Some((key, m, chances)) = rest.next_if(|r| r.0 < same[0].0) {
                same_as(key, packed(&chances, m), &mut compared)?;
            }
            if same.iter().any(|s| s.1 != same[0].1) {
                return Err(wrong(format!("two lines share key {} and don't answer the same", same[0].0)));
            }
            same_as(same[0].0, same[0].1, &mut compared)?;
            in_lines += same.len();
        }
        Ok(())
    })?;
    for (key, m, chances) in rest {
        same_as(key, packed(&chances, m), &mut compared)?;
    }
    if compared != head.n || file.len() != head.n || file.trained != head.trained {
        return Err(wrong(format!("{compared} entries are the same, the bot's file has {}, the new one says {}", head.n, file.len())));
    }
    Ok(json!({
        "entries": head.n,
        "the_same": compared,
        "different": 0,
        "only_in_the_new_file": 0,
        "answers_of_lines": in_lines,
        "in_the_rest": in_rest,
        "lines": in_index,
        "lines_reached_by_a_walk": reached,
        "seconds": started.elapsed().as_secs(),
        "most_memory": most_memory(),
    }))
}

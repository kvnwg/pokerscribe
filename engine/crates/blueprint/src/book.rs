//! A book: other answers before the flop than a strategy file's own (`docs/research/runs/book/README.md`).
//!
//! A table strategy file is gigabytes, its play before the flop a few megabytes. A book holds that part anew, for some or all of the decision
//! points before the flop, and a blueprint that is opened with it ([`crate::ReadRules`], the word `book:PATH`) has these numbers in the place of its
//! own: when it plays, when somebody asks what it would do with every hand, and when a searcher works out what it holds. After the flop nothing changes.
//!
//! Made by `search::book_maker`.

use std::collections::HashMap;
use std::fs;
use std::io::{Error, ErrorKind, Result, Write};
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};

use abstract_game::{Street, TableTree};

use crate::file::quantize;

const MAGIC: &[u8; 8] = b"PSBOOK01";

/// The answers by decision point of one file's tree.
#[derive(Clone, Debug, PartialEq)]
pub struct Book {
    /// The decision points of the tree that it was made for.
    tree: u32,
    /// By bucket, then move, as the file stores them.
    rows: HashMap<u32, Box<[u16]>>,
}

impl Book {
    /// `chances`: by bucket, then move, one row for each bucket before the flop.
    pub fn new(tree: &TableTree, chances: impl IntoIterator<Item = (u32, Vec<f64>)>) -> Book {
        let rows = chances.into_iter().map(|(node, all)| {
            let k = tree.node(node).num_actions();
            let mut row = vec![0u16; all.len()];
            row.chunks_exact_mut(k).zip(all.chunks_exact(k)).for_each(|(to, from)| quantize(from, to));
            (node, row.into_boxed_slice())
        });
        Book { tree: tree.len() as u32, rows: rows.collect() }
    }

    /// The stored numbers of a decision point, all buckets.
    #[inline]
    pub fn rows(&self, node: u32) -> Option<&[u16]> {
        self.rows.get(&node).map(|r| &r[..])
    }

    pub fn len(&self) -> usize {
        self.rows.len()
    }

    pub fn is_empty(&self) -> bool {
        self.rows.is_empty()
    }

    /// Whether it was made for this tree: on another its answers would stand at the wrong places.
    pub fn fits(&self, tree: &TableTree, buckets: u64) -> bool {
        let at = |(&node, row): (&u32, &Box<[u16]>)| {
            (node as usize) < tree.len() && tree.node(node).street == Street::Preflop && row.len() as u64 == buckets * tree.node(node).num_actions() as u64
        };
        self.tree as usize == tree.len() && self.rows.iter().all(at)
    }

    pub fn save(&self, path: &Path) -> Result<()> {
        let mut out = std::io::BufWriter::new(fs::File::create(path)?);
        out.write_all(MAGIC)?;
        out.write_all(&self.tree.to_le_bytes())?;
        out.write_all(&(self.rows.len() as u32).to_le_bytes())?;
        let mut nodes: Vec<&u32> = self.rows.keys().collect();
        nodes.sort_unstable();
        for node in nodes {
            let row = &self.rows[node];
            out.write_all(&node.to_le_bytes())?;
            out.write_all(&(row.len() as u32).to_le_bytes())?;
            row.iter().try_for_each(|q| out.write_all(&q.to_le_bytes()))?;
        }
        out.flush()
    }

    pub fn load(path: &Path) -> Result<Book> {
        let bad = |what: &str| Error::new(ErrorKind::InvalidData, format!("{}: {what}", path.display()));
        let all = fs::read(path).map_err(|e| Error::new(e.kind(), format!("{}: {e}", path.display())))?;
        let mut rest = all.strip_prefix(MAGIC).ok_or_else(|| bad("not a book"))?;
        let mut take = |n: usize| -> Result<&[u8]> {
            if rest.len() < n {
                return Err(bad("it is cut off"));
            }
            let (head, tail) = rest.split_at(n);
            rest = tail;
            Ok(head)
        };
        let four = |b: &[u8]| u32::from_le_bytes([b[0], b[1], b[2], b[3]]);
        let (tree, count) = (four(take(4)?), four(take(4)?));
        let mut rows = HashMap::new();
        for _ in 0..count {
            let (node, n) = (four(take(4)?), four(take(4)?) as usize);
            rows.insert(node, take(2 * n)?.chunks_exact(2).map(|b| u16::from_le_bytes([b[0], b[1]])).collect());
        }
        if !rest.is_empty() {
            return Err(bad("more in it than it says"));
        }
        Ok(Book { tree, rows })
    }
}

/// A book that was opened, as a number: [`crate::ReadRules`] stay a small thing that is copied and compared.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct BookId(u32);

static OPEN: Mutex<Vec<(PathBuf, Arc<Book>)>> = Mutex::new(Vec::new());

impl BookId {
    /// Opens the book at `path`, once in a program: whoever writes it anew while the program runs is not heard.
    pub fn open(path: &Path) -> Result<BookId> {
        let path = fs::canonicalize(path).map_err(|e| Error::new(e.kind(), format!("{}: {e}", path.display())))?;
        let mut open = OPEN.lock().expect("no panics");
        if let Some(at) = open.iter().position(|b| b.0 == path) {
            return Ok(BookId(at as u32));
        }
        let book = Book::load(&path)?;
        open.push((path, Arc::new(book)));
        Ok(BookId(open.len() as u32 - 1))
    }

    pub fn book(self) -> Arc<Book> {
        Arc::clone(&OPEN.lock().expect("no panics")[self.0 as usize].1)
    }

    pub fn path(self) -> PathBuf {
        OPEN.lock().expect("no panics")[self.0 as usize].0.clone()
    }
}

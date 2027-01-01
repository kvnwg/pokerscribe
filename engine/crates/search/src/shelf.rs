//! A shelf of books: one strategy file for each table that somebody practised at, in the place of one file (`docs/research/runs/stack_sizes/README.md`,
//! "One set of notes, many books"). Which book answers is the rule of [`crate::depth`].
//!
//! By name (`search::agents`), `shelf:FILE` stands wherever the name of a strategy file does in a whole bot:
//!
//! ```text
//! shelf:FILE                                                       the plain books
//! over:WORDS@shelf:FILE                                            the thinking on them, each book with a searcher of its own
//! council:shelf:FILE?kinds=GTDR&notes=on&...                       the council on them, with one set of notes
//! both:council:shelf:FILE?WORDS|over:WORDS@shelf:FILE              the whole bot
//! both:hands=posterior@river:council:shelf:FILE?...|over:...       the same, whose council tells the searchers what the others hold
//! ```
//!
//! FILE is a small text file with one book a line, in any order: a table strategy file with its words, with a mend of its own or without.
//!
//! ```text
//! # our books
//! blueprint:{here}/fifty.bps?tables={here}/k200&read=never-all-in+near-all-in+tiny-first&map=1
//! patched:blueprint:{here}/five.bps?tables={here}/k200&read=never-all-in+near-all-in+tiny-first&map=1|{here}/big-raises.patch?from=1.6
//! ```
//!
//! **A book may have thinking words of its own:** `over:WORDS@` before it. Whoever thinks over the shelf then thinks over this book with those, and over the others
//! with the ones in its own name. The plain shelf and the council don't look at them. The book for two players needs it: its tree is so wide that thinking on the
//! flop takes minutes there (`docs/research/runs/two_players/README.md`, section 8).
//!
//! ```text
//! over:streets=river&blind=0.2&known=0.01&menu=six-lean@blueprint:{here}/two.bps?tables={here}/k200&read=never-all-in+near-all-in+tiny-first&map=1
//! ```
//!
//! `{here}` is the folder of the list. How many players and big blinds a book is for stands in its own header, so the list can't say it wrongly. Two books for
//! the same table are refused, and so are books that were trained with different antes.

use std::path::Path;

use nlhe::Chips;

use crate::depth::Table;

pub const PREFIX: &str = "shelf:";

/// A book of the list.
#[derive(Clone, Debug, PartialEq)]
pub struct Book {
    /// Its whole name: `blueprint:...` or `patched:blueprint:...|PATCH`.
    pub name: String,
    /// The words of whoever thinks over it, if it has its own.
    pub thinks: Option<String>,
    pub table: Table,
    pub ante: Chips,
}

impl Book {
    /// The name of the searcher on it, for one who thinks over the shelf with `words`.
    pub fn searcher(&self, words: &str) -> Result<String, String> {
        searcher(self.thinks.as_deref().unwrap_or(words), &self.name)
    }
}

/// A line of the list: the book's thinking words, if it has its own, and its name.
fn own_words(line: &str) -> Result<(Option<&str>, &str), String> {
    match line.strip_prefix(crate::over::PREFIX) {
        Some(rest) => rest.split_once('@').map(|(words, book)| (Some(words), book)).ok_or(format!("{line}: over:WORDS@ and a book")),
        None => Ok((None, line)),
    }
}

/// The lines of a list that lies in the folder `here`.
fn names(text: &str, here: &str) -> Vec<String> {
    text.lines().map(str::trim).filter(|x| !x.is_empty() && !x.starts_with('#')).map(|x| x.replace("{here}", here)).collect()
}

/// A book's strategy file with its words, as they stand after `blueprint:`, and its mend.
pub fn parts(name: &str) -> Result<(&str, Option<&str>), String> {
    let (file, patch) = match name.strip_prefix(crate::patch::PREFIX) {
        Some(rest) => rest.rsplit_once('|').map(|(file, patch)| (file, Some(patch))).ok_or("patched:FILE|PATCH")?,
        None => (name, None),
    };
    let file = file.strip_prefix("blueprint:").ok_or(format!("{name}: a book is blueprint:FILE or patched:blueprint:FILE|PATCH"))?;
    Ok((file, patch))
}

/// The books of the list `path`, with what their headers say.
pub fn read(path: &str) -> Result<Vec<Book>, String> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))?;
    let here = Path::new(path).parent().filter(|x| !x.as_os_str().is_empty()).unwrap_or(Path::new("."));
    let mut books: Vec<Book> = vec![];
    for line in names(&text, &here.display().to_string()) {
        let (thinks, name) = own_words(&line).map_err(|e| format!("{path}: {e}"))?;
        let file = parts(name).map_err(|e| format!("{path}: {e}"))?.0;
        let file = Path::new(file.split('?').next().unwrap_or(file));
        let spec = blueprint::TableBlueprint::spec_of(file).map_err(|e| format!("{path}: {}: {e}", file.display()))?;
        let spec = spec.ok_or(format!("{path}: {}: a book is a table strategy file", file.display()))?;
        let ante = crate::agents::trained_ante(name, file, None)?;
        books.push(Book { table: Table { players: spec.players, blinds: spec.stack_bb }, name: name.into(), thinks: thinks.map(str::to_string), ante });
    }
    checked(path, books)
}

fn checked(path: &str, books: Vec<Book>) -> Result<Vec<Book>, String> {
    let first = books.first().ok_or(format!("{path}: no book is on this shelf"))?;
    if books.iter().any(|b| b.ante != first.ante) {
        return Err(format!("{path}: the books were trained with different antes"));
    }
    for (i, b) in books.iter().enumerate() {
        if books[..i].iter().any(|x| x.table == b.table) {
            return Err(format!("{path}: two books for {} players with {} big blinds", b.table.players, b.table.blinds));
        }
    }
    Ok(books)
}

/// Whether a searcher's name stands on a shelf: `over:WORDS@shelf:FILE`, its words and the file.
pub fn under(name: &str) -> Option<(&str, &str)> {
    let (words, base) = name.strip_prefix(crate::over::PREFIX)?.split_once('@')?;
    Some((words, base.strip_prefix(PREFIX)?))
}

/// The name of the searcher with these words on the book `book`.
pub fn searcher(words: &str, book: &str) -> Result<String, String> {
    // A second file knows one depth and one number of players, and the books of a shelf differ in just these.
    if words.split('&').any(|x| x.starts_with("adviser")) {
        return Err("adviser= is for one file: on a shelf every book would need a second one of its own".into());
    }
    if words.split('&').any(|x| x.starts_with("lean")) {
        return Err("lean= is for one file: on a shelf every book would need files of its own to lean on".into());
    }
    Ok(format!("{}{words}@{book}", crate::over::PREFIX))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_list_has_a_book_a_line() {
        let text = "# ours\n\n blueprint:{here}/a.bps?tables={here}/k&map=1 \npatched:blueprint:b.bps|{here}/m.patch?from=1.6\n";
        let names = names(text, "/shelf");
        assert_eq!(names, ["blueprint:/shelf/a.bps?tables=/shelf/k&map=1", "patched:blueprint:b.bps|/shelf/m.patch?from=1.6"]);
        assert_eq!(parts(&names[0]), Ok(("/shelf/a.bps?tables=/shelf/k&map=1", None)));
        assert_eq!(parts(&names[1]), Ok(("b.bps", Some("/shelf/m.patch?from=1.6"))));
        for wrong in ["a.bps", "over:streets=river@blueprint:a.bps", "patched:blueprint:a.bps", "patched:a.bps|p", "shelf:a", "plcp:a?tables=k"] {
            assert!(parts(wrong).is_err(), "{wrong}");
        }
    }

    #[test]
    fn one_book_for_each_table() {
        let book = |players, blinds, ante| Book { name: "x".into(), thinks: None, table: Table { players, blinds }, ante };
        let why = |books: Vec<Book>| checked("list", books).err().unwrap_or_default();
        assert_eq!(why(vec![book(6, 50, 0), book(6, 100, 0), book(2, 100, 0)]), "");
        assert!(why(vec![]).contains("no book"));
        assert!(why(vec![book(6, 50, 0), book(6, 50, 0)]).contains("two books for 6 players with 50"));
        assert!(why(vec![book(6, 50, 0), book(6, 100, 10)]).contains("antes"));
        assert!(read("/no/such.shelf").unwrap_err().contains("such.shelf"));
    }

    #[test]
    fn a_book_may_have_thinking_words_of_its_own() {
        let book = |line: &str| {
            let (thinks, name) = own_words(line)?;
            parts(name)?;
            Book { name: name.into(), thinks: thinks.map(str::to_string), table: Table { players: 2, blinds: 100 }, ante: 0 }.searcher("streets=turn+river")
        };
        assert_eq!(book("patched:blueprint:a.bps|p").unwrap(), "over:streets=turn+river@patched:blueprint:a.bps|p");
        assert_eq!(book("over:streets=river&known=0.01@blueprint:a.bps?map=1").unwrap(), "over:streets=river&known=0.01@blueprint:a.bps?map=1");
        assert!(["over:streets=river", "over:streets=river@over:streets=river@blueprint:a.bps", "over:streets=river@shelf:a"].iter().all(|x| book(x).is_err()));
        assert!(book("over:streets=river&lean=0.5@blueprint:a.bps").is_err(), "nor may a book's own words have what a shelf can't");
    }

    #[test]
    fn a_searcher_may_stand_on_a_shelf() {
        assert_eq!(under("over:streets=river&known=0.01@shelf:/a/b"), Some(("streets=river&known=0.01", "/a/b")));
        assert_eq!(searcher("streets=river&known=0.01", "patched:blueprint:a.bps|p").unwrap(), "over:streets=river&known=0.01@patched:blueprint:a.bps|p");
        assert!(searcher("streets=river&adviser=b.bps?tables=k", "blueprint:a.bps").is_err(), "a second file knows one depth");
        assert!(searcher("streets=river&lean=0.5", "blueprint:a.bps").is_err(), "nor do files to lean on know more");
        assert!(["over:streets=river@blueprint:a.bps", "shelf:/a/b", "council:shelf:/a/b?salt=1"].iter().all(|x| under(x).is_none()));
    }
}

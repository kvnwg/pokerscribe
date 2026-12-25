//! The recorded hands as the exam's learned types see them (`exam::spot`), row for row the same as
//! `folk read` writes, so that `train/bits.py` can ask both to foretell the same hands.
//!
//!     cargo run --release -p folk --example exam_eyes -- LINES PEOPLE OUT

use std::collections::HashMap;

use folk::read::{write, Eyes};

fn main() -> std::io::Result<()> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let [lines, people, out] = &words[..] else { panic!("LINES PEOPLE OUT") };
    let list = std::fs::read_to_string(people)?;
    let ids: HashMap<&str, u32> = list.lines().enumerate().map(|(i, l)| (l.trim_end_matches('*'), i as u32)).collect();
    let wanted: Vec<bool> = list.lines().map(|l| l.ends_with('*')).collect();
    let mut files: Vec<_> = std::fs::read_dir(lines)?.flatten().map(|f| f.path()).collect();
    files.retain(|f| f.extension().is_some_and(|e| e == "txt"));
    files.sort();
    let texts = files.iter().map(std::fs::read_to_string).collect::<Result<Vec<_>, _>>()?;
    let eyes = Eyes {
        widths: [1, 1],
        look: |view, out| out.push(exam::spot::cell(view) as f32),
        kind: exam::spot::kind_of_hand,
    };
    std::fs::create_dir_all(out)?;
    write(&texts, &ids, &wanted, 1200, &eyes, out.as_ref())
}

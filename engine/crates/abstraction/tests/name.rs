//! A table whose groups stay at home (`Table::name_only`): the folder opens, says which tables it was, and nobody gets an answer about that street.

use std::path::{Path, PathBuf};

use abstraction::{Abstraction, Street, Table};

fn fixtures() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/small")
}

#[test]
fn a_folder_with_the_name_of_a_table_in_its_place() {
    let dir = std::env::temp_dir().join(format!("abstraction-name-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    for x in ["flop.abs", "turn.abs"] {
        std::fs::copy(fixtures().join(x), dir.join(x)).unwrap();
    }
    assert!(Abstraction::load(&dir).is_err(), "neither the river's table nor its name");
    let name = Table::name_only(&fixtures().join("river.abs")).unwrap();
    assert!(name.len() < 4_000);
    std::fs::write(dir.join("river.name"), &name).unwrap();
    let (whole, cut) = (Abstraction::load(&fixtures()).unwrap(), Abstraction::load(&dir).unwrap());
    for street in [Street::Flop, Street::Turn, Street::River] {
        let [a, b] = [&whole, &cut].map(|x| x.table(street).unwrap());
        assert_eq!((a.checksum(), a.header(), a.len(), a.buckets()), (b.checksum(), b.header(), b.len(), b.buckets()));
        assert_eq!((a.is_name_only(), b.is_name_only()), (false, street == Street::River));
    }
    let turn = whole.table(Street::Turn).unwrap();
    assert!((0..turn.len()).all(|i| turn.bucket(i) == cut.table(Street::Turn).unwrap().bucket(i)));
    let river = cut.table(Street::River).unwrap();
    assert!(std::panic::catch_unwind(|| river.bucket(0)).is_err(), "a group from a table that isn't here");
    assert!(std::panic::catch_unwind(|| river.to_bytes()).is_err(), "a table written from its name");
    for at in (0..name.len()).step_by(7) {
        let mut wrong = name.clone();
        wrong[at] ^= 4;
        assert!(Table::from_name(&wrong).is_err(), "byte {at}");
    }
    assert!(Table::from_name(&name[..name.len() - 1]).is_err() && Table::from_name(&[]).is_err());
    std::fs::remove_dir_all(&dir).unwrap();
}

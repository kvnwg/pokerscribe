//! The big arrays are marked for huge pages, only while marking is on, and a solver trains
//! the same either way. A test binary of its own: it turns marking off, which would change
//! what the other tests allocate if they shared its process.

use cfr::{huge_pages, Mccfr, MccfrConfig, Sampling, Solver};
use toygames::Leduc;

fn trained(slots: usize) -> Vec<f64> {
    let mut solver = Mccfr::new(Leduc::new(2), MccfrConfig::new(Sampling::External, 9));
    // Segments 0 to 10 of both arrays, 32 KiB to 32 MiB each (8 bytes a slot).
    solver.reserve(1 << 16, slots);
    solver.run(300);
    solver.regrets()
}

#[test]
fn big_arrays_are_marked_and_the_switch_turns_it_off() {
    assert!(huge_pages::enabled());
    let before = huge_pages::advised_bytes();
    let marked = trained(1 << 22);
    let advised = huge_pages::advised_bytes() - before;
    if cfg!(target_os = "linux") {
        if std::path::Path::new("/sys/kernel/mm/transparent_hugepage").exists() {
            // Segments 6 to 10 of both arrays are 2 to 32 MiB, 124 MiB in all: whole huge
            // pages but for the edges of each.
            assert!(advised >= 40 << 20, "{advised} bytes marked");
            assert_eq!(huge_pages::refused(), 0);
        } else {
            // A kernel without transparent huge pages refuses the mark.
            assert!(huge_pages::refused() > 0);
        }
        assert!(huge_pages::system_setting().is_some() || huge_pages::refused() > 0);
    } else {
        assert_eq!(advised, 0);
    }

    huge_pages::set_enabled(false);
    let off = huge_pages::advised_bytes();
    let plain = trained(1 << 22);
    assert_eq!(
        huge_pages::advised_bytes(),
        off,
        "nothing is marked while off"
    );
    huge_pages::set_enabled(true);

    // One thread and one seed: the same run, page sizes aside.
    assert_eq!(marked, plain);
    assert!(marked.iter().any(|&r| r != 0.0));
}

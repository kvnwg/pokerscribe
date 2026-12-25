//! The big arrays are marked for huge pages, only while marking is on, and a solver trains
//! the same either way. A test binary of its own: it turns marking off, which would change
//! what the other tests allocate if they shared its process.

mod common;

use cfr::{huge_pages, Mccfr, MccfrConfig, Sampling, Solver};
use common::{Averages, Densified};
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

/// The dense arrays get their memory before the first round, and again right after a resume:
/// the numbers and the run are the same, and where the system gives huge pages, the arrays have them.
#[test]
fn written_first_the_run_is_the_same() {
    use cfr::{DenseGroup, DenseLayout};
    // Leduc's own groups with 8M sets no play reaches behind them.
    let make = || Densified::new(Leduc::new(2), Averages::All, &[UNREACHED]);
    let layout: DenseLayout = make().layout();
    let cfg = MccfrConfig::new(Sampling::External, 9)
        .compact(1_000.0)
        .linear(100, 1_000);
    let slots = layout.used_slots();
    let run = |first: bool| {
        let mut s = Mccfr::dense(make(), cfg, layout.clone());
        if first {
            let bytes = s.write_first(3);
            if cfg!(target_os = "linux") {
                // 12 bytes a slot, less the small arrays and the edges of the big ones.
                assert!(bytes > 11 * slots && bytes <= 12 * slots, "{bytes}");
            }
        }
        s.run(300);
        if first {
            s.write_first(1);
        }
        s.run(300);
        (s.regrets(), s.strategy_sums())
    };
    assert!(run(true) == run(false));
    const UNREACHED: DenseGroup = DenseGroup {
        sets: 4 << 20,
        actions: 2,
        player: 0,
        average: true,
    };
}

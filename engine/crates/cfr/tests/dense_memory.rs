//! The dense layout's arrays cover every information set of the game, but the sets play
//! never reaches take no memory: their pages are never written, not by training, linear
//! weighting's discounts, a save, or a resume. One test in a process of its own, since it
//! reads the process's resident memory.

mod common;

use cfr::{DenseGroup, Mccfr, MccfrConfig, Sampling, Solver};
use common::{Averages, Densified, TempDir};
use toygames::Leduc;

/// The resident memory of this process in bytes, where the system says (Linux).
fn resident() -> Option<u64> {
    let status = std::fs::read_to_string("/proc/self/status").ok()?;
    let line = status.lines().find(|l| l.starts_with("VmRSS:"))?;
    Some(line.split_whitespace().nth(1)?.parse::<u64>().ok()? * 1024)
}

#[test]
fn sets_never_reached_take_no_memory() {
    // Leduc's sets, then 16M sets of 2 actions no play reaches, with strategy sums: 128 MB
    // of integer regrets and 256 MB of sums if they were written.
    let unreached = DenseGroup {
        sets: 16 << 20,
        actions: 2,
        player: 0,
        average: true,
    };
    let make = || Densified::new(Leduc::new(2), Averages::FirstRound, &[unreached]);
    let layout = make().layout();
    assert!(layout.slots() > 32 << 20);
    let dir = TempDir::new("dense-memory");
    let float = MccfrConfig::new(Sampling::External, 5).linear(1_000, 40_000);
    for (name, cfg) in [("integers", float.compact(1_000.0)), ("floats", float)] {
        let Some(before) = resident() else {
            eprintln!("no /proc/self/status here: nothing to measure");
            return;
        };
        // Written, the unreached sets take 384 MB (integers) or 512 MB (floats); a pass
        // that writes them adds 260 MB or more. The limit leaves room for the allocator:
        // after a big array is freed, glibc serves arrays under 32 MB from memory it has to
        // zero, 64 MB here for the floats run (its segments of up to 16 MB, both arrays).
        let check = |when: &str| {
            let grown = resident().unwrap().saturating_sub(before);
            eprintln!("{name}, {when}: grown by {} KB", grown >> 10);
            assert!(
                grown < 160 << 20,
                "{name}, {when}: the process grew by {} MB: pages of sets never reached were \
                 written",
                grown >> 20
            );
        };
        let path = dir.file(name);
        let mut solver = Mccfr::dense(make(), cfg, layout.clone());
        // 20 discounts, each walking every slot of both arrays, then a save that reads all.
        solver.run(20_000);
        solver.save(&path).unwrap();
        check("trained and saved");
        let m = solver.memory();
        assert!(
            std::fs::metadata(&path).unwrap().len() as usize > m.regret_bytes + m.strategy_bytes,
            "the checkpoint holds the whole arrays"
        );
        drop(solver);
        // Loaded, then 2 more discounts.
        let mut solver = Mccfr::resume_dense(make(), layout.clone(), &path).unwrap();
        check("resumed");
        solver.run(2_000);
        check("trained after the resume");
    }
}

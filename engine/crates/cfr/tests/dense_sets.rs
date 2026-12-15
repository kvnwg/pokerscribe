//! `Mccfr::for_each_dense_set`, the read the streamed strategy file is written from (part 9 of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`): every set of a range of the dense
//! layout's groups, reached or not, in layout order, with the numbers `for_each_set` gives.

mod common;

use cfr::{DenseGroup, Mccfr, MccfrConfig, Sampling, Solver};
use common::{numbers, Averages, Densified};
use toygames::Leduc;

/// Leduc with the later rounds keeping no sums, and two groups no play reaches (one keeping
/// sums, one not), trained with integer regrets so the regrets go through the store's scale.
fn solver() -> Mccfr<Densified<Leduc>> {
    let extra = [
        DenseGroup {
            sets: 7,
            actions: 3,
            player: 0,
            average: true,
        },
        DenseGroup {
            sets: 5,
            actions: 2,
            player: 1,
            average: false,
        },
    ];
    let game = Densified::new(Leduc::new(2), Averages::FirstRound, &extra);
    let layout = game.layout();
    let cfg = MccfrConfig::new(Sampling::External, 5)
        .compact(1_000.0)
        .linear(100, 2_000);
    let mut solver = Mccfr::dense(game, cfg, layout);
    solver.run(2_000);
    solver
}

type Set = (u64, Vec<u64>, Vec<u64>);

fn read(solver: &Mccfr<Densified<Leduc>>, groups: std::ops::Range<usize>) -> Vec<Set> {
    let mut out = Vec::new();
    solver.for_each_dense_set(groups, |key, r, s| {
        let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<u64>>();
        out.push((key, bits(r), bits(s)));
    });
    out
}

#[test]
fn every_set_of_the_groups_in_layout_order_with_its_numbers() {
    let solver = solver();
    let layout = solver.dense_layout().unwrap().clone();
    let groups = layout.groups();
    let all = read(&solver, 0..groups);
    // Every set once, group after group, member after member.
    let order: Vec<u64> = (0..groups)
        .flat_map(|g| (0..layout.group(g).sets).map(move |m| (g, m)))
        .map(|(g, m)| layout.key(g, m))
        .collect();
    assert_eq!(all.iter().map(|s| s.0).collect::<Vec<_>>(), order);
    assert_eq!(all.len() as u64, layout.info_sets());
    // The numbers `for_each_set` gives where it lists the set, zeros where it doesn't (a set
    // never reached); sums only where the group keeps them.
    let listed = numbers(&solver);
    let (mut seen, mut unseen) = (0, 0);
    for (key, r, s) in &all {
        let g = (key % groups as u64) as usize;
        let group = layout.group(g);
        assert_eq!(r.len(), group.actions);
        assert_eq!(s.len(), if group.average { group.actions } else { 0 });
        match listed.get(key) {
            Some((lr, ls)) => {
                seen += 1;
                assert_eq!((r, s), (lr, ls), "{key:#x}");
            }
            None => {
                unseen += 1;
                assert!(
                    r.iter().chain(s).all(|&x| f64::from_bits(x) == 0.0),
                    "{key:#x} is listed nowhere but has numbers"
                );
            }
        }
    }
    assert_eq!(seen, listed.len(), "every listed set is visited");
    // The two extra groups at least (12 sets) were never reached.
    assert!(unseen >= 12, "{unseen}");
    // Some later-round sets keep no sums and have regrets, some first-round sets have sums.
    assert!(all
        .iter()
        .any(|(_, r, s)| s.is_empty() && r.iter().any(|&x| x != 0)));
    assert!(all.iter().any(|(_, _, s)| s.iter().any(|&x| x != 0)));
    // Ranges read in turn, an empty one among them, read the same sets in the same order.
    let mut pieces = Vec::new();
    for range in [0..1, 1..4, 4..4, 4..groups - 1, groups - 1..groups] {
        pieces.extend(read(&solver, range));
    }
    assert_eq!(pieces, all);
}

#[test]
#[should_panic(expected = "this solver has the index")]
fn the_index_is_refused() {
    let mut solver = Mccfr::new(Leduc::new(2), MccfrConfig::new(Sampling::External, 5));
    solver.run(10);
    solver.for_each_dense_set(0..1, |_, _, _| {});
}

#[test]
#[should_panic(expected = "of a dense layout of")]
fn groups_outside_the_layout_are_refused() {
    let solver = solver();
    let groups = solver.dense_layout().unwrap().groups();
    solver.for_each_dense_set(0..groups + 1, |_, _, _| {});
}

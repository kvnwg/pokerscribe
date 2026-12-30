//! Part 2 (E4a, group ids for shared postflop) of
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`: the contract. Gated until part 2 lands;
//! part 2 removes the gate and every test here passes unchanged.
//!
//! - Labels, checked without calling `menu::offer` or `action_labels`: at hand-built states,
//!   against masks written out by hand (sizes in the list's own order, a size below the
//!   minimum raise merged onto it, a pot bet that is all in merged with `a`, the all-in bit
//!   with and without `a`, a seat's opens); and at every decision point of the trees below,
//!   against an oracle that works out where each size of the list in force lands from the
//!   state alone (review finding 2 of #242).
//! - Two concrete preflop lines of one class (the same seats in, last raiser and band, other
//!   open sizes) share their flop and what follows; a line in another band does not.
//! - The rule, checked independently here by walking the tree with the real state: preflop
//!   decision points are groups of one; a line's first decision after the flop is grouped by
//!   its class (seats in, last preflop raiser, stack-to-pot band) with its seat, street and
//!   labels; every later one by its parent's group and the label of the action taken there,
//!   with its seat, street and labels. Different keys are different groups, groups are
//!   numbered in the order of their first member, and the build is the same every time.
//! - Sizes: six-lean shared by 13 bands has the counter's preflop and classes and at least its
//!   estimate after the flop (the estimate counts each class's largest member; labels that
//!   differ between members split groups, so the true count can only be larger). Part 2's PR
//!   reports the counts; more than 10% over the estimate on design B goes to Kevin (memory).
//! - Pinned: the exact counts and fingerprints of three maps here (and six-lean's and design
//!   B's at full size) are constants part 2 fills in from its build, its one edit to this
//!   file, with the reasons each street exceeds the estimate in its PR; from then on any
//!   change to the labels or the rule that moves a group shows.

use std::collections::HashMap;

use abstract_game::{
    action_labels, preflop_class, raises_this_street, table_root, ActionLabel, Bucketer, Card,
    Chips, GroupMap, Limp, Menus, ShareClass, ShareError, ShareSpec, Size, Street, TableGame,
    TableMenus, TableNext, NO_RAISER,
};
use nlhe::{Action, State};

/// The 169 starting hands, one bucket a street after: the groups don't depend on buckets.
#[derive(Clone, Copy, Debug)]
struct One;

impl Bucketer for One {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop {
            169
        } else {
            1
        }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            preflop_class(hole) as u64
        } else {
            0
        }
    }
}

fn lean(players: usize, stack_bb: u32) -> (TableGame<One>, TableMenus) {
    let menus = TableMenus::by_name("six-lean").unwrap();
    let g = TableGame::new(players, stack_bb, &menus, One, 1 << 30).unwrap();
    (g, menus)
}

/// The labels the rule gives `actions` (the tree's, in order) at `state`, worked out from the
/// state and the menu's lists alone: where each size of the list in force lands, rounded and
/// clamped into the legal raises as the abstract game's menus document it. Checks itself
/// against the tree: every raise of the tree is some size's landing, and every landing is a
/// raise of the tree.
fn expected_labels(menus: &TableMenus, state: &State, actions: &[Action]) -> Vec<ActionLabel> {
    let seat = state.current_player().expect("a decision");
    let street = state.street();
    let raises = raises_this_street(state);
    let in_hand = (0..state.num_players())
        .filter(|&s| !state.is_folded(s))
        .count();
    let sizes: &[Size] = match &menus.opens[seat] {
        Some(opens) if street == Street::Preflop && raises == 0 => opens,
        _ => menus.sizes(street, raises, in_hand),
    };
    let legal = state.legal_actions();
    let landing: Vec<Option<Chips>> = sizes
        .iter()
        .map(|&size| {
            let r = legal.raise?;
            let max_bet = state.max_bet();
            let pot_after_call = (state.pot() + max_bet - state.bets()[seat]) as f64;
            let target = match size {
                Size::Pot(share) => max_bet as f64 + share * pot_after_call,
                Size::Times(_) | Size::Iso(..) if max_bet == 0 => return None,
                Size::Times(times) => times * max_bet as f64,
                Size::Iso(times, per) => {
                    (times + per * abstract_game::isolated_limpers(state) as f64) * max_bet as f64
                }
                Size::AllIn => r.max_to as f64,
                Size::MinRaise => r.min_to as f64,
            };
            Some(target.round().clamp(r.min_to as f64, r.max_to as f64) as Chips)
        })
        .collect();
    for to in landing.iter().flatten() {
        assert!(
            actions.contains(&Action::RaiseTo(*to)),
            "the oracle lands a size on {to}, which the tree does not offer: {actions:?}"
        );
    }
    actions
        .iter()
        .map(|a| match *a {
            Action::Fold => ActionLabel::Fold,
            Action::Check => ActionLabel::Check,
            Action::Call => ActionLabel::Call,
            Action::RaiseTo(to) => {
                let mut mask = 0u64;
                for (i, l) in landing.iter().enumerate() {
                    if *l == Some(to) {
                        mask |= 1 << i;
                    }
                }
                assert_ne!(mask, 0, "the tree raises to {to}, which no size lands on");
                if to == legal.raise.expect("a raise").max_to {
                    mask |= ActionLabel::ALL_IN;
                }
                ActionLabel::Raise(mask)
            }
        })
        .collect()
}

/// What decides a decision point's group under the rule.
#[derive(Clone, Debug, PartialEq, Eq, Hash)]
enum Key {
    Alone(u32),
    Root(ShareClass, u8, usize, Vec<ActionLabel>),
    Child(u32, ActionLabel, u8, usize, Vec<ActionLabel>),
}

/// Every decision point's key under the rule, found by walking the tree with the real state.
fn keys(g: &TableGame<One>, menus: &TableMenus, spec: &ShareSpec, map: &GroupMap) -> Vec<Key> {
    let tree = g.tree();
    let mut out: Vec<Option<Key>> = vec![None; tree.len()];
    // (node, state, parent (node, label), last preflop raiser)
    let mut stack: Vec<(u32, State, Option<(u32, ActionLabel)>, u8)> = vec![(
        0,
        table_root(g.players(), g.stack_bb()).unwrap(),
        None,
        NO_RAISER,
    )];
    let mut labels = Vec::new();
    while let Some((id, state, parent, raiser)) = stack.pop() {
        let node = tree.node(id);
        labels.clear();
        action_labels(menus, &state, &mut labels);
        let actions: Vec<Action> = tree.actions(id).collect();
        assert_eq!(
            labels,
            expected_labels(menus, &state, &actions),
            "node {id}"
        );
        let mut distinct = labels.clone();
        distinct.sort();
        distinct.dedup();
        assert_eq!(distinct.len(), labels.len(), "node {id}: labels differ");
        let street = node.street.index();
        let key = if node.street == Street::Preflop {
            Key::Alone(id)
        } else {
            match parent {
                Some((p, label)) if tree.node(p).street != Street::Preflop => {
                    Key::Child(map.group_of(p), label, node.player, street, labels.clone())
                }
                _ => {
                    let in_hand = (0..g.players())
                        .filter(|&s| !state.is_folded(s))
                        .fold(0u8, |m, s| m | 1 << s);
                    let class = ShareClass {
                        in_hand,
                        last_raiser: raiser,
                        band: spec.band(&state),
                    };
                    Key::Root(class, node.player, street, labels.clone())
                }
            }
        };
        out[id as usize] = Some(key);
        for (i, a) in actions.iter().enumerate() {
            if let TableNext::Node(next) = tree.next(id, i) {
                let mut s = state.clone();
                s.apply(*a).unwrap();
                let r = if node.street == Street::Preflop && matches!(a, Action::RaiseTo(_)) {
                    node.player
                } else {
                    raiser
                };
                stack.push((next, s, Some((id, labels[i])), r));
            }
        }
    }
    out.into_iter()
        .map(|k| k.expect("every node reached"))
        .collect()
}

fn check_rule(players: usize, stack_bb: u32, spec: &ShareSpec) -> GroupMap {
    let (g, menus) = lean(players, stack_bb);
    let root = table_root(players, stack_bb).unwrap();
    let map = GroupMap::build(g.tree(), &root, &menus, spec).unwrap();
    assert_eq!(map.nodes(), g.tree().len());
    let again = GroupMap::build(g.tree(), &root, &menus, spec).unwrap();
    assert_eq!(map, again, "the same every time");
    assert_eq!(map.spec(), Some(spec));
    let keys = keys(&g, &menus, spec, &map);
    let mut group_of_key: HashMap<&Key, u32> = HashMap::new();
    let mut key_of_group: HashMap<u32, &Key> = HashMap::new();
    let mut seen = 0u32;
    for (id, key) in keys.iter().enumerate() {
        let group = map.group_of(id as u32);
        // Numbered by first member.
        if group == seen {
            seen += 1;
        }
        assert!(
            group < seen,
            "node {id}: group {group} before its first member"
        );
        assert_eq!(
            *group_of_key.entry(key).or_insert(group),
            group,
            "node {id}"
        );
        assert_eq!(*key_of_group.entry(group).or_insert(key), key, "node {id}");
        if matches!(key, Key::Alone(_)) {
            assert_eq!(map.shape(group).members, 1);
        }
    }
    assert_eq!(seen as usize, map.len());
    let classes: std::collections::HashSet<_> = keys
        .iter()
        .filter_map(|k| match k {
            Key::Root(c, ..) => Some(*c),
            _ => None,
        })
        .collect();
    assert_eq!(map.classes(), classes.len());
    map
}

#[test]
fn groups_follow_the_rule_at_three_seats() {
    for spec in [ShareSpec::spr13(), ShareSpec::spr6()] {
        let map = check_rule(3, 20, &spec);
        assert!(map.len() < lean(3, 20).0.tree().len());
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn groups_follow_the_rule_at_six_seats() {
    let fine = check_rule(6, 20, &ShareSpec::spr13());
    let coarse = check_rule(6, 20, &ShareSpec::spr6());
    assert!(coarse.len() <= fine.len());
    assert!(coarse.classes() <= fine.classes());
}

#[test]
fn a_shared_game_has_its_groups_and_a_tree_that_forgets_the_raiser_is_refused() {
    let (g, _) = lean(3, 20);
    let n = g.tree().len();
    let shared = g.shared(&ShareSpec::spr13()).unwrap();
    assert_eq!(shared.tree().len(), n, "the full tree");
    let map = shared.group_map().unwrap().clone();
    assert_eq!(shared.groups(), map.len());
    assert_eq!(shared.stored_size(), map.size());
    // The merged limp lines of an unshared game meet whoever raised last, which the groups must
    // know, so its tree has no map. Asked for sharing, a game makes the tree that has one
    // (`shared_limps.rs`).
    let mut menus = TableMenus::by_name("six-mwi").unwrap();
    menus.limp = Limp::Merged;
    let merged = TableGame::new(4, 30, &menus, One, 1 << 30).unwrap();
    let root = table_root(4, 30).unwrap();
    assert_eq!(
        GroupMap::build(merged.tree(), &root, &menus, &ShareSpec::spr13()).err(),
        Some(ShareError::Merged)
    );
    assert!(merged.shared(&ShareSpec::spr13()).is_ok());
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn six_lean_shared_by_13_bands_has_at_least_the_counter_s_groups() {
    let (g, _) = lean(6, 100);
    let shared = g.shared(&ShareSpec::spr13()).unwrap();
    let size = shared.stored_size();
    let map = shared.group_map().unwrap();
    eprintln!(
        "six-lean spr13: groups {:?} (estimate [38836, 118392, 599820, 1682026]), classes {}",
        size.decisions,
        map.classes()
    );
    assert_eq!(size.decisions[0], 38_836);
    assert_eq!(map.classes(), 574);
    for (street, estimate) in [(1, 118_392), (2, 599_820), (3, 1_682_026)] {
        assert!(size.decisions[street] >= estimate, "street {street}");
    }
    PINNED_LEAN_6_100_SPR13
        .expect("part 2 pins six-lean's exact spr13 counts and fingerprint here")
        .check(&shared, "six-lean, 6 seats, 100 bb, spr13");
}

/// Design B's full tree (149.6 million decision points, about 6 GB with its group map): set
/// `BP2_FULL_B=1`, or it does nothing and passes (the nightly job's runners are too small).
#[test]
#[ignore = "design B's full tree, about 6 GB: set BP2_FULL_B=1"]
fn design_b_shared_by_13_bands_has_at_least_the_counter_s_groups() {
    if std::env::var_os("BP2_FULL_B").is_none() {
        eprintln!("BP2_FULL_B is not set: nothing to check");
        return;
    }
    let menus = TableMenus::by_name("six-bp2-b").unwrap();
    let g = TableGame::new(6, 100, &menus, One, 1 << 30).unwrap();
    let shared = g.shared(&ShareSpec::spr13()).unwrap();
    let size = shared.stored_size();
    let map = shared.group_map().unwrap();
    eprintln!(
        "six-bp2-b spr13: groups {:?} (estimate [1119024, 381048, 3281696, 11138870]), \
         classes {}",
        size.decisions,
        map.classes()
    );
    assert_eq!(size.decisions[0], 1_119_024);
    assert_eq!(map.classes(), 1_673);
    for (street, estimate) in [(1, 381_048), (2, 3_281_696), (3, 11_138_870)] {
        assert!(size.decisions[street] >= estimate, "street {street}");
    }
    PINNED_B_6_100_SPR13
        .expect("part 2 pins design B's exact spr13 counts and fingerprint here")
        .check(&shared, "six-bp2-b, 6 seats, 100 bb, spr13");
}

/// A map's exact size, classes and fingerprint, as part 2's build gives them.
#[derive(Clone, Copy, Debug)]
struct Pinned {
    groups: [u128; 4],
    classes: usize,
    fingerprint: u64,
}

impl Pinned {
    fn check<B: Bucketer>(&self, shared: &TableGame<B>, what: &str) {
        let map = shared.group_map().expect("a shared game");
        assert_eq!(
            shared.stored_size().decisions,
            self.groups,
            "{what}: groups by street"
        );
        assert_eq!(map.classes(), self.classes, "{what}: classes");
        assert_eq!(map.fingerprint(), self.fingerprint, "{what}: fingerprint");
    }
}

// Part 2 fills these in from its build (review finding 2 of #242): the one edit it makes to
// this file, with each street's excess over the counter's estimate explained in its PR.
// Until then the tests that read them fail.

/// six-lean, 3 seats, 20 bb: spr13, then spr6. One map for both: at 20 bb the classes the six
/// bands merge (spr13's bands 0 and 1) always differ in their labels (every bet all in, or
/// not), so merging them merges no group.
const PINNED_LEAN_3_20: [Option<Pinned>; 2] = [
    Some(Pinned {
        groups: [96, 376, 1_144, 2_672],
        classes: 21,
        fingerprint: 0x4c02_b805_8f27_ec22,
    }),
    Some(Pinned {
        groups: [96, 376, 1_144, 2_672],
        classes: 15,
        fingerprint: 0x4c02_b805_8f27_ec22,
    }),
];
/// six-lean, 6 seats, 100 bb, spr13 (the counter's estimate is [38,836, 118,392, 599,820,
/// 1,682,026], 574 classes).
const PINNED_LEAN_6_100_SPR13: Option<Pinned> = Some(Pinned {
    groups: [38_836, 118_580, 604_556, 1_695_890],
    classes: 574,
    fingerprint: 0xdfc8_0f68_402a_958a,
});
/// Design B, 6 seats, 100 bb, spr13 (estimate [1,119,024, 381,048, 3,281,696, 11,138,870],
/// 1,673 classes); pinned from part 2's build of design B with its menu made from `BP2_B`'s
/// text by hand (part 1's name was not merged yet; that menu had the counter's decision
/// points and actions on every street). A run with `BP2_FULL_B=1` checks it.
const PINNED_B_6_100_SPR13: Option<Pinned> = Some(Pinned {
    groups: [1_119_024, 381_768, 3_433_254, 11_611_192],
    classes: 1_673,
    fingerprint: 0x0844_7938_eae9_59ed,
});

#[test]
fn three_seat_maps_are_pinned() {
    for (spec, pinned) in [ShareSpec::spr13(), ShareSpec::spr6()]
        .into_iter()
        .zip(PINNED_LEAN_3_20)
    {
        let shared = lean(3, 20).0.shared(&spec).unwrap();
        pinned
            .expect("part 2 pins six-lean's exact 3-seat counts and fingerprints here")
            .check(
                &shared,
                &format!("six-lean, 3 seats, 20 bb, {} bands", spec.bands()),
            );
    }
}

/// A heads-up menu at a table, every street's lists as given, nobody limping.
fn menus_of(streets: [Vec<Vec<Size>>; 4]) -> TableMenus {
    TableMenus::from_menus(&Menus {
        streets,
        limp: false,
    })
}

/// The state after `line` from a table of `players` seats of `stack_bb` (button 0, blinds 50
/// and 100).
fn after(players: usize, stack_bb: u32, line: &[Action]) -> State {
    let mut state = table_root(players, stack_bb).unwrap();
    for &a in line {
        state.apply(a).unwrap();
    }
    state
}

/// A hand-built state: the line to it, the actions the menu offers there and their labels,
/// all written out by hand.
struct Case {
    what: &'static str,
    menus: TableMenus,
    players: usize,
    stack_bb: u32,
    line: Vec<Action>,
    actions: Vec<Action>,
    labels: Vec<ActionLabel>,
}

fn cases() -> Vec<Case> {
    use Action::{Call, Check, Fold, RaiseTo};
    use ActionLabel as L;
    use ActionLabel::Raise;
    use Size::{AllIn, MinRaise, Pot, Times};
    const A: u64 = ActionLabel::ALL_IN;
    // Heads-up (the button is the small blind): an open to 4 big blinds, all in over it;
    // on the flop the list is [pot, half pot, 2x, a] (out of order, and 2x offers nothing
    // with no bet), facing a bet [min raise, 1.5x, a]; the turn a pot bet and no all in; no
    // raise on the river.
    let m = || {
        menus_of([
            vec![vec![Times(4.0)], vec![AllIn]],
            vec![
                vec![Pot(1.0), Pot(0.5), Times(2.0), AllIn],
                vec![MinRaise, Times(1.5), AllIn],
            ],
            vec![vec![Pot(1.0)]],
            vec![],
        ])
    };
    let to_flop = vec![RaiseTo(400), Call];
    let mut out = vec![
        Case {
            what: "the open: the list's one size",
            menus: m(),
            players: 2,
            stack_bb: 20,
            line: vec![],
            actions: vec![Fold, RaiseTo(400)],
            labels: vec![L::Fold, Raise(0b1)],
        },
        Case {
            what: "over the open: all in only, the size's bit and the all-in bit",
            menus: m(),
            players: 2,
            stack_bb: 20,
            line: vec![RaiseTo(400)],
            actions: vec![Fold, Call, RaiseTo(2000)],
            labels: vec![L::Fold, L::Call, Raise(0b1 | A)],
        },
        Case {
            what: "the flop: bits in the list's order (half pot is bit 1), 2x sets none",
            menus: m(),
            players: 2,
            stack_bb: 20,
            line: to_flop.clone(),
            actions: vec![Check, RaiseTo(400), RaiseTo(800), RaiseTo(1600)],
            labels: vec![L::Check, Raise(0b0010), Raise(0b0001), Raise(0b1000 | A)],
        },
        Case {
            what: "facing a bet: 1.5x is below the minimum raise and merges onto it",
            menus: m(),
            players: 2,
            stack_bb: 20,
            line: [to_flop.as_slice(), &[RaiseTo(400)]].concat(),
            actions: vec![Fold, Call, RaiseTo(800), RaiseTo(1600)],
            labels: vec![L::Fold, L::Call, Raise(0b011), Raise(0b100 | A)],
        },
        Case {
            what: "a pot bet that is all in for these stacks merges with a",
            menus: m(),
            players: 2,
            stack_bb: 10,
            line: to_flop.clone(),
            actions: vec![Check, RaiseTo(400), RaiseTo(600)],
            labels: vec![L::Check, Raise(0b0010), Raise(0b1001 | A)],
        },
        Case {
            what: "the turn's pot bet with chips behind",
            menus: m(),
            players: 2,
            stack_bb: 40,
            line: [to_flop.as_slice(), &[RaiseTo(400), Call]].concat(),
            actions: vec![Check, RaiseTo(1600)],
            labels: vec![L::Check, Raise(0b1)],
        },
        Case {
            what: "the same pot bet all in, in a list without a: the all-in bit keeps it apart",
            menus: m(),
            players: 2,
            stack_bb: 20,
            line: [to_flop.as_slice(), &[RaiseTo(400), Call]].concat(),
            actions: vec![Check, RaiseTo(1200)],
            labels: vec![L::Check, Raise(0b1 | A)],
        },
    ];
    // Three seats: the button's own opens [2x, 3x] instead of the list's [2.5x]; the small
    // blind, with no opens of its own, the list's.
    let mut opens = menus_of([
        vec![vec![Times(2.5)], vec![AllIn]],
        vec![vec![Pot(0.5), AllIn]],
        vec![vec![AllIn]],
        vec![vec![AllIn]],
    ]);
    opens.opens[0] = Some(vec![Times(3.0), Times(2.0)]);
    out.push(Case {
        what: "a seat's opens: bits in its opens' order",
        menus: opens.clone(),
        players: 3,
        stack_bb: 100,
        line: vec![],
        actions: vec![Fold, RaiseTo(200), RaiseTo(300)],
        labels: vec![L::Fold, Raise(0b10), Raise(0b01)],
    });
    out.push(Case {
        what: "a seat without opens: the list",
        menus: opens,
        players: 3,
        stack_bb: 100,
        line: vec![Fold],
        actions: vec![Fold, RaiseTo(250)],
        labels: vec![L::Fold, Raise(0b1)],
    });
    out
}

#[test]
fn hand_built_states_offer_what_the_cases_say() {
    // The cases' lines and actions against the menus (this runs before part 2: it checks the
    // cases, not the labels).
    for c in cases() {
        let state = after(c.players, c.stack_bb, &c.line);
        let mut actions = Vec::new();
        c.menus.actions(&state, &mut actions);
        assert_eq!(actions, c.actions, "{}", c.what);
        assert_eq!(
            expected_labels(&c.menus, &state, &actions),
            c.labels,
            "{}: the oracle",
            c.what
        );
    }
}

#[test]
fn labels_at_hand_built_states() {
    for c in cases() {
        let state = after(c.players, c.stack_bb, &c.line);
        let mut labels = Vec::new();
        action_labels(&c.menus, &state, &mut labels);
        assert_eq!(labels, c.labels, "{}", c.what);
    }
}

/// The decision point `line` reaches from the root of `g`'s tree.
fn follow<B: Bucketer>(g: &TableGame<B>, line: &[Action]) -> u32 {
    let tree = g.tree();
    let mut id = 0;
    for a in line {
        let i = tree
            .actions(id)
            .position(|x| x == *a)
            .unwrap_or_else(|| panic!("{a:?} is not offered at node {id}"));
        match tree.next(id, i) {
            TableNext::Node(next) => id = next,
            TableNext::End(_) => panic!("{line:?} ends the hand"),
        }
    }
    id
}

#[test]
fn two_preflop_lines_of_one_class_share_their_flop() {
    use Action::{Call, Check, Fold, RaiseTo};
    use Size::{AllIn, Pot, Times};
    // Opens of 2x, 2.2x and 3x at 100 bb, three seats; the button opens, the small blind
    // folds and the big blind calls. Behind 98 bb against a pot of 4.5 bb (2x) and 97.8
    // against 4.9 (2.2x) are both between 16 and 22 (band 10 of spr13); 97 against 6.5 (3x)
    // is between 11 and 16 (band 9).
    let menus = menus_of([
        vec![vec![Times(2.0), Times(2.2), Times(3.0), AllIn], vec![AllIn]],
        vec![vec![Pot(0.5), AllIn], vec![AllIn]],
        vec![vec![Pot(1.0), AllIn], vec![AllIn]],
        vec![vec![AllIn]],
    ]);
    let spec = ShareSpec::spr13();
    let g = TableGame::new(3, 100, &menus, One, 1 << 24).unwrap();
    let line = |open: Chips| vec![RaiseTo(open), Fold, Call];
    let band = |open: Chips| spec.band(&after(3, 100, &line(open)));
    assert_eq!((band(200), band(220), band(300)), (10, 10, 9));
    let flop = |open: Chips| follow(&g, &line(open));
    let checked = |open: Chips| follow(&g, &[line(open).as_slice(), &[Check]].concat());
    let turn = |open: Chips| follow(&g, &[line(open).as_slice(), &[Check, Check]].concat());
    let (a, b, c) = (flop(200), flop(220), flop(300));
    assert!(a != b && b != c, "three flop starts");
    let (checked_a, checked_b) = (checked(200), checked(220));
    let (turn_a, turn_b, turn_c) = (turn(200), turn(220), turn(300));
    // Another last raiser (the small blind opens, the button folded first), and three in.
    let sb = follow(&g, &[Fold, RaiseTo(200), Call]);
    let three = follow(&g, &[RaiseTo(200), Call, Call]);
    let preflop: Vec<u32> = [vec![], vec![RaiseTo(200)], vec![RaiseTo(220)]]
        .iter()
        .map(|l| follow(&g, l))
        .collect();
    let shared = g.shared(&spec).unwrap();
    let group = |node: u32| shared.group_of(node);
    assert_eq!(group(a), group(b), "one class: one flop group");
    assert_eq!(group(checked_a), group(checked_b), "and below it");
    assert_eq!(group(turn_a), group(turn_b), "and on the turn");
    assert_ne!(group(a), group(c), "another band: another group");
    assert_ne!(group(turn_a), group(turn_c));
    assert_ne!(group(sb), group(a), "another last raiser: another class");
    assert_ne!(group(three), group(a), "three in: another class");
    // Preflop decision points stay alone.
    for id in preflop {
        assert_eq!(shared.group_shape(group(id)).members, 1, "node {id}");
    }
}

#[test]
#[cfg_attr(
    debug_assertions,
    ignore = "slow without optimizations: run with --release"
)]
fn the_oracle_agrees_with_the_trees() {
    // `expected_labels` at every decision point of six-lean's trees and of design B's menu at
    // three seats (it checks itself against the tree's raises): this runs before part 2 and
    // checks the oracle, not the labels.
    let mut b = TableMenus::by_name("six-lean").unwrap();
    if let Ok(parsed) = abstract_game::parse_table_menus(abstract_game::menu_spec::BP2_B) {
        b = parsed;
    }
    for (menus, players, stack_bb) in [
        (TableMenus::by_name("six-lean").unwrap(), 3, 20),
        (TableMenus::by_name("six-lean").unwrap(), 6, 20),
        (TableMenus::by_name("six-lean").unwrap(), 3, 100),
        (b, 3, 40),
    ] {
        let g = TableGame::new(players, stack_bb, &menus, One, 1 << 30).unwrap();
        let tree = g.tree();
        let mut stack = vec![(0u32, table_root(players, stack_bb).unwrap())];
        let mut seen = 0usize;
        while let Some((id, state)) = stack.pop() {
            let actions: Vec<Action> = tree.actions(id).collect();
            let labels = expected_labels(&menus, &state, &actions);
            let mut distinct = labels.clone();
            distinct.sort();
            distinct.dedup();
            assert_eq!(distinct.len(), labels.len(), "node {id}: labels differ");
            seen += 1;
            for (i, a) in actions.iter().enumerate() {
                if let TableNext::Node(next) = tree.next(id, i) {
                    let mut s = state.clone();
                    s.apply(*a).unwrap();
                    stack.push((next, s));
                }
            }
        }
        assert_eq!(seen, tree.len(), "every decision point once");
    }
}

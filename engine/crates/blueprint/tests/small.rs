//! Strategy files in the small form (`blueprint::small`): every number of the ordinary file and nothing more, the
//! same play bit for bit, the ordinary file again byte for byte, and a clear refusal where a program needs every
//! number in one array.

mod common;

use std::path::{Path, PathBuf};
use std::process::Command;

use abstract_game::{Bucketer, Card, Menus, Street};
use blueprint::small::make::{check, check_with, cut, layout_of, look, make, make_with, undo};
use blueprint::small::MOST_MOVES;
use blueprint::spec::ShareRule;
use blueprint::{
    build_table_game, quantize, Blueprint, FileGame, Header, Layout, Load, OpenFile, StrategyFile, TableBlueprint,
    TableSpec, Training,
};
use cfr::Rng;
use common::{deal, game, real_hand, real_table, table, table_trained, trained};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, State};

/// Only the counts matter here: more than 256 groups, a whole number of bytes, one that isn't, and few.
struct Counts;

impl Bucketer for Counts {
    fn num_buckets(&self, street: Street) -> u64 {
        [169, 300, 200, 21][street.index()]
    }
    fn bucket(&self, _: [Card; 2], _: &[Card]) -> u64 {
        unreachable!("no hand is dealt")
    }
}

/// A file of made-up numbers. Decision by decision none, few, half, most or all of the groups are reached, and rows play
/// one move, two or more.
fn made_up(share: Option<ShareRule>) -> StrategyFile {
    let spec = TableSpec {
        players: 3,
        stack_bb: 30,
        menu: "six-test".into(),
        abstraction: "/nowhere".into(),
        training: Training::default(),
        ante: 0,
        rake: Default::default(),
        limp: None,
        share,
    };
    let game = build_table_game(&spec, Counts).unwrap();
    let layout = game.layout();
    let mut probs = vec![0; layout.slots() as usize];
    let (mut set, mut visited) = (0, 0);
    for block in 0..layout.len() as u32 {
        let n = layout.block_actions(block);
        let reached_in_1000 = [0, 0, 5, 40, 500, 960, 997, 1000][arena::mix(7, block as u64) as usize % 8];
        for bucket in 0..layout.block_buckets(block) {
            set += 1;
            let number = |a: u64| arena::mix(set, a);
            if number(99) % 1000 >= reached_in_1000 {
                continue;
            }
            let weights: Vec<f64> = match number(98) % 3 {
                0 => (0..n as u64).map(|a| (number(97) % n as u64 == a) as u8 as f64).collect(),
                // Now and then a move that is played once in 65,535 times.
                1 => (0..n as u64).map(|a| if a == 0 { 65_534.0 } else { (a == 1) as u8 as f64 }).collect(),
                _ => (0..n as u64).map(|a| (number(a) % 5_000).saturating_sub(1_000) as f64).collect(),
            };
            let at = layout.block_start(block, bucket);
            quantize(&weights, &mut probs[at..at + n]);
            visited += probs[at..at + n].iter().any(|&q| q > 0) as u64;
        }
    }
    let info = game.game_info();
    let header = Header {
        format: info.format_version(),
        built_by: "made up".into(),
        game: info,
        spec: None,
        table: Some(spec),
        tables: None,
        info_sets: layout.info_sets(),
        visited,
        slots: layout.slots(),
        iterations: 77,
        train_seconds: 1.5,
        post: None,
        snapshots: None,
    };
    StrategyFile { header, probs }
}

fn folder(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("small-{}-{name}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    dir
}

/// Asks every row of `small` both ways and compares it with `file`.
fn same_numbers(file: &StrategyFile, small: &OpenFile, layout: &Layout) {
    for block in 0..layout.len() as u32 {
        let n = layout.block_actions(block);
        small.probs.rows(layout, block, |all| {
            assert_eq!(all.len(), n * layout.block_buckets(block) as usize);
            for bucket in 0..layout.block_buckets(block) {
                let at = layout.block_start(block, bucket);
                let want = &file.probs[at..at + n];
                assert_eq!(&all[bucket as usize * n..][..n], want, "decision {block}, group {bucket}");
                small.probs.row(layout, block, bucket, |row| assert_eq!(row, want, "decision {block}, group {bucket}"));
            }
        });
    }
}

#[test]
fn every_number_is_the_same_and_the_old_file_comes_back() {
    for (name, share) in [("own", None), ("shared", Some(ShareRule::Spr6))] {
        let dir = folder(name);
        let [old, new, again] = ["old.bps", "new.bps", "again.bps"].map(|f| dir.join(f));
        let file = made_up(share);
        file.save(&old).unwrap();
        let made = make(&old, &new).unwrap();
        assert_eq!(made, look(&old).unwrap(), "look says what make does");
        assert_eq!(made.new_bytes, std::fs::metadata(&new).unwrap().len());
        assert_eq!(made.old_bytes, std::fs::metadata(&old).unwrap().len());
        assert_eq!(made.all.one_move + made.all.mixed, file.header.visited);
        assert_eq!(made.all.never + file.header.visited, file.header.info_sets);
        assert!(made.new_bytes < made.old_bytes, "{made:?}");

        let layout = layout_of(&file.header).unwrap();
        // Every way a record can say which groups it has was met, and rows of one move, two and more.
        let mut met = [0; 4];
        for block in 0..layout.len() as u32 {
            let (n, groups) = (layout.block_actions(block), layout.block_buckets(block) as usize);
            let at = layout.block_start(block, 0);
            let c = file.probs[at..at + n * groups].chunks(n).filter(|r| r.iter().any(|&q| q > 0)).count();
            let few = groups / 8 / (1 + (groups > 256) as usize);
            met[if c == groups { 0 } else if c < few { 1 } else if groups - c < few { 2 } else { 3 }] += (c > 0) as u32;
        }
        assert!(met.iter().all(|&m| m > 20), "{met:?}");
        for load in [Load::Read, Load::Map] {
            let open = StrategyFile::open(&new, load).unwrap();
            assert_eq!((&open.header, open.probs.is_mapped()), (&file.header, load.is_map()));
            assert_eq!(open.probs.len(), file.probs.len());
            assert_eq!(open.probs.to_vec(), file.probs);
            same_numbers(&file, &open, &layout);
            let game = build_table_game(file.header.table.as_ref().unwrap(), Counts).unwrap();
            assert_eq!(open.check_game(&game).unwrap(), layout);
        }
        let found = check(&old, &new).unwrap();
        assert!(found.is_same() && found.numbers == file.header.slots, "{found:?}");
        assert_eq!(StrategyFile::read_header(&new).unwrap(), file.header);
        assert_eq!(StrategyFile::fingerprint(&new).unwrap(), StrategyFile::fingerprint(&old).unwrap());
        assert_eq!(undo(&new, &again).unwrap(), made.old_bytes);
        assert!(std::fs::read(&again).unwrap() == std::fs::read(&old).unwrap(), "byte for byte");
    }
}

#[test]
fn the_bytes_are_the_same_on_any_number_of_threads() {
    let dir = folder("threads");
    let old = dir.join("old.bps");
    made_up(None).save(&old).unwrap();
    let files: Vec<Vec<u8>> = [1, 3]
        .iter()
        .map(|&threads| {
            let new = dir.join(format!("new-{threads}.bps"));
            let pool = rayon::ThreadPoolBuilder::new().num_threads(threads).build().unwrap();
            pool.install(|| make(&old, &new)).unwrap();
            std::fs::read(new).unwrap()
        })
        .collect();
    assert!(files[0] == files[1]);
}

#[test]
fn check_finds_one_wrong_number() {
    let dir = folder("wrong");
    let [old, new, other] = ["old.bps", "new.bps", "other.bps"].map(|f| dir.join(f));
    let mut file = made_up(None);
    file.save(&old).unwrap();
    make(&old, &new).unwrap();
    // One row with two moves gives one unit from one to the other.
    let at = file.probs.windows(2).position(|w| w[0] == 65_534 && w[1] == 1).unwrap();
    file.probs[at] -= 1;
    file.probs[at + 1] += 1;
    file.save(&other).unwrap();
    let found = check(&other, &new).unwrap();
    assert_eq!(found.different, 2, "{found:?}");
    assert!(found.first.as_ref().unwrap().contains("card group"), "{found:?}");
    assert!(!found.is_same());
    // The same numbers with another header are another file.
    file.probs[at] += 1;
    file.probs[at + 1] -= 1;
    file.header.iterations += 1;
    file.save(&other).unwrap();
    let found = check(&other, &new).unwrap();
    assert_eq!((found.different, found.problems.len()), (0, 2), "{found:?}");
    assert!(!found.is_same());
}

#[test]
fn what_it_cannot_hold_is_refused_and_nothing_is_written() {
    let dir = folder("refused");
    let [old, new] = ["old.bps", "new.bps"].map(|f| dir.join(f));
    let good = made_up(None);
    let mut file = good.clone();
    let at = file.probs.iter().position(|&q| q == 65_535).unwrap();
    file.probs[at] -= 1;
    file.save(&old).unwrap();
    let e = make(&old, &new).unwrap_err().to_string();
    assert!(e.contains("add up to 65534"), "{e}");
    assert!(look(&old).is_err());

    let mut file = good.clone();
    file.header.table = None;
    file.save(&old).unwrap();
    let e = make(&old, &new).unwrap_err().to_string();
    assert!(e.contains("no spec"), "{e}");

    // A damaged ordinary file: its last number, then its end.
    let bytes = good.to_bytes();
    let mut damaged = bytes.clone();
    *damaged.last_mut().unwrap() ^= 1;
    std::fs::write(&old, &damaged).unwrap();
    let e = make(&old, &new).unwrap_err().to_string();
    assert!(e.contains("damaged"), "{e}");
    std::fs::write(&old, &bytes[..bytes.len() - 2]).unwrap();
    assert!(make(&old, &new).is_err());
    let left: Vec<_> = std::fs::read_dir(&dir).unwrap().map(|f| f.unwrap().file_name()).collect();
    assert_eq!(left, ["old.bps"], "nothing half made is left");
}

#[test]
fn a_damaged_small_file_never_opens() {
    let dir = folder("damaged");
    let [old, new, broken] = ["old.bps", "new.bps", "broken.bps"].map(|f| dir.join(f));
    made_up(None).save(&old).unwrap();
    make(&old, &new).unwrap();
    let bytes = std::fs::read(&new).unwrap();
    let mut cases = vec![Vec::new(), bytes[..8].to_vec(), bytes[..60].to_vec(), bytes[..bytes.len() - 1].to_vec()];
    for at in (0..bytes.len()).step_by(bytes.len() / 60).chain([9, 13, bytes.len() - 1, bytes.len() - 50]) {
        cases.push(bytes.clone());
        cases.last_mut().unwrap()[at] ^= 8;
    }
    for (i, case) in cases.iter().enumerate() {
        std::fs::write(&broken, case).unwrap();
        for load in [Load::Read, Load::Map] {
            assert!(StrategyFile::open(&broken, load).is_err(), "case {i}");
        }
        assert!(undo(&broken, &dir.join("again.bps")).is_err(), "case {i}");
        std::fs::remove_file(&broken).unwrap();
    }
}

#[test]
fn a_program_that_needs_every_number_says_so() {
    let dir = folder("whole");
    let [old, new, out] = ["old.bps", "new.bps", "out.bps"].map(|f| dir.join(f));
    made_up(None).save(&old).unwrap();
    make(&old, &new).unwrap();
    let undo_it = |e: String| assert!(e.contains("small form") && e.contains("blueprint small undo"), "{e}");
    undo_it(StrategyFile::load(&new).unwrap_err().to_string());
    undo_it(StrategyFile::from_bytes(&std::fs::read(&new).unwrap()).unwrap_err().to_string());
    let e = make(&new, &out).unwrap_err().to_string();
    assert!(e.contains("already"), "{e}");
    assert!(undo(&old, &out).is_err() && check(&old, &old).is_err() && !out.exists());
    // Cutting asks decision by decision, so it takes either, and both give the same file.
    let cut = |path: &Path| blueprint::before_flop::cut(path).unwrap().to_bytes();
    assert!(cut(&new) == cut(&old));
    // And a cut file has a small form too.
    let [cut_file, cut_small] = ["cut.bps", "cut-small.bps"].map(|f| dir.join(f));
    std::fs::write(&cut_file, cut(&old)).unwrap();
    make(&cut_file, &cut_small).unwrap();
    assert!(check(&cut_file, &cut_small).unwrap().is_same());
    let [a, b] = [&cut_file, &cut_small].map(|f| blueprint::before_flop::open(f, Load::Map).unwrap());
    for node in (0..a.layout().nodes() as u32).filter(|&n| a.layout().node_street(n) == 0) {
        (0..169).for_each(|kind| assert_eq!(a.strategy(node, kind), b.strategy(node, kind)));
    }
}

fn bits(x: &[f64]) -> Vec<u64> {
    x.iter().map(|v| v.to_bits()).collect()
}

/// A legal action, often off the menu.
fn random_action(state: &State, rng: &mut Rng) -> Action {
    let legal = state.legal_actions();
    loop {
        match rng.below(4) {
            0 if legal.fold => return Action::Fold,
            1 if legal.check => return Action::Check,
            1 if legal.call.is_some() => return Action::Call,
            2 | 3 => {
                if let Some(r) = legal.raise {
                    let any = r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32;
                    return Action::RaiseTo([r.min_to, r.max_to, any][rng.below(3)]);
                }
            }
            _ => {}
        }
    }
}

/// Plays `real` to its end by random moves and compares every answer of `a` and `b`: one hand's, a few hands' and
/// 100 hands' (a file reads a whole decision for those). Returns how many decisions.
fn same_answers(a: &dyn Strategy, b: &dyn Strategy, mut real: State, rng: &mut Rng) -> usize {
    let hands: Vec<[Card; 2]> = (0..100).map(|_| deal(rng, 2).try_into().unwrap()).collect();
    let mut decisions = 0;
    while let Some(seat) = real.current_player() {
        let public = PublicState::new(&real);
        let (mut x, mut y) = (ActionProbs::new(), ActionProbs::new());
        a.action_probs(&public, real.hole_cards(seat), &mut x);
        b.action_probs(&public, real.hole_cards(seat), &mut y);
        assert_eq!(x.as_slice(), y.as_slice());
        let action = random_action(&real, rng);
        let live: Vec<_> = hands.iter().copied().filter(|h| !h.iter().any(|c| public.board().contains(c))).collect();
        for some in [&live[..], &live[..3]] {
            let (mut x, mut y) = (vec![0.5; some.len()], vec![0.25; some.len()]);
            a.action_prob_for_range(&public, action, some, &mut x);
            b.action_prob_for_range(&public, action, some, &mut y);
            assert_eq!(bits(&x), bits(&y), "{action:?}");
        }
        decisions += 1;
        real.apply(action).unwrap();
    }
    decisions
}

#[test]
fn a_table_file_plays_the_same_bit_for_bit() {
    let dir = folder("table");
    let n = 6;
    let solver = table_trained(n, 8, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    let [old, new] = ["old.bps", "new.bps"].map(|f| dir.join(f));
    file.save(&old).unwrap();
    let layout = file.check_game(solver.game()).unwrap();
    make_with(&old, &new, &layout).unwrap();
    assert!(check_with(&old, &new, &layout).unwrap().is_same());
    let open = |path, load| TableBlueprint::from_open(table(n, 8), StrategyFile::open(path, load).unwrap()).unwrap();
    let a = open(&old, Load::Read);
    for load in [Load::Read, Load::Map] {
        let b = open(&new, load);
        for node in 0..layout.len() as u32 {
            for bucket in 0..layout.node_buckets(node) {
                let mut into = vec![0.0; layout.node_actions(node)];
                b.strategy_into(node, bucket, &mut into);
                assert_eq!(bits(&a.strategy(node, bucket)), bits(&into));
            }
        }
        let mut rng = Rng::new(7);
        let mut decisions = 0;
        for hand in 0..200 {
            let cards = deal(&mut rng, 2 * n + 5);
            let hole: Vec<[Card; 2]> = (0..n).map(|s| [cards[2 * s], cards[2 * s + 1]]).collect();
            let real = real_table([800, 1_000, 2_500][hand % 3], hand % n, &hole, cards[2 * n..].try_into().unwrap());
            decisions += same_answers(&a, &b, real, &mut rng);
        }
        assert!(decisions > 1_000, "{decisions}");
    }
    // Another game's file isn't taken for this one's.
    assert!(TableBlueprint::from_open(table(5, 8), StrategyFile::open(&new, Load::Map).unwrap()).is_err());
}

#[test]
fn a_heads_up_file_plays_the_same_bit_for_bit() {
    let dir = folder("heads-up");
    let solver = trained(20, Menus::minimal(), if cfg!(debug_assertions) { 300 } else { 3_000 });
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let [old, new] = ["old.bps", "new.bps"].map(|f| dir.join(f));
    file.save(&old).unwrap();
    make_with(&old, &new, &file.check_game(solver.game()).unwrap()).unwrap();
    let open = |path| Blueprint::from_open(game(20, Menus::minimal()), StrategyFile::open(path, Load::Map).unwrap()).unwrap();
    let (a, b) = (open(&old), open(&new));
    let mut rng = Rng::new(8);
    let mut decisions = 0;
    for hand in 0..400 {
        let c = deal(&mut rng, 9);
        let real = real_hand([2_000, 1_500][hand % 2], hand % 2, [c[0], c[1]], [c[2], c[3]], c[4..].try_into().unwrap());
        decisions += same_answers(&a, &b, real, &mut rng);
    }
    assert!(decisions > 500, "{decisions}");
}

#[test]
fn a_decision_with_too_many_moves_is_refused() {
    let dir = folder("moves");
    let [old, new] = ["old.bps", "new.bps"].map(|f| dir.join(f));
    let file = made_up(None);
    file.save(&old).unwrap();
    let layout = layout_of(&file.header).unwrap();
    let nodes = [(MOST_MOVES + 1, 0)];
    let wide = Layout::from_nodes(nodes.into_iter(), layout.buckets());
    assert!(make_with(&old, &new, &wide).is_err(), "it isn't this file's layout either");
    let mut one = file.clone();
    one.header.slots = wide.slots();
    one.probs = vec![0; wide.slots() as usize];
    one.save(&old).unwrap();
    let e = make_with(&old, &new, &wide).unwrap_err().to_string();
    assert!(e.contains("57 moves"), "{e}");
}

#[test]
fn pack_names_undo_and_info_says_the_same() {
    let dir = folder("whole-commands");
    let file = made_up(None);
    file.save(&dir.join("old.bps")).unwrap();
    make(&dir.join("old.bps"), &dir.join("new.bps")).unwrap();
    let run = |args: &[&str]| Command::new(env!("CARGO_BIN_EXE_blueprint")).current_dir(&dir).args(args).output().unwrap();
    let out = run(&["pack", "--strategy", "new.bps", "--out", "out.bps"]);
    let said = String::from_utf8(out.stderr).unwrap();
    assert!(!out.status.success() && said.contains("blueprint small undo"), "{said}");
    assert!(!dir.join("out.bps").exists());
    let (old, new) = (run(&["info", "old.bps"]), run(&["info", "new.bps"]));
    assert!(new.status.success() && new.stdout == old.stdout);
    // BR6 and post-processing lay it out in memory first.
    for (name, load) in [("old.bps", Load::Read), ("old.bps", Load::Map), ("new.bps", Load::Read), ("new.bps", Load::Map)] {
        assert!(StrategyFile::open(&dir.join(name), load).unwrap().into_whole() == file, "{name}");
    }
}

#[test]
fn the_command_makes_checks_and_undoes() {
    let dir = folder("command");
    made_up(None).save(&dir.join("old.bps")).unwrap();
    let run = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_blueprint")).current_dir(&dir).arg("small").args(args).output().unwrap();
        let line = serde_json::from_slice::<serde_json::Value>(&out.stdout).unwrap_or_default();
        (out.status.success(), line, String::from_utf8(out.stderr).unwrap())
    };
    let (ok, looked, e) = run(&["look", "old.bps"]);
    assert!(ok, "{e}");
    assert_eq!(std::fs::read_dir(&dir).unwrap().count(), 1, "look writes nothing");
    let (ok, made, e) = run(&["make", "old.bps", "new.bps"]);
    assert!(ok, "{e}");
    assert_eq!(looked["small_bytes"], made["small_bytes"]);
    let (ok, found, e) = run(&["check", "old.bps", "new.bps"]);
    assert!(ok && found["different"] == 0 && found["the_same"] == true, "{found} {e}");
    assert!(run(&["undo", "new.bps", "again.bps"]).0);
    assert!(std::fs::read(dir.join("again.bps")).unwrap() == std::fs::read(dir.join("old.bps")).unwrap());

    let mut other = made_up(None);
    let at = other.probs.windows(2).position(|w| w[0] == 65_534 && w[1] == 1).unwrap();
    other.probs.swap(at, at + 1);
    other.save(&dir.join("other.bps")).unwrap();
    let (ok, found, e) = run(&["check", "other.bps", "new.bps"]);
    assert!(!ok && found["different"] == 2 && e.contains("NOT the same"), "{found} {e}");
    for args in [&["make", "old.bps", "old.bps"][..], &["make", "old.bps"], &["look", "new.bps"], &["check", "old.bps", "old.bps"], &[]] {
        assert!(!run(args).0, "{args:?}");
    }
}

/// `small cut`: the first pages say what the whole file says, nobody is told anything about the others, and the whole file isn't made from them.
#[test]
fn the_first_pages_alone() {
    let dir = folder("first-pages");
    let [old, new] = ["old.bps", "new.bps"].map(|f| dir.join(f));
    made_up(None).save(&old).unwrap();
    make(&old, &new).unwrap();
    let layout = layout_of(&StrategyFile::read_header(&old).unwrap()).unwrap();
    let whole = StrategyFile::open(&new, Load::Map).unwrap();
    assert_eq!(whole.probs.small().unwrap().until(), 4);
    let mut sizes = vec![];
    for until in 1..4 {
        let [first, again] = ["first", "again"].map(|x| dir.join(format!("{x}-{until}.bps")));
        let [before, after] = cut(&new, &first, until).unwrap();
        assert_eq!([before, after], [&new, &first].map(|f| std::fs::metadata(f).unwrap().len()));
        sizes.push(after);
        for load in [Load::Read, Load::Map] {
            let file = StrategyFile::open(&first, load).unwrap();
            let small = file.probs.small().unwrap();
            assert_eq!(small.until(), until);
            small.fits(&layout).unwrap();
            for d in 0..layout.len() as u32 {
                let ask = || {
                    for group in 0..layout.block_buckets(d) {
                        let want = whole.probs.row(&layout, d, group, |x| x.to_vec());
                        file.probs.row(&layout, d, group, |x| assert_eq!(x, want));
                    }
                    let want = whole.probs.rows(&layout, d, |x| x.to_vec());
                    file.probs.rows(&layout, d, |x| assert_eq!(x, want));
                };
                if layout.block_street(d) < until {
                    ask();
                } else if d % 97 == 0 {
                    let asked = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| file.probs.row(&layout, d, 0, |x| x.to_vec())));
                    assert!(asked.is_err(), "decision {d} isn't there, and it says {asked:?}");
                }
            }
        }
        // Shorter, but never longer again; and it is nobody's whole file.
        cut(&first, &again, until).unwrap();
        assert!(std::fs::read(&first).unwrap() == std::fs::read(&again).unwrap());
        std::fs::remove_file(&again).unwrap();
        assert!(until == 3 || cut(&first, &again, until + 1).is_err());
        assert!(undo(&first, &again).unwrap_err().to_string().contains("first pages") && !again.exists());
        assert!(StrategyFile::fingerprint(&first).is_err());
        // Whoever knows version 1 only refuses it, and a version nobody has written is refused here.
        let mut bytes = std::fs::read(&first).unwrap();
        assert_eq!(bytes[8..12], [1, until as u8, 0, 0]);
        bytes[9] = 4;
        let end = bytes.len() - 8;
        let right = abstraction::xxh64::xxh64(&bytes[..end]).to_le_bytes();
        bytes[end..].copy_from_slice(&right);
        std::fs::write(&again, &bytes).unwrap();
        assert!(StrategyFile::open(&again, Load::Read).unwrap_err().to_string().contains("version"));
    }
    // A damaged one never opens, and one whose checksum was made right again never answers from outside itself.
    let first = std::fs::read(dir.join("first-2.bps")).unwrap();
    let broken = dir.join("broken.bps");
    for at in (0..first.len() - 8).step_by(first.len() / 90) {
        let mut bytes = first.clone();
        bytes[at] ^= 16;
        std::fs::write(&broken, &bytes).unwrap();
        assert!(StrategyFile::open(&broken, Load::Read).is_err(), "byte {at}");
    }
    let tail = first.len() - 8 - 96;
    for at in tail..first.len() - 8 {
        let mut bytes = first.clone();
        bytes[at] ^= 0x81;
        let end = bytes.len() - 8;
        let right = abstraction::xxh64::xxh64(&bytes[..end]).to_le_bytes();
        bytes[end..].copy_from_slice(&right);
        std::fs::write(&broken, &bytes).unwrap();
        // The format (4 bytes), the old checksum, then decisions, numbers, records and groups; what the counts of rows after them say is only told.
        if !(4..16).contains(&(at - tail)) && at - tail < 72 {
            let fits = |x: OpenFile| x.probs.small().unwrap().fits(&layout).is_ok();
            assert!(!StrategyFile::open(&broken, Load::Read).is_ok_and(fits), "number {}", (at - tail) / 8);
        }
    }
    assert!(sizes.windows(2).all(|x| x[0] < x[1]) && sizes[2] < std::fs::metadata(&new).unwrap().len(), "{sizes:?}");
    assert!(cut(&new, &dir.join("none.bps"), 0).is_err() && cut(&new, &dir.join("none.bps"), 4).is_err());
}

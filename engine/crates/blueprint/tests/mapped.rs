//! Strategy files memory-mapped rather than read into memory (`docs/research/IDEAS.md`, A4):
//! the same numbers and the same play, bit for bit, heads-up and at a table, whether the
//! numbers start at an even or an odd byte of the file; and a mapped file is refused for the
//! same reasons, with the same words, as a read one.

mod common;

use std::path::PathBuf;

use abstract_game::{AbstractGame, Menus};
use blueprint::{Blueprint, Load, OpenFile, StrategyFile, TableBlueprint};
use cfr::Rng;
use common::{deal, game, real_hand, real_table, table, table_trained, trained, Category};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, State};

fn temp(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("blueprint-mapped-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    dir.join(name)
}

/// The file twice: as it is, and with a header one byte longer, so that between the two the
/// numbers start at an even byte and at an odd one (a mapping read in place, and one read
/// through a copy).
fn both_alignments(file: &StrategyFile) -> Vec<StrategyFile> {
    let mut longer = file.clone();
    longer.header.built_by.push(' ');
    let start = |f: &StrategyFile| 16 + serde_json::to_vec(&f.header).unwrap().len();
    assert_ne!(start(file) % 2, start(&longer) % 2);
    vec![file.clone(), longer]
}

/// Saves `file` and opens it both ways: the same header and numbers as `file`.
fn open_both(file: &StrategyFile, name: &str) -> (OpenFile, OpenFile) {
    let path = temp(name);
    file.save(&path).unwrap();
    let read = StrategyFile::open(&path, Load::Read).unwrap();
    let mapped = StrategyFile::open(&path, Load::Map).unwrap();
    assert!(!read.probs.is_mapped() && mapped.probs.is_mapped());
    assert_eq!(read.header, file.header);
    assert_eq!(mapped.header, file.header);
    assert_eq!(read.probs.to_vec(), file.probs);
    assert_eq!(mapped.probs.to_vec(), file.probs);
    (read, mapped)
}

fn bits(probs: &ActionProbs) -> Vec<(Action, u64)> {
    probs
        .as_slice()
        .iter()
        .map(|&(a, p)| (a, p.to_bits()))
        .collect()
}

fn same_bits(a: &[f64], b: &[f64]) {
    assert_eq!(a.len(), b.len());
    for (x, y) in a.iter().zip(b) {
        assert_eq!(x.to_bits(), y.to_bits(), "{a:?} against {b:?}");
    }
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
                    let to = match rng.below(3) {
                        0 => r.min_to,
                        1 => r.max_to,
                        _ => r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32,
                    };
                    return Action::RaiseTo(to);
                }
            }
            _ => {}
        }
    }
}

#[test]
fn a_mapped_heads_up_file_plays_as_a_read_one_bit_for_bit() {
    let iterations = if cfg!(debug_assertions) {
        3_000
    } else {
        30_000
    };
    let solver = trained(20, Menus::standard(), iterations);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let config = solver.game().config().clone();
    let new_game = || AbstractGame::new(config.clone(), Category).unwrap();
    for (k, f) in both_alignments(&file).iter().enumerate() {
        let (read, mapped) = open_both(f, &format!("hu-{k}.bps"));
        let a = Blueprint::from_open(new_game(), read).unwrap();
        let b = Blueprint::from_open(new_game(), mapped).unwrap();
        // Every information set's stored strategy.
        let layout = a.layout();
        for node in 0..layout.len() as u32 {
            for bucket in 0..layout.node_buckets(node) {
                same_bits(&a.strategy(node, bucket), &b.strategy(node, bucket));
            }
        }
        // Real hands, on and off the menu: every answer and every range reading.
        let mut rng = Rng::new(31 + k as u64);
        let hands: Vec<[Card; 2]> = (0..40)
            .map(|_| {
                let c = deal(&mut rng, 2);
                [c[0], c[1]]
            })
            .collect();
        let mut decisions = 0;
        for hand in 0..500 {
            let cards = deal(&mut rng, 9);
            let board: [Card; 5] = cards[4..9].try_into().unwrap();
            let holes = [[cards[0], cards[1]], [cards[2], cards[3]]];
            let stack = [2_000, 1_500, 3_000][hand % 3];
            let mut real = real_hand(stack, hand % 2, holes[0], holes[1], board);
            while let Some(seat) = real.current_player() {
                let public = PublicState::new(&real);
                let hole = real.hole_cards(seat);
                let (mut pa, mut pb) = (ActionProbs::new(), ActionProbs::new());
                a.action_probs(&public, hole, &mut pa);
                b.action_probs(&public, hole, &mut pb);
                assert_eq!(bits(&pa), bits(&pb));
                let live: Vec<[Card; 2]> = hands
                    .iter()
                    .copied()
                    .filter(|h| !h.iter().any(|c| public.board().contains(c)))
                    .collect();
                let action = random_action(&real, &mut rng);
                for which in 0..3 {
                    let (mut ra, mut rb) = (vec![0.0; live.len()], vec![0.0; live.len()]);
                    match which {
                        0 => {
                            a.action_prob_for_range(&public, action, &live, &mut ra);
                            b.action_prob_for_range(&public, action, &live, &mut rb);
                        }
                        1 => {
                            a.read_action_prob_for_range(&public, action, &live, &mut ra);
                            b.read_action_prob_for_range(&public, action, &live, &mut rb);
                        }
                        _ => {
                            a.mapped_action_prob_for_range(&public, action, &live, &mut ra);
                            b.mapped_action_prob_for_range(&public, action, &live, &mut rb);
                        }
                    }
                    same_bits(&ra, &rb);
                }
                decisions += 1;
                real.apply(action).unwrap();
            }
        }
        assert!(decisions > 1_000, "{decisions}");
        assert_eq!(a.decisions(), b.decisions());
        assert_eq!(a.off_tree_share().to_bits(), b.off_tree_share().to_bits());
    }
}

#[test]
fn a_mapped_table_file_plays_as_a_read_one_bit_for_bit() {
    let n = 6;
    let solver = table_trained(n, 8, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    for (k, f) in both_alignments(&file).iter().enumerate() {
        let (read, mapped) = open_both(f, &format!("table-{k}.bps"));
        let a = TableBlueprint::from_open(table(n, 8), read).unwrap();
        let b = TableBlueprint::from_open(table(n, 8), mapped).unwrap();
        let layout = a.layout();
        for node in 0..layout.len() as u32 {
            for bucket in 0..layout.node_buckets(node) {
                same_bits(&a.strategy(node, bucket), &b.strategy(node, bucket));
            }
        }
        let mut rng = Rng::new(7 + k as u64);
        let mut decisions = 0;
        for hand in 0..200 {
            let cards = deal(&mut rng, 2 * n + 5);
            let hole: Vec<[Card; 2]> = (0..n).map(|s| [cards[2 * s], cards[2 * s + 1]]).collect();
            let board: [Card; 5] = cards[2 * n..].try_into().unwrap();
            let mut real = real_table([800, 1_000, 2_500][hand % 3], hand % n, &hole, board);
            while let Some(seat) = real.current_player() {
                let public = PublicState::new(&real);
                let mine = real.hole_cards(seat);
                let (mut pa, mut pb) = (ActionProbs::new(), ActionProbs::new());
                a.action_probs(&public, mine, &mut pa);
                b.action_probs(&public, mine, &mut pb);
                assert_eq!(bits(&pa), bits(&pb));
                let action = random_action(&real, &mut rng);
                let (mut ra, mut rb) = ([0.0], [0.0]);
                a.action_prob_for_range(&public, action, &[mine], &mut ra);
                b.action_prob_for_range(&public, action, &[mine], &mut rb);
                same_bits(&ra, &rb);
                decisions += 1;
                real.apply(action).unwrap();
            }
        }
        assert!(decisions > 1_000, "{decisions}");
        assert_eq!(a.off_tree_share().to_bits(), b.off_tree_share().to_bits());
    }
}

#[test]
fn mapping_a_file_refuses_what_loading_it_refuses() {
    let solver = trained(8, Menus::minimal(), 200);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let good = file.to_bytes();
    let h = u32::from_le_bytes(good[12..16].try_into().unwrap()) as usize;
    let mut cases: Vec<Vec<u8>> = vec![good.clone(), Vec::new(), b"PSBLUEP\n".to_vec()];
    for k in [0, 9, 14, 20, 16 + h + 3, good.len() - 12, good.len() - 1] {
        let mut b = good.clone();
        b[k] ^= 0x41;
        cases.push(b);
    }
    for cut in [1, 2, 3, 8, 30, good.len() - 23] {
        cases.push(good[..good.len() - cut].to_vec());
    }
    let mut longer = good.clone();
    longer.push(0);
    cases.push(longer);
    for len in [u32::MAX, (good.len() - 20) as u32, (h - 5) as u32] {
        let mut b = good.clone();
        b[12..16].copy_from_slice(&len.to_le_bytes());
        cases.push(b);
    }
    for (i, bytes) in cases.iter().enumerate() {
        // A new name each time: a mapped file is never written in place.
        let path = temp(&format!("damaged-{i}.bps"));
        std::fs::write(&path, bytes).unwrap();
        let loaded = StrategyFile::load(&path)
            .map(|f| (f.header, f.probs))
            .map_err(|e| e.to_string());
        let mapped = StrategyFile::open(&path, Load::Map)
            .map(|f| (f.header, f.probs.to_vec()))
            .map_err(|e| e.to_string());
        assert_eq!(mapped, loaded, "case {i}");
        assert_eq!(mapped.is_ok(), i == 0, "case {i}: {mapped:?}");
        std::fs::remove_file(&path).unwrap();
    }
}

#[test]
fn a_mapped_file_for_another_game_is_refused() {
    let solver = trained(8, Menus::minimal(), 200);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let path = temp("other-game.bps");
    file.save(&path).unwrap();
    let mapped = StrategyFile::open(&path, Load::Map).unwrap();
    let err = Blueprint::from_open(game(20, Menus::minimal()), mapped).err();
    assert!(err.unwrap().contains("another game"));
}

#[test]
fn a_file_replaced_while_mapped_keeps_its_old_numbers() {
    let solver = trained(8, Menus::minimal(), 300);
    let file = StrategyFile::from_solver(&solver, None, None, 0.0).file;
    let path = temp("replaced.bps");
    file.save(&path).unwrap();
    let mapped = StrategyFile::open(&path, Load::Map).unwrap();
    // Saved again over it (a new file renamed into place), with other numbers.
    let mut other = file.clone();
    for q in other.probs.iter_mut() {
        *q = u16::MAX - *q;
    }
    other.save(&path).unwrap();
    assert_eq!(mapped.probs.to_vec(), file.probs);
    assert_eq!(StrategyFile::load(&path).unwrap().probs, other.probs);
}

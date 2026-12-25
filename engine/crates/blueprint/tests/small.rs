//! The small form of a strategy file (`blueprint::small`): the same numbers and the same play under the same name,
//! and nothing else is taken for one.

#[path = "common/made_up.rs"]
mod made_up;
mod common;

use std::path::{Path, PathBuf};
use std::process::Command;

use abstract_game::Menus;
use blueprint::small::{check, look, make, make_with, Small, MAGIC};
use blueprint::spec::ShareRule;
use blueprint::{before_flop, build_table_game, Blueprint, Load, StrategyFile, TableBlueprint};
use cfr::Rng;
use common::{deal, game, real_hand, real_table, table, table_trained, trained};
use lbr::{ActionProbs, PublicState, Strategy};
use made_up::{whole, Counts};
use nlhe::{Action, Card, State};

fn folder(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("small-{}-{name}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    dir
}

/// Every number of `file`, asked block by block in the file at `path`, opened in both ways.
fn same_numbers(file: &StrategyFile, layout: &blueprint::Layout, path: &Path) {
    for load in [Load::Read, Load::Map] {
        let open = StrategyFile::open(path, load).unwrap();
        assert!(open.probs.is_small());
        assert_eq!((open.probs.is_mapped(), open.probs.len()), (load == Load::Map, file.probs.len()));
        assert_eq!(open.header, file.header);
        for block in 0..layout.len() as u32 {
            for bucket in 0..layout.block_buckets(block) {
                let at = layout.block_start(block, bucket);
                let want = &file.probs[at..at + layout.block_actions(block)];
                open.probs.set(layout, block, bucket, |got| assert_eq!(got, want, "block {block}, group {bucket}"));
            }
        }
        assert_eq!(open.probs.to_vec(), file.probs);
    }
}

#[test]
fn it_holds_every_number_and_nothing_else() {
    for (name, share) in [("own", None), ("shared", Some(ShareRule::Spr6))] {
        let dir = folder(name);
        let (from, to) = (dir.join("plain.bps"), dir.join("small.bps"));
        let file = whole(share);
        let bytes = file.save(&from).unwrap();
        let game = build_table_game(file.header.table.as_ref().unwrap(), Counts).unwrap();
        let layout = file.check_game(&game).unwrap();

        let made = make(&from, &to).unwrap();
        assert_eq!((made.plain_bytes, made.small_bytes), (bytes, std::fs::metadata(&to).unwrap().len()));
        assert_eq!((made.count.blocks, made.count.rows), (layout.len() as u64, file.header.info_sets));
        assert_eq!(serde_json::to_value(look(&from).unwrap()).unwrap(), serde_json::to_value(&made).unwrap());
        assert!(made.small_bytes < bytes, "{} of {bytes} bytes", made.small_bytes);
        same_numbers(&file, &layout, &to);

        let found = check(&from, &to).unwrap();
        assert!(found.is_the_same(), "{found:?}");
        assert_eq!(found.numbers, file.header.slots);
        // the same strategy by its name, by its header, and written out again
        assert_eq!(StrategyFile::fingerprint(&to).unwrap(), StrategyFile::fingerprint(&from).unwrap());
        assert_eq!(StrategyFile::read_header(&to).unwrap(), file.header);
        assert!(StrategyFile::load(&to).unwrap().to_bytes() == std::fs::read(&from).unwrap());
        assert!(StrategyFile::open(&to, Load::Map).unwrap().check_game(&game).is_ok());
        assert!(before_flop::cut(&to).unwrap() == before_flop::cut(&from).unwrap());
        assert!(make(&to, &dir.join("again.bps")).unwrap_err().to_string().contains("small already"));
        // made twice, it is the same file
        make(&from, &dir.join("twice.bps")).unwrap();
        assert!(std::fs::read(&to).unwrap() == std::fs::read(dir.join("twice.bps")).unwrap());
    }
}

#[test]
fn a_file_with_other_numbers_is_found_out() {
    let dir = folder("other");
    let (from, to, other) = (dir.join("plain.bps"), dir.join("small.bps"), dir.join("other.bps"));
    let mut file = whole(None);
    file.save(&from).unwrap();
    make(&from, &to).unwrap();
    let at = file.probs.windows(2).position(|w| w[0] > 1 && w[1] > 1).unwrap();
    (file.probs[at], file.probs[at + 1]) = (file.probs[at] - 1, file.probs[at + 1] + 1);
    file.save(&other).unwrap();
    let found = check(&other, &to).unwrap();
    assert_eq!((found.different, found.same_checksum, found.is_the_same()), (2, false, false));
    file.header.iterations += 1;
    file.save(&other).unwrap();
    assert!(check(&other, &to).is_err(), "another header");
}

#[test]
fn rows_that_do_not_add_up_come_back_too() {
    let dir = folder("odd");
    let (from, to) = (dir.join("plain.bps"), dir.join("small.bps"));
    let mut file = whole(None);
    file.probs[7] = file.probs[7].wrapping_add(3);
    file.save(&from).unwrap();
    assert!(make(&from, &to).unwrap().count.blocks_plain >= 1);
    assert!(check(&from, &to).unwrap().is_the_same());
}

#[test]
fn a_damaged_file_is_refused() {
    let dir = folder("damaged");
    let (from, to) = (dir.join("plain.bps"), dir.join("small.bps"));
    whole(None).save(&from).unwrap();
    make(&from, &to).unwrap();
    let bytes = std::fs::read(&to).unwrap();
    assert_eq!(&bytes[..8], MAGIC);
    let mut cases: Vec<Vec<u8>> = vec![bytes[..bytes.len() - 1].to_vec(), bytes[..20].to_vec(), bytes[..8].to_vec()];
    for at in (8..bytes.len()).step_by(bytes.len() / 30) {
        let mut broken = bytes.clone();
        broken[at] ^= 16;
        cases.push(broken);
    }
    for (i, broken) in cases.iter().enumerate() {
        std::fs::write(&to, broken).unwrap();
        for load in [Load::Read, Load::Map] {
            assert!(StrategyFile::open(&to, load).is_err(), "case {i}");
        }
        assert!(Small::open(&to, Load::Map).is_err());
    }
    // a damaged plain file makes nothing
    let mut plain = std::fs::read(&from).unwrap();
    let last = plain.len() - 20;
    plain[last] ^= 1;
    std::fs::write(&from, plain).unwrap();
    let out = dir.join("out.bps");
    assert!(make(&from, &out).is_err());
    assert_eq!(std::fs::read_dir(&dir).unwrap().count(), 2, "nothing is left behind");
}

/// A trained file plays the same in both forms, bit for bit, on its menu and off it, heads-up and at a table.
#[test]
fn it_plays_the_same() {
    let dir = folder("play");
    let (from, to) = (dir.join("plain.bps"), dir.join("small.bps"));
    let solver = table_trained(3, 8, if cfg!(debug_assertions) { 300 } else { 3_000 });
    let file = StrategyFile::from_table_solver(&solver, None, None, 0.0).file;
    file.save(&from).unwrap();
    make_with(&from, &file.check_game(&table(3, 8)).unwrap(), &to).unwrap();
    assert!(make(&from, &dir.join("no.bps")).is_err(), "no spec, so only make_with can");
    assert!(StrategyFile::open(&to, Load::Read).unwrap().check_game(&table(3, 9)).is_err(), "another game");
    let bots: Vec<Box<dyn Strategy>> = [(&from, Load::Read), (&to, Load::Read), (&to, Load::Map)]
        .map(|(path, load)| {
            let bot = TableBlueprint::from_open(table(3, 8), StrategyFile::open(path, load).unwrap()).unwrap();
            Box::new(bot) as Box<dyn Strategy>
        })
        .into();
    let mut rng = Rng::new(3);
    let hands = (0..400).map(|hand| {
        let cards = deal(&mut rng, 11);
        let hole: Vec<[Card; 2]> = (0..3).map(|s| [cards[2 * s], cards[2 * s + 1]]).collect();
        real_table([800, 1_000, 2_500][hand % 3], hand % 3, &hole, cards[6..].try_into().unwrap())
    });
    assert!(same_play(&bots, hands.collect()) > 1_000);

    let file = StrategyFile::from_solver(&trained(8, Menus::minimal(), 3_000), None, None, 0.0).file;
    file.save(&from).unwrap();
    make_with(&from, &file.check_game(&game(8, Menus::minimal())).unwrap(), &to).unwrap();
    let bots: Vec<Box<dyn Strategy>> = [(&from, Load::Read), (&to, Load::Read), (&to, Load::Map)]
        .map(|(path, load)| {
            let bot = Blueprint::from_open(game(8, Menus::minimal()), StrategyFile::open(path, load).unwrap()).unwrap();
            Box::new(bot) as Box<dyn Strategy>
        })
        .into();
    let hands = (0..400).map(|hand| {
        let cards = deal(&mut rng, 9);
        real_hand(800, hand % 2, [cards[0], cards[1]], [cards[2], cards[3]], cards[4..].try_into().unwrap())
    });
    assert!(same_play(&bots, hands.collect()) > 1_000);
}

/// Plays the hands by chance and asks every bot at every decision, also what others would do there.
fn same_play(bots: &[Box<dyn Strategy>], hands: Vec<State>) -> usize {
    let (mut rng, mut asked) = (Rng::new(5), 0);
    for mut state in hands {
        while let Some(seat) = state.current_player() {
            let legal = state.legal_actions();
            let action = match (rng.below(4), legal.raise) {
                (0, Some(r)) => Action::RaiseTo(r.min_to + rng.below((r.max_to - r.min_to + 1) as usize) as u32),
                (1, _) if legal.fold => Action::Fold,
                _ if legal.check => Action::Check,
                _ => Action::Call,
            };
            let public = PublicState::new(&state);
            let mine = state.hole_cards(seat);
            let answer = |bot: &dyn Strategy| {
                let mut out = ActionProbs::new();
                bot.action_probs(&public, mine, &mut out);
                let mut range = [0.0; 1];
                bot.action_prob_for_range(&public, action, &[mine], &mut range);
                (out.as_slice().iter().map(|&(a, p)| (a, p.to_bits())).collect::<Vec<_>>(), range[0].to_bits())
            };
            let want = answer(&*bots[0]);
            bots[1..].iter().for_each(|bot| assert_eq!(answer(&**bot), want));
            asked += 1;
            state.apply(action).unwrap();
        }
    }
    asked
}

#[test]
fn the_program_makes_checks_and_looks() {
    let dir = folder("program");
    let (from, to) = (dir.join("plain.bps"), dir.join("small.bps"));
    whole(None).save(&from).unwrap();
    let run = |words: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_blueprint")).arg("small").args(words).output().unwrap();
        (out.status.success(), String::from_utf8(out.stdout).unwrap())
    };
    let (a, b) = (from.to_str().unwrap(), to.to_str().unwrap());
    let size = |line: &str| serde_json::from_str::<serde_json::Value>(line).unwrap()["small_bytes"].as_u64();
    let (_, looked) = run(&["look", a]);
    assert!(!to.exists());
    let (made, line) = run(&["make", a, b]);
    assert!(made && size(&looked) == size(&line) && size(&line) == Some(std::fs::metadata(&to).unwrap().len()));
    assert!(run(&["check", a, b]).0);
    assert!(!run(&["make", a, b]).0, "it writes over nothing");
    assert!(!run(&["make", a, a]).0);
    assert!(!run(&["look"]).0);
    let mut other = whole(None);
    let at = other.probs.iter().position(|&q| q == 65535).unwrap();
    other.probs[at] = 65534;
    other.save(&from).unwrap();
    assert!(!run(&["check", a, b]).0);
}

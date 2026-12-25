//! A strategy file cut down to its play before the flop (`blueprint::before_flop`): every number before
//! the flop is there and nothing else, and it says where it comes from. That it plays the same for
//! fcpa6, and that nobody else may play it, is tested in `lbr6/tests/play_before_the_flop.rs`.

use std::path::Path;
use std::process::Command;

use blueprint::before_flop::{cut, open, REFUSAL};
use blueprint::pack::{pack, unpack};
use blueprint::spec::ShareRule;
use blueprint::{build_table_game, Load, PostProcess, StrategyFile};

#[path = "common/made_up.rs"]
mod made_up;
use made_up::{whole, Counts};

fn folder(name: &str) -> std::path::PathBuf {
    let dir = std::env::temp_dir().join(format!("cut-{}-{name}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    dir
}

#[test]
fn it_holds_every_number_before_the_flop_and_nothing_else() {
    for (name, share) in [("own", None), ("shared", Some(ShareRule::Spr6))] {
        let dir = folder(name);
        let (from, to) = (dir.join("whole.bps"), dir.join("cut.bps"));
        let file = whole(share);
        file.save(&from).unwrap();
        let game = build_table_game(file.header.table.as_ref().unwrap(), Counts).unwrap();
        let layout = file.check_game(&game).unwrap();

        let small = cut(&from).unwrap();
        small.save(&to).unwrap();
        let read = open(&to, Load::Read).unwrap();
        let (mut slots, mut sets, mut visited) = (0, 0, 0);
        for node in (0..layout.nodes() as u32).filter(|&n| layout.node_street(n) == 0) {
            for kind in 0..169 {
                let (a, b) = (layout.node_start(node, kind), read.layout().node_start(node, kind));
                let n = layout.node_actions(node);
                assert_eq!(file.probs[a..a + n], small.probs[b..b + n], "{name}, decision {node}, kind {kind}");
                (slots, sets) = (slots + n, sets + 1);
                visited += file.probs[a..a + n].iter().any(|&q| q > 0) as u64;
            }
        }
        // No two decisions share numbers before the flop, so this is all there is.
        assert_eq!((small.probs.len(), small.header.slots), (slots, slots as u64), "{name}");
        assert_eq!((small.header.info_sets, small.header.visited), (sets, visited));
        assert_eq!(small.header.game.buckets, [169, 0, 0, 0]);
        assert_eq!(small.header.iterations, 77);
        assert_eq!(small.header.post, Some(PostProcess::BeforeTheFlop { of: StrategyFile::fingerprint(&from).unwrap() }));

        assert!(open(&from, Load::Read).is_err(), "a whole file isn't a cut one");
        assert!(cut(&to).is_err(), "it is cut once");
        assert!(small.check_game(&game).is_err(), "it isn't a file of the whole game");
        let in_place = PostProcess::BeforeTheFlop { of: 1 };
        assert!(file.clone().post_process(&layout, in_place).is_err(), "a cut makes another file");
    }
}

#[test]
fn packed_and_unpacked_it_is_the_same_file() {
    for (name, share) in [("pack", None), ("pack-shared", Some(ShareRule::Spr6))] {
        let from = folder(name).join("whole.bps");
        let file = whole(share);
        file.save(&from).unwrap();
        let small = cut(&from).unwrap();
        let packed = pack(&small).unwrap();
        assert!(packed.len() * 3 < small.to_bytes().len(), "{name}: {} bytes", packed.len());
        assert!(unpack(&packed).unwrap().to_bytes() == small.to_bytes(), "{name}");
        assert!(pack(&file).is_err(), "only a cut file is packed");

        // A broken one never gives another file. (The coder's last bytes may not matter: then it is the same.)
        for at in (0..packed.len()).step_by(packed.len() / 40).chain([packed.len() - 1]) {
            let mut broken = packed.clone();
            broken[at] ^= 16;
            let read = unpack(&broken);
            assert!(read.is_err() || (at + 16 > packed.len() - 8 && read.unwrap() == small), "{name}, byte {at}");
        }
        for length in [0, 5, 10, 300, packed.len() / 2, packed.len() - 1] {
            assert!(unpack(&packed[..length]).is_err(), "{name}, {length} bytes");
        }
        // Numbers that don't add up can't be packed.
        let mut odd = small.clone();
        let last = odd.probs.iter().rposition(|&q| q > 0).unwrap();
        odd.probs[last] -= 1;
        assert!(pack(&odd).is_err(), "{name}");
    }
}

#[test]
fn the_program_cuts_and_refuses_to_play_the_result() {
    let dir = folder("program");
    let (from, to) = (dir.join("whole.bps"), dir.join("cut.bps"));
    whole(None).save(&from).unwrap();
    let blueprint = |args: &[&str]| Command::new(env!("CARGO_BIN_EXE_blueprint")).args(args).output().unwrap();
    let text = |path: &Path| path.to_str().unwrap().to_string();
    let (from_text, to_text) = (text(&from), text(&to));
    let made = blueprint(&["post-process", "--how", "before-the-flop", "--strategy", &from_text, "--out", &to_text]);
    assert!(made.status.success(), "{}", String::from_utf8_lossy(&made.stderr));
    let line: serde_json::Value = serde_json::from_slice(&made.stdout).unwrap();
    let print = |path| format!("{:016x}", StrategyFile::fingerprint(path).unwrap());
    assert_eq!((&line["of"], &line["fingerprint"]), (&print(&from).into(), &print(&to).into()));
    assert_eq!(line["bytes"], std::fs::metadata(&to).unwrap().len());
    assert_eq!(StrategyFile::load(&to).unwrap(), cut(&from).unwrap());

    let (packed, back) = (dir.join("cut.pack"), dir.join("back.bps"));
    for args in [["pack", "--strategy", &to_text, "--out", &text(&packed)], ["unpack", "--packed", &text(&packed), "--out", &text(&back)]] {
        let out = blueprint(&args);
        assert!(out.status.success(), "{args:?}: {out:?}");
    }
    assert!(std::fs::read(&to).unwrap() == std::fs::read(&back).unwrap());

    let match_ = ["table-match", "--strategies", &format!("{to_text},{to_text}"), "--deals", "1"];
    let more = ["post-process", "--how", "purify", "--strategy", &to_text, "--out", &from_text];
    for args in [&match_[..], &more[..]] {
        let out = blueprint(args);
        assert!(!out.status.success() && String::from_utf8_lossy(&out.stderr).contains(REFUSAL), "{args:?}: {out:?}");
    }
}

//! `council:plcp:FILE?tables=DIR`: the council on the outside bot's file, opened by its name as an agent and as
//! a strategy that the attackers read. The files here are made up. One is without a single entry, so the bot
//! plays its rule everywhere, and the council has to be quiet everywhere.

use std::fs::{self, File};
use std::path::PathBuf;

use arena::{Agent, View};
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, Rake, State};

/// Where the file notes the place of an entry: at every so many.
const STEP: usize = 64;

/// A file in the bot's format with these entries (each a key and its chances), and card groups that put every hand after the flop in the first one.
fn written(name: &str, mut entries: Vec<(u64, Vec<u8>)>) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("council-name-{}-{name}", std::process::id()));
    fs::create_dir_all(&dir).expect("a folder");
    fs::write(dir.join("meta.txt"), "buckets 200 200 200\n").expect("the groups");
    // All zeros and no space on the disk.
    for (street, hands) in [("flop", 1_286_792), ("turn", 13_960_050), ("river", 123_156_254)] {
        let file = File::create(dir.join(format!("{street}.u16"))).expect("the groups");
        file.set_len(hands * 2).expect("the groups");
    }
    entries.sort();
    let words = |v: Vec<u64>| -> Vec<u8> { v.iter().flat_map(|x| x.to_le_bytes()).collect() };
    let blob: Vec<u8> = entries.iter().flat_map(|e| e.1.clone()).collect();
    let n = entries.len() as u64;
    // A directory of one bit, the keys, the length of each entry, where every so many start, and the chances.
    let parts = [
        words(vec![0, entries.iter().filter(|e| e.0 >> 63 == 0).count() as u64, n]),
        words(entries.iter().map(|e| e.0).collect()),
        entries.iter().map(|e| e.1.len() as u8).collect(),
        words((0..entries.len()).step_by(STEP).map(|j| entries[..j].iter().map(|e| e.1.len() as u64).sum()).collect()),
        blob.clone(),
    ];
    let (mut at, mut body) = (4096, Vec::new());
    let mut header = vec![u64::from_le_bytes(*b"PLCP1\0\0\0"), n, 1, blob.len() as u64];
    for mut p in parts {
        header.push(at);
        p.resize(p.len().next_multiple_of(4096), 0);
        at += p.len() as u64;
        body.extend(p);
    }
    header.extend([n, 0, 0, 0, 0, at]);
    let mut bytes = words(header);
    bytes.resize(4096, 0);
    bytes.extend(body);
    fs::write(dir.join("made-up.plcp"), bytes).expect("the file");
    dir
}

/// Mixed chances for the first move of a hand, whoever makes it after folds only: every group of cards has an entry there.
fn mixed_first_moves() -> Vec<(u64, Vec<u8>)> {
    let mut entries = vec![];
    let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table"), 1);
    for _ in 0..5 {
        let (walk, _) = outside::plcp::walk::Walk::to(&PublicState::new(&s));
        let n = walk.moves().as_slice().len();
        entries.extend((0..169).map(|g| {
            let mut chances = vec![0u8; n];
            chances[g % n] = 155;
            chances[(g + 1) % n] = 100;
            (walk.key(g), chances)
        }));
        s.apply(Action::Fold).expect("a fold");
    }
    entries
}

fn act(agent: &Agent, s: &State) -> Action {
    let mut player = agent.player();
    let view = View::new(s, s.current_player().expect("our turn"), 7);
    player.begin_hand(&view);
    player.act(&view)
}

/// Spots of hands in which the first player calls or raises, the others fold up to the big blind, and the two
/// check and call to the end.
fn spots() -> Vec<State> {
    let mut spots = vec![];
    for number in 0..60 {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_317_111_700 + number);
        s.apply([Action::Call, Action::RaiseTo(250)][number as usize % 2]).expect("a move");
        (0..4).for_each(|_| s.apply(Action::Fold).expect("a fold"));
        while s.current_player().is_some() {
            spots.push(s.clone());
            let passive = if s.legal_actions().check { Action::Check } else { Action::Call };
            s.apply(passive).expect("a legal move");
        }
    }
    spots
}

#[test]
fn the_council_sits_on_the_outside_bots_file_by_its_name() {
    let dir = written("seat", vec![]);
    let name = |options: &str| {
        let path = dir.display();
        format!("council:plcp:{path}/made-up.plcp?tables={path}&notes=off&gate=off&salt=3&home=seat{options}")
    };
    let open = |options| search::agents::agent(&name(options), 0, &Rake::NONE).expect("the council");
    let (council, file, untold) = (open(""), open("&kinds=none"), open("&quiet=off"));
    let read = search::agents::council_reader(&name(""), None).expect("a council's name").expect("the council");
    let (mut others, mut all) = (0, 0);
    for s in spots() {
        let action = act(&file, &s);
        assert_eq!(act(&council, &s), action);
        let mut probs = ActionProbs::new();
        let hand = s.hole_cards(s.current_player().expect("our turn"));
        lbr::Strategy::action_probs(&*read, &PublicState::new(&s), hand, &mut probs);
        assert_eq!(probs.as_slice(), [(action, 1.0)]);
        others += (act(&untold, &s) != action) as usize;
        all += 1;
    }
    println!("{others} of {all} moves would be others if the council weren't quiet");
    assert!(others > 0, "too little to say anything");
    let why = |name: &str| search::agents::agent(name, 0, &Rake::NONE).err().expect("a refusal");
    assert!(why(&name("&read=never-all-in")).contains("read="));
    assert!(why("council:plcp:nowhere.plcp").contains("tables="));
    let path = dir.display();
    for name in [name(""), format!("plcp:{path}/made-up.plcp?tables={path}")] {
        assert!(search::agents::agent(&name, 0, &Rake::NONE).is_ok());
        let ante = search::agents::agent(&name, 100, &Rake::NONE).err().expect("a refusal");
        assert!(ante.contains("ante"), "{ante}");
    }
    fs::remove_dir_all(dir).expect("the folder goes");
}

/// Where the council makes the file's move it must be the very move that the bot alone draws there, or the two play different hands and nothing
/// can be read from their difference. Whole matches of a council without a single model, which always makes the file's move, beside the bot alone.
#[test]
fn a_council_that_does_nothing_plays_the_bots_own_hands() {
    let dir = written("draws", mixed_first_moves());
    let path = dir.display();
    let played = |name: String| {
        let mut agents = vec![search::agents::agent(&name, 0, &Rake::NONE).expect("an agent")];
        agents.extend(["random", "mixed"].map(|n| arena::bots::builtin(n).expect("a test player")));
        let mut config = arena::MatchConfig::new(&[0, 1, 2, 0, 1, 2], 300, 1_317_111_760);
        config.threads = 2;
        format!("{:?}", arena::run_match(&config, &agents).expect("a match").results.iter().map(|x| &x.bb_per_100).collect::<Vec<_>>())
    };
    let bot = played(format!("plcp:{path}/made-up.plcp?tables={path}"));
    for options in ["&kinds=none", "&quiet=off&kinds=none"] {
        assert_eq!(played(format!("council:plcp:{path}/made-up.plcp?tables={path}&notes=off&gate=off&salt=3&home=seat{options}")), bot, "{options}");
    }
    // Another draw from the same chances is another match: `home=salt` draws by the salt.
    assert_ne!(played(format!("council:plcp:{path}/made-up.plcp?tables={path}&notes=off&gate=off&salt=3&home=salt")), bot);
    fs::remove_dir_all(dir).expect("the folder goes");
}

/// By name: `council:FILE?patch=PATCH&...` and `over:...@patched:FILE|PATCH`. A made-up patch that goes all in after an open to 2.
#[test]
fn a_council_and_a_searcher_open_a_patch_by_its_name() {
    use search::patch::{Answers, Patch};
    let dir = written("patch", vec![]);
    let path = dir.display();
    let foreign = "spec:pre_hu=2x+1l,a/4.3x,a/3x,a/a pre_mw=2x+1l,a/4.3x,a/3x,a/a open_sb=2x+1l,a";
    // The second seat's answer to the open, and the opener's to a re-raise of 4.3 times with everybody else gone.
    let all_in = || Answers { actions: vec![Action::Fold, Action::RaiseTo(10_000)], chances: [0.0, 1.0].repeat(169) };
    let lines = [vec![200], vec![250, 1075, 0, 0, 0, 0]].map(|line| (line, all_in())).into_iter().collect();
    Patch::new("six-mwi", foreign, lines).unwrap().save(&dir.join("a.patch")).unwrap();
    let after = |moves: &[Action]| {
        let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table"), 1_317_111_790);
        moves.iter().for_each(|&a| s.apply(a).expect("a move"));
        s
    };
    let (near, far) = (after(&[Action::RaiseTo(200)]), after(&[Action::RaiseTo(250), Action::RaiseTo(1075), Action::Fold, Action::Fold, Action::Fold, Action::Fold]));
    let file = format!("plcp:{path}/made-up.plcp?tables={path}");
    for (only, at_near) in [("", true), ("?only=two-far", false)] {
        let council = format!("council:{file}&patch={path}/a.patch{only}&notes=off&gate=off&salt=3&home=seat&kinds=none");
        let over = format!("over:streets=river@patched:{file}|{path}/a.patch{only}");
        for name in [council, over, format!("patched:{file}|{path}/a.patch{only}")] {
            let agent = search::agents::agent(&name, 0, &Rake::NONE).expect("an agent");
            let read = search::agents::strategy(&name).expect("a strategy").strategy;
            for (s, patched) in [(&near, at_near), (&far, true)] {
                let mut probs = ActionProbs::new();
                read.action_probs(&PublicState::new(s), s.hole_cards(s.current_player().unwrap()), &mut probs);
                assert_eq!(probs.as_slice() == [(Action::RaiseTo(10_000), 1.0)], patched, "{name}: {probs:?}");
                assert_eq!(act(&agent, s) == Action::RaiseTo(10_000), patched, "{name}");
            }
        }
    }
    let why = |name: String| search::agents::agent(&name, 0, &Rake::NONE).err().expect("a refusal");
    // The council may start from the file under the patch where it is open. Without a patch there is no such file.
    let plain = format!("council:{file}&salt=3&home=seat&pays=0.06&credit=7.5&patch-open=plain&patch-pays=0.25");
    assert!(search::agents::agent(&format!("{plain}&patch={path}/a.patch"), 0, &Rake::NONE).is_ok());
    assert!(why(plain).contains("patch=PATCH"));
    assert!(why(format!("council:{file}&patch={path}/none.patch&salt=3")).contains("none.patch"));
    assert!(why(format!("council:{file}&patch={path}/a.patch?only=far&salt=3")).contains("only=far"));
    fs::remove_dir_all(dir).expect("the folder goes");
}

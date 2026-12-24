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
    act_with(agent, s, 7)
}

/// Its move at `s` when its numbers are drawn from `seed`.
fn act_with(agent: &Agent, s: &State, seed: u64) -> Action {
    let mut player = agent.player();
    let view = View::new(s, s.current_player().expect("our turn"), seed);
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

/// With search on the river its own move there is the searcher's, and drawn with the bot's own numbers too: it plays the same hands as search on
/// top of the bot, and the bot's own hands up to the first searched river.
#[test]
fn with_search_on_the_river_it_plays_the_hands_of_search_on_top_of_the_bot() {
    let dir = written("river", mixed_first_moves());
    let path = dir.display();
    let bot = format!("plcp:{path}/made-up.plcp?tables={path}");
    let (over, council) = (format!("over:streets=river&blind=0.2@{bot}"), format!("council:{bot}&notes=off&gate=off&salt=3&home=seat&kinds=none&river=0.2"));
    let open = |name: &str| search::agents::agent(name, 0, &Rake::NONE).expect("an agent");
    let (alone, searcher, both) = (open(&bot), open(&over), open(&council));

    // The first move of a hand, after so many folds, is the bot's, whatever numbers are drawn.
    let mut first = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table"), 2);
    let mut mixed = 0;
    for _ in 0..5 {
        let moves: Vec<Action> = (0..40).map(|seed| act_with(&alone, &first, seed)).collect();
        for agent in [&searcher, &both] {
            assert_eq!((0..40).map(|seed| act_with(agent, &first, seed)).collect::<Vec<_>>(), moves);
        }
        mixed += moves.iter().any(|m| *m != moves[0]) as usize;
        first.apply(Action::Fold).expect("a fold");
    }
    assert!(mixed > 0, "nothing was drawn");

    let (mut rivers, mut others) = (0, 0);
    for s in spots() {
        if s.board().len() < 5 {
            assert_eq!(act(&both, &s), act(&alone, &s));
        } else if rivers < 12 {
            rivers += 1;
            for seed in 0..10 {
                let action = act_with(&both, &s, seed);
                assert_eq!(action, act_with(&searcher, &s, seed));
                others += (action != act_with(&alone, &s, seed)) as usize;
            }
        }
    }
    assert!(rivers == 12 && others > 0, "{rivers} rivers, {others} moves that aren't the bot's");

    let played = |agent: Agent| {
        let mut agents = vec![agent];
        agents.extend(["random", "mixed"].map(|n| arena::bots::builtin(n).expect("a test player")));
        let mut config = arena::MatchConfig::new(&[0, 1, 2, 0, 1, 2], 40, 1_317_111_760);
        config.threads = 2;
        format!("{:?}", arena::run_match(&config, &agents).expect("a match").results.iter().map(|x| &x.bb_per_100).collect::<Vec<_>>())
    };
    let (alone, searcher, both) = (played(alone), played(searcher), played(both));
    assert_eq!(both, searcher);
    assert_ne!(both, alone, "no river was searched");
    fs::remove_dir_all(dir).expect("the folder goes");
}

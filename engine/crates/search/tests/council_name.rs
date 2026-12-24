//! `council:plcp:FILE?tables=DIR`: the council on the outside bot's file, opened by its name as an agent and as
//! a strategy that the attackers read. The file here is a made-up one without a single entry, so the bot
//! plays its rule everywhere, and the council has to be quiet everywhere.

use std::fs::{self, File};
use std::path::PathBuf;

use arena::{Agent, View};
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Config, Rake, State};

/// A file in the bot's format that holds nothing, and card groups that put every hand in the first one.
fn empty(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("council-name-{}-{name}", std::process::id()));
    fs::create_dir_all(&dir).expect("a folder");
    fs::write(dir.join("meta.txt"), "buckets 200 200 200\n").expect("the groups");
    // All zeros and no space on the disk.
    for (street, hands) in [("flop", 1_286_792), ("turn", 13_960_050), ("river", 123_156_254)] {
        let file = File::create(dir.join(format!("{street}.u16"))).expect("the groups");
        file.set_len(hands * 2).expect("the groups");
    }
    // The marker, no entries, one bit of the directory, no blob; then where the five parts lie.
    let end = 4096 + 3 * 8;
    let mut words = vec![0u64; end / 8];
    words[0] = u64::from_le_bytes(*b"PLCP1\0\0\0");
    words[2] = 1;
    words[4] = 4096;
    words[5..9].fill(end as u64);
    words[14] = end as u64;
    let bytes: Vec<u8> = words.iter().flat_map(|x| x.to_le_bytes()).collect();
    fs::write(dir.join("empty.plcp"), bytes).expect("the file");
    dir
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
    let dir = empty("seat");
    let name = |options: &str| {
        let path = dir.display();
        format!("council:plcp:{path}/empty.plcp?tables={path}&notes=off&gate=off&salt=3&home=seat{options}")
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
    for name in [name(""), format!("plcp:{path}/empty.plcp?tables={path}")] {
        assert!(search::agents::agent(&name, 0, &Rake::NONE).is_ok());
        let ante = search::agents::agent(&name, 100, &Rake::NONE).err().expect("a refusal");
        assert!(ante.contains("ante"), "{ante}");
    }
    fs::remove_dir_all(dir).expect("the folder goes");
}

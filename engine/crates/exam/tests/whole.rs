//! Our best bot by its whole name, with every new word in it (`docs/research/runs/pieces/README.md`): any of them can be left out, and with all of them it plays at a table where weak and
//! strong players are mixed. On small files that the test trains (nightly: they need card groups).

use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};

use arena::SessionConfig;
use blueprint::{Buckets, TableRun, TableSpec, Training};
use exam::play::{play_seen, Others};
use exam::tables::Kind;
use nlhe::{Action, Rake};
use search::patch::{Answers, Patch};

/// The page of our best bot where nobody else at the table is ours.
const NEXT: &str = include_str!("../../../../docs/research/runs/exam/told/FROZEN_NEXT.md");

const MENU: &str = "spec:pre_hu=2.5x,a/3x,a/a pre_mw=2.5x,a/3x,a/a open_sb=2.5x,a limp=none flop_hu=0.5,1 flop_mw=1 turn_hu=0.5,1 turn_mw=1 river_hu=0.5,1 river_mw=~";
const FOREIGN: &str = "spec:pre_hu=2x,a/4.3x,a/a pre_mw=2x,a/4.3x,a/a open_sb=2x,a limp=none flop_hu=1 flop_mw=~ turn_hu=1 turn_mw=~ river_hu=1 river_mw=~";

/// A small file for six at 100 blinds, practised for so many rounds.
fn small_file(tables: &Path, dir: &Path, rounds: u64) -> PathBuf {
    let training = Training { threads: 2, ..Training::default() };
    let spec = TableSpec { players: 6, stack_bb: 100, menu: MENU.into(), abstraction: tables.into(), training, ante: 0, rake: Default::default(), limp: None, share: None };
    let mut run = TableRun::open_with(spec, &dir.join(format!("run-{rounds}")), Arc::new(Buckets::load(tables).unwrap())).unwrap();
    run.train(rounds, None).unwrap();
    let path = dir.join(format!("{rounds}.bps"));
    run.export().unwrap().file.save(&path).unwrap();
    path
}

/// The new words, and the place in the name of our best bot that each comes after.
fn words(second: &str) -> [(&'static str, String); 7] {
    let sizes = "b0.25+b0.33+b0.75";
    [
        ("both:", "gear=unsure/3/50/blind-river=0.05&step=4:".into()),
        ("", "hands=posterior@river:".into()),
        ("&shout=1", "&ahead=12:2&trust=10:0.2".into()),
        ("&known=0.01", "&unless=lost".into()),
        ("&known=0.01", "&many=60/120".into()),
        ("&known=0.01", format!("&more-turn={sizes}&more-river={sizes}")),
        ("&known=0.01", format!("&adviser={second}&adviser-plays=200")),
    ]
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn our_best_bot_bears_every_new_word() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES").map(PathBuf::from) else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let dir = std::env::temp_dir().join(format!("whole-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let [ours, second, third] = [6_000, 8_000, 7_000].map(|rounds| small_file(&tables, &dir, rounds).display().to_string());
    let mend = dir.join("mend.patch");
    let all_in = Answers { actions: vec![Action::Fold, Action::RaiseTo(10_000)], chances: [0.5, 0.5].repeat(169) };
    Patch::new(MENU, FOREIGN, [(vec![200], all_in)].into_iter().collect()).unwrap().save(&mend).unwrap();

    let page = NEXT.lines().find(|x| x.starts_with("both:")).expect("the whole name on a line of its own");
    let new = words(&format!("{second}?tables={}", tables.display()));
    // The page's name has three of the words; without them it takes any of the seven.
    let bare = new[1..4].iter().fold(page.to_string(), |name, (_, word)| {
        assert_eq!(name.matches(word.as_str()).count(), 1, "{word}");
        name.replace(word.as_str(), "")
    });
    let with = |keep: &dyn Fn(usize) -> bool| {
        let mut name = bare.clone();
        for (_, (after, word)) in new.iter().enumerate().rev().filter(|x| keep(x.0)) {
            // From the last one on, so that two behind the same place stand in their order.
            let after = if after.is_empty() { "both:" } else { after };
            let at = name.find(after).expect("its place") + after.len();
            name.insert_str(at, word);
        }
        name.replace("FILE", &ours).replace("DIR", &tables.display().to_string()).replace("MEND", &mend.display().to_string())
    };
    let real = page.replace("FILE", &ours).replace("DIR", &tables.display().to_string()).replace("MEND", &mend.display().to_string());
    assert_eq!(with(&|i| (1..4).contains(&i)), real, "without the new ones it is the page's own name, letter for letter");

    let open = |name: &str| search::agents::agent(name, 0, &Rake::NONE).unwrap_or_else(|e| panic!("{e}"));
    for some in 0..1usize << new.len() {
        open(&with(&|i| some >> i & 1 == 1));
    }
    // The second file only while the council is shut: with the council's word on the river and without, and never without a council.
    let shut = with(&|_| true).replace("&adviser-plays=200", "&adviser-plays=200&adviser-when=shut");
    open(&shut);
    open(&shut.replace("gear=unsure/3/50/blind-river=0.05&step=4:hands=posterior@river:", ""));
    let alone = search::agents::agent(shut.split_once('|').unwrap().1, 0, &Rake::NONE);
    assert!(alone.err().is_some_and(|e| e.contains("adviser-when=shut")), "a searcher by itself has no council");
    // The panel's arms (`docs/research/runs/strong_map/panel/README.md`): a third file, in every form.
    for form in ["agree", "mean", "least"] {
        open(&shut.replace("&adviser-plays=200", &format!("&adviser-plays=200&adviser-and={third}?tables={}&adviser-form={form}", tables.display())));
    }
    // The files asked with three or more in, there alone or everywhere, in the real name. Beside `many=`, which thinks there, the word is refused.
    for many in ["only", "on"] {
        let asks = format!("|over:adviser={second}?tables={0}&adviser-and={third}?tables={0}&adviser-form=mean&adviser-many={many}&adviser-when=shut&", tables.display());
        open(&real.replace("|over:", &asks));
        let both = search::agents::agent(&real.replace("|over:", &format!("{asks}many=1000/2000&")), 0, &Rake::NONE);
        assert!(both.err().is_some_and(|e| e.contains("adviser-many=")), "one or the other");
    }
    // Those that lean on files, alone and with others asked beside it, as the panel's kit writes them.
    let on = |word: &str| [&second, &third].map(|file| format!("&{word}={file}?tables={}", tables.display())).concat();
    for streets in ["river", "turn+river"] {
        let lean = format!("lean=0.75&lean-streets={streets}{}&", on("lean-on"));
        open(&real.replace("|over:", &format!("|over:{lean}lean-when=shut&")));
        open(&real.replace("|over:", &format!("|over:lean=0.75&lean-streets={streets}&lean-when=shut&")));
        open(&real.replace("|over:", &format!("|over:adviser={second}?tables={0}&adviser-and={third}?tables={0}&adviser-form=mean&{lean}adviser-when=shut&lean-when=shut&", tables.display())));
        // The pieces that may go into one bot: it leans where two are in, and asks the files where three or more are.
        open(&real.replace("|over:", &format!("|over:adviser={second}?tables={0}&adviser-and={third}?tables={0}&adviser-form=mean&adviser-many=only&{lean}adviser-when=shut&lean-when=shut&", tables.display())));
    }
    // Two learned players of five are weak, the others are a strong file. Each bot plays the same 200 hands, and the one with every word plays them twice.
    let all = with(&|_| true);
    let others = || Others::Mixed(Kind::Learned, 2, open(&format!("blueprint:{second}?tables={}&read=never-all-in&map=1", tables.display())));
    let config = SessionConfig { hands: 200, ..SessionConfig::new(1_316_605, 1) };
    let play = |name: &str| {
        let hands = Mutex::new(vec![]);
        let rows = play_seen(&config, 0, &others(), &[open(name)], &|seen| hands.lock().unwrap().push((seen.hand.state.history().to_vec(), seen.won))).unwrap();
        assert!(rows.iter().all(|row| row.illegal.iter().all(|&n| n == 0)), "{name}");
        let hands = hands.into_inner().unwrap();
        assert_eq!(hands.len(), 200);
        hands
    };
    let played = play(&all);
    assert_eq!(played, play(&all));
    assert_ne!(played, play(&real), "the new words change something");
    assert!(search::gears::asked().iter().all(|&n| n > 0), "the high gear thought, too");
    std::fs::remove_dir_all(&dir).expect("the folder goes");
}

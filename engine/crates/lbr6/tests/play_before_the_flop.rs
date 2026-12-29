//! What fcpa6 needs from the file it plays (`--play`): the chances before the flop, and nothing else
//! (`docs/research/runs/outside_bot/AS_BASE.md`, "fcpa6 and R+"). A file whose numbers after the flop
//! are all wiped, or all others, gives the same result to the last bit, and so does one cut down
//! to the play before the flop (`blueprint::before_flop`), which nothing else may play. The files are made up.

use std::path::PathBuf;
use std::process::{Command, Output};
use std::sync::Arc;

use abstract_game::{Bucketer, Card, Street, TableGame};
use abstraction::{Deck, Preflop};
use arena::MatchConfig;
use blueprint::before_flop::{self, REFUSAL};
use blueprint::spec::ShareRule;
use blueprint::{
    build_table_game, quantize, FileGame, Header, Load, ReadRules, StrategyFile, TableBlueprint, TableSpec, Training,
};
use lbr6::opponents::play_before_the_flop;
use lbr6::{opponent, run, DealScore, Lbr6Config, Lbr6Match, Lbr6Setup, Opponent, Shared};

const STACK_BB: u32 = 20;
const RULES: &str = "never-all-in+near-all-in";

/// The kinds of hand before the flop with the card tables' numbers, and nine groups after it.
struct Groups(Preflop);

impl Bucketer for Groups {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 9 }
    }

    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return self.0.class(hole[0], hole[1]) as u64;
        }
        let cards = hole.iter().chain(board).map(|&c| eval::Card::from_index(c).unwrap());
        cards.fold(eval::Hand::new(), |hand, c| hand.add(c)).eval().category() as u64
    }
}

fn game(share: Option<ShareRule>) -> (TableSpec, TableGame<Groups>) {
    let spec = TableSpec {
        players: 3,
        stack_bb: STACK_BB,
        menu: "six-test".into(),
        abstraction: "/nowhere".into(),
        training: Training::default(),
        ante: 0,
        rake: Default::default(),
        limp: None,
        share,
    };
    let game = build_table_game(&spec, Groups(Preflop::with_deck(Deck::new(13)))).unwrap();
    (spec, game)
}

/// A made-up file. `seed(street)` draws the numbers of a street, `None` wipes them.
fn file(share: Option<ShareRule>, seed: impl Fn(usize) -> Option<u64>) -> (TableGame<Groups>, StrategyFile) {
    let (spec, game) = game(share);
    let layout = FileGame::layout(&game);
    let mut probs = vec![0u16; layout.slots() as usize];
    for block in 0..layout.len() as u32 {
        let Some(seed) = seed(layout.block_street(block)) else { continue };
        let n = layout.block_actions(block);
        for bucket in 0..layout.block_buckets(block) {
            let at = layout.block_start(block, bucket);
            let of = |i| (arena::mix(arena::mix(seed, block as u64), bucket * 16 + i) >> 40) as f64;
            let weights: Vec<f64> = (0..n as u64).map(of).collect();
            quantize(&weights, &mut probs[at..at + n]);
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
        visited: 0,
        slots: layout.slots(),
        iterations: 0,
        train_seconds: 0.0,
        post: None,
        snapshots: None,
    };
    (game, StrategyFile { header, probs })
}

fn played((game, file): (TableGame<Groups>, StrategyFile)) -> Shared {
    let rules = ReadRules::parse(RULES).unwrap();
    Arc::new(TableBlueprint::new(game, file).unwrap().with_read_rules(rules))
}

/// The file `file(share, Some(1))` cut down, on disk.
fn cut(name: &str, share: Option<ShareRule>) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("before-the-flop-{}-{name}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let (whole, small) = (dir.join("whole.bps"), dir.join("cut.bps"));
    file(share, |_| Some(1)).1.save(&whole).unwrap();
    before_flop::cut(&whole).unwrap().save(&small).unwrap();
    std::fs::remove_file(whole).unwrap();
    small
}

fn won(play: Shared) -> Vec<DealScore> {
    let against = played(file(None, |_| Some(9)));
    let mut config = Lbr6Config::fcpa6();
    config.equity.flop_boards = Some(30);
    let setup = Lbr6Setup::new(config, vec![Arc::clone(&against)], Some(play));
    let mut arena = MatchConfig::new(&[0; 3], 2000, 41);
    arena.stack = 100 * STACK_BB;
    let m = Lbr6Match { arena, a6: false, by_line: false };
    let (report, rows, _) = run(&setup, &[Opponent::new("made up", against)], Some("made up"), &m).unwrap();
    assert!(report.stats.local.iter().sum::<u64>() > 100, "it often got to the flop");
    rows
}

#[test]
fn fcpa6_reads_only_the_play_before_the_flop() {
    let of = |seed: &dyn Fn(usize) -> Option<u64>| won(played(file(None, seed)));
    let whole = of(&|_| Some(1));
    assert_eq!(whole, of(&|street| (street == 0).then_some(1)), "wiped after the flop");
    assert_eq!(whole, of(&|street| Some(if street == 0 { 1 } else { 2 })), "others after the flop");
    assert_ne!(whole, of(&|street| Some(if street == 0 { 2 } else { 1 })), "others before it");
}

/// Also when the whole file shares its numbers after the flop between situations.
#[test]
fn a_file_cut_down_to_it_gives_the_same_result() {
    for (name, share) in [("own", None), ("shared", Some(ShareRule::Spr6))] {
        let whole = won(played(file(share.clone(), |_| Some(1))));
        let path = cut(name, share);
        for load in [Load::Read, Load::Map] {
            let spec = format!("blueprint:{}?read={RULES}", path.display());
            let small = play_before_the_flop(&spec, None, load).unwrap();
            assert_eq!(whole, won(small.strategy), "{name}, {load:?}");
        }
    }
}

#[test]
fn nobody_else_may_play_a_cut_file() {
    let path = cut("refused", None);
    let spec = format!("blueprint:{}", path.display());
    let refused = |e: Option<String>, what: &str| {
        let e = e.unwrap_or_else(|| panic!("{what} opened it"));
        assert!(e.contains(REFUSAL), "{what}: {e}");
    };
    refused(TableBlueprint::open(&path, None, Load::Map).err().map(|e| e.to_string()), "a seat");
    let route = format!("{0};{0}", path.display());
    refused(blueprint::open_route(&route, Load::Map).err(), "a route");
    for prefix in ["", "no-own-limp:", "cut:0.1:", "force:limp-utg:"] {
        let spec = format!("{prefix}{spec}");
        refused(opponent(&spec, None, Load::Map).err(), &spec);
        assert!(play_before_the_flop(&spec, None, Load::Map).is_ok(), "{spec}");
    }
}

#[test]
#[should_panic(expected = "holds only the play before the flop")]
fn asked_after_the_flop_it_stops() {
    let small: Shared = Arc::new(before_flop::open(&cut("asked", None), Load::Read).unwrap());
    let mut config = Lbr6Config::named("play6").unwrap();
    config.equity.flop_boards = Some(30);
    let setup = Lbr6Setup::new(config, vec![Arc::new(lbr::AlwaysCall)], Some(small));
    let mut arena = MatchConfig::new(&[0; 3], 50, 41);
    arena.stack = 100 * STACK_BB;
    arena.threads = 1;
    let m = Lbr6Match { arena, a6: false, by_line: false };
    let _ = run(&setup, &[Opponent::new("call", Arc::new(lbr::AlwaysCall))], Some("cut"), &m);
}

#[test]
fn the_program_takes_it_for_play_and_only_with_settings_like_fcpa6() {
    let small = format!("blueprint:{}", cut("program", None).display());
    let run = |settings: &str, against: &str, play: &str| -> Output {
        let mut c = Command::new(env!("CARGO_BIN_EXE_lbr6"));
        c.args(["--settings", settings, "--against", against, "--play", play, "--players", "3", "--stack-bb", "20"]);
        c.args(["--deals", "20", "--flop-boards", "30", "--a6", "off"]).output().unwrap()
    };
    let fine = run("fcpa6", "call", &small);
    assert!(fine.status.success(), "{}", String::from_utf8_lossy(&fine.stderr));
    for (settings, against, play) in [("play6", "call", &*small), ("fcpa6", &*small, "call"), ("wide-t", &*small, "call")] {
        let out = run(settings, against, play);
        assert!(!out.status.success(), "{settings} against {against}");
        assert!(String::from_utf8_lossy(&out.stderr).contains(REFUSAL), "{settings} against {against}");
    }
}

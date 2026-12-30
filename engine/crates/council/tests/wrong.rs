//! Players with a wrong goal (`council::wrong`): they do what their file says and what the council expects of them, and nobody sits by them who wasn't
//! asked for. The files are made up, and so are their card groups.

use std::path::Path;
use std::sync::Arc;

use abstract_game::{Bucketer, Goal, TableGame};
use arena::{mix, play_sessions, SessionConfig};
use blueprint::{build_table_game, quantize, FileGame, Header, StrategyFile, TableBlueprint, TableSpec, Training};
use council::agent::{agent, Council, Named, Trial};
use council::cards::{mask, Starts};
use council::dice::Dice;
use council::fitted::Fit;
use council::models::{Boards, Kind, Memo, Model};
use council::spot::{Did, Seen, SEATS};
use council::wrong::{open, pretend, Wrong};
use council::File;
use nlhe::{Action, Card, Config, State, Street};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// The starting hands in an order of their own, and nine groups by the kind of hand after the flop.
struct Groups;

impl Bucketer for Groups {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 9 }
    }

    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() {
            return 168 - abstract_game::preflop_class(hole) as u64;
        }
        let cards = hole.iter().chain(board).map(|&c| eval::Card::from_index(c).unwrap());
        cards.fold(eval::Hand::new(), |hand, c| hand.add(c)).eval().category() as u64
    }
}

/// A made-up player. Every fifth decision point has nothing stored.
fn player(seed: u64) -> Wrong {
    let goal = Goal { curious: 0.25, ..Goal::default() };
    let spec = TableSpec {
        players: SEATS,
        stack_bb: 100,
        menu: "six-test".into(),
        abstraction: "/nowhere".into(),
        training: Training { goal: Some(goal), ..Training::default() },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let game: TableGame<Groups> = build_table_game(&spec, Groups).unwrap();
    let layout = FileGame::layout(&game);
    let mut probs = vec![0u16; layout.slots() as usize];
    for block in (0..layout.len() as u32).filter(|x| x % 5 != 4) {
        let n = layout.block_actions(block);
        for bucket in 0..layout.block_buckets(block) {
            let at = layout.block_start(block, bucket);
            let of = |i| (mix(mix(seed, block as u64), bucket * 16 + i) >> 40) as f64;
            quantize(&(0..n as u64).map(of).collect::<Vec<f64>>(), &mut probs[at..at + n]);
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
    Wrong::new("made up", TableBlueprint::new(game, StrategyFile { header, probs }).unwrap())
}

/// Spots of hands in which everybody plays by chance.
fn spots(count: usize) -> Vec<State> {
    let table = Config::new(&[10_000; SEATS], 50, 100, 0, 0).expect("a table");
    let mut spots = vec![];
    for hand in 0.. {
        let mut dice = Dice::new(mix(7, hand));
        let mut s = State::from_seed(&table, dice.next());
        while let Some(p) = s.current_player() {
            if dice.unit() < 0.3 {
                spots.push(s.clone());
            }
            if spots.len() == count {
                return spots;
            }
            let legal = s.legal_actions();
            let x = dice.unit();
            let action = match legal.raise {
                Some(r) if x < 0.15 => Action::RaiseTo((s.max_bet() + (s.pot() + s.max_bet() - s.bets()[p]) / 2).clamp(r.min_to, r.max_to)),
                _ if legal.check => Action::Check,
                _ if x < 0.75 => Action::Call,
                _ => Action::Fold,
            };
            s.apply(action).expect("a legal move");
        }
    }
    unreachable!()
}

/// What a player does with a hand is what the council expects it to do with it: at spots its file knows, at spots it doesn't, and off the menu; and the
/// same for one with corrections.
#[test]
fn a_player_does_what_is_expected_of_it() {
    let who = Arc::new(player(3));
    assert_eq!((who.goal.curious, who.name.as_str()), (0.25, "made up"));
    let plain = Model::Wrong(Arc::clone(&who));
    let fit = Fit { by: std::array::from_fn(|i| if i % 2 == 0 { 0.6 } else { -0.5 }), floor: 0.02, ..Fit::default() };
    let fitted = Model::Fitted(Arc::new(plain.clone()), fit);
    let (mut known, mut later) = (0, 0);
    for (i, s) in spots(24).iter().enumerate() {
        let hand = s.hole_cards(s.current_player().unwrap());
        let mut boards = Boards::default();
        boards.see(s.board());
        known += who.knows(s, hand) as usize;
        later += !s.board().is_empty() as usize;
        for model in [&plain, &fitted] {
            let expected = [Did::Fold, Did::Check, Did::Call, Did::Raise].map(|did| {
                let action = [Action::Fold, Action::Check, Action::Call, Action::RaiseTo(0)][did as usize];
                model.chance(&boards, &Seen::new(s, action), Starts::get().at(hand))
            });
            let mut done = [0.0; 4];
            let legal = s.legal_actions();
            for k in 0..4000 {
                let action = model.act(s, hand, &mut Memo::default(), &mut Dice::new(mix(i as u64, k)));
                assert!(s.clone().apply(action).is_ok(), "{action:?} at {s:?}");
                done[Did::of(action) as usize] += 1.0 / 4000.0;
            }
            for (did, (done, expected)) in done.iter().zip(expected).enumerate() {
                let allowed = [legal.fold, legal.check, legal.call.is_some(), legal.raise.is_some()][did];
                assert!(allowed || *done == 0.0, "spot {i}, {did}: {done}, {legal:?}");
                // Nobody is as strict as a file: a move it never makes is still given a small chance.
                assert!(!allowed || (done - expected).abs() < 0.05, "spot {i}, {did}: {done} and {expected}, {legal:?}");
            }
        }
    }
    assert!(known > 5 && known < 24 && later > 5, "{known} known, {later} after the flop");
}

/// All hands at once, before the flop and after it, are one hand at a time; and hands that touch the board stay away.
#[test]
fn a_range_is_its_hands() {
    let who = Model::Wrong(Arc::new(player(4)));
    for s in spots(12) {
        let mut boards = Boards::default();
        boards.see(s.board());
        let o = Seen::new(&s, if s.legal_actions().check { Action::Check } else { Action::Call });
        let hands = &Starts::get().hands;
        let mut weights: Vec<f64> = hands.iter().map(|h| if mask(h) & mask(s.board()) == 0 { 1.0 } else { 0.0 }).collect();
        who.weigh(&boards, &o, &mut weights);
        for i in (0..hands.len()).step_by(97) {
            let one = if weights[i] == 0.0 { 0.0 } else { who.chance(&boards, &o, i) };
            assert_eq!(weights[i], one);
        }
    }
}

/// No council has the fifth kind unless its name asks for it and says where it is. With it, it plays legal moves, and other ones than without.
#[test]
fn a_council_has_them_only_if_asked() {
    assert_eq!(Kind::ALL.map(Kind::letter), ['G', 'T', 'D', 'R']);
    assert_eq!(Named::parse("f?salt=1").unwrap().options.kinds, Kind::ALL);
    assert!(Named::parse("f?kinds=GW").is_err() && Named::parse("f?wrong=/there").is_err());
    assert!(open(Path::new("/nobody/there")).unwrap_err().contains("/nobody/there"));
    let dir = Path::new("/made/up/for/a/test");
    pretend(dir, (5..8).map(|seed| Arc::new(player(seed))).collect());
    let council = |words: &str| {
        let (trial, words) = Trial::split(words).expect("a trial");
        let options = Named::parse(&format!("f?salt=1&home=seat&{words}")).expect("a name").options;
        agent("council", Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial)))
    };
    let arms = ["agree=off&margin=0&hedge=0&gate=off&kinds=T", "agree=off&margin=0&hedge=0&gate=off&kinds=TW&wrong=/made/up/for/a/test"].map(council);
    let config = SessionConfig { hands: 12, threads: 4, ..SessionConfig::new(1_317_111, 4) };
    let table = |_| ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"].map(|x| arena::simbots::agent(x).expect("a bot")).to_vec();
    let rows = play_sessions(&config, &arms, &table, &|_| {}).expect("a table");
    assert!(rows.iter().all(|r| r.illegal == [0, 0]), "{rows:?}");
    assert!(rows.iter().any(|r| r.bb_per_100[0] != r.bb_per_100[1]), "they have a say: {rows:?}");
}

//! A file with a patch as the learner's opponent: it answers a foreign raise from the patch and everything else as the file does, and its menu is the file's.

use std::collections::HashMap;
use std::sync::Arc;

use abstract_game::{preflop_class, Bucketer, TableGame};
use blueprint::{table_menus, StrategyFile, TableBlueprint};
use cfr::{Mccfr, MccfrConfig, Sampling, Solver};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::patch::{Answers, Line, Patch, Patched};

const OURS: &str = "spec:pre_hu=2.5x,a/a pre_mw=2.5x,a/a open_sb=2.5x,a limp=none flop_hu=1 flop_mw=~ turn_hu=~ turn_mw=~ river_hu=~ river_mw=~";
const FOREIGN: &str = "spec:pre_hu=6x,a/a pre_mw=6x,a/a open_sb=6x,a limp=none flop_hu=1 flop_mw=~ turn_hu=~ turn_mw=~ river_hu=~ river_mw=~";

/// The 169 starting hands, then one group.
#[derive(Clone, Copy, Debug, Default)]
struct Classes;

impl Bucketer for Classes {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 1 }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() { preflop_class(hole) as u64 } else { 0 }
    }
}

fn chances(s: &(impl Strategy + ?Sized), state: &State, hand: [Card; 2]) -> Vec<(Action, f64)> {
    let mut out = ActionProbs::new();
    s.action_probs(&PublicState::new(state), hand, &mut out);
    out.as_slice().to_vec()
}

#[test]
fn a_patched_file_answers_by_the_patch_and_has_the_files_menu() {
    let game = || TableGame::new(6, 100, &table_menus(OURS).unwrap(), Classes, 1 << 24).unwrap();
    let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, 5));
    solver.run(300);
    let file = Arc::new(TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap());
    // The first player raises to 6 blinds; the next one always calls, says the patch.
    let actions = vec![Action::Fold, Action::Call, Action::RaiseTo(10_000)];
    let calls = Answers { actions, chances: [0.0, 1.0, 0.0].repeat(169) };
    let patch = Patch::new(OURS, FOREIGN, HashMap::<Line, Answers>::from([(vec![600], calls)])).unwrap();
    let under: Arc<dyn Strategy + Send + Sync> = file.clone();
    let patched: Arc<Patched> = Arc::new(Patched { file: under, patch });
    let target = abr6::target::with_patch(patched, file.clone());
    let mut state = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), 1);
    let hand = [0, 14];
    assert_eq!(chances(&*target, &state, hand), chances(&*file, &state, hand), "nobody has raised yet");
    assert_eq!(target.menu(&PublicState::new(&state)), file.menu_actions(&PublicState::new(&state)));
    state.apply(Action::RaiseTo(600)).unwrap();
    assert_eq!(chances(&*target, &state, hand), [(Action::Call, 1.0)]);
    assert_ne!(chances(&*target, &state, hand), chances(&*file, &state, hand));
    let menu = target.menu(&PublicState::new(&state)).expect("a menu");
    assert_eq!(Some(menu), file.menu_actions(&PublicState::new(&state)));
}

//! What `docs/research/runs/council/reading` measures: models fitted to a player during a session, and softer weights, with a floor or without. They are trials, off in
//! every council that has a name.

use std::sync::Arc;

use arena::{play_sessions, SessionConfig, SessionRow};
use council::agent::{agent, Council, Named, Trial};
use council::cards::{mask, Starts};
use council::fitted::{Fit, Pull, QUESTIONS};
use council::invented::LEAST;
use council::models::{library, Boards, Kind, Model};
use council::spot::Seen;
use council::File;
use nlhe::{Action, Config, Deal, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// Before the flop, with and without a raise; after it, with and without a bet.
fn spots() -> Vec<State> {
    let hole = [[0, 13], [1, 14], [2, 15], [3, 16], [4, 17], [5, 18]];
    let deal = Deal::new(&hole, [30, 37, 44, 51, 25]).expect("different cards");
    let mut s = State::new(&Config::new(&[20_000; 6], 50, 100, 0, 0).expect("a table"), deal).expect("a hand");
    let mut all = vec![s.clone()];
    let moves = [Action::RaiseTo(300), Action::Call, Action::Fold, Action::Fold, Action::Fold, Action::Fold, Action::RaiseTo(400), Action::Call, Action::Check];
    for m in moves {
        s.apply(m).expect("a legal move");
        all.push(s.clone());
    }
    all
}

/// By hand: the chance of each of the four moves at `s`.
fn chances(model: &Model, s: &State) -> Vec<[f64; 4]> {
    let mut boards = Boards::default();
    boards.see(s.board());
    let legal = s.legal_actions();
    let live: Vec<usize> = (0..1326).filter(|&i| mask(&Starts::get().hands[i]) & mask(s.board()) == 0).collect();
    let mut all = vec![[0.0; 4]; live.len()];
    for (k, action) in [Action::Fold, Action::Check, Action::Call, Action::RaiseTo(s.max_bet() + 100)].into_iter().enumerate() {
        if (k < 1 && legal.check) || (k == 1 && !legal.check) || (k == 2 && legal.call.is_none()) {
            continue;
        }
        let mut weights = vec![0.0; 1326];
        live.iter().for_each(|&i| weights[i] = 1.0);
        model.weigh(&boards, &Seen::new(s, action), &mut weights);
        live.iter().zip(&mut all).for_each(|(&i, x)| x[k] = weights[i]);
    }
    all
}

/// With nothing learned a fitted model is the model. With corrections its chances still sum to 1, and it does more of what it was told.
#[test]
fn a_fitted_model_is_the_model_until_it_has_learned() {
    let spots = spots();
    assert_eq!(spots.iter().map(|s| s.street().index()).collect::<Vec<_>>(), [0, 0, 0, 0, 0, 0, 1, 1, 2, 2]);
    for (kind, models) in library(&Kind::ALL, 1, None).iter().enumerate() {
        for model in [&models[0], &models[7]] {
            let with = |by: f64, floor: f64| Model::Fitted(Arc::new(model.clone()), Fit { by: [by; QUESTIONS], floor, cut: 0.0 });
            let (mut more, mut less) = (0.0, 0.0);
            for s in &spots {
                let plain = chances(model, s);
                for (a, b) in plain.iter().zip(chances(&with(0.0, 0.0), s)) {
                    // Three kinds give no move less than a chance of LEAST, so what is left for the third one is off by two of them at most.
                    assert!(a.iter().zip(&b).all(|(a, b)| (a - b).abs() < 2.0 * LEAST + 1e-3), "kind {kind}: {a:?} {b:?}");
                }
                let raises = |x: &[[f64; 4]]| x.iter().map(|x| x[3]).sum::<f64>();
                for x in chances(&with(1.5, 0.02), s) {
                    assert!((x.iter().sum::<f64>() - 1.0).abs() < 1e-9 && x.iter().all(|&x| x >= 0.0), "kind {kind}: {x:?}");
                }
                more += raises(&chances(&with(1.5, 0.0), s)) - raises(&plain);
                less += raises(&plain) - raises(&chances(&with(-1.5, 0.0), s));
            }
            assert!(more > 0.0 && less > 0.0, "kind {kind}: {more} {less}");
        }
    }
}

const CORE: &str = "salt=1&home=seat&kinds=TD&gate=off&margin=0&hedge=0";

fn play(words: &[&str], sessions: u64, threads: usize) -> Vec<SessionRow> {
    let arms: Vec<_> = words
        .iter()
        .map(|x| {
            let (trial, rest) = Trial::split(x).expect("a trial");
            let options = Named::parse(&format!("file?{rest}")).expect("options").options;
            agent("council", Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial)))
        })
        .collect();
    let config = SessionConfig { hands: 12, threads, ..SessionConfig::new(1_317_881, sessions) };
    let bots = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
    let table = |_| bots.iter().map(|name| arena::simbots::agent(name).expect("a bot")).collect();
    play_sessions(&config, &arms, &table, &|_| {}).expect("a table")
}

/// Every candidate plays legal moves, the same ones on any number of threads, and not those of the council it stands beside.
#[test]
fn the_candidates_play_and_repeat() {
    let words = ["agree=off", "agree=off&within=0.1&between=15", "agree=off&pull=1:1:0.05", "pool=on", "pool=on&within=15&between=0.1", "pool=on&within=0.3&between=0.1&pull=1:1:0.05", "agree=off&pull=1:1:0.05:0.5:0.75", "agree=off&pull=1:1:0.05:0:0"];
    let words = words.map(|x| format!("{CORE}&{x}"));
    let words = words.each_ref().map(|x| x.as_str());
    let rows = play(&words, 6, 4);
    assert!(rows.iter().all(|r| r.illegal == [0; 8] && r.bb_per_100[7] == r.bb_per_100[2]), "{rows:?}");
    assert_eq!(rows, play(&words, 6, 1));
    for (candidate, beside) in [(1, 0), (2, 0), (4, 3), (5, 3), (6, 2)] {
        assert!(rows.iter().any(|r| r.bb_per_100[candidate] != r.bb_per_100[beside]), "{}", words[candidate]);
    }
}

/// Kinds that have the more say the better they foretold: with a whole equal say kept for each it is the plain average again, and with none kept it is
/// the say alone. In between it is neither.
#[test]
fn every_kind_keeps_its_part_of_an_equal_say() {
    let words = ["agree=off&between=0", "agree=off&between=0.3&keep=1", "agree=off&between=0.3", "agree=off&between=0.3&keep=0", "agree=off&between=0.3&keep=0.5"];
    let words = words.map(|x| format!("{CORE}&{x}"));
    let rows = play(&words.each_ref().map(|x| x.as_str()), 6, 4);
    assert!(rows.iter().all(|r| r.illegal == [0; 5] && r.bb_per_100[0] == r.bb_per_100[1] && r.bb_per_100[2] == r.bb_per_100[3]), "{rows:?}");
    assert!([0, 2].iter().all(|&i| rows.iter().any(|r| r.bb_per_100[4] != r.bb_per_100[i])), "{rows:?}");
}

/// Only the fitted models can be asked for by a name (29 December 2026, to measure them), and that name can't sit an exam yet (`NOT_IN_AN_EXAM` in
/// `tools/exam/make_config.py`). Without its words nothing changes.
#[test]
fn a_name_asks_for_no_better_reading_but_fitted_models() {
    for word in ["within=0.1", "between=0.1", "keep=0.25"] {
        assert!(Named::parse(&format!("file?salt=1&home=seat&{word}")).is_err(), "{word}");
    }
    let named = Named::parse("file?salt=1&home=seat&pull=1:1:0.05").expect("a name").trial;
    assert_eq!(named, Trial { pull: Some(Pull { before: 1.0, after: 1.0, floor: 0.05, share: 0.0, cut: 0.0 }), ..Trial::default() });
    let (trial, rest) = Trial::split("salt=1&within=0.1&between=0.2&pull=0.5:1:0.05").expect("a trial");
    let pull = Some(Pull { before: 0.5, after: 1.0, floor: 0.05, share: 0.0, cut: 0.0 });
    assert_eq!((trial, rest.as_str()), (Trial { within: 0.1, between: Some(0.2), pull, ..Trial::default() }, "salt=1"));
    assert!(["within=-2", "between=-1", "keep=2", "pull=1", "pull=1:1:0.5", "pull=1:1:a", "pull=1:1:0:1", "pull=1:1:0:1:0", "pull=1:1:0:0.5:0:0"].iter().all(|x| Trial::split(x).is_err()));
    let usual = Trial::default();
    assert_eq!((usual.within, usual.between, usual.keep, usual.pull), (1.0, None, 0.0, None));
}

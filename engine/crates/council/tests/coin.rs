//! `coin=X`: where our file itself mixes moves, the council's models choose among them from the first hand on, with no gate, no price and no account
//! (`docs/research/runs/council/alone/loaded_coin/README.md`).

use std::sync::Arc;

use council::agent::{Coin, Council, Falls, Known, Named, Trial};
use council::cards::{mask, Starts};
use council::dice::Dice;
use council::fixed::{turned, Asked, Clock, Followed};
use council::seated::AsSeated;
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, State};

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// Our best bot's words on two kinds of model, and the word after them.
const B: &str = "file?salt=1&home=seat&kinds=TD&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02";

/// With the words that only a trial may hold, too.
fn council(name: &str) -> Arc<Council> {
    let (trial, rest) = Trial::split(name.strip_prefix("file?").expect("a file")).unwrap_or_else(|e| panic!("{name}: {e}"));
    let named = format!("file?{rest}");
    let options = Named::parse(&named).unwrap_or_else(|e| panic!("{name}: {e}")).options;
    Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial))
}

/// Spots of hands between six who play the toy file and stay in more often, each with the button in the first chair.
fn spots(count: u64) -> Vec<State> {
    let game = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut all = vec![];
    for number in 0..count {
        let mut s = State::from_seed(&game, 1_318_270_000 + number);
        let mut dice = Dice::new(number);
        while let Some(p) = s.current_player() {
            all.push(turned(&s));
            let mut probs = ActionProbs::new();
            toy::Toy.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
            let action = probs.sample(dice.unit()).expect("a move");
            let stays = action == Action::Fold && dice.unit() < 0.4;
            s.apply(if stays { Action::Call } else { action }).expect("a legal move");
        }
    }
    all
}

/// The file's moves with our hand at `s`, each with its share.
fn shares(s: &State) -> Vec<(Action, f64)> {
    let mut probs = ActionProbs::new();
    toy::Toy.chances(&PublicState::new(s), s.hole_cards(s.current_player().expect("our turn")), &mut probs);
    probs.as_slice().iter().copied().filter(|x| x.1 > 0.0).collect()
}

/// What the council, which knows nobody, does for each of `homes`, and what it noted while it did.
fn answers(council: &Council, s: &State, homes: &[Action]) -> (Vec<Action>, Followed) {
    let known: Known = [None; 6];
    let mut followed = Followed::default();
    council.follow(&mut followed, s, &known);
    let asked = [Asked { hand: s.hole_cards(s.current_player().expect("our turn")), homes: homes.to_vec() }];
    (council.answer(s, &asked, &mut followed, &known, &Clock::default()).remove(0), followed)
}

#[test]
fn the_word_is_read_with_its_rules() {
    let of = |x: &str| Named::parse(&format!("{B}&coin={x}")).map(|named| named.trial.coin);
    assert_eq!(of("0.2"), Ok(Some(Coin { share: 0.2, hedge: None, blind: false, falls: Falls::Everywhere })));
    assert_eq!(of("0.1:0"), Ok(Some(Coin { share: 0.1, hedge: Some(0.0), blind: false, falls: Falls::Everywhere })));
    assert_eq!(of("0.2:blind"), Ok(Some(Coin { share: 0.2, hedge: None, blind: true, falls: Falls::Everywhere })));
    assert_eq!(of("0.2@before"), Ok(Some(Coin { share: 0.2, hedge: None, blind: false, falls: Falls::Before })));
    assert_eq!(of("0.2:0@thinking"), Ok(Some(Coin { share: 0.2, hedge: Some(0.0), blind: false, falls: Falls::Thinking })));
    assert_eq!((of("off"), Trial::default().coin), (Ok(None), None));
    for wrong in ["", "on", "0", "0.6", "nan", "-0.2", "0.2:", "0.2:2", "0.2:0:0", "0.2:0:blind:0", "blind", "0.2@", "0.2@flop"] {
        assert!(of(wrong).is_err(), "coin={wrong} was taken");
    }
    for beside in ["second=other&second-pays=0.1"] {
        assert!(Named::parse(&format!("{B}&{beside}")).is_ok() && Named::parse(&format!("{B}&{beside}&coin=0.2")).is_err(), "{beside}");
    }
}

/// Nobody is known, so without the word the council is shut and plays the file's every move.
#[test]
fn only_moves_that_the_file_makes_often_enough_are_chosen_and_nothing_is_booked() {
    let (plain, spots) = (council(B), spots(30));
    let mut turned_by = vec![];
    for share in [0.1, 0.2, 0.4] {
        let loaded = council(&format!("{B}&coin={share}"));
        let (mut turned, mut one_way) = (0, 0);
        for s in &spots {
            let file = shares(s);
            let homes: Vec<Action> = file.iter().map(|x| x.0).collect();
            assert_eq!(answers(&plain, s, &homes).0, homes, "the council without the word is shut");
            let (moves, followed) = answers(&loaded, s, &homes);
            let often: Vec<Action> = file.iter().filter(|x| x.1 >= share - 1e-9).map(|x| x.0).collect();
            for (home, a) in homes.iter().zip(&moves).filter(|x| x.0 != x.1) {
                assert!(often.contains(a), "{home:?} became {a:?}, and the file plays {file:?}");
                turned += 1;
            }
            one_way += (often.len() > 1 && moves.iter().all(|a| *a == moves[0])) as usize;
            // Neither the price nor the gate nor the bot with both may take it for an open council.
            assert!(!followed.open.contains(&true) && !followed.judged && !followed.beside);
        }
        assert!(turned > 10 && one_way > 0, "share {share}: {turned} moves turned, {one_way} mixes became one move");
        turned_by.push(turned);
    }
    assert!(turned_by[0] > turned_by[1] && turned_by[1] > turned_by[2], "{turned_by:?}");
}

/// Where the models see no gain that is clear enough, the dice have decided.
#[test]
fn the_die_decides_where_no_difference_is_clear() {
    let unsure = council(&format!("{B}&margin=10&coin=0.2"));
    let usual = council(&format!("{B}&coin=0.2"));
    let (mut left, mut whole) = (0, 0);
    for s in &spots(12) {
        let homes: Vec<Action> = shares(s).iter().map(|x| x.0).collect();
        let kept = |council: &Council| answers(council, s, &homes).0.iter().zip(&homes).filter(|x| x.0 == x.1).count();
        (left, whole) = (left + homes.len() - kept(&unsure), whole + homes.len() - kept(&usual));
    }
    assert!(left == 0 && whole > 5, "{left} moves turned by a margin of ten standard errors, {whole} by the usual one");
}

/// Open, it goes on from the coin's move as the council without the word goes on from the file's.
#[test]
fn an_open_council_goes_on_from_the_coins_move() {
    let words = "file?salt=1&home=seat&kinds=TD&notes=off&gate=off&agree=off&bluffs=off&sizes=agree";
    let (plain, shut) = (council(words), council(&format!("{B}&coin=0.2&pull=0:0:0.03")));
    let loaded = council(&format!("{words}&coin=0.2"));
    let mut other = 0;
    for s in &spots(12) {
        let homes: Vec<Action> = shares(s).iter().map(|x| x.0).collect();
        // Without notes the fitted models are the library's own, so the shut council loads the coin in the same way.
        let first = answers(&shut, s, &homes).0;
        let (moves, followed) = answers(&loaded, s, &homes);
        assert_eq!(moves, answers(&plain, s, &first).0);
        assert!(followed.judged, "the open council has judged");
        other += (moves != answers(&plain, s, &homes).0) as usize;
    }
    assert!(other > 3, "{other}");
}

/// For whoever reads the bot as a strategy: it isn't the file among strangers, and every hand gets the answer that it gets at the table.
#[test]
fn whoever_reads_it_sees_the_coins_side() {
    let loaded = council(&format!("{B}&coin=0.2"));
    assert!(council(B).is_shut_to_strangers() && !loaded.is_shut_to_strangers());
    assert!(council(&format!("{B}&coin=0.2&moves=off")).is_shut_to_strangers(), "a council that only keeps its notes plays the file");
    let read = AsSeated::new(Arc::clone(&loaded), None);
    let mut other = 0;
    for s in spots(8).iter().step_by(3) {
        let (public, board) = (PublicState::new(s), mask(s.board()));
        let hands: Vec<_> = Starts::get().hands.iter().copied().filter(|h| board & mask(h) == 0).step_by(37).collect();
        for action in council::rule::moves(s).into_iter().chain(shares(s).iter().map(|x| x.0)) {
            let mut all = vec![0.0; hands.len()];
            read.action_prob_for_range(&public, action, &hands, &mut all);
            for (hand, p) in hands.iter().zip(all) {
                let (mut file, mut one) = (ActionProbs::new(), ActionProbs::new());
                toy::Toy.chances(&public, *hand, &mut file);
                AsSeated::new(Arc::clone(&loaded), None).action_probs(&public, *hand, &mut one);
                let of = |x: &ActionProbs| x.as_slice().iter().filter(|x| x.0 == action).map(|x| x.1).sum::<f64>();
                assert!((of(&one) - p).abs() < 1e-12, "{action:?} alone {}, among all {p}", of(&one));
                other += ((of(&file) - p).abs() > 1e-9) as usize;
            }
        }
    }
    assert!(other > 20, "{other}");
}

/// For the ruler's own test: the blind coin asks nobody, turns only among the moves that the file makes often, and leaves its mix as it is.
#[test]
fn a_blind_coin_turns_often_and_changes_no_mix() {
    let blind = council(&format!("{B}&coin=0.2:blind"));
    let (mut turned, mut asked, mut less, mut spread) = (0, 0, 0.0, 0.0);
    for s in spots(400) {
        let shares = shares(&s);
        let often = |a: Action| shares.iter().any(|x| x.0 == a && x.1 >= 0.2 - 1e-9);
        let homes: Vec<Action> = shares.iter().map(|x| x.0).collect();
        let (moves, followed) = answers(&blind, &s, &homes);
        assert!(followed.open == [false; 6] && !followed.judged);
        let whole: f64 = shares.iter().filter(|x| often(x.0)).map(|x| x.1).sum();
        let first = shares.iter().find(|x| often(x.0)).expect("one of five moves at most is rarer than that").0;
        for ((home, _), a) in shares.iter().zip(&moves) {
            assert!(if often(*home) { often(*a) } else { a == home }, "{home:?} became {a:?}");
            if often(*home) && shares.iter().filter(|x| often(x.0)).count() > 1 {
                let chance = shares.iter().find(|x| x.0 == first).expect("it is one").1 / whole;
                (asked, turned) = (asked + 1, turned + u32::from(a != home));
                (less, spread) = (less + f64::from(u8::from(*a == first)) - chance, spread + chance * (1.0 - chance));
            }
        }
    }
    assert!(turned * 10 > asked * 2 && less.abs() < 4.0 * spread.sqrt(), "{turned} of {asked}, off by {less} where {} is usual", spread.sqrt());
}

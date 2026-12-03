//! The census (`search::census`, ROADMAP 4.2 and 4.5, (b)'s cost): the decisions by round and
//! by the players at the round's start on hands set by hand, and the scorer that records them,
//! which leaves the match's figures as the arena's own.

use arena::{bots, AllInEquity, MatchConfig};
use nlhe::{Action, Config, Deal, State};
use search::census::{CensusScorer, Decisions};

/// A six-max hand at 100 big blinds (blinds 50 and 100), the button in seat `button`.
fn hand(stacks: &[u32], button: usize, seed: u64) -> State {
    let config = Config::new(stacks, 50, 100, 0, button).unwrap();
    State::new(&config, Deal::from_seed(seed, stacks.len(), button)).unwrap()
}

fn play(state: &mut State, actions: &[Action]) {
    for &a in actions {
        state.apply(a).unwrap();
    }
}

use Action::{Call, Check, Fold, RaiseTo};

#[test]
fn decisions_count_by_round_and_the_players_at_its_start() {
    let mut d = Decisions::default();
    // 1. Everyone folds to the big blind: five preflop decisions with six dealt in.
    let mut a = hand(&[10_000; 6], 0, 11);
    play(&mut a, &[Fold, Fold, Fold, Fold, Fold]);
    assert!(a.is_terminal());
    d.record(&a);
    assert_eq!(d.by_round[0][6], 5);
    // 2. A three-way flop; one folds on the flop, two see the turn, one folds there. The
    // flop's four decisions count at three players, the turn's two at two.
    let mut b = hand(&[10_000; 6], 0, 12);
    play(&mut b, &[Fold, RaiseTo(250), Fold, Call, Fold, Call]);
    play(&mut b, &[Check, RaiseTo(400), Fold, Call]);
    play(&mut b, &[RaiseTo(800), Fold]);
    assert!(b.is_terminal());
    d.record(&b);
    // 3. Heads-up all in before the flop: no decision after it.
    let mut c = hand(&[10_000; 6], 0, 13);
    play(&mut c, &[Fold, Fold, Fold, RaiseTo(10_000), Fold, Call]);
    assert!(c.is_terminal());
    d.record(&c);

    assert_eq!(d.by_round[0][6], 5 + 6 + 6);
    assert_eq!(d.round(0), 17);
    assert_eq!((d.by_round[1][3], d.round(1)), (4, 4));
    assert_eq!((d.by_round[2][2], d.round(2)), (2, 2));
    assert_eq!(d.round(3), 0);
    assert_eq!((d.multiway(1), d.multiway(2)), (4, 0));

    // Adding is counting both; the JSON form reads back the same.
    let mut twice = d.clone();
    twice.add(&d);
    assert_eq!(twice.round(0), 34);
    let back: Decisions = serde_json::from_str(&serde_json::to_string(&d).unwrap()).unwrap();
    assert_eq!(back, d);
}

#[test]
fn the_census_scorer_records_every_hand_and_changes_no_figure() {
    let names = ["tag", "mixed", "random", "call", "tag-loose", "mixed-loose"];
    let agents: Vec<_> = names.iter().map(|n| bots::builtin(n).unwrap()).collect();
    let mut config = MatchConfig::new(&[0, 1, 2, 3, 4, 5], 300, 7);
    config.threads = 3;
    let plain = arena::run_match(&config, &agents).unwrap();
    let scorer = CensusScorer::new(AllInEquity {
        max_runouts: config.max_runouts,
    });
    let counted = arena::run_match_scored(&config, &agents, &scorer).unwrap();
    assert_eq!(counted.results, plain.results);
    assert_eq!(counted.scoring, plain.scoring);

    let (census, decisions) = scorer.counts();
    assert_eq!(census.hands, plain.hands);
    assert_eq!(census.seat_hands, plain.hands * 6);
    // Preflop decisions all count at six players; a round played has a decision in it, and a
    // round's decisions sit at no more players than were dealt in to it.
    assert_eq!(decisions.by_round[0][6], decisions.round(0));
    assert!(decisions.round(0) >= plain.hands);
    for r in 0..3 {
        for k in 2..7 {
            let played = census.played[r][k];
            let dealt = census.dealt[r][k];
            assert!(
                decisions.by_round[r + 1][k] >= played,
                "round {r}, {k} players"
            );
            assert_eq!(decisions.by_round[r + 1][k] > 0, played > 0);
            assert!(played <= dealt);
        }
    }
    assert!(decisions.multiway(1) > 0, "loose bots see three-way flops");

    // The same match on one thread counts the same.
    config.threads = 1;
    let one = CensusScorer::new(AllInEquity {
        max_runouts: config.max_runouts,
    });
    arena::run_match_scored(&config, &agents, &one).unwrap();
    assert_eq!(one.counts(), (census, decisions));
}

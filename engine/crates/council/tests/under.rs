//! `patch-open=plain&patch-hands=N`: where a patch would answer and the council is open, it starts from the move of the file under the patch, against each player in so many hands.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen};
use council::agent::{agent, heard, Council, Known, Named, Trial};
use council::fixed::turned;
use council::notes::Notes;
use council::seated::AsSeated;
use council::second::{self, Played};
use council::strategy::{Frozen, Readable};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};

#[path = "common/toy.rs"]
mod toy;

/// The toy, but it calls every raise before the flop: the file under the patch.
struct Calls;

/// The same with a patch that folds to every one of them.
struct Patched;

fn answers(public: &PublicState<'_>) -> bool {
    public.street() == Street::Preflop && public.max_bet() > public.big_blind()
}

impl Strategy for Calls {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        if answers(public) { out.push(Action::Call, 1.0) } else { toy::Toy.chances(public, hand, out) }
    }
}

impl Strategy for Patched {
    fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
        if answers(public) { out.push(Action::Fold, 1.0) } else { Calls.action_probs(public, hand, out) }
    }
}

impl File for Calls {}

impl File for Patched {
    fn under(&self, public: &PublicState<'_>) -> Option<&dyn File> {
        answers(public).then_some(&Calls)
    }
}

const PAYS: f64 = 0.3;
const WORDS: &str = "salt=9&home=seat&pays=0.3&credit=4";

fn council(file: impl File + 'static, words: &str) -> Council {
    let (trial, options) = Trial::split(words).expect("options");
    Council::new(Arc::new(file), Named::parse(&format!("toy?{options}")).expect("options").options).on_trial(trial)
}

fn open_plain(most: u32) -> Council {
    council(Patched, &format!("{WORDS}&patch-open=plain&patch-hands={most}"))
}

fn builtin(name: &'static str) -> Agent {
    Agent::new(name, move || arena::bots::builtin(name).expect("a bot").player())
}

/// What happened in a hand: its end, how we played it, and what we knew of everybody after it.
struct Hand {
    end: State,
    ids: Vec<u32>,
    played: Played,
    after: HashMap<u32, Notes>,
}

/// We sit with three callers, who open the gate, and with two who raise now and then: one of them plays the file itself. By session and hand.
fn play(us: Council, hands: u32, sessions: u64) -> HashMap<(u64, u64), Hand> {
    let told: Arc<Mutex<HashMap<(u64, u32), HashMap<u32, Notes>>>> = Arc::default();
    let write = Arc::clone(&told);
    let listener = move |session: u64, hands: u32, _: u32, notes: &HashMap<u32, Notes>| {
        write.lock().expect("no thread has died").insert((session, hands), notes.clone());
    };
    let us = heard("council", Arc::new(us), Some(Arc::new(listener)));
    let file = agent("file", Arc::new(Council::new(Arc::new(Patched), Named::parse("x?kinds=none&notes=off&gate=off").expect("options").options)));
    let others = [builtin("call"), builtin("random"), builtin("call"), file, builtin("random")];
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_317_111, sessions) };
    let all: Mutex<HashMap<(u64, u64), Hand>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let hand = Hand { end: x.hand.state.clone(), ids: x.ids.to_vec(), played: second::take(0).expect("a council with notes"), after: HashMap::new() };
        all.lock().expect("no thread has died").insert((x.session, x.number), hand);
    };
    play_sessions(&config, &[us], &|_| others.to_vec(), &seen).expect("a table");
    let mut all = all.into_inner().expect("no thread has died");
    let mut told = told.lock().expect("no thread has died");
    all.iter_mut().for_each(|((session, number), hand)| hand.after = told.remove(&(*session, *number as u32 + 1)).unwrap_or_default());
    all
}

fn made(hands: &HashMap<(u64, u64), Hand>) -> HashMap<(u64, u64), Vec<Action>> {
    hands.iter().map(|(&k, x)| (k, x.end.history().iter().map(|m| m.action).collect())).collect()
}

/// What our seat does in a hand, replayed: by decision, the state and the move.
fn ours(hand: &Hand) -> Vec<(State, Action)> {
    let us = hand.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
    let config = Config::new(hand.end.starting_stacks(), hand.end.small_blind(), hand.end.big_blind(), 0, hand.end.button()).expect("a table");
    let mut at = State::new(&config, *hand.end.deal()).expect("the same cards");
    let mut out = vec![];
    for m in hand.end.history() {
        if m.seat as usize == us {
            out.push((at.clone(), m.action));
        }
        at.apply(m.action).expect("a legal move");
    }
    out
}

/// With no hand allowed the very hands of the council without the word are played, and the same is booked.
#[test]
fn without_it_and_with_no_hand_allowed_the_very_hands_are_played() {
    let usual = play(council(Patched, WORDS), 60, 3);
    assert!(usual.values().any(|x| x.played.open) && usual.values().all(|x| !x.played.under));
    for other in [play(open_plain(0), 60, 3), play(council(Patched, &format!("{WORDS}&patch-open=patch")), 60, 3)] {
        assert_eq!(made(&other), made(&usual));
        assert!(other.iter().all(|(k, x)| x.played == usual[k].played && x.after == usual[k].after));
    }
    // On a file without a patch the word says nothing.
    let (with, without) = (play(council(Calls, &format!("{WORDS}&patch-open=plain")), 60, 3), play(council(Calls, WORDS), 60, 3));
    assert_eq!(made(&with), made(&without));
    assert!(with.values().all(|x| !x.played.under));
}

/// Decision by decision: the file under the patch gives the home move where the patch would answer, the council is open and everybody still in has a hand of it left, and nowhere
/// else; the hand is counted for those who were still in there and costs what an open hand costs; and whoever reads the council, from outside or from its chair, reads what it does.
#[test]
fn it_starts_from_the_file_under_the_patch_only_where_it_is_open_and_a_hand_is_left() {
    let (mut plain, mut shut, mut spent, mut calls, mut bills) = (0, 0, 0, 0, 0);
    for most in [u32::MAX, 6] {
        let hands = play(open_plain(most), 60, 5);
        let rule = Arc::new(open_plain(most));
        for (&(session, number), hand) in hands.iter().filter(|x| x.0 .1 > 0) {
            let at = format!("session {session}, hand {number}");
            let before = &hands[&(session, number - 1)].after;
            let us = hand.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
            let known: Known = std::array::from_fn(|seat| before.get(&hand.ids[seat]));
            // By how many each seat's prices are shared, where it is open against that seat.
            let many = rule.open_against(6, us, &known).map(|x| x.map(|price| (price / PAYS).round()));
            let notes: Vec<Option<Notes>> = (0..6).map(|k| before.get(&hand.ids[(us + 1 + k) % 6]).cloned()).collect();
            let notes = Frozen { place: 5, notes };
            let (outside, chair) = (Readable::new(Arc::clone(&rule), Some(notes.clone())), AsSeated::new(Arc::clone(&rule), Some(notes)));
            let mut under = [false; 6];
            for (s, action) in ours(hand) {
                let public = PublicState::new(&s);
                let round = turned(&s);
                let chairs: Known = std::array::from_fn(|k| known[(k + s.button()) % 6]);
                let live: Vec<usize> = (0..6).filter(|&p| p != us && !s.is_folded(p)).collect();
                let is = rule.under(&public, &round, &chairs).is_some();
                if answers(&public) {
                    let open = rule.opens(&round, &chairs);
                    // Somebody may be open within the hand who wasn't before it. How many share his price isn't told then, and the case is left out.
                    if let Some(many) = live.iter().map(|&p| many[p].map(|x| (p, x))).collect::<Option<Vec<_>>>() {
                        let left = many.iter().all(|&(p, many)| (known[p].expect("notes").under() as f64 + 1.0) * many <= most as f64);
                        assert_eq!(is, open && left, "{at}");
                        spent += (open && !left) as u32;
                    }
                    assert!(open || !is, "{at}");
                    if !open {
                        assert_eq!(action, Action::Fold, "{at}: a shut council does what the patch says");
                        shut += 1;
                    }
                    if is {
                        plain += 1;
                        calls += (action == Action::Call) as u32;
                        live.iter().for_each(|&p| under[p] = true);
                    }
                } else {
                    assert!(!is, "{at}: the patch has nothing to say here");
                    continue;
                }
                let mut read = [ActionProbs::new(), ActionProbs::new()];
                outside.action_probs(&public, s.hole_cards(us), &mut read[0]);
                chair.action_probs(&public, s.hole_cards(us), &mut read[1]);
                assert!(read.iter().all(|x| x.prob(action) > 0.0), "{at}: {action:?} was made, {:?} and {:?} were read", read[0].as_slice(), read[1].as_slice());
            }
            assert_eq!(hand.played.under, under.contains(&true), "{at}");
            for seat in (0..6).filter(|&p| p != us) {
                let is = &hand.after[&hand.ids[seat]];
                assert_eq!(is.under(), known[seat].map_or(0, Notes::under) + under[seat] as u32, "{at}");
                assert_eq!(rule.recall(&is.line(), number as u32 + 1).expect("the notes"), *is, "{at}: the notes come back from paper");
            }
            // The bill: the price of an open hand for each council there may be, and what the hand itself brought if his cards were seen.
            for seat in (0..6).filter(|&p| p != us && under[p]) {
                let (Some(many), Some(was)) = (many[seat], known[seat]) else { continue };
                let (left, is) = (was.paid() - PAYS * many, hand.after[&hand.ids[seat]].paid());
                let brought = [0.0, council::account::paid(&hand.end, seat, rule.file(), 9)];
                assert!(brought.iter().any(|x| (is - (left + x).max(0.0)).abs() < 1e-9), "{at}: from {} to {is}, {many} councils, brought {brought:?}", was.paid());
                bills += 1;
            }
        }
    }
    println!("from the file under the patch {plain} (it called {calls}), shut {shut}, open and no hand left {spent}, bills {bills}");
    assert!([plain, shut, spent, calls, bills].iter().all(|&x| x > 5));
    assert!(calls * 2 > plain, "a council that starts from a call mostly calls");
}

#[test]
fn a_name_may_ask_for_it() {
    let of = |words: &str| Named::parse(words).map(|x| x.options.under);
    let whole = "file?salt=1&pays=0.06";
    assert_eq!(of(whole), Ok(None));
    assert_eq!(of(&format!("{whole}&patch-open=patch")), Ok(None));
    assert_eq!(of(&format!("{whole}&patch-open=plain")), Ok(Some(u32::MAX)));
    assert_eq!(of(&format!("{whole}&patch-open=plain&patch-hands=3")), Ok(Some(3)));
    for wrong in ["patch-open=yes", "patch-hands=3", "patch-open=patch&patch-hands=3", "patch-open=plain&patch-hands=-1", "patch-open=plain&notes=off", "patch-open=plain&gate=off", "patch-open=plain&second=b&second-pays=0.05"] {
        assert!(of(&format!("{whole}&{wrong}")).is_err(), "{wrong}");
    }
    assert!(of("file?salt=1&patch-open=plain").is_err() && of("file?pays=0.06&patch-open=plain").is_err());
    // Without a patch there is nothing under the file.
    assert!(Named::parse(&format!("{whole}&patch-open=plain")).expect("a name").open().err().expect("a refusal").contains("patch=PATCH"));
}

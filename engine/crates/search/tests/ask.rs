//! The one-blind question: without it the bot underneath plays, move for move; it is put only where it may be; it stops when it isn't folded to, and for good when it is
//! raised; and read as a strategy the bot plays as it does in its chair.

use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionRow, SessionSeen, View};
use council::agent::{agent as council_agent, Council, Named};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::agents::{visible_state, Shared};
use search::ask::{agent, belief, split, Place, Seated, Under, Words};
use search::both::Both;

#[path = "../../council/tests/common/toy.rs"]
mod toy;

struct Paper;

impl Strategy for Paper {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        toy::Toy.chances(public, hole, out)
    }
}

impl File for Paper {}

const SEAT: &str = "file?salt=1&home=seat&pays=0.06&credit=7.5";
const BLIND: u32 = 100;

fn council() -> Arc<Council> {
    Arc::new(Council::new(Arc::new(Paper), Named::parse(SEAT).expect("options").options))
}

fn both() -> Arc<Both> {
    Arc::new(Both::new(council(), Arc::new(Paper)).expect("a fixed council"))
}

fn words(text: &str) -> Words {
    Words::parse(text).expect("words")
}

/// Whether the seat to act was just asked: the only bet of the street is one blind, on the turn or the river, into seven or more.
fn tiny(view: &View<'_>) -> bool {
    matches!(view.street(), Street::Turn | Street::River) && view.max_bet() == BLIND && view.pot() >= 8 * BLIND
}

/// Plays the toy file, and answers our question as `answers` says: its next letter each time, the last one for ever. `f`, `c`, `r`.
struct Answers {
    script: &'static str,
    at: usize,
}

impl Player for Answers {
    fn begin_session(&mut self, _: u64) {
        self.at = 0;
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        if tiny(view) {
            let how = self.script.as_bytes()[self.at.min(self.script.len() - 1)];
            self.at += 1;
            return match how {
                b'f' => Action::Fold,
                b'r' if view.legal().raise.is_some() => view.raise_to(6 * BLIND),
                _ => view.check_or_call(),
            };
        }
        let (state, mut out) = (visible_state(view), ActionProbs::new());
        toy::Toy.chances(&PublicState::new(&state), view.hole(), &mut out);
        let weights: Vec<f64> = out.as_slice().iter().map(|x| x.1).collect();
        out.as_slice()[view.pick(&weights)].0
    }
}

fn who(script: &'static str) -> Agent {
    Agent::new(script, move || Box::new(Answers { script, at: 0 }) as Box<dyn Player>)
}

/// Every question of a hand: who was asked, and his answer.
fn questions(x: &SessionSeen<'_>) -> Vec<(u32, Action)> {
    let end = &x.hand.state;
    let mut s = State::new(&Config::new(end.starting_stacks(), end.small_blind(), end.big_blind(), 0, end.button()).unwrap(), end.deal().clone()).unwrap();
    let (mut out, mut open) = (vec![], false);
    for m in end.history() {
        if open {
            out.push((x.ids[m.seat as usize], m.action));
        }
        // In a small pot one blind is a bet of the toy file's own.
        open = x.ids[m.seat as usize] == 0 && s.max_bet() == 0 && m.action == Action::RaiseTo(BLIND) && s.pot() >= 3 * BLIND;
        if open {
            assert!(matches!(s.street(), Street::Turn | Street::River), "only late");
            assert_eq!((0..s.num_players()).filter(|&k| !s.is_folded(k)).count(), 2, "only one player is asked");
            assert!(s.pot() >= 7 * BLIND, "a pot of {}", s.pot());
        }
        s.apply(m.action).unwrap();
    }
    out
}

type Questions = Vec<(u64, u32, Action)>;

fn play(arm: Agent, five: &[Agent], sessions: u64, hands: u32) -> (Vec<SessionRow>, Questions) {
    let config = SessionConfig { hands, threads: 4, ..SessionConfig::new(1_319_485, sessions) };
    let asked: Mutex<Vec<(u64, u64, u32, Action)>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| asked.lock().unwrap().extend(questions(&x).into_iter().map(|(id, how)| (x.session, x.number, id, how)));
    let rows = play_sessions(&config, &[arm], &|_| five.to_vec(), &seen).expect("a table");
    assert!(rows.iter().all(|r| r.illegal.iter().all(|&x| x == 0)), "{rows:?}");
    let mut asked = asked.into_inner().unwrap();
    asked.sort_by_key(|x| (x.0, x.1));
    (rows, asked.into_iter().map(|x| (x.0, x.2, x.3)).collect())
}

#[test]
fn without_a_purse_the_bot_underneath_plays_move_for_move() {
    let five: Vec<Agent> = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"].iter().map(|x| arena::simbots::agent(x).unwrap()).collect();
    let file: Shared = Arc::new(Paper);
    let (council, both) = (council(), both());
    let bots = [
        (search::play::strategy_agent("file", Arc::new(Paper)), Under::File(file)),
        (council_agent("council", council.clone()), Under::Council(council)),
        (search::both::agent("both", both.clone()), Under::Both(both)),
    ];
    for (alone, under) in bots {
        let of = |agent: Agent| play(agent, &five, 12, 60);
        let (bare, none) = of(alone);
        assert!(none.is_empty(), "the toy file never bets one blind there");
        assert_eq!(bare, of(agent("shut", words("purse=0"), under.clone())).0);
        let (asks, some) = of(agent("on", words("on"), under));
        assert!(some.len() > 10 && asks != bare, "and with the word it does ask: {}", some.len());
    }
}

#[test]
fn who_folds_is_asked_again_and_who_never_does_is_left_alone() {
    let on = |five: &str| {
        let of = |c: char| who(match c { 'f' => "f", 'c' => "c", 'r' => "r", _ => "fcc" });
        play(agent("on", words("on"), Under::File(Arc::new(Paper))), &five.chars().map(of).collect::<Vec<_>>(), 6, 5000).1
    };
    let (folders, callers, raisers) = (on("fffff"), on("ccccc"), on("rrrrr"));
    let an_evening = |x: &Questions| x.len() as f64 / 6.0;
    assert!(an_evening(&folders) > 2.5 * an_evening(&callers), "{} {}", an_evening(&folders), an_evening(&callers));
    // Nobody pays more than his purse, or is asked after so many raises.
    for (all, most) in [(&callers, 4), (&raisers, 3)] {
        for evening in 0..6 {
            (1..6).for_each(|id| assert!(all.iter().filter(|x| x.0 == evening && x.1 == id).count() <= most));
        }
    }
    // One who folds among four who call: he is the one who goes on being asked.
    let mixed = on("fcccc");
    let of = |id: u32| mixed.iter().filter(|x| x.1 == id).count();
    assert!(of(1) > 2 * (2..6).map(of).max().unwrap(), "{:?}", (1..6).map(of).collect::<Vec<_>>());
}

/// Somebody who knows all this folds three times on purpose, and raises every question from then on.
#[test]
fn a_trickster_gets_a_few_blinds_and_no_more() {
    let (_, asked) = play(agent("on", words("on"), Under::File(Arc::new(Paper))), &[who("fffr"), who("c"), who("c"), who("c"), who("c")], 8, 4000);
    let mut most = 0;
    for evening in 0..8 {
        let his: Vec<Action> = asked.iter().filter(|x| x.0 == evening && x.1 == 1).map(|x| x.2).collect();
        let raised = his.iter().filter(|x| matches!(x, Action::RaiseTo(_))).count();
        most = most.max(raised);
        assert!(raised <= 3, "{his:?}");
    }
    assert_eq!(most, 3, "and three do stop it");
}

/// The bot in its chair, held against itself read as a strategy at every decision.
struct Read {
    seat: Seated,
    laid: Option<search::ask::Laid>,
    asked: Arc<Mutex<usize>>,
}

impl Player for Read {
    fn begin_session(&mut self, session: u64) {
        Player::begin_session(&mut self.seat, session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Player::begin_hand(&mut self.seat, view);
        self.laid = self.seat.laid_open(view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = visible_state(view);
        let (public, laid, mut read) = (PublicState::new(&state), self.laid.as_ref().expect("a fixed one"), ActionProbs::new());
        laid.action_probs(&public, view.hole(), &mut read);
        // The toy file's chances don't always add up to 1. A council's, asked about a range, do.
        let all = read.total();
        let said = self.seat.chances(view);
        assert!(search::both::same(&said, read.as_slice()), "{said:?} {:?}", read.as_slice());
        for &(action, p) in read.as_slice().iter().chain(&[(Action::Check, 0.0)]) {
            let mut column = [0.0];
            laid.action_prob_for_range(&public, action, &[view.hole()], &mut column);
            assert!(action == Action::Check || (column[0] - p / all).abs().min((column[0] - p).abs()) < 1e-6, "{action:?} {column:?} {p}");
        }
        let action = self.seat.act(view);
        assert!(said.iter().any(|x| x.0 == action && x.1 > 0.0));
        if view.pot() >= 7 * BLIND && view.street() != Street::Preflop && action == Action::RaiseTo(BLIND) {
            *self.asked.lock().unwrap() += 1;
            assert_eq!(read.as_slice().iter().find(|x| x.0 == Action::Check), None);
        }
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Player::end_hand(&mut self.seat, view)
    }
}

#[test]
fn read_as_a_strategy_it_plays_as_in_its_chair() {
    for under in [Under::File(Arc::new(Paper)), Under::Council(council()), Under::Both(both())] {
        let asked = Arc::new(Mutex::new(0));
        let (count, seat) = (asked.clone(), under.clone());
        let read = Agent::new("read", move || Box::new(Read { seat: Seated::new(words("on"), &seat), laid: None, asked: count.clone() }) as Box<dyn Player>);
        play(read, &[who("fcc"), who("c"), who("fr"), who("f"), who("ccf")], 6, 100);
        assert!(*asked.lock().unwrap() > 5, "it did ask");
    }
}

#[test]
fn what_one_answer_says_about_all() {
    let w = words("on");
    let none = belief(&w, &[0.0; 5]);
    assert!(none.iter().all(|x| (x - w.prior).abs() < 1e-12), "{none:?}");
    let one = belief(&w, &[2.7, 0.0, 0.0, 0.0, 0.0]);
    assert!(one[0] > 0.6 && one[1] > 1.5 * w.prior && one[1] < one[0], "{one:?}");
    let alone = belief(&words("alike=0"), &[2.7, 0.0]);
    assert!((alone[1] - w.prior).abs() < 1e-12 && alone[0] > 0.6, "{alone:?}");
    assert!(belief(&w, &[-2.0; 5]).iter().all(|&x| x < 0.1 * w.prior));
}

#[test]
fn its_words() {
    assert_eq!(split("on:blueprint:x.bps?tables=t").unwrap(), (Words::default(), "blueprint:x.bps?tables=t"));
    let some = words("prior=0.3&look=5&place=fresh&streets=turn&purse=2&always");
    assert_eq!(some, Words { prior: 0.3, look: 5.0, place: Place::Fresh, streets: [true, false], purse: 2.0, always: true, ..Words::default() });
    for bad in ["", "off", "prior=1", "prior=x", "purse=-1", "place=here", "look", "on&purse=1"] {
        assert!(Words::parse(bad).is_err(), "{bad}");
    }
    assert!(split("on").is_err());
}

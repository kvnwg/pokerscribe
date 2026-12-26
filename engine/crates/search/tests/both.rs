//! The one bot with both: it is the council where the searcher changes nothing, and the searcher where the council changes nothing, move for move.

use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionRow, View};
use council::agent::{agent as council_agent, heard, Council, Listener, Named};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::agents::Shared;
use search::both::{agent, in_rows, same, Both, From, Read, Seated};

#[path = "../../council/tests/common/toy.rs"]
mod toy;

/// The file under both, and a searcher that plays high cards faster after the flop.
struct Paper {
    thinks: bool,
}

impl Strategy for Paper {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        toy::Toy.chances(public, hole, out);
        if self.thinks && public.street() != Street::Preflop {
            let file: Vec<(Action, f64)> = out.as_slice().to_vec();
            let fast = 0.3 * (hole[0] / 4 + hole[1] / 4) as f64 / 24.0;
            out.clear();
            for (i, (action, p)) in file.iter().enumerate() {
                out.push(*action, p * (1.0 - fast) + if i + 1 == file.len() { fast } else { 0.0 });
            }
        }
    }
}

impl File for Paper {}

const SEAT: &str = "file?salt=1&home=seat&pays=0.06&credit=7.5";

fn council(options: &str) -> Arc<Council> {
    Arc::new(Council::new(Arc::new(Paper { thinks: false }), Named::parse(options).expect("options").options))
}

fn both(options: &str, thinks: bool) -> Arc<Both> {
    let searcher: Shared = Arc::new(Paper { thinks });
    Arc::new(Both::new(council(options), searcher).expect("a fixed council"))
}

/// Sessions of 30 hands against five of the simulator's tuning bots, at which the council has much to say.
fn play(arms: &[Agent], sessions: u64) -> Vec<SessionRow> {
    let config = SessionConfig { hands: 30, threads: 4, ..SessionConfig::new(1_319_485, sessions) };
    let bots = ["sim:station", "sim:nit", "sim:tag#2", "sim:lag", "sim:maniac"];
    let table = |_| bots.iter().map(|name| arena::simbots::agent(name).expect("a bot")).collect();
    let rows = play_sessions(&config, arms, &table, &|_| {}).expect("a table");
    assert!(rows.iter().all(|r| r.illegal.iter().all(|&x| x == 0)), "{rows:?}");
    rows
}

#[test]
fn each_of_the_two_alone_to_the_last_digit() {
    let searcher: Shared = Arc::new(Paper { thinks: true });
    let arms = [
        council_agent("council", council(SEAT)),
        agent("both, and the searcher changes nothing", both(SEAT, false)),
        search::play::strategy_agent("searcher", searcher),
        agent("both, and the council changes nothing", both("file?salt=1&home=seat&kinds=none", true)),
        search::play::strategy_agent("file", Arc::new(Paper { thinks: false })),
        agent("both", both(SEAT, true)),
    ];
    let rows = play(&arms, 40);
    let of = |a: usize| rows.iter().map(|r| r.bb_per_100[a]).collect::<Vec<f64>>();
    assert_eq!(of(0), of(1));
    assert_eq!(of(2), of(3));
    for (a, b) in [(0, 4), (2, 4), (5, 0), (5, 2)] {
        assert_ne!(of(a), of(b), "{a} and {b} do play differently");
    }
}

type Heard = Arc<Mutex<Vec<(u64, u32, u32, u32, String)>>>;

/// Who writes down what a council knows after each hand.
fn listener(heard: &Heard) -> Listener {
    let heard = Arc::clone(heard);
    Arc::new(move |session, hands, me, notes| {
        let mut heard = heard.lock().unwrap();
        notes.iter().for_each(|(about, x)| heard.push((session, hands, me, *about, x.line())));
    })
}

/// The bot, and a council of the usual kind that sits behind the same chair, sees the same and writes down its notes.
struct Beside {
    bot: Seated,
    council: Box<dyn Player>,
    own: Arc<Mutex<usize>>,
}

impl Player for Beside {
    fn begin_session(&mut self, session: u64) {
        Player::begin_session(&mut self.bot, session);
        self.council.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Player::begin_hand(&mut self.bot, view);
        self.council.begin_hand(view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        // Its chances for every hand hold the ones for its own, and asking for them changes nothing.
        let free: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !view.board().contains(c))).collect();
        let every = self.bot.chances_of(view, &free);
        let mine = |h: &[Card; 2]| h.contains(&view.hole()[0]) && h.contains(&view.hole()[1]);
        let place = free.iter().position(mine).expect("the hand it holds");
        let action = self.bot.act(view);
        assert!(same(&every[place], self.bot.probabilities().expect("it says them")), "{:?} {:?}", every[place], self.bot.probabilities());
        let council = self.council.act(view);
        if self.bot.from() == From::Council {
            assert_eq!(action, council);
            *self.own.lock().unwrap() += 1;
        }
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Player::end_hand(&mut self.bot, view);
        self.council.end_hand(view);
    }
}

/// Where it does something else than the file by its notes, it does what a council behind the same chair does, after every hand of every session. So its
/// notes are that council's.
#[test]
fn its_notes_are_the_councils_own() {
    let (heard_, own): (Heard, _) = (Arc::default(), Arc::new(Mutex::new(0)));
    let beside = {
        let (both, council, own) = (both(SEAT, true), heard("council", council(SEAT), Some(listener(&heard_))), Arc::clone(&own));
        Agent::new("beside", move || Box::new(Beside { bot: Seated::new(Arc::clone(&both)), council: council.player(), own: Arc::clone(&own) }) as Box<dyn Player>)
    };
    play(&[beside], 60);
    assert!(*own.lock().unwrap() > 50, "the council did have something to say: {}", own.lock().unwrap());
    assert!(heard_.lock().unwrap().len() > 60 * 20 * 5, "and it kept notes");
}

/// For an attacker, who reads it as a strategy that knows nobody, it is the searcher.
#[test]
fn read_without_notes_it_is_the_searcher() {
    let read = Read::new(both(SEAT, true));
    let searcher = Paper { thinks: true };
    let mut spots = 0;
    for number in 0..60u64 {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_319_486_000 + number);
        for turn in 0.. {
            let Some(seat) = s.current_player() else { break };
            let public = PublicState::new(&s);
            let free: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(7).collect();
            let (a, b) = (in_rows(&read, &public, &free), in_rows(&searcher, &public, &free));
            assert!(a.iter().zip(&b).all(|(a, b)| same(a, b)));
            spots += 1;
            let mut probs = ActionProbs::new();
            read.action_probs(&public, s.hole_cards(seat), &mut probs);
            let passive = if s.legal_actions().check { Action::Check } else { Action::Call };
            let u = arena::mix(number, turn) % 100;
            s.apply(if u < 55 { passive } else { probs.sample((u as f64 - 55.0) / 45.0).expect("a move") }).expect("a legal move");
        }
    }
    assert!(spots > 300, "{spots}");
}

#[test]
fn a_name_has_two_and_they_stand_on_one_file() {
    use search::both::split;
    let council = "council:a.bps?tables=k&read=never-all-in+near-all-in&map=1&salt=1&home=seat";
    assert!(split(&format!("{council}|over:streets=river@blueprint:a.bps?tables=k&read=never-all-in+near-all-in&map=1")).is_ok());
    for wrong in ["b.bps?tables=k&read=never-all-in+near-all-in&map=1", "a.bps?tables=l&read=never-all-in+near-all-in&map=1", "a.bps?tables=k&map=1"] {
        assert!(split(&format!("{council}|over:streets=river@blueprint:{wrong}")).is_err(), "{wrong}");
    }
    assert!(split(council).is_err());
    let paper: Shared = Arc::new(Paper { thinks: true });
    assert!(Both::new(self::council("file"), paper).is_err(), "a council whose dice come from the deal can't say its chances");
}

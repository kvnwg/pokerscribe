//! The one bot with both: it is the council where the searcher changes nothing, and the searcher where the council changes nothing, move for move.

use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, SessionRow, View};
use council::agent::{agent as council_agent, heard, Council, Listener, Named};
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, State, Street};
use search::agents::Shared;
use search::council_river::{Mix, Telling};
use search::both::{agent, in_rows, same, Both, From, Read, Rests, Seated, Words};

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
        let action = self.bot.act(view);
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
    let bot = both(SEAT, true);
    // The short way, which doesn't ask the council, and the council itself, asked about every hand.
    let (read, asked) = (Read::new(bot.clone()), Read::by(bot.clone(), Arc::new(council::strategy::Readable::new(bot.council().clone(), None))));
    assert!(bot.council().is_shut_to_strangers() && !council("file?salt=1&home=seat").is_shut_to_strangers());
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
            assert!(in_rows(&asked, &public, &free).iter().zip(&b).all(|(a, b)| same(a, b)));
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

/// Asked about all its hands at once, it says for the hand it holds what it plays with it, also after moves that only the searcher makes. A council
/// that is read by itself doesn't: it leaves out the hands that it would not have come with (26 of 12,295 decisions in the one bot's first
/// safety rows, `docs/research/runs/one_bot/README.md`).
#[test]
fn all_its_hands_at_once_and_the_one_it_holds() {
    let bot = both("file?salt=1&home=seat", true);
    let new = || (Read::new(bot.clone()), Read::by(bot.clone(), Arc::new(council::strategy::Readable::new(bot.council().clone(), None))));
    let (mut spots, mut wrong) = (0, 0);
    for number in 0..150u64 {
        // For each hand anew, so that nothing is known from another.
        let (read, short) = new();
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_319_487_000 + number);
        for turn in 0.. {
            let Some(seat) = s.current_player() else { break };
            let public = PublicState::new(&s);
            let hole = s.hole_cards(seat);
            let mut probs = ActionProbs::new();
            bot_alone(&bot, &public, hole, &mut probs);
            if s.street() != Street::Preflop {
                let mut hands: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(40).collect();
                hands.push(hole);
                let rows = in_rows(&read, &public, &hands);
                assert!(same(rows.last().expect("its own"), probs.as_slice()), "{:?} {hole:?}", s.history());
                for (hand, row) in hands.iter().zip(&rows) {
                    let mut alone = ActionProbs::new();
                    bot_alone(&bot, &public, *hand, &mut alone);
                    assert!(same(row, alone.as_slice()), "{:?} {hand:?}", s.history());
                }
                wrong += !same(in_rows(&short, &public, &hands).last().expect("its own"), probs.as_slice()) as usize;
                spots += 1;
            }
            s.apply(probs.sample((arena::mix(number, turn) >> 11) as f64 / (1u64 << 53) as f64).expect("a move")).expect("a legal move");
        }
    }
    println!("{spots} decisions after the flop, {wrong} of them wrong the short way");
    assert!(spots > 100 && wrong > 0, "{spots} {wrong}");
}

/// Its chances with one hand, by a reader that was never asked about any other.
fn bot_alone(bot: &Arc<Both>, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
    Read::by(bot.clone(), Arc::new(council::strategy::Readable::new(bot.council().clone(), None))).action_probs(public, hand, out)
}

/// The file as it is with a bet that it doesn't know: the chair of whoever bet decides how it is read.
struct ByChair {
    thinks: bool,
}

impl Strategy for ByChair {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        Paper { thinks: self.thinks }.action_probs(public, hole, out);
        let bets = public.history().iter().filter(|m| matches!(m.action, Action::RaiseTo(_)));
        let other_way = bets.map(|m| m.seat as usize).sum::<usize>() % 3 == 1;
        if other_way {
            let read: Vec<(Action, f64)> = out.as_slice().to_vec();
            out.clear();
            read.iter().enumerate().for_each(|(i, x)| out.push(x.0, 0.9 * x.1 + if i == 0 { 0.1 } else { 0.0 }));
        }
    }
}

impl File for ByChair {}

/// Where the council says nothing the searcher is asked, wherever the button is. A council read with the button in the first chair gives the file's
/// chances for another table, so it looks as if it spoke.
#[test]
fn a_silent_council_leaves_every_spot_to_the_searcher() {
    let silent = Council::new(Arc::new(ByChair { thinks: false }), Named::parse("file?salt=1&home=seat&kinds=none").expect("options").options);
    let searcher = ByChair { thinks: true };
    let bot = Arc::new(Both::new(Arc::new(silent), Arc::new(ByChair { thinks: true })).expect("a fixed council"));
    let turned = Read::by(bot.clone(), Arc::new(council::strategy::Readable::new(bot.council().clone(), None)));
    let read = Read::knowing(bot, None);
    let (mut spots, mut wrong) = (0, 0);
    for number in 0..60u64 {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_319_487_500 + number);
        for turn in 0.. {
            let Some(seat) = s.current_player() else { break };
            let public = PublicState::new(&s);
            let free: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(29).collect();
            let of = |x: &(dyn Strategy + Send + Sync)| in_rows(x, &public, &free);
            let right = of(&searcher);
            let as_the_searcher = |rows: Vec<Vec<(Action, f64)>>| rows.iter().zip(&right).all(|(a, b)| same(a, b));
            assert!(as_the_searcher(of(&read)), "{:?}", s.history());
            wrong += !as_the_searcher(of(&turned)) as usize;
            spots += 1;
            let mut probs = ActionProbs::new();
            read.action_probs(&public, s.hole_cards(seat), &mut probs);
            let mut alone = ActionProbs::new();
            searcher.action_probs(&public, s.hole_cards(seat), &mut alone);
            assert!(same(probs.as_slice(), alone.as_slice()));
            let passive = if s.legal_actions().check { Action::Check } else { Action::Call };
            let u = arena::mix(number, turn) % 100;
            s.apply(if u < 55 { passive } else { probs.sample((u as f64 - 55.0) / 45.0).expect("a move") }).expect("a legal move");
        }
    }
    println!("{spots} decisions, {wrong} with another answer by the turned table");
    assert!(spots > 300 && wrong > 50, "{spots} {wrong}");
}

/// A searcher that rests where the council is open: a council that is never open leaves it every move, one that is always open leaves it none, also not
/// the hands with which the council says the file's move. With `rest=late` that holds on the turn and the river, and the flop is as without the word.
#[test]
fn a_searcher_may_rest_where_the_council_is_open() {
    let read = |options: &str, rests: Rests| {
        let bot = Both::new(council(options), Arc::new(Paper { thinks: true })).expect("a fixed council");
        Read::knowing(Arc::new(bot.resting(rests)), None)
    };
    let (open, shut) = ("file?salt=1&home=seat&gate=off", "file?salt=1&home=seat&pays=0.06&credit=7.5");
    let alone = council::seated::AsSeated::new(council(open), None);
    let bots = [Rests::Never, Rests::Open, Rests::Late].map(|rests| read(open, rests));
    let never_open = [Rests::Open, Rests::Late].map(|rests| read(shut, rests));
    let searcher = Paper { thinks: true };
    let (mut spots, mut kept) = (0, 0);
    for number in 0..12u64 {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_319_487_600 + number);
        for turn in 0.. {
            if s.current_player().is_none() {
                break;
            }
            let public = PublicState::new(&s);
            if s.street() != Street::Preflop {
                let free: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(83).collect();
                let of = |x: &(dyn Strategy + Send + Sync)| in_rows(x, &public, &free);
                let alike = |a: &[Vec<(Action, f64)>], b: &[Vec<(Action, f64)>]| a.iter().zip(b).all(|(a, b)| same(a, b));
                let (council, search, [never, rests, late]) = (of(&alone), of(&searcher), bots.each_ref().map(|x| of(x)));
                assert!(alike(&rests, &council), "the council's word");
                assert!(alike(&late, if s.street() == Street::Flop { &never } else { &council }));
                assert!(never_open.iter().all(|x| alike(&of(x), &search)), "the searcher's");
                kept += rests.iter().zip(&never).zip(&search).filter(|((a, b), c)| !same(a, b) && same(b, c)).count();
                spots += 1;
            }
            let passive = if s.legal_actions().check { Action::Check } else { Action::Call };
            s.apply(if arena::mix(number, turn) % 100 < 90 { passive } else { Action::Fold }).unwrap_or_else(|_| s.apply(passive).expect("a legal move"));
        }
    }
    println!("{spots} decisions, {kept} hands left to the council's word");
    assert!(spots > 30 && kept > 100, "{spots} {kept}");
}

/// The same at the table: sessions with a council that is never open, and with one that always is, to the last digit.
#[test]
fn a_searcher_that_rests_plays_so_at_the_table() {
    let bot = |options: &str, rests: Rests| {
        let bot = Both::new(council(options), Arc::new(Paper { thinks: true })).expect("a fixed council").resting(rests);
        agent("both", Arc::new(bot))
    };
    let (open, never) = ("file?salt=1&home=seat&gate=off", "file?salt=1&home=seat&kinds=none");
    let arms = [
        council_agent("council", council(open)),
        bot(open, Rests::Open),
        search::play::strategy_agent("searcher", Arc::new(Paper { thinks: true })),
        bot(never, Rests::Open),
        bot(never, Rests::Late),
        bot(open, Rests::Late),
        bot(open, Rests::Never),
    ];
    let rows = play(&arms, 6);
    let of = |a: usize| rows.iter().map(|r| r.bb_per_100[a]).collect::<Vec<f64>>();
    assert_eq!(of(0), of(1));
    assert_eq!(of(2), of(3));
    assert_eq!(of(2), of(4));
    for (a, b) in [(1, 5), (5, 6), (1, 6)] {
        assert_ne!(of(a), of(b), "{a} and {b} do play differently");
    }
}

/// The bot whose council has the words of a trial, too.
fn with_words(words: &str) -> Arc<Both> {
    let name = format!("{SEAT}&{words}");
    let named = Named::parse(&name).expect("options");
    let council = Council::new(Arc::new(Paper { thinks: false }), named.options).on_trial(named.trial);
    Arc::new(Both::new(Arc::new(council), Arc::new(Paper { thinks: true })).expect("a fixed council"))
}

/// A loaded coin that falls among the thinking's own moves (`coin=0.2@thinking`): before the flop the bot is the one whose coin falls there only. After it every answer is the
/// searcher's, with chances moved to moves that the searcher itself makes at least one time in five. With `coin=0.2` it is the file's moves instead, and where one is turned the
/// searcher isn't heard.
#[test]
fn a_coin_falls_among_the_moves_of_the_thinking() {
    let [thinking, before, file] = ["coin=0.2@thinking", "coin=0.2@before", "coin=0.2"].map(|x| Read::new(with_words(x)));
    let searcher = Paper { thinks: true };
    let (mut spots, mut turned, mut fell, mut other) = (0, 0, 0, 0);
    for number in 0..40u64 {
        let config = Config::new(&[10_000; 6], 50, 100, 0, number as usize % 6).expect("a table");
        let mut s = State::from_seed(&config, 1_319_487_700 + number);
        for turn in 0.. {
            if s.current_player().is_none() {
                break;
            }
            let public = PublicState::new(&s);
            let free: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(61).collect();
            let of = |x: &(dyn Strategy + Send + Sync)| in_rows(x, &public, &free);
            let (thrown, quiet, search) = (of(&thinking), of(&before), of(&searcher));
            if s.street() == Street::Preflop {
                assert!(thrown.iter().zip(&quiet).all(|(a, b)| same(a, b)));
                turned += thrown.iter().zip(&search).filter(|(a, b)| !same(a, b)).count();
            } else {
                assert!(quiet.iter().zip(&search).all(|(a, b)| same(a, b)), "a coin for before the flop only");
                for (k, (a, b)) in thrown.iter().zip(&search).enumerate() {
                    let share = |x: &[(Action, f64)], action| x.iter().filter(|y| y.0 == action).map(|y| y.1).sum::<f64>();
                    assert!((a.iter().map(|x| x.1).sum::<f64>() - 1.0).abs() < 1e-9);
                    for &(action, _) in a {
                        assert!(share(a, action) <= share(b, action) + 1e-9 || share(b, action) >= 0.2 - 1e-9, "{action:?} of {b:?} became {a:?}");
                    }
                    let mut alone = ActionProbs::new();
                    Read::new(thinking.bot().clone()).action_probs(&public, free[k], &mut alone);
                    assert!(k % 5 > 0 || same(alone.as_slice(), a), "asked about one hand it says the same");
                    spots += 1;
                    fell += !same(a, b) as usize;
                }
                other += of(&file).iter().zip(&thrown).filter(|(a, b)| !same(a, b)).count();
            }
            let passive = if s.legal_actions().check { Action::Check } else { Action::Call };
            s.apply(if arena::mix(number, turn) % 100 < 85 { passive } else { Action::Fold }).unwrap_or_else(|_| s.apply(passive).expect("a legal move"));
        }
    }
    assert!(spots > 300 && turned > 100 && fell * 50 > spots && other > 0, "{spots} after the flop, {fell} of them turned, {other} other ones by the file's mix; before it {turned}");
}

/// Reads itself, as it was when the hand began, at every decision.
struct ReadsItself {
    bot: Seated,
    read: Option<Read>,
    turned: Arc<Mutex<usize>>,
}

impl Player for ReadsItself {
    fn begin_session(&mut self, session: u64) {
        Player::begin_session(&mut self.bot, session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        Player::begin_hand(&mut self.bot, view);
        self.read = Some(self.bot.laid_open(view));
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.bot.act(view);
        let state = search::agents::visible_state(view);
        let (public, mut probs, mut thought) = (PublicState::new(&state), ActionProbs::new(), ActionProbs::new());
        self.read.as_ref().expect("a hand").action_probs(&public, view.hole(), &mut probs);
        let played = Player::probabilities(&self.bot).expect("its chances").to_vec();
        assert!(same(&played, probs.as_slice()), "{played:?} at the table, {:?} read", probs.as_slice());
        Paper { thinks: true }.action_probs(&public, view.hole(), &mut thought);
        *self.turned.lock().unwrap() += (self.bot.from() == From::Searcher && !same(&played, thought.as_slice())) as usize;
        action
    }
    fn end_hand(&mut self, view: &View<'_>) {
        Player::end_hand(&mut self.bot, view);
    }
}

/// The coin at the table, with the notes of the session, is the one that an attacker reads.
#[test]
fn a_coin_among_the_thinkings_moves_is_read_as_it_falls() {
    let turned = Arc::new(Mutex::new(0));
    let agent = {
        let (both, turned) = (with_words("coin=0.2@thinking"), Arc::clone(&turned));
        Agent::new("reads itself", move || Box::new(ReadsItself { bot: Seated::new(Arc::clone(&both)), read: None, turned: Arc::clone(&turned) }) as Box<dyn Player>)
    };
    play(&[agent], 8);
    assert!(*turned.lock().unwrap() > 10, "{}", turned.lock().unwrap());
}

#[test]
fn a_name_has_two_and_they_stand_on_one_file() {
    use search::both::split;
    let council = "council:a.bps?tables=k&read=never-all-in+near-all-in&map=1&salt=1&home=seat";
    assert!(split(&format!("{council}|over:streets=river@blueprint:a.bps?tables=k&read=never-all-in+near-all-in&map=1")).is_ok());
    for wrong in ["b.bps?tables=k&read=never-all-in+near-all-in&map=1", "a.bps?tables=l&read=never-all-in+near-all-in&map=1", "a.bps?tables=k&map=1"] {
        assert!(split(&format!("{council}|over:streets=river@blueprint:{wrong}")).is_err(), "{wrong}");
    }
    let patched = council.replace("&map=1", "&map=1&patch=p.patch?only=two-far");
    let over = |name: &str| format!("over:streets=river@{name}");
    let file = "blueprint:a.bps?tables=k&read=never-all-in+near-all-in&map=1";
    let on = |patch: &str| over(&format!("patched:{file}|{patch}"));
    assert!(split(&format!("{patched}|{}", on("p.patch?only=two-far"))).is_ok());
    for (council, searcher) in [(&patched, on("p.patch")), (&patched, over(file)), (&council.to_string(), on("p.patch?only=two-far")), (&patched, on("p.patch?only=two-far").replace("a.bps", "b.bps"))] {
        assert!(split(&format!("{council}|{searcher}")).is_err(), "{council}|{searcher}");
    }
    assert!(split(council).is_err());
    let searcher = "over:streets=river@blueprint:a.bps?tables=k&read=never-all-in+near-all-in&map=1";
    assert_eq!(split(&format!("rest=open:{council}|{searcher}")), Ok((Words { rests: Rests::Open, hands: None }, council, searcher)));
    assert_eq!(split(&format!("rest=late:{council}|{searcher}")), Ok((Words { rests: Rests::Late, hands: None }, council, searcher)));
    assert!(split(&format!("rest=now:{council}|{searcher}")).is_err());
    assert_eq!(split(&format!("{council}|{searcher}")), Ok((Words::default(), council, searcher)));
    let hands = |word: &str| split(&format!("hands={word}:{council}|{searcher}")).map(|x| (x.0, x.1.to_string(), x.2.to_string()));
    let told = |posterior, blind| Ok((Words { rests: Rests::Never, hands: Some(Telling { mix: Mix { posterior, blind }, river_only: false }) }, council.to_string(), searcher.to_string()));
    assert_eq!((hands("posterior"), hands("equal+0.2")), (told(true, 0.0), told(false, 0.2)));
    let late = Telling { mix: Mix { posterior: true, blind: 0.0 }, river_only: true };
    assert_eq!(hands("posterior@river").map(|x| x.0), Ok(Words { rests: Rests::Never, hands: Some(late) }));
    assert!(["", "guess", "posterior+2", "posterior@turn", "@river", "posterior:rest=open"].iter().all(|x| hands(x).is_err()));
    let paper: Shared = Arc::new(Paper { thinks: true });
    assert!(Both::new(self::council("file"), paper).is_err(), "a council whose dice come from the deal can't say its chances");
}

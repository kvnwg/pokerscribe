//! The council at this table is the council of the exam: the same moves for the same cards, seeds and history, with its
//! memory over a whole session. The exam's own arena plays a session. Then the table plays it again, with a person in one
//! chair who makes the moves that chair made in the arena. Every card, every move and every result must be the same.

use std::sync::{Arc, Mutex, OnceLock};

use arena::{mix, Agent, SessionConfig};
use council::agent::{agent, Council, Fixed, Named, Trial};
use council::File;
use exam::play::{play_seen, Others};
use exam::tables::{table, Kind};
use nlhe::{Action, State};
use play::{Adviser, Order, Seat, Settings, Table};

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const SEED: u64 = 1_316_605;
const STREAM: u64 = 9;

/// The councils of our best bot as they were frozen: since 30 December (`BRAVER`), before it (`SAFER`), and where no second one of ours sits (`NEXT`).
const SAFER: &str = include_str!("../../../../docs/research/runs/council/FROZEN_PAYS.md");
const BRAVER: &str = include_str!("../../../../docs/research/runs/exam/braver/FROZEN_BRAVER.md");
const NEXT: &str = include_str!("../../../../docs/research/runs/exam/told/FROZEN_NEXT.md");

/// The last one with doubles of people whom nobody ever was, as the next whole bot may have them (`docs/research/runs/council/smooth_d/README.md`).
fn smooth() -> &'static str {
    static PAGE: OnceLock<String> = OnceLock::new();
    PAGE.get_or_init(|| {
        // By lines, because a checkout on Windows ends them with "\r\n".
        let own = |line: &str| line.starts_with("council:") && line.ends_with("&shared=off");
        assert_eq!(NEXT.lines().filter(|line| own(line)).count(), 1, "the council's own line");
        NEXT.lines().map(|line| if own(line) { format!("{line}&doubles=small\n") } else { format!("{line}\n") }).collect()
    })
}

/// One of them on a small strategy that needs no file, with every word of its name: the options and those of a trial
/// (`rise=`, `copies=`, `pull=` and the like), which the name keeps apart. The mend for big raises belongs to the file, so it stays out.
fn council(page: &str, home: bool) -> Arc<Council> {
    let name = page.lines().find_map(|x| x.strip_prefix("council:")).expect("the frozen name on a line of its own").replace("&patch=MEND?from=1.6", "");
    let Named { mut options, trial, .. } = Named::parse(&name).unwrap();
    options.fixed = options.fixed.map(|fixed| Fixed { home, ..fixed });
    Arc::new(Council::new(Arc::new(toy::Toy), options).on_trial(trial))
}

/// The council of our best bot has words of a trial, and `council` above plays with them: without them it makes other moves.
#[test]
fn the_words_of_a_trial_are_played_too() {
    let name = BRAVER.lines().find_map(|x| x.strip_prefix("council:")).unwrap().replace("&patch=MEND?from=1.6", "");
    let Named { options, trial, .. } = Named::parse(&name).unwrap();
    assert_ne!(trial, Trial::default());
    let without = Arc::new(Council::new(Arc::new(toy::Toy), options));
    let hands = |council: Arc<Council>| in_the_arena(&agent("council", council), &Others::Weak(Kind::Formula), 300);
    let (ours, other) = (hands(council(BRAVER, true)), hands(without));
    assert!(ours.iter().zip(&other).any(|(a, b)| a.0 != b.0), "another council");
}

/// The word `doubles=small` is played too: some move is another one, and the bot's own words stay.
#[test]
fn the_word_for_people_whom_nobody_ever_was_is_played_too() {
    let hands = |page| Kind::ALL.map(|kind| in_the_arena(&agent("council", council(page, true)), &Others::Weak(kind), 300));
    let (ours, smooth) = (hands(NEXT), hands(smooth()));
    assert!(ours.iter().flatten().zip(smooth.iter().flatten()).any(|(a, b)| a.0 != b.0), "another council");
}

/// A hand as the arena played it: how it ended, and what the arm won with the all-in luck taken out.
type Played = (State, f64);

fn in_the_arena(arm: &Agent, others: &Others, hands: u32) -> Vec<Played> {
    let config = SessionConfig { hands, threads: 1, ..SessionConfig::new(SEED, 1) };
    let played = Mutex::new(vec![]);
    let seen = |hand: arena::SessionSeen<'_>| played.lock().unwrap().push((hand.hand.state.clone(), hand.won));
    play_seen(&config, STREAM, others, std::slice::from_ref(arm), &seen).unwrap();
    played.into_inner().unwrap()
}

fn settings() -> Settings {
    // The seed `exam::play` gives the arena, and session 0.
    Settings { order: Order::Arena, ..Settings::new(mix(mix(SEED, 7), STREAM)) }
}

/// Plays the session again at the table, the person making the moves of their chair, and compares every hand. Before each
/// of the person's moves `asked` hears it.
fn again(table: &mut Table, played: &[Played], mut asked: impl FnMut(&mut Table, Action)) {
    let person = table.person().unwrap();
    for (h, (end, won)) in played.iter().enumerate() {
        table.deal().unwrap();
        let mut moves = end.history().iter();
        while let Some(place) = table.to_act() {
            let action = moves.next().expect("no more moves than in the arena").action;
            if place == person {
                asked(table, action);
                table.person_moves(action).unwrap();
            } else {
                table.bot_moves().unwrap();
            }
        }
        assert_eq!(table.finished().unwrap(), end, "hand {h}");
        assert_eq!(table.seen()["result"]["fair"][0], *won, "hand {h}");
        assert_eq!(table.seen()["result"]["illegal"], 0);
    }
}

#[test]
fn one_council_among_weak_players_plays_as_in_the_exam() {
    std::thread::scope(|scope| {
        for (page, kind) in [SAFER, BRAVER, NEXT, smooth()].into_iter().flat_map(|page| Kind::ALL.map(|kind| (page, kind))) {
            scope.spawn(move || {
                let council = council(page, false);
                let (ours, file) = (agent("council", council.clone()), agent("file", council.clone()));
                let played = in_the_arena(&ours, &Others::Weak(kind), 300);
                let mut seats: Vec<Seat> = table(kind, SEED, 0).unwrap().into_iter().map(Seat::Bot).collect();
                // The person sits in the first weak player's chair.
                seats[0] = Seat::Person;
                seats.insert(0, Seat::Bot(file));
                again(&mut Table::new(seats, None, settings()).unwrap(), &played, |_, _| {});
            });
        }
    });
}

#[test]
fn five_councils_around_a_person_play_as_in_the_exam() {
    for (page, kind, chair) in [(SAFER, Kind::Learned, 3), (SAFER, Kind::Amateur, 0), (BRAVER, Kind::Learned, 3), (BRAVER, Kind::Amateur, 0), (NEXT, Kind::Learned, 3), (NEXT, Kind::Amateur, 0)] {
        let five = agent("council", council(page, false));
        let weak = table(kind, SEED, 1).unwrap().swap_remove(chair);
        let played = in_the_arena(&weak, &Others::Strong(five.clone()), 150);
        let mut seats = vec![Seat::Bot(five.clone()); 6];
        seats[0] = Seat::Person;
        again(&mut Table::new(seats, None, settings()).unwrap(), &played, |_, _| {});
    }
}

/// "What would our bot do here?" is answered by a council that has seen the whole session from the person's chair. So if the
/// person plays as the council did in the arena, it names their move every time.
#[test]
fn the_adviser_is_the_council_that_would_sit_there() {
    for (page, home) in [(SAFER, true), (SAFER, false), (BRAVER, true), (BRAVER, false), (NEXT, true), (NEXT, false)] {
        let council = council(page, home);
        let played = in_the_arena(&agent("council", council.clone()), &Others::Weak(Kind::Learned), 300);
        let plain = in_the_arena(&agent("file", Arc::new(Council::new(Arc::new(toy::Toy), Named::parse("x?kinds=none&salt=1&home=seat").unwrap().options))), &Others::Weak(Kind::Learned), 300);
        assert!(played.iter().zip(&plain).any(|(a, b)| a.0 != b.0), "the council does something of its own, or this says nothing");
        let mut seats: Vec<Seat> = table(Kind::Learned, SEED, 0).unwrap().into_iter().map(Seat::Bot).collect();
        seats.insert(0, Seat::Person);
        let adviser = Adviser::Council(Box::new(council::agent::Adviser::new(council)));
        let mut n = 0;
        again(&mut Table::new(seats, Some(adviser), settings()).unwrap(), &played, |table, action| {
            // Heard at every second decision only: that must change nothing.
            n += 1;
            if n % 2 == 0 {
                let chances = table.advice().unwrap().to_vec();
                assert!((chances.iter().map(|x| x.1).sum::<f64>() - 1.0).abs() < 1e-9);
                let of_this = chances.iter().find(|x| x.0 == action).map_or(0.0, |x| x.1);
                // With the file's own moves drawn by a fixed number, there is exactly one.
                assert!(if home { of_this > 1.0 - 1e-9 } else { of_this > 0.0 }, "{action} from {chances:?}");
                assert_eq!(table.advice().unwrap(), chances);
            }
        });
        assert!(n > 200);
    }
}

/// The toy after a little thought: it folds less often after the flop.
struct Stays;

impl lbr::Strategy for Stays {
    fn action_probs(&self, public: &lbr::PublicState<'_>, hole: [nlhe::Card; 2], out: &mut lbr::ActionProbs) {
        let mut file = lbr::ActionProbs::new();
        toy::Toy.chances(public, hole, &mut file);
        let folds = if public.street() == nlhe::Street::Preflop { 0.0 } else { 0.4 * file.prob(Action::Fold) };
        for &(action, p) in file.as_slice() {
            out.push(action, p + folds * (f64::from(action == Action::Call) - f64::from(action == Action::Fold)));
        }
    }
}

/// The council with a searcher under it (`search::both`): in a chair as in the exam's arena, and as the adviser in the person's. An adviser that
/// is heard at every third decision only gives the same answers there as one that is heard at all: what it knows doesn't depend on being heard.
#[test]
fn the_bot_that_thinks_too_sits_and_advises_as_in_the_exam() {
    for page in [SAFER, BRAVER, NEXT, smooth()] {
        the_bot_that_thinks_too(page);
    }
}

fn the_bot_that_thinks_too(page: &str) {
    let both = Arc::new(search::both::Both::new(council(page, false), Arc::new(Stays)).unwrap());
    let bot = search::both::agent("both", both.clone());
    let played = in_the_arena(&bot, &Others::Weak(Kind::Learned), 300);
    for other in [agent("council", council(page, false)), search::agents::shared_agent("searcher", Arc::new(Stays), false)] {
        let other = in_the_arena(&other, &Others::Weak(Kind::Learned), 300);
        assert!(played.iter().zip(&other).any(|(a, b)| a.0 != b.0), "each of the two does something of its own, or this says nothing");
    }
    let mut seats: Vec<Seat> = table(Kind::Learned, SEED, 0).unwrap().into_iter().map(Seat::Bot).collect();
    seats[0] = Seat::Person;
    seats.insert(0, Seat::Bot(bot));
    again(&mut Table::new(seats.clone(), None, settings()).unwrap(), &played, |_, _| {});

    seats[0] = Seat::Person;
    seats[1] = Seat::Bot(table(Kind::Learned, SEED, 0).unwrap().swap_remove(0));
    let answers = |every: usize| {
        let adviser = Adviser::Both(Box::new(search::both::Seated::new(both.clone())));
        let mut said = vec![];
        again(&mut Table::new(seats.clone(), Some(adviser), settings()).unwrap(), &played, |table, action| {
            let heard = (said.len() % every == 0).then(|| table.advice().unwrap().to_vec());
            assert!(heard.iter().all(|x| x.iter().any(|x| x.0 == action && x.1 > 0.0)), "{action} from {heard:?}");
            said.push(heard);
        });
        said
    };
    let (all, some) = (answers(1), answers(3));
    assert!(all.len() > 200 && all.iter().zip(&some).all(|(a, b)| b.is_none() || a == b));
}

/// The app and the measurements write the council's name differently, one with every option and one with the defaults left out. It is one council.
#[test]
fn the_council_of_the_app_is_the_one_that_is_measured() {
    let page = include_str!("../../../../docs/research/runs/council/FROZEN_PAYS.md");
    let frozen = page.lines().find_map(|x| x.strip_prefix("council:")).expect("the frozen name");
    let rows = include_str!("../../../../docs/research/runs/one_bot/rows.sh");
    let measured = rows.lines().find_map(|x| x.strip_prefix("COUNCIL=\"council:$FILE&")).expect("the name in rows.sh").trim_end_matches('"');
    let options = |name: &str| format!("{:?}", Named::parse(name).unwrap().options);
    assert_eq!(options(frozen), options(&format!("FILE?tables=DIR&read=never-all-in+near-all-in&map=1&{measured}")));
}

/// Our best bot since 26 December 2026: the same council, and its file reads tiny bets as the mend says (`ReadRules::tiny_check`,
/// `ReadRules::tiny_first_folds`). The app's own name says the same.
#[test]
fn our_best_bot_is_the_frozen_council_with_the_mend_for_tiny_bets() {
    let name = |page: &'static str| Named::parse(page.lines().find_map(|x| x.strip_prefix("council:")).expect("the frozen name")).unwrap();
    let (old, ours) = (name(include_str!("../../../../docs/research/runs/council/FROZEN_PAYS.md")), name(include_str!("../../../../docs/research/runs/council/FROZEN_TINY_FIRST.md")));
    assert_eq!(format!("{:?}", ours.options), format!("{:?}", old.options));
    assert_eq!(ours.read, blueprint::ReadRules { tiny_check: true, tiny_first_folds: true, ..old.read });
    let app = include_str!("../../../../app/play/bots.py");
    let read = app.lines().find_map(|x| x.strip_prefix("READ = \"read=")).expect("the app's reading").trim_end_matches('"');
    assert_eq!(blueprint::ReadRules::parse(read).unwrap(), ours.read);
}

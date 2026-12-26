//! Single people as a kind of model, against the folk's own players (tuning people; the sealed ones stay shut).

use std::sync::Arc;

use arena::{play_sessions, Agent, Player, SessionConfig, SessionRow, View};
use blueprint::seat::visible_state;
use council::agent::{agent, Council, Named, Trial};
use council::cards::{mask, Starts, HANDS};
use council::dice::Dice;
use council::models::{Boards, Kind, Memo, Model};
use council::notes::Notes;
use council::people::{own, Person, Source};
use council::spot::{Did, Seen};
use council::File;
use nlhe::Action;

#[path = "common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// The folk's seed for tests.
const TABLES: u64 = 1_317_842;

fn lent(count: usize) -> Source {
    let one = &folk::persons(TABLES, 0, 1).expect("a tuning seed")[0];
    Source { net: Arc::clone(one.open().0), count }
}

/// One of the folk, and the model that is to be the same person.
#[derive(Clone)]
struct Both {
    person: folk::Person,
    model: Arc<Model>,
    /// The council's notes on this player, for what they have been through.
    notes: Notes,
}

impl Both {
    fn new(person: folk::Person) -> Both {
        let (net, seat, _) = person.open();
        let model = Arc::new(Model::Person(Arc::new(Person::exactly(Arc::clone(net), seat.clone()))));
        Both { model, notes: Notes::new(&[]), person }
    }
}

impl Player for Both {
    fn begin_session(&mut self, session: u64) {
        self.person.begin_session(session);
        self.notes = Notes::new(&[]);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let s = visible_state(view);
        let (mut boards, moods) = (Boards::default(), self.notes.past.moods());
        boards.see(s.board());
        let legal = view.legal();
        let free = legal.call.is_none();
        let one = if free { Action::Check } else { Action::Fold };
        let moves = [Some(one), legal.call.map(|_| Action::Call), legal.raise.map(|r| Action::RaiseTo(r.min_to))];
        let hand = Starts::get().at(view.hole());
        for (chance, action) in self.person.chances(view).into_iter().zip(moves) {
            let Some(action) = action else { continue };
            let o = Seen::new(&s, action).feeling(&moods);
            // One hand, and the same hand among all others.
            let told = self.model.chance(&boards, &o, hand);
            let mut all = vec![1.0; HANDS];
            self.model.weigh_at(&boards, &o, &s, &mut all);
            assert!((told - chance).abs() < 1e-6, "{:?}: {told} and {chance}", o.did);
            assert!((all[hand] - told).abs() < 1e-12, "{:?}: {} and {told}", o.did, all[hand]);
            assert!(o.did != Did::Check || free);
            let dead = mask(s.board());
            assert!(Starts::get().hands.iter().zip(&all).all(|(h, x)| dead & mask(h) != 0 || (0.0..=1.0).contains(x)));
        }
        self.person.act(view)
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.person.end_hand(view);
        self.notes.lived(&visible_state(view), view.seat());
        assert_eq!(self.notes.past.moods(), self.person.open().2.moods());
    }
}

fn play(arms: &[Agent], sessions: u64, hands: u32, five: &(dyn Fn(u64) -> Vec<Agent> + Sync)) -> Vec<SessionRow> {
    play_sessions(&SessionConfig { hands, threads: 4, ..SessionConfig::new(TABLES, sessions) }, arms, five, &|_| {}).expect("a table")
}

fn council(words: &str, people: Option<&Source>) -> Agent {
    let (trial, rest) = Trial::split(words).expect("words");
    let (options, letters) = rest.split('&').partition::<Vec<_>, _>(|x| !x.starts_with("kinds="));
    let mut options = Named::parse(&format!("toy?{}", options.join("&"))).expect("a name").options;
    if let Some(letters) = letters.first() {
        options.kinds = Kind::of_letters(&letters["kinds=".len()..]).expect("kinds");
    }
    agent("council", Arc::new(Council::with_people(Arc::new(toy::Toy), options, people).on_trial(trial)))
}

/// Somebody who knows a person and has watched the table foretells them to the last hand, moods and all.
#[test]
fn a_model_of_somebody_is_that_somebody() {
    let five = |s| folk::persons(TABLES, s, 5).expect("a tuning seed").into_iter().map(|x| Agent::of("folk", Both::new(x))).collect();
    let rows = play(&[Agent::new("call", || arena::bots::builtin("call").expect("a bot").player())], 8, 40, &five);
    assert_eq!(rows.len(), 8);
}

/// Whoever is dealt out plays as often as they are foretold to.
#[test]
fn they_do_what_they_are_said_to_do() {
    let model = Model::Person(Arc::new(Person::drawn(&lent(3), 5).pop().expect("three")));
    let config = nlhe::Config::new(&[10_000; 6], 50, 100, 0, 5).expect("a hand");
    let s = nlhe::State::new(&config, nlhe::Deal::from_seed(3, 6, 5)).expect("cards");
    let hand = Starts::get().at(s.hole_cards(2));
    let times = 4000;
    let mut count = [0.0; 4];
    (0..times).for_each(|k| count[Seen::new(&s, model.act(&s, s.hole_cards(2), &mut Memo::default(), &mut Dice::new(k))).did as usize] += 1.0 / times as f64);
    for (did, action) in [(Did::Fold, Action::Fold), (Did::Call, Action::Call), (Did::Raise, Action::RaiseTo(200))] {
        let told = model.chance(&Boards::default(), &Seen::new(&s, action), hand);
        assert!((count[did as usize] - told).abs() < 0.03, "{did:?}: {} and {told}", count[did as usize]);
    }
}

/// People who are lent but not asked change nothing, five kinds make legal moves that repeat, and a voice of a fifth is the plain average.
#[test]
fn a_council_can_ask_them() {
    let people = lent(24);
    let five = |s| folk::table(TABLES, s).expect("a tuning seed");
    let average = "salt=1&home=seat&agree=off&margin=0&hedge=0&gate=off";
    let arms = [
        council("salt=1&home=seat", None),
        council("salt=1&home=seat", Some(&people)),
        council(&format!("{average}&kinds=GTDR"), Some(&people)),
        council(&format!("{average}&kinds=GTDRP"), Some(&people)),
        council(&format!("{average}&kinds=GTDRP&voice=0.2"), Some(&people)),
        council(&format!("{average}&kinds=GTDRP&voice=0.6"), Some(&people)),
        council(&format!("{average}&kinds=P"), Some(&people)),
    ];
    let rows = play(&arms, 6, 25, &five);
    assert_eq!(rows, play(&arms, 6, 25, &five));
    let same = |a: usize, b: usize| rows.iter().all(|r| r.bb_per_100[a] == r.bb_per_100[b]);
    assert!(rows.iter().all(|r| r.illegal == [0; 7]), "{rows:?}");
    assert!(same(0, 1) && same(3, 4), "{rows:?}");
    assert!(!same(2, 3) && !same(3, 5) && !same(3, 6), "{rows:?}");
}

/// No name reaches people that the council doesn't have.
#[test]
fn a_name_asks_only_for_its_own_people() {
    assert_eq!(Named::parse("toy?kinds=GTDRP").is_ok(), own().is_some());
    assert!(Named::parse("toy?kinds=GTDR&voice=0.5").is_err());
    assert!(Trial::split("voice=1").is_err() && Trial::split("voice=0").is_err());
}

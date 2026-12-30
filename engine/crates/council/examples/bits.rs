//! How well is a player foretold? A **measurement**, and no table is played for it but the plain file's own sessions.
//!
//! ```text
//! bits --file 'FILE?tables=DIR&map=1' --maker formula|amateur|learned|G|T|D|R|folk|gut --tables N --seed N [--first K]
//!     [--sessions 40] [--before 300] [--test 60] [--at 0,10,30,100,300] [--fit 0.5:0.5:0.02,...] [--play WORDS] [--threads 4]
//!     [--people folk|own|FILE.bin] [--count 200] [--wrong DIR] --out DIR
//! ```
//!
//! The plain file sits with five players of one maker: the exam's (tuning seeds only) or our own practice players
//! (`council::practice`; the letters of our four kinds). We take the notes a council would take in the first hands of the
//! session, and then every model says how likely it was for each player to do what it did in the `--test` hands after
//! `--before`. The test hands are the same however many hands the notes are from: none of these players change.
//!
//! For every decision and model it writes four numbers, as logarithms: how likely the player's moves of the hand were
//! before this one and with it, over all hands it could hold; and the same with the hand it really held. All else is
//! worked out from these by `docs/research/runs/council/reading/bits.py`.
//!
//! `--fit` asks fitted models too (`council::fitted`): the usual size of a correction before the flop and after it, and the floor.
//! `--fitted 64`: so many of each kind are fitted, the most different ones.
//! `--wrong DIR`: the players with a wrong goal are asked too (`council::wrong`, kind W), as a fifth kind.
//! `--play WORDS`: the session is played by a council, in the words of `room`'s arms, and not by the plain file. Then our own big raises come up too.
//!
//! `--people`: single people (`council::people`) are a fifth kind, `--count` of them, by the folk's network, the council's own or one in a file. **The folk's
//! network is lent for measuring only** (`data/README.md`), and at `--maker folk` (tuning people) it is the right maker.
//!
//! `--maker gut`: the blind kind (`engine/crates/gut`). Nobody looks into it, so there is no truth and no crowd: the truth's numbers are those of somebody who
//! says nothing (1 for everything), and only the difference of two forecasts means something there.
//!
//! `--answers cards|table|learned`: nothing is foretold. Every decision of every hand (the first ones too) is written down for the learner for the answers
//! (`docs/research/runs/council/answers/README.md`, `answers.py` there reads it): the spot, what the player did, what he held; with `table` also 64 hands
//! that he could have had. `--maker wide`: a new wide crowd every session (`own::wide`), only for this.
//!
//! Beside our models it asks: the player itself (the truth), 200 others of the exam's maker, and our own file.

use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{mix, play_sessions, Agent, SessionConfig, SessionSeen, View};
use council::agent::{agent, Council, Named, Trial};
use council::cards::{mask, Starts, HANDS};
use council::fitted::{learn, places, FLOOR, weigh, ByHand, Curves, Fit, Pull, Range};
use council::models::{library_with, Boards, Kind, Model, OpenBook};
use council::notes::Notes;
use council::reading::Reading;
use council::people::{self, Moods, Person, Source};
use council::spot::{Did, Seen, SEATS};
use council::{unlike, File};
use exam::open_book::Open;
use folk::past::{entered, Past};
use lbr::PublicState;
use nlhe::{Action, Config, EvalRanker, Rng, State};
use rayon::prelude::*;

#[path = "players/own.rs"]
mod own;
#[path = "../tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

/// Others of the exam's maker, and the seed that draws them: the crowd of `room.rs`.
const CROWD: u64 = 200;
const CROWD_SEED: u64 = 1_317_723;
/// The council's own floors (`council::notes`).
const LEAST_HAND: f64 = 1e-3;
const LEAST_SHOWN: f64 = 0.02;
/// The least chance our own file gives to anything another player does (`council::reading`).
const LEAST_OF_FILE: f64 = 0.002;

/// One of the exam's weak players whose strategy is known.
#[derive(Clone, Copy)]
struct Book(Open);

impl std::fmt::Debug for Book {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("an open book")
    }
}

impl OpenBook for Book {
    fn weigh(&self, s: &State, did: Did, weights: &mut [f64]) {
        self.0.weigh(&View::new(s, s.current_player().expect("somebody to act"), 0), did as usize, weights);
    }
    fn act(&self, s: &State, seed: u64) -> Action {
        self.0.act(&View::new(s, s.current_player().expect("somebody to act"), seed))
    }
}

/// Our own file as somebody to be foretold by.
struct OurFile(Arc<dyn File>);

impl std::fmt::Debug for OurFile {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("our file")
    }
}

impl OpenBook for OurFile {
    fn weigh(&self, s: &State, did: Did, weights: &mut [f64]) {
        let live: Vec<usize> = (0..HANDS).filter(|&i| weights[i] != 0.0 && mask(&Starts::get().hands[i]) & mask(s.board()) == 0).collect();
        let held: Vec<_> = live.iter().map(|&i| Starts::get().hands[i]).collect();
        let free = s.max_bet() == s.bets()[s.current_player().expect("somebody to act")];
        let kinds: &[Action] = match did {
            Did::Raise if free => &[Action::Check],
            Did::Raise => &[Action::Fold, Action::Call],
            Did::Fold => &[Action::Fold],
            Did::Check => &[Action::Check],
            Did::Call => &[Action::Call],
        };
        let (mut sum, mut one) = (vec![0.0; held.len()], vec![0.0; held.len()]);
        for &kind in kinds {
            self.0.action_prob_for_range(&PublicState::new(s), kind, &held, &mut one);
            sum.iter_mut().zip(&one).for_each(|(a, b)| *a += b);
        }
        for (&i, x) in live.iter().zip(sum) {
            weights[i] *= if did == Did::Raise { 1.0 - x } else { x }.max(LEAST_OF_FILE);
        }
    }
    fn act(&self, _: &State, _: u64) -> Action {
        unreachable!("it is only asked")
    }
}

/// In the place of a truth that nobody knows: every move was sure.
#[derive(Debug)]
struct Unknown;

impl OpenBook for Unknown {
    fn weigh(&self, _: &State, _: Did, _: &mut [f64]) {}
    fn act(&self, _: &State, _: u64) -> Action {
        unreachable!("it is only asked")
    }
}

#[derive(Clone, Copy)]
enum Maker {
    Exam(exam::Kind),
    Own(Kind),
    Folk,
    Gut,
    Wide,
}

impl Maker {
    fn named(name: &str) -> Maker {
        if name == "folk" {
            return Maker::Folk;
        }
        if name == "gut" {
            return Maker::Gut;
        }
        if name == "wide" {
            return Maker::Wide;
        }
        let own = || own::maker(name).unwrap_or_else(|| panic!("--maker {name}"));
        exam::Kind::named(name).map_or_else(|| Maker::Own(own()), Maker::Exam)
    }

    fn agents(&self, seed: u64, session: u64) -> Vec<Agent> {
        match self {
            Maker::Exam(kind) => exam::table(*kind, seed, session).expect("a tuning seed"),
            Maker::Own(kind) => own::agents(*kind, seed, session),
            Maker::Folk => folk::table(seed, session).expect("a tuning seed"),
            Maker::Gut => gut::tables::table(seed, session),
            Maker::Wide => own::wide(seed, session),
        }
    }

    fn truth(&self, seed: u64, session: u64) -> Vec<Model> {
        match self {
            Maker::Exam(kind) => Open::table(*kind, seed, session).expect("a tuning seed").into_iter().map(|x| Model::Open(Arc::new(Book(x)))).collect(),
            Maker::Own(kind) => own::truth(*kind, seed, session),
            Maker::Folk => folk::persons(seed, session, 5).expect("a tuning seed").iter().map(exactly).collect(),
            Maker::Gut | Maker::Wide => (0..5).map(|_| Model::Open(Arc::new(Unknown))).collect(),
        }
    }

    fn crowd(&self) -> Vec<Model> {
        match self {
            Maker::Exam(kind) => (0..CROWD).map(|i| Model::Open(Arc::new(Book(Open::drawn(*kind, &mut Rng::new(mix(CROWD_SEED, i))))))).collect(),
            Maker::Own(_) | Maker::Gut | Maker::Wide => vec![],
            Maker::Folk => Person::drawn(&Source { net: folks(), count: CROWD as usize }, CROWD_SEED).into_iter().map(|x| Model::Person(Arc::new(x))).collect(),
        }
    }
}

/// One of the folk as a model, moods aside.
fn exactly(x: &folk::Person) -> Model {
    let (net, seat, _) = x.open();
    Model::Person(Arc::new(Person::exactly(Arc::clone(net), seat.clone())))
}

/// The folk's own network.
fn folks() -> Arc<folk::net::Net> {
    Arc::clone(folk::persons(1_317_845, 0, 1).expect("a tuning seed")[0].open().0)
}

/// What everybody has been through, by player.
type Pasts = [Past; 6];

/// The moods in a hand, by seat.
fn moods_of(pasts: &Pasts, ids: &[u32]) -> [Moods; SEATS] {
    std::array::from_fn(|seat| ids.get(seat).map_or(Moods::default(), |&id| pasts[id as usize].moods()))
}

/// A hand is over.
fn lived(pasts: &mut Pasts, (s, ids): &Played) {
    let nets = s.payouts(&EvalRanker).expect("the hand is over");
    for (seat, &id) in ids.iter().enumerate() {
        pasts[id as usize].add(nets[seat] as f32 / s.big_blind() as f32, entered(s.history(), seat));
    }
}

/// A hand of a session: how it ended, and who sat where.
type Played = (State, Vec<u32>);

fn begun(s: &State) -> State {
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
    State::new(&config, *s.deal()).expect("the same cards")
}

/// What `models` say of a hand that was played, added to `notes` (by player, then by model), as `council::notes` does for the library.
fn note(models: &[Model], (s, ids): &Played, moods: &[Moods; SEATS], us: usize, notes: &mut [Vec<f64>]) {
    let starts = Starts::get();
    let shown = s.active_mask().count_ones() >= 2;
    let dead = mask(&s.hole_cards(us)) | mask(s.board());
    let live = starts.hands.iter().filter(|h| dead & mask(&h[..]) == 0).count() as f64;
    let mut chances: Vec<Vec<Vec<f64>>> = vec![vec![]; s.num_players()];
    let mut boards = Boards::default();
    let mut at = begun(s);
    for m in s.history() {
        let seat = m.seat as usize;
        if seat != us {
            boards.see(at.board());
            let up = shown && !s.is_folded(seat);
            let hand = starts.at(s.hole_cards(seat));
            if chances[seat].is_empty() {
                let start: Vec<f64> = (0..HANDS).map(|i| if if up { i == hand } else { dead & mask(&starts.hands[i]) == 0 } { 1.0 } else { 0.0 }).collect();
                chances[seat] = vec![start; models.len()];
            }
            let o = Seen::new(&at, m.action).feeling(&moods[seat]);
            for (model, weights) in models.iter().zip(&mut chances[seat]) {
                let before = if up { std::mem::replace(&mut weights[hand], 1.0) } else { 0.0 };
                model.weigh_at(&boards, &o, &at, weights);
                if up {
                    weights[hand] = before * weights[hand].max(LEAST_SHOWN);
                }
            }
        }
        at.apply(m.action).expect("a legal move");
    }
    for (seat, all) in chances.into_iter().enumerate().filter(|x| !x.1.is_empty()) {
        let up = shown && !s.is_folded(seat);
        for (note, weights) in notes[ids[seat] as usize - 1].iter_mut().zip(all) {
            let sum: f64 = weights.iter().sum();
            *note += (if up { sum } else { sum / live }).max(LEAST_HAND).ln();
        }
    }
}

/// Every decision of a test hand: its line in the table, and four numbers for each model.
#[allow(clippy::too_many_arguments)]
fn foretold(models: &[&Model], truth: &[Model], (s, ids): &Played, moods: &[Moods; SEATS], hand: usize, us: usize, rows: &mut Vec<String>, numbers: &mut Vec<f32>) {
    let starts = Starts::get();
    let shown = s.active_mask().count_ones() >= 2;
    let mut weights: Vec<Vec<Vec<f64>>> = vec![vec![]; s.num_players()];
    let mut turns = vec![0; s.num_players()];
    let mut boards = Boards::default();
    let mut at = begun(s);
    // Who raised last on the street, and how often somebody has.
    let (mut raiser, mut raises, mut street) = (None, 0, at.street());
    for m in s.history() {
        let seat = m.seat as usize;
        if at.street() != street {
            (raiser, raises, street) = (None, 0, at.street());
        }
        if seat != us {
            boards.see(at.board());
            let board = mask(at.board());
            let free: Vec<bool> = starts.hands.iter().map(|h| board & mask(h) == 0).collect();
            let count = free.iter().filter(|x| **x).count() as f64;
            let held = starts.at(s.hole_cards(seat));
            let who = ids[seat] as usize - 1;
            let all = &mut weights[seat];
            if all.is_empty() {
                *all = vec![vec![1.0; HANDS]; models.len() + 1];
            }
            let o = Seen::new(&at, m.action).feeling(&moods[seat]);
            for (model, w) in models.iter().copied().chain([&truth[who]]).zip(all) {
                w.iter_mut().zip(&free).filter(|x| !x.1).for_each(|(w, _)| *w = 0.0);
                let (before, with) = (w.iter().sum::<f64>() / count, w[held]);
                model.weigh_at(&boards, &o, &at, w);
                let after = w.iter().sum::<f64>() / count;
                numbers.extend([before, after, with, w[held]].map(|x| x.max(1e-30).ln() as f32));
            }
            let place = if at.board().is_empty() { 1.0 - starts.place[held] } else { council::cards::OnBoard::new(at.board()).place[held] as f64 };
            let live = (0..s.num_players()).filter(|&p| p != seat && !at.is_folded(p)).count();
            rows.push(format!(
                "{},{hand},{},{},{},{},{},{},{live},{},{},{place:.3},{},{raises}",
                who, turns[seat], at.street().index(), o.facts.free() as u8, o.did as u8, at.pot(), o.facts.to_call,
                !at.is_folded(us) as u8, (shown && !s.is_folded(seat)) as u8, (raiser == Some(us)) as u8
            ));
            turns[seat] += 1;
        }
        if Seen::new(&at, m.action).did == Did::Raise {
            (raiser, raises) = (Some(seat), raises + 1);
        }
        at.apply(m.action).expect("a legal move");
    }
}

/// Fitted models written down of each kind, the best ones.
const KEPT: usize = 24;

/// The fitted models of one player: which ones, how well each foretold it, and its corrections; and by kind how well all of them did.
struct Fitted {
    chosen: Vec<(usize, f64, Fit)>,
    kinds: Vec<f64>,
}

impl Fitted {
    fn of(curves: &[Curves], sizes: &[usize], pull: &Pull) -> Fitted {
        let (mut chosen, mut kinds, mut from) = (vec![], vec![], 0);
        for &n in sizes {
            let mut all: Vec<(usize, f64, Fit)> = (from..from + n).map(|i| { let (fit, told) = curves[i].fit(pull); (i, told, fit) }).collect();
            all.sort_by(|a, b| b.1.total_cmp(&a.1));
            let best = all[0].1;
            kinds.push(best + (all.iter().map(|x| (x.1 - best).exp()).sum::<f64>() / n as f64).ln());
            chosen.extend(all.into_iter().take(KEPT));
            from += n;
        }
        Fitted { chosen, kinds }
    }
}

/// [`foretold`] by the fitted models: `fitted` has several sets of them, each by player, and each set gets four numbers for each decision and model.
fn foretold_by_fitted(models: &[&Model], fitted: &[Vec<Fitted>], (s, ids): &Played, us: usize, numbers: &mut [Vec<f32>]) {
    let starts = Starts::get();
    let mut ranges: Vec<Vec<Vec<Range>>> = vec![vec![]; s.num_players()];
    let mut boards = Boards::default();
    let mut at = begun(s);
    for m in s.history() {
        let seat = m.seat as usize;
        if seat != us {
            boards.see(at.board());
            let board = mask(at.board());
            let held = starts.at(s.hole_cards(seat));
            let who = ids[seat] as usize - 1;
            let all = &mut ranges[seat];
            if all.is_empty() {
                *all = fitted.iter().map(|x| vec![Range::any(); x[who].chosen.len()]).collect();
            }
            let o = Seen::new(&at, m.action);
            let places = places(&boards, o.street);
            let count = starts.hands.iter().filter(|h| board & mask(&h[..]) == 0).count() as f64;
            let mut any = Range::any();
            if o.street > 0 {
                any.after(board);
            }
            // What a model does here is asked once for all sets.
            let mut asked: Vec<Option<ByHand>> = models.iter().map(|_| None).collect();
            for ((fitted, ranges), numbers) in fitted.iter().zip(all).zip(numbers.iter_mut()) {
                for ((i, _, fit), range) in fitted[who].chosen.iter().zip(ranges) {
                    if o.street > 0 {
                        range.after(board);
                    }
                    let (before, with) = (range.sum() / count, range.of(held));
                    weigh(asked[*i].get_or_insert_with(|| ByHand::of(models[*i], &boards, &o, &any)), fit, &o, &places, range);
                    numbers.extend([before, range.sum() / count, with, range.of(held)].map(|x| x.max(1e-30).ln() as f32));
                }
            }
        }
        at.apply(m.action).expect("a legal move");
    }
}

/// Hands that stand for every hand a player could have had, if nobody saw his.
const COULD: usize = 64;

/// Every decision of a session for the learner for the answers: two tables, before the flop and after it, each decision with 22 numbers and, if `table`, the place, the draw and what an
/// amateur sees of [`COULD`] hands he could have had, the same ones all through a hand. Cards that anybody saw when the hand was over aren't among them, and ours aren't.
fn answers(hands: &[Played], us_at: &dyn Fn(&[u32]) -> usize, table: bool) -> [Vec<f32>; 2] {
    let starts = Starts::get();
    let mut out = [vec![], vec![]];
    // From the best starting hand to the worst.
    let mut sorted: Vec<usize> = (0..HANDS).collect();
    sorted.sort_by(|&a, &b| starts.place[a].total_cmp(&starts.place[b]));
    for (n, (s, ids)) in hands.iter().enumerate() {
        let us = us_at(ids);
        let shown = s.active_mask().count_ones() >= 2;
        let up = |seat: usize| shown && !s.is_folded(seat);
        let seen = (0..s.num_players()).filter(|&p| p != us && up(p)).fold(mask(&s.hole_cards(us)) | mask(s.board()), |all, p| all | mask(&s.hole_cards(p)));
        let live: Vec<usize> = sorted.iter().copied().filter(|&i| seen & mask(&starts.hands[i]) == 0).collect();
        let mut could: Vec<Vec<usize>> = vec![vec![]; s.num_players()];
        let mut turns = vec![0; s.num_players()];
        let mut at = begun(s);
        let (mut raiser, mut raises, mut street) = (None, 0, at.street());
        for m in s.history() {
            let seat = m.seat as usize;
            if at.street() != street {
                (raiser, raises, street) = (None, 0, at.street());
            }
            let o = Seen::new(&at, m.action);
            if seat != us {
                let (held, who) = (starts.at(s.hole_cards(seat)), ids[seat] as usize - 1);
                let (f, bb) = (o.facts, o.facts.bb);
                let others = (0..s.num_players()).filter(|&p| p != seat && !at.is_folded(p)).count();
                let on = (o.street > 0).then(|| council::cards::OnBoard::new(at.board()));
                let what = |i: usize| match &on {
                    None => [1.0 - starts.place[i] as f32, 0.0, 0.0],
                    Some(b) => [b.place[i], b.draw[i] as f32, b.amateur[i] as f32],
                };
                let to = if let Action::RaiseTo(x) = m.action { x as f64 / bb } else { 0.0 };
                let from_button = (seat + s.num_players() - s.button()) % s.num_players();
                let row = &mut out[(o.street > 0) as usize];
                row.extend([n as f32, who as f32, turns[seat] as f32, o.street as f32, o.did as u8 as f32, up(seat) as u8 as f32]);
                row.extend([f.bet / bb, f.to_call / bb, f.pot / bb, f.most / bb, others as f64, f.can_raise as u8 as f64, raises as f64, at.bets()[seat] as f64 / bb].map(|x| x as f32));
                row.extend([(raiser == Some(us)) as u8 as f32, from_button as f32, to as f32, o.cell as f32, starts.start[held] as f32]);
                row.extend(what(held));
                if table {
                    if could[seat].is_empty() {
                        // One of each part of the live hands, from the best to the worst.
                        let mut rng = Rng::new(mix(mix(n as u64, seat as u64), 78));
                        let step = live.len() as f64 / COULD as f64;
                        could[seat] = (0..COULD).map(|k| live[(((k as f64 + rng.below(1000) as f64 / 1000.0) * step) as usize).min(live.len() - 1)]).collect();
                    }
                    could[seat].iter().for_each(|&i| row.extend(what(i)));
                }
                turns[seat] += 1;
            }
            if o.did == Did::Raise {
                (raiser, raises) = (Some(seat), raises + 1);
            }
            at.apply(m.action).expect("a legal move");
        }
    }
    out
}

fn main() {
    let mut args: HashMap<String, String> = HashMap::new();
    let mut words = std::env::args().skip(1);
    while let Some(key) = words.next() {
        let value = words.next().unwrap_or_else(|| panic!("{key} needs a value"));
        args.insert(key.trim_start_matches("--").into(), value);
    }
    let get = |key: &str, usual: &str| args.get(key).cloned().unwrap_or(usual.into());
    let number = |key: &str, usual: &str| get(key, usual).parse::<u64>().unwrap_or_else(|_| panic!("--{key}: a number"));
    let (seed, tables, name) = (number("seed", "0"), number("tables", "0"), get("maker", ""));
    assert!(own::seed(seed) || (1_317_986..=1_318_045).contains(&seed), "--seed: one of the better reading's, of the page about more kinds or of the single people's");
    let maker = Maker::named(&name);
    match maker {
        Maker::Exam(_) | Maker::Gut => assert!((1_316_601..=1_316_700).contains(&tables), "--tables: a tuning seed"),
        Maker::Own(..) | Maker::Wide => assert!(own::seed(tables), "--tables: one of the better reading's or of the page about more kinds"),
        Maker::Folk => assert!(folk::Range::Tuning.seeds().contains(&tables), "--tables: a tuning seed of the folk"),
    }
    let file: Arc<dyn File> = match get("file", "").as_str() {
        "toy" => Arc::new(toy::Toy),
        name => Named::parse(name).and_then(|x| x.open_file()).unwrap_or_else(|e| panic!("{name}: {e}")),
    };
    let (before, test) = (number("before", "300") as usize, number("test", "60") as usize);
    let when: Vec<usize> = get("at", "0,10,30,100,300").split(',').map(|x| x.parse().expect("--at: numbers")).collect();
    assert!(when.iter().all(|&n| n <= before), "--at: not more than --before");
    // Corrections: their usual size before the flop and after it, and the floor; several, with a comma between two.
    let pulls: Vec<Pull> = get("fit", "")
        .split(',')
        .filter(|x| !x.is_empty())
        .map(|x| {
            let n: Vec<f64> = x.split(':').map(|x| x.parse().expect("--fit: numbers")).collect();
            Pull { before: n[0], after: n[1], floor: n[2], tilt: 0.0, start: 0.0 }
        })
        .collect();
    let threads = number("threads", "4") as usize;
    let config = SessionConfig {
        first: number("first", "0"),
        hands: (before + test) as u32,
        threads,
        ..SessionConfig::new(seed, number("sessions", "40"))
    };
    let out = get("out", "");
    std::fs::create_dir_all(&out).expect("--out: a folder");

    // Played by the plain file, or by the council that `--play` names.
    let (trial, words) = Trial::split(&get("play", "kinds=none&notes=off&gate=off")).unwrap_or_else(|e| panic!("{e}"));
    let options = Named::parse(&format!("f?{words}")).unwrap_or_else(|e| panic!("{words}: {e}")).options;
    let council = agent("ours", Arc::new(Council::new(Arc::clone(&file), options).on_trial(trial)));
    let played: Mutex<HashMap<u64, Vec<Option<Played>>>> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let mut all = played.lock().expect("no thread has died");
        let hands = all.entry(x.session).or_insert_with(|| vec![None; before + test]);
        hands[x.number as usize] = Some((x.hand.state.clone(), x.ids.to_vec()));
    };
    play_sessions(&config, &[council], &|s| maker.agents(tables, s), &seen).expect("a table");
    let mut played: Vec<(u64, Vec<Played>)> =
        played.into_inner().expect("no thread has died").into_iter().map(|(s, all)| (s, all.into_iter().map(|x| x.expect("every hand")).collect())).collect();
    played.sort_by_key(|x| x.0);

    if let Some(how) = args.get("answers") {
        if how == "learned" {
            // What the engine's learner makes of the first hands if it sees every card, to be held against what `answers.py` makes of them.
            for (session, hands) in &played {
                let mut learner = council::answers::Learner::default();
                let start = std::time::Instant::now();
                for (s, ids) in &hands[..before] {
                    let ids: Vec<Option<u32>> = ids.iter().map(|&id| Some(id).filter(|x| *x != 0)).collect();
                    learner.watch(s, ids.iter().position(|x| x.is_none()).expect("we sit somewhere"), &ids, |_| true);
                    learner.learn(council::answers::FirstGuess::get(), |_| true);
                }
                eprintln!("{before} hands learned in {:.2} s", start.elapsed().as_secs_f64());
                let all: Vec<u8> = (1..6).flat_map(|id| learner.numbers(id).expect("somebody").to_vec()).flat_map(f64::to_le_bytes).collect();
                std::fs::write(format!("{out}/{name}-{session}.learned"), all).expect("written");
            }
            return;
        }
        let table = match how.as_str() { "table" => true, "cards" => false, x => panic!("--answers {x}: cards or table") };
        let us_at = |ids: &[u32]| ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let pool = rayon::ThreadPoolBuilder::new().num_threads(threads).build().expect("a thread pool");
        pool.install(|| played.par_iter().for_each(|(session, hands)| {
            for (rows, part) in answers(hands, &us_at, table).iter().zip(["before", "after"]) {
                let bytes: Vec<u8> = rows.iter().flat_map(|x| x.to_le_bytes()).collect();
                std::fs::write(format!("{out}/{name}-{session}.{part}"), bytes).expect("written");
            }
        }));
        return println!("{name}: {} sessions written down", played.len());
    }
    assert!(!matches!(maker, Maker::Wide), "--maker wide is for --answers");

    // Foretold.
    let count = number("count", "200") as usize;
    let source = match get("people", "").as_str() {
        "" => None,
        "folk" => Some(Source { net: folks(), count }),
        "own" => Some(Source { count, ..people::own().expect("the council has people of its own") }),
        file => {
            let bytes = std::fs::read(file).unwrap_or_else(|e| panic!("--people {file}: {e}"));
            Some(Source { net: Arc::new(folk::net::Net::from_bytes(&bytes).unwrap_or_else(|e| panic!("--people {file}: {e}"))), count })
        }
    };
    assert!(source.is_none() || pulls.is_empty(), "--fit: not for single people");
    let wrong = args.get("wrong").map(std::path::Path::new);
    let more = source.as_ref().map(|_| Kind::People).into_iter().chain(wrong.map(|_| Kind::Wrong));
    let kinds: Vec<Kind> = Kind::ALL.into_iter().chain(more).collect();
    let ours = library_with(&kinds, 1, source.as_ref(), wrong);
    let crowd = maker.crowd();
    let us_too = Model::Open(Arc::new(OurFile(Arc::clone(&file))));
    let order: Vec<Vec<usize>> = ours.iter().map(|x| unlike::order(x)).collect();
    let sizes: Vec<usize> = ours.iter().map(Vec::len).collect();
    let most = number("fitted", "64") as usize;
    let tailored: Vec<Vec<usize>> = order.iter().map(|x| x.iter().take(most).copied().collect()).collect();
    std::fs::write(
        format!("{out}/{name}.json"),
        format!("{{\"maker\":\"{name}\",\"tables\":{tables},\"seed\":{seed},\"at\":{when:?},\"test\":{test},\"kinds\":{sizes:?},\"letters\":\"{}\",\"crowd\":{},\"kept\":{KEPT},\"fits\":[{}],\"order\":{order:?}}}\n",
            kinds.iter().map(|x| x.letter()).collect::<String>(), crowd.len(), pulls.iter().map(|p| format!("[{},{},{}]", p.before, p.after, p.floor)).collect::<Vec<_>>().join(",")),
    )
    .expect("written");
    let us_at = |ids: &[u32]| ids.iter().position(|&id| id == 0).expect("we sit somewhere");
    let one = |(session, hands): &(u64, Vec<Played>)| {
        let truth = maker.truth(tables, *session);
        // By player: the council's own notes, and the same for the crowd and our file.
        let mut notes = vec![Notes::new(&ours); 5];
        let others: Vec<Model> = crowd.iter().cloned().chain([us_too.clone()]).collect();
        let mut more = vec![vec![0.0; others.len()]; 5];
        let mut kept: Vec<f32> = vec![];
        let mut pasts = Pasts::default();
        let library: Vec<&Model> = ours.iter().zip(&tailored).flat_map(|(models, who)| who.iter().map(|&i| &models[i])).collect();
        let sizes: Vec<usize> = tailored.iter().map(Vec::len).collect();
        let mut curves = vec![vec![Curves::default(); if pulls.is_empty() { 0 } else { library.len() }]; 5];
        // By pull: which models and how well they foretold, by the hands seen. And all sets of them, by pull and then by the hands seen.
        let mut who = vec![vec![]; pulls.len()];
        let mut sets: Vec<Vec<Vec<Fitted>>> = pulls.iter().map(|_| vec![]).collect();
        for n in 0..=before {
            if when.contains(&n) {
                for (notes, more) in notes.iter().zip(&more) {
                    kept.extend(notes.foretold().iter().flatten().chain(more).map(|&x| x as f32));
                }
                for ((pull, who), sets) in pulls.iter().zip(&mut who).zip(&mut sets) {
                    let fitted: Vec<Fitted> = curves.iter().map(|x| Fitted::of(x, &sizes, pull)).collect();
                    for x in &fitted {
                        who.extend(x.chosen.iter().flat_map(|x| [x.0 as f32, x.1 as f32]).chain(x.kinds.iter().map(|&x| x as f32)));
                    }
                    sets.push(fitted);
                }
            }
            if n == before {
                break;
            }
            let (s, ids) = &hands[n];
            let us = us_at(ids);
            let mut reading = Reading::default();
            reading.follow(s, us, &*file);
            let moods = moods_of(&pasts, ids);
            (0..s.num_players()).for_each(|seat| reading.feel(seat, &moods[seat]));
            for seat in (0..s.num_players()).filter(|&p| p != us) {
                let up = s.active_mask().count_ones() >= 2 && !s.is_folded(seat);
                notes[ids[seat] as usize - 1].add(&ours, &reading, s, us, seat, up);
            }
            note(&others, &hands[n], &moods, us, &mut more);
            lived(&mut pasts, &hands[n]);
            if !pulls.is_empty() {
                for seat in (0..s.num_players()).filter(|&p| p != us) {
                    learn(&library, s, us, seat, &moods[seat], FLOOR, &mut curves[ids[seat] as usize - 1]);
                }
            }
        }
        let all: Vec<&Model> = ours.iter().flatten().chain(&others).collect();
        let (mut rows, mut numbers) = (vec![], vec![]);
        for (i, hand) in hands[before..].iter().enumerate() {
            foretold(&all, &truth, hand, &moods_of(&pasts, &hand.1), i, us_at(&hand.1), &mut rows, &mut numbers);
            lived(&mut pasts, hand);
        }
        let write = |kind: &str, x: &[f32]| {
            let bytes: Vec<u8> = x.iter().flat_map(|x| x.to_le_bytes()).collect();
            std::fs::write(format!("{out}/{name}-{session}.{kind}"), bytes).expect("written");
        };
        write("notes", &kept);
        write("told", &numbers);
        let sets: Vec<Vec<Fitted>> = sets.into_iter().flatten().collect();
        let mut said = vec![vec![]; sets.len()];
        hands[before..].iter().for_each(|hand| foretold_by_fitted(&library, &sets, hand, us_at(&hand.1), &mut said));
        for (i, (who, said)) in who.iter().zip(said.chunks(when.len())).enumerate() {
            write(&format!("who{i}"), who);
            write(&format!("said{i}"), &said.concat());
        }
        let mut f = std::fs::File::create(format!("{out}/{name}-{session}.csv")).expect("written");
        writeln!(f, "who,hand,turn,street,free,did,pot,owed,live,we,shown,place,ours,raises").expect("written");
        rows.iter().for_each(|x| writeln!(f, "{x}").expect("written"));
        rows.len()
    };
    let pool = rayon::ThreadPoolBuilder::new().num_threads(threads).build().expect("a thread pool");
    let decisions: usize = pool.install(|| played.par_iter().map(one).sum());
    println!("{name}: {} sessions, {decisions} decisions foretold", played.len());
}

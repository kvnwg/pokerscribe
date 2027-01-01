//! The first look at `several=` and `reraised=` (README.md here): forecasts, and the one-bet game, without dice. Practice evenings with our plain file in our chair.
//!
//! After the idea of a reviewer of 31 December 2026 (docs/research/runs/review_2026_12_31/readers/council.md, section 1), written anew. His game had one opponent; this one has as many as
//! there are, because "how many are in" can't be seen against one.
//!
//! **The game.** At each decision of ours after the flop every move that the council would try, and the file's own, is priced as if it were the last bet of the hand: whoever still has to answer
//! it folds, calls or raises in his turn, a raise ends the hand for us, and whoever is left shows down. Each kind of model prices it by what it believes of the players after 300 hands, and at
//! last the players' own open books say what each move is worth. How two hands that are hidden shut each other out is left out, the same for all.
//!
//!     screen FILE KIND PEOPLE CARDS FIRST SESSIONS OUT [LATER=150]
use std::collections::HashMap;
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, SessionConfig, SessionSeen, View};
use council::agent::{agent, Council, Named, Trial};
use council::cards::{mask, Starts, HANDS};
use council::fitted::{learn, places, weigh, ByHand, Curves, Fit, More, Pull, Range, FLOOR};
use council::models::{library, Boards, Kind, Model, OpenBook};
use council::people::{Moods, Person};
use council::spot::{Did, Facts, Seen, SEATS};
use council::unlike;
use eval::{Hand, HandRank};
use exam::open_book::Open;
use folk::past::{entered, Past};
use nlhe::{Action, Config, EvalRanker, State};

/// The council without the words, with each of them, with both.
const FORMS: [More; 4] =
    [More { several: false, reraised: false }, More { several: true, reraised: false }, More { several: false, reraised: true }, More { several: true, reraised: true }];
const KINDS: usize = 4;
/// Forms times kinds, and the players' own books behind them.
const SOURCES: usize = FORMS.len() * KINDS + 1;
const FITTED: usize = 64;
const ASKED: usize = 12;
const LEARNED: usize = 300;

fn pull(more: More) -> Pull {
    Pull { before: 1.0, after: 1.0, floor: 0.03, tilt: 0.0, start: 0.0, more }
}

#[derive(Clone, Copy)]
struct Laid(Hand);
impl Laid {
    fn add(hand: Hand, card: u8) -> Hand {
        hand.add(eval::Card::from_index(card).expect("a card"))
    }
    fn out(board: &[u8]) -> Laid {
        Laid(board.iter().fold(Hand::new(), |hand, &c| Laid::add(hand, c)))
    }
    fn with(self, [a, b]: [u8; 2]) -> HandRank {
        Laid::add(Laid::add(self.0, a), b).eval()
    }
}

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

fn agents(kind: &str, people: u64, session: u64) -> Vec<Agent> {
    match kind {
        "folk" => folk::table(people, session).expect("open people"),
        kind => exam::table(exam::Kind::named(kind).expect("a kind"), people, session).expect("a tuning seed"),
    }
}

/// The five players of a table, seen through.
fn truth(kind: &str, people: u64, session: u64) -> Vec<Model> {
    match kind {
        "folk" => folk::persons(people, session, 5)
            .expect("open people")
            .iter()
            .map(|x| {
                let (net, seat, _) = x.open();
                Model::Person(Arc::new(Person::exactly(Arc::clone(net), seat.clone())))
            })
            .collect(),
        kind => Open::table(exam::Kind::named(kind).expect("a kind"), people, session).expect("a tuning seed").into_iter().map(|x| Model::Open(Arc::new(Book(x)))).collect(),
    }
}

type Played = (State, Vec<u32>);

/// The players' moods, which only their own books are told.
fn moods(pasts: &[Past; SEATS], ids: &[u32]) -> [Moods; SEATS] {
    std::array::from_fn(|seat| ids.get(seat).map_or(Moods::default(), |&id| pasts[id as usize].moods()))
}
fn lived(pasts: &mut [Past; SEATS], (s, ids): &Played) {
    let nets = s.payouts(&EvalRanker).expect("the hand is over");
    for (seat, &id) in ids.iter().enumerate() {
        pasts[id as usize].add(nets[seat] as f32 / s.big_blind() as f32, entered(s.history(), seat));
    }
}
fn begun(s: &State) -> State {
    let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
    State::new(&config, *s.deal()).expect("the same cards")
}

/// What is believed of a player: by kind the best models, how much each counts, and its corrections.
type Set = Vec<Vec<(usize, f64, Fit)>>;

fn set_of(curves: &[Curves], sizes: &[usize], pull: &Pull) -> Set {
    let mut from = 0;
    sizes
        .iter()
        .map(|&n| {
            let mut all: Vec<(usize, f64, Fit)> = (from..from + n)
                .map(|i| {
                    let (fit, told) = curves[i].fit(pull);
                    (i, told, fit)
                })
                .collect();
            all.sort_by(|a, b| b.1.total_cmp(&a.1));
            all.truncate(ASKED);
            let best = all[0].1;
            all.iter_mut().for_each(|x| x.1 = (x.1 - best).exp());
            from += n;
            all
        })
        .collect()
}

/// How our hand does against every other one, on boards that may come.
struct Ends {
    /// By end and by hand: 2 we win, 1 we share, 0 we lose, 3 the hand can't be.
    by: Vec<Vec<u8>>,
    /// In the mean of them, by hand.
    mean: Vec<f64>,
}

impl Ends {
    fn of(board: &[u8], mine: [u8; 2]) -> Ends {
        let starts = Starts::get();
        let dead = mask(board) | mask(&mine);
        let deck: Vec<u8> = (0..52u8).filter(|c| dead & (1u64 << c) == 0).collect();
        let ends: Vec<Vec<u8>> = match board.len() {
            5 => vec![vec![]],
            4 => deck.iter().map(|&c| vec![c]).collect(),
            _ => (0..deck.len()).flat_map(|i| (0..i).map(move |j| (i, j))).map(|(i, j)| vec![deck[i], deck[j]]).filter(|x| (x[0] as usize * 31 + x[1] as usize * 17) % 23 == 0).collect(),
        };
        let by: Vec<Vec<u8>> = ends
            .iter()
            .map(|end| {
                let full = [board, end].concat();
                let (gone, laid) = (mask(&full) | mask(&mine), Laid::out(&full));
                let me = laid.with(mine);
                starts.hands.iter().map(|h| if mask(h) & gone != 0 { 3 } else { (me.cmp(&laid.with(*h)) as i8 + 1) as u8 }).collect()
            })
            .collect();
        let mean = (0..HANDS)
            .map(|h| {
                let (sum, n) = by.iter().filter(|x| x[h] != 3).fold((0.0, 0.0), |(sum, n), x| (sum + x[h] as f64 / 2.0, n + 1.0));
                if n > 0.0 { sum / n } else { 0.5 }
            })
            .collect();
        Ends { by, mean }
    }

    /// Our share of the pot at the showdown against hands of these weights.
    fn share(&self, them: &[&[f64]]) -> f64 {
        if let [one] = them {
            let (sum, all) = one.iter().zip(&self.mean).fold((0.0, 0.0), |(sum, all), (w, e)| (sum + w * e, all + w));
            return sum / f64::max(all, 1e-300);
        }
        let of = |end: &Vec<u8>, weights: &[f64]| {
            let (sum, all) = weights.iter().zip(end).filter(|x| *x.1 != 3).fold((0.0, 0.0), |(sum, all), (w, e)| (sum + w * *e as f64, all + w));
            sum / 2.0 / f64::max(all, 1e-300)
        };
        self.by.iter().map(|end| them.iter().map(|w| of(end, w)).product::<f64>()).sum::<f64>() / self.by.len() as f64
    }
}

/// What a source says about one opponent: for each model its corrections and how much each hand counts, or the player's own book.
type Says = Vec<(Option<(usize, Fit)>, Vec<f64>)>;

struct Game<'a> {
    us: usize,
    street: usize,
    fitted: &'a [&'a Model],
    boards: &'a Boards,
    places: &'a [f64],
    any: &'a Range,
    /// By seat and source.
    says: &'a [Vec<Says>],
    /// By seat.
    truth: &'a [Option<&'a Model>],
    moods: &'a [Moods; SEATS],
    ends: &'a Ends,
    /// The chips in the middle, and ours in it, before our move.
    pot: f64,
    ours: f64,
}

impl Game<'_> {
    /// What our move is worth, by source, less what folding is worth: `at` is the hand after it.
    fn worth(&self, at: &State) -> Vec<f64> {
        let mut worth = vec![0.0; SOURCES];
        let left: Vec<(usize, Vec<Vec<f64>>)> = (0..at.num_players())
            .filter(|&p| p != self.us && !at.is_folded(p))
            .map(|p| (p, self.says[p].iter().map(|says| says.iter().fold(vec![0.0; HANDS], |mut all, x| { all.iter_mut().zip(&x.1).for_each(|(a, w)| *a += w); all })).collect()))
            .collect();
        self.go(at, &vec![1.0; SOURCES], left, &mut worth);
        worth
    }

    /// `reach`: how likely each source thinks that it comes to this. `left`: who is still in, and by source how likely each of his hands is.
    fn go(&self, at: &State, reach: &[f64], left: Vec<(usize, Vec<Vec<f64>>)>, worth: &mut [f64]) {
        let paid = at.committed()[self.us] as f64 - self.ours;
        let answers = at.current_player().filter(|&p| p != self.us && at.street().index() == self.street && !Facts::of(at).free() && !at.is_terminal());
        let Some(p) = answers else {
            // What nobody could pay comes back.
            let committed = at.committed();
            let most = (0..at.num_players()).filter(|&p| p != self.us).map(|p| committed[p]).max().unwrap_or(0);
            let back = committed[self.us].saturating_sub(most) as f64;
            let (pot, paid) = (committed.iter().map(|&x| x as f64).sum::<f64>() - back, paid - back);
            for (k, worth) in worth.iter_mut().enumerate() {
                let share = if left.is_empty() { 1.0 } else { self.ends.share(&left.iter().map(|x| &x.1[k][..]).collect::<Vec<_>>()) };
                *worth += reach[k] * (share * pot - paid);
            }
            return;
        };
        let o = Seen::new(at, Action::Fold);
        let f = o.facts;
        let mut asked: HashMap<usize, ByHand> = HashMap::new();
        let (mut folds, mut calls, mut called) = (vec![0.0; SOURCES], vec![0.0; SOURCES], vec![vec![0.0; HANDS]; SOURCES]);
        for (k, says) in self.says[p].iter().enumerate() {
            let (mut all, mut fold, mut raise) = (0.0, 0.0, 0.0);
            let mut add = |h: usize, w: f64, [out, up]: [f64; 2]| {
                all += w;
                fold += w * out;
                raise += w * up;
                called[k][h] += w * (1.0 - out - up).max(0.0);
            };
            for (model, weights) in says {
                match model {
                    Some((i, fit)) => {
                        let by = asked.entry(*i).or_insert_with(|| ByHand::of(self.fitted[*i], self.boards, &o, self.any));
                        for (h, &w) in weights.iter().enumerate().filter(|x| *x.1 > 0.0) {
                            let c = fit.chances(self.street, &f, by.fold[h], by.raise[h], self.places[h]);
                            add(h, w, [c[Did::Fold as usize], c[Did::Raise as usize]]);
                        }
                    }
                    None => {
                        let felt = o.clone().feeling(&self.moods[p]);
                        let one = |did: Did| {
                            let mut x = self.any.0.clone();
                            self.truth[p].expect("an open book").weigh_at(self.boards, &Seen { did, ..felt.clone() }, at, &mut x);
                            x
                        };
                        let (out, up) = (one(Did::Fold), if f.can_raise { one(Did::Raise) } else { vec![0.0; HANDS] });
                        weights.iter().enumerate().filter(|x| *x.1 > 0.0).for_each(|(h, &w)| add(h, w, [out[h], up[h]]));
                    }
                }
            }
            let all = f64::max(all, 1e-300);
            worth[k] -= reach[k] * raise / all * paid;
            folds[k] = reach[k] * fold / all;
            calls[k] = reach[k] * (1.0 - (fold + raise) / all).max(0.0);
        }
        let after = |a: Action| {
            let mut next = at.clone();
            next.apply(a).expect("a legal answer");
            next
        };
        let out: Vec<_> = left.iter().filter(|x| x.0 != p).cloned().collect();
        self.go(&after(Action::Fold), &folds, out, worth);
        let stays = left.into_iter().map(|x| if x.0 == p { (p, called.clone()) } else { x }).collect();
        self.go(&after(Action::Call), &calls, stays, worth);
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [file, kind, people, cards, first, sessions, out, rest @ ..] = &args[..] else { panic!("screen FILE KIND PEOPLE CARDS FIRST SESSIONS OUT [LATER]") };
    let number = |x: &String| x.parse::<u64>().expect("a number");
    let (people, cards, first, sessions, later) = (number(people), number(cards), number(first), number(sessions), rest.first().map_or(150, number) as usize);
    assert!((1_323_001..=1_323_040).contains(&cards) && matches!(people, 1_316_671 | 1_317_859), "cards of this page, people who are open");
    let plain = Named::parse(file).and_then(|x| x.open_file()).unwrap_or_else(|e| panic!("{e}"));
    let (trial, words) = Trial::split("kinds=none&notes=off&gate=off").expect("a trial");
    let options = Named::parse(&format!("f?{words}")).expect("a name").options;
    let hero = agent("ours", Arc::new(Council::new(Arc::clone(&plain), options).on_trial(trial)));

    let starts = Starts::get();
    let all = library(&Kind::ALL, 1, None);
    let order: Vec<Vec<usize>> = all.iter().map(|x| unlike::order(x)).collect();
    let fitted: Vec<&Model> = all.iter().zip(&order).flat_map(|(models, who)| who.iter().take(FITTED).map(|&i| &models[i])).collect();
    let sizes: Vec<usize> = order.iter().map(|x| x.len().min(FITTED)).collect();
    let pulls = FORMS.map(pull);
    let (mut game, mut told) = (String::new(), String::new());
    let mut skipped = 0;
    for session in first..first + sessions {
        let from = std::time::Instant::now();
        let config = SessionConfig { first: session, hands: (LEARNED + later) as u32, threads: 1, ..SessionConfig::new(cards, 1) };
        let hands: Mutex<Vec<Option<Played>>> = Mutex::new(vec![None; LEARNED + later]);
        let seen = |x: SessionSeen<'_>| hands.lock().expect("no thread has died")[x.number as usize] = Some((x.hand.state.clone(), x.ids.to_vec()));
        play_sessions(&config, &[hero.clone()], &|s| agents(kind, people, s), &seen).expect("a table");
        let hands: Vec<Played> = hands.into_inner().expect("no thread has died").into_iter().map(|x| x.expect("every hand")).collect();
        let books = truth(kind, people, session);
        // By form, but for the first, whose numbers all the others have too.
        let mut curves: Vec<Vec<Vec<Curves>>> = pulls[1..].iter().map(|pull| vec![vec![Curves::of(pull); fitted.len()]; 5]).collect();
        let mut pasts: [Past; SEATS] = Default::default();
        let us_at = |ids: &[u32]| ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        for hand in &hands[..LEARNED] {
            let (s, ids) = hand;
            let us = us_at(ids);
            for seat in (0..s.num_players()).filter(|&p| p != us) {
                let up = s.active_mask().count_ones() >= 2 && !s.is_folded(seat);
                curves.iter_mut().for_each(|c| learn(&fitted, s, us, seat, up, &Moods::default(), FLOOR, &mut c[ids[seat] as usize - 1]));
            }
            lived(&mut pasts, hand);
        }
        // By player and form.
        let sets: Vec<Vec<Set>> = (0..5).map(|who| (0..FORMS.len()).map(|k| set_of(&curves[k.max(1) - 1][who], &sizes, &pulls[k])).collect()).collect();
        for (n, hand) in hands[LEARNED..].iter().enumerate() {
            let (s, ids) = hand;
            let us = us_at(ids);
            let mine = s.hole_cards(us);
            let moods = moods(&pasts, ids);
            let mut ranges: Vec<Vec<Vec<Range>>> =
                (0..s.num_players()).map(|p| if p == us { vec![] } else { sets[ids[p] as usize - 1].iter().map(|x| vec![Range::any(); x.iter().map(Vec::len).sum()]).collect() }).collect();
            let mut really = vec![vec![1.0; HANDS]; s.num_players()];
            let mut boards = Boards::default();
            let mut at = begun(s);
            for m in s.history() {
                let (seat, street, board) = (m.seat as usize, at.street().index(), mask(at.board()));
                boards.see(at.board());
                let places = places(&boards, street);
                if street > 0 {
                    ranges.iter_mut().flatten().flatten().for_each(|r| r.after(board));
                    really.iter_mut().for_each(|w| w.iter_mut().zip(&starts.hands).filter(|x| board & mask(x.1) != 0).for_each(|(w, _)| *w = 0.0));
                }
                if seat != us {
                    let who = ids[seat] as usize - 1;
                    let o = Seen::new(&at, m.action);
                    let f = o.facts;
                    let mut any = Range::any();
                    if street > 0 {
                        any.after(board);
                    }
                    let mut asked: HashMap<usize, ByHand> = HashMap::new();
                    let answers = street > 0 && !f.free();
                    let mut words: Vec<String> = vec![];
                    for (set, ranges) in sets[who].iter().zip(&mut ranges[seat]) {
                        let mut ranges = ranges.iter_mut();
                        for kind in set {
                            let (mut out, mut sum) = (0.0, 0.0);
                            for (i, counts, fit) in kind {
                                let range = ranges.next().expect("a range a model");
                                let by = asked.entry(*i).or_insert_with(|| ByHand::of(fitted[*i], &boards, &o, &any));
                                if answers {
                                    let mut folds = range.clone();
                                    weigh(by, fit, &Seen { did: Did::Fold, ..o.clone() }, &places, &mut folds);
                                    out += counts * folds.sum();
                                    sum += counts * range.sum();
                                }
                                weigh(by, fit, &o, &places, range);
                            }
                            words.push(format!("{:.4}", out / f64::max(sum, 1e-300)));
                        }
                    }
                    let felt = o.clone().feeling(&moods[seat]);
                    if answers {
                        // What somebody would say who knows the player's ways and sees what we see.
                        let mut folds = really[seat].clone();
                        books[who].weigh_at(&boards, &Seen { did: Did::Fold, ..felt.clone() }, &at, &mut folds);
                        let right = folds.iter().sum::<f64>() / f64::max(really[seat].iter().sum(), 1e-300);
                        told += &format!("{session},{n},{street},{},{},{},{right:.4},{}\n", f.others, f.reraised as u8, (o.did == Did::Fold) as u8, words.join(","));
                    }
                    books[who].weigh_at(&boards, &felt, &at, &mut really[seat]);
                } else if street > 0 {
                    let live: Vec<usize> = (0..s.num_players()).filter(|&p| p != us && !at.is_folded(p)).collect();
                    if live.iter().any(|&p| at.stacks()[p] == 0) || at.stacks()[us] == 0 {
                        skipped += 1;
                    } else {
                        let mut moves = council::rule::moves(&at);
                        if !moves.contains(&m.action) {
                            moves.push(m.action);
                        }
                        let home = moves.iter().position(|a| *a == m.action).expect("just put there");
                        let can: Vec<bool> = starts.hands.iter().map(|h| mask(h) & (board | mask(&mine)) == 0).collect();
                        let only = |w: &[f64], by: f64| -> Vec<f64> { w.iter().zip(&can).map(|(w, c)| if *c { w * by } else { 0.0 }).collect() };
                        let says: Vec<Vec<Says>> = (0..s.num_players())
                            .map(|p| {
                                if !live.contains(&p) {
                                    return vec![];
                                }
                                let mut v: Vec<Says> = vec![];
                                for (set, ranges) in sets[ids[p] as usize - 1].iter().zip(&ranges[p]) {
                                    let mut ranges = ranges.iter();
                                    for kind in set {
                                        v.push(kind.iter().map(|(i, counts, fit)| (Some((*i, *fit)), only(&ranges.next().expect("a range a model").0, *counts))).collect());
                                    }
                                }
                                v.push(vec![(None, only(&really[p], 1.0))]);
                                v
                            })
                            .collect();
                        let any = Range(can.iter().map(|&c| c as u8 as f64).collect());
                        let ends = Ends::of(at.board(), mine);
                        let of: Vec<Option<&Model>> = ids.iter().map(|&id| (id > 0).then(|| &books[id as usize - 1])).collect();
                        let committed = at.committed();
                        let play = Game {
                            us, street, fitted: &fitted, boards: &boards, places: &places, any: &any, says: &says, truth: &of, moods: &moods, ends: &ends,
                            pot: committed.iter().map(|&x| x as f64).sum(), ours: committed[us] as f64,
                        };
                        let bb = at.big_blind() as f64;
                        let f = Facts::of(&at);
                        let beats = (places[starts.at(mine)] + 1.0) / 2.0;
                        for (k, a) in moves.iter().enumerate() {
                            let worth = if *a == Action::Fold {
                                vec![0.0; SOURCES]
                            } else {
                                let mut next = at.clone();
                                next.apply(*a).expect("a legal move");
                                play.worth(&next)
                            };
                            let what = match a { Action::Fold => 0, Action::RaiseTo(_) => 2, _ => 1 };
                            game += &format!("{session},{n},{},{street},{},{},{:.4},{},{what},{:.2},{}\n", at.history().len(), live.len(), f.free() as u8, beats, (k == home) as u8, play.pot / bb,
                                worth.iter().map(|x| format!("{:.4}", x / bb)).collect::<Vec<_>>().join(","));
                        }
                    }
                }
                at.apply(m.action).expect("a legal move");
            }
            lived(&mut pasts, hand);
        }
        eprintln!("{kind} {session}: {:.0} s", from.elapsed().as_secs_f64());
    }
    eprintln!("{skipped} decisions left out, somebody was all-in");
    let write = |end: &str, text: &str| std::fs::File::create(format!("{out}-{end}.csv")).and_then(|mut f| f.write_all(text.as_bytes())).expect("written");
    write("told", &told);
    write("game", &game);
}

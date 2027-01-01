//! The council as a fixed strategy: the same spot always gets the same answer. The answer hangs on
//! what everybody can see, our two cards, the salt and the notes, and on nothing else: not on the
//! deal, the chair or the clock.
//!
//! [`Followed`] reads the hand; [`judge`] gives our move for any number of our hands at once, each
//! exactly the one it gets alone ([`crate::deals`] says why).

use std::cell::{Cell, OnceCell};
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use nlhe::{Action, Card, Config, Deal, State};

use crate::again::Again;
use crate::cards::{mask, OnBoard, Starts, HANDS};
use crate::crowd;
use crate::deals::{dealt, Dealt, Ours, Round, Way};
use crate::dice::{mix, Dice};
use crate::models::{Boards, Drawer, Model};
use crate::people::Moods;
use crate::playout::{lost, ANEW, BY_FILE, PLANS};
use crate::reading::AsFile;
use crate::rule::{moves, pick, Suspects, HEDGE_HANDS, KEPT, LOOKS};
use crate::spot::{Seen, SEATS};
use crate::File;

/// The same hand with the button in the first chair, so that no chair's number counts.
pub fn turned(s: &State) -> State {
    let (n, button) = (s.num_players(), s.button());
    if button == 0 {
        return s.clone();
    }
    let from = |k: usize| (k + button) % n;
    let stacks: Vec<_> = (0..n).map(|k| s.starting_stacks()[from(k)]).collect();
    let hole: Vec<_> = (0..n).map(|k| s.hole_cards(from(k))).collect();
    let config = Config::new(&stacks, s.small_blind(), s.big_blind(), s.ante(), 0).expect("a hand that was played");
    let deal = Deal::new(&hole, s.deal().board).expect("the same cards");
    let mut at = State::new(&config, deal).expect("the same cards");
    s.history().iter().for_each(|m| at.apply(m.action).expect("a legal move"));
    at
}

/// One number for everything the table can see of a [`turned`] hand.
pub fn spot(s: &State) -> u64 {
    let mut sum = mix(s.num_players() as u64, s.ante() as u64);
    let mut add = |x: u64| sum = mix(sum, x);
    s.starting_stacks().iter().for_each(|&x| add(x as u64));
    add(s.small_blind() as u64);
    add(s.big_blind() as u64);
    for m in s.history() {
        add(match m.action {
            Action::Fold => 1,
            Action::Check => 2,
            Action::Call => 3,
            Action::RaiseTo(to) => 4 + to as u64,
        });
    }
    // In the order they came: the file rounds a bet it doesn't know by a number made from the cards in
    // that order, so for it two orders of a flop are two spots.
    s.board().iter().for_each(|&c| add(1000 + c as u64));
    sum
}

/// A move that was seen, and the model that is asked about it: its kind and its place in the library.
type Told = (u64, (usize, usize));

/// What a model makes of a player's moves so far.
#[derive(Clone)]
struct Range {
    seat: usize,
    /// Its kind and its place in the library.
    model: (usize, usize),
    /// Moves read.
    read: usize,
    /// Shared with the hand that this one goes on from ([`crate::again`]) until another move is read.
    weights: Arc<Vec<f64>>,
}

/// One hand as the table sees it, read as far as it has gone, and only what is asked for.
#[derive(Clone, Default)]
pub struct Followed {
    boards: Boards,
    /// By seat, each with a number for the spot and the action.
    seen: [Vec<(u64, Arc<Seen>)>; SEATS],
    /// What the models said about moves ([`Model::told`]), by that number and by the model's kind and place, for all the hands that go on from one ([`crate::again`]).
    told: Option<Arc<Mutex<HashMap<Told, Arc<Vec<f64>>>>>>,
    read: usize,
    ranges: Vec<Range>,
    /// By seat: moves read, and what they say if it plays our own file.
    as_file: [(usize, AsFile); SEATS],
    /// The same for our second file ([`crate::second`]), if anybody asks.
    as_second: [(usize, AsFile); SEATS],
    /// The same for each file of a strong stranger ([`crate::agent::Council::with_strangers`]), if anybody asks.
    as_strange: Vec<[(usize, AsFile); SEATS]>,
    /// By seat: whether the council was open against it at one of our decisions.
    pub open: [bool; SEATS],
    /// The same by door ([`crate::agent::Trial::clean`]): where only that of a council which is told that it sits alone was open, and where the other one was.
    pub found: [[bool; SEATS]; 2],
    /// Which of the two was open at the decision asked about last.
    pub doors: [bool; 2],
    /// Whether the council was open at the decision asked about last: it judged the moves, whatever it said then.
    pub judged: bool,
    /// Whether it was open at one of our decisions beside somebody who hasn't paid or isn't surely unlike us ([`crate::agent::Trial::guests`]).
    pub beside: bool,
    /// By seat: what each player had been through before the hand, if anybody knows. To be written before the first move is read.
    pub moods: [Moods; SEATS],
    /// By seat: what the tables of a crowd make of the player, if anybody asks ([`crate::crowd`]).
    crowd: [crowd::Reading; SEATS],
}

impl Followed {
    /// Reads the moves of `s` it hasn't read yet. `s` is [`turned`].
    pub fn follow(&mut self, s: &State, us: usize) {
        if self.read < s.history().len() {
            let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
            let mut at = State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards");
            for (k, m) in s.history().iter().enumerate() {
                if k >= self.read && m.seat as usize != us {
                    self.boards.see(at.board());
                    let o = Seen::new(&at, m.action).feeling(&self.moods[m.seat as usize]);
                    self.seen[m.seat as usize].push((mix(spot(&at), o.did as u64), Arc::new(o)));
                }
                at.apply(m.action).expect("a legal move");
            }
            self.read = s.history().len();
        }
        self.boards.see(s.board());
    }

    /// Each hand's weight if `seat` is this model, and the chance of all it did over the hands `free`
    /// of the board.
    fn range(&mut self, model: &Model, id: (usize, usize), seat: usize, free: &[bool]) -> (Drawer, f64) {
        let weights = self.weights(model, id, seat);
        let drawer = Drawer::new(weights.iter().zip(free).map(|(&w, &free)| if free { w } else { 0.0 }));
        let likely = drawer.total() / free.iter().filter(|x| **x).count() as f64;
        (drawer, likely)
    }

    /// The chance of each hand to do all that `seat` did if it is this model.
    pub(crate) fn weights(&mut self, model: &Model, id: (usize, usize), seat: usize) -> &[f64] {
        let known = self.ranges.iter().position(|r| (r.seat, r.model) == (seat, id));
        let at = known.unwrap_or_else(|| {
            self.ranges.push(Range { seat, model: id, read: 0, weights: Arc::new(vec![1.0; HANDS]) });
            self.ranges.len() - 1
        });
        let range = &mut self.ranges[at];
        if range.read < self.seen[seat].len() {
            for (number, o) in &self.seen[seat][range.read..] {
                let told = self.told.as_ref().and_then(|all| {
                    let known = all.lock().expect("no thread has died").get(&(*number, id)).cloned();
                    known.or_else(|| {
                        let told = Arc::new(model.told(&self.boards, o)?);
                        all.lock().expect("no thread has died").insert((*number, id), Arc::clone(&told));
                        Some(told)
                    })
                });
                match told {
                    Some(told) => Model::weigh_told(&self.boards, o, &told, &mut range.weights),
                    None => {
                        let weights: &mut Vec<f64> = Arc::make_mut(&mut range.weights);
                        model.weigh_at(&self.boards, o, &o.at, weights);
                    }
                }
            }
            range.read = self.seen[seat].len();
        }
        &range.weights
    }

    /// The player in `seat` as each of these tables of a crowd has him on this board, and how likely each hand then is.
    pub(crate) fn in_a_crowd(&mut self, tables: &'static [crowd::Table], board: &[Card], seat: usize) -> Vec<(Model, Vec<f64>)> {
        self.crowd[seat].follow(tables, &self.boards, self.seen[seat].iter().map(|x| &*x.1));
        self.crowd[seat].now(tables, board)
    }

    /// What the moves of `seat` say if it plays our file.
    fn as_file(&mut self, file: &dyn File, seat: usize) -> &AsFile {
        Self::as_ours(&mut self.as_file[seat], &self.seen[seat], file)
    }

    fn as_ours<'a>((read, as_file): &'a mut (usize, AsFile), seen: &[(u64, Arc<Seen>)], file: &dyn File) -> &'a AsFile {
        for (_, o) in &seen[*read..] {
            as_file.weigh(&o.at, o.did, file);
        }
        *read = seen.len();
        as_file
    }

    /// How much of what `seat` could hold met a gap in our file at one of its moves ([`crate::gaps`]).
    pub fn gap(&mut self, file: &dyn File, seat: usize) -> f64 {
        self.as_file(file, seat).gap()
    }

    /// Each hand's weight if `seat` plays our file.
    fn range_of_file(&mut self, file: &dyn File, seat: usize, free: &[bool]) -> Drawer {
        Self::range_by(self.as_file(file, seat), free)
    }

    /// The same for our second file, or for whatever other file is always asked about here.
    fn range_of_second(&mut self, file: &dyn File, seat: usize, free: &[bool]) -> Drawer {
        Self::range_by(Self::as_ours(&mut self.as_second[seat], &self.seen[seat], file), free)
    }

    fn range_by(as_file: &AsFile, free: &[bool]) -> Drawer {
        let weight = |i: usize| as_file.weight(i).map_or(1.0, |w| w as f64);
        Drawer::new(free.iter().enumerate().map(|(i, &free)| if free { weight(i) } else { 0.0 }))
    }

    /// The chance our file had of acting as `seat` did. Where it has gaps, the most it can be.
    fn chance_of_file(&mut self, file: &dyn File, seat: usize, free: &[bool]) -> f64 {
        Self::chance_of(self.as_file(file, seat), free)
    }

    /// The same for our second file.
    fn chance_of_second(&mut self, file: &dyn File, seat: usize, free: &[bool]) -> f64 {
        Self::chance_of(Self::as_ours(&mut self.as_second[seat], &self.seen[seat], file), free)
    }

    /// The same for the `which`-th file of a strong stranger.
    fn chance_of_stranger(&mut self, which: usize, file: &dyn File, seat: usize, free: &[bool]) -> f64 {
        if self.as_strange.len() <= which {
            self.as_strange.resize_with(which + 1, Default::default);
        }
        Self::chance_of(Self::as_ours(&mut self.as_strange[which][seat], &self.seen[seat], file), free)
    }

    fn chance_of(as_file: &AsFile, free: &[bool]) -> f64 {
        let most = |i: usize| as_file.most(i).map_or(1.0, |w| w as f64);
        let sum: f64 = free.iter().enumerate().map(|(i, &free)| if free { most(i) } else { 0.0 }).sum();
        sum / free.iter().filter(|x| **x).count() as f64
    }
}

/// Numbers of one group of models in a list of several ([`Others::softly`]).
pub(crate) const GROUP: usize = 1000;

/// A model with its number in the library and how much it counts.
pub type Candidate<'a> = (usize, &'a Model, f64);

/// The tables of a crowd as one kind more ([`Others::with_crowd`]).
pub(crate) struct Crowd {
    /// By table: how much it counts among them.
    pub(crate) counts: Vec<f64>,
    /// The part of the average that they have together.
    pub(crate) part: f64,
    /// By seat of [`Others::live`], then by table: the player, and how likely each hand is.
    pub(crate) players: Vec<Vec<(Model, Vec<f64>)>>,
}

/// What one kind of model thinks of everybody still in, by seat of [`Others::live`].
pub(crate) struct OfKind<'a> {
    pub(crate) suspects: Vec<Suspects<'a>>,
    /// How likely those models were to act as the seat did.
    chances: Vec<f64>,
}

/// Everybody still in at a spot where we are to act. A kind of model is asked when its word is needed.
pub struct Others<'a> {
    us: usize,
    live: Vec<usize>,
    free: Vec<bool>,
    /// By kind, then by seat: the models a player may be.
    asked: Vec<[Vec<Candidate<'a>>; SEATS]>,
    kinds: Vec<OnceCell<OfKind<'a>>>,
    /// Models of several groups are in one list, by the thousands of their numbers, and what a player did in this hand tells one group
    /// from another only by this power of its chance, by seat ([`crate::agent::Trial::between`]).
    between: Option<[f64; SEATS]>,
    /// By kind and seat, how well the kind foretold the player, as a logarithm; and by seat the power at which what was seen in this hand counts too
    /// ([`Others::share`]). The logarithms have their power already.
    shares: Option<(Vec<[f64; SEATS]>, [f64; SEATS])>,
    /// How everybody feels ([`Followed::moods`]).
    moods: [Moods; SEATS],
    /// The kind that counts more than the others in an average, and how much, as a logarithm ([`crate::agent::Trial::voice`]).
    louder: Option<(usize, f64)>,
    /// Seats whose players are dealt and played by a strategy file and not by any model, and which file: `None` is our own ([`crate::agent::Trial::guests`]).
    guests: Option<([bool; SEATS], Option<&'a dyn File>)>,
    /// The kind that is a crowd, always the last one, and by table how much it counts ([`Others::with_crowd`]).
    crowd: Option<(usize, &'a [f64])>,
}

impl<'a> Others<'a> {
    pub fn at(s: &State, asked: Vec<[Vec<Candidate<'a>>; SEATS]>) -> Others<'a> {
        let us = s.current_player().expect("our turn");
        let board = mask(s.board());
        Others {
            us,
            live: (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p)).collect(),
            free: Starts::get().hands.iter().map(|h| board & mask(h) == 0).collect(),
            kinds: asked.iter().map(|_| OnceCell::new()).collect(),
            asked,
            between: None,
            shares: None,
            moods: Default::default(),
            louder: None,
            guests: None,
            crowd: None,
        }
    }

    /// One kind more, the last: a crowd learned on earlier evenings. Everybody in a hand that is dealt is of one of its tables, the same for all. It has a part of its own in the average,
    /// and no say where every kind has to agree. For a trial ([`crate::agent::Trial::crowd`]).
    pub(crate) fn with_crowd(mut self, crowd: &'a Crowd) -> Others<'a> {
        let hands = |own: &Vec<f64>| Drawer::new(own.iter().zip(&self.free).map(|(&w, &free)| if free { w } else { 0.0 }));
        let of_seat = |seat: &'a Vec<(Model, Vec<f64>)>| seat.iter().zip(&crowd.counts).map(|((model, own), &count)| (model, count, hands(own))).collect();
        let of_kind = OfKind { suspects: crowd.players.iter().map(of_seat).collect(), chances: vec![1.0; self.live.len()] };
        let kind = self.kinds.len();
        self.kinds.push(OnceCell::from(of_kind));
        self.asked.push(Default::default());
        self.louder = Some((kind, (crowd.part / (1.0 - crowd.part) * kind as f64).ln()));
        self.crowd = Some((kind, &crowd.counts));
        self
    }

    /// Which kind is a crowd, if one is.
    pub(crate) fn crowd(&self) -> Option<usize> {
        self.crowd.map(|x| x.0)
    }

    /// The players of these seats hold what `file` would hold here, and play on by it, whatever kind of model is asked about the others. `None`: our own file.
    pub fn with_guests(self, seats: [bool; SEATS], file: Option<&'a dyn File>) -> Others<'a> {
        Others { guests: Some((seats, file)), ..self }
    }

    fn is_guest(&self, seat: usize) -> bool {
        self.guests.is_some_and(|x| x.0[seat])
    }

    /// What each guest holds, by place in [`Others::live`]; `None` for the others. `ours`: our own file.
    fn guests_hold(&self, followed: &mut Followed, ours: &dyn File) -> Vec<Option<Drawer>> {
        let hands = |&p: &usize| {
            let (_, file) = self.guests.filter(|x| x.0[p])?;
            Some(match file {
                None => followed.range_of_file(ours, p, &self.free),
                Some(file) => followed.range_of_second(file, p, &self.free),
            })
        };
        self.live.iter().map(hands).collect()
    }

    /// See [`Followed::moods`].
    pub fn feeling(self, moods: [Moods; SEATS]) -> Others<'a> {
        Others { moods, ..self }
    }

    /// See [`Others::louder`]: for a trial.
    pub(crate) fn louder(self, louder: Option<(usize, f64)>) -> Others<'a> {
        Others { louder, ..self }
    }

    /// See [`Others::between`]: for a trial.
    pub(crate) fn softly(self, between: [f64; SEATS]) -> Others<'a> {
        Others { between: Some(between), ..self }
    }

    /// See [`Others::shares`]: for a trial.
    pub(crate) fn with_shares(self, told: Vec<[f64; SEATS]>, powers: [f64; SEATS]) -> Others<'a> {
        Others { shares: Some((told, powers)), ..self }
    }

    /// How much a kind counts in an average, as a logarithm: 0, or how well it foretold everybody still in, before this hand and in it. It has been asked.
    fn share(&self, kind: usize) -> f64 {
        let voice = self.louder.filter(|x| x.0 == kind).map_or(0.0, |x| x.1);
        if self.crowd() == Some(kind) {
            return voice;
        }
        let (Some((told, powers)), Some(of_kind)) = (&self.shares, self.kinds[kind].get()) else { return voice };
        let told = |(&p, chance): (&usize, &f64)| told[kind][p] + if powers[p] > 0.0 { powers[p] * chance.max(1e-30).ln() } else { 0.0 };
        voice + self.live.iter().zip(&of_kind.chances).map(told).sum::<f64>()
    }

    pub(crate) fn of_kind(&self, kind: usize, followed: &mut Followed) -> &OfKind<'a> {
        self.kinds[kind].get_or_init(|| {
            let mut of_kind = OfKind { suspects: vec![], chances: vec![] };
            for &p in &self.live {
                if self.is_guest(p) {
                    // No kind has a say about who that is, and none is surer than another.
                    of_kind.suspects.push(vec![]);
                    of_kind.chances.push(1.0);
                    continue;
                }
                let asked = &self.asked[kind][p];
                let (mut sum, mut all) = (0.0, 0.0);
                let mut who: Suspects = vec![];
                // By group: how much its models count, and how much with what the player did in this hand.
                let mut groups: Vec<(usize, f64, f64)> = vec![];
                let mut of: Vec<usize> = vec![];
                for &(number, model, weight) in asked {
                    let (hands, likely) = followed.range(model, (kind, number), p, &self.free);
                    sum += weight * likely;
                    all += weight;
                    if likely > 0.0 {
                        who.push((model, weight * likely, hands));
                    }
                    if self.between.is_some() {
                        let group = number / GROUP;
                        let at = groups.iter().position(|x| x.0 == group).unwrap_or(groups.len());
                        if at == groups.len() {
                            groups.push((group, 0.0, 0.0));
                        }
                        groups[at].1 += weight;
                        groups[at].2 += weight * likely;
                        if likely > 0.0 {
                            of.push(at);
                        }
                    }
                }
                if let Some(between) = self.between {
                    who.iter_mut().zip(of).for_each(|(x, at)| x.1 *= (groups[at].2 / groups[at].1).powf(between[p] - 1.0));
                }
                if who.is_empty() {
                    // None of them could have acted so: any hand, then.
                    let any = self.free.iter().map(|&free| if free { 1.0 } else { 0.0 });
                    who.push((asked[0].1, 1.0, Drawer::new(any)));
                }
                of_kind.suspects.push(who);
                of_kind.chances.push(sum / all);
            }
            of_kind
        })
    }

    /// Fewer models for each player, `few` of each kind in `order`, with the hand as `followed` has read it. They are drawn by what counts here, before this hand and
    /// in it, and get weights by which they count alike here; from here on what a player does tells them apart as ever.
    pub(crate) fn few(&self, order: &[usize], followed: &mut Followed, few: usize, seed: u64) -> (Vec<[Vec<Candidate<'a>>; SEATS]>, Followed) {
        let equal = self.shares.as_ref().is_none_or(|(told, powers)| told.iter().flatten().chain(powers).all(|x| *x == 0.0));
        assert!(equal && self.between.is_none() && self.guests.is_none(), "asking again is for kinds with an equal say, and nobody beside them");
        let free = self.free.iter().filter(|x| **x).count() as f64;
        let (mut asked, mut ranges) = (vec![], vec![]);
        for (place, &kind) in order.iter().enumerate() {
            let mut by_seat: [Vec<Candidate<'a>>; SEATS] = Default::default();
            for &p in &self.live {
                let all = &self.asked[kind][p];
                let mut likely = |&(number, model, _): &Candidate<'a>| {
                    let weights = followed.weights(model, (kind, number), p);
                    weights.iter().zip(&self.free).filter(|x| *x.1).map(|x| x.0).sum::<f64>() / free
                };
                let likely: Vec<f64> = all.iter().map(&mut likely).collect();
                let whole: f64 = all.iter().zip(&likely).map(|(x, likely)| x.2 * likely).sum();
                let chosen: Vec<(usize, f64)> = if all.len() <= few || whole <= 0.0 {
                    all.iter().map(|x| x.2).enumerate().take(few).collect()
                } else {
                    let step = whole / few as f64;
                    let mut next = Dice::new(mix(seed, (place << 8 | p) as u64)).unit() * step;
                    let mut passed = 0.0;
                    let mut chosen = vec![];
                    for (i, x) in all.iter().enumerate() {
                        passed += x.2 * likely[i];
                        let mut times = 0;
                        while next < passed {
                            next += step;
                            times += 1;
                        }
                        if times > 0 {
                            chosen.push((i, times as f64 / likely[i]));
                        }
                    }
                    chosen
                };
                for (number, (i, weight)) in chosen.into_iter().enumerate() {
                    let (old, model, _) = all[i];
                    let range = followed.ranges.iter().find(|r| (r.seat, r.model) == (p, (kind, old))).expect("it was read");
                    ranges.push(Range { model: (place, number), ..range.clone() });
                    by_seat[p].push((number, model, weight));
                }
            }
            asked.push(by_seat);
        }
        let followed = Followed { boards: followed.boards.clone(), seen: followed.seen.clone(), read: followed.read, ranges, moods: followed.moods, told: Some(Arc::default()), ..Followed::default() };
        (asked, followed)
    }

    pub(crate) fn loudest(&self) -> Option<(usize, f64)> {
        self.louder
    }

    pub(crate) fn moods(&self) -> [Moods; SEATS] {
        self.moods
    }

    /// What everybody still in would hold if they were copies of our file, by seat of [`Others::live`].
    pub(crate) fn copies(&self, followed: &mut Followed, file: &dyn File) -> Vec<Drawer> {
        self.live.iter().map(|&p| followed.range_of_file(file, p, &self.free)).collect()
    }

    /// The seats still in besides ours.
    pub fn live(&self) -> &[usize] {
        &self.live
    }

    /// How likely each kind of model was to act as `live()[k]` did, and how likely our own file.
    pub fn chances(&self, k: usize, followed: &mut Followed, file: &dyn File) -> (Vec<f64>, f64) {
        let chances = (0..self.kinds.len()).map(|kind| self.of_kind(kind, followed).chances[k]).collect();
        (chances, followed.chance_of_file(file, self.live[k], &self.free))
    }

    /// How likely our second file was to act as `live()[k]` did ([`crate::second`]).
    pub(crate) fn chance_of_second(&self, k: usize, followed: &mut Followed, file: &dyn File) -> f64 {
        followed.chance_of_second(file, self.live[k], &self.free)
    }

    /// How likely the `which`-th file of a strong stranger was to act as `live()[k]` did.
    pub(crate) fn chance_of_stranger(&self, k: usize, followed: &mut Followed, which: usize, file: &dyn File) -> f64 {
        followed.chance_of_stranger(which, file, self.live[k], &self.free)
    }
}

/// A hand of ours, and the moves the file may make with it.
pub struct Asked {
    pub hand: [Card; 2],
    pub homes: Vec<Action>,
}

/// The time we may take. A hand still being asked about when it is up keeps the file's move.
#[derive(Default)]
pub struct Clock {
    until: Option<Instant>,
    struck: Cell<bool>,
}

impl Clock {
    pub fn starting(limit: Option<Duration>) -> Clock {
        Clock { until: limit.map(|x| Instant::now() + x), struck: Cell::new(false) }
    }

    fn over(&self) -> bool {
        let over = self.until.is_some_and(|until| Instant::now() >= until);
        self.struck.set(self.struck.get() || over);
        over
    }

    /// Whether the time was up before the answer was there.
    pub fn struck(&self) -> bool {
        self.struck.get()
    }
}

/// The deals of one stream, dealt when they are needed.
pub(crate) struct Stream<'a, F> {
    pub(crate) deals: Vec<Dealt<'a>>,
    pub(crate) seed: u64,
    pub(crate) deal: F,
    pub(crate) clock: &'a Clock,
    /// [`MOST`], times [`Weighing::deals`].
    pub(crate) most: usize,
}

/// Deals looked through before a hand of ours is given up: it shares cards with nearly every one of
/// them, and keeps the file's move.
pub(crate) const MOST: usize = 2000;

impl<'a, F: FnMut(u64) -> Dealt<'a>> Stream<'a, F> {
    fn at(&mut self, i: usize) -> Option<&mut Dealt<'a>> {
        if self.clock.over() {
            return None;
        }
        while self.deals.len() <= i && self.deals.len() < self.most {
            let seed = mix(self.seed, self.deals.len() as u64);
            self.deals.push((self.deal)(seed));
        }
        self.deals.get_mut(i)
    }
}

/// Goes through a stream from `from[h]` for each hand of ours until each has `count` deals that share
/// no card with it. `visit(deal, with)` gets a deal and the hands it counts for, each with the
/// number of deals it had before. Hands that don't get enough are given up.
pub(crate) fn each<'a, F: FnMut(u64) -> Dealt<'a>>(
    stream: &mut Stream<'a, F>,
    masks: &[u64],
    open: &mut [bool],
    from: &mut [usize],
    count: usize,
    mut visit: impl FnMut(&mut Dealt<'a>, &[(usize, usize)]),
) {
    let mut had = vec![0; masks.len()];
    let mut left: Vec<usize> = (0..masks.len()).filter(|&h| open[h]).collect();
    let mut i = left.iter().map(|&h| from[h]).min().unwrap_or(0);
    let mut with = vec![];
    while !left.is_empty() {
        let Some(deal) = stream.at(i) else {
            left.iter().for_each(|&h| open[h] = false);
            return;
        };
        i += 1;
        with.clear();
        for &h in &left {
            if from[h] < i && !deal.clashes(masks[h]) {
                with.push((h, had[h]));
                had[h] += 1;
                from[h] = i;
            }
        }
        if !with.is_empty() {
            visit(deal, &with);
            left.retain(|&h| had[h] < count);
        }
    }
}

const FIRST: usize = LOOKS[0] as usize;
const SECOND: usize = LOOKS[1] as usize;

/// How the kinds' words become a move. The frozen councils use [`Weighing::usual`]; anything else is another
/// version, or a measurement.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Weighing {
    /// Every kind must see a gain. Without it the average over the kinds decides.
    pub agree: bool,
    /// Standard errors taken off a gain before it counts.
    pub margin: f64,
    /// How much a move's worth against copies of our file counts.
    pub hedge: f64,
    /// Every kind keeps this part of an equal say in the average, however little it foretold ([`crate::agent::Trial::keep`]).
    pub keep: f64,
    /// This many times the usual number of deals, in both looks. 1.5 is allowed, for a fair comparison of two kinds with three.
    pub deals: f64,
    pub allowed: Allowed,
    /// We may also play on by our own file, a fifth plan beside the four of [`PLANS`] ([`crate::agent::Trial::by_file`]).
    pub by_file: bool,
    /// After the flop, a raise with a good hand (not a weak one by [`Allowed::weak`]) where the file calls: the average over the kinds decides, as without
    /// [`Weighing::agree`], still [`Weighing::margin`] off. Every other move as [`Weighing::agree`] has it.
    pub raises: bool,
    /// The four plans count a draw as people mean it ([`crate::agent::Trial::real_draws`]).
    pub real_draws: bool,
    /// We may also play on by asking the council again at each later decision, one plan more ([`crate::again`]).
    pub ahead: Option<Ahead>,
}

/// How the council is asked again when a move is played out ([`crate::again`]).
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Ahead {
    /// By so many deals of each kind, both looks together.
    pub deals: f64,
    /// So many of the models that a player may be are left, of each kind.
    pub few: usize,
}

impl Weighing {
    /// How many plans are tried.
    pub(crate) fn plans(&self) -> usize {
        PLANS.len() + self.by_file as usize + self.ahead.is_some() as usize
    }

    pub fn usual(hedge: f64) -> Weighing {
        Weighing { agree: true, margin: 1.0, hedge, keep: 0.0, deals: 1.0, allowed: Allowed::default(), by_file: false, raises: false, real_draws: false, ahead: None }
    }
}

/// What the council may do where the file does something else. The frozen councils may do all of it.
/// Why some of it may be left out: `docs/research/runs/council/room_safety/README.md`, and `worth_price/ALONE.md` beside it.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Allowed {
    /// Bets and raises with a weak hand where the file checks, calls or folds.
    pub bluffs: May,
    /// Without it the council never folds where the file stays in.
    pub folds: bool,
    /// Calls where the file folds. A raise there is [`Allowed::bluffs`]' matter.
    pub calls: May,
    /// Bets and raises of another size than the file's.
    pub sizes: May,
    /// A hand is weak, for [`Allowed::bluffs`], if it beats less than this share of all hands: on the board as it is, before the flop as
    /// [`Starts::place`] has it.
    pub weak: f64,
}

/// Whether the council may make a kind of move that the file doesn't make.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum May {
    Yes,
    /// Only if every kind sees the gain, in both looks, and weighed by the kind that sees the least, as with [`Weighing::agree`]. It matters where the average
    /// decides: there every other move is weighed by the average.
    Agreed,
    No,
}

impl Default for Allowed {
    fn default() -> Allowed {
        Allowed { bluffs: May::Yes, folds: true, calls: May::Yes, sizes: May::Yes, weak: 0.6 }
    }
}

impl Allowed {
    /// The hands on the board, where [`Allowed::bluff`] needs them; `anyway`: something else needs it too.
    fn place(&self, board: &[Card], anyway: bool) -> Option<Arc<OnBoard>> {
        ((anyway || self.bluffs != May::Yes) && !board.is_empty()).then(|| OnBoard::shared(board))
    }

    /// Whether move `a` bets or raises with a weak `hand` where the file makes `home`, neither of the two.
    fn bluff(&self, hand: [Card; 2], place: Option<&OnBoard>, home: Action, a: Action) -> bool {
        let at = Starts::get().at(hand);
        let beats = || place.map_or(1.0 - Starts::get().place[at], |x| x.place[at] as f64);
        matches!(a, Action::RaiseTo(_)) && !matches!(home, Action::RaiseTo(_)) && beats() < self.weak
    }

    /// Whether the council may make move `a` with `hand`, where the file makes `home`. [`May::No`]: it isn't even tried.
    fn may(&self, hand: [Card; 2], place: Option<&OnBoard>, home: Action, a: Action) -> May {
        match (home, a) {
            (Action::RaiseTo(_), Action::RaiseTo(_)) => self.sizes,
            (_, Action::RaiseTo(_)) if self.bluff(hand, place, home, a) => self.bluffs,
            (_, Action::Fold) if !self.folds => May::No,
            (Action::Fold, Action::Call | Action::Check) => self.calls,
            _ => May::Yes,
        }
    }
}

/// Our chips at the end of each deal of one stream, by hand of ours, move and plan.
pub(crate) struct Results {
    moves: usize,
    /// How many plans ([`Weighing::plans`]).
    plans: usize,
    /// Deals in the first look and in the second.
    looks: [usize; 2],
    /// The first look at every move with every plan, then the second looks.
    pub(crate) chips: Vec<i32>,
    /// By [`Results::slot`]: where a move's second look begins, and the plans kept for it.
    second: Vec<Option<(usize, [u8; KEPT])>>,
}

/// The results of one move with one plan: both looks, the second maybe empty.
pub(crate) type Line<'a> = [&'a [i32]; 2];

fn sum(line: Line<'_>) -> i64 {
    line.iter().flat_map(|x| x.iter()).map(|&x| x as i64).sum()
}

/// The mean of `a` over `b`, deal by deal, and its standard error.
fn gain(a: Line<'_>, b: Line<'_>) -> (f64, f64) {
    let (mut n, mut one, mut two) = (0, 0i64, 0i64);
    for (x, y) in a.iter().zip(&b).flat_map(|(a, b)| a.iter().zip(b.iter())) {
        let d = (x - y) as i64;
        n += 1;
        one += d;
        two += d * d;
    }
    let (n, one) = (n as f64, one as f64);
    let mean = one / n;
    (mean, ((two as f64 - one * mean).max(0.0) / (n - 1.0) / n).sqrt())
}

impl Results {
    /// Everything is a fold until it is played.
    pub(crate) fn new(hands: usize, moves: usize, plans: usize, folded: i32, looks: [usize; 2]) -> Results {
        let slots = hands * moves;
        Results { moves, plans, looks, chips: vec![folded; slots * plans * looks[0]], second: vec![None; slots] }
    }

    fn slot(&self, hand: usize, a: usize) -> usize {
        hand * self.moves + a
    }

    /// Where the look at hand begins in `chips`, for each plan that is played out.
    pub(crate) fn places(&self, slot: usize) -> impl Iterator<Item = (u8, usize)> {
        let (second, looks, plans) = (self.second[slot], self.looks, self.plans);
        (0..if second.is_some() { KEPT } else { plans }).map(move |k| match second {
            Some((from, kept)) => (kept[k], from + k * looks[1]),
            None => (k as u8, (slot * plans + k) * looks[0]),
        })
    }

    fn first(&self, slot: usize, plan: usize) -> &[i32] {
        &self.chips[(slot * self.plans + plan) * self.looks[0]..][..self.looks[0]]
    }

    /// The plans, from the one that did best in the first look. Those that aren't played come last.
    fn order(&self, slot: usize) -> [u8; PLANS.len() + 2] {
        let sums: [i64; PLANS.len() + 2] = std::array::from_fn(|plan| if plan < self.plans { sum([self.first(slot, plan), &[]]) } else { i64::MIN });
        let mut order = std::array::from_fn(|plan| plan as u8);
        order.sort_by_key(|&plan| std::cmp::Reverse(sums[plan as usize]));
        order
    }

    /// Makes room for a second look at a move.
    pub(crate) fn look_again(&mut self, slot: usize, folded: i32) {
        let [best, next, ..] = self.order(slot);
        self.second[slot] = Some((self.chips.len(), [best, next]));
        self.chips.resize(self.chips.len() + KEPT * self.looks[1], folded);
    }

    /// What a move brought with the plan that did best.
    pub(crate) fn best(&self, slot: usize) -> Line<'_> {
        let Some((from, plans)) = self.second[slot] else {
            return [self.first(slot, self.order(slot)[0] as usize), &[]];
        };
        let more = self.looks[1];
        let line = |k: usize| [self.first(slot, plans[k] as usize), &self.chips[from + k * more..][..more]];
        if sum(line(1)) > sum(line(0)) {
            line(1)
        } else {
            line(0)
        }
    }

    /// What a move gains over another with one hand of ours, and the standard error.
    pub(crate) fn gain(&self, hand: usize, a: usize, home: usize) -> (f64, f64) {
        gain(self.best(self.slot(hand, a)), self.best(self.slot(hand, home)))
    }
}

/// The moves still in the race against one of the file's, with one hand of ours.
struct Race {
    home: usize,
    /// The other moves, each with the least that every kind asked so far grants it.
    others: Vec<(usize, f64)>,
}

/// The moves to play out for a hand: every one still in a race, and the file's they run against.
fn needed(races: &[Race]) -> Vec<usize> {
    let running = races.iter().filter(|r| !r.others.is_empty());
    let mut all: Vec<usize> = running.flat_map(|r| r.others.iter().map(|x| x.0).chain([r.home])).collect();
    all.sort_unstable();
    all.dedup();
    all
}

/// Our move for each of `asked`, one for each move the file may make with it. `seed` is the spot's.
/// The kinds of model have their say in `order`: once one of them sees no gain in a move, the
/// others needn't be asked about it.
#[allow(clippy::too_many_arguments)]
pub fn judge<'a>(
    s: &State,
    others: &'a Others<'a>,
    order: &[usize],
    asked: &[Asked],
    followed: &mut Followed,
    file: &dyn File,
    hedge: f64,
    seed: u64,
    clock: &'a Clock,
) -> Vec<Vec<Action>> {
    judge_by(s, others, order, asked, followed, file, &Weighing::usual(hedge), seed, clock)
}

/// The one of several that count so much at `x` from 0 to 1 of the whole.
fn one_of(counts: &[f64], x: f64) -> usize {
    let mut left = x * counts.iter().sum::<f64>();
    counts.iter().position(|count| { left -= count; left < 0.0 }).unwrap_or(counts.len() - 1)
}

/// The same shares, of which each now has at least `keep` of an equal one: they add up to 1.
fn kept(shares: Vec<f64>, keep: f64) -> Vec<f64> {
    let (whole, least) = (shares.iter().sum::<f64>(), keep / shares.len() as f64);
    shares.iter().map(|x| least + (1.0 - keep) * x / whole).collect()
}

/// [`judge`] by any [`Weighing`].
#[allow(clippy::too_many_arguments)]
pub fn judge_by<'a>(
    s: &State,
    others: &'a Others<'a>,
    order: &[usize],
    asked: &[Asked],
    followed: &mut Followed,
    file: &dyn File,
    weighing: &Weighing,
    seed: u64,
    clock: &'a Clock,
) -> Vec<Vec<Action>> {
    let &Weighing { agree, margin, hedge, keep, deals, allowed, by_file, raises, real_draws, ahead } = weighing;
    let raises = raises && agree && !s.board().is_empty();
    let times = |n: usize| (n as f64 * deals).round() as usize;
    let looks = [times(FIRST), times(SECOND)];
    let mut all = moves(s);
    let tried = all.len();
    let mut races: Vec<Vec<Race>> = vec![];
    let place = allowed.place(s.board(), raises);
    for x in asked {
        let mut race = |home: &Action| {
            let known = all.iter().position(|a| a == home);
            let home = known.unwrap_or_else(|| {
                all.push(*home);
                all.len() - 1
            });
            let others = (0..tried).filter(|&a| a != home && allowed.may(x.hand, place.as_deref(), all[home], all[a]) != May::No);
            Race { home, others: others.map(|a| (a, f64::MAX)).collect() }
        };
        races.push(x.homes.iter().map(&mut race).collect());
    }
    let all = all;
    let (us, count) = (others.us, asked.len());
    let hands: Vec<[Card; 2]> = asked.iter().map(|x| x.hand).collect();
    // The moves about which the average decides although every kind has its say about the others.
    let averaged = |hand: usize, home: usize, a: usize| {
        raises && all[home] == Action::Call && matches!(all[a], Action::RaiseTo(_)) && !allowed.bluff(hands[hand], place.as_deref(), all[home], all[a])
    };
    let masks: Vec<u64> = hands.iter().map(|h| mask(h)).collect();
    let mut ours = Ours::new(&hands, real_draws);
    let mut probs = lbr::ActionProbs::new();
    let mut ways: Vec<Way> = vec![];
    let folded = lost(s, us) as i32;
    let guests: Vec<Option<Drawer>> = others.guests_hold(followed, file);
    let their_file = others.guests.map(|x| x.1.unwrap_or(file));
    // A crowd isn't asked again: our later moves are planned with the other kinds, as without it.
    let without: Vec<usize> = order.iter().copied().filter(|&kind| Some(kind) != others.crowd()).collect();
    let again = ahead.map(|x| Again::new(others, &without, followed, file, &hands, weighing, x, seed));
    // Without our file the plan after the four simple ones is the one that asks again.
    let named = |plan: u8| if plan == BY_FILE && !by_file { ANEW } else { plan };
    let mut kinds: Vec<_> = vec![];
    for (second, look) in looks.into_iter().enumerate() {
        let first = second == 0;
        // Without agreement: by hand of ours, whether every kind had deals enough for it.
        let mut counted = vec![true; count];
        for (turn, &kind) in order.iter().enumerate() {
            let played: Vec<Vec<usize>> = races.iter().map(|r| needed(r)).collect();
            if played.iter().all(|x| x.is_empty()) {
                break;
            }
            if first {
                let (suspects, guests) = (&others.of_kind(kind, followed).suspects, &guests);
                let crowd = others.crowd.filter(|x| x.0 == kind).map(|x| x.1);
                let deal = move |seed| {
                    let table = crowd.map(|counts| one_of(counts, Dice::new(mix(seed, 0xC20D)).unit()));
                    dealt(s, &others.live, seed, |k, dice| {
                        if let Some(hands) = &guests[k] {
                            return (None, hands);
                        }
                        if let Some(table) = table {
                            let (model, _, hands) = &suspects[k][table];
                            return (Some(*model), hands);
                        }
                        let (model, hands) = pick(&suspects[k], dice);
                        (Some(model), hands)
                    })
                    .feeling(others.moods)
                };
                let stream = Stream { deals: vec![], seed: mix(seed, 1 + kind as u64), deal, clock, most: times(MOST) };
                kinds.push((stream, vec![0; count], Results::new(count, all.len(), weighing.plans(), folded, looks)));
            }
            let (stream, from, results) = &mut kinds[turn];
            if !first {
                for (hand, moves) in played.iter().enumerate() {
                    moves.iter().for_each(|&a| results.look_again(results.slot(hand, a), folded));
                }
            }
            let mut open: Vec<bool> = played.iter().map(|x| !x.is_empty()).collect();
            each(stream, &masks, &mut open, from, look, |deal, with| {
                ways.clear();
                for &(hand, had) in with {
                    for &a in played[hand].iter().filter(|&&a| all[a] != Action::Fold) {
                        for (plan, place) in results.places(results.slot(hand, a)) {
                            ways.push(Way { hand: hand as u32, plan: named(plan), to: (place + had) as u32, next: all[a] });
                        }
                    }
                }
                let results = &mut results.chips;
                Round { us, deal, ours: &mut ours, file: None, own: by_file.then_some(file), anew: again.as_ref(), guests: their_file, results, probs: &mut probs }.play(&mut ways);
            });
            if !agree || raises {
                counted.iter_mut().zip(&open).for_each(|(all, open)| *all &= open);
            }
            if !agree {
                continue;
            }
            for (hand, races) in races.iter_mut().enumerate() {
                for r in races {
                    r.others.retain_mut(|(a, least)| {
                        if averaged(hand, r.home, *a) {
                            return open[hand];
                        }
                        let (mean, se) = if open[hand] { results.gain(hand, *a, r.home) } else { (f64::MIN, 0.0) };
                        if first {
                            return mean + 1.5 * se > 0.0;
                        }
                        *least = least.min(mean - margin * se);
                        *least > 0.0
                    });
                }
            }
        }
        if agree && !races.iter().enumerate().any(|(hand, races)| races.iter().any(|r| r.others.iter().any(|x| averaged(hand, r.home, x.0)))) {
            continue;
        }
        // The average over the kinds. A hand that isn't in any race has nothing to be told.
        let shares: Vec<f64> = order.iter().take(kinds.len()).map(|&kind| others.share(kind)).collect();
        let most = shares.iter().copied().fold(f64::MIN, f64::max);
        let shares: Vec<f64> = shares.iter().map(|x| (x - most).exp()).collect();
        let shares = if keep > 0.0 { kept(shares, keep) } else { shares };
        let whole = shares.iter().sum::<f64>();
        for (hand, races) in races.iter_mut().enumerate() {
            for r in races {
                r.others.retain_mut(|(a, least)| {
                    if agree && !averaged(hand, r.home, *a) {
                        return true;
                    }
                    let gains = kinds.iter().zip(&shares).map(|((_, _, results), &share)| (share, results.gain(hand, *a, r.home)));
                    let every = allowed.may(hands[hand], place.as_deref(), all[r.home], all[*a]) == May::Agreed;
                    if every {
                        let worst = gains.zip(order).filter(|x| Some(*x.1) != others.crowd()).map(|((_, (mean, se)), _)| mean + if first { 1.5 } else { -margin } * se).fold(f64::MAX, f64::min);
                        if !first {
                            *least = worst;
                        }
                        return counted[hand] && worst > 0.0;
                    }
                    // What every kind lets through stays in, so that no raise of today's council is lost.
                    let wanted = agree && first && gains.clone().all(|(_, (mean, se))| mean + 1.5 * se > 0.0);
                    let (sum, squares) = gains.fold((0.0, 0.0), |(sum, squares), (share, (mean, se))| (sum + share * mean, squares + (share * se).powi(2)));
                    let (mean, se) = (sum / whole, squares.sqrt() / whole);
                    if first {
                        return counted[hand] && (wanted || mean + 1.5 * se > 0.0);
                    }
                    *least = mean - margin * se;
                    counted[hand] && *least > 0.0
                });
            }
        }
    }
    let played: Vec<Vec<usize>> = races.iter().map(|r| needed(r)).collect();
    let mut open: Vec<bool> = played.iter().map(|x| !x.is_empty()).collect();
    // What each move brings against copies of our file, all deals together.
    let mut safe = vec![0i64; count * all.len()];
    if hedge > 0.0 && open.contains(&true) {
        let copies = others.copies(followed, file);
        let deal = |seed| dealt(s, &others.live, seed, |k, _: &mut Dice| (None, &copies[k]));
        let mut stream = Stream { deals: vec![], seed: mix(seed, 0x57A0), deal, clock, most: MOST };
        let mut chips = vec![];
        each(&mut stream, &masks, &mut open, &mut vec![0; count], HEDGE_HANDS as usize, |deal, with| {
            ways.clear();
            chips.clear();
            let moves = || with.iter().flat_map(|&(hand, _)| played[hand].iter().map(move |&a| (hand, a)));
            for (hand, a) in moves() {
                if all[a] != Action::Fold {
                    ways.push(Way { hand: hand as u32, plan: 0, to: chips.len() as u32, next: all[a] });
                }
                chips.push(folded);
            }
            let results = &mut chips;
            Round { us, deal, ours: &mut ours, file: Some(file), own: None, anew: None, guests: None, results, probs: &mut probs }.play(&mut ways);
            moves().zip(&chips).for_each(|((hand, a), &x)| safe[hand * all.len() + a] += x as i64);
        });
    }
    let chosen = |hand: usize| {
        let value = |a: usize| safe[hand * all.len() + a] as f64 / HEDGE_HANDS as f64;
        let of_race = |r: &Race| {
            let mut best = (0.0, r.home);
            for &(a, least) in r.others.iter().filter(|_| open[hand]) {
                let worth = (1.0 - hedge) * least + hedge * (value(a) - value(r.home));
                if worth > best.0 {
                    best = (worth, a);
                }
            }
            all[best.1]
        };
        races[hand].iter().map(of_race).collect()
    };
    (0..count).map(chosen).collect()
}

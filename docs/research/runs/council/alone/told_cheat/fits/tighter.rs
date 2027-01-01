//! What a tighter line of the told door costs us at tables of weak players: `README.md`, "A tighter line for the told door".
//!
//! One council sits with the line of today and moves. Behind it sits our untold bot's (its door is the second one, which has no line). At every decision at which the
//! first is open it is written how tight a line everybody still in would pass; where its move isn't our file's, the two are played out on the same deals, as in
//! `more_price.rs` of `../../../../rest/more_planning/`, from which this comes, and our file plays on for us: a hand that a line shuts is our file's to the end.
//! That is right for a hand in which the line leaves the file alone at the table. Where the council stays in without its plan (`trust=`), or the untold door opens later in
//! the hand, the council has to play on, or the planned move is told that nothing comes later: `tighter on` prices those decisions anew from the rows.
//! Any further councils only check the reading: they carry the tighter lines and have to be open, and to move, exactly as it says.
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Council, Named};
use council::cards::{mask, Starts};
use council::dice::{mix, Dice};
use council::seated::AsSeated;
use council::spot::Did;
use exam::open_book::Open;
use gut::{player::Head, Gut};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, EvalRanker, State, Street};

/// So many heads for each hand that a `gut` could hold.
const HEADS: usize = 8;

thread_local! {
    /// Those of the evening who have moods (`gut` and the folk), as they were when the hand began, by their number less one.
    static MOODS: std::cell::RefCell<Vec<Option<Them>>> = const { std::cell::RefCell::new(vec![]) };
}

/// Somebody with moods, who leaves a copy at the start of every hand.
#[derive(Clone)]
struct Moody<P>(P, usize, fn(P) -> Them);

impl<P: Player + Clone + 'static> Player for Moody<P> {
    fn begin_session(&mut self, session: u64) {
        self.0.begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.0.begin_hand(view);
        MOODS.with_borrow_mut(|all| {
            all.resize(5, None);
            all[self.1] = Some(self.2(self.0.clone()));
        });
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.0.end_hand(view)
    }
}

/// A plain file.
#[derive(Clone)]
struct Plain(Arc<Council>);

impl Player for Plain {
    fn act(&mut self, view: &View<'_>) -> Action {
        self.0.home(view, &blueprint::seat::visible_state(view), &mut ActionProbs::new())
    }
}

/// One of the players at the table.
#[derive(Clone)]
enum Them {
    Book(Open),
    Folk(folk::Person),
    Gut(Gut),
    File(Arc<Council>),
}

impl Them {
    /// KIND: five of them. KIND+: one of them, on each of the five places in turn, among four copies of one of the `strangers`, who take turns too.
    fn table(kind: &str, players: u64, session: u64, strangers: &[Arc<Council>]) -> Vec<Them> {
        if let Some(kind) = kind.strip_suffix('+') {
            let n = strangers.len() as u64;
            let mut all = vec![Them::File(Arc::clone(&strangers[(session % n) as usize])); 5];
            all[(session / n % 5) as usize] = Them::table(kind, players, session, &[]).swap_remove(0);
            return all;
        }
        match kind {
            "gut" => (0..5).map(|seat| Them::Gut(Gut::new(gut::tables::traits(players, session, seat)))).collect(),
            "folk" => folk::persons(players, session, 5).expect("an open seed").into_iter().map(Them::Folk).collect(),
            kind => Open::table(exam::Kind::named(kind).expect("a kind"), players, session).expect("a tuning seed").into_iter().map(Them::Book).collect(),
        }
    }

    fn agent(self, place: usize) -> Agent {
        match self {
            Them::Gut(x) => Agent::of("gut", Moody(x, place, Them::Gut)),
            Them::File(x) => Agent::of("stranger", Plain(x)),
            Them::Book(x) => x.agent("weak"),
            Them::Folk(x) => Agent::of("folk", Moody(x, place, Them::Folk)),
        }
    }

    fn act(&self, view: &View<'_>) -> Action {
        match self {
            Them::Book(x) => x.act(view),
            Them::Folk(x) => x.clone().act(view),
            Them::Gut(_) | Them::File(_) => unreachable!("they play on in `price`"),
        }
    }

    /// Multiplies each hand's weight by the chance that the player of `seat`, whose turn it is at `s`, does `did` with it.
    fn weigh(&self, s: &State, seat: usize, action: Action, weights: &mut [f64]) {
        let did = Did::of(action);
        match self {
            Them::Gut(_) => unreachable!("he has heads"),
            Them::File(x) => {
                let (public, mut probs) = (PublicState::new(s), ActionProbs::new());
                for (w, hand) in weights.iter_mut().zip(&Starts::get().hands).filter(|(w, _)| **w > 0.0) {
                    probs.clear();
                    x.file_of(false).chances(&public, *hand, &mut probs);
                    let sum: f64 = probs.as_slice().iter().map(|x| x.1.max(0.0)).sum();
                    *w *= probs.as_slice().iter().filter(|x| x.0 == action).map(|x| x.1.max(0.0)).sum::<f64>() / sum;
                }
            }
            Them::Book(x) => x.weigh(&View::new(s, seat, 0), did as usize, weights),
            Them::Folk(x) => {
                let others = (0..s.num_players()).filter(|&p| p != seat).fold(mask(s.board()), |m, p| m | mask(&s.hole_cards(p)));
                for (w, hand) in weights.iter_mut().zip(&Starts::get().hands).filter(|(w, _)| **w > 0.0) {
                    if mask(hand) & mask(s.board()) != 0 {
                        *w = 0.0;
                        continue;
                    }
                    // Whoever else is shown to hold one of these cards gets others: only the deal has to be a possible one.
                    let mut deal = *s.deal();
                    deal.hole[seat] = *hand;
                    if mask(hand) & others != 0 {
                        let mut used = mask(s.board()) | mask(hand);
                        let mut next = || {
                            let c = (0..52).find(|c| used >> c & 1 == 0).expect("a card") as Card;
                            used |= 1 << c;
                            c
                        };
                        (0..s.num_players()).filter(|&p| p != seat).for_each(|p| deal.hole[p] = [next(), next()]);
                        let n = s.board().len();
                        deal.board[n..].iter_mut().for_each(|c| *c = next());
                    } else {
                        let mut used = others | mask(hand);
                        let n = s.board().len();
                        for c in &mut deal.board[n..] {
                            *c = (0..52).find(|c| used >> c & 1 == 0).expect("a card") as Card;
                            used |= 1 << *c;
                        }
                    }
                    let at = s.with_deal(deal).expect("different cards");
                    let [out, call, raise] = x.chances(&View::new(&at, seat, 0));
                    *w *= match did {
                        Did::Fold | Did::Check => out,
                        Did::Call => call,
                        Did::Raise => raise,
                    };
                }
            }
        }
    }
}

/// What a seat can hold: the summed weights by hand, or, of a `gut`, by hand and head.
struct Held {
    sums: Vec<f64>,
    heads: Vec<Head>,
}

impl Held {
    /// How many entries a hand has.
    fn each(&self) -> usize {
        if self.heads.is_empty() { 1 } else { HEADS }
    }
}

/// Weighs the heads of a `gut` by the chance that he does `did` at `s`, and lets them look. Before the flop there is nothing to imagine: one head stands for all.
fn weigh_heads(x: &mut Gut, s: &State, seat: usize, did: Did, seed: u64, weights: &mut [f64], heads: &mut [Head]) {
    let which = match did {
        Did::Fold => 0,
        Did::Check | Did::Call => 1,
        Did::Raise => 2,
    };
    for (h, hand) in Starts::get().hands.iter().enumerate() {
        let all = h * HEADS..(h + 1) * HEADS;
        if s.street() == Street::Preflop {
            if weights[all.start] > 0.0 {
                x.think(heads[all.start]);
                let chance = x.chances(&View::new(s, seat, seed).imagine(seat, *hand))[which];
                weights[all.clone()].iter_mut().for_each(|w| *w *= chance);
                heads[all].fill(x.head());
            }
            continue;
        }
        for i in all {
            if weights[i] <= 0.0 {
                continue;
            }
            x.think(heads[i]);
            weights[i] *= x.chances(&View::new(s, seat, mix(seed, i as u64)).imagine(seat, *hand))[which];
            heads[i] = x.head();
        }
    }
}

/// What everybody but us can hold at `s`, by their own ways.
fn held(s: &State, us: usize, them: &[Option<&Them>], seed: u64) -> (Vec<Held>, u32) {
    let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that is played");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let dead = mask(&s.hole_cards(us)) | mask(s.board());
    let any: Vec<f64> = Starts::get().hands.iter().map(|h| (mask(h) & dead == 0) as u8 as f64).collect();
    let many: Vec<f64> = any.iter().flat_map(|&w| [w; HEADS]).collect();
    let mut all: Vec<Held> = them
        .iter()
        .map(|x| match x {
            Some(Them::Gut(_)) => Held { sums: many.clone(), heads: vec![Head::default(); many.len()] },
            _ => Held { sums: any.clone(), heads: vec![] },
        })
        .collect();
    for (k, m) in s.history().iter().enumerate() {
        let seat = m.seat as usize;
        match them[seat] {
            Some(Them::Gut(x)) => {
                let Held { sums, heads } = &mut all[seat];
                weigh_heads(&mut x.clone(), &at, seat, Did::of(m.action), mix(seed, 1000 + k as u64), sums, heads)
            }
            Some(them) => them.weigh(&at, seat, m.action, &mut all[seat].sums),
            None => {}
        }
        at.apply(m.action).expect("a legal move");
    }
    let mut odd = 0;
    for x in &mut all {
        if x.sums.iter().sum::<f64>() <= 0.0 {
            odd += 1;
            x.sums.clone_from(if x.heads.is_empty() { &any } else { &many });
        }
        let mut sum = 0.0;
        x.sums.iter_mut().for_each(|x| {
            sum += *x;
            *x = sum;
        });
    }
    (all, odd)
}

/// What each of `moves` brings us in chips, in the mean of `n` deals, and one standard error of what it brings more than the first. Our file plays on for us, or the council `on`.
fn price(s: &State, us: usize, moves: &[Action], n: u64, seed: u64, them: &[Option<&Them>], file: &Council, on: Option<&AsSeated>) -> (Vec<f64>, Vec<f64>, u32) {
    let (held, odd) = held(s, us, them, seed);
    let hands = &Starts::get().hands;
    let (mut sums, mut squares) = (vec![0.0; moves.len()], vec![0.0; moves.len()]);
    let mut probs = ActionProbs::new();
    let mut guts: Vec<Option<Gut>> = them.iter().map(|x| if let Some(Them::Gut(x)) = x { Some(x.clone()) } else { None }).collect();
    let mut drawn = vec![0; s.num_players()];
    for k in 0..n {
        let seed = mix(seed, k);
        let mut dice = Dice::new(seed);
        let mut deal = *s.deal();
        let used = loop {
            let mut used = mask(&s.hole_cards(us)) | mask(s.board());
            let fits = (0..s.num_players()).filter(|&p| p != us).all(|p| {
                let all = &held[p].sums;
                let x = dice.unit() * all[all.len() - 1];
                drawn[p] = all.partition_point(|&w| w <= x).min(all.len() - 1);
                let hand = hands[drawn[p] / held[p].each()];
                let free = used & mask(&hand) == 0;
                used |= mask(&hand);
                deal.hole[p] = hand;
                free
            });
            if fits {
                break used;
            }
        };
        let mut used = used;
        deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let dealt = s.with_deal(deal).expect("different cards");
        let mut first = 0.0;
        for (which, action) in moves.iter().enumerate() {
            let mut at = dealt.clone();
            at.apply(*action).expect("a legal move");
            guts.iter_mut().enumerate().for_each(|(p, x)| {
                if let Some(x) = x {
                    x.think(held[p].heads[drawn[p]]);
                }
            });
            while let Some(p) = at.current_player() {
                let view = View::new(&at, p, mix(seed, 7 + p as u64));
                let action = match (them[p], &mut guts[p]) {
                    (_, Some(x)) => x.act(&view),
                    (Some(Them::File(x)), _) => x.home(&view, &at, &mut probs),
                    (Some(x), _) => x.act(&view),
                    _ => match on {
                        None => file.home(&view, &at, &mut probs),
                        Some(x) => {
                            probs.clear();
                            x.action_probs(&PublicState::new(&at), s.hole_cards(us), &mut probs);
                            probs.sample(Dice::new(mix(seed, 99 + at.history().len() as u64)).unit()).expect("it has a move")
                        }
                    },
                };
                at.apply(action).expect("a legal move");
            }
            let chips = at.payouts(&EvalRanker).expect("the hand is over")[us] as f64;
            if which == 0 {
                first = chips;
            }
            sums[which] += chips;
            squares[which] += (chips - first) * (chips - first);
        }
    }
    let n = n as f64;
    let errors = sums.iter().zip(&squares).map(|(x, s)| ((s / n - ((x - sums[0]) / n).powi(2)).max(0.0) / n).sqrt()).collect();
    (sums.iter().map(|x| x / n).collect(), errors, odd)
}

/// The five others as they are in this hand, by their number less one: whoever has moods in that of the evening.
fn moody(them: &[Them]) -> Vec<Them> {
    MOODS.with_borrow(|all| them.iter().enumerate().map(|(i, x)| if matches!(x, Them::Gut(_) | Them::Folk(_)) { all[i].clone().expect("he was dealt in") } else { x.clone() }).collect())
}

struct Beside {
    /// The one that moves, our untold one, and the ones that check, with their rates.
    all: Vec<Adviser>,
    check: Vec<f64>,
    /// The council without its plan: what it moves where our untold door lets us in to somebody who is over the plan's own line (`trust=`).
    bare: Option<Adviser>,
    kind: String,
    players: u64,
    deals: u64,
    them: Vec<Them>,
    strangers: Arc<Vec<Arc<Council>>>,
    session: u64,
    hand: u64,
    out: Arc<Mutex<std::fs::File>>,
    starts: Arc<Mutex<std::fs::File>>,
}

/// The rate a hand of the tightest line 10 + RATE x hands that a player passes, by the notes when the hand began: `hands` were played before it, all of them with us.
fn needs(x: &Adviser, v: &View<'_>, seat: usize, hands: u64) -> f64 {
    x.notes().get(&v.player_id(seat).expect("a session")).map_or(0.0, |n| (n.least_surprise().expect("it counts") - 10.0).max(0.0) / hands.max(1) as f64)
}

fn word(a: &Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "k".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(x) => format!("r{x}"),
    }
}

impl Player for Beside {
    fn begin_session(&mut self, s: u64) {
        self.all.iter_mut().chain(&mut self.bare).for_each(|x| x.begin_session(s));
        (self.session, self.hand) = (s, 0);
        self.them = Them::table(&self.kind, self.players, s, &self.strangers);
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().chain(&mut self.bare).for_each(|x| x.begin_hand(v));
        // Everybody at the table: how tight a line they pass, and whether today's door stands open to them.
        let (n, us) = (v.num_players(), v.seat());
        let x = &self.all[0];
        let notes = x.frozen(v).notes;
        let known: council::agent::Known = std::array::from_fn(|p| notes.get(p).and_then(|n| n.as_ref()));
        let row: Vec<String> = (0..n)
            .filter(|&p| p != us)
            .map(|p| {
                let [over, left, price, _] = x.council().stands(n, us, &known, p);
                format!("{},{:.4},{}", v.player_id(p).expect("a session"), needs(x, v, p, self.hand), (over >= 0.0 && left >= price) as u8)
            })
            .collect();
        writeln!(self.starts.lock().unwrap(), "{},{},{}", self.session, self.hand, row.join(",")).unwrap();
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        let from = std::time::Instant::now();
        let first = self.all[0].act(v);
        let took = from.elapsed().as_secs_f64() * 1e3;
        let rest: Vec<Action> = self.all[1..].iter_mut().map(|x| x.act(v)).collect();
        let bare = self.bare.as_mut().map(|x| x.act(v));
        let s = blueprint::seat::visible_state(v);
        let us = v.seat();
        let file = self.all[0].council().home(v, &s, &mut ActionProbs::new());
        let live = || (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p));
        let need = live().map(|p| needs(&self.all[0], v, p, self.hand)).fold(0.0, f64::max);
        let (open, other) = (self.all[0].judged(), self.all[1].judged());
        for ((x, a), rate) in self.all[2..].iter().zip(&rest[1..]).zip(&self.check) {
            let says = open && (other || need <= *rate);
            // Over the line, and let in by the untold door: the plan's lock, which moves with the door's if there is a council without the plan to ask.
            let moves = if !says { file } else if need <= *rate { first } else { bare.unwrap_or(first) };
            assert!(x.judged() == says && *a == moves, "10 + {rate}: open {} and {}, the reading {says} and {}, today's {}; evening {} hand {}", x.judged(), word(a), word(&file), word(&first), self.session, self.hand);
        }
        assert!(open || !other && first == file, "today's door is shut and our untold one isn't, or it moves: evening {} hand {}", self.session, self.hand);
        assert!(self.bare.as_ref().is_none_or(|x| x.judged() == open), "without its plan it has another door: evening {} hand {}", self.session, self.hand);
        if open {
            let bare = bare.filter(|_| other);
            let from = std::time::Instant::now();
            let (worth, error, odd, plain) = if first != file || bare.is_some_and(|x| x != file) {
                let now = moody(&self.them);
                let them: Vec<Option<&Them>> = (0..s.num_players()).map(|p| (p != us).then(|| &now[v.player_id(p).expect("a session") as usize - 1])).collect();
                let seed = mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64);
                let (worth, errors, odd) = price(&s, us, &[file, first, bare.unwrap_or(file)], self.deals, seed, &them, self.all[0].council(), None);
                (worth[1] - worth[0], errors[1], odd, worth[2] - worth[0])
            } else {
                (0.0, 0.0, 0, 0.0)
            };
            let bb = s.big_blind() as f64;
            writeln!(
                self.out.lock().unwrap(),
                "{},{},{},{},{odd},{},{},{:.4},{:.4},{},{need:.4},{took:.1},{:.1}{}",
                self.session, self.hand, s.board().len(), live().count(), word(&first), word(&file), worth / bb, error / bb, other as u8, from.elapsed().as_secs_f64() * 1e3, self.bare.as_ref().map_or(String::new(), |_| tail(bare, plain / bb))
            )
            .unwrap();
        }
        first
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().chain(&mut self.bare).for_each(|x| x.end_hand(v));
        self.hand += 1;
    }
}

/// Two columns more: the move of the council without its plan, and what it is worth more than our file's; `-` where our untold door is shut.
fn tail(bare: Option<Action>, worth: f64) -> String {
    bare.map_or(",-,0.0000".into(), |x| format!(",{},{worth:.4}", word(&x)))
}

/// Prices the evenings of a run again, from its rows: `rows` says our moves where the door was open, elsewhere our file plays. Nothing is thought through.
struct Again {
    file: Arc<Council>,
    /// The council without its plan, for two columns more ([`tail`]).
    bare: Option<Adviser>,
    /// `bare` carries a line itself and plays on (`tighter on`): two columns more, what our move is worth more than its, and one standard error, where somebody is over its line.
    on: Option<(f64, Option<AsSeated>)>,
    rows: Arc<Vec<Vec<String>>>,
    next: usize,
    kind: String,
    players: u64,
    deals: u64,
    them: Vec<Them>,
    strangers: Arc<Vec<Arc<Council>>>,
    session: u64,
    hand: u64,
    out: Arc<Mutex<std::fs::File>>,
}

impl Player for Again {
    fn begin_session(&mut self, s: u64) {
        (self.session, self.hand) = (s, 0);
        self.bare.iter_mut().for_each(|x| x.begin_session(s));
        self.next = self.rows.iter().position(|x| x[0] == s.to_string()).unwrap_or(self.rows.len());
        self.them = Them::table(&self.kind, self.players, s, &self.strangers);
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.bare.iter_mut().for_each(|x| x.begin_hand(v));
        if let (Some((_, now)), Some(x)) = (&mut self.on, &self.bare) {
            *now = Some(AsSeated::new(Arc::clone(x.council()), Some(x.frozen(v))));
        }
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        let bare = self.bare.as_mut().map(|x| x.act(v));
        let s = blueprint::seat::visible_state(v);
        let us = v.seat();
        let file = self.file.home(v, &s, &mut ActionProbs::new());
        let live = (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p)).count();
        let Some(row) = self.rows.get(self.next) else { return file };
        let at = [self.session.to_string(), self.hand.to_string(), s.board().len().to_string(), live.to_string()];
        if row[..4] != at || row[6] != word(&file) {
            let hand = (row[0].parse::<u64>().unwrap(), row[1].parse::<u64>().unwrap());
            assert!(hand > (self.session, self.hand) || hand == (self.session, self.hand) && row[2].parse::<usize>().unwrap() >= s.board().len(), "a row was passed by: evening {} hand {}", self.session, self.hand);
            return file;
        }
        self.next += 1;
        let first = match row[5].as_str() {
            "f" => Action::Fold,
            "k" => Action::Check,
            "c" => Action::Call,
            x => Action::RaiseTo(x[1..].parse().expect("a raise")),
        };
        let mut row = row.clone();
        if let Some((line, on)) = &self.on {
            let (mut worth, mut error, over) = (0.0, 0.0, row[10].parse::<f64>().unwrap() > *line);
            if over {
                let bare = bare.expect("a council that plays on");
                let open = self.bare.as_ref().is_some_and(|x| x.judged());
                assert!(open == (row[9] == "1") && word(&bare) == if open { row[13].clone() } else { row[6].clone() }, "the council that plays on is open {open} and moves {}: evening {} hand {}", word(&bare), self.session, self.hand);
                if bare != first {
                    let now = moody(&self.them);
                    let them: Vec<Option<&Them>> = (0..s.num_players()).map(|p| (p != us).then(|| &now[v.player_id(p).expect("a session") as usize - 1])).collect();
                    let seed = mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64);
                    let (x, errors, _) = price(&s, us, &[bare, first], self.deals, seed, &them, &self.file, on.as_ref());
                    (worth, error) = ((x[1] - x[0]) / s.big_blind() as f64, errors[1] / s.big_blind() as f64);
                }
            }
            row.truncate(15);
            writeln!(self.out.lock().unwrap(), "{},{worth:.4},{error:.4}", row.join(",")).unwrap();
            return first;
        }
        assert!(self.bare.as_ref().is_none_or(|x| x.judged()), "without its plan it has another door: evening {} hand {}", self.session, self.hand);
        row.truncate(13);
        let bare = bare.filter(|_| row[9] == "1");
        let mut plain = 0.0;
        if first != file || bare.is_some_and(|x| x != file) {
            let now = moody(&self.them);
            let them: Vec<Option<&Them>> = (0..s.num_players()).map(|p| (p != us).then(|| &now[v.player_id(p).expect("a session") as usize - 1])).collect();
            let seed = mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64);
            let (worth, errors, odd) = price(&s, us, &[file, first, bare.unwrap_or(file)], self.deals, seed, &them, &self.file, None);
            let bb = s.big_blind() as f64;
            plain = (worth[2] - worth[0]) / bb;
            (row[4], row[7], row[8]) = (odd.to_string(), format!("{:.4}", (worth[1] - worth[0]) / bb), format!("{:.4}", errors[1] / bb));
        }
        writeln!(self.out.lock().unwrap(), "{}{}", row.join(","), self.bare.as_ref().map_or(String::new(), |_| tail(bare, plain))).unwrap();
        first
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.bare.iter_mut().for_each(|x| x.end_hand(v));
        self.hand += 1;
    }
}

/// Whether the ruler knows the players: everybody's moves again from a copy of him, and at our decisions after the flop where his true cards lie in what `held` says.
/// `sure`: the weight of the true cards less what they would have in the mean if the weights are right. `strong`: how many of all hands his true ones beat on this board, less the mean of the weights. Both are 0 if it does.
/// `bits`: how much more weight the true cards have than a hand has if nothing is known.
fn checks(file: Arc<Council>, strangers: Arc<Vec<Arc<Council>>>, kind: &str, [players, seed, first, sessions, hands]: [u64; 5]) {
    let all: Arc<Mutex<Vec<(u64, [f64; 3])>>> = Arc::default();
    let moves = std::sync::atomic::AtomicU64::new(0);
    let seen = |x: arena::SessionSeen<'_>| {
        let them = moody(&Them::table(kind, players, x.session, &strangers));
        let s = &x.hand.state;
        let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
        let them: Vec<Option<&Them>> = x.ids.iter().map(|&id| (id > 0).then(|| &them[id as usize - 1])).collect();
        let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
        let mut at = State::new(&config, *s.deal()).expect("the same cards");
        let mut guts: Vec<Option<Gut>> = them.iter().map(|x| if let Some(Them::Gut(x)) = x { Some(x.clone()) } else { None }).collect();
        for (k, m) in s.history().iter().enumerate() {
            let p = m.seat as usize;
            let view = View::new(&at, p, x.seeds[p]);
            let again = match (them[p], &mut guts[p]) {
                (_, Some(x)) => x.act(&view),
                (Some(Them::File(x)), _) => x.home(&view, &at, &mut ActionProbs::new()),
                (Some(x), _) => x.act(&view),
                _ => m.action,
            };
            assert_eq!(again, m.action, "evening {} hand {} move {k}", x.session, x.number);
            moves.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            if p == us && at.street() != Street::Preflop {
                let (held, _) = held(&at, us, &them, mix(mix(seed, x.session), x.number * 100 + k as u64));
                let used = mask(at.board()) | mask(&at.hole_cards(us));
                let worth = |h: &[Card; 2]| h.iter().chain(at.board()).fold(eval::Hand::new(), |all, &c| all.add(arena::ranker::to_eval(c))).eval().value();
                let hands: Vec<(usize, f64)> = Starts::get().hands.iter().enumerate().filter(|(_, h)| mask(*h) & used == 0).map(|(i, h)| (i, worth(h) as f64)).collect();
                let mut order: Vec<f64> = hands.iter().map(|x| x.1).collect();
                order.sort_by(f64::total_cmp);
                for q in (0..at.num_players()).filter(|&q| q != us && !at.is_folded(q)) {
                    let (sums, each) = (&held[q].sums, held[q].each());
                    let weight = |i: usize| (sums[(i + 1) * each - 1] - if i == 0 { 0.0 } else { sums[i * each - 1] }) / sums[sums.len() - 1];
                    let beats = |x: f64| (order.partition_point(|&y| y < x) + order.partition_point(|&y| y <= x)) as f64 / (2 * order.len()) as f64;
                    let truth = Starts::get().at(at.hole_cards(q));
                    let (mut square, mut strength) = (0.0, 0.0);
                    hands.iter().for_each(|&(i, x)| {
                        square += weight(i) * weight(i);
                        strength += weight(i) * beats(x);
                    });
                    all.lock().unwrap().push((x.session * 1000 + x.number, [weight(truth) - square, beats(worth(&at.hole_cards(q)) as f64) - strength, (weight(truth) * hands.len() as f64).max(1e-9).log2()]));
                }
            }
            at.apply(m.action).expect("a legal move");
        }
    };
    let config = SessionConfig { hands: hands as u32, threads: 1, first, ..SessionConfig::new(seed, sessions) };
    let who = |session: u64| -> Vec<Agent> { Them::table(kind, players, session, &strangers).into_iter().enumerate().map(|(i, x)| x.agent(i)).collect() };
    play_sessions(&config, &[Agent::of("file", Plain(file))], &who, &seen).expect("a table");
    let all = all.lock().unwrap();
    let mut by = std::collections::BTreeMap::<u64, [f64; 4]>::new();
    for (hand, x) in all.iter() {
        let sum = by.entry(*hand).or_default();
        (0..3).for_each(|i| sum[i] += x[i]);
        sum[3] += 1.0;
    }
    println!("{kind}: {} moves again the same; {} looks at cards in {} hands", moves.into_inner(), all.len(), by.len());
    for (i, name) in ["sure", "strong", "bits"].iter().enumerate() {
        let mean = all.iter().map(|x| x.1[i]).sum::<f64>() / all.len() as f64;
        let error = by.values().map(|x| (x[i] - mean * x[3]).powi(2)).sum::<f64>().sqrt() / all.len() as f64;
        println!("  {name}: {mean:+.5} ± {error:.5}");
    }
}

/// tighter FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS DEALS OUT THREADS TODAY UNTOLD [bare=COUNCIL] [RATE=COUNCIL...]: the councils by their words, without the file. OUT.csv: a row for each decision at which today's door is
/// open (evening, hand, cards on the board, others in, odd, its move, our file's, what it is worth more in blinds, one error, whether the untold one is open too, the rate that everybody in passes, ms, ms of the price);
/// OUT-starts.csv: a row a hand (evening, hand, and for each player the number, the rate, whether today's door is open to them).
/// TABLE: formula, amateur, learned, folk or gut: five of them. With a + behind it one of them among four copies of a stranger; STRANGERS from outside, 'FILE?tables=DIR&read=RULES;...', takes turns.
///
/// tighter check FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS: [`checks`], our plain file in the chair.
/// tighter again FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS DEALS ROWS OUT [COUNCIL]: [`Again`], ROWS an OUT.csv of before. COUNCIL: the words of the one that moved then, without its plan.
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let plain = |x: &str| Named::parse(&format!("{x}&salt=1&home=seat&kinds=none&notes=off&gate=off")).and_then(|x| x.open()).map(Arc::new).unwrap_or_else(|e| panic!("{x}: {e}"));
    let strangers: Arc<Vec<Arc<Council>>> = Arc::new(std::env::var("STRANGERS").unwrap_or_default().split(';').filter(|x| !x.is_empty()).map(plain).collect());
    if a[0] == "check" {
        let [_, file, kind, players, seed, first, sessions, hands] = &a[..] else { panic!("check and seven words") };
        return checks(plain(file), strangers, kind, [players, seed, first, sessions, hands].map(|x| x.parse().unwrap()));
    }
    if a[0] == "again" || a[0] == "on" {
        let ([mode, file, kind, players, seed, first, sessions, hands, deals, rows, out], bare) = a.split_first_chunk().expect("again and ten words");
        let bare = bare.first().map(|x| Arc::new(Named::open_on_trial(&format!("{file}&{x}")).unwrap_or_else(|e| panic!("{x}: {e}"))));
        let (players, deals): (u64, u64) = (players.parse().unwrap(), deals.parse().unwrap());
        let rows: Arc<Vec<Vec<String>>> = Arc::new(std::fs::read_to_string(rows).expect("the rows").lines().map(|x| x.split(',').map(String::from).collect()).collect());
        let out = Arc::new(Mutex::new(std::fs::File::create(out).expect("a file")));
        let (file, kind_, strangers_) = (plain(file), kind.clone(), Arc::clone(&strangers));
        let on = (mode == "on").then(|| bare.as_ref().and(Some(0.1)).expect("the council that plays on, with the line 10 + 0.1"));
        let us = Agent::new("again", move || {
            Box::new(Again { file: Arc::clone(&file), bare: bare.as_ref().map(|x| Adviser::new(Arc::clone(x))), on: on.map(|x| (x, None)), rows: Arc::clone(&rows), next: 0, kind: kind_.clone(), players, deals, them: vec![], strangers: Arc::clone(&strangers_), session: 0, hand: 0, out: Arc::clone(&out) }) as Box<dyn Player>
        });
        let config = SessionConfig { hands: hands.parse().unwrap(), threads: 1, first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
        let who = |session: u64| -> Vec<Agent> { Them::table(kind, players, session, &strangers).into_iter().enumerate().map(|(i, x)| x.agent(i)).collect() };
        play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
        return;
    }
    let ([file, kind, players, seed, first, sessions, hands, deals, out, threads], who) = a.split_first_chunk().expect("ten words and the councils");
    let open = |x: &str| Arc::new(Named::open_on_trial(&format!("{file}&{x}")).unwrap_or_else(|e| panic!("{x}: {e}")));
    let bare = who.get(2).and_then(|x| x.strip_prefix("bare=")).map(open);
    let (check, words): (Vec<f64>, Vec<&str>) = who[2 + bare.is_some() as usize..].iter().map(|x| x.split_once('=').map(|(rate, x)| (rate.parse::<f64>().expect("a rate"), x)).expect("RATE=COUNCIL")).unzip();
    let councils: Vec<_> = who[..2].iter().map(|x| x.as_str()).chain(words).map(open).collect();
    let to = |end: &str| Arc::new(Mutex::new(std::fs::File::create(format!("{out}{end}.csv")).expect("a file")));
    let (rows, starts) = (to(""), to("-starts"));
    let strangers_ = Arc::clone(&strangers);
    let (kind_, players, deals) = (kind.clone(), players.parse().unwrap(), deals.parse().unwrap());
    let us = Agent::new("beside", move || {
        let all = councils.iter().map(|x| Adviser::new(Arc::clone(x))).collect();
        Box::new(Beside { all, check: check.clone(), bare: bare.as_ref().map(|x| Adviser::new(Arc::clone(x))), kind: kind_.clone(), players, deals, them: vec![], strangers: Arc::clone(&strangers_), session: 0, hand: 0, out: Arc::clone(&rows), starts: Arc::clone(&starts) }) as Box<dyn Player>
    });
    let who = |session: u64| -> Vec<Agent> { Them::table(kind, players, session, &strangers).into_iter().enumerate().map(|(i, x)| x.agent(i)).collect() };
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
}

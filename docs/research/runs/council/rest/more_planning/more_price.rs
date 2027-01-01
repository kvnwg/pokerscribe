//! Several councils behind one chair with the same notes, and what each one's move is worth where they differ, against the very players at the table: `MORE_PLANNING.md`.
//!
//! At a decision at which the council is open every council says its move. Where they aren't all the same, each different move is played out on the same deals: the others'
//! hands are drawn from what the players' own ways make of everything they did in this hand (their strategies are open books, and nobody else uses them), the board runs out by
//! chance, the players move as they do, and one of the councils plays on for us, by the notes it had when the hand began (or our plain file, as in the prices of the `room`).
//!
//! The folk have moods: what a person does also hangs on how the evening has gone for them. So they are asked, and play on, as they were when this hand began ([`Table::asked`]). Until
//! 31 December 2026, 23:30 UTC, they were asked as if every hand were the first of their evening; `again` prices such an evening anew from its rows.
use std::collections::BTreeMap;
use std::io::Write;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Council, Named, Trial};
use council::cards::{mask, Starts};
use council::dice::{mix, Dice};
use council::seated::AsSeated;
use council::spot::Did;
use exam::forks::Anew;
use exam::open_book::Open;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, EvalRanker, State};

const FORM: &str = "home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02";

/// Decisions at which a council has a shut door and one of those that are only asked for theirs an open one.
static MISSED: AtomicU64 = AtomicU64::new(0);

/// One of the players at the table.
#[derive(Clone)]
pub enum Them {
    Book(Open),
    Folk(folk::Person),
    /// Who goes by feeling (`engine/crates/gut`). Nobody can read their chances, so they are asked what they would do with each hand, once each. At the table every decision of theirs
    /// is made as if they had just sat down to the hand ([`Anew`]), or they would think otherwise there than when they are asked.
    Gut(Anew<gut::Gut>),
}

impl Them {
    fn table(kind: &str, players: u64, session: u64) -> Vec<Them> {
        match kind {
            "folk" => folk::persons(players, session, 5).expect("an open seed").into_iter().map(Them::Folk).collect(),
            "gut" => (0..5).map(|seat| Them::Gut(Anew(gut::Gut::new(gut::tables::traits(players, session, seat))))).collect(),
            kind => Open::table(exam::Kind::named(kind).expect("a kind"), players, session).expect("a tuning seed").into_iter().map(Them::Book).collect(),
        }
    }

    /// As a player at the table of `session`, on place `place` of the five.
    fn agent(self, session: u64, place: usize) -> Agent {
        match self {
            Them::Book(x) => x.agent("weak"),
            x => Agent::of("moody", Moody(x, (session, place))),
        }
    }

    fn act(&self, view: &View<'_>) -> Action {
        match self {
            Them::Book(x) => x.act(view),
            Them::Folk(x) => x.clone().act(view),
            Them::Gut(x) => x.clone().act(view),
        }
    }

    /// Multiplies each hand's weight by the chance that the player of `seat`, whose turn it is at `s`, does `did` with it: for somebody of feeling 1 or 0, whatever he does with it
    /// this once by `dice`.
    fn weigh(&self, s: &State, seat: usize, did: Did, weights: &mut [f64], dice: u64) {
        match self {
            Them::Book(x) => x.weigh(&View::new(s, seat, 0), did as usize, weights),
            Them::Folk(_) | Them::Gut(_) => {
                let others = (0..s.num_players()).filter(|&p| p != seat).fold(mask(s.board()), |m, p| m | mask(&s.hole_cards(p)));
                for (number, (w, hand)) in weights.iter_mut().zip(&Starts::get().hands).enumerate().filter(|(_, (w, _))| **w > 0.0) {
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
                    *w *= match self {
                        Them::Folk(x) => {
                            let [out, call, raise] = x.chances(&View::new(&at, seat, 0));
                            match did {
                                Did::Fold | Did::Check => out,
                                Did::Call => call,
                                Did::Raise => raise,
                            }
                        }
                        x => (Did::of(x.act(&View::new(&at, seat, mix(mix(dice, s.history().len() as u64), number as u64)))) == did) as u8 as f64,
                    };
                }
            }
        }
    }
}

/// Whoever has moods as they were when the hand began that is played now, by evening and place.
static MOODS: Mutex<BTreeMap<(u64, usize), Them>> = Mutex::new(BTreeMap::new());

/// One of those with moods, who leaves a copy at the start of every hand.
#[derive(Clone)]
struct Moody(Them, (u64, usize));

impl Moody {
    fn player(&mut self) -> &mut dyn Player {
        match &mut self.0 {
            Them::Folk(x) => x,
            Them::Gut(x) => x,
            Them::Book(_) => unreachable!("a book has no moods"),
        }
    }
}

impl Player for Moody {
    fn begin_session(&mut self, session: u64) {
        self.player().begin_session(session)
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.player().begin_hand(view);
        MOODS.lock().unwrap().insert(self.1, self.0.clone());
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.player().act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.player().end_hand(view)
    }
}

/// The five others of an evening.
pub struct Table {
    them: Vec<Them>,
    session: u64,
}

impl Table {
    pub fn new(kind: &str, players: u64, session: u64) -> Table {
        Table { them: Them::table(kind, players, session), session }
    }

    pub fn agents(self) -> Vec<Agent> {
        self.them.into_iter().enumerate().map(|(place, x)| x.agent(self.session, place)).collect()
    }

    /// Whom the ruler asks at `v`, by seat: everybody but us, whoever has moods in that of this hand. There is no other way to them.
    pub fn asked(&self, v: &View<'_>) -> Vec<Option<Them>> {
        let moods = MOODS.lock().unwrap();
        let one = |place: usize| match &self.them[place] {
            x @ Them::Book(_) => x.clone(),
            _ => moods[&(self.session, place)].clone(),
        };
        (0..v.num_players()).map(|p| (p != v.seat()).then(|| one(v.player_id(p).expect("a session") as usize - 1))).collect()
    }
}

/// What everybody but us can hold at `s`, by their own ways: the summed weights by hand.
fn held(s: &State, us: usize, them: &[Option<&Them>], dice: u64) -> (Vec<Vec<f64>>, u32) {
    let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that is played");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let dead = mask(&s.hole_cards(us)) | mask(s.board());
    let any: Vec<f64> = Starts::get().hands.iter().map(|h| (mask(h) & dead == 0) as u8 as f64).collect();
    let mut all = vec![any.clone(); s.num_players()];
    for m in s.history() {
        let seat = m.seat as usize;
        if let Some(them) = them[seat] {
            them.weigh(&at, seat, Did::of(m.action), &mut all[seat], mix(dice, seat as u64));
        }
        at.apply(m.action).expect("a legal move");
    }
    let mut odd = 0;
    for w in &mut all {
        if w.iter().sum::<f64>() <= 0.0 {
            odd += 1;
            w.clone_from(&any);
        }
        let mut sum = 0.0;
        w.iter_mut().for_each(|x| {
            sum += *x;
            *x = sum;
        });
    }
    (all, odd)
}

/// The cards of the others drawn from `held`, and a board that runs out by chance.
fn drawn(s: &State, us: usize, held: &[Vec<f64>], dice: &mut Dice) -> State {
    let hands = &Starts::get().hands;
    let mut deal = *s.deal();
    let mut used = loop {
        let mut used = mask(&s.hole_cards(us)) | mask(s.board());
        let fits = (0..s.num_players()).filter(|&p| p != us).all(|p| {
            let all = &held[p];
            let x = dice.unit() * all[all.len() - 1];
            let hand = hands[all.partition_point(|&w| w <= x).min(all.len() - 1)];
            let free = used & mask(&hand) == 0;
            used |= mask(&hand);
            deal.hole[p] = hand;
            free
        });
        if fits {
            break used;
        }
    };
    deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
    s.with_deal(deal).expect("different cards")
}

/// Who plays on for us.
pub enum On {
    File(Arc<Council>),
    Council(AsSeated),
}

/// What each of `moves` brings us in chips, in the mean of `n` deals, and one standard error of what it brings more than the first.
pub fn price(s: &State, us: usize, moves: &[Action], n: u64, seed: u64, them: &[Option<&Them>], on: &On) -> (Vec<f64>, Vec<f64>, u32) {
    let (held, odd) = held(s, us, them, seed);
    let (mut sums, mut squares) = (vec![0.0; moves.len()], vec![0.0; moves.len()]);
    let mut probs = ActionProbs::new();
    for k in 0..n {
        let seed = mix(seed, k);
        let dealt = drawn(s, us, &held, &mut Dice::new(seed));
        let mut first = 0.0;
        for (which, action) in moves.iter().enumerate() {
            let mut at = dealt.clone();
            at.apply(*action).expect("a legal move");
            while let Some(p) = at.current_player() {
                let view = View::new(&at, p, mix(seed, 7 + p as u64));
                let action = match (them[p], on) {
                    (Some(x), _) => x.act(&view),
                    (None, On::File(file)) => file.home(&view, &at, &mut probs),
                    (None, On::Council(all)) => {
                        probs.clear();
                        all.action_probs(&PublicState::new(&at), s.hole_cards(us), &mut probs);
                        probs.sample(Dice::new(mix(seed, 99 + at.history().len() as u64)).unit()).expect("it has a move")
                    }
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

struct Beside {
    all: Vec<Adviser>,
    /// Councils that are asked only whether their door is open. If there are any, the file's own move is priced too, as one more column: it is what a council with a shut door plays.
    doors: Vec<Adviser>,
    file: Arc<Council>,
    kind: String,
    players: u64,
    deals: u64,
    leads: usize,
    /// Every council's own way through the hand is followed, on so many deals each time one leaves the table's (`LEADS+DRAWS`). 0: no.
    ways: u64,
    /// Whose way is still that of the table, and each council as a strategy with the notes of the hand's beginning.
    here: Vec<bool>,
    alone: Vec<AsSeated>,
    /// The number of the council that plays on, those of `doors` counted behind `all`; one more than the last is the plain file.
    on: usize,
    now: Option<On>,
    them: Table,
    session: u64,
    hand: u64,
    out: Arc<Mutex<std::fs::File>>,
}

pub fn word(a: &Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "k".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(x) => format!("r{x}"),
    }
}

/// The different ones among `moves`.
pub fn different<'a>(moves: impl Iterator<Item = &'a Action>) -> Vec<Action> {
    let mut each: Vec<Action> = vec![];
    moves.for_each(|m| if !each.contains(m) { each.push(*m) });
    each
}

impl Beside {
    /// The seed of the prices at `s`.
    fn seed(&self, s: &State) -> u64 {
        mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64)
    }

    /// The rest of a hand from where somebody left the table's way: `s` with cards for everybody, and the councils (`who`) that go on from here together. At each of our turns each of them says
    /// its move and the first council says its own, and what the moves bring is written down as at the table, on a quarter of the deals; then each goes on by its own move, against the same
    /// players. `counts`: what the row says of each council ([`Beside::write`]), where it is one of `who`.
    fn follow(&self, mut s: State, us: usize, who: &[usize], them: &[Option<&Them>], dice: u64, counts: &[i8]) {
        let mut probs = ActionProbs::new();
        while let Some(p) = s.current_player().filter(|_| !s.is_folded(us)) {
            let now = mix(mix(dice, p as u64), s.history().len() as u64);
            if let Some(x) = them[p] {
                let action = x.act(&View::new(&s, p, now));
                s.apply(action).expect("a legal move");
                continue;
            }
            let from = std::time::Instant::now();
            let mut say = |k: usize| {
                probs.clear();
                self.alone[k].action_probs(&PublicState::new(&s), s.hole_cards(us), &mut probs);
                probs.sample(Dice::new(now).unit()).expect("it has a move")
            };
            let first = say(0);
            let said: Vec<Action> = who.iter().map(|&k| say(k)).collect();
            let took = from.elapsed().as_secs_f64() * 1e3 / (1 + who.len()) as f64;
            let moves: Vec<Option<Action>> = (0..self.all.len()).map(|k| who.iter().position(|&x| x == k).map(|i| said[i]).or((k == 0).then_some(first))).collect();
            let took: Vec<f64> = moves.iter().map(|x| if x.is_some() { took } else { 0.0 }).collect();
            self.write(&s, us, &moves, them, &took, counts, (self.deals.div_ceil(4), mix(self.seed(&s), dice)), false);
            for m in different(said.iter()) {
                let with: Vec<usize> = who.iter().zip(&said).filter(|x| *x.1 == m).map(|x| *x.0).collect();
                let mut at = s.clone();
                at.apply(m).expect("a legal move");
                let counts: Vec<i8> = counts.iter().enumerate().map(|(k, x)| if *x > 0 && !with.contains(&k) { 0 } else { *x }).collect();
                self.follow(at, us, &with, them, dice, &counts);
            }
            return;
        }
    }

    /// A row of the ways: as the others, `-` for a council that doesn't come here; behind the time a number for each council, whether this is at the table, and how many deals a way is followed on.
    /// The number, at the table: 1 as long as it is on the table's way. After that: 1 where the row is on its own way, -1 where it is on the way that LEADS goes on from there, over the same deals.
    /// So what a council wins more than LEADS is the sum of its worth less LEADS's over its rows at the table, and of its worth on its own way less LEADS's on the other, over the deals.
    #[allow(clippy::too_many_arguments)]
    fn write(&self, s: &State, us: usize, moves: &[Option<Action>], them: &[Option<&Them>], took: &[f64], counts: &[i8], (deals, seed): (u64, u64), table: bool) {
        let each = different(moves.iter().flatten());
        let from = std::time::Instant::now();
        let (worth, errors, odd) = if each.len() > 1 { price(s, us, &each, deals, seed, them, self.now.as_ref().expect("a hand has begun")) } else { (vec![0.0], vec![0.0], 0) };
        let (took_price, bb) = (from.elapsed().as_secs_f64() * 1e3, s.big_blind() as f64);
        let at = |m: &Option<Action>| m.map_or(0, |m| each.iter().position(|x| *x == m).expect("it is there"));
        let join = |f: &dyn Fn(usize) -> String| (0..moves.len()).map(f).collect::<Vec<_>>().join(",");
        writeln!(
            self.out.lock().unwrap(),
            "{},{},{},{},{odd},{},{},{},{},{took_price:.1},{},{},{}",
            self.session,
            self.hand,
            s.board().len(),
            (0..s.num_players()).filter(|&p| !s.is_folded(p)).count(),
            join(&|k| moves[k].as_ref().map_or("-".into(), word)),
            join(&|k| format!("{:.4}", (worth[at(&moves[k])] - worth[0]) / bb)),
            join(&|k| format!("{:.4}", errors[at(&moves[k])] / bb)),
            join(&|k| format!("{:.1}", took[k])),
            join(&|k| counts[k].to_string()),
            table as u8,
            self.ways
        )
        .unwrap();
    }

    /// Our turn at the table, every council on its own way.
    fn act_on_ways(&mut self, v: &View<'_>) -> Action {
        let (s, us) = (blueprint::seat::visible_state(v), v.seat());
        let mut took = vec![];
        let moves: Vec<Action> = self
            .all
            .iter_mut()
            .map(|x| {
                let from = std::time::Instant::now();
                let a = x.act(v);
                took.push(from.elapsed().as_secs_f64() * 1e3);
                a
            })
            .collect();
        let asked = self.them.asked(v);
        let them: Vec<Option<&Them>> = asked.iter().map(Option::as_ref).collect();
        let mut here = self.here.clone();
        let counts: Vec<i8> = here.iter().map(|x| *x as i8).collect();
        self.write(&s, us, &moves.iter().map(|m| Some(*m)).collect::<Vec<_>>(), &them, &took, &counts, (self.deals, self.seed(&s)), true);
        let leads = moves[self.leads];
        let parts: Vec<usize> = (1..moves.len()).filter(|&k| here[k] && moves[k] != leads).collect();
        if !parts.is_empty() {
            let held = held(&s, us, &them, self.seed(&s)).0;
            for draw in 0..self.ways {
                let dice = mix(mix(self.seed(&s), 0x7761_7973), draw);
                let dealt = drawn(&s, us, &held, &mut Dice::new(dice));
                let go = |m: Action, who: &[usize], counts: &[i8]| {
                    let mut at = dealt.clone();
                    at.apply(m).expect("a legal move");
                    self.follow(at, us, who, &them, dice, counts);
                };
                go(leads, &[self.leads], &(0..moves.len()).map(|k| -(parts.contains(&k) as i8)).collect::<Vec<_>>());
                for m in different(parts.iter().map(|&k| &moves[k])) {
                    let who: Vec<usize> = parts.iter().copied().filter(|&k| moves[k] == m).collect();
                    go(m, &who, &(0..moves.len()).map(|k| who.contains(&k) as i8).collect::<Vec<_>>());
                }
            }
            parts.iter().for_each(|&k| here[k] = false);
        }
        self.here = here;
        leads
    }
}

impl Player for Beside {
    fn begin_session(&mut self, s: u64) {
        self.all.iter_mut().chain(&mut self.doors).for_each(|x| x.begin_session(s));
        (self.session, self.hand) = (s, 0);
        self.them = Table::new(&self.kind, self.players, s);
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().chain(&mut self.doors).for_each(|x| x.begin_hand(v));
        self.here = vec![true; self.all.len()];
        if self.ways > 0 {
            self.alone = self.all.iter().map(|x| AsSeated::new(Arc::clone(x.council()), Some(x.frozen(v)))).collect();
        }
        self.now = Some(match self.all.iter().chain(&self.doors).nth(self.on) {
            Some(x) => On::Council(AsSeated::new(Arc::clone(x.council()), Some(x.frozen(v)))),
            None => On::File(Arc::clone(&self.file)),
        });
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        if self.ways > 0 {
            return self.act_on_ways(v);
        }
        let mut took = vec![];
        let mut say = |x: &mut Adviser| {
            let from = std::time::Instant::now();
            let a = x.act(v);
            took.push(from.elapsed().as_secs_f64() * 1e3);
            a
        };
        let mut moves: Vec<Action> = self.all.iter_mut().map(&mut say).collect();
        let behind: Vec<Action> = self.doors.iter_mut().map(|x| x.act(v)).collect();
        let open: Vec<bool> = self.doors.iter().map(|x| x.judged()).collect();
        if !self.all.iter().all(|x| x.judged()) {
            MISSED.fetch_add(open.contains(&true) as u64, Ordering::Relaxed);
        } else {
            let (s, us) = (blueprint::seat::visible_state(v), v.seat());
            if !self.doors.is_empty() {
                let home = self.file.home(v, &s, &mut ActionProbs::new());
                assert!(open.iter().zip(&behind).all(|(open, m)| *open || *m == home), "a shut council plays the file's move");
                moves.push(home);
                took.push(0.0);
            }
            let each = different(moves.iter());
            let bb = s.big_blind() as f64;
            let from = std::time::Instant::now();
            let (worth, errors, odd) = if each.len() > 1 {
                let asked = self.them.asked(v);
                let them: Vec<Option<&Them>> = asked.iter().map(Option::as_ref).collect();
                price(&s, us, &each, self.deals, self.seed(&s), &them, self.now.as_ref().expect("a hand has begun"))
            } else {
                (vec![0.0], vec![0.0], 0)
            };
            let took_price = from.elapsed().as_secs_f64() * 1e3;
            let at = |m: &Action| each.iter().position(|x| x == m).expect("it is there");
            let words: Vec<String> = moves.iter().map(word).collect();
            let worths: Vec<String> = moves.iter().map(|m| format!("{:.4}", (worth[at(m)] - worth[0]) / bb)).collect();
            let errors: Vec<String> = moves.iter().map(|m| format!("{:.4}", errors[at(m)] / bb)).collect();
            let took: Vec<String> = took.iter().map(|x| format!("{x:.1}")).collect();
            let live = (0..s.num_players()).filter(|&p| !s.is_folded(p)).count();
            writeln!(
                self.out.lock().unwrap(),
                "{},{},{},{live},{odd},{},{},{},{},{took_price:.1}{}",
                self.session,
                self.hand,
                s.board().len(),
                words.join(","),
                worths.join(","),
                errors.join(","),
                took.join(","),
                open.iter().map(|x| format!(",{}", *x as u8)).collect::<String>()
            )
            .unwrap();
        }
        moves[self.leads]
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().chain(&mut self.doors).for_each(|x| x.end_hand(v));
        self.hand += 1;
    }
}

/// Prices an evening anew from its rows. The rows say what every council moved; only the one that plays on in the prices is asked again, because the prices need its notes.
struct Again {
    on: Adviser,
    now: Option<On>,
    rows: Arc<Vec<Vec<String>>>,
    next: usize,
    /// How many councils a row has, which of them moves, and which plays on.
    councils: usize,
    leads: usize,
    plays: usize,
    kind: String,
    players: u64,
    deals: u64,
    them: Table,
    session: u64,
    hand: u64,
    out: Arc<Mutex<std::fs::File>>,
}

impl Player for Again {
    fn begin_session(&mut self, s: u64) {
        self.on.begin_session(s);
        (self.session, self.hand) = (s, 0);
        self.next = self.rows.iter().position(|x| x[0] == s.to_string()).unwrap_or(self.rows.len());
        self.them = Table::new(&self.kind, self.players, s);
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.on.begin_hand(v);
        self.now = Some(On::Council(AsSeated::new(Arc::clone(self.on.council()), Some(self.on.frozen(v)))));
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        let on = self.on.act(v);
        if !self.on.judged() {
            return on;
        }
        let (s, us, n) = (blueprint::seat::visible_state(v), v.seat(), self.councils);
        let live = (0..s.num_players()).filter(|&p| !s.is_folded(p)).count();
        // There is no row where another council's door was shut, and then the table saw our file's move.
        let home = |v| self.on.council().home(v, &s, &mut ActionProbs::new());
        let Some(row) = self.rows.get(self.next) else { return home(v) };
        let here = [self.session.to_string(), self.hand.to_string(), s.board().len().to_string(), live.to_string()];
        if row[..4] != here || row[5 + self.plays] != word(&on) {
            let at = |k: usize| row[k].parse::<u64>().expect("a number");
            assert!((at(0), at(1)) > (self.session, self.hand) || (at(0), at(1)) == (self.session, self.hand) && at(2) >= s.board().len() as u64, "ANOTHER EVENING THAN THE ROWS' (another file, or other words?): {here:?} {} and {:?}", word(&on), &row[..5 + n]);
            return home(v);
        }
        let mut row = row.clone();
        self.next += 1;
        let moves: Vec<Action> = row[5..5 + n].iter().map(|x| moved(x)).collect();
        let each = different(moves.iter());
        if each.len() > 1 {
            let asked = self.them.asked(v);
            let them: Vec<Option<&Them>> = asked.iter().map(Option::as_ref).collect();
            let seed = mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64);
            let from = std::time::Instant::now();
            let (worth, errors, odd) = price(&s, us, &each, self.deals, seed, &them, self.now.as_ref().expect("a hand has begun"));
            let bb = s.big_blind() as f64;
            row[4] = odd.to_string();
            for (k, m) in moves.iter().enumerate() {
                let at = each.iter().position(|x| x == m).expect("it is there");
                row[5 + n + k] = format!("{:.4}", (worth[at] - worth[0]) / bb);
                row[5 + 2 * n + k] = format!("{:.4}", errors[at] / bb);
            }
            row[5 + 4 * n] = format!("{:.1}", from.elapsed().as_secs_f64() * 1e3);
        }
        writeln!(self.out.lock().unwrap(), "{}", row.join(",")).unwrap();
        moves[self.leads]
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.on.end_hand(v);
        self.hand += 1;
    }
}

/// The move that [`word`] wrote.
fn moved(x: &str) -> Action {
    match x {
        "f" => Action::Fold,
        "k" => Action::Check,
        "c" => Action::Call,
        x => Action::RaiseTo(x[1..].parse().expect("a raise")),
    }
}

/// more_price FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS DEALS LEADS ON OUT THREADS WORDS@DICE...: LEADS and ON are the numbers, from 0, of the council that moves at the table and of the
/// one that plays on in the prices (one more than the last: the plain file). A council that begins with `=` is written out in full behind it, on a FILE that may have a mend (`patch=`): neither FORM nor `trust=` is added.
/// LEADS+DRAWS (`1+8`), for councils whose number 0 plays on: every council's own way through each hand is followed to its end. Where one leaves the table's way, both its own way and the one that
/// LEADS goes on by are played on over the same DRAWS deals, and at each decision there the move is priced against number 0's (on a quarter of the deals). What a council wins more than LEADS by
/// these rows is right to the letter in the mean, although another one plays on in the prices; without the `+` a council that stays in more hands than LEADS loses what it would win there
/// (`docs/research/runs/council/rest/THE_EXAMS_RULER.md`). The doors don't matter: a shut one plays the file's move.
/// more_price again ROWS FILE TABLE ...: an evening that is there already, ROWS, with the same words behind it as then: the same moves, priced anew ([`Again`]). Not with doors or ways.
/// `?` instead of `=`, behind all the others: one that is only asked whether its door is open. Then a row has the file's move behind the councils', and at its end a 1 or a 0 for each such door.
fn main() {
    let mut a: Vec<String> = std::env::args().skip(1).collect();
    let rows = (a[0] == "again").then(|| {
        a.remove(0);
        let text = std::fs::read_to_string(a.remove(0)).expect("ROWS");
        Arc::new(text.lines().map(|x| x.split(',').map(String::from).collect::<Vec<_>>()).collect::<Vec<_>>())
    });
    let ([file, kind, players, seed, first, sessions, hands, deals, leads, on, out, threads], who) = a.split_first_chunk().expect("twelve words and the councils");
    let open = |x: &String| {
        if let Some(whole) = x.strip_prefix(['=', '?']) {
            // An agent's name, mend and all, as the exam opens it; `deals=` and `margin=`, which no name holds, may stand in it too.
            let (trial, others) = Trial::split(whole).unwrap_or_else(|e| panic!("{x}: {e}"));
            let council = search::agents::council_named(&format!("council:{file}&{others}"), 0).expect("a council").unwrap_or_else(|e| panic!("{e}"));
            return Arc::new(Arc::into_inner(council).expect("nobody else holds it").on_trial(trial));
        }
        let (words, salt) = x.split_once('@').expect("WORDS@DICE");
        let (and, trust) = (if words.is_empty() { "" } else { "&" }, if words.contains("ahead=") { "&trust=10:0.15" } else { "" });
        Arc::new(Named::open_on_trial(&format!("{file}&salt={salt}&{FORM}{and}{words}{trust}")).unwrap_or_else(|e| panic!("{x}: {e}")))
    };
    let first_door = who.iter().position(|x| x.starts_with('?')).unwrap_or(who.len());
    assert!(who[first_door..].iter().all(|x| x.starts_with('?')), "the doors stand behind the councils");
    if let Some(rows) = rows {
        let (n, leads, plays): (usize, usize, usize) = (who.len(), leads.parse().expect("no ways"), on.parse().unwrap());
        assert!(first_door == n && plays < n && rows.iter().all(|x| x.len() == 6 + 4 * n), "rows of {n} councils without doors, and one of them plays on");
        let (council, to) = (open(&who[plays]), Arc::new(Mutex::new(std::fs::File::create(out).expect("a file"))));
        let (kind_, players, deals) = (kind.clone(), players.parse().unwrap(), deals.parse().unwrap());
        let all = rows.len();
        let to_ = Arc::clone(&to);
        let us = Agent::new("again", move || {
            let on = Adviser::new(Arc::clone(&council));
            Box::new(Again { on, now: None, rows: Arc::clone(&rows), next: 0, councils: n, leads, plays, kind: kind_.clone(), players, deals, them: Table { them: vec![], session: 0 }, session: 0, hand: 0, out: Arc::clone(&to_) }) as Box<dyn Player>
        });
        let who = |session: u64| -> Vec<Agent> { Table::new(kind, players, session).agents() };
        let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
        play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
        let have = std::fs::read_to_string(out).expect("what was just written").lines().count();
        assert_eq!(have, all, "ANOTHER EVENING THAN THE ROWS' (another file, or other words?): not every row came again");
        return;
    }
    let mut councils: Vec<_> = who.iter().map(open).collect();
    let doors = councils.split_off(first_door);
    let to = Arc::new(Mutex::new(std::fs::File::create(out).expect("a file")));
    let (kind_, players, deals, on) = (kind.clone(), players.parse().unwrap(), deals.parse().unwrap(), on.parse().unwrap());
    let (leads, ways) = leads.split_once('+').map_or_else(|| (leads.parse().unwrap(), 0), |(leads, draws)| (leads.parse().unwrap(), draws.parse().unwrap()));
    assert!(ways == 0 || on == 0 && doors.is_empty(), "on the ways number 0 plays on, and no doors are asked about");
    let us = Agent::new("beside", move || {
        let [all, doors] = [&councils, &doors].map(|x| x.iter().map(|x| Adviser::new(Arc::clone(x))).collect());
        Box::new(Beside { all, doors, file: Arc::clone(&councils[0]), kind: kind_.clone(), players, deals, leads, ways, here: vec![], alone: vec![], on, now: None, them: Table { them: vec![], session: 0 }, session: 0, hand: 0, out: Arc::clone(&to) }) as Box<dyn Player>
    });
    let who = |session: u64| -> Vec<Agent> { Table::new(kind, players, session).agents() };
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
    eprintln!("decisions at which only a door that is asked about was open: {}", MISSED.load(Ordering::Relaxed));
}

#[cfg(test)]
mod tests {
    use super::*;

    /// We call or check, whatever comes.
    struct Calls;
    impl Player for Calls {
        fn act(&mut self, view: &View<'_>) -> Action {
            view.check_or_call()
        }
    }

    /// Every move of an evening, asked again of those whom [`Table::asked`] names in the hand. `start`: of the people as the evening found them instead. How many of the moves of somebody who is
    /// 30 big blinds down or more come out otherwise, and how many there are.
    fn otherwise(kind: &str, players: u64, start: bool) -> (u64, u64) {
        let count = Mutex::new((0, 0, [0i64; 6]));
        let seen = |x: arena::SessionSeen<'_>| {
            let mut count = count.lock().unwrap();
            let (table, s) = (Table::new(kind, players, x.session), &x.hand.state);
            let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that was played");
            let mut at = State::new(&config, *s.deal()).expect("the same cards");
            let us = x.ids.iter().position(|&id| id == 0).expect("we sit somewhere");
            let asked = table.asked(&View::new(&at, us, 0).with_ids(x.ids));
            for m in s.history() {
                let p = m.seat as usize;
                if p != us {
                    let (them, id) = (if start { &table.them[x.ids[p] as usize - 1] } else { asked[p].as_ref().expect("one of the others") }, x.ids[p] as usize);
                    let again = them.act(&View::new(&at, p, x.seeds[p]));
                    if count.2[id] <= -30 * s.big_blind() as i64 {
                        count.0 += (again != m.action) as u64;
                        count.1 += 1;
                    }
                }
                at.apply(m.action).expect("a legal move");
            }
            for (p, &id) in x.ids.iter().enumerate() {
                count.2[id as usize] += x.hand.payouts[p] as i64;
            }
        };
        let config = SessionConfig { hands: 200, threads: 1, first: start as u64, ..SessionConfig::new(1322440, 1) };
        play_sessions(&config, &[Agent::new("calls", || Box::new(Calls) as Box<dyn Player>)], &|s| Table::new(kind, players, s).agents(), &seen).expect("a table");
        let count = count.into_inner().unwrap();
        (count.0, count.1)
    }

    /// Whoever's evening has gone badly is asked in that mood: every move comes out as it was made at the table.
    #[test]
    fn who_has_lost_is_asked_in_that_mood() {
        for (kind, players) in [("folk", 1317845), ("gut", 1317344)] {
            let (other, all) = otherwise(kind, players, false);
            assert!(other == 0 && all > 100, "{kind}: {other} of {all} moves come out otherwise");
            // And it matters: asked as if the hand were their first, they move otherwise here and there.
            let (other, all) = otherwise(kind, players, true);
            assert!(other > 0, "{kind}: none of {all} moves hangs on the mood: this test proves nothing");
        }
    }
}

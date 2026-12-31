//! Several councils behind one chair with the same notes, and what each one's move is worth where they differ, against the very players at the table: `MORE_PLANNING.md`.
//!
//! At a decision at which the council is open every council says its move. Where they aren't all the same, each different move is played out on the same deals: the others'
//! hands are drawn from what the players' own ways make of everything they did in this hand (their strategies are open books, and nobody else uses them), the board runs out by
//! chance, the players move as they do, and one of the councils plays on for us, by the notes it had when the hand began (or our plain file, as in the prices of the `room`).
use std::io::Write;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Council, Named, Trial};
use council::cards::{mask, Starts};
use council::dice::{mix, Dice};
use council::seated::AsSeated;
use council::spot::Did;
use exam::open_book::Open;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, EvalRanker, State};

const FORM: &str = "home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02";

/// Decisions at which a council has a shut door and one of those that are only asked for theirs an open one.
static MISSED: AtomicU64 = AtomicU64::new(0);

/// One of the players at the table.
#[derive(Clone)]
enum Them {
    Book(Open),
    Folk(folk::Person),
}

impl Them {
    fn table(kind: &str, players: u64, session: u64) -> Vec<Them> {
        match kind {
            "folk" => folk::persons(players, session, 5).expect("an open seed").into_iter().map(Them::Folk).collect(),
            kind => Open::table(exam::Kind::named(kind).expect("a kind"), players, session).expect("a tuning seed").into_iter().map(Them::Book).collect(),
        }
    }

    fn agent(self) -> Agent {
        match self {
            Them::Book(x) => x.agent("weak"),
            Them::Folk(x) => Agent::of("folk", x),
        }
    }

    fn act(&self, view: &View<'_>) -> Action {
        match self {
            Them::Book(x) => x.act(view),
            Them::Folk(x) => x.clone().act(view),
        }
    }

    /// Multiplies each hand's weight by the chance that the player of `seat`, whose turn it is at `s`, does `did` with it.
    fn weigh(&self, s: &State, seat: usize, did: Did, weights: &mut [f64]) {
        match self {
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

/// What everybody but us can hold at `s`, by their own ways: the summed weights by hand.
fn held(s: &State, us: usize, them: &[Option<&Them>]) -> (Vec<Vec<f64>>, u32) {
    let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that is played");
    let mut at = State::new(&config, *s.deal()).expect("the same cards");
    let dead = mask(&s.hole_cards(us)) | mask(s.board());
    let any: Vec<f64> = Starts::get().hands.iter().map(|h| (mask(h) & dead == 0) as u8 as f64).collect();
    let mut all = vec![any.clone(); s.num_players()];
    for m in s.history() {
        let seat = m.seat as usize;
        if let Some(them) = them[seat] {
            them.weigh(&at, seat, Did::of(m.action), &mut all[seat]);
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

/// Who plays on for us.
enum On {
    File(Arc<Council>),
    Council(AsSeated),
}

/// What each of `moves` brings us in chips, in the mean of `n` deals, and one standard error of what it brings more than the first.
fn price(s: &State, us: usize, moves: &[Action], n: u64, seed: u64, them: &[Option<&Them>], on: &On) -> (Vec<f64>, Vec<f64>, u32) {
    let (held, odd) = held(s, us, them);
    let hands = &Starts::get().hands;
    let (mut sums, mut squares) = (vec![0.0; moves.len()], vec![0.0; moves.len()]);
    let mut probs = ActionProbs::new();
    for k in 0..n {
        let seed = mix(seed, k);
        let mut dice = Dice::new(seed);
        let mut deal = *s.deal();
        let used = loop {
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
        let mut used = used;
        deal.board[s.board().len()..].iter_mut().for_each(|c| *c = dice.card(&mut used));
        let dealt = s.with_deal(deal).expect("different cards");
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
    /// The number of the council that plays on, those of `doors` counted behind `all`; one more than the last is the plain file.
    on: usize,
    now: Option<On>,
    them: Vec<Them>,
    session: u64,
    hand: u64,
    out: Arc<Mutex<std::fs::File>>,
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
        self.all.iter_mut().chain(&mut self.doors).for_each(|x| x.begin_session(s));
        (self.session, self.hand) = (s, 0);
        self.them = Them::table(&self.kind, self.players, s);
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().chain(&mut self.doors).for_each(|x| x.begin_hand(v));
        self.now = Some(match self.all.iter().chain(&self.doors).nth(self.on) {
            Some(x) => On::Council(AsSeated::new(Arc::clone(x.council()), Some(x.frozen(v)))),
            None => On::File(Arc::clone(&self.file)),
        });
    }
    fn act(&mut self, v: &View<'_>) -> Action {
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
            let mut each: Vec<Action> = vec![];
            moves.iter().for_each(|m| if !each.contains(m) { each.push(*m) });
            let bb = s.big_blind() as f64;
            let from = std::time::Instant::now();
            let (worth, errors, odd) = if each.len() > 1 {
                let them: Vec<Option<&Them>> = (0..s.num_players()).map(|p| (p != us).then(|| &self.them[v.player_id(p).expect("a session") as usize - 1])).collect();
                let seed = mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64);
                price(&s, us, &each, self.deals, seed, &them, self.now.as_ref().expect("a hand has begun"))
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

/// more_price FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS DEALS LEADS ON OUT THREADS WORDS@DICE...: LEADS and ON are the numbers, from 0, of the council that moves at the table and of the
/// one that plays on in the prices (one more than the last: the plain file). A council that begins with `=` is written out in full behind it, on a FILE that may have a mend (`patch=`): neither FORM nor `trust=` is added.
/// `?` instead of `=`, behind all the others: one that is only asked whether its door is open. Then a row has the file's move behind the councils', and at its end a 1 or a 0 for each such door.
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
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
    let mut councils: Vec<_> = who.iter().map(open).collect();
    let doors = councils.split_off(first_door);
    let to = Arc::new(Mutex::new(std::fs::File::create(out).expect("a file")));
    let (kind_, players, deals, leads, on) = (kind.clone(), players.parse().unwrap(), deals.parse().unwrap(), leads.parse().unwrap(), on.parse().unwrap());
    let us = Agent::new("beside", move || {
        let [all, doors] = [&councils, &doors].map(|x| x.iter().map(|x| Adviser::new(Arc::clone(x))).collect());
        Box::new(Beside { all, doors, file: Arc::clone(&councils[0]), kind: kind_.clone(), players, deals, leads, on, now: None, them: vec![], session: 0, hand: 0, out: Arc::clone(&to) }) as Box<dyn Player>
    });
    let who = |session: u64| -> Vec<Agent> { Them::table(kind, players, session).into_iter().map(Them::agent).collect() };
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
    eprintln!("decisions at which only a door that is asked about was open: {}", MISSED.load(Ordering::Relaxed));
}

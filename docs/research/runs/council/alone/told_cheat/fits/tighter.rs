//! What a tighter line of the told door costs us at tables of weak players: `README.md`, "A tighter line for the told door".
//!
//! One council sits with the line of today and moves. Behind it sits our untold bot's (its door is the second one, which has no line). At every decision at which the
//! first is open it is written how tight a line everybody still in would pass; where its move isn't our file's, the two are played out on the same deals, as in
//! `more_price.rs` of `../../../../rest/more_planning/`, from which this comes, and our file plays on for us: a hand that a line shuts is our file's to the end.
//! Any further councils only check the reading: they carry the tighter lines and have to be open, and to move, exactly as it says.
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Council, Named};
use council::cards::{mask, Starts};
use council::dice::{mix, Dice};
use council::spot::Did;
use exam::open_book::Open;
use lbr::ActionProbs;
use nlhe::{Action, Card, EvalRanker, State};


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

/// What each of `moves` brings us in chips, in the mean of `n` deals, and one standard error of what it brings more than the first.
fn price(s: &State, us: usize, moves: &[Action], n: u64, seed: u64, them: &[Option<&Them>], file: &Council) -> (Vec<f64>, Vec<f64>, u32) {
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
                let action = match them[p] {
                    Some(x) => x.act(&view),
                    None => file.home(&view, &at, &mut probs),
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
    /// The one that moves, our untold one, and the ones that check, with their rates.
    all: Vec<Adviser>,
    check: Vec<f64>,
    kind: String,
    players: u64,
    deals: u64,
    them: Vec<Them>,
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
        self.all.iter_mut().for_each(|x| x.begin_session(s));
        (self.session, self.hand) = (s, 0);
        self.them = Them::table(&self.kind, self.players, s);
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().for_each(|x| x.begin_hand(v));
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
        let s = blueprint::seat::visible_state(v);
        let us = v.seat();
        let file = self.all[0].council().home(v, &s, &mut ActionProbs::new());
        let live = || (0..s.num_players()).filter(|&p| p != us && !s.is_folded(p));
        let need = live().map(|p| needs(&self.all[0], v, p, self.hand)).fold(0.0, f64::max);
        let (open, other) = (self.all[0].judged(), self.all[1].judged());
        for ((x, a), rate) in self.all[2..].iter().zip(&rest[1..]).zip(&self.check) {
            let says = open && (other || need <= *rate);
            assert!(x.judged() == says && *a == if says { first } else { file }, "10 + {rate}: open {} and {}, the reading {says} and {}, today's {}; evening {} hand {}", x.judged(), word(a), word(&file), word(&first), self.session, self.hand);
        }
        assert!(open || !other && first == file, "today's door is shut and our untold one isn't, or it moves: evening {} hand {}", self.session, self.hand);
        if open {
            let from = std::time::Instant::now();
            let (worth, error, odd) = if first != file {
                let them: Vec<Option<&Them>> = (0..s.num_players()).map(|p| (p != us).then(|| &self.them[v.player_id(p).expect("a session") as usize - 1])).collect();
                let seed = mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64);
                let (worth, errors, odd) = price(&s, us, &[file, first], self.deals, seed, &them, self.all[0].council());
                (worth[1] - worth[0], errors[1], odd)
            } else {
                (0.0, 0.0, 0)
            };
            let bb = s.big_blind() as f64;
            writeln!(
                self.out.lock().unwrap(),
                "{},{},{},{},{odd},{},{},{:.4},{:.4},{},{need:.4},{took:.1},{:.1}",
                self.session, self.hand, s.board().len(), live().count(), word(&first), word(&file), worth / bb, error / bb, other as u8, from.elapsed().as_secs_f64() * 1e3
            )
            .unwrap();
        }
        first
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().for_each(|x| x.end_hand(v));
        self.hand += 1;
    }
}

/// tighter FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS DEALS OUT THREADS TODAY UNTOLD [RATE=COUNCIL...]: the councils by their words, without the file. OUT.csv: a row for each decision at which today's door is
/// open (evening, hand, cards on the board, others in, odd, its move, our file's, what it is worth more in blinds, one error, whether the untold one is open too, the rate that everybody in passes, ms, ms of the price);
/// OUT-starts.csv: a row a hand (evening, hand, and for each player the number, the rate, whether today's door is open to them).
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let ([file, kind, players, seed, first, sessions, hands, deals, out, threads], who) = a.split_first_chunk().expect("ten words and the councils");
    let open = |x: &str| Arc::new(Named::open_on_trial(&format!("{file}&{x}")).unwrap_or_else(|e| panic!("{x}: {e}")));
    let (check, words): (Vec<f64>, Vec<&str>) = who[2..].iter().map(|x| x.split_once('=').map(|(rate, x)| (rate.parse::<f64>().expect("a rate"), x)).expect("RATE=COUNCIL")).unzip();
    let councils: Vec<_> = who[..2].iter().map(|x| x.as_str()).chain(words).map(open).collect();
    let to = |end: &str| Arc::new(Mutex::new(std::fs::File::create(format!("{out}{end}.csv")).expect("a file")));
    let (rows, starts) = (to(""), to("-starts"));
    let (kind_, players, deals) = (kind.clone(), players.parse().unwrap(), deals.parse().unwrap());
    let us = Agent::new("beside", move || {
        let all = councils.iter().map(|x| Adviser::new(Arc::clone(x))).collect();
        Box::new(Beside { all, check: check.clone(), kind: kind_.clone(), players, deals, them: vec![], session: 0, hand: 0, out: Arc::clone(&rows), starts: Arc::clone(&starts) }) as Box<dyn Player>
    });
    let who = |session: u64| -> Vec<Agent> { Them::table(kind, players, session).into_iter().map(Them::agent).collect() };
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
}

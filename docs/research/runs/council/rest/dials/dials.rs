//! Many small dials of one council behind one chair, for the price of one: `README.md` beside this.
//!
//! The base bot leads through the evening. At every decision at which its door is open, or that of a form with another door, the play-outs are made once, by the base bot's council
//! ([`council::fixed::dials`]), and each form picks its move from them. Every different move is then priced once, on deals of its own, against the very players at the table: the ruler
//! is that of `../more_planning/more_price.rs`, to the letter.
//!
//! dials FILE TABLE PLAYERS SEED FIRST SESSIONS HANDS DEALS OUT THREADS BASE ON FORM...
//! TABLE: `formula|amateur|learned|folk|gut`. FILE, BASE: a council's name, parted where its words begin (`more_price`, `=`). ON: the whole words of the council that plays on for
//! everybody in the prices. FORM: words that take the place of the base bot's, with `&` between them: `margin=`, `hedge=` and `say=G:2` (kind G counts twice in the average; several
//! with `+`) turn the play-outs; any other word is about the door, and such a form keeps notes and accounts of its own. `own:WORDS`: the same form asked by itself, with play-outs of its
//! own, as it would play at the table: the check. The base bot is form 0.
//!
//! A row: evening, hand, cards on the board, players still in, odd ranges, a 1 or 0 for each door, ms for the notes, the play-outs, the prices, then the different moves, what each
//! is worth more than the base bot's in big blinds, one standard error of that over the deals, and by form a letter for its move.
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Council, Trial};
use council::dice::mix;
use council::fixed::dials::Dial;
use council::models::Kind;
use council::seated::AsSeated;
use nlhe::Action;

#[allow(dead_code)]
#[path = "../more_planning/more_price.rs"]
mod more_price;
use more_price::{different, price, word, On, Table};

/// A form: whose door it goes through, and which of the dials it has; or a council of its own.
#[derive(Clone, Copy, Debug)]
enum Form {
    Shared { door: usize, dial: usize },
    Own(usize),
}

/// What sits behind the chair.
struct Seats {
    /// The base bot first, then one for each other door. None of them changes a move: they only say whether they are open.
    doors: Vec<Arc<Council>>,
    dials: Vec<Dial>,
    own: Vec<Arc<Council>>,
    forms: Vec<Form>,
    on: Arc<Council>,
}

/// `words` with those of `other` in the place of the ones that mean the same.
fn with(words: &str, other: &[&str]) -> String {
    let key = |x: &str| x.split('=').next().unwrap_or_default().to_string();
    let kept = words.split('&').filter(|x| other.iter().all(|y| key(x) != key(y)));
    kept.chain(other.iter().copied()).collect::<Vec<_>>().join("&")
}

impl Seats {
    fn new(base: &str, on: &str, forms: &[String], open: &dyn Fn(&str) -> Council) -> Seats {
        let quiet = |words: &[&str]| Arc::new(open(&with(&with(base, words), &["moves=off"])));
        let (mut doors, mut keys) = (vec![quiet(&[])], vec![String::new()]);
        let usual = doors[0].dial();
        let (mut dials, mut own, mut all) = (vec![usual], vec![], vec![Form::Shared { door: 0, dial: 0 }]);
        for form in forms {
            if let Some(words) = form.strip_prefix("own:") {
                let words: Vec<&str> = words.split('&').filter(|x| !x.is_empty()).collect();
                own.push(Arc::new(open(&with(base, &words))));
                all.push(Form::Own(own.len() - 1));
                continue;
            }
            let (mut dial, mut door) = (usual, vec![]);
            for x in form.split('&').filter(|x| !x.is_empty()) {
                let number = |x: &str| x.parse::<f64>().unwrap_or_else(|_| panic!("{form}: no number"));
                match x.split_once('=').unwrap_or_else(|| panic!("{form}: no word")) {
                    ("margin", x) => dial.margin = number(x),
                    ("hedge", x) => dial.hedge = number(x),
                    ("say", x) => x.split('+').for_each(|x| {
                        let (kind, times) = x.split_once(':').expect("say=G:2");
                        let kind = kind.chars().next().and_then(Kind::of_letter).and_then(|k| doors[0].place_of(k)).expect("a kind of the council's");
                        dial.say[kind] = number(times).ln();
                    }),
                    _ => door.push(x),
                }
            }
            let key = door.join("&");
            let door = keys.iter().position(|x| *x == key).unwrap_or_else(|| {
                doors.push(quiet(&door));
                keys.push(key);
                doors.len() - 1
            });
            let dial = dials.iter().position(|x| *x == dial).unwrap_or_else(|| {
                dials.push(dial);
                dials.len() - 1
            });
            all.push(Form::Shared { door, dial });
        }
        Seats { doors, dials, own, forms: all, on: Arc::new(open(on)) }
    }
}

struct Chair {
    seats: Arc<Seats>,
    doors: Vec<Adviser>,
    own: Vec<Adviser>,
    now: Option<On>,
    kind: String,
    players: u64,
    deals: u64,
    them: Table,
    session: u64,
    hand: u64,
    out: Arc<Mutex<std::fs::File>>,
}

impl Chair {
    fn all(&mut self) -> impl Iterator<Item = &mut Adviser> {
        self.doors.iter_mut().chain(&mut self.own)
    }
}

impl Player for Chair {
    fn begin_session(&mut self, s: u64) {
        self.all().for_each(|x| x.begin_session(s));
        (self.session, self.hand) = (s, 0);
        self.them = Table::new(&self.kind, self.players, s);
    }

    fn begin_hand(&mut self, v: &View<'_>) {
        self.all().for_each(|x| x.begin_hand(v));
        self.now = Some(On::Council(AsSeated::new(Arc::clone(&self.seats.on), Some(self.doors[0].frozen(v)))));
    }

    fn act(&mut self, v: &View<'_>) -> Action {
        let from = Instant::now();
        let looks: Vec<(Action, bool)> = self.doors.iter_mut().map(|x| x.looks(v)).collect();
        let home = looks[0].0;
        let notes = from.elapsed();
        let own: Vec<Action> = self.own.iter_mut().map(|x| x.act(v)).collect();
        if !looks.iter().any(|x| x.1) {
            assert!(own.iter().all(|x| *x == home) || self.own.iter().any(|x| x.judged()), "a shut council plays the file's move");
            return home;
        }
        let from = Instant::now();
        let picks = self.doors[0].picks(v, home, &self.seats.dials);
        let thought = from.elapsed();
        let say = |form: &Form| match *form {
            Form::Shared { door, dial } if looks[door].1 => picks[dial],
            Form::Shared { .. } => home,
            Form::Own(k) => own[k],
        };
        let moves: Vec<Action> = self.seats.forms.iter().map(say).collect();
        let (s, us, each) = (blueprint::seat::visible_state(v), v.seat(), different(moves.iter()));
        let from = Instant::now();
        let (worth, errors, odd) = if each.len() > 1 {
            let asked = self.them.asked(v);
            let them: Vec<_> = asked.iter().map(Option::as_ref).collect();
            let seed = mix(mix(mix(self.players, self.session), self.hand), s.history().len() as u64);
            price(&s, us, &each, self.deals, seed, &them, self.now.as_ref().expect("a hand has begun"))
        } else {
            (vec![0.0], vec![0.0], 0)
        };
        let (priced, bb) = (from.elapsed(), s.big_blind() as f64);
        let ms = |x: std::time::Duration| format!("{:.1}", x.as_secs_f64() * 1e3);
        let join = |x: &mut dyn Iterator<Item = String>| x.collect::<Vec<_>>().join("|");
        let row = [
            self.session.to_string(),
            self.hand.to_string(),
            s.board().len().to_string(),
            (0..s.num_players()).filter(|&p| !s.is_folded(p)).count().to_string(),
            odd.to_string(),
            looks.iter().map(|x| if x.1 { '1' } else { '0' }).collect(),
            ms(notes),
            ms(thought),
            ms(priced),
            join(&mut each.iter().map(word)),
            join(&mut worth.iter().map(|x| format!("{:.4}", (x - worth[0]) / bb))),
            join(&mut errors.iter().map(|x| format!("{:.4}", x / bb))),
            moves.iter().map(|m| (b'a' + each.iter().position(|x| x == m).expect("it is there") as u8) as char).collect(),
        ];
        use std::io::Write;
        writeln!(self.out.lock().unwrap(), "{}", row.join(",")).expect("a row");
        moves[0]
    }

    fn end_hand(&mut self, v: &View<'_>) {
        self.all().for_each(|x| x.end_hand(v));
        self.hand += 1;
    }
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let ([file, kind, players, seed, first, sessions, hands, deals, out, threads, base, on], forms) = a.split_first_chunk().expect("twelve words and the forms");
    let open = |words: &str| {
        let (trial, others) = Trial::split(words).unwrap_or_else(|e| panic!("{words}: {e}"));
        let council = search::agents::council_named(&format!("council:{file}&{others}"), 0).expect("a council").unwrap_or_else(|e| panic!("{e}"));
        Arc::into_inner(council).expect("nobody else holds it").on_trial(trial)
    };
    let seats = Arc::new(Seats::new(base, on, forms, &open));
    let mut to = std::fs::File::create(out).expect("a file");
    std::io::Write::write_all(&mut to, format!("# base {}\n", forms.join(" ")).as_bytes()).expect("the forms");
    let (to, kind_, players, deals) = (Arc::new(Mutex::new(to)), kind.clone(), players.parse().unwrap(), deals.parse().unwrap());
    let us = Agent::new("dials", move || {
        let sit = |x: &Vec<Arc<Council>>| x.iter().map(|x| Adviser::new(Arc::clone(x))).collect();
        Box::new(Chair { doors: sit(&seats.doors), own: sit(&seats.own), seats: Arc::clone(&seats), now: None, kind: kind_.clone(), players, deals, them: Table::new("gut", 0, 0), session: 0, hand: 0, out: Arc::clone(&to) }) as Box<dyn Player>
    });
    let who = |session: u64| -> Vec<Agent> { Table::new(kind, players, session).agents() };
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
}

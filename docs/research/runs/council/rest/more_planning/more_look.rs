//! Several councils behind one chair, all with the same notes: which move does each of them choose at the same decision? A line for every decision at which all of them were open.
use std::io::Write;
use std::sync::{Arc, Mutex};

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Named};
use lbr::{ActionProbs, PublicState, Strategy};
use lbr6::player::Shared;
use nlhe::{Action, Card};

struct File(Arc<council::agent::Council>);
impl Strategy for File {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.file().action_probs(public, hole, out)
    }
}

const FORM: &str = "home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02";
/// By number: the words and the dice. The fourth one moves at the table. Others by the variable WHO, as `ahead=12:2@1 deals=2&ahead=12:2@1`.
const WHO: &str = "@1 @2 @3 ahead=12:2@1 ahead=12:2@2 ahead=24:2@1 ahead=12:4@1 ahead=24:4@1 ahead=24:4@2";

struct Beside {
    all: Vec<Adviser>,
    session: u64,
    hand: u32,
    out: Arc<Mutex<std::fs::File>>,
}

fn word(a: &Action) -> String {
    match a {
        Action::Fold => "f".into(),
        Action::Check => "k".into(),
        Action::Call => "c".into(),
        other => format!("{other:?}").replace([' ', ','], ""),
    }
}

impl Player for Beside {
    fn begin_session(&mut self, s: u64) {
        self.all.iter_mut().for_each(|x| x.begin_session(s));
        (self.session, self.hand) = (s, 0);
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().for_each(|x| x.begin_hand(v));
    }
    fn act(&mut self, v: &View<'_>) -> Action {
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
        let state = blueprint::seat::visible_state(v);
        if self.all.iter().all(|x| x.judged()) {
            let moves: Vec<String> = moves.iter().map(word).collect();
            let took: Vec<String> = took.iter().map(|x| format!("{x:.1}")).collect();
            writeln!(self.out.lock().unwrap(), "{},{},{},{},{}", self.session, self.hand, state.board().len(), moves.join(","), took.join(",")).unwrap();
        }
        moves[3]
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.all.iter_mut().for_each(|x| x.end_hand(v));
        self.hand += 1;
    }
}

/// more_look FILE STRANGER TABLE PLAYERS SEED FIRST SESSIONS HANDS OUT [THREADS]. TABLE: formula:5, or mixed as formula:2 (the rest are strangers), or folk:5, gut:5.
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [file, stranger, table, players, seed, first, sessions, hands, out, threads] = &a[..] else { panic!("ten words") };
    let open = |name: &str| Arc::new(Named::open_on_trial(name).unwrap_or_else(|e| panic!("{e}")));
    let who = std::env::var("WHO").unwrap_or(WHO.into());
    let name = |x: &str| {
        let (words, salt) = x.split_once('@').expect("WORDS@DICE");
        let trust = if words.contains("ahead=") { "&trust=10:0.15" } else { "" };
        format!("{file}&salt={salt}&{FORM}{}{words}{trust}", if words.is_empty() { "" } else { "&" })
    };
    let councils: Vec<_> = who.split(' ').map(|x| open(&name(x))).collect();
    let to = Arc::new(Mutex::new(std::fs::File::create(out).expect("a file")));
    let us = Agent::new("beside", move || {
        Box::new(Beside { all: councils.iter().map(|x| Adviser::new(Arc::clone(x))).collect(), session: 0, hand: 0, out: Arc::clone(&to) }) as Box<dyn Player>
    });
    let strong: Shared = Arc::new(File(open(&format!("{stranger}&kinds=none&notes=off&gate=off"))));
    let strong = lbr6::agent::strategy_agent("stranger", strong);
    let (kind, weak) = table.split_once(':').unwrap();
    let (weak, players): (usize, u64) = (weak.parse().unwrap(), players.parse().unwrap());
    let who = |session: u64| -> Vec<Agent> {
        let mut all: Vec<Agent> = match kind {
            "folk" => folk::persons(players, session, 5).expect("an open seed").into_iter().map(|x| Agent::of("folk", x)).collect(),
            "gut" => (0..5).map(|seat| Agent::of("gut", gut::Gut::new(gut::tables::traits(players, session, seat)))).collect(),
            kind => exam::table(exam::Kind::named(kind).expect("a kind"), players, session).expect("a tuning seed"),
        };
        all.truncate(weak);
        all.resize(5, strong.clone());
        all
    };
    let config = SessionConfig { hands: hands.parse().unwrap(), threads: threads.parse().unwrap(), first: first.parse().unwrap(), ..SessionConfig::new(seed.parse().unwrap(), sessions.parse().unwrap()) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
}

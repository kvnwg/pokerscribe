//! Council and river search together: is search on the river worth more if it takes the other player's hands from the council's models of weaker players
//! than if it reads them by our own file with a blind share? A JSON line for every table number
//! (`docs/research/runs/council_river/README.md`).
//!
//! ```text
//! council_river --over OVER_NAME --council COUNCIL_NAME --table learned|formula|amateur|gut|folk|same --seed N
//!       [--players SEED] [--first 0] [--count 1] [--hands 300] [--threads 4] [--mixes equal,posterior,equal+0.2]
//!       [--guesses 35:OVER_NAME] [--forms known:OVER_NAME,raises:OVER_NAME]
//! ```
//!
//! The plain file sits in the seat for the hands of one table number, and a council behind its chair keeps its notes and accounts. Every river of two that
//! the seat reaches is worked out over all hands of both (`search::quality::rest`), every way to play on the same river, so no card's luck is in a
//! difference. "Open" is the council's own word at each decision: surely unlike us, and the account covers the price.
//!
//! `--table same`: five of the file itself, asked for their chances. `--table gut` and `folk`: people with moods (`engine/crates/gut`, whose strategies nobody
//! opens, and `engine/crates/folk`, tuning seeds only). Their moods last from hand to hand. Within a hand every decision is made by a copy as it was when the
//! hand began, so the one who is asked about his cards is the very one who plays (the folk say their chances themselves); `moods` in a row says how often somebody who goes on thinking
//! through the hand would have done the same. `--mixes`: how the hands of the kinds of models are put together, `equal`, `posterior`, with
//! `+X` a blind share ([`Mix`]).
//!
//! `--guesses`: other searchers beside the mixes, each under the council as today's is, `council+NAME`: they are the last ways of a row.
//!
//! `--forms`: another question on the same rivers, what search costs or wins under the council, without the true hands and the models' ones. The other forms
//! of search that are named here sit under the council as today's does, and each once more so that it rests wherever the council is open.

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use arena::{mix, Agent, Player, View};
use council::agent::{Adviser, Council, Known};
use exam::truth::{reach, said, Says, Shared, Weak, HERO};
use exam::Kind;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, EvalRanker, Rng, State, Street};
use rayon::prelude::*;
use search::council_river::{told, Chair, Mix, Way};
use search::over::Over;
use search::quality::rest::{Asked, Hands, Moves, Rest};
use search::table::RoundRoot;
use serde_json::{json, Value};

/// The five others of a session.
#[derive(Clone, Copy, PartialEq)]
enum Who {
    /// Five of the file itself.
    Same,
    Exam(Kind),
    Gut,
    Folk,
}

impl Who {
    fn named(name: &str) -> Option<Who> {
        match name {
            "same" => Some(Who::Same),
            "gut" => Some(Who::Gut),
            "folk" => Some(Who::Folk),
            kind => Kind::named(kind).map(Who::Exam),
        }
    }

    fn moody(self) -> bool {
        matches!(self, Who::Gut | Who::Folk)
    }

    /// Those with moods, for one session.
    fn sit(self, players: u64, number: u64) -> Result<Vec<Box<dyn Sits>>, String> {
        fn keeps<P: Player + Clone + Sync + 'static>(p: P, says: fn(&P) -> Option<Says>) -> Box<dyn Sits> {
            Box::new(Keeps { through: p.clone(), keeps: p, says })
        }
        fn folk(p: &folk::Person) -> Option<Says> {
            let p = p.clone();
            Some(Arc::new(move |view: &View<'_>| p.says(view)))
        }
        Ok(match self {
            Who::Gut => (0..5).map(|seat| keeps(gut::Gut::new(gut::tables::traits(players, number, seat)), |_| None)).collect(),
            Who::Folk => folk::persons(players, number, 5)?.into_iter().map(|p| keeps(p, folk)).collect(),
            _ => vec![],
        })
    }
}

/// Somebody with moods in a chair for a session.
trait Sits {
    fn begin_session(&mut self, session: u64);
    fn begin_hand(&mut self, view: &View<'_>);
    fn end_hand(&mut self, view: &View<'_>);
    /// The player as it was when the hand began.
    fn now(&self) -> Agent;
    /// The chances of that player, if it can say them.
    fn says(&self) -> Option<Says>;
    /// What it would do here if it had thought through the hand from its beginning.
    fn through(&mut self, view: &View<'_>) -> Action;
}

struct Keeps<P> {
    keeps: P,
    through: P,
    says: fn(&P) -> Option<Says>,
}

impl<P: Player + Clone + Sync + 'static> Sits for Keeps<P> {
    fn begin_session(&mut self, session: u64) {
        self.keeps.begin_session(session);
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.keeps.begin_hand(view);
        self.through = self.keeps.clone();
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.keeps.end_hand(view);
    }

    fn now(&self) -> Agent {
        Agent::of("now", self.keeps.clone())
    }

    fn says(&self) -> Option<Says> {
        (self.says)(&self.keeps)
    }

    fn through(&mut self, view: &View<'_>) -> Action {
        self.through.act(view)
    }
}

const IDS: [u32; 6] = [0, 1, 2, 3, 4, 5];
/// How often a weak player is asked with each hand.
const DRAWS: u64 = 64;
/// Lines rarer than this are played on by the file ([`Rest::rare`]), as in `exam::truth`.
const RARE: f64 = 0.002;

type Searcher = Over<dyn Strategy + Send + Sync>;

/// How far two sets of chances are apart: 0 the same, 1 no hand in common.
fn apart(a: &[f64], b: &[f64]) -> f64 {
    let (x, y): (f64, f64) = (a.iter().sum(), b.iter().sum());
    0.5 * a.iter().zip(b).map(|(a, b)| (a / x - b / y).abs()).sum::<f64>()
}

struct Job {
    over: Arc<Searcher>,
    council: Arc<Council>,
    who: Who,
    players: u64,
    seed: u64,
    hands: u64,
    mixes: Vec<Mix>,
    /// Their names.
    names: Vec<String>,
    /// Other forms of search, with their names: the other question.
    forms: Vec<(String, Arc<Searcher>)>,
    /// Other searchers beside the mixes, with their names.
    guesses: Vec<(String, Arc<Searcher>)>,
}

impl Job {
    fn row(&self, number: u64) -> Result<Value, String> {
        let from = Instant::now();
        let file = self.over.base();
        let mut sitting = self.who.sit(self.players, number)?;
        sitting.iter_mut().for_each(|x| x.begin_session(number));
        let mut moods = [0; 2];
        let mut agents: Vec<Agent> = match self.who {
            Who::Exam(kind) => exam::tables::table(kind, self.players, number)?,
            Who::Same => vec![search::play::strategy_agent("same", Arc::clone(file)); 5],
            Who::Gut | Who::Folk => vec![],
        };
        let mut players: Vec<Box<dyn Player>> = agents.iter().map(Agent::player).collect();
        let mut adviser = Adviser::new(Arc::clone(&self.council));
        adviser.begin_session(number);
        let (mut rivers, mut failed) = (vec![], 0);
        for deal in number * self.hands..(number + 1) * self.hands {
            let table = Config::new(&[10_000; 6], 50, 100, 0, deal as usize % 6).expect("a table");
            // The deals and dice of `exam::truth`, so that the two can be held against each other on the same rivers.
            let own = mix(mix(self.seed, 0x6465_616c), deal);
            let mut state = State::from_seed(&table, own);
            let mut draws = Rng::new(mix(own, 1));
            let sees = |seat: usize| mix(own, 2 + seat as u64);
            adviser.begin_hand(&View::new(&state, HERO, own).with_ids(&IDS));
            if self.who.moody() {
                sitting.iter_mut().enumerate().for_each(|(k, x)| x.begin_hand(&View::new(&state, k + 1, sees(k + 1)).with_ids(&IDS)));
                agents = sitting.iter().map(|x| x.now()).collect();
            }
            let mut looked = false;
            while let Some(seat) = state.current_player() {
                if state.street() == Street::River && !looked && !state.is_folded(HERO) {
                    looked = true;
                    let two = RoundRoot::at(&PublicState::new(&state), Street::River).and_then(|r| r.heads_up());
                    if let Some(two) = two.filter(|x| x.contains(&HERO)) {
                        let other = two[(two[0] == HERO) as usize];
                        let says = sitting.get(other - 1).and_then(|x| x.says());
                        match self.river(file, &state, (other, &agents[other - 1], says), &adviser, deal) {
                            Some(river) => rivers.push(river),
                            None => failed += 1,
                        }
                    }
                }
                let action = if seat == HERO {
                    let view = View::new(&state, seat, sees(seat)).with_ids(&IDS);
                    // What it finds here counts for its accounts; the file plays.
                    adviser.chances(&view);
                    let mut probs = ActionProbs::new();
                    file.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
                    let u = (draws.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
                    probs.sample(u).expect("a play")
                } else {
                    let view = View::new(&state, seat, sees(seat)).with_ids(&IDS);
                    let action = if self.who.moody() { agents[seat - 1].player().act(&view) } else { players[seat - 1].act(&view) };
                    if self.who.moody() {
                        moods[0] += 1;
                        moods[1] += (sitting[seat - 1].through(&view) == action) as u64;
                    }
                    if state.clone().apply(action).is_ok() { action } else { view.check_or_fold() }
                };
                state.apply(action).expect("a legal move");
            }
            let net = state.payouts(&EvalRanker).expect("the hand is over");
            adviser.end_hand(&View::finished(&state, HERO, own, net[HERO]).with_ids(&IDS));
            sitting.iter_mut().enumerate().for_each(|(k, x)| x.end_hand(&View::finished(&state, k + 1, sees(k + 1), net[k + 1]).with_ids(&IDS)));
        }
        let mut row = json!({"number": number, "hands": self.hands, "failed": failed, "seconds": short(from.elapsed().as_secs_f64()), "ways": self.ways(), "rivers": rivers});
        if self.who.moody() {
            row["moods"] = json!(moods);
        }
        Ok(row)
    }

    /// The ways to play a river, in the order of its `values`. `X-open`: search with these hands where the council is open, today's search elsewhere;
    /// `council+X`: the same with the council's own moves on top; `X` alone: everywhere. A guess of [`Job::guesses`] is that searcher everywhere, under the council. With `--forms`: `council+FORM`, and `council+rest+FORM`, the same but
    /// with the file wherever the council is open.
    fn ways(&self) -> Vec<String> {
        if !self.forms.is_empty() {
            let names = || std::iter::once("guess").chain(self.forms.iter().map(|x| x.0.as_str()));
            let mut all = vec!["file".to_string(), "council".into()];
            all.extend(names().map(String::from));
            all.extend(names().flat_map(|x| [format!("council+{x}"), format!("council+rest+{x}")]));
            return all;
        }
        let told: Vec<String> = std::iter::once("truth".to_string()).chain(self.names.iter().cloned()).collect();
        let mut all = vec!["file".to_string(), "guess".into()];
        all.extend(told.iter().cloned());
        all.extend(["council".into(), "council+guess".into()]);
        all.extend(told.iter().flat_map(|x| [format!("council+{x}"), format!("{x}-open")]));
        all.extend(self.guesses.iter().map(|x| format!("council+{}", x.0)));
        all
    }

    fn river(&self, file: &Shared, start: &State, (other, agent, says): (usize, &Agent, Option<Says>), adviser: &Adviser, deal: u64) -> Option<Value> {
        let from = Instant::now();
        let hands = Hands::on(start.board());
        let (mine, _) = said(start, HERO, &hands, file);
        // The hands that search is told and those it is scored on come from two sets of draws.
        let asked = |set: u64| match &says {
            Some(says) => Weak::says(agent.clone(), Arc::clone(says)),
            None => (if self.who.moody() { Weak::moody } else { Weak::new })(agent.clone(), DRAWS, mix(mix(self.seed, 0x7472_7574 + set), deal)),
        };
        let (first, real) = (asked(0), asked(1));
        let of = |w: &Weak| match self.who {
            Who::Same => said(start, other, &hands, file),
            _ => reach(start, other, &hands, &|before, action, now| w.chances(before, action, &hands.list, now)),
        };
        let (theirs, b) = of(&real);
        let (n, button) = (start.num_players(), start.button());
        let known: Known = std::array::from_fn(|k| if k < n { adviser.notes().get(&IDS[(k + button) % n]) } else { None });
        let chair = Chair::new(&self.council, known, &**file);
        fn way<'a>(chair: &'a Chair<'a>, council: bool, open: &'a dyn Moves, shut: &'a dyn Moves) -> Way<'a> {
            Way { chair, council, open, shut }
        }
        let plain = Asked(&**file);
        let them: &dyn Moves = if self.who == Who::Same { &plain } else { &real };
        if !self.forms.is_empty() {
            let searchers: Vec<Searcher> = std::iter::once(&self.over).chain(self.forms.iter().map(|x| &x.1)).map(|x| x.beside(None)).collect();
            // In the order of [`Job::ways`].
            let mut ways = vec![way(&chair, true, &plain, &plain)];
            ways.extend(searchers.iter().flat_map(|x| [way(&chair, true, x, x), way(&chair, true, &plain, x)]));
            let mut all: Vec<&dyn Moves> = vec![&plain, &ways[0]];
            all.extend(searchers.iter().map(|x| x as &dyn Moves));
            all.extend(ways[1..].iter().map(|x| x as &dyn Moves));
            let worked = Rest { hands: &hands, me: HERO, ways: &all, them, pairs: &[], rare: RARE }.work(start, &mine, &theirs)?;
            let [asked, open] = chair.asked();
            let values: Vec<f64> = worked.values.iter().map(|&x| short(x)).collect();
            return Some(json!({"deal": deal, "pot": start.pot(), "values": values, "asked": asked, "open": open, "seconds": short(from.elapsed().as_secs_f64())}));
        }
        let (theirs_told, a) = of(&first);
        let reading = chair.reads(start, HERO, other);
        let given = |theirs: &[f64]| told(&self.over, n, &hands.list, [(HERO, &mine), (other, theirs)]);
        let models: Vec<Vec<f64>> = self.mixes.iter().map(|m| m.weights(&reading, &hands.list)).collect();
        let (guess, truth) = (self.over.beside(None), given(&theirs_told));
        let others: Vec<Searcher> = self.guesses.iter().map(|x| x.1.beside(None)).collect();
        let by_models: Vec<Searcher> = models.iter().map(|w| given(w)).collect();
        // In the order of [`Job::ways`].
        let mut ways = vec![way(&chair, true, &plain, &plain), way(&chair, true, &guess, &guess)];
        for m in std::iter::once(&truth).chain(&by_models) {
            ways.extend([true, false].map(|council| way(&chair, council, m, &guess)));
        }
        ways.extend(others.iter().map(|x| way(&chair, true, x, x)));
        let mut all: Vec<&dyn Moves> = vec![&plain, &guess, &truth];
        all.extend(by_models.iter().map(|m| m as &dyn Moves));
        all.extend(ways.iter().map(|w| w as &dyn Moves));
        let worked = Rest { hands: &hands, me: HERO, ways: &all, them, pairs: &[], rare: RARE }.work(start, &mine, &theirs)?;
        let (by_file, _) = said(start, other, &hands, file);
        let [asked, open] = chair.asked();
        Some(json!({
            "deal": deal, "pot": start.pot(), "values": worked.values.iter().map(|&x| short(x)).collect::<Vec<_>>(),
            "asked": asked, "open": open,
            // How far the guess (without its blind share) and each mix are from the true hands.
            "apart": std::iter::once(&by_file).chain(&models).map(|w| short(apart(w, &theirs))).collect::<Vec<_>>(),
            "likely": reading.likely.iter().map(|&x| short(x)).collect::<Vec<_>>(), "odds": reading.odds.iter().map(|&x| short(x)).collect::<Vec<_>>(),
            "silent": a + b, "seconds": short(from.elapsed().as_secs_f64()),
        }))
    }
}

fn short(x: f64) -> f64 {
    (x * 1e4).round() / 1e4
}

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: Option<u64>| match args.get(key) {
        Some(x) => x.parse::<u64>().map_err(|_| format!("{key}: a number")),
        None => usual.ok_or(format!("{key} is missing")),
    };
    let (over, _) = search::agents::over_reader(need("--over")?).ok_or("--over: not a searcher's name")??;
    let council = search::agents::council_named(need("--council")?, 0).ok_or("--council: not a council's name")??;
    let who = need("--table")?;
    let who = Who::named(who).ok_or(format!("no kind is called {who}"))?;
    let theirs = match who {
        Who::Gut => 1_317_350,
        Who::Folk => 1_317_849,
        _ => 1_316_671,
    };
    let names: Vec<String> = args.get("--mixes").unwrap_or(&"equal").split(',').map(String::from).collect();
    let mixes = names.iter().map(|x| Mix::parse(x)).collect::<Result<Vec<_>, _>>()?;
    let (seed, first, count) = (number("--seed", None)?, number("--first", Some(0))?, number("--count", Some(1))?);
    let named = |key: &str| args.get(key).map_or(vec![], |x| x.split(',').collect::<Vec<_>>());
    let form = |x: &str| -> Result<(String, Arc<Searcher>), String> {
        let (name, over) = x.split_once(':').ok_or(format!("{x}: NAME:OVER_NAME"))?;
        Ok((name.to_string(), search::agents::over_reader(over).ok_or(format!("{over}: not a searcher's name"))??.0))
    };
    let forms = named("--forms").into_iter().map(form).collect::<Result<Vec<_>, _>>()?;
    let guesses = named("--guesses").into_iter().map(form).collect::<Result<Vec<_>, _>>()?;
    let job = Job { over, council, who, players: number("--players", Some(theirs))?, seed, hands: number("--hands", Some(300))?, mixes, names, forms, guesses };
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", Some(4))? as usize).build().map_err(|e| e.to_string())?;
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            println!("{}", job.row(n)?);
            Ok(())
        })
    })
}

//! The outside bot as a strategy an attacker can read (LBR6, `crates/lbr6`).
//!
//! LBR6 asks an opponent what it would do with every hand it may hold, about 1,200 at a time. The
//! outside bot answers for one hand a question. [`Asked`] puts the two together: each hand is asked
//! once in every public situation (the betting, the board, the stacks), the answers are kept, and
//! LBR6 gets the chances from them.
//!
//! - **The same question as the seat's.** It comes from [`request`] too, so the bot is told what a
//!   seat holding that hand would see and nothing else. [`check`] plays hands and compares the
//!   chances of both, decision by decision.
//! - **`suits=on`: one question for hands that differ only in the names of suits.** Before the flop
//!   that is 169 questions instead of 1,326. It is right only if the bot treats suits alike, so
//!   it is off unless asked for, and [`check`] tests that too.
//! - **Nothing is repaired quietly.** An answer that can't be used is counted with an example
//!   ([`Counts`]) and stands for a check, or a fold, as the arena would play it.

use std::collections::HashMap;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{run_match, Agent, MatchConfig, Player, View};
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{card_string, Action, Card, LegalActions, Street};
use serde_json::{json, Value};

use crate::{http, request, Counts, Outside, Settings, TIMEOUT};

/// Answers kept before the older half of them goes, before the flop and after it: some 100 bytes each.
const KEEP: usize = 2_000_000;

/// Connections one thread asks on at the same time.
const CONNECTIONS: usize = 8;

type Chances = Arc<[(Action, f64)]>;

/// One public situation.
struct Spot {
    /// The question before and after the two cards.
    around: (String, String),
    legal: LegalActions,
    /// By [`combo_index`]: the hand that is asked for it.
    asked_as: Vec<u16>,
    /// By the hand that was asked.
    answers: Mutex<HashMap<u16, Chances>>,
}

/// Situations by their question, in two halves: when the young half is full, the old one goes.
#[derive(Default)]
struct Kept {
    young: HashMap<String, Arc<Spot>>,
    old: HashMap<String, Arc<Spot>>,
    /// Answers in the young half.
    size: usize,
}

/// The outside bot, read as a strategy (module docs).
pub struct Asked {
    settings: Settings,
    suits: bool,
    clients: Mutex<Vec<Vec<http::Client>>>,
    made: AtomicUsize,
    /// Before the flop, where the same situations come again and again, and after it.
    kept: [Mutex<Kept>; 2],
    counts: Arc<Mutex<Counts>>,
}

/// `127.0.0.1:PORT[-LAST_PORT][?suits=on|off]`.
pub fn parse(text: &str) -> Result<(Settings, bool), String> {
    let (at, suits) = match text.split_once('?') {
        Some((at, "suits=on")) => (at, true),
        Some((at, "suits=off")) => (at, false),
        Some((_, o)) => return Err(format!("unknown option {o:?}: suits=on or suits=off")),
        None => (text, false),
    };
    Ok((Settings::parse(at)?, suits))
}

/// Every hand's stand-in: the first of the hands that turn into each other when suits are renamed and
/// the flop, the turn and the river stay what they are.
fn by_suits(board: &[Card]) -> Vec<u16> {
    let renamed = |c: Card, to: [u8; 4]| (c & !3) | to[(c & 3) as usize];
    let streets = [
        &board[..board.len().min(3)],
        board.get(3..4).unwrap_or(&[]),
        board.get(4..5).unwrap_or(&[]),
    ];
    let all = (0..256u32).map(|x| [0, 2, 4, 6].map(|s| (x >> s & 3) as u8));
    let ways: Vec<[u8; 4]> = all
        .filter(|to| to.iter().fold(0, |m, s| m | 1 << s) == 15)
        .filter(|&to| {
            let after = |cards: &[Card]| {
                card_mask(&cards.iter().map(|&c| renamed(c, to)).collect::<Vec<_>>())
            };
            streets.iter().all(|s| after(s) == card_mask(s))
        })
        .collect();
    let first = |i: usize| {
        let [a, b] = combo_cards(i);
        ways.iter()
            .map(|&to| combo_index(renamed(a, to), renamed(b, to)) as u16)
            .min()
            .expect("one way changes nothing")
    };
    (0..NUM_COMBOS).map(first).collect()
}

impl Asked {
    /// `suits`: ask once for hands that differ only in the names of suits.
    pub fn new(settings: Settings, suits: bool) -> Result<Asked, String> {
        if settings.search {
            return Err("an attacker reads fixed answers: search off".into());
        }
        Ok(Asked {
            settings,
            suits,
            clients: Mutex::default(),
            made: AtomicUsize::new(0),
            kept: Default::default(),
            counts: Arc::default(),
        })
    }

    /// `decisions` counts the hands that were looked up here, `asked` the questions.
    pub fn counts(&self) -> Arc<Mutex<Counts>> {
        Arc::clone(&self.counts)
    }

    fn spot(&self, public: &PublicState<'_>) -> Arc<Spot> {
        let seat = public.current_player().expect("someone is to act");
        let seen = card_mask(public.board());
        let mut free = (0..52 as Card).filter(|c| seen >> c & 1 == 0);
        let any = [free.next().expect("a card"), free.next().expect("a card")];
        let state = lbr6::agent_strategy::imagined(public, seat, any);
        let question = request(&View::new(&state, seat, 0), false).to_string();
        let cards = json!({ "hole_cards": any.map(card_string) }).to_string();
        let cards = cards.trim_matches(['{', '}']);
        let (before, after) = question
            .split_once(cards)
            .expect("the question names the two cards");
        let kept = &self.kept[usize::from(public.street() != Street::Preflop)];
        // The key is the question without the cards, so whatever changes the question changes the key.
        let key = [before, after].concat();
        let mut kept = kept.lock().expect("not poisoned");
        if let Some(spot) = kept.young.get(&key) {
            return Arc::clone(spot);
        }
        let spot = kept.old.remove(&key).unwrap_or_else(|| {
            Arc::new(Spot {
                around: (format!("{before}\"hole_cards\":"), after.to_string()),
                legal: public.legal_actions(),
                asked_as: if self.suits {
                    by_suits(public.board())
                } else {
                    (0..NUM_COMBOS as u16).collect()
                },
                answers: Mutex::default(),
            })
        });
        kept.size += spot.answers.lock().expect("not poisoned").len();
        kept.young.insert(key, Arc::clone(&spot));
        spot
    }

    /// Notes that `more` answers are kept, and drops the older half when there are too many.
    fn grown(&self, public: &PublicState<'_>, more: usize) {
        let kept = &self.kept[usize::from(public.street() != Street::Preflop)];
        let mut kept = kept.lock().expect("not poisoned");
        kept.size += more;
        if kept.size > KEEP / 2 {
            kept.old = std::mem::take(&mut kept.young);
            kept.size = 0;
        }
    }

    /// The bot's chances with each of `hands`, handed to `use_it` one by one.
    fn answers(
        &self,
        public: &PublicState<'_>,
        hands: &[[Card; 2]],
        mut use_it: impl FnMut(usize, &[(Action, f64)]),
    ) {
        let spot = self.spot(public);
        // Held while asking: another thread at the same spot waits for the answers and doesn't ask too.
        let mut answers = spot.answers.lock().expect("not poisoned");
        let named: Vec<u16> = hands
            .iter()
            .map(|h| spot.asked_as[combo_index(h[0], h[1])])
            .collect();
        let mut new: Vec<u16> = named
            .iter()
            .copied()
            .filter(|h| !answers.contains_key(h))
            .collect();
        new.sort_unstable();
        new.dedup();
        if !new.is_empty() {
            let question = |&h: &u16| {
                let cards = json!(combo_cards(h as usize).map(card_string));
                [spot.around.0.as_str(), &cards.to_string(), &spot.around.1].concat()
            };
            let questions: Vec<String> = new.iter().map(question).collect();
            let clients = self.clients.lock().expect("not poisoned").pop();
            let mut clients = clients.unwrap_or_else(|| {
                let at = || {
                    self.settings
                        .server(self.made.fetch_add(1, Ordering::Relaxed))
                        .addr
                };
                (0..CONNECTIONS)
                    .map(|_| http::Client::new(at(), TIMEOUT).expect("the address was checked"))
                    .collect()
            });
            let started = Instant::now();
            let got = http::request_all(&mut clients, "POST", "/v1/act", &questions);
            let got = got.unwrap_or_else(|e| panic!("the outside bot can't be reached: {e}"));
            let ms = started.elapsed().as_secs_f64() * 1e3;
            self.clients.lock().expect("not poisoned").push(clients);
            let mut counts = self.counts.lock().expect("the counts");
            counts.asked += new.len() as u64;
            counts.total_ms += ms;
            counts.worst_ms = counts.worst_ms.max(ms / new.len() as f64);
            for ((&h, (status, text)), asked) in new.iter().zip(&got).zip(&questions) {
                let read = counts.read(&spot.legal, *status, text, asked);
                let passive = if spot.legal.check {
                    Action::Check
                } else {
                    Action::Fold
                };
                let chances = read.map_or_else(|| vec![(passive, 1.0)], |r| r.0.chances);
                answers.insert(h, chances.into());
            }
        }
        self.counts.lock().expect("the counts").decisions += hands.len() as u64;
        for (i, h) in named.iter().enumerate() {
            use_it(i, &answers[h]);
        }
        drop(answers);
        if !new.is_empty() {
            self.grown(public, new.len());
        }
    }
}

impl Strategy for Asked {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.answers(public, &[hole], |_, chances| {
            chances.iter().for_each(|&(a, p)| out.push(a, p))
        });
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let of =
            |chances: &[(Action, f64)]| chances.iter().filter(|c| c.0 == action).map(|c| c.1).sum();
        self.answers(public, hands, |i, chances| out[i] = of(chances));
    }
}

/// What [`check`] found.
#[derive(Default)]
struct Tally {
    decisions: [u64; 4],
    same: u64,
    unusable: u64,
    /// The largest difference between two chances.
    largest: f64,
    examples: Vec<Value>,
}

/// The bot in a seat, whose chances are compared with those of [`Asked`] at each decision.
struct Compared {
    seat: Outside,
    strategy: Arc<Asked>,
    tally: Arc<Mutex<Tally>>,
}

impl Player for Compared {
    fn act(&mut self, view: &View<'_>) -> Action {
        let action = self.seat.act(view);
        let state = lbr6::visible_state(view);
        let mut read = ActionProbs::new();
        self.strategy
            .action_probs(&PublicState::new(&state), view.hole(), &mut read);
        let mut t = self.tally.lock().expect("the tally");
        t.decisions[view.street().index()] += 1;
        let Some(sat) = self.seat.probabilities() else {
            t.unusable += 1;
            return action;
        };
        let sum = |a: Action| sat.iter().filter(|c| c.0 == a).map(|c| c.1).sum::<f64>();
        let moves = sat.iter().chain(read.as_slice()).map(|c| c.0);
        let gap = moves
            .map(|a| (sum(a) - read.prob(a)).abs())
            .fold(0.0, f64::max);
        t.same += u64::from(gap == 0.0);
        t.largest = t.largest.max(gap);
        if gap > 0.0 && t.examples.len() < crate::EXAMPLES {
            let (sat, read) = (format!("{sat:?}"), format!("{:?}", read.as_slice()));
            t.examples
                .push(json!({"asked": request(view, false), "the seat": sat, "read": read}));
        }
        action
    }
}

/// Plays `deals` deals (each six times) with the bot in two seats among the arena's test bots, and
/// compares at each of its decisions what its seat was told with what an attacker would read.
pub fn check(at: &str, deals: u64, seed: u64, threads: usize) -> Result<Value, String> {
    let (settings, suits) = parse(at)?;
    let strategy = Arc::new(Asked::new(settings.clone(), suits)?);
    let (tally, seats) = (
        Arc::new(Mutex::new(Tally::default())),
        Arc::new(Mutex::new(Counts::default())),
    );
    let (t, s, a) = (
        Arc::clone(&tally),
        Arc::clone(&seats),
        Arc::clone(&strategy),
    );
    let made = AtomicUsize::new(0);
    let bot = Agent::new("outside", move || {
        let one = settings.server(made.fetch_add(1, Ordering::Relaxed));
        let seat = Outside::new(one, Arc::clone(&s)).expect("the address was checked");
        Box::new(Compared {
            seat,
            strategy: Arc::clone(&a),
            tally: Arc::clone(&t),
        })
    });
    let mut agents = vec![bot];
    agents.extend(
        ["call", "mixed", "tag-loose", "random"]
            .map(|n| arena::bots::builtin(n).expect("a test bot")),
    );
    let mut config = MatchConfig::new(&[0, 1, 2, 0, 3, 4], deals, seed);
    config.threads = threads;
    let report = run_match(&config, &agents).map_err(|e| e.to_string())?;
    let t = tally.lock().expect("the tally");
    Ok(json!({
        "suits": if suits { "on" } else { "off" },
        "decisions": t.decisions.iter().sum::<u64>(),
        "by_street": t.decisions,
        "exactly_the_same": t.same,
        "largest_difference": t.largest,
        "unusable": t.unusable,
        "examples": t.examples,
        "illegal": report.results.iter().map(|r| r.illegal_actions).sum::<u64>(),
        "seat": seats.lock().expect("the counts").to_json(),
        "read": strategy.counts.lock().expect("the counts").to_json(),
    }))
}

/// `lbr6`'s opponent for `outside:127.0.0.1:PORT[-LAST_PORT][?suits=on]`; `None` for other names.
/// The strategy is kept in `made`, whose counts the caller reads at the end.
pub fn opponent(
    spec: &str,
    made: &Mutex<Vec<Arc<Asked>>>,
) -> Option<Result<lbr6::Opponent, String>> {
    let rest = spec.strip_prefix("outside:")?;
    let open = || {
        let (settings, suits) = parse(rest)?;
        crate::info(settings.addr)?;
        let strategy = Arc::new(Asked::new(settings, suits)?);
        made.lock()
            .expect("not poisoned")
            .push(Arc::clone(&strategy));
        Ok(lbr6::Opponent::new(spec, strategy))
    };
    Some(open())
}

#[cfg(test)]
mod tests {
    use super::*;
    use nlhe::parse_card;

    fn groups(board: &str) -> (usize, Vec<u16>) {
        let board: Vec<Card> = board
            .split_whitespace()
            .map(|c| parse_card(c).unwrap())
            .collect();
        let (all, dead) = (by_suits(&board), card_mask(&board));
        let mut of: Vec<u16> = (0..NUM_COMBOS)
            .filter(|&i| card_mask(&combo_cards(i)) & dead == 0)
            .map(|i| all[i])
            .collect();
        of.sort_unstable();
        of.dedup();
        (of.len(), all)
    }

    #[test]
    fn suits_make_the_known_numbers_of_hands() {
        // Before the flop the 169 starting hands.
        assert_eq!(groups("").0, 169);
        // Three suits on the flop: the fourth has no partner, nothing changes place.
        assert_eq!(groups("7c 8d 2s").0, 1176);
        // Two clubs and a diamond: hearts and spades change places.
        let (two, all) = groups("7c 8c 2d");
        assert!(two < 1176 && two > 588);
        let at =
            |h: &str| all[combo_index(parse_card(&h[..2]).unwrap(), parse_card(&h[2..]).unwrap())];
        assert_eq!(at("AhKh"), at("AsKs"));
        assert_eq!(at("AhKs"), at("AsKh"));
        assert_ne!(at("AhKh"), at("AhKs"));
        assert_ne!(at("AhKh"), at("AdKd"));
        // The turn's card isn't the flop's: the two nines don't change places here, but they do on a flop.
        assert_eq!(
            groups("9c 9d 2s").1[combo_index(parse_card("Ac").unwrap(), parse_card("Kc").unwrap())],
            groups("9c 9d 2s").1[combo_index(parse_card("Ad").unwrap(), parse_card("Kd").unwrap())]
        );
        let turn = groups("9c 5h 2s 9d").1;
        assert_ne!(
            turn[combo_index(parse_card("Ac").unwrap(), parse_card("Kc").unwrap())],
            turn[combo_index(parse_card("Ad").unwrap(), parse_card("Kd").unwrap())]
        );
    }
}

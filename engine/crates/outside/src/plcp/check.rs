//! The reader against the bot's server: the same question to both, decision by decision.
//!
//! The server sends its chances rounded to six digits, so ours are rounded the same way and then
//! must be the same number, move for move. Its server also draws the move it plays, and ours must be that one.
//!
//! Two ways to get questions:
//!
//! - [`hands`]: every seat picks its moves at random, from the bot's own menu ([`Style::Menu`]) or any legal
//!   ones ([`Style::Any`]). That reaches every street and seat, and situations no good player gets into.
//! - a seat of a real match (`plcp-check:127.0.0.1:PORT;FILE?tables=DIR` in `table-match` or `exam play`): the server
//!   plays and the reader is compared with it.

use std::sync::{Arc, Mutex};

use arena::{run_match, Agent, MatchConfig, Player, View};
use blueprint::table_match::OtherSeat;
use lbr::PublicState;
use nlhe::Action;
use serde_json::{json, Value};

use super::reader::{drawn, Answer, Reader};
use super::rule;
use crate::{request, Counts, Outside, Settings};

pub const PREFIX: &str = "plcp-check:";
/// Differences kept in full.
const EXAMPLES: usize = 20;

/// What was compared, and what came of it.
#[derive(Default)]
pub struct Tally {
    streets: [u64; 4],
    seats: [u64; 6],
    /// Of the file's own answers, those after bets of the bot's own sizes; after a strange bet; by its
    /// rule because the file has none; by its rule because it lost the hand. Each: how many, and how many the same.
    kinds: [[u64; 2]; 4],
    /// The server's answer couldn't be used.
    unusable: u64,
    /// Our draw is the move the server played.
    same_move: u64,
    largest: f64,
    examples: Vec<Value>,
}

const KINDS: [&str; 4] = [
    "from the file",
    "from the file, after a strange bet",
    "by the rule: no entry",
    "by the rule: lost the hand",
];

impl Tally {
    fn decisions(&self) -> u64 {
        self.kinds.iter().map(|k| k[0]).sum()
    }

    fn same(&self) -> u64 {
        self.kinds.iter().map(|k| k[1]).sum()
    }

    /// Every answer was the same, and there was one.
    pub fn all_the_same(&self) -> bool {
        let n = self.decisions();
        n > 0 && self.unusable == 0 && self.same() == n && self.same_move == n
    }

    pub fn to_json(&self) -> Value {
        let kinds: Value = KINDS
            .iter()
            .zip(&self.kinds)
            .map(|(name, k)| {
                (
                    name.to_string(),
                    json!({"decisions": k[0], "the_same": k[1]}),
                )
            })
            .collect::<serde_json::Map<_, _>>()
            .into();
        json!({
            "decisions": self.decisions(),
            "the_same": self.same(),
            "the_same_move": self.same_move,
            "unusable": self.unusable,
            "largest_difference": self.largest,
            "by_street": self.streets,
            "by_seat_from_the_button": self.seats,
            "by_kind": kinds,
            "differences": self.examples,
        })
    }
}

fn six_digits(p: f64) -> f64 {
    (p * 1e6).round() / 1e6
}

/// The largest difference between the server's chances and ours, both at six digits. A move only one of them
/// lists counts as a difference even at chance 0.
fn gap(server: &[(Action, f64)], ours: &Answer) -> f64 {
    let find = |list: &[(Action, f64)], a: Action| list.iter().find(|c| c.0 == a).map(|c| c.1);
    let mut most: f64 = 0.0;
    for &(a, p) in server {
        most = most.max(find(&ours.chances, a).map_or(1.0, |q| (six_digits(q) - p).abs()));
    }
    for &(a, _) in &ours.chances {
        if find(server, a).is_none() {
            most = 1.0;
        }
    }
    most
}

/// How a seat of [`hands`] picks its moves.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Style {
    /// One of the bot's own moves there, a check or a call most often.
    Menu,
    /// Fold, check, call or a raise to any amount.
    Any,
    /// The move the server draws.
    Server,
}

/// The server in one seat, compared with the reader at each of its decisions.
struct Compared {
    server: Outside,
    reader: Arc<Reader>,
    tally: Arc<Mutex<Tally>>,
    style: Style,
}

impl Compared {
    fn picked(&self, view: &View<'_>, menu: &[Action]) -> Action {
        let legal = view.legal();
        let mut rng = nlhe::Rng::new(view.rng().next_u64() ^ 1);
        let quiet = if legal.check {
            Action::Check
        } else {
            Action::Call
        };
        if self.style == Style::Menu && !menu.is_empty() {
            // Two times in three no raise, or hardly a hand would see the river.
            return match rng.below(3) {
                0 => menu[rng.below(menu.len() as u64) as usize],
                _ => quiet,
            };
        }
        // Most hands should go on: fold one time in eight.
        match (rng.below(8), legal.raise) {
            (0, _) if legal.fold => Action::Fold,
            (1..=3, Some(r)) => {
                let wide = (r.max_to - r.min_to) as u64 + 1;
                // Half the raises are small ones: up to an eighth of what is left.
                let wide = if rng.below(2) == 0 {
                    wide.div_ceil(8)
                } else {
                    wide
                };
                Action::RaiseTo(r.min_to + rng.below(wide) as u32)
            }
            _ => quiet,
        }
    }
}

impl Player for Compared {
    fn begin_session(&mut self, session: u64) {
        self.server.begin_session(session);
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.server.begin_hand(view);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        let played = self.server.act(view);
        let state = lbr6::visible_state(view);
        let public = PublicState::new(&state);
        let at = self.reader.situation(&public);
        let ours = self.reader.answer(&at, view.hole(), view.board());
        let menu = at.moves().to_vec();
        let mut t = self.tally.lock().expect("the tally");
        let Some(server) = self.server.probabilities() else {
            t.unusable += 1;
            return played;
        };
        let gap = gap(server, &ours);
        let our_move = drawn(&ours.chances, rule::move_draw(view.rng().next_u64()));
        let kind = match (ours.stored, at.lost()) {
            (true, _) => usize::from(at.strange()),
            (false, false) => 2,
            (false, true) => 3,
        };
        t.streets[view.street().index()] += 1;
        t.seats[(view.seat() + 6 - view.button()) % 6] += 1;
        t.kinds[kind][0] += 1;
        t.kinds[kind][1] += u64::from(gap == 0.0);
        t.same_move += u64::from(our_move == played);
        t.largest = t.largest.max(gap);
        if (gap > 0.0 || our_move != played) && t.examples.len() < EXAMPLES {
            let (server, ours) = (
                format!("{played:?} {server:?}"),
                format!("{our_move:?} {ours:?}"),
            );
            t.examples
                .push(json!({"asked": request(view, false), "server": server, "ours": ours}));
        }
        drop(t);
        if self.style == Style::Server {
            played
        } else {
            self.picked(view, &menu)
        }
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        self.server
            .probabilities()
            .filter(|_| self.style == Style::Server)
    }
}

/// Seats that compare the server at `settings` with `reader`.
fn agent(
    name: &str,
    settings: Settings,
    reader: Arc<Reader>,
    tally: Arc<Mutex<Tally>>,
    counts: Arc<Mutex<Counts>>,
    style: Style,
) -> Agent {
    Agent::new(name, move || {
        Box::new(Compared {
            server: Outside::new(settings.clone(), Arc::clone(&counts)).expect("a checked address"),
            reader: Arc::clone(&reader),
            tally: Arc::clone(&tally),
            style,
        })
    })
}

/// Plays `deals` deals, each six times with the seats moved on, with six seats in `style`.
pub fn hands(
    at: &str,
    reader: Arc<Reader>,
    style: Style,
    deals: u64,
    seed: u64,
    threads: usize,
) -> Result<Tally, String> {
    let settings = Settings::parse(at)?;
    crate::info(settings.addr)?;
    let (tally, counts) = (Arc::default(), Arc::default());
    let seat = agent(
        "compared",
        settings,
        reader,
        Arc::clone(&tally),
        counts,
        style,
    );
    let mut config = MatchConfig::new(&[0; 6], deals, seed);
    config.threads = threads;
    run_match(&config, &[seat]).map_err(|e| e.to_string())?;
    let mut done = tally.lock().expect("the tally");
    Ok(std::mem::take(&mut *done))
}

/// `table-match`'s seat for `plcp-check:127.0.0.1:PORT;FILE?tables=DIR`; `None` for other names.
pub fn table_seat(name: &str) -> Option<Result<OtherSeat, String>> {
    let rest = name.strip_prefix(PREFIX)?;
    let open = || {
        let (at, file) = rest
            .split_once(';')
            .ok_or_else(|| format!("{name}: {PREFIX}127.0.0.1:PORT;FILE?tables=DIR"))?;
        let settings = Settings::parse(at)?;
        crate::info(settings.addr)?;
        let reader = Arc::new(Reader::named(file)?);
        let tally: Arc<Mutex<Tally>> = Arc::default();
        let shared = Arc::clone(&tally);
        Ok(OtherSeat {
            label: "plcp-check".into(),
            make: Box::new(move |n| {
                agent(
                    n,
                    settings.clone(),
                    Arc::clone(&reader),
                    Arc::clone(&shared),
                    Arc::default(),
                    Style::Server,
                )
            }),
            spec: crate::table(),
            report: Box::new(move || tally.lock().expect("the tally").to_json()),
        })
    };
    Some(open())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_difference_is_seen_and_six_digits_are_enough() {
        let ours = |chances: &[(Action, f64)]| Answer {
            chances: chances.to_vec(),
            stored: true,
        };
        let server = [(Action::Call, 0.666667), (Action::Fold, 0.333333)];
        let third = 1.0 / 3.0;
        let same = ours(&[(Action::Fold, third), (Action::Call, 2.0 * third)]);
        assert_eq!(gap(&server, &same), 0.0);
        let other = ours(&[(Action::Fold, 0.333331), (Action::Call, 0.666669)]);
        assert!((gap(&server, &other) - 2e-6).abs() < 1e-9);
        // A move that only one of them lists counts, with chance 0 too.
        let more = [
            (Action::Call, 2.0 * third),
            (Action::Fold, third),
            (Action::RaiseTo(300), 0.0),
        ];
        assert_eq!(gap(&server, &ours(&more)), 1.0);
        assert_eq!(gap(&more.map(|m| (m.0, six_digits(m.1))), &same), 1.0);
    }

    #[test]
    fn nothing_compared_is_not_a_pass() {
        assert!(!Tally::default().all_the_same());
    }
}

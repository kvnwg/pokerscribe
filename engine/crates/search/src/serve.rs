//! One decision at a time for a program outside the arena, such as the Slumbot client
//! (`tools/slumbot`): `search serve` reads one JSON request a line on stdin and writes one
//! JSON answer a line on stdout. The table is heads-up, the seats are 0 and 1, and the
//! button (the small blind) is `button`.
//!
//! Actions are written `f` (fold), `k` (check), `c` (call) and `r<n>` (bet or raise so that
//! this street's bet becomes `n` chips, blinds included before the flop): nlhe's
//! `Action::RaiseTo`, and Slumbot's `b<n>`.
//!
//! | Request | Answer |
//! | --- | --- |
//! | `{"cmd": "act", "seat", "hole", "board", "actions"}` | `{"probs": [["k", 0.25], ["r300", 0.75]], "ms", "solves"}` |
//! | `{"cmd": "new_hand"}` | `{"ok": true}`, after the agent forgets its cached solves |
//! | `{"cmd": "equity", "holes", "board", "actions", "seed", "boards"}` | `{"equity": [chips, chips]}` or `{"equity": null}` |
//! | `{"cmd": "info"}` | the agent, its settings and the table |
//!
//! Every request may also carry `"table": {"stack", "small_blind", "big_blind", "button"}`
//! (by default the server's). An answer to a request that can't be done is `{"error": ...}`.
//!
//! The `probs` are the agent's chances at the decision (the search agent's, or the
//! blueprint's before the flop), exactly as the arena gets them; the caller draws the action.
//! They depend only on what is public and on `hole`, so the same request always gets the
//! same answer. `equity` is the arena's all-in equity (`arena::all_in_equity`): each seat's
//! expected net chips over the boards still to come when the betting ended before the river
//! with two hands in, `null` otherwise. `boards` (default [`DEFAULT_BOARDS`]) caps the boards
//! counted, drawn from `seed` when more are possible: an estimate with no bias.

use std::time::Instant;

use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Config, Deal, State};
use serde_json::{json, Value};

/// At most this many boards for an all-in before the flop, as the arena's plain figure.
pub const DEFAULT_BOARDS: u32 = arena::DEFAULT_MAX_RUNOUTS as u32;

/// The table: heads-up, both stacks `stack`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Table {
    pub stack: Chips,
    pub small_blind: Chips,
    pub big_blind: Chips,
    pub button: usize,
}

impl Table {
    /// Slumbot's: 20,000 chips, blinds 50 and 100.
    pub fn slumbot(button: usize) -> Table {
        Table {
            stack: 20_000,
            small_blind: 50,
            big_blind: 100,
            button,
        }
    }

    pub fn config(&self) -> Result<Config, String> {
        if self.button > 1 {
            return Err(format!(
                "button {}: heads-up seats are 0 and 1",
                self.button
            ));
        }
        Config::new(
            &[self.stack, self.stack],
            self.small_blind,
            self.big_blind,
            0,
            self.button,
        )
        .map_err(|e| e.to_string())
    }

    fn from_request(request: &Value, default: Table) -> Result<Table, String> {
        let Some(t) = request.get("table") else {
            return Ok(default);
        };
        let num = |k: &str, d: u64| -> Result<u64, String> {
            match t.get(k) {
                None => Ok(d),
                Some(v) => v
                    .as_u64()
                    .ok_or_else(|| format!("table.{k}: a whole number")),
            }
        };
        Ok(Table {
            stack: num("stack", default.stack as u64)? as Chips,
            small_blind: num("small_blind", default.small_blind as u64)? as Chips,
            big_blind: num("big_blind", default.big_blind as u64)? as Chips,
            button: num("button", default.button as u64)? as usize,
        })
    }
}

/// `f`, `k`, `c` or `r<n>` as an action.
pub fn parse_action(code: &str) -> Result<Action, String> {
    match code {
        "f" => Ok(Action::Fold),
        "k" => Ok(Action::Check),
        "c" => Ok(Action::Call),
        _ => code
            .strip_prefix('r')
            .and_then(|n| n.parse::<Chips>().ok())
            .map(Action::RaiseTo)
            .ok_or_else(|| format!("{code:?} is not an action (f, k, c or r<chips>)")),
    }
}

/// An action as `f`, `k`, `c` or `r<n>`.
pub fn action_code(action: Action) -> String {
    match action {
        Action::Fold => "f".into(),
        Action::Check => "k".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(n) => format!("r{n}"),
    }
}

fn cards_of(v: Option<&Value>, what: &str) -> Result<Vec<Card>, String> {
    let Some(list) = v.and_then(Value::as_array) else {
        return Err(format!("{what}: a list of cards like \"As\""));
    };
    list.iter()
        .map(|c| {
            c.as_str()
                .and_then(nlhe::cards::parse_card)
                .ok_or_else(|| format!("{what}: {c} is not a card like \"As\""))
        })
        .collect()
}

fn actions_of(v: Option<&Value>) -> Result<Vec<Action>, String> {
    let Some(list) = v.and_then(Value::as_array) else {
        return Err("actions: a list like [\"r300\", \"c\", \"k\"]".into());
    };
    list.iter()
        .map(|a| {
            a.as_str()
                .ok_or_else(|| format!("actions: {a} is not a string"))
                .and_then(parse_action)
        })
        .collect()
}

/// The state after `actions` at `table`, with `holes` (or made-up hole cards) and the real
/// board cards `board` (those seen so far; the rest made up, never shown to an agent). The
/// board must be as long as the street the actions reach needs, or the full five cards.
pub fn state_after(
    table: &Table,
    holes: Option<[[Card; 2]; 2]>,
    board: &[Card],
    actions: &[Action],
) -> Result<State, String> {
    let config = table.config()?;
    if board.len() > 5 {
        return Err("board: at most 5 cards".into());
    }
    let mut used = 0u64;
    let mut mark = |c: Card| -> Result<(), String> {
        if used & (1 << c) != 0 {
            return Err(format!("{} is dealt twice", nlhe::cards::card_string(c)));
        }
        used |= 1 << c;
        Ok(())
    };
    for &c in board {
        mark(c)?;
    }
    if let Some(h) = holes {
        for c in h.iter().flatten() {
            mark(*c)?;
        }
    }
    let mut spare = (0..52 as Card).filter(move |&c| used & (1 << c) == 0);
    let hole = match holes {
        Some(h) => h,
        None => {
            let mut h = [[0; 2]; 2];
            for pair in &mut h {
                *pair = [spare.next().unwrap(), spare.next().unwrap()];
            }
            h
        }
    };
    let mut full = [0 as Card; 5];
    for (k, slot) in full.iter_mut().enumerate() {
        *slot = match board.get(k) {
            Some(&c) => c,
            None => spare.next().unwrap(),
        };
    }
    let deal = Deal::new(&hole, full).map_err(|e| e.to_string())?;
    let mut state = State::new(&config, deal).map_err(|e| e.to_string())?;
    for (i, &a) in actions.iter().enumerate() {
        state.apply(a).map_err(|e| {
            format!(
                "action {} ({}) after {:?}: {e}",
                i + 1,
                action_code(a),
                actions[..i]
                    .iter()
                    .map(|&x| action_code(x))
                    .collect::<Vec<_>>()
            )
        })?;
    }
    let needed = state.street().board_len();
    if board.len() < needed {
        return Err(format!(
            "the actions reach the {:?}, which needs {needed} board cards; {} given",
            state.street(),
            board.len()
        ));
    }
    if board.len() > needed && board.len() != 5 {
        return Err(format!(
            "{} board cards given at the {:?}: {needed}, or all 5",
            board.len(),
            state.street()
        ));
    }
    Ok(state)
}

/// The answer to an `act` request: the chances `strategy` plays with at that decision.
pub fn act(strategy: &dyn Strategy, table: &Table, request: &Value) -> Result<Value, String> {
    let seat = request
        .get("seat")
        .and_then(Value::as_u64)
        .filter(|&s| s <= 1)
        .ok_or("seat: 0 or 1")? as usize;
    let hole = cards_of(request.get("hole"), "hole")?;
    let hole: [Card; 2] = hole.try_into().map_err(|_| "hole: two cards".to_string())?;
    let board = cards_of(request.get("board"), "board")?;
    let actions = actions_of(request.get("actions"))?;
    let other = (0..52 as Card)
        .filter(|c| !hole.contains(c) && !board.contains(c))
        .take(2)
        .collect::<Vec<_>>();
    let mut holes = [[other[0], other[1]]; 2];
    holes[seat] = hole;
    let state = state_after(table, Some(holes), &board, &actions)?;
    if state.is_terminal() {
        return Err("the hand is over".into());
    }
    if state.current_player() != Some(seat) {
        return Err(format!(
            "it is seat {:?}'s turn, not seat {seat}'s",
            state.current_player()
        ));
    }
    // The agent sees only the board cards dealt so far, as in the arena.
    let shown = &board[..state.street().board_len()];
    let public_state = crate::real::rebuild(&table.config()?, state.history(), shown);
    let started = Instant::now();
    let mut probs = ActionProbs::new();
    strategy.action_probs(&PublicState::new(&public_state), hole, &mut probs);
    let ms = started.elapsed().as_secs_f64() * 1e3;
    let legal = state.legal_actions();
    let mut out = Vec::new();
    for &(a, p) in probs.as_slice() {
        if p > 0.0 {
            if !legal.allows(a) {
                return Err(format!(
                    "the agent offered {} here, which is not legal",
                    action_code(a)
                ));
            }
            out.push(json!([action_code(a), p]));
        }
    }
    if out.is_empty() {
        return Err("the agent gave no action a chance above 0".into());
    }
    Ok(json!({"probs": out, "ms": ms, "street": format!("{:?}", state.street()).to_lowercase()}))
}

/// The answer to an `equity` request (see the module documentation).
pub fn equity(table: &Table, request: &Value) -> Result<Value, String> {
    let Some(list) = request.get("holes").and_then(Value::as_array) else {
        return Err("holes: the two seats' cards, [[..], [..]]".into());
    };
    if list.len() != 2 {
        return Err("holes: the two seats' cards, [[..], [..]]".into());
    }
    let mut holes = [[0 as Card; 2]; 2];
    for (seat, h) in list.iter().enumerate() {
        let c = cards_of(Some(h), "holes")?;
        holes[seat] = c
            .try_into()
            .map_err(|_| "holes: two cards a seat".to_string())?;
    }
    let board = cards_of(request.get("board"), "board")?;
    if board.len() != 5 {
        return Err("board: the five cards of the hand".into());
    }
    let actions = actions_of(request.get("actions"))?;
    let state = state_after(table, Some(holes), &board, &actions)?;
    if !state.is_terminal() {
        return Err("the hand is not over".into());
    }
    let seed = request.get("seed").and_then(Value::as_u64).unwrap_or(0);
    let boards = request
        .get("boards")
        .and_then(Value::as_u64)
        .map(|b| b as u32)
        .unwrap_or(DEFAULT_BOARDS);
    let e = arena::all_in_equity(&state, Some((boards, seed)));
    Ok(json!({"equity": e.map(|e| vec![e[0], e[1]])}))
}

/// What a server answers, kept apart from how it reads its lines.
pub struct Server<'a> {
    pub strategy: &'a dyn Strategy,
    /// The search agent, when it is one: its solves are reported and its caches cleared at
    /// each new hand.
    pub searcher: Option<&'a dyn Searcher>,
    pub table: Table,
    pub info: Value,
}

/// The search agent's parts the server uses.
pub trait Searcher {
    fn take_records(&self) -> Vec<crate::SolveRecord>;
    fn clear(&self);
}

impl<B: abstract_game::Bucketer + Sync + Send> Searcher for crate::SearchAgent<B> {
    fn take_records(&self) -> Vec<crate::SolveRecord> {
        crate::SearchAgent::take_records(self)
    }
    fn clear(&self) {
        crate::SearchAgent::clear(self)
    }
}

impl Server<'_> {
    /// The answer to one request line (always one JSON object).
    pub fn answer(&self, line: &str) -> Value {
        let request: Value = match serde_json::from_str(line) {
            Ok(v) => v,
            Err(e) => return json!({"error": format!("not JSON: {e}")}),
        };
        let table = match Table::from_request(&request, self.table) {
            Ok(t) => t,
            Err(e) => return json!({"error": e}),
        };
        let result = match request.get("cmd").and_then(Value::as_str) {
            Some("act") => act(self.strategy, &table, &request).map(|mut v| {
                if let Some(s) = self.searcher {
                    let solves: Vec<Value> = s
                        .take_records()
                        .iter()
                        .map(|r| {
                            json!({"street": format!("{:?}", r.street).to_lowercase(),
                                   "ms": r.ms, "iterations": r.iterations,
                                   "exploitability": r.exploitability, "combos": r.combos,
                                   "resolve": r.resolve, "solver_nodes": r.solver_nodes})
                        })
                        .collect();
                    v["solves"] = json!(solves);
                }
                v
            }),
            Some("new_hand") => {
                if let Some(s) = self.searcher {
                    s.clear();
                    s.take_records();
                }
                Ok(json!({"ok": true}))
            }
            Some("equity") => equity(&table, &request),
            Some("info") => Ok(self.info.clone()),
            Some(other) => Err(format!("unknown cmd {other:?}")),
            None => Err("no cmd".into()),
        };
        match result {
            Ok(v) => v,
            Err(e) => json!({"error": e}),
        }
    }

    /// Answers every line of `input` on `output` until the input ends.
    pub fn run(
        &self,
        input: impl std::io::BufRead,
        mut output: impl std::io::Write,
    ) -> std::io::Result<()> {
        for line in input.lines() {
            let line = line?;
            if line.trim().is_empty() {
                continue;
            }
            let answer = self.answer(&line);
            writeln!(output, "{answer}")?;
            output.flush()?;
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn actions_read_and_write_both_ways() {
        for code in ["f", "k", "c", "r200", "r20000"] {
            assert_eq!(action_code(parse_action(code).unwrap()), code);
        }
        for bad in ["", "b200", "r", "r-1", "x"] {
            assert!(parse_action(bad).is_err(), "{bad}");
        }
    }

    /// Slumbot's `b200c/kb200c/kb800c/kk` at its table, with us (seat 0) in the big blind.
    #[test]
    fn a_slumbot_hand_replays_on_its_table() {
        let t = Table::slumbot(1);
        let c = |s: &str| nlhe::cards::parse_card(s).unwrap();
        let board = [c("Js"), c("Th"), c("6c"), c("3c"), c("Ac")];
        let acts: Vec<Action> = ["r200", "c", "k", "r200", "c", "k", "r800", "c", "k", "k"]
            .iter()
            .map(|a| parse_action(a).unwrap())
            .collect();
        let holes = [[c("8s"), c("8c")], [c("Qc"), c("Jd")]];
        let s = state_after(&t, Some(holes), &board, &acts).unwrap();
        assert!(s.is_terminal());
        assert_eq!(s.committed(), &[1200, 1200]);
        // Seat 1, the button, posts the small blind and acts first before the flop.
        let s0 = state_after(&t, None, &[], &[]).unwrap();
        assert_eq!(s0.small_blind_seat(), 1);
        assert_eq!(s0.current_player(), Some(1));
        // The flop needs its three cards.
        assert!(state_after(&t, None, &board[..2], &acts[..2]).is_err());
        assert!(state_after(&t, None, &board[..3], &acts[..3]).is_ok());
        // A bet under the minimum is refused, as Slumbot refuses it.
        let small = [parse_action("r150").unwrap()];
        assert!(state_after(&t, None, &[], &small).is_err());
    }

    #[test]
    fn all_in_equity_is_the_arenas_and_null_without_an_all_in() {
        let t = Table::slumbot(1);
        let c = |s: &str| nlhe::cards::parse_card(s).unwrap();
        let req = |actions: &[&str]| {
            json!({"cmd": "equity", "holes": [["As", "Ad"], ["Kc", "Kd"]],
                   "board": ["2h", "7d", "9c", "Js", "3s"], "actions": actions, "seed": 1})
        };
        // All in before the flop and called: aces against kings, about 82% of 40,000 chips.
        let e = equity(&t, &req(&["r20000", "c"])).unwrap();
        let e = e["equity"].as_array().unwrap();
        let seat0 = e[0].as_f64().unwrap();
        assert!(
            (seat0 - (0.8 * 40_000.0 - 20_000.0)).abs() < 1_000.0,
            "{seat0}"
        );
        assert!((e[0].as_f64().unwrap() + e[1].as_f64().unwrap()).abs() < 1e-6);
        // A fold, or a hand played to the river: no all-in runout.
        assert!(equity(&t, &req(&["f"])).unwrap()["equity"].is_null());
        let to_river = ["c", "k", "k", "k", "k", "k", "k", "k"];
        assert!(equity(&t, &req(&to_river)).unwrap()["equity"].is_null());
        // The same seed gives the same estimate.
        assert_eq!(
            equity(&t, &req(&["r20000", "c"])).unwrap(),
            equity(&t, &req(&["r20000", "c"])).unwrap()
        );
        let _ = c;
    }
}

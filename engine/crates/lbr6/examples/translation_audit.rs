//! The limp review's translation audit and entering ranges
//! (`docs/research/runs/s1b/limp_review/mechanism/`).
//!
//! ```text
//! cargo run --release -p lbr6 --example translation_audit -- --file NAME=FILE [--file ...] \
//!     [--stack-bb 100] [--read RULES] [--ranges on] [--sequences FILE] --out OUT.json
//! ```
//!
//! `--read` sets the play-time read rules (`blueprint::ReadRules`, written as a spec's `read=`
//! writes them; default `none`); the readings the audit explains must be read with the same.
//!
//! **The audit.** A catalogue of preflop betting sequences at a table of six (button seat 0)
//! covers the limp lines: every pattern of open-limps, limps behind, folds and the small
//! blind's complete or fold, the big blind's check; then an isolation raise by the big blind or
//! by a seat behind the limpers (to 3.5 or 5 big blinds, or 3 + 1 a limper for the big blind),
//! answered by everyone calling, or by the first to answer re-raising to 3 times and the rest
//! folding (the raiser then calls). Each sequence is walked through each file's tree as play
//! walks it (`TableBlueprint::walk`), and at the flop the abstract hand is set beside the real
//! one: whether the blueprint is still on its tree, the players in, the pot, every seat's
//! contribution and stack, and how each real move was read (the same kind of move, a limp read
//! as a raise, a check read as a call, a raise read as a raise of another size).
//!
//! **The ranges** (`--ranges on`): each file's chances of folding, calling (limping,
//! completing, checking) and raising at the limp spots, for each of the 169 starting hands
//! (the mean over its combinations), read from `action_probs`.
//!
//! **Observed sequences** (`--sequences FILE`): instead of the catalogue, each line of FILE is
//! a preflop sequence as `lbr6 --row-detail` writes it (`UTG:c/HJ:r4.5/...`), walked the same
//! way (the button at seat 0).
//!
//! Output: one JSON object (`files`, each with `sequences` and `ranges`).

use std::path::PathBuf;

use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, State, Street};
use serde_json::{json, Value};

const N: usize = 6;
const BB: u32 = 100;
// Seats with the button at 0.
const BTN: usize = 0;
const SB: usize = 1;
const UTG: usize = 3;
const NAMES: [&str; 6] = ["BTN", "SB", "BB", "UTG", "HJ", "CO"];

fn fresh(stack_bb: u32) -> State {
    let config = Config::new(&[stack_bb * BB; N], BB / 2, BB, 0, 0).expect("a table");
    // Cards no hand of the ranges needs: the audit's strategies read only the public state
    // and the hand they are given.
    let hole: Vec<[Card; 2]> = (0..N as u8).map(|s| [2 * s, 2 * s + 1]).collect();
    let board: [Card; 5] = [12, 13, 14, 15, 16];
    State::new(&config, Deal::new(&hole, board).expect("a deal")).expect("a state")
}

/// How the responders answer a raise.
#[derive(Clone, Copy)]
enum Answer {
    /// Everyone still to act calls.
    AllCall,
    /// The first to answer re-raises to 3 times, the others fold, the raiser calls.
    ReraiseFold,
}

/// A catalogue entry: a name and its moves.
struct Seq {
    name: String,
    moves: Vec<Action>,
}

fn apply_all(s: &mut State, moves: &[Action]) -> bool {
    for &m in moves {
        if s.apply(m).is_err() {
            return false;
        }
    }
    true
}

/// Answers the last raise at `s` (the raiser is `raiser`) until the preflop ends.
fn answer(s: &mut State, moves: &mut Vec<Action>, raiser: usize, how: Answer) {
    let mut reraised = false;
    while s.street() == Street::Preflop {
        let Some(seat) = s.current_player() else {
            break;
        };
        let legal = s.legal_actions();
        let a = match how {
            Answer::AllCall => Action::Call,
            Answer::ReraiseFold => {
                if seat == raiser {
                    Action::Call
                } else if !reraised {
                    reraised = true;
                    let r = legal.raise.expect("a raise");
                    Action::RaiseTo((3 * s.max_bet()).clamp(r.min_to, r.max_to))
                } else {
                    Action::Fold
                }
            }
        };
        let a = if a == Action::Call && legal.call.is_none() {
            Action::Check
        } else {
            a
        };
        s.apply(a).expect("a legal answer");
        moves.push(a);
    }
}

fn catalogue(stack_bb: u32) -> Vec<Seq> {
    let mut out = Vec::new();
    // The non-blinds in order of play: UTG, HJ, CO, BTN.
    let order = [3usize, 4, 5, 0];
    for mask in 0u32..16 {
        for sb_completes in [false, true] {
            let limpers = mask.count_ones() as usize;
            if limpers == 0 && !sb_completes {
                continue; // folded to the big blind
            }
            let mut name = String::new();
            let mut moves = Vec::new();
            for (k, &seat) in order.iter().enumerate() {
                let limp = mask >> k & 1 == 1;
                moves.push(if limp { Action::Call } else { Action::Fold });
                name += &format!("{}:{}/", NAMES[seat], if limp { "c" } else { "f" });
            }
            moves.push(if sb_completes {
                Action::Call
            } else {
                Action::Fold
            });
            name += &format!("SB:{}", if sb_completes { "c" } else { "f" });
            // The big blind checks.
            let mut checked = moves.clone();
            checked.push(Action::Check);
            out.push(Seq {
                name: format!("{name}/BB:x"),
                moves: checked,
            });
            if limpers == 0 {
                continue; // the small blind's complete alone: the trees' own line
            }
            // The big blind isolates: to 3 + 1 a caller, or 5 times... kept to two sizes.
            let callers = limpers + sb_completes as usize;
            for to_bb in [3.0 + callers as f64, 2.0 + 2.0 * callers as f64 + 0.5] {
                for how in [Answer::AllCall, Answer::ReraiseFold] {
                    let mut s = fresh(stack_bb);
                    let mut m = moves.clone();
                    if !apply_all(&mut s, &m) {
                        continue;
                    }
                    let to = (to_bb * BB as f64) as u32;
                    if s.apply(Action::RaiseTo(to)).is_err() {
                        continue;
                    }
                    m.push(Action::RaiseTo(to));
                    answer(&mut s, &mut m, 2, how);
                    out.push(Seq {
                        name: format!(
                            "{name}/BB:r{to_bb}/{}",
                            match how {
                                Answer::AllCall => "all-call",
                                Answer::ReraiseFold => "reraise-fold",
                            }
                        ),
                        moves: m,
                    });
                }
            }
        }
    }
    // An isolation raise by a seat behind the limpers (HJ, CO, BTN or SB), to 3.5 or 5bb.
    for (p, &iso) in order
        .iter()
        .enumerate()
        .skip(1)
        .chain(std::iter::once((4, &SB)))
    {
        let before = p.min(4);
        for mask in 1u32..(1 << before) {
            for to_bb in [3.5, 5.0] {
                for how in [Answer::AllCall, Answer::ReraiseFold] {
                    let mut s = fresh(stack_bb);
                    let mut m = Vec::new();
                    let mut name = String::new();
                    for (k, &seat) in order.iter().enumerate().take(before) {
                        let limp = mask >> k & 1 == 1;
                        m.push(if limp { Action::Call } else { Action::Fold });
                        name += &format!("{}:{}/", NAMES[seat], if limp { "c" } else { "f" });
                    }
                    if !apply_all(&mut s, &m) || s.current_player() != Some(iso) {
                        continue;
                    }
                    let to = (to_bb * BB as f64) as u32;
                    if s.apply(Action::RaiseTo(to)).is_err() {
                        continue;
                    }
                    m.push(Action::RaiseTo(to));
                    name += &format!("{}:r{to_bb}", NAMES[iso]);
                    answer(&mut s, &mut m, iso, how);
                    out.push(Seq {
                        name: format!(
                            "{name}/{}",
                            match how {
                                Answer::AllCall => "all-call",
                                Answer::ReraiseFold => "reraise-fold",
                            }
                        ),
                        moves: m,
                    });
                }
            }
        }
    }
    out
}

/// A sequence as `lbr6 --row-detail` writes it, the button at seat 0.
fn parse_sequence(text: &str) -> Option<Seq> {
    let mut moves = Vec::new();
    for tok in text.split('/') {
        let (_pos, act) = tok.split_once(':')?;
        moves.push(match act {
            "f" => Action::Fold,
            "x" => Action::Check,
            "c" => Action::Call,
            r => {
                let bb: f64 = r.strip_prefix('r')?.parse().ok()?;
                Action::RaiseTo((bb * BB as f64).round() as u32)
            }
        });
    }
    Some(Seq {
        name: text.to_string(),
        moves,
    })
}

fn kind(a: Action) -> &'static str {
    match a {
        Action::Fold => "f",
        Action::Check => "x",
        Action::Call => "c",
        Action::RaiseTo(_) => "r",
    }
}

/// Walks one sequence through one file's tree (module notes).
fn audit<B: abstract_game::Bucketer + Sync>(
    bp: &TableBlueprint<B>,
    seq: &Seq,
    stack_bb: u32,
) -> Value {
    let mut s = fresh(stack_bb);
    let mut last_on: Option<(usize, State)> = None; // moves applied, abstract hand
    let mut fell_off_after: Option<usize> = None;
    for (i, &m) in seq.moves.iter().enumerate() {
        if s.current_player().is_some() {
            let (node, abs, _) = bp.walk(&PublicState::new(&s));
            match node {
                Some(_) => last_on = Some((i, abs)),
                None => {
                    if fell_off_after.is_none() {
                        fell_off_after = Some(i);
                    }
                }
            }
        }
        s.apply(m).expect("the catalogue is legal");
    }
    let at_flop = s.street() == Street::Flop && s.current_player().is_some();
    let mut out = json!({"name": seq.name, "moves": seq.moves.len(), "reached_flop": at_flop});
    if !at_flop {
        return out;
    }
    let (node, abs, real) = bp.walk(&PublicState::new(&s));
    let on = node.is_some();
    if on {
        last_on = Some((seq.moves.len(), abs.clone()));
    } else if fell_off_after.is_none() {
        fell_off_after = Some(seq.moves.len());
    }
    // How each real move was read, while the walk followed it.
    let mut reads = Vec::new();
    let mut abs_moves = Vec::new();
    if let Some((k, a)) = &last_on {
        for m in a.history().iter().take(*k) {
            abs_moves.push(match m.action {
                Action::RaiseTo(to) => format!(
                    "r{}{}",
                    to as f64 / BB as f64,
                    if to == abs_start(a) { "(all-in)" } else { "" }
                ),
                other => kind(other).to_string(),
            });
        }
        for (j, m) in a.history().iter().take(*k).enumerate() {
            let r = seq.moves[j];
            reads.push(match (r, m.action) {
                (x, y) if kind(x) == kind(y) => match (x, y) {
                    (Action::RaiseTo(p), Action::RaiseTo(q)) if p != q => "raise-resized",
                    _ => "same",
                },
                (Action::Call, Action::RaiseTo(_)) => "limp-as-raise",
                (Action::Check, Action::Call) => "check-as-call",
                (Action::Fold, Action::Check) => "fold-as-check",
                _ => "other",
            });
        }
    }
    let in_real: Vec<bool> = (0..N).map(|i| !real.is_folded(i)).collect();
    out["on_tree_at_flop"] = json!(on);
    out["fell_off_after_move"] = json!(fell_off_after);
    out["reads"] = json!(reads);
    out["abs_moves"] = json!(abs_moves);
    out["real_pot_bb"] = json!(real.pot() as f64 / BB as f64);
    out["real_in"] = json!(in_real);
    out["real_put_bb"] = json!((0..N)
        .map(|i| (stack_bb * BB - real.stacks()[i]) as f64 / BB as f64)
        .collect::<Vec<_>>());
    if on {
        let in_abs: Vec<bool> = (0..N).map(|i| !abs.is_folded(i)).collect();
        out["abs_street_flop"] = json!(abs.street() == Street::Flop);
        out["same_players"] = json!(in_abs == in_real);
        out["same_to_act"] = json!(abs.current_player() == real.current_player());
        out["abs_pot_bb"] = json!(abs.pot() as f64 / BB as f64);
        out["abs_put_bb"] = json!((0..N)
            .map(|i| (abs_start(&abs) - abs.stacks()[i]) as f64 / BB as f64)
            .collect::<Vec<_>>());
        out["abs_stack_bb"] = json!((0..N)
            .map(|i| abs.stacks()[i] as f64 / BB as f64)
            .collect::<Vec<_>>());
        out["real_stack_bb"] = json!((0..N)
            .map(|i| real.stacks()[i] as f64 / BB as f64)
            .collect::<Vec<_>>());
        out["menu"] = json!(bp
            .menu_actions(&PublicState::new(&s))
            .map(|v| v.iter().map(|a| format!("{a:?}")).collect::<Vec<_>>()));
    }
    out
}

/// The abstract game's starting stack (every seat the same in these trees).
fn abs_start(abs: &State) -> u32 {
    abs.starting_stacks()[0]
}

/// The spots of the ranges: a name and the moves before them.
fn spots() -> Vec<(&'static str, Vec<Action>)> {
    use Action::{Call, Fold};
    vec![
        ("UTG first in", vec![]),
        ("HJ first in", vec![Fold]),
        ("CO first in", vec![Fold, Fold]),
        ("BTN first in", vec![Fold, Fold, Fold]),
        ("SB first in", vec![Fold, Fold, Fold, Fold]),
        ("HJ behind UTG's limp", vec![Call]),
        ("BTN behind CO's limp", vec![Fold, Fold, Call]),
        ("BTN behind UTG and CO's limps", vec![Call, Fold, Call]),
        ("SB behind BTN's limp", vec![Fold, Fold, Fold, Call]),
        ("SB behind CO and BTN's limps", vec![Fold, Fold, Call, Call]),
        (
            "SB behind UTG, CO and BTN's limps",
            vec![Call, Fold, Call, Call],
        ),
        ("BB behind BTN's limp", vec![Fold, Fold, Fold, Call, Fold]),
        (
            "BB behind CO, BTN and SB",
            vec![Fold, Fold, Call, Call, Call],
        ),
        ("BB behind UTG's limp", vec![Call, Fold, Fold, Fold, Fold]),
    ]
}

const RANKS: &[u8; 13] = b"23456789TJQKA";

/// The 169 starting hands' names (`AKs`, `AKo`, `AA`) of a combination.
fn class(h: [Card; 2]) -> String {
    let (r0, s0) = (h[0] / 4, h[0] % 4);
    let (r1, s1) = (h[1] / 4, h[1] % 4);
    let (hi, lo) = if r0 >= r1 { (r0, r1) } else { (r1, r0) };
    let hi_c = RANKS[hi as usize] as char;
    let lo_c = RANKS[lo as usize] as char;
    if hi == lo {
        format!("{hi_c}{lo_c}")
    } else if s0 == s1 {
        format!("{hi_c}{lo_c}s")
    } else {
        format!("{hi_c}{lo_c}o")
    }
}

fn ranges<B: abstract_game::Bucketer + Sync>(bp: &TableBlueprint<B>, stack_bb: u32) -> Value {
    let mut out = serde_json::Map::new();
    for (name, moves) in spots() {
        let mut s = fresh(stack_bb);
        assert!(apply_all(&mut s, &moves), "{name}");
        let public = PublicState::new(&s);
        let mut by_class: std::collections::BTreeMap<String, [f64; 4]> = Default::default();
        let mut total = [0f64; 3];
        let mut count = 0f64;
        let mut probs = ActionProbs::new();
        for a in 0..52u8 {
            for b in a + 1..52 {
                probs.clear();
                bp.action_probs(&public, [a, b], &mut probs);
                let mut fcr = [0f64; 3];
                for &(act, p) in probs.as_slice() {
                    let k = match act {
                        Action::Fold => 0,
                        Action::Check | Action::Call => 1,
                        Action::RaiseTo(_) => 2,
                    };
                    fcr[k] += p;
                }
                let e = by_class.entry(class([a, b])).or_insert([0.0; 4]);
                for k in 0..3 {
                    e[k] += fcr[k];
                    total[k] += fcr[k];
                }
                e[3] += 1.0;
                count += 1.0;
            }
        }
        let classes: serde_json::Map<String, Value> = by_class
            .into_iter()
            .map(|(c, e)| (c, json!([e[0] / e[3], e[1] / e[3], e[2] / e[3]])))
            .collect();
        out.insert(
            name.to_string(),
            json!({
                "fold": total[0] / count, "call": total[1] / count, "raise": total[2] / count,
                "classes": classes,
            }),
        );
    }
    Value::Object(out)
}

fn main() {
    let mut files: Vec<(String, PathBuf)> = Vec::new();
    let mut stack_bb = 100u32;
    let mut with_ranges = false;
    let mut out_path: Option<PathBuf> = None;
    let mut sequences: Option<PathBuf> = None;
    let mut rules = ReadRules::default();
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut i = 0;
    while i < args.len() {
        let value = args.get(i + 1).cloned().unwrap_or_default();
        match args[i].as_str() {
            "--file" => {
                let (n, f) = value.split_once('=').expect("--file NAME=FILE");
                files.push((n.to_string(), PathBuf::from(f)));
            }
            "--stack-bb" => stack_bb = value.parse().expect("--stack-bb N"),
            "--ranges" => with_ranges = value == "on",
            "--out" => out_path = Some(PathBuf::from(value)),
            "--sequences" => sequences = Some(PathBuf::from(value)),
            "--read" => rules = ReadRules::parse(&value).expect("--read RULES"),
            other => panic!("unknown argument {other}"),
        }
        i += 2;
    }
    let cat = match &sequences {
        None => catalogue(stack_bb),
        Some(path) => std::fs::read_to_string(path)
            .expect("the sequences")
            .lines()
            .filter(|l| !l.trim().is_empty())
            .map(|l| parse_sequence(l.trim()).expect("a sequence"))
            .collect(),
    };
    let mut result = serde_json::Map::new();
    result.insert("stack_bb".into(), json!(stack_bb));
    result.insert("read".into(), json!(rules.name()));
    result.insert("sequences".into(), json!(cat.len()));
    let mut per_file = serde_json::Map::new();
    for (name, path) in &files {
        let bp = TableBlueprint::open(path, None, Load::Read)
            .expect("a table strategy file")
            .with_read_rules(rules);
        let seqs: Vec<Value> = cat.iter().map(|q| audit(&bp, q, stack_bb)).collect();
        let mut f = json!({"file": path.display().to_string(), "sequences": seqs});
        if with_ranges {
            f["ranges"] = ranges(&bp, stack_bb);
        }
        per_file.insert(name.clone(), f);
        eprintln!("{name}: {} sequences", cat.len());
    }
    result.insert("files".into(), Value::Object(per_file));
    let text = serde_json::to_string(&Value::Object(result)).expect("json");
    match out_path {
        Some(p) => std::fs::write(p, text + "\n").expect("written"),
        None => println!("{text}"),
    }
    let _ = (BTN, UTG);
}

//! Packs a heads-up strategy file for a page on which a person plays against it in the browser (`tools/heads_up/page`).
//!
//! ```text
//! heads-up-page --strategy FILE --tables DIR --out DIR --seed N [--deals 10000]
//! heads-up-page --strategy FILE --tables DIR --against NAME[,NAME...] --seed N [--deals 200000]     what it wins from them in our arena
//! ```
//!
//! The page has no card tables: they are 139 MB. It gets hands that are dealt here instead, each with the card group of both players on every street, so it
//! only has to look up a group's chances. Everything is a JSON list with a record a line:
//!
//! | File | A record |
//! | --- | --- |
//! | `tree.json` | A decision point, in the file's order: `[player, street, moves]`. 0 is the button (the small blind), 1 the big blind. A move is `letter`, for a raise the chips it goes `to`, and after `>` the next decision point, or `!` if the hand ends there or no more bets can come |
//! | `s0.json` to `s3-N.json` | A card group's chances at all decision points of a street, in order: one letter a move, 0 to [`LEVELS`] |
//! | `deals.json` | `button's cards, big blind's cards, board` run together, then `;` and the button's four groups, `;` the big blind's, `;` who wins at a showdown (0, 1 or 2 for a tie), `;` and the names of the two hands |

use std::path::Path;

use abstract_game::{Bucketer, Next};
use blueprint::Blueprint;
use nlhe::{card_string, Action, Card, Rng, Street};
use serde_json::json;

type Outcome<T> = Result<T, Box<dyn std::error::Error>>;

/// A certain move has this many steps: 91 letters from `#` to `~` without the backslash.
const LEVELS: usize = 90;
/// How many card groups share a file, by street, so that no file is big and there aren't too many.
const TOGETHER: [usize; 4] = [169, 200, 10, 2];

fn letter(level: usize) -> char {
    let code = b'#' + level as u8;
    (if code < b'\\' { code } else { code + 1 }) as char
}

/// Chances as steps that add up to [`LEVELS`]: rounded down, and what is missing goes to the largest remainders.
fn steps(chances: &[f64]) -> Vec<usize> {
    let all: f64 = chances.iter().sum();
    let exact: Vec<f64> = chances.iter().map(|p| p / all * LEVELS as f64).collect();
    let mut out: Vec<usize> = exact.iter().map(|x| x.floor() as usize).collect();
    let mut order: Vec<usize> = (0..out.len()).collect();
    order.sort_by(|&a, &b| (exact[b] - exact[b].floor()).total_cmp(&(exact[a] - exact[a].floor())));
    let missing = LEVELS - out.iter().sum::<usize>();
    order.iter().take(missing).for_each(|&i| out[i] += 1);
    out
}

fn write(out: &Path, name: &str, lines: &[String]) -> Outcome<()> {
    std::fs::write(out.join(name), format!("[\n{}\n]\n", lines.join(",\n")))?;
    Ok(())
}

/// The file against each of these, both seats of every deal, all-in luck removed, 100 big blinds deep.
fn measure(file: &str, tables: &str, names: &str, deals: u64, seed: u64) -> Outcome<()> {
    let agent = |name: &str| search::agents::agent(name, 0, &nlhe::Rake::NONE);
    let bot = agent(&format!("blueprint:{file}?tables={tables}"))?;
    for name in names.split(',') {
        let report = arena::run_match(&arena::MatchConfig::new(&[0, 1], deals, seed), &[bot.clone(), agent(name)?])?;
        let won = &report.results[0];
        println!("{name}: {:+.1} +- {:.1} bb/100, {} hands", won.bb_per_100, won.se.unwrap_or(f64::NAN), report.hands);
    }
    Ok(())
}

fn work() -> Outcome<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let get = |name: &str| args.iter().position(|a| a == name).and_then(|i| args.get(i + 1)).cloned();
    let need = |name: &str| get(name).ok_or(format!("{name} is missing: the top of heads_up_page.rs has the options"));
    let (file, tables, seed) = (need("--strategy")?, need("--tables")?, need("--seed")?.parse::<u64>()?);
    if let Some(names) = get("--against") {
        return measure(&file, &tables, &names, get("--deals").map_or(Ok(200_000), |x| x.parse())?, seed);
    }
    let deals: usize = get("--deals").map_or(Ok(10_000), |x| x.parse())?;
    let out = need("--out")?;
    let out = Path::new(&out);
    std::fs::create_dir_all(out)?;
    let bot = Blueprint::load(Path::new(&file), Some(Path::new(&tables)))?;
    let (tree, cards) = (bot.game().tree(), bot.game().bucketer());

    let mut lines = vec![];
    for id in 0..tree.len() as u32 {
        let node = tree.node(id);
        let moves: Vec<String> = tree
            .edges(id)
            .iter()
            .map(|edge| {
                let what = match edge.action {
                    Action::Fold => "f".into(),
                    Action::Check => "x".into(),
                    Action::Call => "c".into(),
                    Action::RaiseTo(to) => format!("r{to}"),
                };
                match edge.next() {
                    Next::Decision(next) => format!("{what}>{next}"),
                    Next::End(_) => format!("{what}!"),
                }
            })
            .collect();
        lines.push(json!([node.player, node.street.index(), moves.join(" ")]).to_string());
    }
    write(out, "tree.json", &lines)?;

    for street in Street::ALL {
        let s = street.index();
        let nodes: Vec<u32> = (0..tree.len() as u32).filter(|&id| tree.node(id).street == street).collect();
        let groups = cards.num_buckets(street);
        let rows: Vec<String> = (0..groups)
            .map(|group| {
                let row: String = nodes
                    .iter()
                    .flat_map(|&id| {
                        let mut chances = vec![0.0; tree.edges(id).len()];
                        bot.strategy_into(id, group, &mut chances);
                        steps(&chances)
                    })
                    .map(letter)
                    .collect();
                json!(row).to_string()
            })
            .collect();
        for (k, part) in rows.chunks(TOGETHER[s]).enumerate() {
            let name = if rows.len() <= TOGETHER[s] { format!("s{s}.json") } else { format!("s{s}-{k}.json") };
            write(out, &name, part)?;
        }
    }

    let mut rng = Rng::new(seed);
    let mut lines = vec![];
    for _ in 0..deals {
        let mut deck: Vec<Card> = (0..52).collect();
        rng.shuffle(&mut deck);
        let hole = [[deck[0], deck[1]], [deck[2], deck[3]]];
        let board = &deck[4..9];
        let groups = hole.map(|h| [0, 3, 4, 5].map(|n| cards.bucket(h, &board[..n]).to_string()).join(","));
        let rank = hole.map(|h| {
            let seven: Vec<_> = h.iter().chain(board).map(|&c| eval::Card::from_index(c).expect("a card")).collect();
            eval::eval(&seven)
        });
        let winner = match rank[0].cmp(&rank[1]) {
            std::cmp::Ordering::Greater => 0,
            std::cmp::Ordering::Less => 1,
            std::cmp::Ordering::Equal => 2,
        };
        let shown: String = deck[..9].iter().map(|&c| card_string(c)).collect();
        let names = rank.map(|r| r.category().name());
        lines.push(json!(format!("{shown};{};{};{winner};{};{}", groups[0], groups[1], names[0], names[1])).to_string());
    }
    write(out, "deals.json", &lines)?;
    println!("{} decision points, {deals} hands, seed {seed}: {}", tree.len(), out.display());
    Ok(())
}

fn main() {
    if let Err(e) = work() {
        eprintln!("heads-up-page: {e}");
        std::process::exit(1);
    }
}

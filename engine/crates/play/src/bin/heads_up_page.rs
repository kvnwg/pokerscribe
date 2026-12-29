//! Packs a heads-up strategy file for a page on which a person plays against it in the browser (`tools/heads_up/page`).
//!
//! ```text
//! heads-up-page --strategy FILE --tables DIR --out DIR --seed N [--deals 10000]
//! heads-up-page --strategy FILE --tables DIR --against NAME[,NAME...] --seed N [--deals 200000]     what it wins from them in our arena
//! ```
//!
//! The page has no card tables: they are 139 MB. It gets hands that are dealt here instead, each with the card group of both players on every street, so it
//! only has to look up a group's chances. To explain a move it also needs the groups of the hands that somebody else could hold: those are in the `g` files.
//! Everything is a JSON list with a record a line:
//!
//! | File | A record |
//! | --- | --- |
//! | `tree.json` | A decision point, in the file's order: `[player, street, moves]`. 0 is the button (the small blind), 1 the big blind. A move is `letter`, for a raise the chips it goes `to`, and after `>` the next decision point, or `!` if the hand ends there or no more bets can come |
//! | `sS-N.json` | A decision point's chances, [`TOGETHER`] points of street S a file, in the tree's order: group after group, one letter a move, 0 to [`LEVELS`] |
//! | `deals.json` | `button's cards, big blind's cards, board` run together, then `;` and the button's four groups, `;` the big blind's, `;` who wins at a showdown (0, 1 or 2 for a tie), `;` and the names of the two hands |
//! | `g-N.json` | [`HANDS`] dealt hands a file: the groups of every two cards on the flop, on the turn and on the river, as [`groups_of_all`] writes them |
//! | `g.json` | The same before the board, one record |

use std::path::Path;

use abstract_game::{Bucketer, Next};
use blueprint::Blueprint;
use nlhe::{card_string, Action, Card, Rng, Street};
use serde_json::json;

type Outcome<T> = Result<T, Box<dyn std::error::Error>>;

/// A certain move has this many steps: 91 letters from `#` to `~` without the backslash.
const LEVELS: usize = 90;
/// How many decision points share a file, by street, so that no file is big and there aren't too many.
const TOGETHER: [usize; 4] = [100, 300, 300, 300];
/// How many dealt hands share a file with everybody's card groups.
const HANDS: usize = 100;

fn letter(level: usize) -> char {
    let code = b'#' + level as u8;
    (if code < b'\\' { code } else { code + 1 }) as char
}

/// A card group as one letter that JSON doesn't have to escape: from `#` without the backslash, and beyond `~` from U+00A1. `!` stays free.
fn group_letter(group: usize) -> char {
    char::from_u32(if group <= LEVELS { letter(group) as u32 } else { group as u32 + 70 }).expect("a letter")
}

/// The group of every two cards on this board. By ranks, the higher one first, from the aces down: one letter if all of them that can be there share a group,
/// otherwise `!` and a letter for each. Suits go c, d, h, s, those of the higher card first. Two cards of which one is on the board are left out.
fn groups_of_all(cards: &impl Bucketer, board: &[Card]) -> String {
    let mut out = String::new();
    for high in (0..13u8).rev() {
        for low in (0..=high).rev() {
            let mut row = vec![];
            for a in 0..4u8 {
                for b in 0..4u8 {
                    let two = [high * 4 + a, low * 4 + b];
                    if (high != low || a < b) && !two.iter().any(|c| board.contains(c)) {
                        row.push(group_letter(cards.bucket(two, board) as usize));
                    }
                }
            }
            match row.first() {
                Some(first) if row.iter().all(|x| x == first) => out.push(*first),
                Some(_) => {
                    out.push('!');
                    out.extend(row);
                }
                None => {}
            }
        }
    }
    out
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
        for (k, part) in nodes.chunks(TOGETHER[s]).enumerate() {
            let rows: Vec<String> = part
                .iter()
                .map(|&id| {
                    let row: String = (0..cards.num_buckets(street))
                        .flat_map(|group| {
                            let mut chances = vec![0.0; tree.edges(id).len()];
                            bot.strategy_into(id, group, &mut chances);
                            steps(&chances)
                        })
                        .map(letter)
                        .collect();
                    json!(row).to_string()
                })
                .collect();
            write(out, &format!("s{s}-{k}.json"), &rows)?;
        }
    }
    write(out, "g.json", &[json!(groups_of_all(cards, &[])).to_string()])?;

    let mut rng = Rng::new(seed);
    let (mut lines, mut others) = (vec![], vec![]);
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
        others.push(json!([3, 4, 5].map(|n| groups_of_all(cards, &board[..n]))).to_string());
        let names = rank.map(|r| r.category().name());
        lines.push(json!(format!("{shown};{};{};{winner};{};{}", groups[0], groups[1], names[0], names[1])).to_string());
    }
    write(out, "deals.json", &lines)?;
    for (k, part) in others.chunks(HANDS).enumerate() {
        write(out, &format!("g-{k}.json"), part)?;
    }
    println!("{} decision points, {deals} hands, seed {seed}: {}", tree.len(), out.display());
    Ok(())
}

fn main() {
    if let Err(e) = work() {
        eprintln!("heads-up-page: {e}");
        std::process::exit(1);
    }
}

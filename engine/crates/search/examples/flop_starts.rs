//! Preflop leaf tables for the flop starts that the preflop search at a table really asks for
//! (`docs/research/runs/preflop_search/README.md`). `search leaf --start flop` builds one for every flop start in a pot of two; the
//! search after a foreign size needs a small part of them.
//!
//! ```text
//! flop_starts need  --file FILE --tables DIR --who 'NAME[;NAME...]' --hands N --seed N [--read RULES] [--trigger 1] --out LIST
//! flop_starts build --file FILE --tables DIR --list LIST --deals N --seed N [--cover 1.0] [--threads 4] --out FILE.pfleaf
//! flop_starts shares --file FILE --tables DIR --list LIST --boards N --seed N [--cover 1.0] [--first N] [--threads 4] --out FILE [--beside FILE.pfleaf]
//! ```
//!
//! `need`: the file at one seat among five of each NAME, and one of them among five of the file. At every decision where the search
//! would start (its trigger in big blinds), each flop start its solve reads. LIST: "node count" lines, the most asked first. With a depth
//! between them (`patch_make --missing`), `shares` makes that start with so many hundredths of the pot behind instead of the file's own.
//! `build`: tables for the first nodes of LIST that hold `--cover` of what was asked, as `search leaf` builds them.
//! `shares`: for the patch, only what the flop is worth when both play on by the file ([`search::shares`]); `--first`: at most so many starts;
//! `--beside`: how far they are from the same starts in leaf tables.

use std::collections::HashMap;
use std::io;
use std::path::Path;
use std::sync::Mutex;

use abstract_game::Bucketer;
use blueprint::{Load, ReadRules, TableBlueprint};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Config, Rake, Rng, State, Street};
use rayon::prelude::*;
use search::cells::CellsInfo;
use search::leaf::{self, BuildConfig, Header, LeafGame, LeafPlan, LeafTables, Start};
use search::street::Kind;
use search::table_leaf::TableLeaves;
use search::table_preflop::{TablePreflop, TablePreflopSettings};

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let (job, words) = words.split_first().ok_or("need or build")?;
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: &str| args.get(key).copied().unwrap_or(usual).replace('_', "").parse::<f64>().map_err(|_| format!("{key}: a number"));
    let file = Path::new(need("--file")?);
    let read = ReadRules::parse(args.get("--read").copied().unwrap_or("never-all-in+near-all-in"))?;
    let bp = TableBlueprint::open(file, Some(Path::new(need("--tables")?)), Load::Map).map_err(|e| e.to_string())?.with_read_rules(read);
    let out = Path::new(need("--out")?);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", "4")? as usize).build().map_err(|e| e.to_string())?;
    match job.as_str() {
        "need" => {
            let settings = TablePreflopSettings { trigger_bb: number("--trigger", "1")?, iterations: 1, parallel: false, ..Default::default() };
            let who = need("--who")?.split(';').map(|n| Ok(search::agents::strategy(n)?.strategy)).collect::<Result<Vec<_>, String>>()?;
            pool.install(|| asked(bp, settings, &who, number("--hands", "100000")? as u64, need("--seed")?.parse().map_err(|_| "--seed: a number")?, out))
        }
        "build" | "shares" => pool.install(|| {
            let text = std::fs::read_to_string(need("--list")?).map_err(|e| e.to_string())?;
            let leaves = TableLeaves::new(&bp, Start::Flop);
            let own = |node: u32| leaves.leaf_at(node).map_or(0, |l| search::shares::depth(l.behind, l.pot));
            let line = |l: &str| {
                let words: Vec<u64> = l.split(' ').map(|w| w.trim().parse().expect("node [depth] count")).collect();
                let node = words[0] as u32;
                ((node, if words.len() == 3 { words[1] as u32 } else { own(node) }), words[words.len() - 1])
            };
            let all: Vec<((u32, u32), u64)> = text.lines().map(line).collect();
            let goal = number("--cover", "1")? * all.iter().map(|x| x.1 as f64).sum::<f64>();
            let (mut have, mut starts) = (0.0, vec![]);
            for (at, c) in all {
                // A table is read for depths up to a twentieth away.
                let near = |s: &&(u32, u32)| s.0 == at.0 && (f64::from(s.1) / f64::from(at.1)).ln().abs() < 0.04;
                if starts.iter().find(near).is_some() {
                    have += c as f64;
                } else if have < goal && starts.len() < number("--first", "1e9")? as usize {
                    have += c as f64;
                    starts.push(at);
                }
            }
            eprintln!("{} flop starts hold {:.1}% of what was asked", starts.len(), 100.0 * have * number("--cover", "1")? / goal);
            let mut nodes: Vec<u32> = starts.iter().map(|s| s.0).collect();
            nodes.sort_unstable();
            nodes.dedup();
            if job == "shares" {
                let from = std::time::Instant::now();
                eprintln!("{} of {} in pots of two", nodes.len(), leaves.leaves().len());
                let boards = number("--boards", "500")? as u64;
                let made = search::shares::shares(&leaves, &starts, boards, need("--seed")?.parse().map_err(|_| "--seed: a number")?, |n| {
                    if n % (boards / 10).max(1) == 0 {
                        eprintln!("{n} boards, {:.0} s", from.elapsed().as_secs_f64());
                    }
                });
                println!("{} flop starts, {boards} boards, {:.0} s", made.starts.len(), from.elapsed().as_secs_f64());
                if let Some(other) = args.get("--beside") {
                    beside(&made, &LeafTables::load(Path::new(other)).map_err(|e| e.to_string())?);
                }
                return made.save(out).map_err(|e| e.to_string());
            }
            let game = Some_ { all: TableLeaves::new(&bp, Start::Flop), nodes };
            eprintln!("{} flop starts of {} in pots of two", game.nodes.len(), game.all.leaves().len());
            let config = BuildConfig { deals: number("--deals", "1000000")? as u64, seed: need("--seed")?.parse().map_err(|_| "--seed: a number")?, start: Start::Flop, ..Default::default() };
            let from = std::time::Instant::now();
            let tables: LeafTables = leaf::build(&game, file, &config, |n| eprintln!("{n} deals, {:.0} s", from.elapsed().as_secs_f64())).map_err(|e| e.to_string())?;
            let h: &Header = &tables.header;
            println!("{} flop starts, {} deals, {:?} a cell, {:.0} s", h.nodes.len(), h.deals, h.cell_deals, h.seconds);
            tables.save(out).map_err(|e| e.to_string())
        }),
        _ => Err("need or build".into()),
    }
}

/// How far apart two tables of the same start are, over all cells by how often they are dealt.
fn beside(made: &search::shares::Shares, tables: &LeafTables) {
    let pairs = &search::preflop::class_tables().pairs;
    let (mut all, mut n) = ([0.0f64; 3], 0.0);
    for &at in &made.starts {
        let (Some(a), Some(b)) = (made.at(at), tables.node(at.0)) else { continue };
        let (mut one, mut weight) = ([0.0f64; 3], 0.0);
        let mut rows = vec![(0.0, 0.0); 169];
        for (cell, w) in pairs.iter().enumerate() {
            let d = f64::from(a[cell] - b.get(cell / 169, cell % 169, 0));
            (one[0], one[1], weight) = (one[0] + w * d, one[1] + w * d * d, weight + w);
            rows[cell / 169].0 += w * d;
            rows[cell / 169].1 += w;
        }
        one[2] = rows.iter().map(|r| r.1 * (r.0 / r.1) * (r.0 / r.1)).sum::<f64>();
        all.iter_mut().zip(one).for_each(|(s, x)| *s += x / weight);
        n += 1.0;
    }
    println!(
        "beside {n} leaf tables, in pots: mean {:+.4}, a pair of hands {:.4}, a hand against any other {:.4} (roots of mean squares)",
        all[0] / n, (all[1] / n).sqrt(), (all[2] / n).sqrt()
    );
}

/// Some of the flop starts.
struct Some_<'a, B> {
    all: TableLeaves<'a, B>,
    nodes: Vec<u32>,
}

impl<'a, B: Bucketer + Sync> LeafGame for Some_<'a, B> {
    type Bucketer = <TableLeaves<'a, B> as LeafGame>::Bucketer;
    type Payoffs = <TableLeaves<'a, B> as LeafGame>::Payoffs;
    fn deal_bucketer(&self) -> &Self::Bucketer {
        self.all.deal_bucketer()
    }
    fn leaf_nodes(&self, _: Start) -> Vec<u32> {
        self.nodes.clone()
    }
    fn leaf_plan(&self, _: Start) -> LeafPlan {
        LeafPlan { keys: self.nodes.clone(), solve_at: self.nodes.clone(), groups: None }
    }
    fn leaf_cells(&self, start: Start) -> usize {
        self.all.leaf_cells(start)
    }
    fn leaf_cells_info(&self) -> Option<CellsInfo> {
        self.all.leaf_cells_info()
    }
    fn committed_and_pot(&self, node: u32) -> (f64, f64) {
        self.all.committed_and_pot(node)
    }
    fn big_blind(&self) -> nlhe::Chips {
        self.all.big_blind()
    }
    fn payoffs(&self, rake: &Rake) -> io::Result<Self::Payoffs> {
        self.all.payoffs(rake)
    }
    fn walk<const RAKED: bool>(&self, p: &Self::Payoffs, node: u32, deal: &leaf::Deal, lanes: usize, out: &mut [f64; leaf::MAX_LANES], paid: &mut [f64; leaf::MAX_LANES]) {
        self.all.walk::<RAKED>(p, node, deal, lanes, out, paid)
    }
}

fn asked(bp: TableBlueprint<std::sync::Arc<blueprint::Buckets>>, settings: TablePreflopSettings, who: &[search::agents::Shared], hands: u64, seed: u64, out: &Path) -> Result<(), String> {
    let none = Header {
        nodes: vec![],
        buckets: 169,
        start: Start::Flop,
        lanes: leaf::MODICUM_LANES,
        deals: 0,
        seed: 0,
        bias: leaf::BIAS,
        prior_deals: leaf::PRIOR_DEALS,
        strategy: String::new(),
        strategy_hash: String::new(),
        cell_deals: [0; 3],
        seconds: 0.0,
        rake: blueprint::RakeInfo::of(&Rake::NONE),
        groups: None,
        cells: None,
    };
    let bp = std::sync::Arc::new(bp);
    let agent = TablePreflop::new(bp.clone(), Some(std::sync::Arc::new(LeafTables::new(none, vec![]))), Some(settings))?;
    let found: Mutex<HashMap<u32, u64>> = Mutex::default();
    let starts = Mutex::new([0u64; 2]);
    for (w, five) in who.iter().enumerate() {
        for lone in [false, true] {
            (0..hands).into_par_iter().for_each(|h| {
                let config = Config::new(&[10_000; 6], 50, 100, 0, h as usize % 6).expect("a table");
                let own = arena::mix(arena::mix(seed, w as u64), 2 * h + u64::from(lone));
                let mut state = State::from_seed(&config, own);
                let mut rng = Rng::new(arena::mix(own, 1));
                while let Some(seat) = state.current_player().filter(|_| state.street() == Street::Preflop) {
                    let public = PublicState::new(&state);
                    let ours = (seat == 0) != lone;
                    let mut probs = ActionProbs::new();
                    if ours {
                        bp.action_probs(&public, state.hole_cards(seat), &mut probs);
                        starts.lock().unwrap()[0] += 1;
                        if let Some(plan) = agent.plan(&public) {
                            starts.lock().unwrap()[1] += 1;
                            let mut nodes = vec![];
                            for n in plan.solve.tree.nodes.iter().filter(|n| matches!(n.kind, Kind::End)) {
                                nodes.extend(bp.decision_points_mapped(&PublicState::new(&n.state)).into_iter().map(|x| x.0));
                            }
                            let mut f = found.lock().unwrap();
                            nodes.into_iter().for_each(|n| *f.entry(n).or_default() += 1);
                        }
                    } else {
                        five.action_probs(&public, state.hole_cards(seat), &mut probs);
                    }
                    let u = (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64;
                    state.apply(probs.sample(u).expect("a play")).expect("a legal move");
                }
            });
        }
    }
    let mut all: Vec<(u32, u64)> = found.into_inner().unwrap().into_iter().collect();
    all.sort_unstable_by_key(|x| (std::cmp::Reverse(x.1), x.0));
    let [decisions, searched] = starts.into_inner().unwrap();
    println!("{decisions} decisions of ours before the flop, {searched} searched, {} flop starts asked for", all.len());
    std::fs::write(out, all.iter().map(|(n, c)| format!("{n} {c}\n")).collect::<String>()).map_err(|e| e.to_string())
}

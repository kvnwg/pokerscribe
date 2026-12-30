//! A map of where our bot leaves money among strong players: at each of its decisions, what the best move wins more than its own if it plays on as before
//! (`docs/research/runs/strong_map/README.md`). The method is that of `three_in` (branch `claude/yardstick-2`): the others' hands are drawn as they can
//! be by their own strategy, every move of the file's menu is played out on the same draws, and the move is picked on other draws than those that pay for it.
//!
//! ```text
//! strong_map --file NAME --others NAME --helpers 'NAME[;NAME...]' --part before|two|many|played --seed N [--first 0] [--hands 1000] [--threads 4]
//!      [--draws 4000]          before the flop the most play-outs a move for a spot of --often (more by the root of how often it comes, up to 16 times), after it as many as this
//!      [--often 100]           before the flop: a spot that came up more rarely is taken by chance and counts for this often
//!      [--bot NAME]            after the flop: plays seat 0, and the map also says what is left by its moves; the file plays on in the play-outs
//!      [--also 'NAME[;NAME...]']  other strategies that are asked at the same decisions and play nothing: their moves stand in `c`, and every move of theirs is paid too;
//!                              in `w` what each helper says that every move is worth
//!      [--from 1]              after the flop: only decisions from this street on (3: the river)
//!      [--again ROWS]          no hands of its own: the decisions of these rows (same --seed, --part and --draws) once more, on the same draws;
//!                              without --bot, against the mix `b` that stands in them, so that nobody has to think again
//! ```
//!
//! The file sits in seat 0 with the button going round, `--others` in the five other seats. `--helpers` are other strong strategies: each picks a move as well, by
//! what the others would hold and do if they were it, and that move is paid by the real others. What only wins against one of them is a hole of theirs; what
//! a helper finds too is more likely our own mistake. With our own file as a helper it is what our bot could work out without knowing anybody.
//!
//! - `before`: `--hands` hands are played before the flop without any play-outs, and every spot (all moves so far, and the two cards but for their suits) is counted. Then
//!   each spot is judged once, with play-outs that stop early where the answer is plain. `k` is how often it counts, `came` how often it came.
//! - `two`, `many`: every decision after the flop on a street that began with two players in, or with more, is judged where it comes up.
//! - `played`: nothing is judged, the file plays the same hands to the end, a line for each: where its first move before the flop was and what it won (`check.py`).
//!
//! A JSON line for each: the spot, every move with the file's chance of it (`p`, and the bot's `b`), what it is worth in big blinds (`v`, on the draws that pay), the
//! moves picked by the others' own draws (`x`) and by each helper's (`y`), and in `file` what these win more than the file's mix (`own`, `cross`, with their errors) and how far each was
//! ahead on the draws that picked it, with the error of that (`seen`, `helped`): a little too much, as `own` is a little too little. In `bot` the same against the bot's mix. `t`: seconds that the helpers took.

use std::collections::HashMap;
use std::sync::Arc;

use lbr::{combo_cards, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, Config, Deal, EvalRanker, Rng, State, Street};
use rayon::prelude::*;
use search::cards::mix;
use search::table::ActionModel;
use search::real::{board_at, config, rebuild, street_start};
use serde_json::{json, Value};

const HERO: usize = 0;
const PLAYERS: usize = 6;
type Shared = Arc<dyn Strategy + Send + Sync>;

/// Who sits in the other seats. `reads`: how a move is read that they may not make themselves (the helper's: by its two nearest sizes); without it, by their own chance of it.
struct Them {
    plays: Shared,
    reads: Option<Arc<dyn ActionModel + Send + Sync>>,
}

fn unit(rng: &mut Rng) -> f64 {
    (rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64
}

/// A move of a strategy's own, drawn by its chances.
fn plays(who: &Shared, state: &State, seat: usize, rng: &mut Rng, probs: &mut ActionProbs) -> Action {
    probs.clear();
    who.action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
    probs.sample(unit(rng)).expect("somebody decides")
}

/// By seat: every hand's chance to do what the seat did, summed up as it goes. `None` if one of them never does it.
fn hands(state: &State, others: &Them) -> Option<Vec<Vec<f64>>> {
    let all: Vec<[Card; 2]> = (0..NUM_COMBOS).map(combo_cards).collect();
    let mut at = rebuild(&config(&PublicState::new(state)), &[], state.board());
    let mut out = vec![vec![1.0; NUM_COMBOS]; PLAYERS];
    for m in state.history() {
        let seat = m.seat as usize;
        if seat != HERO {
            // Only hands that the board leaves are asked for.
            let board = at.board().to_vec();
            let live: Vec<usize> = (0..NUM_COMBOS).filter(|&c| out[seat][c] > 0.0 && !all[c].iter().any(|x| board.contains(x))).collect();
            let list: Vec<[Card; 2]> = live.iter().map(|&c| all[c]).collect();
            let mut p = vec![0.0; list.len()];
            match &others.reads {
                Some(file) => file.probs(&PublicState::new(&at), m.action, &list, &mut p),
                None => others.plays.action_prob_for_range(&PublicState::new(&at), m.action, &list, &mut p),
            }
            let mut next = vec![0.0; NUM_COMBOS];
            live.iter().zip(&p).for_each(|(&c, p)| next[c] = out[seat][c] * p);
            out[seat] = next;
        }
        at.apply(m.action).expect("it was played");
    }
    let sums: Vec<Vec<f64>> = out.iter().map(|w| w.iter().scan(0.0, |s, &x| { *s += x; Some(*s) }).collect()).collect();
    sums.iter().all(|s: &Vec<f64>| s[NUM_COMBOS - 1] > 1e-9).then_some(sums)
}

/// One way the others' hands and the rest of the board can be.
fn deal(state: &State, sums: &[Vec<f64>], rng: &mut Rng) -> Option<Deal> {
    let (board, own) = (state.board(), state.hole_cards(HERO));
    let before = board.iter().chain(&own).fold(0u64, |u, &c| u | 1 << c);
    'again: for _ in 0..20_000 {
        let (mut used, mut hole) = (before, [own; PLAYERS]);
        for seat in 1..PLAYERS {
            let x = unit(rng) * sums[seat][NUM_COMBOS - 1];
            let hand = combo_cards(sums[seat].partition_point(|&s| s <= x).min(NUM_COMBOS - 1));
            let mask = 1u64 << hand[0] | 1 << hand[1];
            if used & mask != 0 {
                continue 'again;
            }
            used |= mask;
            hole[seat] = hand;
        }
        let mut five = [0; 5];
        five[..board.len()].copy_from_slice(board);
        for c in &mut five[board.len()..] {
            *c = loop {
                let x = (unit(rng) * 52.0) as Card;
                if used & 1 << x == 0 {
                    used |= 1 << x;
                    break x;
                }
            };
        }
        return Deal::new(&hole, five).ok();
    }
    None
}

/// What each move wins, in big blinds: draw by draw, all moves on the same draws. A move that is dropped gets no more of them.
struct Draws<'a> {
    state: &'a State,
    file: &'a Shared,
    others: &'a Them,
    sums: Vec<Vec<f64>>,
    moves: &'a [Action],
    rng: Rng,
    won: Vec<Vec<f32>>,
}

impl<'a> Draws<'a> {
    fn new(state: &'a State, file: &'a Shared, others: &'a Them, moves: &'a [Action], seed: u64) -> Option<Draws<'a>> {
        Some(Draws { state, file, others, sums: hands(state, others)?, moves, rng: Rng::new(seed), won: vec![Vec::new(); moves.len()] })
    }

    /// `n` draws more for the moves `of`.
    fn more(&mut self, n: usize, of: &[usize]) -> Option<()> {
        let cfg = config(&PublicState::new(self.state));
        let bb = self.state.big_blind() as f64;
        let mut probs = ActionProbs::new();
        for _ in 0..n {
            let deal = deal(self.state, &self.sums, &mut self.rng)?;
            let mut start = State::new(&cfg, deal).expect("a table");
            self.state.history().iter().for_each(|m| start.apply(m.action).expect("it was played"));
            let again = self.rng.next_u64();
            for &a in of {
                let (mut s, mut rng) = (start.clone(), Rng::new(again));
                s.apply(self.moves[a]).expect("a move of its own");
                let won = loop {
                    if s.is_folded(HERO) {
                        break -(s.committed()[HERO] as f64);
                    }
                    let Some(seat) = s.current_player() else { break s.payouts(&EvalRanker).expect("over")[HERO] as f64 };
                    let action = plays(if seat == HERO { self.file } else { &self.others.plays }, &s, seat, &mut rng, &mut probs);
                    s.apply(action).expect("a move");
                };
                self.won[a].push((won / bb) as f32);
            }
        }
        Some(())
    }

    fn mean(&self, a: usize) -> f64 {
        self.won[a].iter().map(|&x| x as f64).sum::<f64>() / self.won[a].len().max(1) as f64
    }

    /// How much more `a` wins than a mix of moves, on the draws that all of them have, and the error of that.
    fn ahead(&self, a: usize, mix: &[(usize, f64)]) -> (f64, f64) {
        let n = mix.iter().map(|m| self.won[m.0].len()).chain([self.won[a].len()]).min().unwrap_or(0);
        let (mut sum, mut squares) = (0.0, 0.0);
        for i in 0..n {
            let x = self.won[a][i] as f64 - mix.iter().map(|&(m, p)| p * self.won[m][i] as f64).sum::<f64>();
            sum += x;
            squares += x * x;
        }
        let n = n.max(2) as f64;
        (sum / n, ((squares / n - (sum / n).powi(2)).max(0.0) / (n - 1.0)).sqrt())
    }

    /// The best move, after no more than `most` draws a move: 500 for each, then twice as many as long as two moves are close. `keep` are played on with to the end.
    fn best(&mut self, most: usize, keep: &[usize]) -> Option<usize> {
        let mut left: Vec<usize> = (0..self.moves.len()).collect();
        let mut n = 500.min(most);
        self.more(n, &left)?;
        loop {
            let best = *left.iter().max_by(|&&a, &&b| self.mean(a).total_cmp(&self.mean(b))).expect("a move");
            let close: Vec<usize> = left.iter().copied().filter(|&a| a != best && { let (d, e) = self.ahead(best, &[(a, 1.0)]); d < 4.0 * e }).collect();
            if close.is_empty() || 2 * n > most {
                return Some(best);
            }
            left = (0..self.moves.len()).filter(|a| *a == best || close.contains(a) || keep.contains(a)).collect();
            self.more(n, &left)?;
            n *= 2;
        }
    }
}

struct Map {
    file: Shared,
    others: Them,
    helpers: Vec<Them>,
    bot: Option<Shared>,
    also: Vec<Shared>,
    menus: abstract_game::TableMenus,
    draws: usize,
}

fn name(action: Action) -> String {
    match action {
        Action::Fold => "f".into(),
        Action::Check => "x".into(),
        Action::Call => "c".into(),
        Action::RaiseTo(to) => format!("r{to}"),
    }
}

impl Map {
    /// What there is at a decision of seat 0. `None` if there is only one move.
    /// `played`: the bot's mix here, known from an earlier row; else the bot is asked.
    fn look(&self, state: &State, seed: u64, race: Option<usize>, played: Option<Vec<(Action, f64)>>) -> Option<Value> {
        let public = PublicState::new(state);
        let mut probs = ActionProbs::new();
        self.file.action_probs(&public, state.hole_cards(HERO), &mut probs);
        // All the moves of the file's menu here, also those that it never makes with this hand.
        let (mut menu, mut mine) = (Vec::new(), probs.as_slice().to_vec());
        abstract_game::Offers::offer(&self.menus, state, &mut menu);
        let bots = played.or_else(|| self.bot.as_ref().map(|bot| {
            probs.clear();
            bot.action_probs(&public, state.hole_cards(HERO), &mut probs);
            probs.as_slice().to_vec()
        }));
        let also: Vec<Vec<(Action, f64)>> = self.also.iter().map(|its| {
            probs.clear();
            its.action_probs(&public, state.hole_cards(HERO), &mut probs);
            probs.as_slice().to_vec()
        }).collect();
        menu.extend(bots.iter().chain(&also).flatten().map(|m| m.0));
        for a in menu {
            if mine.iter().all(|m| m.0 != a) && state.legal_actions().allows(a) {
                mine.push((a, 0.0));
            }
        }
        if mine.len() < 2 {
            return None;
        }
        let moves: Vec<Action> = mine.iter().map(|x| x.0).collect();
        let shares = |m: &[(Action, f64)]| -> Vec<(usize, f64)> { m.iter().filter(|x| x.1 > 0.0).map(|x| (moves.iter().position(|&a| a == x.0).expect("in the list"), x.1)).collect() };
        let (file, bot) = (shares(&mine), bots.as_deref().map(shares));
        let also: Vec<_> = also.iter().map(|m| shares(m)).collect();
        let used: Vec<usize> = (0..moves.len()).filter(|&a| file.iter().chain(bot.iter().chain(&also).flatten()).any(|m| m.0 == a)).collect();
        let every: Vec<usize> = (0..moves.len()).collect();

        // The move that the draws of `them` pick, and how far it is ahead of the file's mix (and of the bot's) on these same draws.
        let pick = |them: &Them, seed: u64| -> Option<(usize, usize, (f64, f64), (f64, f64), Vec<f64>)> {
            let mut its = Draws::new(state, &self.file, them, &moves, seed)?;
            let best = match race {
                Some(most) => its.best(most, &used)?,
                None => {
                    its.more(self.draws, &every)?;
                    (0..moves.len()).max_by(|&a, &b| its.mean(a).total_cmp(&its.mean(b)))?
                }
            };
            Some((best, its.won[best].len(), its.ahead(best, &file), bot.as_ref().map_or((0.0, 0.0), |b| its.ahead(best, b)), (0..moves.len()).map(|a| its.mean(a)).collect()))
        };
        let (x, n, seen, seen_bot, _) = pick(&self.others, mix(seed ^ 1))?;
        // Somebody else's idea of the same spot. If it says that nobody could come here, the file's move stands.
        let asking = std::time::Instant::now();
        let helped: Vec<_> = self.helpers.iter().enumerate().map(|(i, them)| pick(them, mix(seed ^ 2 ^ (i as u64) << 8))).collect();
        let asking = asking.elapsed().as_secs_f64();
        let mut asked: Vec<usize> = used.iter().copied().chain([x]).chain(helped.iter().flatten().map(|h| h.0)).collect();
        asked.sort_unstable();
        asked.dedup();
        let mut pays = Draws::new(state, &self.file, &self.others, &moves, mix(seed ^ 3))?;
        if asked.len() > 1 {
            pays.more(n.max(self.draws / 2), &asked)?;
        }
        let round = |x: f64| (x * 1e4).round() / 1e4;
        // For a mix of moves: what the others' own pick wins more, and what each helper's does, each with how far it was ahead where it was picked.
        let two = |v: (f64, f64)| json!([round(v.0), round(v.1)]);
        let against = |mix: &[(usize, f64)], seen: (f64, f64), of_file: bool| {
            json!({"own": two(pays.ahead(x, mix)), "seen": two(seen), "cross": helped.iter().map(|h| h.as_ref().map(|h| two(pays.ahead(h.0, mix)))).collect::<Vec<_>>(),
                "helped": helped.iter().map(|h| h.as_ref().map(|h| two(if of_file { h.2 } else { h.3 }))).collect::<Vec<_>>()})
        };

        let street = state.street();
        let here = &state.history()[street_start(state.history(), street)..];
        let raises = here.iter().filter(|m| matches!(m.action, Action::RaiseTo(_))).count();
        let began = if street == Street::Preflop { PLAYERS as u32 } else { rebuild(&config(&public), &state.history()[..state.history().len() - here.len()], board_at(state.board(), street)).active_mask().count_ones() };
        let bb = state.big_blind() as f64;
        let chips = |x: nlhe::Chips| round(x as f64 / bb);
        let cards = |c: &[Card]| c.iter().map(|&c| format!("{}{}", b"23456789TJQKA"[(c / 4) as usize] as char, b"cdhs"[(c % 4) as usize] as char)).collect::<String>();
        let mut line = json!({
            "street": street.index(), "at": (HERO + PLAYERS - state.button()) % PLAYERS, "began": began, "left": state.active_mask().count_ones(), "raises": raises,
            "calls": here.iter().filter(|m| m.action == Action::Call).count(), "mine": here.iter().filter(|m| m.seat as usize == HERO).count(),
            "pot": chips(state.pot()), "call": chips(state.max_bet() - state.bets()[HERO]), "behind": chips(state.stacks()[HERO]),
            "cards": cards(&state.hole_cards(HERO)), "board": cards(state.board()), "line": state.history().iter().map(|m| name(m.action)).collect::<Vec<_>>().join(" "),
            "moves": moves.iter().map(|&a| name(a)).collect::<Vec<_>>(), "p": mine.iter().map(|m| round(m.1)).collect::<Vec<_>>(),
            "v": every.iter().map(|&a| if asked.contains(&a) && asked.len() > 1 { json!(round(pays.mean(a))) } else { Value::Null }).collect::<Vec<_>>(),
            "x": x, "y": helped.iter().map(|h| h.as_ref().map(|h| h.0)).collect::<Vec<_>>(), "n": n, "t": round(asking), "file": against(&file, seen, true),
        });
        if let Some(bot) = &bot {
            let mut b = vec![0.0; moves.len()];
            bot.iter().for_each(|&(a, p)| b[a] = round(p));
            line["b"] = json!(b);
            line["bot"] = against(bot, seen_bot, false);
        }
        if !also.is_empty() {
            line["c"] = json!(also.iter().map(|its| {
                let mut c = vec![0.0; moves.len()];
                its.iter().for_each(|&(a, p)| c[a] = round(p));
                c
            }).collect::<Vec<_>>());
            line["w"] = json!(helped.iter().map(|h| h.as_ref().map(|h| h.4.iter().map(|&w| round(w)).collect::<Vec<_>>())).collect::<Vec<_>>());
        }
        Some(line)
    }
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = args.chunks_exact(2).map(|x| (x[0].as_str(), x[1].as_str())).collect();
    let number = |k: &str, d: u64| args.get(k).map_or(Ok(d), |v| v.parse::<u64>().map_err(|_| format!("{k} {v}: a number")));
    let need = |k: &str| args.get(k).copied().ok_or(format!("{k} is missing"));
    let opened = search::agents::strategy(need("--file")?)?;
    let table = opened.table.clone().or(opened.patched.as_ref().map(|x| x.1.clone())).ok_or("--file: one of our files")?;
    let open = |k: &str| Ok::<Shared, String>(search::agents::strategy(need(k)?)?.strategy);
    let helpers = need("--helpers")?.split(';').filter(|x| !x.is_empty()).map(|name| {
        let its = search::agents::strategy(name)?;
        let reads = its.table.clone().map(|t| t as Arc<dyn ActionModel + Send + Sync>).or(its.patched.as_ref().map(|(p, f)| Arc::new(search::patch::Reader { patched: p.clone(), file: f.clone() }) as _));
        Ok(Them { plays: its.strategy, reads })
    }).collect::<Result<Vec<_>, String>>()?;
    let bot = args.contains_key("--bot").then(|| open("--bot")).transpose()?;
    let also = args.get("--also").map_or(Ok(Vec::new()), |names| names.split(';').map(|n| search::agents::strategy(n).map(|x| x.strategy)).collect::<Result<Vec<Shared>, String>>())?;
    let map = Map { file: opened.strategy, others: Them { plays: open("--others")?, reads: None }, helpers, bot, also, menus: table.game().menus().clone(), draws: number("--draws", 4000)? as usize };
    let (seed, first, count, often, part) = (need("--seed")?.parse::<u64>().map_err(|_| "--seed")?, number("--first", 0)?, number("--hands", 1000)?, number("--often", 100)?.max(1), need("--part")?);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", 4)? as usize).build().map_err(|e| e.to_string())?;
    let since = number("--from", 1)?;
    let game = |hand: u64| Config::new(&[10_000; PLAYERS], 50, 100, 0, (hand % PLAYERS as u64) as usize).expect("a table");
    let start = |hand: u64| (State::from_seed(&game(hand), mix(mix(seed) ^ hand)), Rng::new(mix(mix(seed ^ 0x7468_7265) ^ hand)));
    let begun = std::time::Instant::now();
    let hero = map.bot.as_ref().unwrap_or(&map.file);
    let won = std::sync::Mutex::new((0.0, 0.0));
    let count_won = |state: &State| {
        let x = state.payouts(&EvalRanker).expect("over")[HERO] as f64 / 100.0;
        let mut won = won.lock().expect("no thread has died");
        won.0 += x;
        won.1 += x * x;
    };
    let mut hands_there = count;
    match part {
        "before" => {
            type Spots = HashMap<(u8, Vec<Action>, [Card; 2]), u64>;
            let spots: Spots = pool.install(|| {
                (first..first + count).into_par_iter().fold(Spots::new, |mut spots, hand| {
                    let ((mut state, mut rng), mut probs) = (start(hand), ActionProbs::new());
                    while let Some(seat) = state.current_player() {
                        if state.street() != Street::Preflop {
                            break;
                        }
                        if seat == HERO {
                            // The same two cards but for their suits are the same hand here.
                            let [a, b] = state.hole_cards(HERO);
                            let (hi, lo, suited) = ((a / 4).max(b / 4), (a / 4).min(b / 4), a % 4 == b % 4);
                            let own = [hi * 4, lo * 4 + u8::from(!suited)];
                            *spots.entry((state.button() as u8, state.history().iter().map(|m| m.action).collect(), own)).or_default() += 1;
                        }
                        let action = plays(if seat == HERO { &map.file } else { &map.others.plays }, &state, seat, &mut rng, &mut probs);
                        state.apply(action).expect("a move");
                    }
                    spots
                }).reduce(Spots::new, |mut a, b| { b.into_iter().for_each(|(k, n)| *a.entry(k).or_default() += n); a })
            });
            // A rare spot is taken with a chance as large as its share of `often`, and then counts for that often.
            let mut list: Vec<_> = spots.iter().collect();
            list.sort_unstable_by_key(|(k, _)| (k.0, k.1.iter().map(|&a| name(a)).collect::<Vec<_>>(), k.2));
            let taken: Vec<_> = list.iter().enumerate().filter_map(|(i, (k, &n))| (n >= often || mix(mix(seed ^ 0x7461_6b65) ^ i as u64) % often < n).then_some((i, *k, n, n.max(often)))).collect();
            eprintln!("{} decisions in {count} hands, {} spots, {} taken, after {:.0} s", spots.values().sum::<u64>(), spots.len(), taken.len(), begun.elapsed().as_secs_f64());
            pool.install(|| {
                taken.into_par_iter().with_max_len(1).for_each(|(i, (button, line, own), came, k)| {
                    let cfg = Config::new(&[10_000; PLAYERS], 50, 100, 0, *button as usize).expect("a table");
                    let free: Vec<Card> = (0..52).filter(|c| !own.contains(c)).collect();
                    let hole: Vec<[Card; 2]> = (0..PLAYERS).map(|s| if s == HERO { *own } else { [free[2 * s], free[2 * s + 1]] }).collect();
                    let mut state = State::new(&cfg, Deal::new(&hole, [free[20], free[21], free[22], free[23], free[24]]).expect("no card twice")).expect("a table");
                    line.iter().for_each(|&a| state.apply(a).expect("it was played"));
                    if let Some(mut x) = map.look(&state, mix(mix(seed ^ 0x6472_6177) ^ i as u64), Some((map.draws as f64 * (k as f64 / often as f64).sqrt().min(16.0)) as usize), None) {
                        x["k"] = json!(k);
                        x["came"] = json!(came);
                        println!("{x}");
                    }
                })
            });
        }
        "two" | "many" if args.contains_key("--again") => {
            let text = std::fs::read_to_string(need("--again")?).map_err(|e| e.to_string())?;
            let rows: Vec<Value> = text.lines().map(serde_json::from_str).collect::<Result<_, _>>().map_err(|e| e.to_string())?;
            hands_there = rows.iter().find(|x| x["done"] == json!(true)).and_then(|x| x["hands"].as_u64()).unwrap_or(count);
            let rows: Vec<&Value> = rows.iter().filter(|x| x["street"].as_u64().is_some_and(|s| s >= since)).collect();
            pool.install(|| {
                rows.into_par_iter().with_max_len(1).for_each(|row| {
                    let hand = row["hand"].as_u64().expect("a row after the flop");
                    let (mut state, _) = start(hand);
                    let mut nth = 1;
                    let action = |word: &str| match word { "f" => Action::Fold, "x" => Action::Check, "c" => Action::Call, r => Action::RaiseTo(r[1..].parse().expect("a size")) };
                    for word in row["line"].as_str().expect("its moves").split(' ') {
                        nth += u64::from(state.current_player() == Some(HERO) && state.street() != Street::Preflop);
                        state.apply(action(word)).expect("it was played");
                    }
                    // What the bot did there stands in the row (rounded), so it needn't think again.
                    let played = row["b"].as_array().filter(|_| map.bot.is_none()).map(|b| {
                        let all: Vec<(Action, f64)> = row["moves"].as_array().expect("moves").iter().zip(b).map(|(m, p)| (action(m.as_str().expect("a move")), p.as_f64().expect("a chance"))).collect();
                        let sum: f64 = all.iter().map(|x| x.1).sum();
                        all.into_iter().map(|(a, p)| (a, p / sum)).filter(|x| x.1 > 0.0).collect()
                    });
                    if let Some(mut x) = map.look(&state, mix(mix(seed ^ 0x6472_6177) ^ hand) ^ nth, None, played) {
                        x["hand"] = json!(hand);
                        println!("{x}");
                    }
                })
            });
        }
        "two" | "many" => pool.install(|| {
            (0..count as usize).into_par_iter().with_max_len(1).map(|i| first + i as u64).for_each(|hand| {
                let ((mut state, mut rng), mut probs) = (start(hand), ActionProbs::new());
                let mut nth = 0;
                while let Some(seat) = state.current_player() {
                    if seat == HERO && state.street() != Street::Preflop {
                        let public = PublicState::new(&state);
                        let from = street_start(state.history(), state.street());
                        let began = rebuild(&config(&public), &state.history()[..from], board_at(state.board(), state.street())).active_mask().count_ones();
                        nth += 1;
                        if (began == 2) == (part == "two") && state.street().index() as u64 >= since {
                            if let Some(mut x) = map.look(&state, mix(mix(seed ^ 0x6472_6177) ^ hand) ^ nth, None, None) {
                                x["hand"] = json!(hand);
                                println!("{x}");
                            }
                        }
                    }
                    let action = plays(if seat == HERO { hero } else { &map.others.plays }, &state, seat, &mut rng, &mut probs);
                    state.apply(action).expect("a move");
                }
                count_won(&state);
            });
        }),
        // The same hands simply played to the end by the file, as a check of the figures above.
        "played" => pool.install(|| {
            (first..first + count).into_par_iter().for_each(|hand| {
                let ((mut state, mut rng), mut probs) = (start(hand), ActionProbs::new());
                let mut spot = Value::Null;
                while let Some(seat) = state.current_player() {
                    if seat == HERO && state.street() == Street::Preflop && spot.is_null() {
                        spot = json!(state.history().iter().map(|m| name(m.action)).collect::<Vec<_>>().join(" "));
                    }
                    let action = plays(if seat == HERO { &map.file } else { &map.others.plays }, &state, seat, &mut rng, &mut probs);
                    state.apply(action).expect("a move");
                }
                count_won(&state);
                let [a, b] = state.hole_cards(HERO);
                println!("{}", json!({"hand": hand, "at": (HERO + PLAYERS - state.button()) % PLAYERS, "line": spot, "cards": [a.max(b) / 4, a.min(b) / 4, u8::from(a % 4 == b % 4)],
                    "won": state.payouts(&EvalRanker).expect("over")[HERO] as f64 / 100.0}));
            });
        }),
        _ => return Err("--part before, two, many or played".into()),
    }
    let won = won.into_inner().expect("no thread has died");
    println!("{}", json!({"done": true, "part": part, "first": first, "hands": hands_there, "seconds": begun.elapsed().as_secs_f64(), "won": won.0, "squares": won.1}));
    Ok(())
}

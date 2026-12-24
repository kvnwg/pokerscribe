//! The gut players' tools. `gut play` seats five of them with any agent by name. The others make
//! the figures of README.md.

use std::collections::HashMap;
use std::sync::Mutex;
use std::time::Instant;

use arena::{mix, play_sessions, Agent, Player, SessionConfig, SessionRow, SessionSeen, View};
use exam::tables::Kind;
use gut::alike::Answers;
use gut::figures::{is_judged, Figures, NAMES};
use nlhe::{parse_card, Action, Card, Chips, Config, Deal, State};

const USAGE: &str = "usage:
  gut play --agent NAME[,NAME...] --seed N [--sessions 1000] [--hands 300] [--threads 0]
           five gut players and the agent: what it wins, in bb/100
  gut figures --seed N [--tables 400] [--hands 300] [--real data/real.json] [--only gut]
           how often they fold, call and raise, beside real people and the exam's three kinds
  gut spread --seed N [--tables 400] [--hands 300]
           how different the players are from each other
  gut moods --seed N [--tables 2000]
           what a big loss and one's own money in the pot do
  gut loses --seed N [--sessions 1000] [--agent tag]
           what a simple player wins from each kind of weak player
  gut apart --seed N [--tables 1000]
           how far the kinds are apart in the same spots with the same hands
  gut hands --seed N [--tables 1000]
           what they do with which hand
  gut speed --seed N [--sessions 400]
  gut real --hands FILE --out FILE
           counts real hands (tools/real_hands.py makes the file); only sums are written";

/// The seed the exam's own tables are taken from here: a tuning seed, used before for the same.
const EXAM_SEED: u64 = 1_316_603;

struct Args(Vec<String>);

impl Args {
    fn get(&self, key: &str) -> Option<&str> {
        let i = self.0.iter().position(|a| a == key)?;
        self.0.get(i + 1).map(String::as_str)
    }
    fn need(&self, key: &str) -> Result<&str, String> {
        self.get(key).ok_or(format!("{key} is missing\n{USAGE}"))
    }
    fn number(&self, key: &str, usual: u64) -> Result<u64, String> {
        self.get(key).map_or(Ok(usual), |x| x.parse().map_err(|_| format!("{key} {x} is not a number")))
    }
    fn seed(&self) -> Result<u64, String> {
        self.need("--seed")?.parse().map_err(|_| "--seed is a number".to_string())
    }
}

/// The kinds of players: the gut players and the exam's three.
const KINDS: [&str; 4] = ["gut", "formula", "amateur", "learned"];

fn six(kind: &str, seed: u64, number: u64) -> Vec<Agent> {
    match Kind::named(kind) {
        Some(kind) => exam::tables::players(kind, EXAM_SEED, number, 6).expect("a tuning seed"),
        None => gut::players(seed, number, 6),
    }
}

/// The player in the first place of every table: somebody new each session, like the other five.
struct First {
    kind: &'static str,
    seed: u64,
    now: Box<dyn Player>,
}

impl Player for First {
    fn begin_session(&mut self, session: u64) {
        self.now = six(self.kind, self.seed, session)[0].player();
        self.now.begin_session(session);
    }
    fn begin_hand(&mut self, view: &View<'_>) {
        self.now.begin_hand(view);
    }
    fn act(&mut self, view: &View<'_>) -> Action {
        self.now.act(view)
    }
    fn end_hand(&mut self, view: &View<'_>) {
        self.now.end_hand(view);
    }
}

/// Plays full tables of one kind (six of them, a new six each table) and tells `seen` every hand.
fn watch(kind: &'static str, seed: u64, tables: u64, hands: u32, seen: &(dyn Fn(SessionSeen<'_>) + Sync)) -> Result<Vec<SessionRow>, String> {
    let config = SessionConfig { hands, ..SessionConfig::new(seed, tables) };
    let first = Agent::new(kind, move || Box::new(First { kind, seed, now: six(kind, seed, 0)[0].player() }));
    play_sessions(&config, &[first], &|s| six(kind, seed, s).split_off(1), seen).map_err(|e| e.to_string())
}

fn mean(v: &[f64]) -> (f64, f64) {
    let n = v.len() as f64;
    let m = v.iter().sum::<f64>() / n;
    (m, (v.iter().map(|x| (x - m).powi(2)).sum::<f64>() / (n - 1.0) / n).sqrt())
}

fn play(args: &Args) -> Result<(), String> {
    let seed = args.seed()?;
    let names: Vec<&str> = args.need("--agent")?.split(',').collect();
    let arms = exam::play::open(&names)?;
    let config = SessionConfig {
        hands: args.number("--hands", 300)? as u32,
        threads: args.number("--threads", 0)? as usize,
        ..SessionConfig::new(seed, args.number("--sessions", 1000)?)
    };
    let started = Instant::now();
    let rows = play_sessions(&config, &arms, &|s| gut::table(seed, s), &|_| {}).map_err(|e| e.to_string())?;
    let illegal: u64 = rows.iter().flat_map(|r| &r.illegal).sum();
    println!("{} sessions of {} hands with five gut players, seed {seed}, {illegal} illegal moves, {:.0} s", rows.len(), config.hands, started.elapsed().as_secs_f64());
    for (a, name) in names.iter().enumerate() {
        let (m, se) = mean(&rows.iter().map(|r| r.bb_per_100[a]).collect::<Vec<_>>());
        println!("{name}: {m:+.1} ± {se:.1} bb/100");
    }
    Ok(())
}

fn counted(kind: &'static str, seed: u64, tables: u64, hands: u32) -> Result<Figures, String> {
    let all = Mutex::new(Figures::default());
    let rows = watch(kind, seed, tables, hands, &|s| {
        let mut one = Figures::default();
        one.add(&s.hand.state, |_| true, |_| true);
        all.lock().expect("no panics").merge(&one);
    })?;
    let illegal: u64 = rows.iter().flat_map(|r| &r.illegal).sum();
    if illegal > 0 {
        return Err(format!("{kind}: {illegal} illegal moves"));
    }
    Ok(all.into_inner().expect("no panics"))
}

fn real(path: &str) -> Result<[Vec<f64>; 2], String> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))?;
    let v: serde_json::Value = serde_json::from_str(&text).map_err(|e| e.to_string())?;
    let of = |key: &str| v[key]["percent"].as_array().map(|a| a.iter().filter_map(|x| x.as_f64()).collect()).ok_or(format!("{path}: no {key}"));
    Ok([of("everybody")?, of("loose")?])
}

fn figures(args: &Args) -> Result<(), String> {
    let (seed, tables, hands) = (args.seed()?, args.number("--tables", 400)?, args.number("--hands", 300)? as u32);
    let usual = concat!(env!("CARGO_MANIFEST_DIR"), "/data/real.json");
    let [all, loose] = real(args.get("--real").unwrap_or(usual))?;
    let mut columns = Vec::new();
    let kinds = if args.get("--only").is_some() { &KINDS[..1] } else { &KINDS };
    for kind in kinds {
        columns.push(counted(kind, seed, tables, hands)?.percent());
    }
    println!("{tables} tables a kind, {hands} hands each, seed {seed}; percent\n");
    println!("| | Real: everybody | Real: loose players | **gut** | {} |\n|---|---|---|---{}|", kinds[1..].join(" | "), "|---".repeat(kinds.len() - 1));
    let mut outside = 0;
    for (i, name) in NAMES.iter().enumerate() {
        let x = columns[0][i];
        let far = is_judged(i) && (x < all[i].min(loose[i]) - 10.0 || x > all[i].max(loose[i]) + 10.0);
        outside += far as u32;
        let others: Vec<String> = columns[1..].iter().map(|c| format!("{:.0}", c[i])).collect();
        println!("| {name} | {:.0} | {:.0} | **{x:.0}**{} | {} |", all[i], loose[i], if far { " (outside)" } else { "" }, others.join(" | "));
    }
    println!("\n{outside} of the judged figures are more than 10 points outside the two groups of real people");
    Ok(())
}

/// Per player of a table: whether each hand was played, and whether it was a big loss.
type Nights = HashMap<(u64, u32), Vec<(bool, bool)>>;

/// One player's hands, played, raised, result.
type Line = (u64, u64, u64, f64);

fn spread(args: &Args) -> Result<(), String> {
    let (seed, tables, hands) = (args.seed()?, args.number("--tables", 400)?, args.number("--hands", 300)? as u32);
    for kind in KINDS {
        let all: Mutex<HashMap<(u64, u32), Line>> = Mutex::default();
        watch(kind, seed, tables, hands, &|s| {
            let mut all = all.lock().expect("no panics");
            for (seat, &id) in s.ids.iter().enumerate() {
                let mut f = Figures::default();
                f.add(&s.hand.state, |x| x == seat, |_| true);
                let one = all.entry((s.session, id)).or_default();
                *one = (one.0 + 1, one.1 + f.played, one.2 + f.raised, one.3 + s.hand.payouts[seat] as f64 / 100.0);
            }
        })?;
        let all = all.into_inner().expect("no panics");
        type Of = fn(&Line) -> f64;
        let shares: [(&str, Of); 3] = [
            ("hands played", |x| 100.0 * x.1 as f64 / x.0 as f64),
            ("hands raised", |x| 100.0 * x.2 as f64 / x.0 as f64),
            ("raised, of hands played", |x| 100.0 * x.2 as f64 / x.1.max(1) as f64),
        ];
        for (name, of) in shares {
            let mut v: Vec<f64> = all.values().map(of).collect();
            v.sort_by(f64::total_cmp);
            let at = |q: f64| v[(q * v.len() as f64) as usize];
            println!("{kind}, {name}: 5% {:.0}, 25% {:.0}, half {:.0}, 75% {:.0}, 95% {:.0}", at(0.05), at(0.25), at(0.5), at(0.75), at(0.95));
        }
        if kind == "gut" {
            // Do the weaker ones lose more?
            for third in 0..3 {
                let of = |k: &(u64, u32)| (3.0 * gut::tables::traits(seed, k.0, k.1 as u64).weakness) as u32;
                let some: Vec<f64> = all.iter().filter(|(k, _)| of(k) == third).map(|(_, x)| 100.0 * x.3 / x.0 as f64).collect();
                let (m, se) = mean(&some);
                println!("gut, the {} third by weakness: {m:+.1} ± {se:.1} bb/100 among themselves", ["mildest", "middle", "weakest"][third as usize]);
            }
        }
    }
    Ok(())
}

fn moods(args: &Args) -> Result<(), String> {
    let (seed, tables) = (args.seed()?, args.number("--tables", 2000)?);
    println!("| Kind | Hands played, usually | In the 12 hands after losing 20 bb or more in one | More | Error |\n|---|---|---|---|---|");
    for kind in KINDS {
        // Per player: hands since the last big loss; every player against themselves.
        let since: Mutex<Nights> = Mutex::default();
        watch(kind, seed, tables, 300, &|s| {
            let mut rows = [(false, false); 6];
            for (seat, row) in rows.iter_mut().enumerate() {
                let mut f = Figures::default();
                f.add(&s.hand.state, |x| x == seat, |_| true);
                *row = (f.played > 0, s.hand.payouts[seat] <= -2000);
            }
            let mut since = since.lock().expect("no panics");
            for (seat, &id) in s.ids.iter().enumerate() {
                since.entry((s.session, id)).or_default().push(rows[seat]);
            }
        })?;
        let (mut usual, mut after, mut more) = (Vec::new(), Vec::new(), Vec::new());
        for hands in since.into_inner().expect("no panics").values() {
            let (mut left, mut sums) = (0, [[0u32; 2]; 2]);
            for &(played, loss) in hands {
                let k = (left > 0) as usize;
                sums[k][0] += 1;
                sums[k][1] += played as u32;
                left = if loss { 12 } else { (left - 1).max(0) };
            }
            if sums[1][0] >= 12 && sums[0][0] >= 12 {
                let share = |k: usize| 100.0 * sums[k][1] as f64 / sums[k][0] as f64;
                usual.push(share(0));
                after.push(share(1));
                more.push(share(1) - share(0));
            }
        }
        let (m, se) = mean(&more);
        println!("| {kind} | {:.1} | {:.1} | {m:+.1} | {se:.1} |", mean(&usual).0, mean(&after).0);
    }
    sunk(seed)
}

/// A river with 41 big blinds in the pot, the player under the gun facing a bet of 26. `own`: the
/// player and the button built the pot alone, 19.75 each. Otherwise all six put in 6.5 before the flop,
/// and the player has only 7.5 in it. The cards, the pot, the price and the bettor's moves are the same.
fn river(deal: u64, own: bool) -> State {
    let config = Config::new(&[10_000; 6], 50, 100, 0, 0).expect("a table");
    let mut s = State::new(&config, Deal::from_seed(deal, 6, 0)).expect("a deal");
    let (r, f, c, k) = (Action::RaiseTo, Action::Fold, Action::Call, Action::Check);
    let before = if own {
        vec![r(1875), f, f, c, f, f, k, r(100), c, k, k, k, r(2600)]
    } else {
        vec![r(650), c, c, c, c, c, k, k, k, k, k, r(100), f, f, c, f, f, k, k, k, r(2600)]
    };
    before.into_iter().for_each(|a| s.apply(a).expect("legal"));
    assert_eq!((s.current_player(), s.pot(), s.max_bet()), (Some(3), 6700, 2600));
    s
}

/// What a player does at the same river with little and with much of their own money in it, and how the
/// evening changes the answer.
fn sunk(seed: u64) -> Result<(), String> {
    let calls = |state: &State, player: &mut dyn Player, deal: u64| {
        (player.act(&View::new(state, 3, mix(deal, 2))) != Action::Fold) as u64 as f64
    };
    println!("\n| Kind | Calls the river with 7.5 bb in the pot | the same with 19.75 in it | More | Error |\n|---|---|---|---|---|");
    for kind in KINDS {
        let (mut few, mut many) = (Vec::new(), Vec::new());
        for i in 0..4000u64 {
            for (k, agent) in six(kind, seed, i).into_iter().enumerate() {
                let deal = mix(mix(seed, i), k as u64);
                few.push(100.0 * calls(&river(deal, false), &mut *agent.player(), deal));
                many.push(100.0 * calls(&river(deal, true), &mut *agent.player(), deal));
            }
        }
        let (m, se) = mean(&many.iter().zip(&few).map(|(a, b)| a - b).collect::<Vec<_>>());
        println!("| {kind} | {:.1} | {:.1} | {m:+.1} | {se:.1} |", mean(&few).0, mean(&many).0);
    }
    println!("\n| Gut players | The evening even | 100 bb behind | 100 bb ahead |\n|---|---|---|---|");
    for (third, name) in ["mildest third", "middle", "weakest third"].into_iter().enumerate() {
        let mut sums = [0.0; 3];
        let mut count = 0.0;
        for i in 0..20_000u64 {
            let deal = mix(seed, i);
            let traits = gut::tables::traits(seed, i, 0);
            if (3.0 * traits.weakness) as usize != third {
                continue;
            }
            let state = river(deal, false);
            count += 1.0;
            for (sum, result) in sums.iter_mut().zip([0.0, -100.0, 100.0]) {
                let mut player = gut::Gut::new(traits.clone());
                player.evening.result = result;
                *sum += calls(&state, &mut player, deal);
            }
        }
        println!("| {name} | {} |", sums.map(|x| format!("{:.1}", 100.0 * x / count)).join(" | "));
    }
    Ok(())
}

fn loses(args: &Args) -> Result<(), String> {
    let (seed, sessions) = (args.seed()?, args.number("--sessions", 1000)?);
    let name = args.get("--agent").unwrap_or("tag");
    let arm = exam::play::open(&[name])?;
    println!("| Kind | {name} wins, bb/100 | So each of the five loses to it |\n|---|---|---|");
    for kind in KINDS {
        let config = SessionConfig::new(seed, sessions);
        let rows = play_sessions(&config, &arm, &|s| six(kind, seed, s)[..5].to_vec(), &|_| {}).map_err(|e| e.to_string())?;
        let (m, se) = mean(&rows.iter().map(|r| r.bb_per_100[0]).collect::<Vec<_>>());
        println!("| {kind} | {m:+.1} ± {se:.1} | {:.1} |", m / 5.0);
    }
    Ok(())
}

fn apart(args: &Args) -> Result<(), String> {
    let (seed, tables) = (args.seed()?, args.number("--tables", 1000)?);
    let mut all = Vec::new();
    for kind in KINDS {
        let halves = Mutex::new([Answers::default(), Answers::default()]);
        watch(kind, seed, tables, 100, &|s| {
            let mut one = Answers::default();
            one.add(&s.hand.state, |_| true);
            halves.lock().expect("no panics")[(s.session % 2) as usize].merge(&one);
        })?;
        all.push(halves.into_inner().expect("no panics"));
    }
    for after in [false, true] {
        println!("\n{}\n\n| | {} |\n|---|---|---|---|---|", if after { "After the flop" } else { "Before the flop" }, KINDS.join(" | "));
        for (i, a) in all.iter().enumerate() {
            // Different halves everywhere, so a kind against itself is fair.
            let cells: Vec<String> = all.iter().map(|b| {
                let (x, noise) = a[0].apart(&b[1], after);
                format!("{x:.2} (noise {noise:.2})")
            }).collect();
            println!("| {} | {} |", KINDS[i], cells.join(" | "));
        }
    }
    Ok(())
}

/// What each kind does with which hand: before the flop when nobody has raised and when one has, and
/// after it against a bet.
fn hands(args: &Args) -> Result<(), String> {
    use exam::spot::{KINDS as CLASSES, POST, PRE, STARTS};
    let (seed, tables) = (args.seed()?, args.number("--tables", 1000)?);
    const GROUPS: [&str; 7] = ["nothing", "nothing, a gutshot", "nothing, a strong draw", "a pair below the top", "top pair or better", "two pair, three of a kind", "a straight or better"];
    let group = |class: usize| match class {
        0..=8 => class % 3,
        9..=14 => 3,
        15..=20 => 4,
        21..=22 => 5,
        _ => 6,
    };
    const STARTING: [&str; 6] = ["aces to tens", "nines to twos", "ace-king, ace-queen", "other aces", "two high cards", "the rest"];
    let starting = |i: usize| {
        let (a, b) = (i / 13, i % 13);
        let (high, low) = (a.max(b), a.min(b));
        match (high, low) {
            _ if high == low => (high < 8) as usize,
            (12, 10..) => 2,
            (12, _) => 3,
            (_, 8..) => 4,
            _ => 5,
        }
    };
    println!("Percent fold, call, raise\n\n| Spot | Hand | {} |\n|---|---|{}", KINDS.join(" | "), "---|".repeat(KINDS.len()));
    let mut sums = vec![[[0.0f64; 3]; KINDS.len()]; 2 * STARTING.len() + 3 * GROUPS.len()];
    for (k, kind) in KINDS.into_iter().enumerate() {
        let all = Mutex::new(Answers::default());
        watch(kind, seed, tables, 100, &|s| {
            let mut one = Answers::default();
            one.add(&s.hand.state, |_| true);
            all.lock().expect("no panics").merge(&one);
        })?;
        for (row, x) in all.into_inner().expect("no panics").0 {
            let line = if row < PRE * STARTS {
                match row / STARTS {
                    0..=17 => starting(row % STARTS),
                    18..=49 => STARTING.len() + starting(row % STARTS),
                    _ => continue,
                }
            } else {
                let (cell, class) = ((row - PRE * STARTS) / CLASSES, (row - PRE * STARTS) % CLASSES);
                assert!(cell < POST);
                if cell % 19 < 8 {
                    continue;
                }
                2 * STARTING.len() + cell / 19 * GROUPS.len() + group(class)
            };
            (0..3).for_each(|i| sums[line][k][i] += x[i]);
        }
    }
    for (line, row) in sums.iter().enumerate() {
        let (spot, hand) = if line < 2 * STARTING.len() {
            (["nobody has raised", "one raise"][line / STARTING.len()], STARTING[line % STARTING.len()])
        } else {
            let line = line - 2 * STARTING.len();
            (["flop, a bet", "turn, a bet", "river, a bet"][line / GROUPS.len()], GROUPS[line % GROUPS.len()])
        };
        let cells = row.map(|x| {
            let n = x.iter().sum::<f64>();
            if n < 30.0 { "-".to_string() } else { format!("{:.0} {:.0} {:.0}", 100.0 * x[0] / n, 100.0 * x[1] / n, 100.0 * x[2] / n) }
        });
        println!("| {spot} | {hand} | {} |", cells.join(" | "));
    }
    Ok(())
}

fn speed(args: &Args) -> Result<(), String> {
    let (seed, sessions) = (args.seed()?, args.number("--sessions", 400)?);
    for kind in KINDS {
        let started = Instant::now();
        let hands = 300 * sessions;
        watch(kind, seed, sessions, 300, &|_| {})?;
        println!("{kind}: {:.0} hands a second at a table of six", hands as f64 / started.elapsed().as_secs_f64());
    }
    Ok(())
}

/// Counts real hands. A line is `players|stacks|moves|board|cards shown`, amounts in cents.
fn count_real(args: &Args) -> Result<(), String> {
    struct Real {
        state: State,
        who: Vec<u32>,
        shown: Vec<bool>,
        stacks: Vec<Chips>,
    }
    let read = |line: &str| -> Option<Real> {
        let f: Vec<&str> = line.split('|').collect();
        let who: Vec<u32> = f[0].split(' ').map(|x| x.parse().ok()).collect::<Option<_>>()?;
        let stacks: Vec<Chips> = f[1].split(' ').map(|x| x.parse().ok()).collect::<Option<_>>()?;
        let cards = |t: &str| -> Option<Vec<Card>> { (0..t.len() / 2).map(|i| parse_card(&t[2 * i..2 * i + 2])).collect() };
        let board = cards(f[3])?;
        let holes: Vec<Option<Vec<Card>>> = f[4].split(' ').map(cards).collect();
        let shown: Vec<bool> = holes.iter().map(|h| h.as_ref().is_some_and(|h| h.len() == 2)).collect();
        // Cards nobody saw are filled with any others. They are never counted.
        let mut used: Vec<Card> = board.iter().chain(holes.iter().flatten().flatten()).copied().collect();
        let mut spare = || {
            let c = (0..52).find(|c| !used.contains(c)).expect("a spare card");
            used.push(c);
            c
        };
        let hole: Vec<[Card; 2]> = holes.iter().zip(&shown).map(|(h, &s)| match (h, s) {
            (Some(h), true) => [h[0], h[1]],
            _ => [spare(), spare()],
        }).collect();
        let full: [Card; 5] = std::array::from_fn(|i| board.get(i).copied().unwrap_or_else(&mut spare));
        let config = Config::new(&stacks, 10, 25, 0, stacks.len() - 1).ok()?;
        let mut state = State::new(&config, Deal::new(&hole, full).ok()?).ok()?;
        for m in f[2].split(' ') {
            let free = state.legal_actions().check;
            let action = match m {
                "f" => Action::Fold,
                "c" if free => Action::Check,
                "c" => Action::Call,
                _ => Action::RaiseTo(m.strip_prefix('r')?.parse().ok()?),
            };
            state.apply(action).ok()?;
        }
        state.is_terminal().then_some(Real { state, who, shown, stacks })
    };
    let text = std::fs::read_to_string(args.need("--hands")?).map_err(|e| e.to_string())?;
    let hands: Vec<Real> = text.lines().filter_map(read).collect();
    let bad = text.lines().count() - hands.len();
    // A showdown where nobody's cards are known can't be read.
    let mut people: HashMap<u32, [u32; 2]> = HashMap::new();
    for h in &hands {
        for (seat, id) in h.who.iter().enumerate() {
            let mut f = Figures::default();
            f.add(&h.state, |s| s == seat, |s| h.shown[s]);
            let p = people.entry(*id).or_default();
            *p = [p[0] + 1, p[1] + f.played as u32];
        }
    }
    let loose = |id: u32| people[&id][0] >= 60 && people[&id][1] as f64 > 0.35 * people[&id][0] as f64;
    let (mut all, mut some) = (Figures::default(), Figures::default());
    for h in &hands {
        let deep = |s: usize| (1250..=6250).contains(&h.stacks[s]);
        all.add(&h.state, deep, |s| h.shown[s]);
        some.add(&h.state, |s| deep(s) && loose(h.who[s]), |s| h.shown[s]);
    }
    let known = people.values().filter(|p| p[0] >= 60).count();
    let loose_people = people.keys().filter(|&&id| loose(id)).count();
    let one = |f: &Figures| serde_json::json!({"player_hands": f.hands, "percent": f.percent().iter().map(|x| (x * 10.0).round() / 10.0).collect::<Vec<_>>()});
    let out = serde_json::json!({"hands": hands.len(), "unreadable": bad, "players_with_60_hands": known, "loose_players": loose_people, "figures": NAMES.to_vec(), "everybody": one(&all), "loose": one(&some)});
    std::fs::write(args.need("--out")?, serde_json::to_string_pretty(&out).expect("json") + "\n").map_err(|e| e.to_string())?;
    println!("{} hands, {bad} unreadable, {known} players with 60 hands, {loose_people} of them loose", hands.len());
    Ok(())
}

fn main() -> Result<(), String> {
    let mut words = std::env::args().skip(1);
    let what = words.next().unwrap_or_default();
    let args = Args(words.collect());
    match what.as_str() {
        "play" => play(&args),
        "figures" => figures(&args),
        "spread" => spread(&args),
        "moods" => moods(&args),
        "loses" => loses(&args),
        "apart" => apart(&args),
        "hands" => hands(&args),
        "speed" => speed(&args),
        "real" => count_real(&args),
        _ => Err(USAGE.into()),
    }
}

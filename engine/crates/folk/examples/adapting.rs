//! The folk, who learn while they sit there (`docs/research/runs/adapting/PLAN.md`): a measurement. One bot or several in the seat, the same five people, cards and
//! dice for each.
//!
//! ```text
//! adapting --bots "file=NAME;council=NAME" --who still,learn,coin,fixed:1:0:-1:0 --folk SEED --seed CARDS --out ROWS.csv
//!          [--first 0] [--sessions 100] [--hands 3000] [--ends 300,1000,3000] [--turn 1.0] [--threads 4]
//! ```
//!
//! NAME is any agent of `search::agents`, or `small:blueprint:FILE?tables=CARDS&read=RULES`: the file with `abr6::target::Small` around it, which folds less to
//! bets after the flop that are smaller than any it knows; `big:` so is the file with `abr6::target::Big`, which calls raises before the flop less that are bigger
//! than any it knows. Everybody at the table is of the same sort: `still` people play as they always do, to the last move as [`folk::Person`].
//! `learn`: each has four habits ([`HABITS`]) and turns them the way that has paid at this table so far. `coin`: the same, but a coin says what each hand
//! has taught, so they drift as far by luck alone and learn nothing. `fixed:A:B:C:D`: the four habits are turned from the first hand and stay there.
//! `big:A:B:C:D`: the same, and whoever raises before the flop raises big, to [`BIG`] big blinds (one more for each limper), or to so many times a bet that stands.
//! `tiny:A:B:C:D`: the same as `fixed`, and whoever would check after the flop bets one big blind instead; their other bets stay. `both:A:B:C:D`: big and tiny.
//! `fifth:`, `quarter:`: as `tiny:`, but they bet a fifth or a quarter of the pot, one big blind at least.
//! `least:`: whoever would fold after the flop raises the least instead, once a street. `tinyleast:`: tiny and least.
//! `one-WHO`: only the first of the five is so, the other four are still.
//!
//! **What a habit is.** The chance of one thing against the other (play on or fold, raise or call, bet or check), with its odds multiplied by e^(turn x level), the
//! level from -1 to 1. **What teaches.** A close decision: one that the habit's two ends would decide differently with the same dice. What the person won from
//! there on, against folding there, is what it taught. Folding teaches nothing, nobody knows what would have come. Raising, betting and their opposites are
//! compared with each other. **How far it turns.** By how sure the difference is (its size over its error, half of that, at most 1), and slowly
//! at first: after 20 close decisions at most half way.
//!
//! A row: session, who, bot, hands so far, what the bot won in them (big blinds, all-in equity), what the five won together, illegal moves, and the mean level of
//! each habit among the five.

use std::cell::RefCell;
use std::collections::HashMap;
use std::io::Write;
use std::sync::Mutex;

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use folk::held::{kind, start};
use folk::num::{exp, unit};
use folk::spot::MOODS;
use folk::Person;
use folknet::net::INSIDE;
use folknet::{numbers, raise as raise_to, NUMBERS};
use nlhe::{Action, Rake, Rng};

/// The block "adapting" of `docs/research/seeds.json`.
const CARDS: std::ops::RangeInclusive<u64> = 1_319_241..=1_319_280;
/// Before the flop: play on instead of folding; raise instead of calling or checking. After it: play on against a bet; bet instead of checking.
const HABITS: usize = 4;
/// Before anything has happened, a close decision is thought to come out this far from its mean, in big blinds, and that thought weighs as much as so many of them.
const SPREAD: (f64, f64) = (10.0, 5.0);
/// How big `big` people raise before the flop.
const BIG: f64 = 6.0;
/// Close decisions until a habit may turn half way.
const SLOW: f64 = 20.0;

thread_local! {
    /// The levels of the five who play on this thread, as their last hand left them.
    static LEVELS: RefCell<[[f64; HABITS]; 5]> = const { RefCell::new([[0.0; HABITS]; 5]) };
}

#[derive(Clone, Copy, Debug, Default)]
struct Tally {
    n: f64,
    sum: f64,
    squares: f64,
}

impl Tally {
    fn add(&mut self, x: f64) {
        self.n += 1.0;
        self.sum += x;
        self.squares += x * x;
    }
    fn mean(&self) -> f64 {
        self.sum / self.n
    }
    fn scatter(&self) -> f64 {
        if self.n > 0.0 { (self.squares - self.sum * self.sum / self.n).max(0.0) } else { 0.0 }
    }
}

/// What the close decisions of one habit have brought: when the person did more of it, and when less.
#[derive(Clone, Copy, Debug, Default)]
struct Habit {
    more: Tally,
    less: Tally,
}

impl Habit {
    /// `against_folding`: less of it is folding, which brings exactly nothing from there on.
    fn level(&self, against_folding: bool) -> f64 {
        let (a, b) = (&self.more, &self.less);
        if a.n < 1.0 || (!against_folding && b.n < 1.0) {
            return 0.0;
        }
        let spread = ((SPREAD.0 * SPREAD.0 * SPREAD.1 + a.scatter() + b.scatter()) / (SPREAD.1 + a.n + b.n)).sqrt();
        let (gap, of) = if against_folding { (a.mean(), 1.0 / a.n) } else { (a.mean() - b.mean(), 1.0 / a.n + 1.0 / b.n) };
        let seen = a.n + b.n;
        (gap / (spread * of.sqrt()) / 2.0).clamp(-1.0, 1.0) * seen / (seen + SLOW)
    }
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum Sort {
    Still,
    Learn,
    Coin,
    Fixed([f64; HABITS]),
    /// People who were told a trick, or two: raise big before the flop; after it bet this share of the pot, at least one big blind, instead of checking.
    Told { levels: [f64; HABITS], big: bool, small: Option<f64>, least: bool },
}

impl Sort {
    fn named(name: &str) -> Result<Sort, String> {
        match name {
            "still" => return Ok(Sort::Still),
            "learn" => return Ok(Sort::Learn),
            "coin" => return Ok(Sort::Coin),
            _ => {}
        }
        let (word, levels) = name.split_once(':').unwrap_or((name, ""));
        let levels: Option<Vec<f64>> = levels.split(':').map(|v| v.parse().ok().filter(|v: &f64| v.abs() <= 1.0)).collect();
        match (word, levels.and_then(|x| <[f64; HABITS]>::try_from(x).ok())) {
            ("fixed", Some(four)) => Ok(Sort::Fixed(four)),
            ("big", Some(levels)) => Ok(Sort::Told { levels, big: true, small: None, least: false }),
            ("tiny" | "both", Some(levels)) => Ok(Sort::Told { levels, big: word == "both", small: Some(0.0), least: false }),
            ("fifth" | "quarter", Some(levels)) => Ok(Sort::Told { levels, big: false, small: Some(if word == "fifth" { 0.2 } else { 0.25 }), least: false }),
            ("least" | "tinyleast", Some(levels)) => Ok(Sort::Told { levels, big: false, small: (word != "least").then_some(0.0), least: true }),
            _ => Err(format!("{name}: still, learn, coin, or fixed, big, tiny, both, fifth, quarter, least, tinyleast with :A:B:C:D, each from -1 to 1")),
        }
    }
}

/// A close decision that waits for the end of its hand: the habit, whether they did more of it, what they had put in before it, and a coin.
#[derive(Clone, Copy, Debug)]
struct Close {
    habit: usize,
    more: bool,
    paid: f64,
    coin: bool,
}

/// One of the folk with habits that turn.
#[derive(Clone, Debug)]
struct Turning {
    person: Person,
    /// Their number at the table, 0 to 4.
    number: usize,
    sort: Sort,
    turn: f64,
    habits: [Habit; HABITS],
    levels: [f64; HABITS],
    open: Vec<Close>,
}

/// A chance with its odds multiplied by e^x.
fn turned(chance: f64, x: f64) -> f64 {
    let up = chance * exp(x);
    up / (up + 1.0 - chance)
}

/// The raise that the person makes when they raise, as in `folk::Person::act`, with the next two numbers of their dice.
fn their_raise(person: &Person, view: &View<'_>, dice: &mut Rng) -> Action {
    let (net, seat, past) = person.open();
    let street = view.street().index();
    let side = (street > 0) as usize;
    let mut x = [0.0f32; NUMBERS];
    let n = numbers(view, &mut x);
    x[n..n + MOODS].copy_from_slice(&past.moods());
    let what = if street == 0 { start(view.hole()) } else { kind(view.hole(), view.board()) };
    let sizes = net.sizes(side, &net.deep(side, &x[..n + MOODS], &seat[side]), net.traits(street, what));
    let size = unit(dice);
    raise_to(net, view, &sizes, size, dice.below(INSIDE as u64) as usize)
}

/// A big raise before the flop; all in where the people's own raises are, if hardly anything would be left.
fn big_raise(view: &View<'_>) -> Action {
    let (me, blind, stands) = (view.seat(), view.big_blind() as f64, view.max_bet() as f64);
    let to = if stands > blind {
        BIG * stands
    } else {
        // Whoever has put in a whole big blind without being the big blind has limped.
        let limpers = (0..view.num_players()).filter(|&i| i != view.big_blind_seat() && !view.is_folded(i) && view.bets()[i] as f64 == blind).count();
        (BIG + limpers as f64) * blind
    };
    let all = (view.stacks()[me] + view.bets()[me]) as f64;
    let pot = view.pot() as f64 + to.min(all) - view.bets()[me] as f64;
    view.raise_to(if all - to <= 0.25 * pot { all } else { to } as nlhe::Chips)
}

impl Turning {
    /// Decides one thing by the number `x`, below 1: whether they do more of the habit. `chance`: how likely that is as they always play, given that it is
    /// open at all, which it is below `open`.
    fn more(&mut self, view: &View<'_>, habit: usize, chance: f64, open: f64, x: f64, coin: bool) -> f64 {
        let at = |level: f64| open * turned(chance, self.turn * level);
        let now = at(self.levels[habit]);
        if (at(-1.0)..at(1.0)).contains(&x) {
            let paid = view.committed()[view.seat()] as f64 / view.big_blind() as f64;
            self.open.push(Close { habit, more: x < now, paid, coin });
        }
        now
    }
}

impl Player for Turning {
    fn begin_session(&mut self, session: u64) {
        self.person.begin_session(session);
        self.habits = Default::default();
        self.levels = if let Sort::Fixed(levels) | Sort::Told { levels, .. } = self.sort { levels } else { [0.0; HABITS] };
        self.open.clear();
        LEVELS.with_borrow_mut(|all| all[self.number] = self.levels);
    }

    fn act(&mut self, view: &View<'_>) -> Action {
        if self.sort == Sort::Still {
            return self.person.act(view);
        }
        // The person's own dice, in the person's own order. The coins come from dice of their own.
        let mut dice = view.rng();
        let mut coins = Rng::new(arena::mix(view.seed(), 0xC011 + view.history().len() as u64));
        let mut coin = || unit(&mut coins) < 0.5;
        let [_, call, raise] = self.person.chances(view);
        let (street, faced) = (view.street().index(), view.legal().call.is_some());
        let x = unit(&mut dice);
        // Whether they play on at all, and then how.
        let (on, rises) = match (street, faced) {
            (0, true) => {
                let on = self.more(view, 0, call + raise, 1.0, x, coin());
                (on, self.more(view, 1, raise / (call + raise), on, x, coin()))
            }
            (0, false) => (0.0, self.more(view, 1, raise, 1.0, x, coin())),
            (_, true) => {
                let on = self.more(view, 2, call + raise, 1.0, x, coin());
                (on, on * raise / (call + raise))
            }
            (_, false) => (0.0, self.more(view, 3, raise, 1.0, x, coin())),
        };
        if x < rises && street == 0 && matches!(self.sort, Sort::Told { big: true, .. }) {
            big_raise(view)
        } else if x < rises {
            their_raise(&self.person, view, &mut dice)
        } else if x < on {
            view.check_or_call()
        } else if let (true, Sort::Told { small: Some(share), .. }) = (street > 0 && !faced, self.sort) {
            view.raise_to(view.big_blind().max((share * view.pot() as f64).round() as nlhe::Chips))
        } else if street > 0 && faced && matches!(self.sort, Sort::Told { least: true, .. }) {
            // Once a street, and not if it takes all their chips.
            let raised = view.history().iter().any(|m| m.street == view.street() && m.seat as usize == view.seat() && matches!(m.action, Action::RaiseTo(_)));
            match view.legal().raise {
                Some(r) if !raised && r.min_to < r.max_to => Action::RaiseTo(r.min_to),
                _ => view.check_or_fold(),
            }
        } else {
            view.check_or_fold()
        }
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.person.end_hand(view);
        let net = view.net().unwrap_or(0) as f64 / view.big_blind() as f64;
        for c in std::mem::take(&mut self.open) {
            let from_there = net + c.paid;
            let habit = &mut self.habits[c.habit];
            let against_folding = c.habit % 2 == 0;
            match (against_folding, self.sort) {
                (true, _) if !c.more => {} // folded: nobody knows what would have come
                (true, Sort::Coin) => habit.more.add(if c.coin { from_there } else { -from_there }),
                (true, _) => habit.more.add(from_there),
                (false, sort) => {
                    let more = if sort == Sort::Coin { c.coin } else { c.more };
                    if more { habit.more.add(from_there) } else { habit.less.add(from_there) }
                }
            }
            if matches!(self.sort, Sort::Learn | Sort::Coin) {
                self.levels[c.habit] = habit.level(against_folding);
            }
        }
        LEVELS.with_borrow_mut(|all| all[self.number] = self.levels);
    }
}

fn table(folk: u64, session: u64, (one, sort): (bool, Sort), turn: f64) -> Result<Vec<Agent>, String> {
    let named = |(number, person): (usize, Person)| {
        let sort = if one && number > 0 { Sort::Still } else { sort };
        let own = Turning { person, number, sort, turn, habits: Default::default(), levels: [0.0; HABITS], open: Vec::new() };
        Agent::of(format!("folk:{folk}/{session}#{number}"), own)
    };
    Ok(folk::persons(folk, session, 5)?.into_iter().enumerate().map(named).collect())
}

/// A bot by its name: an agent of `search::agents`, or a file in one of `abr6::target`'s instruments.
fn bot(name: &str) -> Result<Agent, String> {
    let file = name.strip_prefix("small:").or_else(|| name.strip_prefix("big:"));
    let Some(rules) = file.and_then(|rest| rest.split_once('?')).map(|x| x.1) else {
        return search::agents::agent(name, 0, &Rake::NONE);
    };
    let tables = rules.split('&').find_map(|r| r.strip_prefix("tables=")).ok_or_else(|| format!("{name}: tables= is needed"))?;
    let rest: Vec<&str> = rules.split('&').filter(|r| !r.starts_with("tables=") && *r != "map=1").collect(); // it is mapped anyway
    let target = abr6::target(&format!("{}?{}", name.split('?').next().unwrap(), rest.join("&")), Some(tables.as_ref()), blueprint::Load::Map)?;
    Ok(lbr6::strategy_agent(name, abr6::target::as_shared(&target)))
}

fn main() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let flags: HashMap<String, String> = blueprint::table_match::parse_flags(&args)?.into_iter().collect();
    let get = |k: &str| flags.get(k).cloned().ok_or_else(|| format!("--{k} is needed"));
    let num = |k: &str, d: u64| flags.get(k).map_or(Ok(d), |v| v.parse::<u64>().map_err(|_| format!("--{k} {v}: a number")));
    let (folk, seed) = (num("folk", 0)?, num("seed", 0)?);
    if !CARDS.contains(&seed) {
        return Err(format!("--seed {seed}: one of {CARDS:?}, the block of this test"));
    }
    table(folk, 0, (false, Sort::Still), 0.0)?; // refuses the sealed people
    let hands = num("hands", 3000)?;
    let ends: Vec<u64> = flags.get("ends").map_or("300,1000,3000", |x| x).split(',').map(|x| x.parse().map_err(|_| format!("--ends {x}"))).collect::<Result<_, String>>()?;
    let turn: f64 = flags.get("turn").map_or(Ok(1.0), |x| x.parse().map_err(|_| format!("--turn {x}")))?;
    let sort = |x: &str| Sort::named(x.strip_prefix("one-").unwrap_or(x)).map(|s| (x.to_string(), (x.starts_with("one-"), s)));
    let who: Vec<(String, (bool, Sort))> = get("who")?.split(',').map(sort).collect::<Result<_, _>>()?;
    let (mut names, mut bots) = (Vec::new(), Vec::new());
    for one in get("bots")?.split(';') {
        let (short, name) = one.split_once('=').ok_or_else(|| format!("{one}: SHORT=NAME"))?;
        names.push(short.to_string());
        bots.push(self::bot(name)?);
    }
    let config = SessionConfig { first: num("first", 0)?, hands: hands as u32, threads: num("threads", 4)? as usize, ..SessionConfig::new(seed, num("sessions", 100)?) };
    let out = get("out")?;
    let mut text = String::from("session,who,bot,hands,bot_won,five_won,illegal,on,rises,calls,bets\n");
    for (word, sort) in &who {
        // By session and bot: what the bot has won so far, and the five in real chips.
        let running: Mutex<HashMap<(u64, usize), (f64, f64)>> = Mutex::new(HashMap::new());
        let rows: Mutex<Vec<(u64, usize, u64, String)>> = Mutex::new(Vec::new());
        let clock = std::time::Instant::now();
        let done = play_sessions(&config, &bots, &|s| table(folk, s, *sort, turn).expect("the seed was checked"), &|seen| {
            let big = config.big_blind as f64;
            let bot = seen.ids.iter().position(|&id| id == 0).expect("the bot sits somewhere");
            let five: f64 = seen.hand.payouts.iter().take(6).enumerate().filter(|(i, _)| *i != bot).map(|(_, &p)| p as f64).sum();
            let (won, theirs) = {
                let mut all = running.lock().expect("no thread died");
                let e = all.entry((seen.session, seen.arm)).or_default();
                *e = (e.0 + seen.won / big, e.1 + five / big);
                *e
            };
            if ends.contains(&(seen.number + 1)) {
                let levels = LEVELS.with_borrow(|all| std::array::from_fn::<f64, HABITS, _>(|h| all.iter().map(|x| x[h]).sum::<f64>() / 5.0));
                let levels = levels.map(|x| format!("{x:.4}")).join(",");
                rows.lock().expect("no thread died").push((seen.session, seen.arm, seen.number + 1, format!("{won:.4},{theirs:.4},ILLEGAL,{levels}")));
            }
        })
        .map_err(|e| e.to_string())?;
        let mut rows = rows.into_inner().expect("no thread died");
        rows.sort_by_key(|r| (r.0, r.1, r.2));
        for (session, arm, hands, rest) in rows {
            let illegal = done[(session - config.first) as usize].illegal[arm];
            text += &format!("{session},{word},{},{hands},{}\n", names[arm], rest.replace("ILLEGAL", &illegal.to_string()));
        }
        println!("{word}: {} sessions of {hands} hands, {} bots, {:.0} s", config.sessions, names.len(), clock.elapsed().as_secs_f64());
    }
    std::fs::File::create(&out).and_then(|mut f| f.write_all(text.as_bytes())).map_err(|e| format!("{out}: {e}"))
}

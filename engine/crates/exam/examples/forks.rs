//! What a bot that thinks wins more than its plain file, by its forks (`exam::forks`): a JSON line for every table number.
//!
//! ```text
//! forks --plain NAME --arms NAME[,NAME...] --seed N
//!       --table formula|amateur|learned|strong:NAME|strong:same|think:NAME|minds:NAME|lone:NAME|lone:same|bot:NAME|mixed:N:KIND:NAME|bait:N:FOLDS[<SHARE]:pot|least|himself:NAME|fcpa6|trap6|wide-t|folk:still|folk:tiny|gut
//!       [--his NAME] [--players SEED] [--stacks 50|drawn:20,50,100,250] [--own 200] [--chairs 6] [--first 0] [--count 1] [--hands 300] [--pairs 200]
//!       [--ways dealt,own,all] [--own-parts N] [--last-cards N] [--whole-from BB] [--awake yes] [--until flop|turn|river] [--threads 4] [--each no] [--steps yes]
//!       [--done FILE] [--minutes M] [--detail 1] [--rivers whole [--draws 64] [--rare 0.002]] [--turns whole:POT:RIVERS:RARE [--thinks NAME]]
//!       [--price-on NAME [--deals 200]]
//! ```
//!
//! The numbers are begun in their order. `--done`: what an earlier run wrote, its numbers aren't played again. `--minutes`: no number is begun
//! after so long; those that have begun are played to their end.
//!
//! `--stacks`: what everybody sits down with, in big blinds, or a list from which every seat's is drawn anew for each hand (without it, 100;
//! `docs/research/runs/stack_sizes/README.md`). `--own`: what the one whose chips count sits down with, whatever the others have.
//!
//! `--chairs`: how many sit there, the arm and the first of the others (without it, all six; `docs/research/runs/empty_chair/README.md`). A file or a searcher
//! made for a bigger table then plays as if the empty chairs had folded.
//!
//! An arm's name may begin with `one-hand:` for a searcher that thinks about its own hand alone (`mfocus=on`), or with `free:` for a
//! bot that doesn't play as the file before the flop. `player:` seats any agent, also one that can't say its chances. `same` is the file itself. A `council:` keeps its notes for the hands of one table
//! number, and with `salt=N` it says its chances for every hand it could hold, by the notes it had when the hand began. `both:COUNCIL|SEARCHER` is the
//! council, and the searcher where the council would play as the file. `cut:COUNCIL` is that council with a bad thinker under it: the file without
//! its moves under 10%, the exam's known bad file. `open:NOTES@SESSION@HANDS:NAME` is a council, or one with a searcher, with its notes as they
//! stood after somebody acted weak, for an attacker who knows them. `cut2:SHARE:NAME` is NAME without its moves under SHARE after the flop in pots of two
//! alone (`exam::holes`). `trick:RULES:NAME` is NAME with a habit that anybody can have, such as `bet=1bb` (`exam::tricks`). `--his`: what fcpa6 plays before the flop, a whole file or one cut down to that play
//! (as `search lbr6 --play`; without it, the plain file). `--side K`: K hands more beside each one of a session, which nobody remembers
//! (`exam::forks::Job::side`); small pots are then skipped there alone. `--whole-from`: a hand with less in the pot at the flop is looked at less often
//! and counts more. `--until turn`: the river isn't looked at, and a bot that remembers doesn't think there: what it wins by its moves on the flop and the turn,
//! while its chips are no longer its own. `think:NAME` seats five that take seconds for a move: in the play-outs they play on as the file does, so its figures are near the
//! truth and not exact (`exam::forks::Five::Thinkers`). `minds:NAME` is nearer to it: they think on to the end of the street that a fork is on, and with `--rivers whole` a last card is worked out
//! with their own play (`exam::forks::Five::Minds`). `--each no` leaves the single hands out, for long rows. `--players`: whose weak tables (a tuning seed of
//! the exam's). `folk:still`: five of the folk's open people, `folk:tiny`: the same who bet one big blind after the flop instead of checking. There `--players`
//! is a tuning seed of the folk's, a table number is a session in which their mood goes up and down with the plain file at the table. The way `all`
//! asks the still ones what they do with every hand (`exam::forks::Job::asked`); it can't be had for the tiny ones. `gut`: the same with five who go by feeling (`engine/crates/gut`, whose strategies nobody opens), and `--players` a seed of theirs; each of
//! their decisions is made as if they had just sat down to the hand (`exam::forks::Anew`), and for `all` they are asked 64 times with every hand. `file` in a row: what the plain file wins there. Read with
//! `docs/research/runs/exam/thinker/read.py`.
//!
//! `bot:NAME` as the table: each arm alone among five of that bot, and what it wins from them (`exam::forks::Five::Bot`). Every seat's forks count, so the two
//! may stand on different files; the plain file is best the five's own. A council, or one with a searcher, sits there with five sets of notes.
//!
//! `mixed:2:formula:NAME` as the table: two of these weak players (those of the table `formula` at the same number) and three copies of that strategy; the weak ones move on
//! by a chair from one table number to the next (`exam::forks::Five::Mixed`).
//!
//! `bait:N:FOLDS[<SHARE]:pot|least|himself:NAME` as the table: five of that strategy, N of whom fold to the first FOLDS one-blind questions of the evening on purpose and then raise
//! (`exam::bait`). Each bot has its own evening with them (`exam::forks::Five::Baits`).
//!
//! `more:NAME than NAME`: two councils, each with a searcher or without, in one chair, and what the first wins more than the second (`exam::forks::Plays::Versus`): far
//! calmer than two arms, because both judge the same hands. Its `chips` are twice what the one who played the hand won more than the file, with
//! a minus for the second. `--rivers whole`: there a river that starts with two players is worked out over every hand of both, not fork by fork
//! (`exam::forks::Job::rivers`). On the last card a fork is the whole pot or nothing, so this takes most of the noise away. A weak player is asked `--draws` times
//! with each hand, and lines rarer than `--rare` are played on by the file. `--turns whole:25:4:0.0001`: for two that play alike up to the turn, every turn of two is worked out to the end of the
//! hand in the same way (`exam::forks::Job::turns`); `--thinks NAME` gives a second figure, `thinks`, with NAME in his place from there on.
//!
//! `--last-cards 8`: for `more:`, among others who say their chances: a river of two is played with eight last cards, each an eighth (`exam::forks::Job::last_cards`).
//!
//! `--price-on NAME`: for one arm `more:NAME than NAME` at a table with weak players (`formula|amateur|learned|mixed:...|folk:still|gut`): every decision at which the two differ is priced on `--deals 200` deals drawn anew,
//! NAME playing on for both, a `council:` as our own without its plan (`exam::seated_prices`). Its figure stands in the way `own`; `file:NAME` seats a file without a memory in one of the two places.
//! `--deals 0`: no prices, each of the two plays the session by itself in plain chips.
//! `--steps yes`: for `more:`, each arm's sum by the first step in which its two bots differ with a hand, as [street, kind, how often, chips]: kind 0 fold, 1 check, 2 call, 3 raise;
//! how often the second of the two makes that step: 0 under 1 in 100, 1 under 1 in 10, 2 more often (`exam::forks::Sums::first`). Not for streets that are worked out as a whole.
//!
//! `ask:WORDS:NAME`: a council, one with a searcher or a file that also puts the one-blind question (`search::ask`). It keeps its notes for a table number.
//!
//! `apart:NAME than NAME`: the same for two that don't keep the same books, such as councils with other prices. Each plays the whole session by itself on the same
//! cards, and each hand is judged in one chair with the notes that each has come to it with (`exam::forks::Plays::Apart`). Its `chips` are what the first wins in its
//! own session more than the second in its own. `--awake yes`: a bot that remembers thinks in the hands that `--whole-from` passes over too.
//!
//! `--detail 1`: a further line `{"number", "detail"}` with every fork by itself: deal, street, players, pot, call, value, how far apart, and what each of
//! the bot's kinds of move wins in the place of each of the file's (`exam::forks::KINDS`). Read with `docs/research/runs/anchored/programs/where.py`.

use std::collections::HashMap;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

use arena::{Agent, View};
use exam::bait::{Bait, Baits};
use exam::forks::{Acts, Anew, Arm, Five, Fork, Frozen, Hands, Job, New, Plays, Remembers, Rivers, Shared, Sums, Turns};
use exam::holes::Cut2;
use exam::minds::{Asking, Both, Noted};
use exam::moods::{Keeps, Moody, Sits};
use exam::seated_prices::Pricing;
use exam::tiny::Tiny;
use exam::tricks::Trick;
use exam::truth::Says;
use exam::Kind;
use lbr6::{Cut, Lbr6Config};
use nlhe::{Chips, Street};
use serde_json::json;

/// `NOTES@SESSION@HANDS:NAME`: five councils (or bots with a council on top) around the attacker, each with its own notes as they stood after so
/// many hands of a session of `warm` (`council/examples/warm.rs`), and they stay so. The attacker sits in the first chair.
fn open_notes(rest: &str) -> Result<Frozen, String> {
    let bad = || format!("open:{rest}: open:NOTES@SESSION@HANDS:NAME");
    let (from, name) = rest.split_once(':').ok_or_else(bad)?;
    let [path, session, hands] = from.split('@').collect::<Vec<_>>()[..] else { return Err(bad()) };
    let (session, hands) = (session.parse::<u64>().map_err(|_| bad())?, hands.parse::<u32>().map_err(|_| bad())?);
    let text = std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))?;
    let both = search::agents::both_named(name, 0).transpose()?;
    let council = match &both {
        Some(both) => Arc::clone(both.council()),
        None => search::agents::council_named(name, 0).ok_or_else(bad)??,
    };
    let mut out: Frozen = Default::default();
    for (place, seat) in out.iter_mut().enumerate().skip(1) {
        let notes = council::strategy::Frozen::of_lines(&text, session, hands, place, &council)?;
        *seat = Some(match &both {
            Some(both) => Arc::new(search::both::Read::knowing(Arc::clone(both), Some(notes))) as Shared,
            None => Arc::new(council::seated::AsSeated::new(Arc::clone(&council), Some(notes))),
        });
    }
    Ok(out)
}

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: f64| args.get(key).map_or(Ok(usual), |x| x.parse::<f64>().map_err(|_| format!("{key}: a number")));
    // A file is opened once, however many ask for it: a large one takes half a gigabyte beside its map. A searcher too: it remembers the spots it
    // has solved, so of two bots that think alike only the first one has to.
    let opened: Mutex<HashMap<String, (Shared, Chips)>> = Mutex::new(HashMap::new());
    let overs: Mutex<HashMap<String, (Arc<search::both::Searcher>, Chips)>> = Mutex::new(HashMap::new());
    let solved: Mutex<HashMap<(String, Option<String>), Arc<search::over::Solved>>> = Mutex::new(HashMap::new());
    // Of several with `adviser=` on one file of ours only the first one has to play a file out that others ask too.
    let played: Mutex<HashMap<String, Arc<search::adviser::PlayOuts>>> = Mutex::new(HashMap::new());
    let over = |name: &str| -> Result<(Arc<search::both::Searcher>, Chips), String> {
        let mut overs = overs.lock().expect("no other thread died");
        let mut had = |name: &str| -> Result<(Arc<search::both::Searcher>, Chips), String> {
            if let Some(had) = overs.get(name) {
                return Ok(had.clone());
            }
            let (new, ante) = search::agents::over_reader(name).ok_or(format!("{name}: not a searcher's name"))??;
            // Any two on the same file and menu ask the same question again and again (`unless=lost` beside the one without it, say): the first answer serves both.
            let named = search::over::Named::parse(name.strip_prefix(search::over::PREFIX).expect("it was opened"))?;
            let solved = Arc::clone(solved.lock().expect("no other thread died").entry((named.base, named.menu)).or_default());
            let new = (Arc::new(Arc::into_inner(new).expect("nobody else has it yet").remembering(solved)), ante);
            overs.insert(name.into(), new.clone());
            Ok(new)
        };
        // With `adviser=` it thinks as the one without the word everywhere, and only its moves are others.
        let whole = name;
        let (name, adviser) = search::agents::over_without_adviser(name).transpose()?.map_or((name.to_string(), None), |(name, adviser)| (name, Some(adviser)));
        let name = name.as_str();
        // With `unless=odd` it thinks as the one without the word up to somebody's odd raise, and with `more-turn=` up to the turn, so the two share that.
        let (under, more) = search::agents::over_without_sizes(name).transpose()?.map_or((name.to_string(), None), |(under, more)| (under, Some(more)));
        let (usual, ante) = match search::agents::over_without_rest(&under) {
            None => had(&under)?,
            Some(usual) => {
                let (usual, ante) = had(&usual)?;
                let new = || Ok::<_, String>((Arc::new(usual.resting()?), ante));
                overs.get(&under).cloned().map_or_else(new, Ok)?
            }
        };
        overs.insert(under, (Arc::clone(&usual), ante));
        let own = match more {
            Some(more) => overs.entry(name.into()).or_insert_with(|| (Arc::new(usual.weighing(more)), ante)).0.clone(),
            None => usual,
        };
        let Some(adviser) = adviser else { return Ok((own, ante)) };
        let base = whole.split_once('@').map_or("", |x| x.1);
        let shared = Arc::clone(played.lock().expect("no other thread died").entry(base.into()).or_default());
        let adviser = Arc::new(Arc::into_inner(adviser).expect("nobody else has it yet").sharing(shared));
        Ok(overs.entry(whole.into()).or_insert_with(|| (Arc::new(own.advised_by(adviser)), ante)).clone())
    };
    let chairs = number("--chairs", 6.0)? as usize;
    let filled = |name: &str, strategy: Shared| -> Result<Shared, String> {
        Ok(match search::chairs::chairs_of(name)?.filter(|made_for| made_for.chairs(chairs) > chairs) {
            Some(made_for) => Arc::new(search::chairs::Filled::new(name, strategy, made_for)),
            None => strategy,
        })
    };
    let with_ante = |name: &str| -> Result<(Shared, Chips), String> {
        if name.starts_with(search::over::PREFIX) && search::shelf::under(name).is_none() {
            search::agents::needs_no_council(name)?;
            let (searcher, ante) = over(name)?;
            // The other names get their empty chairs filled where they are opened.
            return Ok((filled(name, searcher)?, ante));
        }
        let mut opened = opened.lock().expect("no other thread died");
        if let Some(had) = opened.get(name) {
            return Ok(had.clone());
        }
        // The sealed week bot, a stranger to everybody: week:GROUPS@FILE (docs/research/runs/week_bot/thinkers).
        let new = match name.strip_prefix("week:") {
            Some(files) => {
                let (groups, file) = files.split_once('@').ok_or("week:GROUPS@FILE")?;
                (Arc::new(weekseat::Week::load(groups, file)) as Shared, 0)
            }
            None => search::agents::strategy(name).map(|x| (x.strategy, x.ante))?,
        };
        opened.insert(name.into(), new.clone());
        Ok(new)
    };
    let once = |name: &str| with_ante(name).map(|x| x.0);
    let open = |name: &str| -> Result<Shared, String> {
        if let Some(trick) = name.strip_prefix("trick:") {
            return Ok(Arc::new(Trick::named(trick, once)?));
        }
        let Some(cut) = name.strip_prefix("cut2:") else { return once(name) };
        let (under, name) = cut.split_once(':').ok_or("cut2:SHARE:NAME")?;
        Ok(Arc::new(Cut2 { file: once(name)?, under: under.parse().map_err(|_| "cut2:SHARE:NAME")? }))
    };
    let plain = open(need("--plain")?)?;
    let names: Vec<&str> = need("--arms")?.split(',').collect();
    let mut arms = vec![];
    // The attackers ask about every hand and know nobody's notes, and the council is a stranger to them: it has no notes either.
    let table = need("--table")?;
    let stranger = matches!(table, "fcpa6" | "trap6" | "wide-t");
    if chairs < 6 && (stranger || table == "gut" || table.starts_with("folk:")) {
        return Err(format!("{table}: at a full table alone (--chairs)"));
    }
    // A bot with a memory in a chair of its own.
    let remembering = |name: &str| -> Result<New, String> {
        if let Some(file) = name.strip_prefix("file:") {
            let file = open(file)?;
            return Ok(Arc::new(move || Box::new(exam::seated_prices::Says(Arc::clone(&file)))));
        }
        if chairs < 6 {
            return Err(format!("{name}: a bot with a memory sits here at a full table alone (--chairs)"));
        }
        if let Some(ask) = search::agents::ask_over(name, 0, with_ante, over) {
            let (words, under) = ask?;
            return Ok(Arc::new(move || Box::new(Asking::new(words, &under))));
        }
        Ok(match search::agents::both_over(name, 0, with_ante, over) {
            Some(both) => {
                let both = both?;
                Arc::new(move || Box::new(Both::new(Arc::clone(&both))))
            }
            None => {
                let council = search::agents::council_named(name, 0).ok_or(format!("{name}: a council, both: or ask:"))??;
                Arc::new(move || Box::new(Noted::new(Arc::clone(&council))))
            }
        })
    };
    let memory = |name: &str| ["council:", search::both::PREFIX, search::ask::PREFIX].iter().any(|x| name.starts_with(x));
    // A bot that says its chances for every hand, with its notes if it keeps any.
    let bot = |name: &str| -> Result<Arm, String> {
        if memory(name) {
            return Ok(Arm { plays: Plays::Remembers(remembering(name)?), same_before_flop: false });
        }
        let (free, name) = name.strip_prefix("free:").map_or((false, name), |x| (true, x));
        Ok(Arm { plays: Plays::Every(if name == "same" { Arc::clone(&plain) } else { open(name)? }), same_before_flop: !free })
    };
    for name in &names {
        if let Some((apart, two)) = name.strip_prefix("more:").map(|x| (false, x)).or(name.strip_prefix("apart:").map(|x| (true, x))) {
            if stranger {
                return Err("more: and apart: aren't for an attacker's table".into());
            }
            let (a, b) = two.split_once(" than ").ok_or("more:NAME than NAME, or apart:")?;
            let both = [remembering(a)?, remembering(b)?];
            arms.push(Arm { plays: if apart { Plays::Apart(both) } else { Plays::Versus(both) }, same_before_flop: false });
            continue;
        }
        if let Some(council) = name.strip_prefix("cut:") {
            let council = search::agents::council_named(council, 0).ok_or("cut:COUNCIL")??;
            let both = Arc::new(search::both::Both::new(council, Arc::new(Cut { file: Arc::clone(&plain), under: 0.1 }))?);
            let plays = if stranger {
                Plays::Every(Arc::new(search::both::Read::new(both)))
            } else {
                Plays::Remembers(Arc::new(move || Box::new(Both::new(Arc::clone(&both))) as Box<dyn Remembers>))
            };
            arms.push(Arm { plays, same_before_flop: false });
            continue;
        }
        if let Some(rest) = name.strip_prefix("open:") {
            arms.push(Arm { plays: Plays::Seats(open_notes(rest)?), same_before_flop: false });
            continue;
        }
        if memory(name) {
            if stranger {
                arms.push(Arm { plays: Plays::Every(open(name)?), same_before_flop: false });
                continue;
            }
            // Read as a strategy it would know nobody here either. In a chair it keeps its notes.
            arms.push(Arm { plays: Plays::Remembers(remembering(name)?), same_before_flop: false });
            continue;
        }
        if let Some(name) = name.strip_prefix("player:") {
            let agent = search::agents::agent(name, 0, &nlhe::Rake::NONE)?;
            let new = move || Box::new(Acts(agent.player())) as Box<dyn Remembers>;
            arms.push(Arm { plays: Plays::Remembers(Arc::new(new)), same_before_flop: false });
            continue;
        }
        let (free, name) = name.strip_prefix("free:").map_or((false, *name), |x| (true, x));
        let (one, name) = name.strip_prefix("one-hand:").map_or((false, name), |x| (true, x));
        let plays = if name == "same" { Arc::clone(&plain) } else { open(name)? };
        arms.push(Arm { plays: if one { Plays::One(plays) } else { Plays::Every(plays) }, same_before_flop: !free });
    }
    let attacker = match table {
        "fcpa6" => Some(Lbr6Config::fcpa6()),
        "trap6" | "wide-t" => Lbr6Config::named(table),
        _ => None,
    };
    let his = match args.get("--his") {
        Some(_) if !attacker.as_ref().is_some_and(Lbr6Config::plays_only_before_the_flop) => return Err("--his is for fcpa6: nobody else here plays a file before the flop alone".into()),
        Some(name) => Some(lbr6::opponents::play_before_the_flop(name, None, blueprint::Load::Map)?.strategy),
        None => None,
    };
    let lone = table.starts_with("lone:") || attacker.is_some();
    let thinkers = table.strip_prefix("think:").map(&open).transpose()?;
    let minds = table.strip_prefix("minds:").map(&open).transpose()?;
    let five = match table.strip_prefix("strong:").or(table.strip_prefix("lone:")) {
        _ if attacker.is_some() => Five::Attacker(Arc::new(attacker.expect("he is"))),
        _ if thinkers.is_some() => Five::Thinkers(thinkers.expect("they are")),
        _ if minds.is_some() => Five::Minds(minds.expect("they are")),
        Some("same") => Five::Strong(Arc::clone(&plain)),
        Some(name) => Five::Strong(open(name)?),
        None if table.starts_with("folk:") => {
            let tiny = match table {
                "folk:still" => false,
                "folk:tiny" => true,
                _ => return Err(format!("{table}: folk:still or folk:tiny")),
            };
            let seed = need("--players")?.parse().map_err(|_| "--players: a seed of the folk's")?;
            Five::People(Arc::new(move |number| {
                let seat = |p: folk::Person| if tiny { Agent::new("tiny", move || Box::new(Tiny(Box::new(p.clone())))) } else { Agent::of("still", p) };
                Ok(folk::persons(seed, number, 5)?.into_iter().map(seat).collect())
            }))
        }
        None if table == "gut" => {
            let seed = need("--players")?.parse().map_err(|_| "--players: a seed of gut's")?;
            Five::People(Arc::new(move |number| Ok((0..5).map(|seat| Agent::of("gut", Anew(gut::Gut::new(gut::tables::traits(seed, number, seat))))).collect())))
        }
        None if table.starts_with("mixed:") => {
            let bad = || format!("{table}: mixed:N:KIND:NAME");
            let [weak, kind, name] = table["mixed:".len()..].splitn(3, ':').collect::<Vec<_>>()[..] else { return Err(bad()) };
            Five::Mixed(Kind::named(kind).ok_or_else(bad)?, weak.parse().map_err(|_| bad())?, open(name)?)
        }
        None if table.starts_with("bait:") => {
            let (many, rest) = table["bait:".len()..].split_once(':').ok_or("bait:N:FOLDS[<SHARE]:pot|least|himself:NAME")?;
            let (folds, under, after, name) = Bait::named(rest)?;
            Five::Baits(Arc::new(Baits::new(open(name)?, many.parse().ok().filter(|n| *n <= 5).ok_or("bait: how many of the five")?, folds, under, after)))
        }
        None if table.starts_with("bot:") => Five::Bot(Arc::new(bot(&table["bot:".len()..])?)),
        None => Five::Weak(Kind::named(table).ok_or(format!("no kind is called {table}"))?),
    };
    // The same people again, to be asked with every hand they could hold (`--ways all`).
    let asked: Option<Moody> = match table {
        "folk:still" => {
            let seed = need("--players")?.parse().map_err(|_| "--players: a seed of the folk's")?;
            let says = |p: &folk::Person| {
                let p = p.clone();
                Some(Arc::new(move |view: &View<'_>| p.says(view)) as Says)
            };
            Some(Arc::new(move |number| Ok(folk::persons(seed, number, 5)?.into_iter().map(|p| Box::new(Keeps::new(p, says)) as Box<dyn Sits>).collect())))
        }
        "gut" => {
            let seed = need("--players")?.parse().map_err(|_| "--players: a seed of gut's")?;
            Some(Arc::new(move |number| Ok((0..5).map(|seat| Box::new(Keeps::new(gut::Gut::new(gut::tables::traits(seed, number, seat)), |_| None)) as Box<dyn Sits>).collect())))
        }
        _ => None,
    };
    let seed = number("--seed", -1.0)?;
    if seed < 0.0 {
        return Err("--seed is missing".into());
    }
    let priced = match args.get("--price-on") {
        None => None,
        Some(on) => {
            let [Arm { plays: Plays::Versus(bots), .. }] = &arms[..] else { return Err("--price-on: one arm, more:NAME than NAME".into()) };
            if chairs < 6 || ["--stacks", "--own", "--side", "--until"].iter().any(|x| args.contains_key(x)) {
                return Err("--price-on: six players with 100 big blinds, and every hand of the session".into());
            }
            Some(Pricing { plain: Arc::clone(&plain), bots: bots.clone(), on: remembering(on)?, five: five.clone(), players: number("--players", 1_316_601.0)? as u64, seed: seed as u64, hands: number("--hands", 300.0)? as u64,
                deals: (number("--deals", 200.0)? as usize), leads: None })
        }
    };
    let job = Job {
        plain,
        arms,
        five,
        his,
        lone,
        players: number("--players", 1_316_601.0)? as u64,
        seed: seed as u64,
        hands: number("--hands", 300.0)? as u64,
        stacks: exam::tables::stacks(args.get("--stacks").copied())?,
        own: number("--own", 0.0).map(|x| (x > 0.0).then_some((100.0 * x) as Chips))?,
        chairs,
        pairs: number("--pairs", 200.0)? as usize,
        ways: (0..3).filter(|&w| args.get("--ways").is_none_or(|x| x.split(',').any(|y| y == ["dealt", "own", "all"][w]))).map(|w| Hands::WAYS[w]).collect(),
        own_parts: (number("--own-parts", 1.0)? as usize).max(1),
        last_cards: (number("--last-cards", 1.0)? as usize).max(1),
        asked,
        whole_from: number("--whole-from", 0.0)?,
        awake: match args.get("--awake").copied() {
            None | Some("no") => false,
            Some("yes") => true,
            Some(x) => return Err(format!("--awake {x}: yes or no")),
        },
        until: match args.get("--until").copied() {
            None | Some("river") => Street::River,
            Some("turn") => Street::Turn,
            Some("flop") => Street::Flop,
            Some(x) => return Err(format!("--until {x}: flop, turn or river")),
        },
        side: number("--side", 0.0)? as u64,
        pile: None,
        rivers: match args.get("--rivers").copied() {
            None | Some("forks") => None,
            Some("whole") => Some(Rivers { draws: number("--draws", 64.0)? as u64, rare: number("--rare", 0.002)? }),
            Some(x) => return Err(format!("--rivers {x}: forks or whole")),
        },
        turns: match args.get("--turns").map(|x| x.split(':').collect::<Vec<_>>()) {
            None => None,
            Some(x) if x == ["forks"] => None,
            Some(x) => {
                let bad = || format!("--turns {}: forks or whole:POT:RIVERS:RARE", x.join(":"));
                let ["whole", pot, rivers, rare] = x[..] else { return Err(bad()) };
                let number = |x: &str| x.parse::<f64>().ok().filter(|x| *x >= 0.0).ok_or_else(bad);
                Some(Turns { pot: number(pot)?.max(1.0), rivers: number(rivers)? as usize, rare: number(rare)?, thinks: args.get("--thinks").map(|name| open(name)).transpose()? })
            }
        },
    };
    let (first, count) = (number("--first", 0.0)? as u64, number("--count", 1.0)? as u64);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", 4.0)? as usize).build().map_err(|e| e.to_string())?;
    let short = |x: f64| (x * 100.0).round() / 100.0;
    let (single, detail) = (args.get("--each") != Some(&"no"), args.contains_key("--detail"));
    let fork = |f: &Fork| {
        let kinds: Vec<_> = (0..25).filter(|i| f.kinds[i / 5][i % 5] != 0.0).map(|i| json!([i / 5, i % 5, short(f.kinds[i / 5][i % 5])])).collect();
        json!([f.deal, f.street, f.players, f.pot, f.call, short(f.value), (f.apart * 1e4).round() / 1e4, kinds, short(f.thinks)])
    };
    let steps = args.get("--steps") == Some(&"yes");
    if steps && (job.rivers.is_some() || job.turns.is_some()) {
        return Err("--steps: a street that is worked out as a whole has no steps".into());
    }
    let arm = |s: &Sums| {
        let mut row = json!({
            "chips": short(s.chips), "ways": s.ways.map(short), "noise": s.noise.map(|x| x.round()), "streets": s.streets.map(short), "thinks": short(s.thinks),
            "decisions": s.decisions, "forks": s.forks, "odd": s.odd, "thinking": short(s.thinking), "pricing": short(s.pricing),
        });
        if steps {
            let all = (0..48).map(|i| (i, short(s.first[i / 12][i % 12]))).filter(|x| x.1 != 0.0);
            row["steps"] = all.map(|(i, x)| json!([i / 12, i % 12 / 3, i % 3, x])).collect();
        }
        row
    };
    let done = match args.get("--done") {
        Some(file) if std::path::Path::new(file).exists() => {
            let text = std::fs::read_to_string(file).map_err(|e| format!("{file}: {e}"))?;
            let of = |line: &str| serde_json::from_str::<serde_json::Value>(line).ok().and_then(|x| x["number"].as_u64()).ok_or(format!("{file}: a broken line"));
            text.lines().map(of).collect::<Result<Vec<u64>, String>>()?
        }
        _ => vec![],
    };
    let left: Vec<u64> = (first..first + count).filter(|n| !done.contains(n)).collect();
    let (next, start, minutes) = (AtomicUsize::new(0), Instant::now(), number("--minutes", f64::INFINITY)?);
    let wrong: Mutex<Option<String>> = Mutex::new(None);
    pool.broadcast(|_| {
        while start.elapsed().as_secs_f64() < 60.0 * minutes && wrong.lock().expect("no panic").is_none() {
            let Some(&n) = left.get(next.fetch_add(1, Ordering::Relaxed)) else { break };
            let from = Instant::now();
            let row = match priced.as_ref().map_or_else(|| job.row(n), |x| x.row(n)) {
                Ok(row) => row,
                Err(e) => {
                    *wrong.lock().expect("no panic") = Some(e);
                    break;
                }
            };
            let arms: Vec<_> = row.arms.iter().map(arm).collect();
            let each: Vec<Vec<_>> = row.each.iter().filter(|_| single).map(|x| x.iter().map(|h| h.map(short)).collect()).collect();
            println!("{}", json!({"number": n, "hands": row.hands, "seconds": short(from.elapsed().as_secs_f64()), "file": short(row.file), "arms": arms, "each": each}));
            if detail {
                println!("{}", json!({"number": n, "detail": row.forks.iter().map(|x| x.iter().map(fork).collect::<Vec<_>>()).collect::<Vec<_>>()}));
            }
        }
    });
    if let Some(e) = wrong.into_inner().expect("no panic") {
        return Err(e);
    }
    // A row of its own, only beside a bot with two gears: questions to the thinking after the flop with two in, and those that the high gear answered, all such bots together.
    let [asked, high] = search::gears::asked();
    if asked > 0 {
        println!("{{\"gears\":[{asked},{high}]}}");
    }
    // Leaf values on the spot: the ends whose betting the file can't follow are checked down.
    let [ends, lost] = search::live::worked();
    if ends > 0 {
        eprintln!("leaves worked out on the spot: {ends}, checked down because the file can't follow: {lost}");
    }
    Ok(())
}

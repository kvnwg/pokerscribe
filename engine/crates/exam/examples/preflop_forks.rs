//! Where before the flop another way to answer foreign bet sizes wins or loses against our plain file, by its forks
//! (`exam::forks`; `docs/research/runs/preflop_search/README.md`): a JSON line for every table number.
//!
//! ```text
//! preflop_forks --plain NAME --arms 'NAME[;NAME...]' --table formula|amateur|learned|strong:NAME|strong:same|lone:NAME|lone:same --seed N
//!       [--menu six-mwi] [--players SEED] [--first 0] [--count 1] [--hands 1000] [--pairs 32] [--threads 4]
//! ```
//!
//! Each decision before the flop belongs to one pile (its number is `9 * far + 3 * raises + players`):
//! - raises: 0, 1 or 2: we face a first raise, a second, a third or later one;
//! - far: 1 if another seat has done something more than one big blind from every size of our menu there (the rule by which
//!   `pfsearch:` starts), 0 if another seat has only raised by a size that our menu doesn't have within 10%;
//! - players: 0, 1 or 2: two are still in, three, or more.
//!
//! 18: nobody has raised by a foreign size. 19: after the flop.
//!
//! A name may also be `foreign:FILE|PATCH`: the foreign players with whom a patch was trained (`patch_make --foreign-out`).

use std::collections::HashMap;
use std::sync::Arc;
use std::time::Instant;

use abstract_game::{Offers, TableMenus};
use exam::forks::{Arm, Five, Hands, Job, Pile, Plays, Shared, Sums};
use exam::Kind;
use lbr::PublicState;
use nlhe::{Action, Street};
use rayon::prelude::*;
use search::quality::rest::oddness;
use search::real::{config, rebuild};
use search::table_preflop::off_menu_by;
use serde_json::json;

fn pile(menus: TableMenus) -> Pile {
    Box::new(move |public: &PublicState<'_>| {
        if public.street() != Street::Preflop {
            return 19;
        }
        let me = public.current_player().expect("someone is to act");
        let chips = public.big_blind() as f64;
        let mut state = rebuild(&config(public), &[], &[]);
        let (mut near, mut far, mut raises, mut known) = (false, false, 0, Vec::new());
        for m in public.history() {
            known.clear();
            menus.offer(&state, &mut known);
            if m.seat as usize != me {
                far |= off_menu_by(&state, &known, m.action, chips);
                near |= oddness(&PublicState::new(&state), m.action, known.iter().copied()) > 0;
            }
            raises += usize::from(matches!(m.action, Action::RaiseTo(_)));
            state.apply(m.action).expect("it was played");
        }
        if !near && !far {
            return 18;
        }
        let within = (0..public.num_players()).filter(|&p| !public.is_folded(p)).count();
        9 * usize::from(far) + 3 * (raises.clamp(1, 3) - 1) + within.clamp(2, 4) - 2
    })
}

fn main() -> Result<(), String> {
    let words: Vec<String> = std::env::args().skip(1).collect();
    let args: HashMap<&str, &str> = words.chunks(2).map(|x| (x[0].as_str(), x.get(1).map_or("", |v| v.as_str()))).collect();
    let need = |key: &str| args.get(key).copied().ok_or(format!("{key} is missing"));
    let number = |key: &str, usual: Option<u64>| match args.get(key) {
        Some(x) => x.replace('_', "").parse::<u64>().map_err(|_| format!("{key}: a number")),
        None => usual.ok_or(format!("{key} is missing")),
    };
    let open = |name: &str| -> Result<Shared, String> {
        match search::patch::Foreign::open(name) {
            Some(foreign) => Ok(Arc::new(foreign?)),
            None => Ok(search::agents::strategy(name)?.strategy),
        }
    };
    let plain = open(need("--plain")?)?;
    let same = |name: &str| if name == "same" { Ok(Arc::clone(&plain)) } else { open(name) };
    let arms = need("--arms")?.split(';').map(|n| Ok(Arm { plays: Plays::Every(same(n)?), same_before_flop: false })).collect::<Result<Vec<_>, String>>()?;
    let table = need("--table")?;
    let five = match table.strip_prefix("strong:").or(table.strip_prefix("lone:")) {
        Some(name) => Five::Strong(same(name)?),
        None => Five::Weak(Kind::named(table).ok_or(format!("no kind is called {table}"))?),
    };
    let menu = args.get("--menu").copied().unwrap_or("six-mwi");
    let job = Job {
        arms,
        five,
        his: None,
        lone: table.starts_with("lone:"),
        players: number("--players", Some(1_316_601))?,
        seed: number("--seed", None)?,
        hands: number("--hands", Some(1000))?,
        stacks: arena::Stacks::Equal,
        own: None,
        chairs: 6,
        pairs: number("--pairs", Some(32))? as usize,
        ways: vec![Hands::All],
        own_parts: 1,
        last_cards: 1,
        whole_from: 0.0,
        awake: false,
        from_three: false,
        from_new: false,
        until: nlhe::Street::River,
        asked: None,
        side: 0,
        pile: Some(pile(blueprint::table_menus(menu).map_err(|e| format!("{menu}: {e}"))?)),
        rivers: None,
        turns: None,
        plain,
    };
    let (first, count) = (number("--first", Some(0))?, number("--count", Some(1))?);
    let pool = rayon::ThreadPoolBuilder::new().num_threads(number("--threads", Some(4))? as usize).build().map_err(|e| e.to_string())?;
    let short = |x: f64| (x * 100.0).round() / 100.0;
    let arm = |s: &Sums| {
        // Decisions, forks, how far the mixes are apart, chips.
        let piles: Vec<_> = s.piles[..20].iter().map(|h| json!([h.decisions, h.forks, short(h.apart), short(h.value)])).collect();
        json!({
            "chips": short(s.chips), "value": short(s.ways[2]), "noise": s.noise[2].round(), "piles": piles,
            "thinking": short(s.thinking), "pricing": short(s.pricing),
        })
    };
    pool.install(|| {
        (first..first + count).collect::<Vec<u64>>().into_par_iter().with_max_len(1).try_for_each(|n| {
            let from = Instant::now();
            let row = job.row(n)?;
            println!("{}", json!({"number": n, "hands": row.hands, "seconds": short(from.elapsed().as_secs_f64()), "arms": row.arms.iter().map(arm).collect::<Vec<_>>()}));
            Ok(())
        })
    })
}

//! The council on top of a bot that somebody else made (`crates/outside`): the bot's chances stand where
//! our file's do. The council needs nothing else of a file: no betting tree and no card groups. It asks for
//!
//! - the chances of the hand we hold, at each of our decisions;
//! - the chances of every hand, at a move of another player (would a copy of the bot have done that?);
//! - the chances of one hand after the other while copies of the bot play a hand out (the hedge).
//!
//! `docs/research/runs/outside_bot/COUNCIL_ON_B.md` says what that costs and what is still missing.

use std::path::Path;
use std::sync::Arc;

use outside::strategy::{parse, Asked};

use crate::agent::{Council, Named};
use crate::File;

impl File for Asked {}

/// The council on the bot at `rest`: `127.0.0.1:PORT[-LAST_PORT][?suits=on|off][&OPTION=VALUE...]`, with the
/// options of [`Named`] but those of a file (`tables`, `read`, `map`). Also the bot as it is asked, whose
/// counts say how often and whether every answer could be used.
pub fn open(rest: &str) -> Result<(Council, Arc<Asked>), String> {
    let (at, options) = rest.split_once('?').unwrap_or((rest, ""));
    let (suits, others): (Vec<&str>, Vec<&str>) = options.split('&').partition(|x| x.starts_with("suits="));
    let (settings, suits) = match suits[..] {
        [] => parse(at)?,
        [one] => parse(&format!("{at}?{one}"))?,
        _ => return Err("suits= once".into()),
    };
    let text = format!("{at}?{}", others.join("&"));
    let named = Named::parse(&text)?;
    if named.tables.is_some() || named.load != Default::default() || named.read != Default::default() {
        return Err(format!("{rest}: tables=, read= and map= are for a strategy file"));
    }
    debug_assert_eq!(named.file, Path::new(at));
    let bot = Arc::new(Asked::new(settings, suits)?);
    let file: Arc<dyn File> = bot.clone();
    Ok((Council::new(file, named.options), bot))
}

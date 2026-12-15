//! Rule 4's guards for opponent profiles (L3, `docs/research/runs/l3/DESIGN.md`, 7.1).
//!
//! A profile book, the six-max observer and the adaptive agent X can be made only with an
//! [`Environment`], and only our own are accepted: the simulator and the arena, both of which
//! play our own bots. A live environment ([`Environment::live`]) is refused unless its name is
//! in [`AUTHORIZED_LIVE_ENVIRONMENTS`], which is empty: no live environment is authorized for
//! opponent notes or profiling. A test holds that constant equal to the table of
//! `docs/research/AUTHORIZATION.md` ("Environments authorized for opponent notes"), failing
//! closed, so neither changes without the other; the table changes only when Kevin records
//! written authorization that covers opponent notes or profiling specifically.
//!
//! The environment is self-declared by the host: nothing in code can stop a host from
//! declaring the simulator while reading a live table, and ids are host strings. These guards
//! make an accidental or casual use impossible and a deliberate one visible in review; the
//! app has no path to them (the import-closure scan and the binding's tripwire, 7.1(3)).

use std::fmt;

/// Live environments authorized for opponent notes or profiling, by normalized name
/// ([`normalize`]). Empty: none is. It must equal the table in
/// `docs/research/AUTHORIZATION.md` (a test).
pub const AUTHORIZED_LIVE_ENVIRONMENTS: &[&str] = &[];

/// The heading of `AUTHORIZATION.md`'s table that [`AUTHORIZED_LIVE_ENVIRONMENTS`] mirrors.
pub const AUTHORIZATION_HEADING: &str = "### Environments authorized for opponent notes";

/// Where a profile is kept and played: our simulator, our arena, or (refused unless
/// authorized) a live environment.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Environment(Kind);

#[derive(Clone, Debug, PartialEq, Eq)]
enum Kind {
    Simulator,
    Arena,
    Live(String),
}

/// A refusal, with the reason.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct EnvError(pub String);

impl fmt::Display for EnvError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for EnvError {}

/// Lower case, inner runs of white space made one space, trimmed.
pub fn normalize(name: &str) -> String {
    name.split_whitespace()
        .collect::<Vec<_>>()
        .join(" ")
        .to_lowercase()
}

impl Environment {
    /// Our simulator (`tools/simulate.py`, `tools/compare.py`): our own bots.
    pub fn simulator() -> Environment {
        Environment(Kind::Simulator)
    }

    /// Our arena and LBR6 runs: our own agents.
    pub fn arena() -> Environment {
        Environment(Kind::Arena)
    }

    /// A live environment: refused unless `name`, normalized, is in
    /// [`AUTHORIZED_LIVE_ENVIRONMENTS`] (empty today, so always refused).
    pub fn live(name: &str) -> Result<Environment, EnvError> {
        let n = normalize(name);
        if AUTHORIZED_LIVE_ENVIRONMENTS.contains(&n.as_str()) {
            Ok(Environment(Kind::Live(n)))
        } else {
            Err(EnvError(format!(
                "no live environment is authorized for opponent notes or profiling ({n:?} is \
                 not in AUTHORIZATION.md's table); opponent profiles run only in our simulator \
                 and arena (rule 4)"
            )))
        }
    }

    /// The name a book records: `simulator`, `arena`, or `live:<name>`.
    pub fn name(&self) -> String {
        match &self.0 {
            Kind::Simulator => "simulator".to_string(),
            Kind::Arena => "arena".to_string(),
            Kind::Live(n) => format!("live:{n}"),
        }
    }

    /// Reads a recorded name back, with the same refusals as the constructors.
    pub fn from_name(name: &str) -> Result<Environment, EnvError> {
        match name {
            "simulator" => Ok(Environment::simulator()),
            "arena" => Ok(Environment::arena()),
            _ => match name.strip_prefix("live:") {
                Some(n) => Environment::live(n),
                None => Err(EnvError(format!("unknown environment {name:?}"))),
            },
        }
    }

    /// One of our own: the simulator or the arena.
    pub fn is_ours(&self) -> bool {
        matches!(self.0, Kind::Simulator | Kind::Arena)
    }

    /// The prefix every profile id carries here (4.3): `sim:` or `arena:`.
    pub fn prefix(&self) -> String {
        match &self.0 {
            Kind::Simulator => "sim:".to_string(),
            Kind::Arena => "arena:".to_string(),
            Kind::Live(n) => format!("live:{n}:"),
        }
    }

    /// Refuses an id outside this environment's namespace, or one with nothing after the
    /// prefix.
    pub fn check_id(&self, id: &str) -> Result<(), EnvError> {
        let prefix = self.prefix();
        match id.strip_prefix(&prefix) {
            Some(rest) if !rest.trim().is_empty() => Ok(()),
            _ => Err(EnvError(format!(
                "the id {id:?} is outside the {} environment's namespace ({prefix}...)",
                self.name()
            ))),
        }
    }

    /// Whether a book recorded in `recorded` may be opened here: a simulator or arena book
    /// opens in either of those two (both ours); a live book never opens.
    pub fn may_open(&self, recorded: &str) -> Result<(), EnvError> {
        let book = Environment::from_name(recorded)?;
        if book.is_ours() && self.is_ours() {
            Ok(())
        } else {
            Err(EnvError(format!(
                "a {} book does not open in the {} environment",
                book.name(),
                self.name()
            )))
        }
    }

    /// Notes for people come only from our own environments (7.1(6)).
    pub fn check_notes(&self) -> Result<(), EnvError> {
        if self.is_ours() {
            Ok(())
        } else {
            Err(EnvError(format!(
                "notes are written only for books of the simulator or the arena, not {}",
                self.name()
            )))
        }
    }
}

/// The environments listed in `AUTHORIZATION.md`'s table, normalized: the rows of the first
/// table under [`AUTHORIZATION_HEADING`], whose header row must be exactly
/// `| Environment | Authorization | Date |`. Fails, never an empty list, when the heading,
/// the table or its header is missing or a row can't be read.
pub fn authorized_in_record(text: &str) -> Result<Vec<String>, EnvError> {
    let mut lines = text.lines();
    lines
        .by_ref()
        .find(|l| l.trim() == AUTHORIZATION_HEADING)
        .ok_or_else(|| EnvError(format!("no heading {AUTHORIZATION_HEADING:?}")))?;
    let mut table = lines
        .skip_while(|l| !l.trim_start().starts_with('|'))
        .take_while(|l| l.trim_start().starts_with('|'));
    let cells = |l: &str| -> Vec<String> {
        let t = l.trim();
        t.trim_start_matches('|')
            .trim_end_matches('|')
            .split('|')
            .map(|c| c.trim().to_string())
            .collect()
    };
    let header = table
        .next()
        .ok_or_else(|| EnvError("no table under the heading".to_string()))?;
    if cells(header) != ["Environment", "Authorization", "Date"] {
        return Err(EnvError(format!("the table's header is {header:?}")));
    }
    let rule = table
        .next()
        .ok_or_else(|| EnvError("the table has no separator row".to_string()))?;
    if !cells(rule)
        .iter()
        .all(|c| !c.is_empty() && c.chars().all(|x| x == '-' || x == ':'))
    {
        return Err(EnvError(format!("the table's separator row is {rule:?}")));
    }
    let mut out = Vec::new();
    for row in table {
        let c = cells(row);
        if c.len() != 3 || c.iter().any(|x| x.is_empty()) {
            return Err(EnvError(format!("a row that can't be read: {row:?}")));
        }
        out.push(normalize(&c[0]));
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    const RECORD: &str = concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../../docs/research/AUTHORIZATION.md"
    );

    #[test]
    fn our_environments_are_accepted_and_live_ones_refused() {
        assert!(Environment::simulator().is_ours());
        assert!(Environment::arena().is_ours());
        for name in [
            "GGPoker",
            "ggpoker",
            "  GG   Poker ",
            "247 Free Poker",
            "",
            "simulator",
        ] {
            assert!(Environment::live(name).is_err(), "{name:?}");
        }
        assert!(Environment::from_name("live:ggpoker").is_err());
        assert!(Environment::from_name("sim").is_err());
        assert_eq!(
            Environment::from_name("simulator"),
            Ok(Environment::simulator())
        );
        assert_eq!(Environment::from_name("arena"), Ok(Environment::arena()));
        assert_eq!(normalize("  GG   Poker "), "gg poker");
    }

    #[test]
    fn ids_stay_in_their_namespace() {
        let sim = Environment::simulator();
        assert!(sim.check_id("sim:station0").is_ok());
        for bad in [
            "arena:x#1",
            "station0",
            "sim:",
            "sim:  ",
            "SIM:station0",
            "live:x",
        ] {
            assert!(sim.check_id(bad).is_err(), "{bad}");
        }
        let arena = Environment::arena();
        assert!(arena.check_id("arena:x#3").is_ok());
        assert!(arena.check_id("sim:station0").is_err());
    }

    #[test]
    fn books_open_only_between_our_environments() {
        for here in [Environment::simulator(), Environment::arena()] {
            assert!(here.may_open("simulator").is_ok());
            assert!(here.may_open("arena").is_ok());
            assert!(here.may_open("live:ggpoker").is_err());
            assert!(here.may_open("other").is_err());
            assert!(here.check_notes().is_ok());
        }
    }

    /// The constant equals `AUTHORIZATION.md`'s table, read fail-closed.
    #[test]
    fn the_constant_is_the_authorization_records_table() {
        let text = std::fs::read_to_string(RECORD).expect("AUTHORIZATION.md is readable");
        let listed = authorized_in_record(&text).expect("the table reads");
        let mut constant: Vec<String> = AUTHORIZED_LIVE_ENVIRONMENTS
            .iter()
            .map(|s| normalize(s))
            .collect();
        let mut listed = listed;
        constant.sort();
        listed.sort();
        assert_eq!(
            constant, listed,
            "the constant and AUTHORIZATION.md's table differ"
        );
        for name in AUTHORIZED_LIVE_ENVIRONMENTS {
            assert_eq!(
                *name,
                normalize(name),
                "the constant holds normalized names"
            );
        }
    }

    /// The reader fails closed: no heading, no table, a wrong header, an unreadable row.
    #[test]
    fn the_record_reader_fails_closed() {
        let good = "x\n### Environments authorized for opponent notes\n\ntext\n\n\
                    | Environment | Authorization | Date |\n| --- | --- | --- |\n\nafter\n";
        assert_eq!(authorized_in_record(good), Ok(Vec::new()));
        let one = good.replace(
            "| --- | --- | --- |\n",
            "| --- | --- | --- |\n| GG  Poker | an email | 1 Jan 2027 |\n",
        );
        assert_eq!(authorized_in_record(&one), Ok(vec!["gg poker".to_string()]));
        let bad = [
            "nothing here".to_string(),
            good.replace(
                "### Environments authorized for opponent notes",
                "### Other",
            ),
            good.replace(
                "| Environment | Authorization | Date |\n| --- | --- | --- |\n",
                "",
            ),
            good.replace("| Environment | Authorization | Date |", "| Name | Date |"),
            good.replace("| --- | --- | --- |\n", ""),
            good.replace(
                "| --- | --- | --- |\n",
                "| --- | --- | --- |\n| GGPoker | | |\n",
            ),
            good.replace(
                "| --- | --- | --- |\n",
                "| --- | --- | --- |\n| GGPoker |\n",
            ),
        ];
        for text in &bad {
            assert!(authorized_in_record(text).is_err(), "{text:?}");
        }
    }
}

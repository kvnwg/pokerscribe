//! What a blueprint run is: the game (stack depth, bet menu, bucket tables) and how it is
//! trained. Written as JSON next to every checkpoint and in every strategy file's header.

use std::path::PathBuf;

use abstract_game::{
    parse_table_menus, GameConfig, Goal, Limp, Menus, ShareSpec, Size, TableMenus, TableRules,
    TABLE_MENU_NAMES,
};
use cfr::{MccfrConfig, Sampling};
use serde::{Deserialize, Serialize};

/// Blinds are 50 and 100 chips in every blueprint.
pub const BIG_BLIND: u32 = 100;

fn is_zero(n: &u32) -> bool {
    *n == 0
}

fn is_no_rake(rake: &format::Rake) -> bool {
    *rake == format::Rake::NONE
}

fn is_false(b: &bool) -> bool {
    !*b
}

/// The menus this crate knows by name: `abstract_game`'s five ready-made ones and `rich`.
pub const MENU_NAMES: [&str; 6] = ["push_fold", "minimal", "small", "standard", "wide", "rich"];

/// A menu by name. `rich` is the default menu after the flop with the wide menu's
/// preflop (8 opens, 5 3-bets, 4 4-bets, 2 5-bets, each with all in): the kind of game
/// the Phase 6 run is planned for.
pub fn menu(name: &str) -> Option<Menus> {
    Some(match name {
        "push_fold" => Menus::push_fold(),
        "minimal" => Menus::minimal(),
        "small" => Menus::small(),
        "standard" => Menus::standard(),
        "wide" => Menus::wide(),
        "rich" => {
            let mut menus = Menus::standard();
            menus.streets[0] = Menus::wide().streets[0].clone();
            menus
        }
        _ => return None,
    })
}

/// Sizes as text: `2.5x, all in`, or `none`.
fn describe_sizes(sizes: &[Size]) -> String {
    if sizes.is_empty() {
        "none".to_string()
    } else {
        sizes
            .iter()
            .map(|s| s.to_string())
            .collect::<Vec<_>>()
            .join(", ")
    }
}

/// Four streets of raise levels as text: `preflop: ... | ...; flop: ...; ...`.
fn describe_streets(streets: &[Vec<Vec<Size>>; 4]) -> String {
    let names = ["preflop", "flop", "turn", "river"];
    let parts: Vec<String> = streets
        .iter()
        .zip(names)
        .map(|(levels, name)| {
            let levels: Vec<String> = levels.iter().map(|l| describe_sizes(l)).collect();
            format!("{name}: {}", levels.join(" | "))
        })
        .collect();
    parts.join("; ")
}

/// A menu as one line of text, for headers and logs.
pub fn describe_menu(menus: &Menus) -> String {
    format!("{}; limp {}", describe_streets(&menus.streets), menus.limp)
}

/// A table menu as one line of text, for headers and logs.
pub fn describe_table_menus(menus: &TableMenus) -> String {
    let opens: Vec<String> = menus
        .opens
        .iter()
        .enumerate()
        .filter_map(|(seat, o)| {
            o.as_ref()
                .map(|o| format!("seat {seat}: {}", describe_sizes(o)))
        })
        .collect();
    let limp = match menus.limp {
        Limp::Nobody => "nobody".to_string(),
        Limp::SmallBlind => "small blind".to_string(),
        Limp::Everyone => "everyone".to_string(),
        Limp::Limited { .. } | Limp::Merged => LimpRule::from(menus.limp).to_string(),
    };
    format!(
        "two players: {}. three or more: {}. opens: {}. limp: {limp}",
        describe_streets(&menus.heads_up),
        describe_streets(&menus.multiway),
        if opens.is_empty() {
            "as above".to_string()
        } else {
            opens.join("; ")
        },
    )
}

/// A table menu by name: one of [`TABLE_MENU_NAMES`], a heads-up menu ([`MENU_NAMES`])
/// used at every pot size, or `spec:` and a menu's text ([`abstract_game::menu_spec`], design
/// B's E1; part 1 of `docs/research/runs/s1b/blueprint2/INTERFACES.md`).
pub fn table_menus(name: &str) -> Result<TableMenus, String> {
    if let Some(text) = name.strip_prefix("spec:") {
        return parse_table_menus(text);
    }
    TableMenus::by_name(name)
        .or_else(|| menu(name).map(|m| TableMenus::from_menus(&m)))
        .ok_or_else(|| {
            format!(
                "unknown menu {name:?}: one of {} or a heads-up menu ({})",
                TABLE_MENU_NAMES.join(", "),
                MENU_NAMES.join(", ")
            )
        })
}

/// Pluribus-style negative-regret pruning, in big blinds.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct PruneSettings {
    pub warmup: u64,
    pub threshold: f64,
    pub probability: f64,
    /// `cfr`'s importance-weighted pruning: unpruned traversals weight the regret updates that
    /// pruned ones skip by 1 / (1 - probability), so pruning is unbiased (the cfr README,
    /// "Pruning"). It changes the strategy wherever pruning fires, so it is off unless a spec
    /// asks for it, and a spec without it is the one before it, byte for byte.
    #[serde(default, skip_serializing_if = "is_false")]
    pub importance_weighted: bool,
}

/// Pluribus's memory layout (ROADMAP 4.1 item 4; `cfr::DenseLayout`, [`crate::dense`]):
/// regrets and strategy sums laid out by the betting tree with no index, the average
/// strategy kept everywhere as the index keeps it (Kevin, 2 Dec 2026), so the run is the
/// index's: on one thread every regret, strategy sum and draw is the same, bit for bit, and
/// so is the strategy file. `"dense": {}` in a table spec. Table runs only.
///
/// The first version averaged snapshots of the current strategy after the flop instead
/// (`first_snapshot`, `snapshot_every`); that average failed BR6 at lab scale and was dropped
/// (`docs/research/runs/phase8b/s1a/NO_WORSE.md`). Its two fields are still read, so the
/// specs and files of those runs load, but a run that asks for them is refused
/// ([`DenseSettings::check`]).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct DenseSettings {
    /// The dropped snapshot mean's first snapshot: read, never trained.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub first_snapshot: Option<u64>,
    /// The dropped snapshot mean's interval: read, never trained.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub snapshot_every: Option<u64>,
}

impl DenseSettings {
    /// An error for settings no run may train with: the dropped snapshot mean's.
    pub fn check(&self) -> Result<(), String> {
        if self.first_snapshot.is_some() || self.snapshot_every.is_some() {
            return Err(
                "dense: the snapshot mean (`first_snapshot`, `snapshot_every`) was \
                        dropped on 2 Dec 2026 (it failed BR6); the dense layout keeps the full \
                        average: write `\"dense\": {}`"
                    .into(),
            );
        }
        Ok(())
    }
}

/// `training.tremble`: the others' hands tremble while the blueprint is trained ([`cfr::Tremble`]).
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct TrembleSettings {
    /// The chance that one of the others' moves is drawn evenly from all moves. Above 0, at most 0.5.
    pub chance: f64,
    /// Left out: the others really err. A number from 0 to 1: the game itself, nearly
    /// ([`cfr::Tremble::corrected`]).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub corrected: Option<f64>,
}

impl TrembleSettings {
    pub fn check(&self) -> Result<(), String> {
        if !(self.chance > 0.0 && self.chance <= 0.5) {
            return Err(format!(
                "`training.tremble`: a chance above 0 and at most 0.5, not {} (left out: no trembling)",
                self.chance
            ));
        }
        if self.corrected.is_some_and(|x| !(0.0..=1.0).contains(&x)) {
            return Err("`training.tremble`: `corrected` is from 0 to 1".into());
        }
        Ok(())
    }
}

impl From<TrembleSettings> for cfr::Tremble {
    fn from(t: TrembleSettings) -> cfr::Tremble {
        cfr::Tremble {
            chance: t.chance,
            corrected: t.corrected,
        }
    }
}

/// `training.weak_seats`: some of the others are weak players while the blueprint is trained ([`crate::weak_seats`]).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct WeakSeatsSettings {
    /// The chance that one of the others is a weak player for a whole deal. Above 0, at most 0.5.
    pub chance: f64,
    /// Their kinds, a letter each (the council's `GTDR`).
    pub kinds: String,
    /// The seed that draws those who aren't in a file.
    pub people: u64,
}

impl WeakSeatsSettings {
    pub fn check(&self) -> Result<(), String> {
        if !(self.chance > 0.0 && self.chance <= 0.5) {
            return Err(format!(
                "`training.weak_seats`: a chance above 0 and at most 0.5, not {} (left out: nobody is weak)",
                self.chance
            ));
        }
        if self.kinds.is_empty() || !self.kinds.bytes().all(|c| c.is_ascii_uppercase()) {
            return Err(format!("`training.weak_seats`: a capital letter for each kind, not {:?}", self.kinds));
        }
        Ok(())
    }
}

/// How the blueprint is trained: external-sampling MCCFR from the cfr crate, on the one hand
/// each player is dealt or on every hand of the trained player (`every_hand`).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Training {
    pub seed: u64,
    /// Threads that traverse at once (1 is deterministic).
    pub threads: usize,
    /// Integer regrets with this many units per big blind (100 is one unit a chip at the
    /// default blinds), or `None` for 64-bit floats.
    pub compact_scale: Option<f64>,
    /// Regrets never fall below this many big blinds.
    pub regret_floor: Option<f64>,
    /// Linear weighting: every `interval` iterations up to iteration `until`, regrets and
    /// strategy sums are multiplied by k / (k + 1).
    pub linear: Option<[u64; 2]>,
    pub pruning: Option<PruneSettings>,
    /// Pluribus's memory layout, or `None` for the index (the default). Left out of the
    /// JSON when off, so specs and the files that record them are as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub dense: Option<DenseSettings>,
    /// Update every hand the trained player could hold in each traversal, not the one hand
    /// it was dealt (`cfr::hands`). Table runs with the dense layout, no pruning
    /// ([`Training::check`]). An iteration then costs much more and learns much more, so
    /// iterations of the two ways don't compare. Left out of the JSON when off, so specs and
    /// the files that record them are as before.
    #[serde(default, skip_serializing_if = "is_false")]
    pub every_hand: bool,
    /// With `every_hand`: update only this many of the hands in each traversal, drawn at
    /// random (`cfr::MccfrConfig::hands_per_deal`). All of them, and left out of the JSON,
    /// when `None`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub hands_per_deal: Option<u32>,
    /// With `every_hand`: the others' hands tremble. A checkpoint doesn't record it, so a run's
    /// `spec.json` and every line of its `log.jsonl` do, and a restart that says otherwise is
    /// refused. Left out of the JSON when `None`: then nothing trembles, as before.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tremble: Option<TrembleSettings>,
    /// With `every_hand`: some of the others are weak players. As with `tremble`, a run keeps them and its records name
    /// them. Left out of the JSON when `None`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub weak_seats: Option<WeakSeatsSettings>,
    /// Everybody trains for this instead of for chips ([`abstract_game::Goal`]): a model of players who want the wrong
    /// thing, never a strong file. Table runs only. Left out of the JSON when not set.
    #[serde(default, skip_serializing_if = "Option::is_none", with = "goal")]
    pub goal: Option<Goal>,
}

/// A goal in a spec: its strengths by name, those of 0 left out (`{"curious": 0.3, "bored": 0.2}`).
mod goal {
    use std::collections::BTreeMap;

    use abstract_game::Goal;
    use serde::de::Error;
    use serde::{Deserialize, Deserializer, Serialize, Serializer};

    pub fn serialize<S: Serializer>(goal: &Option<Goal>, to: S) -> Result<S::Ok, S::Error> {
        let named = goal.map(|g| Goal::NAMES.into_iter().zip(g.numbers()).filter(|x| x.1 != 0.0).collect::<BTreeMap<_, _>>());
        named.serialize(to)
    }

    pub fn deserialize<'de, D: Deserializer<'de>>(from: D) -> Result<Option<Goal>, D::Error> {
        let Some(named) = Option::<BTreeMap<String, f64>>::deserialize(from)? else { return Ok(None) };
        let mut x = [0.0; 8];
        for (name, strength) in named {
            let i = Goal::NAMES.iter().position(|n| *n == name);
            x[i.ok_or_else(|| D::Error::custom(format!("goal: {name:?} is none of {}", Goal::NAMES.join(", "))))?] = strength;
        }
        Ok(Some(Goal::of_numbers(x)))
    }
}

impl Default for Training {
    /// Four threads, integer regrets one unit a chip with Pluribus's floor (310 million
    /// chips, 3.1 million big blinds), no linear weighting, no pruning.
    fn default() -> Training {
        Training {
            seed: 1,
            threads: 4,
            compact_scale: Some(100.0),
            regret_floor: Some(-3.1e6),
            linear: None,
            pruning: None,
            dense: None,
            every_hand: false,
            hands_per_deal: None,
            goal: None,
            tremble: None,
            weak_seats: None,
        }
    }
}

impl Training {
    /// An error for settings no run may train with; `table`: a table run's.
    pub fn check(&self, table: bool) -> Result<(), String> {
        if let Some(d) = self.dense {
            d.check()?;
            if !table {
                return Err("the dense layout (`training.dense`) is for table runs only".into());
            }
        }
        if self.every_hand {
            if !table {
                return Err("`training.every_hand` is for table runs only".into());
            }
            if self.dense.is_none() {
                return Err(
                    "`training.every_hand` needs the dense layout: write `\"dense\": {}`".into(),
                );
            }
            if self.pruning.is_some() {
                return Err("`training.every_hand` trains without `pruning`".into());
            }
        }
        if let Some(hands) = self.hands_per_deal {
            if !self.every_hand {
                return Err("`training.hands_per_deal` needs `\"every_hand\": true`".into());
            }
            if hands == 0 {
                return Err("`training.hands_per_deal` is at least 1".into());
            }
        }
        if let Some(tremble) = self.tremble {
            if !self.every_hand {
                return Err("`training.tremble` needs `\"every_hand\": true`".into());
            }
            tremble.check()?;
        }
        if let Some(weak) = &self.weak_seats {
            if !self.every_hand || self.tremble.is_some() {
                return Err("`training.weak_seats` needs `\"every_hand\": true`, and nobody has tried it with `tremble`".into());
            }
            weak.check()?;
        }
        if let Some(goal) = &self.goal {
            if !table {
                return Err("`training.goal` is for table runs only".into());
            }
            goal.check()?;
            if goal.slip > 0.0 && !self.every_hand {
                return Err("`training.goal`'s `slip` needs `\"every_hand\": true`".into());
            }
            if self.tremble.is_some() || self.weak_seats.is_some() {
                return Err("nobody has tried `training.goal` with `tremble` or `weak_seats`".into());
            }
        }
        Ok(())
    }

    /// The settings of a best response to a file that was trained with these: the same regrets and
    /// floor, no weighting or pruning yet. A response deals its one seat one hand, whichever way
    /// the file was trained, so nothing of `every_hand` stays.
    pub fn of_a_response(&self, seed: u64, threads: usize) -> Training {
        Training {
            seed,
            threads,
            linear: None,
            pruning: None,
            every_hand: false,
            hands_per_deal: None,
            tremble: None,
            weak_seats: None,
            ..self.clone()
        }
    }

    /// The cfr crate's settings for this training.
    pub fn mccfr_config(&self) -> MccfrConfig {
        let sampling = if self.every_hand {
            Sampling::EveryHand
        } else {
            Sampling::External
        };
        let mut cfg = MccfrConfig::new(sampling, self.seed).threads(self.threads);
        if let Some(hands) = self.hands_per_deal {
            cfg = cfg.hands_per_deal(hands);
        }
        if let Some(scale) = self.compact_scale {
            cfg = cfg.compact(scale);
        }
        if let Some(floor) = self.regret_floor {
            cfg = cfg.regret_floor(floor);
        }
        if let Some([interval, until]) = self.linear {
            cfg = cfg.linear(interval, until);
        }
        if let Some(p) = self.pruning {
            cfg = cfg.pruning(p.warmup, p.threshold, p.probability);
            if p.importance_weighted {
                cfg = cfg.importance_weighted();
            }
        }
        cfg
    }
}

/// One blueprint: the game and its training.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Spec {
    /// Each player's stack in big blinds, before the blinds. Blinds are 50 and 100 chips.
    pub stack_bb: u32,
    /// A name from [`MENU_NAMES`].
    pub menu: String,
    /// The directory of bucket tables (`flop.abs`, `turn.abs`, `river.abs`).
    pub abstraction: PathBuf,
    pub training: Training,
    /// Each player's ante in chips, posted before the blinds (Phase 10). Left out of the
    /// JSON when 0, so specs and files without antes read and write as before.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub ante: u32,
    /// The house's rake (Phase 10; `{"percent": 5.0, "cap_bb": 3.0, "no_flop_no_drop":
    /// true}` is K1). Left out of the JSON when there is none.
    #[serde(default, skip_serializing_if = "is_no_rake")]
    pub rake: format::Rake,
}

/// The rake of a spec in chips, at blinds of 50 and 100.
pub fn rake_chips(rake: &format::Rake) -> Result<nlhe::Rake, String> {
    rake.at(BIG_BLIND).map_err(|e| format!("rake: {e}"))
}

impl Spec {
    /// The abstract game's settings, or an error naming the unknown menu or a bad rake.
    pub fn game_config(&self) -> Result<GameConfig, String> {
        let menus = menu(&self.menu).ok_or_else(|| {
            format!(
                "unknown menu {:?}: one of {}",
                self.menu,
                MENU_NAMES.join(", ")
            )
        })?;
        Ok(GameConfig::new(self.stack_bb, menus)
            .with_ante(self.ante)
            .with_rake(rake_chips(&self.rake)?))
    }

    /// Reads a spec from JSON text.
    pub fn from_json(text: &str) -> Result<Spec, String> {
        serde_json::from_str(text).map_err(|e| e.to_string())
    }

    pub fn to_json(&self) -> String {
        serde_json::to_string_pretty(self).expect("a spec is always valid JSON")
    }
}

/// A blueprint for a table of 2 to 6 players (Phase 8): the seats, the stack, a table menu,
/// the bucket tables and the training. A type of its own, so that the heads-up [`Spec`], and
/// every file and crate that holds one, stays as it was. Its JSON is a heads-up spec's with
/// `players` added:
///
/// ```json
/// {"players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": "/root/abstraction/k200",
///  "training": {"seed": 1, "threads": 64, "compact_scale": 100.0, ...}}
/// ```
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct TableSpec {
    /// Seats, 2 to 6, the button seat 0. Every stack is the same.
    pub players: usize,
    /// Each player's stack in big blinds, before the blinds. Blinds are 50 and 100 chips.
    pub stack_bb: u32,
    /// A table menu ([`TABLE_MENU_NAMES`]) or a heads-up one ([`MENU_NAMES`]) used at every
    /// pot size ([`table_menus`]).
    pub menu: String,
    /// The directory of bucket tables (`flop.abs`, `turn.abs`, `river.abs`).
    pub abstraction: PathBuf,
    pub training: Training,
    /// Every seat's ante in chips, posted before the blinds (Phase 10). Left out of the JSON
    /// when 0.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub ante: u32,
    /// The house's rake (Phase 10), left out of the JSON when there is none.
    #[serde(default, skip_serializing_if = "is_no_rake")]
    pub rake: format::Rake,
    /// Who may limp before the flop, in place of the menu's own rule (ROADMAP 4.1 item 1:
    /// limps in the tree, off by default). Left out of the JSON when not set, so every spec
    /// and file written before reads and writes the same and plays the menu's rule.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub limp: Option<LimpRule>,
    /// Shared postflop storage (design B's E4a, [`abstract_game::share`]): `"spr13"`,
    /// `"spr6"` or `"bands:H1+H2+..."`. Left out of the JSON when not set, so every spec and
    /// file written before reads and writes the same and trains the unshared game.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub share: Option<ShareRule>,
}

/// How a table spec shares postflop decision points ([`abstract_game::ShareSpec`]):
/// `"spr13"` (the design's 13 stack-to-pot bands), `"spr6"` (6 bands) or
/// `"bands:H1+H2+..."` (band edges in half pot units, strictly increasing).
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(try_from = "String", into = "String")]
pub enum ShareRule {
    Spr13,
    Spr6,
    Bands(Vec<u32>),
}

impl ShareRule {
    pub fn parse(text: &str) -> Result<ShareRule, String> {
        let unknown = || {
            format!(
                "unknown share rule {text:?}: spr13, spr6 or bands:H1+H2+... (edges in half \
                 pot units, strictly increasing)"
            )
        };
        let rule = match text {
            "spr13" => ShareRule::Spr13,
            "spr6" => ShareRule::Spr6,
            _ => {
                let rest = text.strip_prefix("bands:").ok_or_else(unknown)?;
                let halves = rest
                    .split('+')
                    .map(|h| h.parse::<u32>().map_err(|_| unknown()))
                    .collect::<Result<Vec<u32>, String>>()?;
                ShareRule::Bands(halves)
            }
        };
        rule.spec().validate().map_err(|e| e.to_string())?;
        Ok(rule)
    }

    /// The rule for `spec`'s bands: `spr13` or `spr6` when they are those.
    pub fn of(spec: &ShareSpec) -> ShareRule {
        if spec.band_halves == ShareSpec::SPR13_HALVES {
            ShareRule::Spr13
        } else if spec.band_halves == ShareSpec::SPR6_HALVES {
            ShareRule::Spr6
        } else {
            ShareRule::Bands(spec.band_halves.clone())
        }
    }

    /// The bands.
    pub fn spec(&self) -> ShareSpec {
        match self {
            ShareRule::Spr13 => ShareSpec::spr13(),
            ShareRule::Spr6 => ShareSpec::spr6(),
            ShareRule::Bands(halves) => ShareSpec {
                band_halves: halves.clone(),
            },
        }
    }
}

impl std::fmt::Display for ShareRule {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            ShareRule::Spr13 => write!(f, "spr13"),
            ShareRule::Spr6 => write!(f, "spr6"),
            ShareRule::Bands(halves) => {
                let h: Vec<String> = halves.iter().map(|h| h.to_string()).collect();
                write!(f, "bands:{}", h.join("+"))
            }
        }
    }
}

impl From<ShareRule> for String {
    fn from(rule: ShareRule) -> String {
        rule.to_string()
    }
}

impl TryFrom<String> for ShareRule {
    type Error = String;
    fn try_from(text: String) -> Result<ShareRule, String> {
        ShareRule::parse(&text)
    }
}

/// Who may limp (call the big blind before anyone has raised) in a table game:
/// `abstract_game::Limp` as a spec writes it (`"nobody"`, `"small_blind"`, `"everyone"`, and
/// the restricted prototypes `"first_in"` and `"limited:SEATS:MOST"`, below).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(try_from = "String", into = "String")]
pub enum LimpRule {
    Nobody,
    SmallBlind,
    Everyone,
    /// [`Limp::Limited`]: the seats (a bit per seat, button 0) that may limp, and how many
    /// limpers a hand may have. A prototype (`docs/research/runs/phase8b/s1a/LIMP_ALTERNATIVES.md`).
    Limited {
        seats: u8,
        most: u8,
    },
    /// [`Limp::Merged`]: anyone may limp, and limp lines share one postflop tree per flop
    /// start. A prototype, as `Limited`.
    Merged,
}

/// Seat names of a six-seat table, button first, as `limited:` rules write them.
const SEAT_NAMES: [&str; 6] = ["btn", "sb", "bb", "utg", "hj", "co"];
/// Every seat of a six-seat table.
const ALL_SEATS: u8 = 0b11_1111;

impl From<LimpRule> for Limp {
    fn from(rule: LimpRule) -> Limp {
        match rule {
            LimpRule::Nobody => Limp::Nobody,
            LimpRule::SmallBlind => Limp::SmallBlind,
            LimpRule::Everyone => Limp::Everyone,
            LimpRule::Limited { seats, most } => Limp::Limited { seats, most },
            LimpRule::Merged => Limp::Merged,
        }
    }
}

impl From<Limp> for LimpRule {
    fn from(limp: Limp) -> LimpRule {
        match limp {
            Limp::Nobody => LimpRule::Nobody,
            Limp::SmallBlind => LimpRule::SmallBlind,
            Limp::Everyone => LimpRule::Everyone,
            Limp::Limited { seats, most } => LimpRule::Limited { seats, most },
            Limp::Merged => LimpRule::Merged,
        }
    }
}

impl LimpRule {
    /// A rule by its spec name, or the command line's (`small-blind` too). `first_in` lets
    /// any seat limp but only the first player in (nobody limps behind a limper);
    /// `limited:SEATS:MOST` lets the seats named (`btn`, `sb`, `bb`, `utg`, `hj`, `co`
    /// joined by `+`, or `all`) limp while fewer than MOST players have limped.
    pub fn parse(text: &str) -> Result<LimpRule, String> {
        let unknown = || {
            format!(
                "unknown limp rule {text:?}: nobody, small_blind, everyone, merged, first_in \
                 or limited:SEATS:MOST (SEATS btn, sb, bb, utg, hj, co joined by + or all)"
            )
        };
        match text {
            "nobody" => Ok(LimpRule::Nobody),
            "small_blind" | "small-blind" => Ok(LimpRule::SmallBlind),
            "everyone" => Ok(LimpRule::Everyone),
            "merged" => Ok(LimpRule::Merged),
            "first_in" | "first-in" => Ok(LimpRule::Limited {
                seats: ALL_SEATS,
                most: 1,
            }),
            _ => {
                let rest = text.strip_prefix("limited:").ok_or_else(unknown)?;
                let (names, most) = rest.split_once(':').ok_or_else(unknown)?;
                let most: u8 = most.parse().map_err(|_| unknown())?;
                let mut seats = 0u8;
                for name in names.split('+') {
                    seats |= match name {
                        "all" => ALL_SEATS,
                        _ => {
                            1 << SEAT_NAMES
                                .iter()
                                .position(|&n| n == name)
                                .ok_or_else(unknown)?
                        }
                    };
                }
                if seats == 0 || most == 0 {
                    return Err(unknown());
                }
                Ok(LimpRule::Limited { seats, most })
            }
        }
    }
}

impl std::fmt::Display for LimpRule {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match *self {
            LimpRule::Nobody => write!(f, "nobody"),
            LimpRule::SmallBlind => write!(f, "small_blind"),
            LimpRule::Everyone => write!(f, "everyone"),
            LimpRule::Merged => write!(f, "merged"),
            LimpRule::Limited {
                seats: ALL_SEATS,
                most: 1,
            } => write!(f, "first_in"),
            LimpRule::Limited { seats, most } => {
                let names: Vec<&str> = (0..6)
                    .filter(|&i| seats >> i & 1 == 1)
                    .map(|i| SEAT_NAMES[i])
                    .collect();
                let names = if seats == ALL_SEATS {
                    "all".to_string()
                } else {
                    names.join("+")
                };
                write!(f, "limited:{names}:{most}")
            }
        }
    }
}

impl From<LimpRule> for String {
    fn from(rule: LimpRule) -> String {
        rule.to_string()
    }
}

impl TryFrom<String> for LimpRule {
    type Error = String;
    fn try_from(text: String) -> Result<LimpRule, String> {
        LimpRule::parse(&text)
    }
}

/// `menus` with who may limp set by `limp` when given; the menu's own rule otherwise.
pub fn with_limp(mut menus: TableMenus, limp: Option<LimpRule>) -> TableMenus {
    if let Some(rule) = limp {
        menus.limp = rule.into();
    }
    menus
}

impl TableSpec {
    /// The antes and the rake in chips, or an error for a bad rake.
    pub fn rules(&self) -> Result<TableRules, String> {
        Ok(TableRules {
            ante: self.ante,
            rake: rake_chips(&self.rake)?,
        })
    }

    /// The table menu, or an error naming the unknown one.
    pub fn menus(&self) -> Result<TableMenus, String> {
        if !(2..=6).contains(&self.players) {
            return Err(format!("{} players: a table has 2 to 6", self.players));
        }
        Ok(with_limp(table_menus(&self.menu)?, self.limp))
    }

    /// The shared storage's bands, `None` for the unshared game.
    pub fn share_spec(&self) -> Option<ShareSpec> {
        self.share.as_ref().map(ShareRule::spec)
    }

    /// Reads a table spec from JSON text.
    pub fn from_json(text: &str) -> Result<TableSpec, String> {
        serde_json::from_str(text).map_err(|e| e.to_string())
    }

    pub fn to_json(&self) -> String {
        serde_json::to_string_pretty(self).expect("a spec is always valid JSON")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_named_menu_is_valid() {
        for name in MENU_NAMES {
            let m = menu(name).unwrap();
            m.validate().unwrap();
            assert!(!describe_menu(&m).is_empty());
        }
        assert!(menu("huge").is_none());
        let rich = menu("rich").unwrap();
        assert_eq!(rich.streets[0], Menus::wide().streets[0]);
        assert_eq!(rich.streets[1..], Menus::standard().streets[1..]);
    }

    #[test]
    fn a_spec_survives_json() {
        let spec = Spec {
            stack_bb: 20,
            menu: "small".into(),
            abstraction: "/tmp/k50".into(),
            training: Training {
                linear: Some([1000, 100_000]),
                pruning: Some(PruneSettings {
                    warmup: 10,
                    threshold: -1e4,
                    probability: 0.95,
                    importance_weighted: false,
                }),
                ..Training::default()
            },
            ante: 0,
            rake: format::Rake::NONE,
        };
        assert_eq!(Spec::from_json(&spec.to_json()).unwrap(), spec);
        assert!(spec.game_config().is_ok());
        let bad = Spec {
            menu: "huge".into(),
            ..spec
        };
        assert!(bad.game_config().unwrap_err().contains("unknown menu"));
        let cfg = Training::default().mccfr_config();
        assert_eq!(cfg.threads, 4);
        assert_eq!(cfg.regret_floor, Some(-3.1e6));
    }

    #[test]
    fn importance_weighting_is_written_only_when_asked_for() {
        let text = r#"{"warmup": 10, "threshold": -10000.0, "probability": 0.95}"#;
        let plain: PruneSettings = serde_json::from_str(text).unwrap();
        assert!(!plain.importance_weighted);
        assert!(!serde_json::to_string(&plain)
            .unwrap()
            .contains("importance"));
        let training = Training {
            pruning: Some(plain),
            ..Training::default()
        };
        assert!(!training.mccfr_config().pruning.unwrap().importance_weighted);
        let weighted = PruneSettings {
            importance_weighted: true,
            ..plain
        };
        let text = serde_json::to_string(&weighted).unwrap();
        assert!(text.contains(r#""importance_weighted":true"#), "{text}");
        assert_eq!(
            serde_json::from_str::<PruneSettings>(&text).unwrap(),
            weighted
        );
        let training = Training {
            pruning: Some(weighted),
            ..Training::default()
        };
        assert!(training.mccfr_config().pruning.unwrap().importance_weighted);
    }

    #[test]
    fn a_table_spec_survives_json_and_names_its_menu() {
        let spec = TableSpec {
            players: 6,
            stack_bb: 100,
            menu: "six-lean".into(),
            abstraction: "/tmp/k200".into(),
            training: Training::default(),
            ante: 0,
            rake: format::Rake::NONE,
            limp: None,
            share: None,
        };
        let text = spec.to_json();
        assert_eq!(TableSpec::from_json(&text).unwrap(), spec);
        // A heads-up spec is not a table spec, and a table spec names its seats.
        assert!(TableSpec::from_json(
            &Spec {
                stack_bb: 100,
                menu: "small".into(),
                abstraction: "/tmp/k200".into(),
                training: Training::default(),
                ante: 0,
                rake: format::Rake::NONE,
            }
            .to_json()
        )
        .is_err());
        assert_eq!(
            spec.menus().unwrap(),
            TableMenus::by_name("six-lean").unwrap()
        );
        let words = describe_table_menus(&spec.menus().unwrap());
        assert!(words.contains("two players: preflop: 2.5x"), "{words}");
        assert!(words.contains("seat 1: 3x"), "{words}");
        assert!(words.ends_with("limp: small blind"), "{words}");
        // A heads-up menu at every pot size, and the errors.
        let small = TableSpec {
            menu: "small".into(),
            ..spec.clone()
        };
        assert_eq!(
            small.menus().unwrap(),
            TableMenus::from_menus(&Menus::small())
        );
        let unknown = TableSpec {
            menu: "huge".into(),
            ..spec.clone()
        };
        assert!(unknown.menus().unwrap_err().contains("six-lean"));
        let seven = TableSpec { players: 7, ..spec };
        assert!(seven.menus().is_err());
    }

    #[test]
    fn hands_a_deal_are_in_the_json_and_the_run_only_when_asked_for() {
        let dense = r#"{"seed": 1, "threads": 4, "compact_scale": 100.0, "regret_floor": -3.1e6,
            "linear": null, "pruning": null, "dense": {}, "every_hand": true"#;
        let read = |rest: &str| serde_json::from_str::<Training>(&format!("{dense}{rest}}}"));
        let all = read("").unwrap();
        assert_eq!(all.hands_per_deal, None);
        assert!(!serde_json::to_string(&all)
            .unwrap()
            .contains("hands_per_deal"));
        assert_eq!(all.mccfr_config().hands_per_deal, None);
        let some = read(r#", "hands_per_deal": 32"#).unwrap();
        some.check(true).unwrap();
        assert_eq!(some.mccfr_config().hands_per_deal, Some(32));
        let text = serde_json::to_string(&some).unwrap();
        assert_eq!(serde_json::from_str::<Training>(&text).unwrap(), some);
        let none = read(r#", "hands_per_deal": 0"#).unwrap();
        assert!(none.check(true).unwrap_err().contains("at least 1"));
        let response = some.of_a_response(7, 2);
        response.check(true).unwrap();
        assert_eq!((response.seed, response.threads), (7, 2));
        assert_eq!(response.mccfr_config().hands_per_deal, None);
        let today = Training {
            every_hand: false,
            ..some
        };
        assert!(today.check(true).unwrap_err().contains("every_hand"));
    }

    #[test]
    fn a_trembling_hand_is_in_the_json_only_when_asked_for_and_checked() {
        let dense = r#"{"seed": 1, "threads": 4, "compact_scale": 100.0, "regret_floor": -3.1e6,
            "linear": null, "pruning": null, "dense": {}, "every_hand": true"#;
        let read = |rest: &str| serde_json::from_str::<Training>(&format!("{dense}{rest}}}"));
        let without = read("").unwrap();
        assert_eq!(without.tremble, None);
        assert!(!serde_json::to_string(&without).unwrap().contains("tremble"));
        for (text, corrected) in [
            (r#", "tremble": {"chance": 0.02}"#, None),
            (r#", "tremble": {"chance": 0.02, "corrected": 0.1}"#, Some(0.1)),
        ] {
            let with = read(text).unwrap();
            with.check(true).unwrap();
            let tremble = TrembleSettings { chance: 0.02, corrected };
            assert_eq!(with.tremble, Some(tremble));
            assert_eq!(cfr::Tremble::from(tremble), cfr::Tremble { chance: 0.02, corrected });
            let back = serde_json::to_string(&with).unwrap();
            assert_eq!(serde_json::from_str::<Training>(&back).unwrap(), with);
            assert_eq!(back.contains("corrected"), corrected.is_some());
            // The cfr crate's settings, which a checkpoint holds, don't know of it.
            assert_eq!(with.mccfr_config(), without.mccfr_config());
            // A best response to the file doesn't tremble.
            assert_eq!(with.of_a_response(7, 2), without.of_a_response(7, 2));
            let today = Training { every_hand: false, hands_per_deal: None, ..with };
            assert!(today.check(true).unwrap_err().contains("every_hand"));
        }
        for bad in ["0.0", "0.51", "-0.1"] {
            let t = read(&format!(r#", "tremble": {{"chance": {bad}}}"#)).unwrap();
            assert!(t.check(true).unwrap_err().contains("above 0"), "{bad}");
        }
        let t = read(r#", "tremble": {"chance": 0.1, "corrected": 1.5}"#).unwrap();
        assert!(t.check(true).unwrap_err().contains("from 0 to 1"));
        // Words it doesn't know are refused: they would train another file than the one asked for.
        assert!(read(r#", "tremble": {"chance": 0.1, "least": 0.1}"#).is_err());
        assert!(read(r#", "tremble": 0.1"#).is_err());

        // Weak seats, in the same way.
        let weak = WeakSeatsSettings { chance: 0.1, kinds: "GTDR".into(), people: 7 };
        let with = read(r#", "weak_seats": {"chance": 0.1, "kinds": "GTDR", "people": 7}"#).unwrap();
        assert_eq!((&with.weak_seats, with.check(true)), (&Some(weak), Ok(())));
        assert_eq!(with.of_a_response(1, 1).weak_seats, None);
        assert!(!serde_json::to_string(&without).unwrap().contains("weak"));
        let both = Training { tremble: Some(TrembleSettings { chance: 0.02, corrected: None }), ..with.clone() };
        assert!(both.check(true).unwrap_err().contains("weak_seats"));
        let bad = read(r#", "weak_seats": {"chance": 0, "kinds": "G", "people": 7}"#).unwrap();
        assert!(bad.check(true).unwrap_err().contains("nobody is weak"));
        assert!(read(r#", "weak_seats": {"chance": 0.1}"#).is_err());
    }

    /// Phase 10: antes and the rake. Without them a spec's JSON has neither field, so every
    /// spec and file written before reads and writes the same; with them the game has them.
    #[test]
    fn antes_and_the_rake_are_in_the_game_and_only_then_in_the_json() {
        let plain = Spec {
            stack_bb: 100,
            menu: "small".into(),
            abstraction: "/tmp/k200".into(),
            training: Training::default(),
            ante: 0,
            rake: format::Rake::NONE,
        };
        let text = plain.to_json();
        assert!(!text.contains("ante") && !text.contains("rake"), "{text}");
        let old = r#"{"stack_bb": 100, "menu": "small", "abstraction": "/tmp/k200",
            "training": {"seed": 1, "threads": 4, "compact_scale": 100.0,
            "regret_floor": -3100000.0, "linear": null, "pruning": null}}"#;
        assert_eq!(Spec::from_json(old).unwrap(), plain);
        let config = plain.game_config().unwrap();
        assert_eq!((config.ante, config.rake), (0, nlhe::Rake::NONE));

        let raked = Spec {
            ante: 12,
            rake: format::Rake::K1,
            ..plain.clone()
        };
        let text = raked.to_json();
        assert!(text.contains("\"ante\": 12"), "{text}");
        assert!(text.contains("\"cap_bb\": 3.0"), "{text}");
        assert_eq!(Spec::from_json(&text).unwrap(), raked);
        let config = raked.game_config().unwrap();
        assert_eq!(config.ante, 12);
        assert_eq!(config.rake, nlhe::Rake::new(500, Some(300), true));
        let bad = Spec {
            rake: format::Rake {
                percent: 120.0,
                ..format::Rake::K1
            },
            ..plain.clone()
        };
        assert!(bad.game_config().unwrap_err().contains("rake"));

        let table = TableSpec {
            players: 6,
            stack_bb: 100,
            menu: "six-lean".into(),
            abstraction: "/tmp/k200".into(),
            training: Training::default(),
            ante: 0,
            rake: format::Rake::NONE,
            limp: None,
            share: None,
        };
        assert_eq!(table.rules().unwrap(), TableRules::default());
        let text = table.to_json();
        assert!(!text.contains("ante") && !text.contains("rake"), "{text}");
        let raked = TableSpec {
            ante: 13,
            rake: format::Rake::K1,
            ..table
        };
        assert_eq!(TableSpec::from_json(&raked.to_json()).unwrap(), raked);
        assert_eq!(
            raked.rules().unwrap(),
            TableRules {
                ante: 13,
                rake: nlhe::Rake::new(500, Some(300), true)
            }
        );
    }

    /// ROADMAP 4.1 item 1: who may limp is a setting, off by default. Without it a spec's JSON
    /// has no `limp`, so every spec and file written before reads and writes the same and
    /// builds the menu's own game; naming the menu's own rule builds that same game; `everyone`
    /// lets every seat limp.
    #[test]
    fn the_limp_rule_is_off_by_default_and_only_then_out_of_the_json() {
        let plain = TableSpec {
            players: 6,
            stack_bb: 100,
            menu: "six-lean".into(),
            abstraction: "/tmp/k200".into(),
            training: Training::default(),
            ante: 0,
            rake: format::Rake::NONE,
            limp: None,
            share: None,
        };
        let text = plain.to_json();
        assert!(!text.contains("limp"), "{text}");
        let old = r#"{"players": 6, "stack_bb": 100, "menu": "six-lean",
            "abstraction": "/tmp/k200", "training": {"seed": 1, "threads": 4,
            "compact_scale": 100.0, "regret_floor": -3100000.0, "linear": null,
            "pruning": null}}"#;
        assert_eq!(TableSpec::from_json(old).unwrap(), plain);
        let own = TableMenus::by_name("six-lean").unwrap();
        assert_eq!(own.limp, Limp::SmallBlind);
        assert_eq!(plain.menus().unwrap(), own);
        // The menu's own rule, named: the same menus, so the same game.
        let named = TableSpec {
            limp: Some(LimpRule::SmallBlind),
            ..plain.clone()
        };
        assert_eq!(named.menus().unwrap(), own);
        // Everyone: in the JSON, the game and the header's words; nothing else changes.
        let limps = TableSpec {
            limp: Some(LimpRule::Everyone),
            ..plain.clone()
        };
        let text = limps.to_json();
        assert!(text.contains("\"limp\": \"everyone\""), "{text}");
        assert_eq!(TableSpec::from_json(&text).unwrap(), limps);
        let menus = limps.menus().unwrap();
        assert_eq!(menus.limp, Limp::Everyone);
        assert_eq!(
            TableMenus {
                limp: Limp::SmallBlind,
                ..menus.clone()
            },
            own
        );
        assert!(describe_table_menus(&menus).ends_with("limp: everyone"));
        let nobody = TableSpec {
            limp: Some(LimpRule::Nobody),
            ..plain.clone()
        };
        assert_eq!(nobody.menus().unwrap().limp, Limp::Nobody);
        assert!(nobody.to_json().contains("\"limp\": \"nobody\""));
        // A heads-up menu at a table takes the rule too.
        let small = TableSpec {
            menu: "small".into(),
            limp: Some(LimpRule::Everyone),
            ..plain.clone()
        };
        assert_eq!(small.menus().unwrap().limp, Limp::Everyone);
        // Names: the spec's, the command line's, and the errors.
        for (text, rule) in [
            ("nobody", LimpRule::Nobody),
            ("small_blind", LimpRule::SmallBlind),
            ("small-blind", LimpRule::SmallBlind),
            ("everyone", LimpRule::Everyone),
        ] {
            assert_eq!(LimpRule::parse(text).unwrap(), rule);
        }
        assert!(LimpRule::parse("all").unwrap_err().contains("everyone"));
        let bad = text.replace("\"everyone\"", "\"all\"");
        assert!(TableSpec::from_json(&bad).is_err());
        assert_eq!(with_limp(own.clone(), None), own);
    }

    /// The restricted limp trees (a prototype, LIMP_ALTERNATIVES.md): named, written and read
    /// back, and the three older rules written as before.
    #[test]
    fn restricted_limp_rules_are_named_and_read_back() {
        let first_in = LimpRule::Limited {
            seats: 0b11_1111,
            most: 1,
        };
        let late = LimpRule::Limited {
            seats: 0b10_0011,
            most: 1,
        };
        let two = LimpRule::Limited {
            seats: 0b11_1111,
            most: 2,
        };
        for (text, rule, written) in [
            ("first_in", first_in, "first_in"),
            ("first-in", first_in, "first_in"),
            ("limited:all:1", first_in, "first_in"),
            ("limited:co+btn+sb:1", late, "limited:btn+sb+co:1"),
            ("limited:all:2", two, "limited:all:2"),
            ("nobody", LimpRule::Nobody, "nobody"),
            ("small_blind", LimpRule::SmallBlind, "small_blind"),
            ("everyone", LimpRule::Everyone, "everyone"),
            ("merged", LimpRule::Merged, "merged"),
        ] {
            assert_eq!(LimpRule::parse(text).unwrap(), rule, "{text}");
            assert_eq!(rule.to_string(), written);
            let spec = TableSpec {
                players: 6,
                stack_bb: 100,
                menu: "six-lean".into(),
                abstraction: "/tmp/k10".into(),
                training: Training::default(),
                ante: 0,
                rake: format::Rake::NONE,
                limp: Some(rule),
                share: None,
            };
            let json = spec.to_json();
            assert!(json.contains(&format!("\"limp\": \"{written}\"")), "{json}");
            assert_eq!(TableSpec::from_json(&json).unwrap(), spec);
            assert_eq!(spec.menus().unwrap().limp, Limp::from(rule));
        }
        for bad in [
            "limited:all",
            "limited:btn:0",
            "limited:dealer:1",
            "limited::1",
            "first",
        ] {
            assert!(LimpRule::parse(bad).is_err(), "{bad}");
        }
        let menus = TableSpec {
            players: 6,
            stack_bb: 100,
            menu: "six-lean".into(),
            abstraction: "/tmp/k10".into(),
            training: Training::default(),
            ante: 0,
            rake: format::Rake::NONE,
            limp: Some(late),
            share: None,
        }
        .menus()
        .unwrap();
        assert!(describe_table_menus(&menus).ends_with("limp: limited:btn+sb+co:1"));
    }
}

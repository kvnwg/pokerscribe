//! Table menus written as text, and design B's named menus (E1,
//! `docs/research/runs/s1b/blueprint2/DESIGN.md` 4; the contract is
//! `docs/research/runs/s1b/blueprint2/INTERFACES.md`, part 1).
//!
//! The text is the design counter's arguments (`examples/bp2_sizes.rs` on PR #241), `KEY=VALUE`
//! separated by spaces, in any order:
//!
//! - `pre_hu`, `pre_mw`, `flop_hu`, `flop_mw`, `turn_hu`, `turn_mw`, `river_hu`, `river_mw`: a
//!   street's lists ([`TableMenus::heads_up`] for `_hu`, [`TableMenus::multiway`] for `_mw`),
//!   levels split by `/`, sizes by `,`: `2.5x` times the bet faced ([`Size::Times`]),
//!   `2.5x+1.5l` that plus 1.5 times it a limper before the flop ([`Size::Iso`]), `0.75` a
//!   share of the pot ([`Size::Pot`]), `a` all in, `m` the minimum raise, `-` an empty level (no
//!   raise); `~` alone is an empty list of levels (nobody may bet on that street).
//! - `open_N` for seat N's opens ([`TableMenus::opens`], button 0, N below 6; `open_sb` is
//!   `open_1`): one list of sizes as above (`-` none), or `~` for none of the seat's own
//!   (`None`: it opens with the first level of `pre_hu` or `pre_mw`).
//! - `limp`: `none`, `sb`, `all`, `merged`, or `limited:SEATS:MOST` as `blueprint::LimpRule`
//!   writes it (SEATS `btn`, `sb`, `bb`, `utg`, `hj`, `co` joined by `+`, or `all`; MOST at
//!   least 1).
//!
//! Keys not given are `six-lean`'s. A key given twice (`open_sb` and `open_1` are one key), an
//! unknown key, an empty value, an empty level or size, a number written otherwise than as
//! digits with an optional decimal point, or a size [`TableMenus::validate`] refuses is an
//! error. Numbers are written in Rust's shortest round-trip form, so
//! `parse_table_menus(&write_table_menus(m)) == Ok(m)` exactly for every menu that has a text
//! (every valid menu whose limp rule a spec can name).
//!
//! A table spec names such a menu as `"menu": "spec:KEY=VALUE ..."` (`blueprint::table_menus`).

use nlhe::MAX_PLAYERS;

use crate::menu::Size;
use crate::table::{Limp, TableMenus};

/// The design's named menus, the last three of [`crate::TABLE_MENU_NAMES`].
/// `six-bp2-c` is for counting only: its full tree (1.17 billion decision points) is over
/// the trainer's 2^30 and needs E4b, which is not in this build.
pub const BP2_MENU_NAMES: [&str; 3] = ["six-bp2-a", "six-bp2-b", "six-bp2-c"];

/// Design A (DESIGN.md 4.1): `six-lean-reraises` in pots of two and of three or more, and a
/// multiway flop raise.
pub const BP2_A: &str =
    "pre_hu=2.5x,a/m,3x,1.1,2,a/2.25x,a/a pre_mw=2.5x,a/m,3x,1.1,2,a/2.25x,a/a flop_mw=0.5,a/1,a/-";

/// Design B (DESIGN.md 4.2): opens 2x, 2.5x, 5x or all in (the small blind 2x, 3x, 5x or all
/// in); 3-bets of the min, 3x, 1.1 and 2 pots or all in; 4-bets of the min, 2.25x, 1.1 pots
/// or all in; then all in. After the flop `six-lean`'s menus.
pub const BP2_B: &str = "pre_hu=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a \
     pre_mw=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a open_sb=2x,3x,5x,a";

/// Design C (DESIGN.md 4.3): B with limps for everyone and the multiway flop raise.
pub const BP2_C: &str = "pre_hu=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a \
     pre_mw=2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a open_sb=2x,3x,5x,a \
     flop_mw=0.5,a/1,a/- limp=all";

/// The street keys, heads-up then multiway, in the order [`write_table_menus`] writes them.
const STREET_KEYS: [[&str; 2]; 4] = [
    ["pre_hu", "pre_mw"],
    ["flop_hu", "flop_mw"],
    ["turn_hu", "turn_mw"],
    ["river_hu", "river_mw"],
];

/// Seat names of a six-seat table, button first, as `limited:` rules write them
/// (`blueprint::LimpRule`'s).
const SEAT_NAMES: [&str; MAX_PLAYERS] = ["btn", "sb", "bb", "utg", "hj", "co"];

/// Every seat of a six-seat table.
const ALL_SEATS: u8 = (1 << MAX_PLAYERS) - 1;

/// A key of the text.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Key {
    /// A street (0 preflop to 3 river), heads-up (`false`) or multiway (`true`).
    Street(usize, bool),
    /// A seat's opens.
    Open(usize),
    Limp,
}

impl Key {
    fn of(name: &str) -> Option<Key> {
        for (street, keys) in STREET_KEYS.iter().enumerate() {
            for (multiway, key) in keys.iter().enumerate() {
                if name == *key {
                    return Some(Key::Street(street, multiway == 1));
                }
            }
        }
        if name == "limp" {
            return Some(Key::Limp);
        }
        let seat = name.strip_prefix("open_")?;
        if seat == "sb" {
            return Some(Key::Open(1));
        }
        // Digits only, written as `usize` writes them (no sign, no leading zero), so that one
        // seat has one key besides `open_sb`.
        let n: usize = seat.parse().ok()?;
        (n.to_string() == seat && n < MAX_PLAYERS).then_some(Key::Open(n))
    }
}

/// A table menu from its text (see the module documentation).
pub fn parse_table_menus(text: &str) -> Result<TableMenus, String> {
    let mut menus = TableMenus::by_name("six-lean").expect("six-lean is a named menu");
    let mut given: Vec<Key> = Vec::new();
    for item in text.split_ascii_whitespace() {
        let (name, value) = item
            .split_once('=')
            .ok_or_else(|| format!("{item:?} is not KEY=VALUE"))?;
        let key = Key::of(name).ok_or_else(|| {
            format!(
                "unknown key {name:?}: one of {}, open_N (N from 0 to {}, or open_sb) or limp",
                STREET_KEYS.concat().join(", "),
                MAX_PLAYERS - 1
            )
        })?;
        if given.contains(&key) {
            return Err(format!("{name}: the key is given twice"));
        }
        given.push(key);
        if value.is_empty() {
            return Err(format!("{name}: an empty value"));
        }
        let in_key = |e: String| format!("{name}={value}: {e}");
        match key {
            Key::Street(street, false) => menus.heads_up[street] = levels(value).map_err(in_key)?,
            Key::Street(street, true) => menus.multiway[street] = levels(value).map_err(in_key)?,
            Key::Open(seat) => menus.opens[seat] = open(value).map_err(in_key)?,
            Key::Limp => menus.limp = limp(value).map_err(in_key)?,
        }
    }
    menus.validate().map_err(|e| e.to_string())?;
    Ok(menus)
}

/// `menus` as text with every key, in the order of the module documentation, so that
/// `parse_table_menus(&write_table_menus(m)) == Ok(m)`.
///
/// A menu with no text gives text that [`parse_table_menus`] refuses, never another menu's:
/// a size [`TableMenus::validate`] refuses (written as Rust writes the number, `-1`, `NaN`,
/// `0.5x`), or a [`Limp::Limited`] rule with no seat, a seat past the sixth (written
/// `seat6`, `seat7`) or `most` 0.
pub fn write_table_menus(menus: &TableMenus) -> String {
    let mut keys: Vec<String> = Vec::new();
    for (street, [heads_up, multiway]) in STREET_KEYS.iter().enumerate() {
        keys.push(format!(
            "{heads_up}={}",
            write_levels(&menus.heads_up[street])
        ));
        keys.push(format!(
            "{multiway}={}",
            write_levels(&menus.multiway[street])
        ));
    }
    for (seat, opens) in menus.opens.iter().enumerate() {
        let value = match opens {
            Some(sizes) => write_level(sizes),
            None => "~".to_string(),
        };
        keys.push(format!("open_{seat}={value}"));
    }
    keys.push(format!("limp={}", write_limp(menus.limp)));
    keys.join(" ")
}

/// A street's list of levels: `~` for none, otherwise levels split by `/`.
fn levels(value: &str) -> Result<Vec<Vec<Size>>, String> {
    if value == "~" {
        return Ok(Vec::new());
    }
    value.split('/').map(level).collect()
}

/// One level: `-` for an empty one, otherwise sizes split by `,`.
fn level(text: &str) -> Result<Vec<Size>, String> {
    match text {
        "" => Err("an empty level (`-` is a level with no raise)".to_string()),
        "-" => Ok(Vec::new()),
        _ => text.split(',').map(size).collect(),
    }
}

/// A seat's opens: `~` for none of its own, otherwise one level.
fn open(value: &str) -> Result<Option<Vec<Size>>, String> {
    if value == "~" {
        return Ok(None);
    }
    if value.contains('/') {
        return Err("opens are one list of sizes, not levels".to_string());
    }
    level(value).map(Some)
}

/// One size: `a`, `m`, `NUMBERx`, `NUMBERx+NUMBERl` ([`Size::Iso`]) or `NUMBER`.
fn size(text: &str) -> Result<Size, String> {
    let size = match text {
        "a" => Some(Size::AllIn),
        "m" => Some(Size::MinRaise),
        _ => match (text.strip_suffix('x'), text.strip_suffix('l')) {
            (Some(times), _) => number(times).map(Size::Times),
            (None, Some(iso)) => iso
                .split_once("x+")
                .and_then(|(times, per)| Some(Size::Iso(number(times)?, number(per)?))),
            (None, None) => number(text).map(Size::Pot),
        },
    };
    size.ok_or_else(|| {
        format!(
            "{text:?} is not a size (`a`, `m`, a share of the pot such as 0.75, 2.5x, or 2.5x+1.5l)"
        )
    })
}

/// A number written as digits with an optional decimal point between digits (`2`, `0.75`):
/// how Rust writes a positive finite `f64`, read back exactly. `None` for anything else.
fn number(text: &str) -> Option<f64> {
    let digits = |s: &str| !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit());
    let ok = match text.split_once('.') {
        Some((whole, fraction)) => digits(whole) && digits(fraction),
        None => digits(text),
    };
    if ok {
        text.parse().ok()
    } else {
        None
    }
}

/// The limp rule.
fn limp(value: &str) -> Result<Limp, String> {
    let unknown = || {
        format!(
            "unknown limp rule {value:?}: none, sb, all, merged or limited:SEATS:MOST (SEATS {} \
             joined by + or all, MOST at least 1)",
            SEAT_NAMES.join(", ")
        )
    };
    Ok(match value {
        "none" => Limp::Nobody,
        "sb" => Limp::SmallBlind,
        "all" => Limp::Everyone,
        "merged" => Limp::Merged,
        _ => {
            let rest = value.strip_prefix("limited:").ok_or_else(unknown)?;
            let (names, most) = rest.split_once(':').ok_or_else(unknown)?;
            if !most.bytes().all(|b| b.is_ascii_digit()) {
                return Err(unknown());
            }
            let most: u8 = most.parse().map_err(|_| unknown())?;
            let seat = |name: &str| SEAT_NAMES.iter().position(|&n| n == name);
            let mut seats = 0u8;
            for name in names.split('+') {
                seats |= match name {
                    "all" => ALL_SEATS,
                    _ => 1 << seat(name).ok_or_else(unknown)?,
                };
            }
            if seats == 0 || most == 0 {
                return Err(unknown());
            }
            Limp::Limited { seats, most }
        }
    })
}

fn write_levels(levels: &[Vec<Size>]) -> String {
    if levels.is_empty() {
        return "~".to_string();
    }
    levels
        .iter()
        .map(|l| write_level(l))
        .collect::<Vec<_>>()
        .join("/")
}

fn write_level(sizes: &[Size]) -> String {
    if sizes.is_empty() {
        return "-".to_string();
    }
    sizes
        .iter()
        .map(|&s| write_size(s))
        .collect::<Vec<_>>()
        .join(",")
}

/// `f64`'s `Display` is the shortest decimal that reads back to the same number, with no
/// exponent, so a positive finite size survives [`number`] exactly.
fn write_size(size: Size) -> String {
    match size {
        Size::AllIn => "a".to_string(),
        Size::MinRaise => "m".to_string(),
        Size::Times(x) => format!("{x}x"),
        Size::Pot(x) => format!("{x}"),
        Size::Iso(x, per) => format!("{x}x+{per}l"),
    }
}

fn write_limp(limp: Limp) -> String {
    match limp {
        Limp::Nobody => "none".to_string(),
        Limp::SmallBlind => "sb".to_string(),
        Limp::Everyone => "all".to_string(),
        Limp::Merged => "merged".to_string(),
        Limp::Limited { seats, most } => {
            let names = if seats == ALL_SEATS {
                "all".to_string()
            } else {
                (0..8)
                    .filter(|&i| seats >> i & 1 == 1)
                    .map(|i| match SEAT_NAMES.get(i) {
                        Some(name) => name.to_string(),
                        // No seat has this bit: a name the reader refuses.
                        None => format!("seat{i}"),
                    })
                    .collect::<Vec<_>>()
                    .join("+")
            };
            format!("limited:{names}:{most}")
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::TABLE_MENU_NAMES;

    fn lean() -> TableMenus {
        TableMenus::by_name("six-lean").unwrap()
    }

    #[test]
    fn sizes_read_as_the_counter_reads_them() {
        use Size::*;
        let m = parse_table_menus("flop_hu=0.33,2.5x,a,m/-/1 turn_mw=~ river_mw=-").unwrap();
        assert_eq!(
            m.heads_up[1],
            [
                vec![Pot(0.33), Times(2.5), AllIn, MinRaise],
                vec![],
                vec![Pot(1.0)]
            ]
        );
        assert!(m.multiway[2].is_empty());
        assert_eq!(m.multiway[3], [Vec::<Size>::new()]);
        // Everything else is six-lean's.
        let mut expected = lean();
        expected.heads_up[1] = m.heads_up[1].clone();
        expected.multiway[2] = vec![];
        expected.multiway[3] = vec![vec![]];
        assert_eq!(m, expected);
    }

    #[test]
    fn isolation_sizes_read_and_write() {
        use Size::*;
        let text = "pre_mw=2.5x+1.5l,a/3x,a/2.25x,a/a open_sb=3x+1.5l,a limp=merged";
        let m = parse_table_menus(text).unwrap();
        assert_eq!(m.multiway[0][0], vec![Iso(2.5, 1.5), AllIn]);
        assert_eq!(m.opens[1], Some(vec![Iso(3.0, 1.5), AllIn]));
        assert_eq!(parse_table_menus(&write_table_menus(&m)), Ok(m));
        for bad in [
            "pre_mw=2.5x+l",
            "pre_mw=x+1l",
            "pre_mw=2.5+1l",
            "pre_mw=1x+1l",
        ] {
            assert!(parse_table_menus(bad).is_err(), "{bad}");
        }
    }

    #[test]
    fn opens_by_seat() {
        use Size::*;
        let m = parse_table_menus("open_0=2x,a open_sb=~ open_5=-").unwrap();
        assert_eq!(m.opens[0], Some(vec![Times(2.0), AllIn]));
        assert_eq!(m.opens[1], None);
        assert_eq!(m.opens[5], Some(vec![]));
        assert_eq!(m.opens[2..5], lean().opens[2..5]);
        assert_eq!(
            parse_table_menus("open_1=4x,a").unwrap(),
            parse_table_menus("open_sb=4x,a").unwrap()
        );
        for bad in [
            "open_sb=3x open_1=4x",
            "open_6=2x",
            "open_01=2x",
            "open_+1=2x",
            "open_btn=2x",
            "open_0=2x/3x",
            "open_0=",
        ] {
            assert!(parse_table_menus(bad).is_err(), "{bad}");
        }
    }

    #[test]
    fn limp_rules() {
        let limp = |text: &str| parse_table_menus(&format!("limp={text}")).map(|m| m.limp);
        assert_eq!(limp("none"), Ok(Limp::Nobody));
        assert_eq!(limp("sb"), Ok(Limp::SmallBlind));
        assert_eq!(limp("all"), Ok(Limp::Everyone));
        assert_eq!(limp("merged"), Ok(Limp::Merged));
        assert_eq!(
            limp("limited:btn+sb:2"),
            Ok(Limp::Limited {
                seats: 0b11,
                most: 2
            })
        );
        assert_eq!(
            limp("limited:all:1"),
            Ok(Limp::Limited {
                seats: ALL_SEATS,
                most: 1
            })
        );
        for bad in [
            "nobody",
            "small_blind",
            "everyone",
            "first_in",
            "limited:btn",
            "limited::1",
            "limited:btn:0",
            "limited:btn:+1",
            "limited:btn:256",
            "limited:seat6:1",
            "limited:btn+:1",
        ] {
            assert!(limp(bad).is_err(), "{bad}");
        }
    }

    #[test]
    fn numbers_are_digits_and_a_point() {
        for bad in [
            "pre_hu=.5",
            "pre_hu=5.",
            "pre_hu=+2",
            "pre_hu=1e3",
            "pre_hu=inf",
            "pre_hu=NaN",
            "pre_hu=2.5X",
            "pre_hu=x",
            "pre_hu=2xx",
            "pre_hu=0",
            "pre_hu=1x",
            "pre_hu=0.5x",
            "pre_hu=2x/",
            "pre_hu=/2x",
            "pre_hu=2x//a",
            "pre_hu=2x,",
            "pre_hu=~/2x",
            "pre_hu=2x pre_mw",
            "pre_hu==2x",
        ] {
            assert!(parse_table_menus(bad).is_err(), "{bad}");
        }
        // Spaces of any kind and number separate keys.
        assert_eq!(
            parse_table_menus("  limp=all\n\tflop_mw=0.5,a/1,a/-  ").unwrap(),
            parse_table_menus("flop_mw=0.5,a/1,a/- limp=all").unwrap()
        );
    }

    #[test]
    fn numbers_survive_their_text_exactly() {
        use Size::*;
        for x in [
            0.1,
            0.33,
            2.0 / 3.0,
            1.1,
            1e-7,
            1e21,
            f64::MIN_POSITIVE,
            f64::MAX,
            5e-324,
            1.0 + f64::EPSILON,
            123_456.789_012_345_67,
        ] {
            let mut m = lean();
            m.heads_up[2] = vec![vec![Pot(x)]];
            if x > 1.0 {
                m.multiway[0] = vec![vec![Times(x)]];
            }
            // Digits and a point, never an exponent.
            let written = write_size(Pot(x));
            assert!(number(&written).is_some(), "{written}");
            let text = write_table_menus(&m);
            assert_eq!(parse_table_menus(&text), Ok(m), "{x}");
        }
    }

    /// A menu with no text is refused when read back, not taken for another menu.
    #[test]
    fn a_menu_with_no_text_is_refused_not_changed() {
        use Size::*;
        let mut sizes = Vec::new();
        for bad in [
            Pot(-1.0),
            Pot(0.0),
            Pot(f64::NAN),
            Pot(f64::INFINITY),
            Times(0.5),
        ] {
            let mut m = lean();
            m.heads_up[1][0].push(bad);
            sizes.push(m);
        }
        let mut limps = Vec::new();
        for (seats, most) in [(0, 1), (0b100_0001, 1), (0b1000_0000, 2), (0b11, 0)] {
            let mut m = lean();
            m.limp = Limp::Limited { seats, most };
            limps.push(m);
        }
        for m in sizes.iter().chain(&limps) {
            let text = write_table_menus(m);
            assert!(parse_table_menus(&text).is_err(), "{text}");
        }
        let mut long = lean();
        long.opens[3] = Some(vec![AllIn; crate::menu::MAX_SIZES + 1]);
        assert!(parse_table_menus(&write_table_menus(&long)).is_err());
    }

    #[test]
    fn the_text_has_every_key_in_order() {
        let text = write_table_menus(&lean());
        assert_eq!(
            text,
            "pre_hu=2.5x,a/3x,a/2.25x,a/a pre_mw=2.5x,a/3x,a/2.25x,a/a \
             flop_hu=0.33,0.75,1.5,a/0.75,a/a flop_mw=0.5,a/a/- \
             turn_hu=0.5,1,1.5,a/0.75,a/a turn_mw=0.66,a/a/- \
             river_hu=0.5,1,1.5,a/0.75,a/a river_mw=0.66,a/a/- \
             open_0=~ open_1=3x,a open_2=~ open_3=~ open_4=~ open_5=~ limp=sb"
        );
        for name in TABLE_MENU_NAMES {
            let m = TableMenus::by_name(name).unwrap();
            let text = write_table_menus(&m);
            let keys: Vec<&str> = text
                .split(' ')
                .map(|kv| kv.split_once('=').unwrap().0)
                .collect();
            assert_eq!(
                keys,
                [
                    "pre_hu", "pre_mw", "flop_hu", "flop_mw", "turn_hu", "turn_mw", "river_hu",
                    "river_mw", "open_0", "open_1", "open_2", "open_3", "open_4", "open_5", "limp"
                ],
                "{name}"
            );
        }
    }

    /// The designs offer what DESIGN.md 4 says, at six seats and 100 big blinds (blinds of 50
    /// and 100 chips).
    #[test]
    fn the_designs_offer_what_the_design_says() {
        use nlhe::Action::{Call, Check, Fold, RaiseTo};
        let [a, b, c] = BP2_MENU_NAMES.map(|name| TableMenus::by_name(name).unwrap());
        let actions = |menus: &TableMenus, state: &nlhe::State| {
            let mut out = Vec::new();
            menus.actions(state, &mut out);
            out
        };
        let after = |moves: &[nlhe::Action]| {
            let mut state = crate::table_root(6, 100).unwrap();
            for &m in moves {
                state.apply(m).unwrap();
            }
            state
        };
        // Under the gun: A opens 2.5x or all in; B 2x, 2.5x, 5x or all in; C may also limp.
        let root = after(&[]);
        assert_eq!(actions(&a, &root), [Fold, RaiseTo(250), RaiseTo(10_000)]);
        let opens = [RaiseTo(200), RaiseTo(250), RaiseTo(500), RaiseTo(10_000)];
        assert_eq!(actions(&b, &root), [&[Fold][..], &opens].concat());
        assert_eq!(actions(&c, &root), [&[Fold, Call][..], &opens].concat());
        // Facing an open to 2.5 (a pot of 6.5 after calling), every design 3-bets the min (to
        // 4), 3x, 1.1 pots (2.5 + 7.15), 2 pots (2.5 + 13) or all in.
        let three_bets = [
            Fold,
            Call,
            RaiseTo(400),
            RaiseTo(750),
            RaiseTo(965),
            RaiseTo(1_550),
            RaiseTo(10_000),
        ];
        for menus in [&a, &b, &c] {
            assert_eq!(actions(menus, &after(&[RaiseTo(250)])), three_bets);
        }
        // Facing that open 3-bet to 7.5 (a pot of 19 after calling): A 4-bets 2.25x or all in;
        // B and C the min (to 12.5), 2.25x (16.875, rounded), 1.1 pots (7.5 + 20.9) or all in.
        let facing_3bet = after(&[RaiseTo(250), RaiseTo(750)]);
        assert_eq!(
            actions(&a, &facing_3bet),
            [Fold, Call, RaiseTo(1_688), RaiseTo(10_000)]
        );
        let four_bets = [
            Fold,
            Call,
            RaiseTo(1_250),
            RaiseTo(1_688),
            RaiseTo(2_840),
            RaiseTo(10_000),
        ];
        assert_eq!(actions(&b, &facing_3bet), four_bets);
        assert_eq!(actions(&c, &facing_3bet), four_bets);
        // Then all in only.
        let facing_4bet = after(&[RaiseTo(250), RaiseTo(750), RaiseTo(1_688)]);
        for menus in [&a, &b, &c] {
            assert_eq!(actions(menus, &facing_4bet), [Fold, Call, RaiseTo(10_000)]);
        }
        // Folded to the small blind: complete, or A 3x or all in, B and C 2x, 3x, 5x or all in.
        let small_blind = after(&[Fold, Fold, Fold, Fold]);
        assert_eq!(
            actions(&a, &small_blind),
            [Fold, Call, RaiseTo(300), RaiseTo(10_000)]
        );
        let small_blind_opens = [
            Fold,
            Call,
            RaiseTo(200),
            RaiseTo(300),
            RaiseTo(500),
            RaiseTo(10_000),
        ];
        assert_eq!(actions(&b, &small_blind), small_blind_opens);
        assert_eq!(actions(&c, &small_blind), small_blind_opens);
        // A three-way flop of 8 big blinds (under the gun opens to 2.5, the hijack and the big
        // blind call): bet half the pot or all in; facing that bet A and C raise one pot (4 +
        // 16) or all in, B only all in. Two-way, six-lean's flop.
        let flop = after(&[RaiseTo(250), Call, Fold, Fold, Fold, Call]);
        assert_eq!(flop.street(), nlhe::Street::Flop);
        for menus in [&a, &b, &c] {
            assert_eq!(actions(menus, &flop), [Check, RaiseTo(400), RaiseTo(9_750)]);
        }
        let mut bet = flop.clone();
        bet.apply(RaiseTo(400)).unwrap();
        assert_eq!(
            actions(&a, &bet),
            [Fold, Call, RaiseTo(2_000), RaiseTo(9_750)]
        );
        assert_eq!(actions(&b, &bet), [Fold, Call, RaiseTo(9_750)]);
        assert_eq!(actions(&c, &bet), actions(&a, &bet));
        let lean = lean();
        let heads_up_flop = after(&[RaiseTo(250), Fold, Fold, Fold, Fold, Call]);
        for menus in [&a, &b, &c] {
            assert_eq!(
                actions(menus, &heads_up_flop),
                actions(&lean, &heads_up_flop)
            );
            assert_eq!(menus.heads_up[1..], lean.heads_up[1..]);
            assert_eq!(menus.multiway[2..], lean.multiway[2..]);
        }
    }

    #[test]
    fn every_limp_rule_survives_its_text() {
        let mut rules = vec![Limp::Nobody, Limp::SmallBlind, Limp::Everyone, Limp::Merged];
        for seats in 1..=ALL_SEATS {
            for most in [1, 2, 6, 255] {
                rules.push(Limp::Limited { seats, most });
            }
        }
        for rule in rules {
            let mut m = lean();
            m.limp = rule;
            assert_eq!(parse_table_menus(&write_table_menus(&m)), Ok(m), "{rule:?}");
        }
    }
}

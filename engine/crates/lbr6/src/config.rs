//! LBR6's settings: what it does on each street and which bets it weighs.

use serde::{Deserialize, Serialize};

/// A bet or raise LBR6 may weigh. Each becomes a legal amount at the decision (moved up to
/// the minimum raise or down to all in); amounts that come out equal are weighed once.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Bet {
    /// A fraction of the pot after LBR6's call, on top of the call, as `lbr`'s `Pot`:
    /// `Pot(1.0)` is the usual pot-sized bet or raise.
    Pot(f64),
    /// The smallest legal bet or raise.
    MinRaise,
    /// Before the flop with nobody having raised (limpers allowed): a raise to this many big
    /// blinds. Not offered elsewhere.
    OpenBb(f64),
    /// After the flop, with nobody having bet on the street: a bet of this fraction of the
    /// pot. Not offered as a raise, nor before the flop (`menu6`'s and `potbet6`'s bets, the
    /// limp review).
    BetPot(f64),
    /// The whole stack.
    AllIn,
}

/// What LBR6 does on one street.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum StreetPolicy {
    /// Plays the strategy it was given for this (`Lbr6Player`'s `play`), as Phase 8b's
    /// design plays Mark 3 before the flop. Ranges are still tracked.
    Play,
    /// Always checks or calls. Ranges are still tracked.
    CheckCall,
    /// Local best response over fold, check or call, and these bets.
    Local { bets: Vec<Bet> },
}

/// How LBR6 values a showdown after the flop: every way to finish the board (exact), or a
/// sample of them when several opponents are in.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
pub struct Equity {
    /// Boards drawn before the flop (from LBR6's own random numbers for the decision).
    pub preflop_boards: u32,
    /// On the flop, with two or more opponents in a showdown: `Some(k)` draws `k` of the
    /// 1,081 turn and river pairs (the same draw for every option of the decision), `None`
    /// counts them all. With one opponent the flop is always exact.
    pub flop_boards: Option<u32>,
}

impl Default for Equity {
    fn default() -> Equity {
        Equity {
            preflop_boards: 300,
            flop_boards: None,
        }
    }
}

/// LBR6's settings: one policy per street (preflop, flop, turn, river) and the equity.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Lbr6Config {
    pub streets: [StreetPolicy; 4],
    pub equity: Equity,
    /// A label for reports.
    #[serde(default)]
    pub name: String,
}

/// The paper's "fcpa" bets: pot and all in.
pub fn bets_fcpa() -> Vec<Bet> {
    vec![Bet::Pot(1.0), Bet::AllIn]
}

/// LBR6-wide-T's bets after the flop (and facing a raise before it): fcpa's pot and all in
/// plus the training grid of ROADMAP 2.6, 0.2, 0.5, 1.1 and 2 pots and the minimum raise.
pub fn bets_wide() -> Vec<Bet> {
    vec![
        Bet::MinRaise,
        Bet::Pot(0.2),
        Bet::Pot(0.5),
        Bet::Pot(1.0),
        Bet::Pot(1.1),
        Bet::Pot(2.0),
        Bet::AllIn,
    ]
}

/// LBR6-wide-T's bets before the flop: limps are its call; opens to 2, 3.5 and 5 big blinds
/// when nobody has raised; and the wide bets.
pub fn bets_wide_preflop() -> Vec<Bet> {
    let mut bets = vec![Bet::OpenBb(2.0), Bet::OpenBb(3.5), Bet::OpenBb(5.0)];
    bets.extend(bets_wide());
    bets
}

/// `wide-t:open=4.9`: wide-t with its biggest open, 5 big blinds, at 4.9 instead, for a target that answers
/// differently from some size on. The bets before the flop, or `None` for another name; the open lies over
/// wide-t's next one (3.75, 1.1 pots) and is at most 8.
pub fn bets_wide_preflop_named(name: &str) -> Option<Vec<Bet>> {
    let open: f64 = name.strip_prefix("wide-t:open=")?.parse().ok()?;
    let to = |b| if b == Bet::OpenBb(5.0) { Bet::OpenBb(open) } else { b };
    (3.76..=8.0).contains(&open).then(|| bets_wide_preflop().into_iter().map(to).collect())
}

/// LBR6-wide-H's bets after the flop: pot and all in plus the held-out grid of ROADMAP 2.6,
/// 0.35, 0.8, 1.4 and 3 pots.
pub fn bets_wide_h() -> Vec<Bet> {
    vec![
        Bet::Pot(0.35),
        Bet::Pot(0.8),
        Bet::Pot(1.0),
        Bet::Pot(1.4),
        Bet::Pot(3.0),
        Bet::AllIn,
    ]
}

/// LBR6-wide-H's bets before the flop: opens to 2.2, 4 and 6 big blinds and its bets.
pub fn bets_wide_h_preflop() -> Vec<Bet> {
    let mut bets = vec![Bet::OpenBb(2.2), Bet::OpenBb(4.0), Bet::OpenBb(6.0)];
    bets.extend(bets_wide_h());
    bets
}

impl Lbr6Config {
    /// `fcpa6`, Phase 8b's design (`docs/research/runs/phase8b/README.md`, 3.2): before the
    /// flop LBR6 plays the strategy it is given (Mark 3 in the design); on the flop, turn
    /// and river it weighs fold, check or call, pot and all in.
    pub fn fcpa6() -> Lbr6Config {
        Lbr6Config {
            streets: [
                StreetPolicy::Play,
                StreetPolicy::Local { bets: bets_fcpa() },
                StreetPolicy::Local { bets: bets_fcpa() },
                StreetPolicy::Local { bets: bets_fcpa() },
            ],
            equity: Equity::default(),
            name: "fcpa6".into(),
        }
    }

    /// LBR6-wide-T (ROADMAP 2.6, the training set): local best response on every street,
    /// with the training grid of sizes off every menu (0.2, 0.5, 1.1 and 2 pots, minimum
    /// raises, and before the flop limps and opens of 2, 3.5 and 5 big blinds), fcpa's pot and
    /// all in included.
    pub fn wide() -> Lbr6Config {
        Lbr6Config::local_grid(bets_wide_preflop(), bets_wide(), "wide-t")
    }

    /// LBR6-wide-H (ROADMAP 2.6, the development set): the same tool with the held-out grid
    /// (0.35, 0.8, 1.4 and 3 pots, opens of 2.2, 4 and 6 big blinds, pot and all in). It is
    /// never run before a gate, so no menu is placed on it: nothing in this crate runs it
    /// (its test only checks the grid).
    pub fn wide_h() -> Lbr6Config {
        Lbr6Config::local_grid(bets_wide_h_preflop(), bets_wide_h(), "wide-h")
    }

    /// The given strategy before the flop, then local best response over `post`'s bets on
    /// the flop, turn and river (`fcpa6`'s shape with other grids).
    pub fn post_grid(post: [Vec<Bet>; 3]) -> Lbr6Config {
        let [flop, turn, river] = post;
        Lbr6Config {
            streets: [
                StreetPolicy::Play,
                StreetPolicy::Local { bets: flop },
                StreetPolicy::Local { bets: turn },
                StreetPolicy::Local { bets: river },
            ],
            equity: Equity::default(),
            name: String::new(),
        }
    }

    /// Local best response on every street with `preflop` bets before the flop and `post`
    /// after it.
    pub fn local_grid(preflop: Vec<Bet>, post: Vec<Bet>, name: &str) -> Lbr6Config {
        Lbr6Config {
            streets: [
                StreetPolicy::Local { bets: preflop },
                StreetPolicy::Local { bets: post.clone() },
                StreetPolicy::Local { bets: post.clone() },
                StreetPolicy::Local { bets: post },
            ],
            equity: Equity::default(),
            name: name.into(),
        }
    }

    /// Local best response over `bets` from street `first` on (0 preflop, 1 flop, 2 turn,
    /// 3 river), checking or calling before it: the paper's "rounds" settings.
    pub fn local_from(bets: &[Bet], first: usize) -> Lbr6Config {
        let policy = |street: usize| {
            if street < first {
                StreetPolicy::CheckCall
            } else {
                StreetPolicy::Local {
                    bets: bets.to_vec(),
                }
            }
        };
        Lbr6Config {
            streets: [policy(0), policy(1), policy(2), policy(3)],
            equity: Equity::default(),
            name: format!("local from street {first}"),
        }
    }

    /// The same settings under another name.
    pub fn renamed(mut self, name: &str) -> Lbr6Config {
        self.name = name.to_string();
        self
    }

    /// Whether some street plays a given strategy.
    pub fn plays(&self) -> bool {
        self.streets.contains(&StreetPolicy::Play)
    }

    /// `fc6`, a diagnostic beside fcpa6 (the limp review's remedies screen,
    /// `docs/research/runs/s1b/limp_review/remedies_screen/`): before the flop LBR6 plays the
    /// strategy it is given, as fcpa6; on the flop, turn and river it weighs only fold and
    /// check or call, never betting. Against the same deals, fcpa6 minus fc6 is what LBR6's
    /// own bets and raises add. Not an exploiter of any gate.
    pub fn fc6() -> Lbr6Config {
        let mut c = Lbr6Config::fcpa6();
        for street in 1..4 {
            c.streets[street] = StreetPolicy::Local { bets: Vec::new() };
        }
        c.name = "fc6".into();
        c
    }

    /// `trap6`, somebody who slow-plays: as `fcpa6`, but on the flop and the turn it only folds, checks or calls. On the
    /// river it bets and raises again. LBR6 prices a call as if nobody bet after it, so `fcpa6` never waits for an
    /// opponent who bets too much. This one does (`docs/research/runs/council/room_safety/`). Not an exploiter of any gate.
    pub fn trap6() -> Lbr6Config {
        Lbr6Config::post_grid([vec![], vec![], bets_fcpa()]).renamed("trap6")
    }

    /// Whether the strategy given is played before the flop and nowhere else, so that a file cut
    /// down to that is enough ([`blueprint::before_flop`]).
    pub fn plays_only_before_the_flop(&self) -> bool {
        self.streets[0] == StreetPolicy::Play && !self.streets[1..].contains(&StreetPolicy::Play)
    }

    /// The setting by name: `fcpa6`, `fc6` (fcpa6 that never bets after the flop, a
    /// diagnostic), `trap6` (fcpa6 that never bets before the river), `wide-t` (or `wide`), `wide-t:open=4.9` ([`bets_wide_preflop_named`]), `wide-h`, `fcpa-all` (fcpa on every street),
    /// `fcpa-flop` and `fcpa-river` (check or call before the flop or the river, then fcpa),
    /// `fc-all` (fold or call on every street). For the limp review
    /// (`docs/research/runs/s1b/limp_review/mechanism/`): `play6` (the given strategy on
    /// every street: no local decision, a seat that plays it, ranges still tracked), `fca6`
    /// (as `fcpa6` without the pot-sized bet: after the flop fold, check or call, or all in),
    /// `menu6` (as `fcpa6` with `six-lean`'s actions in pots of three or more instead of
    /// pot and all in: a first bet of half the pot on the flop or two thirds on the turn and
    /// river, or all in; a raise only all in) and `potbet6` (between the two: `fcpa6`'s first
    /// bets, one pot or all in, with `menu6`'s raises, all in only). `off6`, a diagnostic of no
    /// gate: `fcpa6` with half a pot and two pots in place of one pot, so it never raises the
    /// size that trees with a pot-size raise train against.
    pub fn named(name: &str) -> Option<Lbr6Config> {
        let mut c = match name {
            "fcpa6" => Lbr6Config::fcpa6(),
            "fc6" => Lbr6Config::fc6(),
            "trap6" => Lbr6Config::trap6(),
            "wide" | "wide-t" => Lbr6Config::wide(),
            "wide-h" => Lbr6Config::wide_h(),
            "fcpa-all" => Lbr6Config::local_from(&bets_fcpa(), 0),
            "fcpa-flop" => Lbr6Config::local_from(&bets_fcpa(), 1),
            "fcpa-river" => Lbr6Config::local_from(&bets_fcpa(), 3),
            "fc-all" => Lbr6Config::local_from(&[], 0),
            "play6" => Lbr6Config {
                streets: [
                    StreetPolicy::Play,
                    StreetPolicy::Play,
                    StreetPolicy::Play,
                    StreetPolicy::Play,
                ],
                equity: Equity::default(),
                name: String::new(),
            },
            "fca6" => Lbr6Config::post_grid([vec![Bet::AllIn], vec![Bet::AllIn], vec![Bet::AllIn]]),
            "menu6" => Lbr6Config::post_grid([
                vec![Bet::BetPot(0.5), Bet::AllIn],
                vec![Bet::BetPot(0.66), Bet::AllIn],
                vec![Bet::BetPot(0.66), Bet::AllIn],
            ]),
            "potbet6" => Lbr6Config::post_grid([
                vec![Bet::BetPot(1.0), Bet::AllIn],
                vec![Bet::BetPot(1.0), Bet::AllIn],
                vec![Bet::BetPot(1.0), Bet::AllIn],
            ]),
            "off6" => {
                let bets = || vec![Bet::Pot(0.5), Bet::Pot(2.0), Bet::AllIn];
                Lbr6Config::post_grid([bets(), bets(), bets()])
            }
            _ => Lbr6Config::local_grid(bets_wide_preflop_named(name)?, bets_wide(), name),
        };
        c.name = name.to_string();
        Some(c)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// `fc6` is fcpa6 before the flop and never bets after it; fcpa6 is unchanged.
    #[test]
    fn fc6_is_fcpa6_without_bets() {
        let fc6 = Lbr6Config::named("fc6").unwrap();
        let fcpa6 = Lbr6Config::named("fcpa6").unwrap();
        assert_eq!(fc6.name, "fc6");
        assert_eq!(fc6.streets[0], StreetPolicy::Play);
        assert_eq!(fc6.streets[0], fcpa6.streets[0]);
        for street in 1..4 {
            assert_eq!(
                fc6.streets[street],
                StreetPolicy::Local { bets: Vec::new() }
            );
            assert_eq!(
                fcpa6.streets[street],
                StreetPolicy::Local { bets: bets_fcpa() }
            );
        }
        assert_eq!(fc6.equity, fcpa6.equity);
        assert!(fc6.plays());
    }

    /// `trap6` is `fc6` up to the turn and `fcpa6` on the river.
    #[test]
    fn trap6_waits_for_the_river() {
        let [fc6, fcpa6, trap6] = ["fc6", "fcpa6", "trap6"].map(|x| Lbr6Config::named(x).unwrap());
        assert_eq!((trap6.name.as_str(), trap6.equity), ("trap6", fcpa6.equity));
        assert_eq!(trap6.streets[..3], fc6.streets[..3]);
        assert_eq!(trap6.streets[3], fcpa6.streets[3]);
    }
}

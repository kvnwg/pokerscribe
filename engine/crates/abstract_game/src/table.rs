//! Tables of 2 to 6 players (Phase 8): bet-size menus that depend on how many players are
//! still in the hand and on who may limp, and the size of such a game, counted without
//! building its tree.
//!
//! The heads-up game ([`crate::AbstractGame`]) and its counter ([`crate::size::count`]) are
//! unchanged; this module is what six-max sizing needs. Every seat starts with the same
//! stack and the button is seat 0, as in the arena: seat 1 is the small blind, seat 2 the big
//! blind, then UTG, HJ and CO at six players.

use std::collections::{HashMap, HashSet};

use nlhe::{Action, Chips, Config, ConfigError, State, Street, MAX_PLAYERS};

use crate::menu::{offer, raises_this_street, MenuError, Menus, Size, MAX_SIZES};
use crate::size::TreeSize;

/// Who may call the big blind before anyone has raised (open-limp or limp behind).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Limp {
    /// Nobody: before the flop the first player in raises or folds.
    Nobody,
    /// Only the small blind may complete; everyone else raises or folds. Pluribus's
    /// blueprint found limping a mistake for every seat but the small blind (its paper).
    SmallBlind,
    /// Anyone may limp, and limp behind a limper.
    Everyone,
    /// Only the seats in `seats` (a bit per seat, button 0) may limp, and only while fewer
    /// than `most` players have limped in the hand (the small blind's complete counts as a
    /// limp). A prototype of the restricted limp trees, for their size and lab training
    /// (`docs/research/runs/phase8b/s1a/LIMP_ALTERNATIVES.md`): `most: 1` lets only the first
    /// player in limp (nobody limps behind), `seats` with the button's and the small blind's
    /// bits only lets those two.
    Limited { seats: u8, most: u8 },
    /// Anyone may limp, as [`Limp::Everyone`], and after the flop every preflop line with a
    /// limp the small-blind rule doesn't allow shares one postflop tree per state the flop
    /// starts in (who is in and what each seat has put in): those lines' order before the
    /// flop is forgotten (imperfect recall); lines without such a limp keep their own trees,
    /// as in [`Limp::SmallBlind`]'s game. A prototype (LIMP_ALTERNATIVES.md): the tree is a
    /// graph whose limp lines meet at the flop, built by [`crate::TableTree`] and counted by
    /// [`count_table`] the same way.
    Merged,
}

impl Limp {
    /// Whether `seat`, to act before the flop with nobody having raised, may limp.
    pub fn allows(&self, state: &State, seat: usize) -> bool {
        match *self {
            Limp::Nobody => false,
            Limp::SmallBlind => seat == state.small_blind_seat(),
            Limp::Everyone => true,
            Limp::Limited { seats, most } => {
                seats >> place(state, seat) & 1 == 1 && limpers(state) < most as usize
            }
            Limp::Merged => true,
        }
    }
}

/// How many places after the button `seat` sits: its seat number in the abstract game, where the button is seat 0. At a real table the
/// button moves.
fn place(state: &State, seat: usize) -> usize {
    let n = state.num_players();
    (seat + n - state.button()) % n
}

/// Which lines meet at the flop, so that one tree after it serves them all.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Meeting {
    /// None: every line has its own tree.
    Nobody,
    /// [`Limp::Merged`] in a game that shares no storage: the limp lines that reach the same
    /// state, whoever raised last.
    Limps,
    /// [`Limp::Merged`] in a game that shares storage ([`crate::share`]): all lines, limped or
    /// not, that reach the same state with the same last raiser. Those lines have one storage
    /// group and the same chips at every decision after the flop, so this forgets nothing that
    /// the sharing keeps; it only builds each of these trees once.
    SameRaiser,
}

impl Meeting {
    /// How lines meet in the game of `menus`: `sharing` says whether it shares storage.
    pub fn of(menus: &impl Offers, sharing: bool) -> Meeting {
        match (menus.merges_limp_lines(), sharing) {
            (false, _) => Meeting::Nobody,
            (true, false) => Meeting::Limps,
            (true, true) => Meeting::SameRaiser,
        }
    }
}

/// What the lines that meet at a flop start have in common: its state, and with
/// [`Meeting::SameRaiser`] the last raiser ([`crate::NO_RAISER`] otherwise).
pub(crate) type MeetingKey = (StartKey, u8);

/// Where a preflop line stands for [`Meeting`]: whether it has a limp the small-blind rule
/// doesn't allow, whether anyone has raised, and who raised last.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Line {
    pub limp: bool,
    pub raised: bool,
    pub raiser: u8,
}

impl Default for Line {
    fn default() -> Line {
        Line {
            limp: false,
            raised: false,
            raiser: crate::share::NO_RAISER,
        }
    }
}

impl Line {
    /// The line after `action` at `state`.
    pub fn after(self, state: &State, action: Action) -> Line {
        if state.street() != Street::Preflop {
            return self;
        }
        let seat = state.current_player();
        let raises = matches!(action, Action::RaiseTo(_));
        Line {
            limp: self.limp
                || (!self.raised
                    && action == Action::Call
                    && seat.is_some_and(|s| s != state.small_blind_seat())),
            raised: self.raised || raises,
            raiser: match seat {
                Some(seat) if raises => seat as u8,
                _ => self.raiser,
            },
        }
    }

    /// What going from `state` to `next` (by `next_line`'s action) has in common with the other
    /// lines it meets, if it starts the flop of a line that `meeting` lets meet others.
    pub fn meets_at(
        next_line: Line,
        meeting: Meeting,
        state: &State,
        next: &State,
    ) -> Option<MeetingKey> {
        let raiser = match meeting {
            Meeting::Nobody => return None,
            Meeting::Limps if !next_line.limp => return None,
            Meeting::Limps => crate::share::NO_RAISER,
            Meeting::SameRaiser => next_line.raiser,
        };
        (state.street() == Street::Preflop
            && next.street() == Street::Flop
            && next.current_player().is_some())
        .then(|| (start_key(next), raiser))
    }
}

/// Players who have limped so far in an unopened pot before the flop (called the big blind,
/// the small blind's complete included; the big blind itself is not counted).
pub fn limpers(state: &State) -> usize {
    let big_blind = state.big_blind_seat();
    let max_bet = state.max_bet();
    (0..state.num_players())
        .filter(|&i| i != big_blind && !state.is_folded(i) && state.bets()[i] == max_bet)
        .count()
}

/// The bet sizes of a table game. Lists are `[street][raises]` as in [`Menus::streets`]:
/// preflop `raises = 0` is an open, 1 a 3-bet; after the flop 0 is the first bet. Counts
/// past the end use the last list; an empty list offers no raise.
#[derive(Clone, Debug, PartialEq)]
pub struct TableMenus {
    /// Sizes when exactly two players are still in the hand.
    pub heads_up: [Vec<Vec<Size>>; 4],
    /// Sizes when three or more are still in.
    pub multiway: [Vec<Vec<Size>>; 4],
    /// Opening sizes by seat (button 0), used instead of the lists above for the first
    /// raise before the flop when set. Tree sizes don't depend on the values, only on how
    /// many distinct amounts they make.
    pub opens: [Option<Vec<Size>>; MAX_PLAYERS],
    pub limp: Limp,
}

/// The named table menus ([`TableMenus::by_name`]): Phase 8's and S1b's, then the second
/// blueprint's designs ([`crate::BP2_MENU_NAMES`]).
pub const TABLE_MENU_NAMES: [&str; 10] = [
    "six-test",
    "six-lean",
    "six-rich",
    "six-wide",
    "six-lean-reraises",
    "six-lean-opens",
    "six-mwi",
    "six-bp2-a",
    "six-bp2-b",
    "six-bp2-c",
];

/// A list of levels, each a list of sizes.
fn lists(levels: &[&[Size]]) -> Vec<Vec<Size>> {
    levels.iter().map(|l| l.to_vec()).collect()
}

impl TableMenus {
    /// The Phase 8 menus by name (`docs/research/runs/phase8/README.md`, "The game"):
    ///
    /// - `six-test`: a small menu for tests and quick benches.
    /// - `six-lean`: the first six-max blueprint. Before the flop one open (2.5 times, the
    ///   small blind 3 times), one 3-bet (3 times), one 4-bet (2.25 times), each with all
    ///   in, then all in; the small blind may complete, nobody else limps. Heads-up pots
    ///   after the flop: a third, three quarters, one and a half pots or all in on the
    ///   flop, half, one or one and a half pots or all in on the turn and river, then three
    ///   quarters of the pot or all in, then all in. Pots of three or more: half the pot or
    ///   all in on the flop, two thirds or all in on the turn and river, then all in only.
    ///   1.39 billion information sets at 100 big blinds and 200 buckets.
    /// - `six-rich`: two opens (2.25 and 3 times, the small blind 3 and 4), two 3-bets (3
    ///   and 4 times); multiway flops a third, three quarters or all in, then three
    ///   quarters or all in; otherwise as `six-lean`. 8.6 billion.
    /// - `six-wide`: three opens, two 3-bets, the heads-up menu after the flop in every
    ///   pot, two sizes multiway: about Pluribus's scale. 21 billion.
    /// - `six-lean-reraises` and `six-lean-opens`: `six-lean` with S1b step 3(b)'s preflop
    ///   candidates (`docs/research/runs/s1b/menu_mark3/results/README.md`, "Before the
    ///   turn"), each beside `six-lean`'s own sizes, after the flop as `six-lean`. The first
    ///   adds the min re-raise and re-raises of 1.1 and 2 pots at the 3-bet; the second adds
    ///   opens to 2 and 5 big blinds at every seat. Together, and with the re-raises at the
    ///   4-bet as well, they would need 19.7 GB at 10 buckets, too much for a 15 GB lab
    ///   container, so the lab trains them apart (243 and 197 million information sets at 10
    ///   buckets, against `six-lean`'s 75).
    /// - `six-mwi`: `six-lean`, limps from every seat ([`Limp::Merged`]), a pot-size raise beside
    ///   all in in pots of three or more (then no re-raise), and opens that grow with the
    ///   limpers ([`Size::Iso`]: 2.5 times, the small blind 3 times, and 1.5 big blinds more a
    ///   limper). The tree of the first full-size file from the every-hand trainer
    ///   (`docs/research/runs/tree_choice/PLAN.md`, `docs/research/runs/big_tree/PLAN.md`): 8.25
    ///   billion slots at 200 buckets, 2.81 times `six-lean`'s.
    /// - `six-bp2-a`, `six-bp2-b` and `six-bp2-c`: the second blueprint's three designs
    ///   (`docs/research/runs/s1b/blueprint2/DESIGN.md` 4), whose text is
    ///   [`crate::menu_spec::BP2_A`], `BP2_B` and `BP2_C`. A is `six-lean-reraises` with a
    ///   multiway flop raise (bet half the pot or all in, raise one pot or all in, no
    ///   re-raise): 10.31 billion slots at 200 buckets. B opens to 2, 2.5 or 5 big blinds or
    ///   all in (the small blind 2, 3 or 5 times or all in), 3-bets the min, 3 times, 1.1 or 2
    ///   pots or all in, 4-bets the min, 2.25 times, 1.1 pots or all in, then all in, in pots of
    ///   two and of three or more alike, and plays `six-lean` after the flop: 149.6 million
    ///   decision points, trained with its postflop shared (E4a). C is B with every seat
    ///   limping and A's multiway flop raise, for counting only: its 1.17 billion decision
    ///   points are over the trainer's 2^30 (and over what [`count_table`] can count here).
    pub fn by_name(name: &str) -> Option<TableMenus> {
        use Size::*;
        let after_hu_flop = lists(&[
            &[Pot(0.33), Pot(0.75), Pot(1.5), AllIn],
            &[Pot(0.75), AllIn],
            &[AllIn],
        ]);
        let after_hu = lists(&[
            &[Pot(0.5), Pot(1.0), Pot(1.5), AllIn],
            &[Pot(0.75), AllIn],
            &[AllIn],
        ]);
        let mw_flop = lists(&[&[Pot(0.5), AllIn], &[AllIn], &[]]);
        let mw_later = lists(&[&[Pot(0.66), AllIn], &[AllIn], &[]]);
        let mut opens: [Option<Vec<Size>>; MAX_PLAYERS] = Default::default();
        Some(match name {
            "six-test" => {
                let pre = lists(&[&[Times(2.5), AllIn], &[AllIn]]);
                TableMenus {
                    heads_up: [
                        pre.clone(),
                        lists(&[&[Pot(0.5), AllIn], &[AllIn]]),
                        lists(&[&[Pot(1.0)], &[AllIn]]),
                        lists(&[&[AllIn]]),
                    ],
                    multiway: [
                        pre,
                        lists(&[&[Pot(0.75)], &[]]),
                        lists(&[&[AllIn], &[]]),
                        lists(&[&[Pot(1.0)], &[]]),
                    ],
                    opens,
                    limp: Limp::SmallBlind,
                }
            }
            "six-lean" => {
                let pre = lists(&[
                    &[Times(2.5), AllIn],
                    &[Times(3.0), AllIn],
                    &[Times(2.25), AllIn],
                    &[AllIn],
                ]);
                opens[1] = Some(vec![Times(3.0), AllIn]);
                TableMenus {
                    heads_up: [pre.clone(), after_hu_flop, after_hu.clone(), after_hu],
                    multiway: [pre, mw_flop, mw_later.clone(), mw_later],
                    opens,
                    limp: Limp::SmallBlind,
                }
            }
            "six-rich" => {
                let pre = lists(&[
                    &[Times(2.25), Times(3.0), AllIn],
                    &[Times(3.0), Times(4.0), AllIn],
                    &[Times(2.25), AllIn],
                    &[AllIn],
                ]);
                opens[1] = Some(vec![Times(3.0), Times(4.0), AllIn]);
                let mw_flop = lists(&[
                    &[Pot(0.33), Pot(0.75), AllIn],
                    &[Pot(0.75), AllIn],
                    &[AllIn],
                ]);
                TableMenus {
                    heads_up: [pre.clone(), after_hu_flop, after_hu.clone(), after_hu],
                    multiway: [pre, mw_flop, mw_later.clone(), mw_later],
                    opens,
                    limp: Limp::SmallBlind,
                }
            }
            "six-lean-reraises" | "six-lean-opens" => {
                let (open, small_blind, three_bet): (&[Size], &[Size], &[Size]) =
                    if name == "six-lean-reraises" {
                        (
                            &[Times(2.5), AllIn],
                            &[Times(3.0), AllIn],
                            &[MinRaise, Times(3.0), Pot(1.1), Pot(2.0), AllIn],
                        )
                    } else {
                        (
                            &[Times(2.0), Times(2.5), Times(5.0), AllIn],
                            &[Times(2.0), Times(3.0), Times(5.0), AllIn],
                            &[Times(3.0), AllIn],
                        )
                    };
                let pre = lists(&[open, three_bet, &[Times(2.25), AllIn], &[AllIn]]);
                opens[1] = Some(small_blind.to_vec());
                TableMenus {
                    heads_up: [pre.clone(), after_hu_flop, after_hu.clone(), after_hu],
                    multiway: [pre, mw_flop, mw_later.clone(), mw_later],
                    opens,
                    limp: Limp::SmallBlind,
                }
            }
            "six-mwi" => {
                let mut menus = TableMenus::by_name("six-lean")?;
                for lists in [&mut menus.heads_up, &mut menus.multiway] {
                    lists[0][0] = vec![Iso(2.5, 1.5), AllIn];
                }
                menus.opens[1] = Some(vec![Iso(3.0, 1.5), AllIn]);
                menus.multiway[1] = lists(&[&[Pot(0.5), AllIn], &[Pot(1.0), AllIn], &[]]);
                for street in 2..4 {
                    menus.multiway[street] = lists(&[&[Pot(0.66), AllIn], &[Pot(1.0), AllIn], &[]]);
                }
                menus.limp = Limp::Merged;
                menus
            }
            "six-bp2-a" | "six-bp2-b" | "six-bp2-c" => {
                let (pre, small_blind): (Vec<Vec<Size>>, &[Size]) = if name == "six-bp2-a" {
                    (
                        lists(&[
                            &[Times(2.5), AllIn],
                            &[MinRaise, Times(3.0), Pot(1.1), Pot(2.0), AllIn],
                            &[Times(2.25), AllIn],
                            &[AllIn],
                        ]),
                        &[Times(3.0), AllIn],
                    )
                } else {
                    (
                        lists(&[
                            &[Times(2.0), Times(2.5), Times(5.0), AllIn],
                            &[MinRaise, Times(3.0), Pot(1.1), Pot(2.0), AllIn],
                            &[MinRaise, Times(2.25), Pot(1.1), AllIn],
                            &[AllIn],
                        ]),
                        &[Times(2.0), Times(3.0), Times(5.0), AllIn],
                    )
                };
                opens[1] = Some(small_blind.to_vec());
                let multiway_flop = if name == "six-bp2-b" {
                    mw_flop
                } else {
                    lists(&[&[Pot(0.5), AllIn], &[Pot(1.0), AllIn], &[]])
                };
                TableMenus {
                    heads_up: [pre.clone(), after_hu_flop, after_hu.clone(), after_hu],
                    multiway: [pre, multiway_flop, mw_later.clone(), mw_later],
                    opens,
                    limp: if name == "six-bp2-c" {
                        Limp::Everyone
                    } else {
                        Limp::SmallBlind
                    },
                }
            }
            "six-wide" => {
                let pre = lists(&[
                    &[Times(2.0), Times(2.5), Times(3.0), AllIn],
                    &[Times(3.0), Times(4.0), AllIn],
                    &[Times(2.25), AllIn],
                    &[AllIn],
                ]);
                let hu = lists(&[
                    &[Pot(0.33), Pot(0.75), Pot(1.5), AllIn],
                    &[Pot(0.75), AllIn],
                    &[AllIn],
                ]);
                let mw = lists(&[
                    &[Pot(0.33), Pot(0.75), AllIn],
                    &[Pot(0.75), AllIn],
                    &[AllIn],
                ]);
                let mw_later = lists(&[&[Pot(0.5), Pot(1.0), AllIn], &[AllIn], &[AllIn]]);
                TableMenus {
                    heads_up: [pre.clone(), hu.clone(), hu.clone(), hu],
                    multiway: [pre, mw, mw_later.clone(), mw_later],
                    opens,
                    limp: Limp::SmallBlind,
                }
            }
            _ => return None,
        })
    }

    /// The heads-up menu `menus` at a table: the same lists with any number of players,
    /// and the small blind's limp as `menus.limp` says.
    pub fn from_menus(menus: &Menus) -> TableMenus {
        TableMenus {
            heads_up: menus.streets.clone(),
            multiway: menus.streets.clone(),
            opens: Default::default(),
            limp: if menus.limp {
                Limp::SmallBlind
            } else {
                Limp::Nobody
            },
        }
    }

    /// The sizes offered on `street` after `raises` raises with `in_hand` players still in.
    pub fn sizes(&self, street: Street, raises: usize, in_hand: usize) -> &[Size] {
        let lists = if in_hand <= 2 {
            &self.heads_up
        } else {
            &self.multiway
        };
        let levels = &lists[street.index()];
        match levels.len() {
            0 => &[],
            n => &levels[raises.min(n - 1)],
        }
    }

    /// The longest list of sizes anywhere in the menu.
    pub fn most_sizes(&self) -> usize {
        self.heads_up
            .iter()
            .chain(self.multiway.iter())
            .flatten()
            .chain(self.opens.iter().flatten())
            .map(|sizes| sizes.len())
            .max()
            .unwrap_or(0)
    }

    /// Checks every size is a positive, finite number (as [`Menus::validate`]).
    pub fn validate(&self) -> Result<(), MenuError> {
        for lists in [&self.heads_up, &self.multiway] {
            Menus {
                streets: lists.clone(),
                limp: true,
            }
            .validate()?;
        }
        for sizes in self.opens.iter().flatten() {
            Menus {
                streets: [vec![sizes.clone()], vec![], vec![], vec![]],
                limp: true,
            }
            .validate()?;
            if sizes.len() > MAX_SIZES {
                return Err(MenuError::TooManySizes {
                    street: Street::Preflop,
                    raises: 0,
                });
            }
        }
        Ok(())
    }

    /// The abstract game's actions for the player to act in `state`, appended to `out`:
    /// fold (when there is a bet to call), check or call, then the raises from the
    /// smallest to the largest, as [`Menus::actions`] makes them. Every action is legal.
    pub fn actions(&self, state: &State, out: &mut Vec<Action>) {
        let Some(seat) = state.current_player() else {
            return;
        };
        let street = state.street();
        let raises = raises_this_street(state);
        let in_hand = in_hand(state);
        let sizes = match &self.opens[place(state, seat)] {
            Some(opens) if street == Street::Preflop && raises == 0 => opens.as_slice(),
            _ => self.sizes(street, raises, in_hand),
        };
        // Before the flop with no raise yet, a call is a limp.
        let unopened = street == Street::Preflop && raises == 0;
        let may_limp = unopened && self.limp.allows(state, seat);
        offer(state, sizes, !unopened || may_limp, out);
    }
}

/// Anything that offers the abstract actions at a real state: a heads-up [`Menus`] or a
/// [`TableMenus`].
pub trait Offers {
    fn offer(&self, state: &State, out: &mut Vec<Action>);

    /// Whether limp lines share their postflop trees ([`Limp::Merged`]).
    fn merges_limp_lines(&self) -> bool {
        false
    }
}

impl Offers for Menus {
    fn offer(&self, state: &State, out: &mut Vec<Action>) {
        self.actions(state, out)
    }
}

impl Offers for TableMenus {
    fn offer(&self, state: &State, out: &mut Vec<Action>) {
        self.actions(state, out)
    }

    fn merges_limp_lines(&self) -> bool {
        self.limp == Limp::Merged
    }
}

/// Players who have not folded.
pub fn in_hand(state: &State) -> usize {
    (0..state.num_players())
        .filter(|&i| !state.is_folded(i))
        .count()
}

/// The first state of a table hand: `players` seats of `stack_bb` big blinds each, blinds
/// of 50 and 100 chips, button 0, no ante. The cards don't change the betting tree.
pub fn table_root(players: usize, stack_bb: u32) -> Result<State, ConfigError> {
    table_root_with_ante(players, stack_bb, 0)
}

/// [`table_root`] with every seat posting `ante` chips before the blinds.
pub fn table_root_with_ante(
    players: usize,
    stack_bb: u32,
    ante: Chips,
) -> Result<State, ConfigError> {
    let stacks = vec![stack_bb as Chips * 100; players];
    let config = Config::new(&stacks, 50, 100, ante, 0)?;
    Ok(State::from_seed(&config, 9))
}

/// The size of a table game's betting tree, with what Phase 8's search and memory plans
/// need beyond [`TreeSize`].
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct TableSize {
    pub tree: TreeSize,
    /// Decision points by street and by how many players are still in (index 2 to 6).
    pub decisions_by_players: [[u128; MAX_PLAYERS + 1]; 4],
    /// Actions summed over those decision points, the same way.
    pub actions_by_players: [[u128; MAX_PLAYERS + 1]; 4],
    /// Distinct situations at which a street's betting starts (the chips each seat has put
    /// in and who is still in), by street and players still in: the abstract "turn starts"
    /// a depth-limited search values its leaves at. Preflop is the root.
    pub starts: [[u64; MAX_PLAYERS + 1]; 4],
}

impl TableSize {
    /// Information sets with `buckets[s]` buckets on street `s`.
    pub fn info_sets(&self, buckets: [u64; 4]) -> u128 {
        self.tree.info_sets(buckets)
    }

    /// Regret slots (one per action and bucket).
    pub fn slots(&self, buckets: [u64; 4]) -> u128 {
        self.tree.regrets(buckets)
    }

    /// Slots in pots with three or more players still in.
    pub fn multiway_slots(&self, buckets: [u64; 4]) -> u128 {
        (0..4)
            .map(|s| self.actions_by_players[s][3..].iter().sum::<u128>() * buckets[s] as u128)
            .sum()
    }

    fn add(&mut self, other: &TableSize) {
        let (t, o) = (&mut self.tree, &other.tree);
        for s in 0..4 {
            t.decisions[s] += o.decisions[s];
            t.actions[s] += o.actions[s];
            for k in 0..=MAX_PLAYERS {
                self.decisions_by_players[s][k] += other.decisions_by_players[s][k];
                self.actions_by_players[s][k] += other.actions_by_players[s][k];
            }
        }
        t.folds += o.folds;
        t.showdowns += o.showdowns;
        t.max_actions = t.max_actions.max(o.max_actions);
    }
}

/// What a street's betting depends on at its start: the street, who folded, and what each
/// seat has put in (the stacks follow, since every seat starts with the same stack).
pub(crate) type StartKey = (u8, u8, [Chips; MAX_PLAYERS]);

pub(crate) fn start_key(state: &State) -> StartKey {
    let mut committed = [0; MAX_PLAYERS];
    let n = state.num_players();
    committed[..n].copy_from_slice(&state.committed()[..n]);
    let mut folded = 0u8;
    for i in 0..n {
        if state.is_folded(i) {
            folded |= 1 << i;
        }
    }
    (state.street().index() as u8, folded, committed)
}

/// Counts the betting tree `menus` make from `root`, a hand of 2 to 6 equal stacks,
/// without building it. Each street start is walked once and reused.
pub fn count_table(root: &State, menus: &impl Offers) -> TableSize {
    count_meeting(root, menus, Meeting::of(menus, false))
}

/// [`count_table`] for the tree of a game that shares storage
/// ([`crate::TableTree::build_for_sharing`]): another tree only with [`Limp::Merged`].
pub fn count_table_for_sharing(root: &State, menus: &impl Offers) -> TableSize {
    count_meeting(root, menus, Meeting::of(menus, true))
}

pub(crate) fn count_meeting(root: &State, menus: &impl Offers, meeting: Meeting) -> TableSize {
    let mut counter = Counter {
        menus,
        memo: HashMap::new(),
        actions: Vec::new(),
        meeting,
        met: HashSet::new(),
    };
    let size = counter.walk(root, Line::default());
    let mut out = size;
    out.starts = [[0; MAX_PLAYERS + 1]; 4];
    out.starts[0][in_hand(root)] = 1;
    for (street, folded, _) in counter.memo.keys() {
        let players = root.num_players() - folded.count_ones() as usize;
        out.starts[*street as usize][players] += 1;
    }
    out
}

struct Counter<'a, M: Offers> {
    menus: &'a M,
    memo: HashMap<StartKey, TableSize>,
    actions: Vec<Vec<Action>>,
    meeting: Meeting,
    /// The flop starts where lines meet that are counted already.
    met: HashSet<MeetingKey>,
}

impl<M: Offers> Counter<'_, M> {
    fn walk(&mut self, state: &State, line: Line) -> TableSize {
        if state.is_terminal() {
            let folded = in_hand(state) == 1;
            return TableSize {
                tree: TreeSize {
                    folds: folded as u128,
                    showdowns: !folded as u128,
                    ..TreeSize::default()
                },
                ..TableSize::default()
            };
        }
        let mut actions = self.actions.pop().unwrap_or_default();
        actions.clear();
        self.menus.offer(state, &mut actions);
        let street = state.street().index();
        let players = in_hand(state);
        let mut size = TableSize::default();
        size.tree.max_actions = actions.len();
        size.tree.decisions[street] = 1;
        size.tree.actions[street] = actions.len() as u128;
        size.decisions_by_players[street][players] = 1;
        size.actions_by_players[street][players] = actions.len() as u128;
        let mut longest = 0;
        for &action in &actions {
            let mut next = state.clone();
            next.apply(action)
                .expect("the menus only offer legal actions");
            let next_line = line.after(state, action);
            let below = if !next.is_terminal() && next.street().index() != street {
                let key = start_key(&next);
                let met = Line::meets_at(next_line, self.meeting, state, &next);
                if met.is_some_and(|met| !self.met.insert(met)) {
                    // Another line's flop start, already counted: one tree serves both.
                    TableSize::default()
                } else {
                    match self.memo.get(&key) {
                        Some(known) => *known,
                        None => {
                            let fresh = self.walk(&next, next_line);
                            self.memo.insert(key, fresh);
                            fresh
                        }
                    }
                }
            } else {
                self.walk(&next, next_line)
            };
            size.add(&below);
            longest = longest.max(below.tree.longest);
        }
        size.tree.longest = longest + 1;
        self.actions.push(actions);
        size
    }
}

/// The expected number of betting nodes (decision points and endings) one external-sampling
/// traversal for `player` visits when every player picks uniformly among the actions on
/// offer: every action of `player` is tried, one of each other player's is sampled. Chance
/// nodes are not counted (they depend on how a game deals). A trained strategy differs
/// (heads-up, traversals grew as play left uniform), so this is a scale, to be calibrated
/// against a real training run.
pub fn uniform_traversal(root: &State, menus: &impl Offers, player: usize) -> f64 {
    let mut walker = Traversal {
        menus,
        player,
        memo: HashMap::new(),
        actions: Vec::new(),
    };
    walker.walk(root)
}

struct Traversal<'a, M: Offers> {
    menus: &'a M,
    player: usize,
    memo: HashMap<StartKey, f64>,
    actions: Vec<Vec<Action>>,
}

impl<M: Offers> Traversal<'_, M> {
    fn walk(&mut self, state: &State) -> f64 {
        let Some(actor) = state.current_player() else {
            return 1.0;
        };
        let mut actions = self.actions.pop().unwrap_or_default();
        actions.clear();
        self.menus.offer(state, &mut actions);
        let street = state.street().index();
        let mut below = 0.0;
        for &action in &actions {
            let mut next = state.clone();
            next.apply(action)
                .expect("the menus only offer legal actions");
            below += if !next.is_terminal() && next.street().index() != street {
                let key = start_key(&next);
                match self.memo.get(&key) {
                    Some(&known) => known,
                    None => {
                        let fresh = self.walk(&next);
                        self.memo.insert(key, fresh);
                        fresh
                    }
                }
            } else {
                self.walk(&next)
            };
        }
        let n = actions.len() as f64;
        self.actions.push(actions);
        1.0 + if actor == self.player {
            below
        } else {
            below / n
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::size::count;

    /// A seat's own opening sizes and its limp go by its place from the button, wherever the button is.
    #[test]
    fn a_menu_moves_with_the_button() {
        let mut some = TableMenus::by_name("six-mwi").unwrap();
        some.limp = Limp::Limited { seats: 0b101001, most: 2 };
        for menus in [TableMenus::by_name("six-mwi").unwrap(), TableMenus::by_name("six-lean").unwrap(), some] {
            // Everybody folds up to the opener; then the same with one limp before.
            for limps in [0, 1] {
                for folds in 0..5 - limps {
                    let offered = |button: usize| {
                        let config = Config::new(&[10_000; 6], 50, 100, 0, button).unwrap();
                        let mut state = State::from_seed(&config, 9);
                        for _ in 0..limps {
                            state.apply(Action::Call).unwrap();
                        }
                        for _ in 0..folds {
                            state.apply(Action::Fold).unwrap();
                        }
                        let mut out = Vec::new();
                        menus.actions(&state, &mut out);
                        out
                    };
                    let first = offered(0);
                    assert!(first.len() > 1);
                    for button in 1..6 {
                        assert_eq!(offered(button), first, "button {button}, {limps} limps, {folds} folds");
                    }
                }
            }
        }
    }

    /// Every line walked one by one, nothing reused: what the memo must reproduce.
    fn brute(state: &State, menus: &impl Offers) -> TableSize {
        if state.is_terminal() {
            let folded = in_hand(state) == 1;
            return TableSize {
                tree: TreeSize {
                    folds: folded as u128,
                    showdowns: !folded as u128,
                    ..TreeSize::default()
                },
                ..TableSize::default()
            };
        }
        let mut actions = Vec::new();
        menus.offer(state, &mut actions);
        let street = state.street().index();
        let players = in_hand(state);
        let mut size = TableSize::default();
        size.tree.max_actions = actions.len();
        size.tree.decisions[street] = 1;
        size.tree.actions[street] = actions.len() as u128;
        size.decisions_by_players[street][players] = 1;
        size.actions_by_players[street][players] = actions.len() as u128;
        let mut longest = 0;
        for &a in &actions {
            let mut next = state.clone();
            next.apply(a).unwrap();
            let below = brute(&next, menus);
            size.add(&below);
            longest = longest.max(below.tree.longest);
        }
        size.tree.longest = longest + 1;
        size
    }

    fn brute_traversal(state: &State, menus: &impl Offers, player: usize) -> f64 {
        let Some(actor) = state.current_player() else {
            return 1.0;
        };
        let mut actions = Vec::new();
        menus.offer(state, &mut actions);
        let below: f64 = actions
            .iter()
            .map(|&a| {
                let mut next = state.clone();
                next.apply(a).unwrap();
                brute_traversal(&next, menus, player)
            })
            .sum();
        1.0 + if actor == player {
            below
        } else {
            below / actions.len() as f64
        }
    }

    /// [`Size::Iso`] raises over the limpers before the flop (not the small blind's
    /// complete), and is `Times` everywhere else.
    #[test]
    fn isolation_raises_grow_with_the_limpers() {
        use Size::*;
        let mut menus = TableMenus::by_name("six-lean").unwrap();
        menus.limp = Limp::Everyone;
        for lists in [&mut menus.heads_up, &mut menus.multiway] {
            lists[0][0] = vec![Iso(2.5, 1.5), AllIn];
        }
        let raises = |state: &State| -> Vec<Chips> {
            let mut out = Vec::new();
            menus.actions(state, &mut out);
            out.iter()
                .filter_map(|a| match a {
                    Action::RaiseTo(to) => Some(*to),
                    _ => None,
                })
                .collect()
        };
        let mut state = table_root(6, 100).unwrap();
        // UTG opens to 2.5 big blinds, as six-lean.
        assert_eq!(raises(&state), vec![250, 10_000]);
        state.apply(Action::Call).unwrap(); // UTG limps
        assert_eq!(raises(&state), vec![400, 10_000]);
        state.apply(Action::Call).unwrap(); // HJ limps
        assert_eq!(raises(&state), vec![550, 10_000]);
        state.apply(Action::Call).unwrap(); // CO limps
        assert_eq!(raises(&state), vec![700, 10_000]);
        state.apply(Action::Fold).unwrap(); // the button folds
        state.apply(Action::Call).unwrap(); // the small blind completes: not counted
        assert_eq!(raises(&state), vec![700, 10_000]);
        state.apply(Action::RaiseTo(700)).unwrap(); // the big blind isolates
                                                    // A 3-bet is Times(3.0) as before; Iso at a raise is Times.
        assert_eq!(crate::menu::isolated_limpers(&state), 0);
        assert_eq!(raises(&state), vec![2_100, 10_000]);
        // The small blind alone completing counts no limper.
        let mut sb = table_root(6, 100).unwrap();
        for _ in 0..4 {
            sb.apply(Action::Fold).unwrap();
        }
        sb.apply(Action::Call).unwrap();
        assert_eq!(crate::menu::isolated_limpers(&sb), 0);
        assert_eq!(raises(&sb), vec![250, 10_000]);
    }

    fn small_table(limp: Limp) -> TableMenus {
        use Size::*;
        TableMenus {
            heads_up: [
                vec![vec![Times(2.5), AllIn], vec![AllIn]],
                vec![vec![Pot(0.5), AllIn], vec![AllIn]],
                vec![vec![Pot(1.0)], vec![AllIn]],
                vec![vec![AllIn]],
            ],
            multiway: [
                vec![vec![Times(3.0)], vec![AllIn], vec![]],
                vec![vec![Pot(0.75)], vec![]],
                vec![vec![AllIn], vec![]],
                vec![vec![Pot(1.0)], vec![]],
            ],
            opens: Default::default(),
            limp,
        }
    }

    #[test]
    fn heads_up_counts_match_the_heads_up_counter() {
        for (stack, menus) in [
            (10, Menus::push_fold()),
            (20, Menus::minimal()),
            (50, Menus::small()),
            (25, Menus::standard()),
            (100, Menus::standard()),
        ] {
            let root = table_root(2, stack).unwrap();
            let table = count_table(&root, &TableMenus::from_menus(&menus));
            assert_eq!(table.tree, count(&root, &menus), "{stack} bb");
            // And the Menus themselves through the table counter.
            assert_eq!(count_table(&root, &menus).tree, table.tree);
            let by_players: u128 = table.decisions_by_players.iter().flatten().sum();
            assert_eq!(by_players, table.tree.decision_points());
        }
    }

    #[test]
    fn the_memo_counts_what_a_full_walk_counts() {
        for players in 2..=6 {
            for limp in [Limp::Nobody, Limp::SmallBlind, Limp::Everyone] {
                let menus = small_table(limp);
                for stack in [3, 12] {
                    let root = table_root(players, stack).unwrap();
                    let fast = count_table(&root, &menus);
                    let slow = brute(&root, &menus);
                    assert_eq!(
                        fast.tree, slow.tree,
                        "{players} players, {limp:?}, {stack} bb"
                    );
                    assert_eq!(fast.decisions_by_players, slow.decisions_by_players);
                    assert_eq!(fast.actions_by_players, slow.actions_by_players);
                    for p in 0..players {
                        let a = uniform_traversal(&root, &menus, p);
                        let b = brute_traversal(&root, &menus, p);
                        assert!(
                            (a - b).abs() < 1e-9 * b,
                            "{players} players, seat {p}: {a} {b}"
                        );
                    }
                }
            }
        }
    }

    #[test]
    fn limps_are_offered_as_the_rule_says() {
        let root = table_root(6, 100).unwrap();
        let actions = |menus: &TableMenus, state: &State| {
            let mut out = Vec::new();
            menus.actions(state, &mut out);
            out
        };
        // UTG (seat 3) first in.
        assert_eq!(root.current_player(), Some(3));
        let nobody = small_table(Limp::Nobody);
        let sb = small_table(Limp::SmallBlind);
        let everyone = small_table(Limp::Everyone);
        assert!(!actions(&nobody, &root).contains(&Action::Call));
        assert!(!actions(&sb, &root).contains(&Action::Call));
        assert!(actions(&everyone, &root).contains(&Action::Call));
        // UTG, HJ, CO and the button fold: the small blind is first in.
        let mut s = root.clone();
        for _ in 0..4 {
            s.apply(Action::Fold).unwrap();
        }
        assert_eq!(s.current_player(), Some(1));
        assert!(!actions(&nobody, &s).contains(&Action::Call));
        assert!(actions(&sb, &s).contains(&Action::Call));
        // Heads-up sizes now (two players in): an open of 2.5 or all in.
        assert_eq!(
            actions(&sb, &s),
            [
                Action::Fold,
                Action::Call,
                Action::RaiseTo(250),
                Action::RaiseTo(10_000)
            ]
        );
        // The big blind then has its option: a check, never a fold.
        s.apply(Action::Call).unwrap();
        assert_eq!(s.current_player(), Some(2));
        assert_eq!(actions(&sb, &s)[0], Action::Check);
        // After a raise a call is never a limp.
        let mut s = root.clone();
        s.apply(Action::RaiseTo(300)).unwrap();
        assert!(actions(&nobody, &s).contains(&Action::Call));
    }

    #[test]
    fn opens_by_seat_replace_the_first_raise_only() {
        let mut menus = small_table(Limp::Nobody);
        menus.opens[3] = Some(vec![Size::Times(2.0), Size::Times(2.25), Size::AllIn]);
        let root = table_root(6, 100).unwrap();
        let mut out = Vec::new();
        menus.actions(&root, &mut out);
        assert_eq!(
            out,
            [
                Action::Fold,
                Action::RaiseTo(200),
                Action::RaiseTo(225),
                Action::RaiseTo(10_000)
            ]
        );
        // The next seat after an open uses the 3-bet list.
        let mut s = root.clone();
        s.apply(Action::RaiseTo(200)).unwrap();
        out.clear();
        menus.actions(&s, &mut out);
        assert_eq!(out, [Action::Fold, Action::Call, Action::RaiseTo(10_000)]);
        // HJ first in after UTG folds uses the multiway open of 3 times.
        let mut s = root.clone();
        s.apply(Action::Fold).unwrap();
        out.clear();
        menus.actions(&s, &mut out);
        assert_eq!(out, [Action::Fold, Action::RaiseTo(300)]);
        assert_eq!(menus.validate(), Ok(()));
        assert_eq!(menus.most_sizes(), 3);
    }

    #[test]
    fn more_players_and_limps_make_bigger_trees() {
        let points = |players, limp| {
            count_table(&table_root(players, 20).unwrap(), &small_table(limp))
                .tree
                .decision_points()
        };
        let by_players: Vec<u128> = (2..=6).map(|p| points(p, Limp::SmallBlind)).collect();
        assert!(by_players.windows(2).all(|w| w[0] < w[1]), "{by_players:?}");
        assert!(points(6, Limp::Nobody) < points(6, Limp::SmallBlind));
        assert!(points(6, Limp::SmallBlind) < points(6, Limp::Everyone));
    }

    /// The named menus' sizes, as `docs/research/runs/phase8/README.md` quotes them.
    #[test]
    #[cfg_attr(
        debug_assertions,
        ignore = "slow without optimizations: run with --release"
    )]
    fn the_named_menus_have_the_sizes_the_plan_quotes() {
        let b = [169, 200, 200, 200];
        let root = table_root(6, 100).unwrap();
        // Every named menu is valid, and every one but design C is counted, once, and fits
        // the trainer's 2^30 decision points (`blueprint::train::MAX_TABLE_DECISIONS`). C's
        // full tree (1.17 billion decision points) is over that, and over what `count_table`
        // can count here (the counter on PR #241 needed `skip=1` for it), so C's counts stay
        // the counter's (DESIGN.md 3.4) and this loop skips it by name.
        let mut sizes = HashMap::new();
        for name in TABLE_MENU_NAMES {
            let menus = TableMenus::by_name(name).unwrap();
            assert_eq!(menus.validate(), Ok(()), "{name}");
            if name == "six-bp2-c" {
                continue;
            }
            let size = count_table(&root, &menus);
            assert!(size.tree.decision_points() <= 1 << 30, "{name}");
            sizes.insert(name, size);
        }
        let size = |name: &str| &sizes[name];
        let test = size("six-test");
        assert_eq!(test.tree.decisions, [668, 1_684, 23_790, 29_688]);
        assert_eq!(test.info_sets(b), 11_145_292);
        let lean = size("six-lean");
        assert_eq!(lean.tree.decisions, [38_836, 584_724, 2_036_672, 4_269_338]);
        assert_eq!(lean.tree.actions, [83_145, 1_281_216, 4_336_746, 9_016_674]);
        assert_eq!(lean.info_sets(b), 1_384_710_084);
        assert_eq!(lean.slots(b), 2_940_978_705);
        let starts: Vec<u64> = lean.starts.iter().map(|s| s.iter().sum()).collect();
        assert_eq!(starts, [1, 1_713, 11_406, 28_991]);
        let rich = size("six-rich");
        assert_eq!(rich.info_sets(b), 8_549_610_936);
        assert_eq!(rich.slots(b), 17_980_324_681);
        // S1b step 3(b)'s menus, at the lab's 10 buckets (six-lean: 75,470,624).
        let k10 = [169, 10, 10, 10];
        let reraises = size("six-lean-reraises");
        assert_eq!(
            reraises.tree.decisions,
            [153_340, 1_652_788, 6_143_458, 13_944_870]
        );
        assert_eq!(reraises.info_sets(k10), 243_325_620);
        assert_eq!(reraises.slots(k10), 522_059_673);
        let opens = size("six-lean-opens");
        assert_eq!(
            opens.tree.decisions,
            [116_380, 1_388_620, 5_035_296, 11_265_388]
        );
        assert_eq!(opens.info_sets(k10), 196_561_260);
        assert_eq!(opens.slots(k10), 419_573_633);
        assert_eq!(lean.info_sets(k10), 75_470_624);
        // The second blueprint's designs (DESIGN.md 4.1 and 4.2): A's 4.83 billion information
        // sets and 10.31 billion slots; B's full tree of 149.6 million decision points, 64.1
        // billion slots unshared. Their decision points and actions by street are
        // `tests/bp2_p1_menus.rs`'s.
        let a = size("six-bp2-a");
        assert_eq!(a.info_sets(b), 4_829_546_460);
        assert_eq!(a.slots(b), 10_313_357_713);
        let design_b = size("six-bp2-b");
        assert_eq!(design_b.tree.decision_points(), 149_558_300);
        assert_eq!(design_b.slots(b), 64_088_696_981);
        // The bigger tree of 23 Dec 2026 (`docs/research/runs/big_tree/PLAN.md`).
        let mwi = size("six-mwi");
        assert_eq!(mwi.tree.decision_points(), 19_325_402);
        assert_eq!(mwi.slots(b), 8_250_834_215);
        assert_eq!(mwi.info_sets(b), 3_856_120_284);
        let k10 = [169, 10, 10, 10];
        assert_eq!(
            (mwi.slots(k10), lean.slots(k10)),
            (512_457_595, 160_397_865)
        );
        assert!(TableMenus::by_name("six-nothing").is_none());
    }

    /// S1b step 3(b)'s two menus: `six-lean` with preflop candidates beside its own sizes.
    #[test]
    fn the_step_3b_menus_add_preflop_sizes_to_six_lean() {
        use Action::{Call, Fold, RaiseTo};
        let lean = TableMenus::by_name("six-lean").unwrap();
        let subset = |small: &[Size], big: &[Size]| small.iter().all(|s| big.contains(s));
        for name in ["six-lean-reraises", "six-lean-opens"] {
            let menus = TableMenus::by_name(name).unwrap();
            assert_eq!(menus.validate(), Ok(()));
            // After the flop, and before it from the 4-bet on, the same as six-lean.
            for street in 1..4 {
                assert_eq!(menus.heads_up[street], lean.heads_up[street], "{name}");
                assert_eq!(menus.multiway[street], lean.multiway[street], "{name}");
            }
            assert_eq!(menus.heads_up[0][2..], lean.heads_up[0][2..], "{name}");
            assert_eq!(menus.multiway[0], menus.heads_up[0], "{name}");
            assert_eq!(menus.limp, lean.limp, "{name}");
            // Every six-lean size is still offered.
            for level in 0..2 {
                assert!(subset(&lean.heads_up[0][level], &menus.heads_up[0][level]));
            }
            for (own, new) in lean.opens.iter().zip(&menus.opens) {
                assert_eq!(own.is_some(), new.is_some(), "{name}");
                if let (Some(own), Some(new)) = (own, new) {
                    assert!(subset(own, new), "{name}");
                }
            }
        }
        let reraises = TableMenus::by_name("six-lean-reraises").unwrap();
        let opens = TableMenus::by_name("six-lean-opens").unwrap();
        let actions = |menus: &TableMenus, state: &State| {
            let mut out = Vec::new();
            menus.actions(state, &mut out);
            out
        };
        let root = table_root(6, 100).unwrap();
        // The first to act: six-lean's open, or opens to 2, 2.5 and 5 big blinds.
        assert_eq!(
            actions(&reraises, &root),
            [Fold, RaiseTo(250), RaiseTo(10_000)]
        );
        assert_eq!(
            actions(&opens, &root),
            [
                Fold,
                RaiseTo(200),
                RaiseTo(250),
                RaiseTo(500),
                RaiseTo(10_000)
            ]
        );
        // Facing that open to 2.5, in a pot of 4 big blinds (6.5 after calling): the min
        // re-raise to 4, 3 times, 1.1 pots (2.5 + 7.15) and 2 pots (2.5 + 13), or all in.
        let mut facing = root.clone();
        facing.apply(RaiseTo(250)).unwrap();
        assert_eq!(
            actions(&reraises, &facing),
            [
                Fold,
                Call,
                RaiseTo(400),
                RaiseTo(750),
                RaiseTo(965),
                RaiseTo(1_550),
                RaiseTo(10_000)
            ]
        );
        assert_eq!(
            actions(&opens, &facing),
            [Fold, Call, RaiseTo(750), RaiseTo(10_000)]
        );
        // Folded round to the small blind: complete, or open to 3 (and 2 and 5) big blinds.
        let mut small_blind = root.clone();
        while small_blind.current_player() != Some(small_blind.small_blind_seat()) {
            small_blind.apply(Fold).unwrap();
        }
        assert_eq!(
            actions(&reraises, &small_blind),
            [Fold, Call, RaiseTo(300), RaiseTo(10_000)]
        );
        assert_eq!(
            actions(&opens, &small_blind),
            [
                Fold,
                Call,
                RaiseTo(200),
                RaiseTo(300),
                RaiseTo(500),
                RaiseTo(10_000)
            ]
        );
    }

    #[test]
    fn street_starts_are_counted_once() {
        let root = table_root(3, 12).unwrap();
        let size = count_table(&root, &small_table(Limp::Nobody));
        assert_eq!(size.starts[0][3], 1);
        // Some flops are three-way, some heads-up.
        assert!(size.starts[1][3] > 0 && size.starts[1][2] > 0);
        // Fewer distinct starts than lines that reach them.
        let flop_lines: u128 = size.decisions_by_players[1].iter().sum();
        let flop_starts: u64 = size.starts[1].iter().sum();
        assert!((flop_starts as u128) < flop_lines);
    }
}

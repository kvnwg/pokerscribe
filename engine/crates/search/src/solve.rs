//! Solving one street from its start, with both players' ranges there: the flop
//! depth-limited ([`crate::flop`]), the turn and the river with the subgame crate; and,
//! when [`Settings::preflop`] is on, the rest of the preflop from an off-menu raise
//! ([`crate::preflop`]).

use std::sync::Arc;
use std::time::Instant;

use abstract_game::{Bucketer, Menus, Offers, Size};
use lbr::PublicState;
use nlhe::{Action, Card, Rake, State, Street};

use crate::cards::{blocked, card_mask, combo_cards, subgame_combo, NUM_COMBOS};
use crate::equity::{flop_equity, Equity};
use crate::flop::{self, Leaf, NetSource, Problem, LANES};
pub use crate::leaf::LeafValues;
use crate::leaf::{lane_of, LeafTables, BOTH_LANES, MODICUM_LANES};
use crate::netleaf::LeafNet;
use crate::street::{to_subgame, Extra, Kind, StreetTree};
pub use subgame::Play;

/// How each street is solved.
#[derive(Clone, Debug)]
pub struct Settings {
    /// Exploitability targets (shares of the pot) and iteration caps. There is no time
    /// limit: a solve depends only on the public state, so a match repeats exactly.
    pub flop_target: f64,
    pub flop_iterations: u32,
    pub turn_target: f64,
    pub turn_iterations: u32,
    pub river_target: f64,
    pub river_iterations: u32,
    /// A combo whose weight is under this share of the largest weight in its range is
    /// left out of the solve.
    pub prune: f64,
    /// Threads for a turn solve (subgame) and whether the flop solver and the flop
    /// equity use rayon.
    pub turn_threads: usize,
    pub flop_parallel: bool,
    /// The bets offered on the river inside a turn solve (the river is solved again, with
    /// the blueprint's menu, when it comes).
    pub turn_river_menu: Menus,
    /// Who picks a continuation strategy at the flop's leaves.
    pub leaf_choice: LeafChoice,
    /// The strategy a solve plays, on every street: the average over its iterations or the
    /// last iteration's. The stop is the same either way.
    pub play: Play,
    /// How the leaf tables (the turn's and the preflop's) are held once loaded: as the file
    /// holds them (f32, the default) or rounded to f16 (half the memory). f16 is off until it
    /// is judged (`docs/research/experiments.md`, "Phase 7: the leaf tables' layout and f16").
    pub leaf_values: LeafValues,
    /// Search of the rest of the preflop after an off-menu raise of the opponent (`None`,
    /// the default: the blueprint plays every preflop decision).
    pub preflop: Option<PreflopSettings>,
    /// What values the flop's leaves: the leaf tables (the default) or a value network
    /// (Phase 9). With a network both players' ranges at a leaf decide its value, so no
    /// one picks a continuation and [`Settings::leaf_choice`] has nothing to do there.
    pub leaf_source: LeafSource,
    /// The table's rake in the hand's chips (Phase 10; [`Rake::NONE`], the default, for
    /// none). Every end of the hand after the flop pays it: the flop's folds, all-in calls and
    /// checked-down leaves here, the turn and river through `subgame`, and the leaf tables,
    /// which must be built at the same rake ([`crate::leaf::Header::rake`]). The solves then
    /// report half their NashConv as their exploitability (`subgame::exploit`). The preflop
    /// search and the value networks have no raked values yet: [`Settings::check_rake`]
    /// refuses them with a rake.
    pub rake: Rake,
    /// The update rule of the turn and river solves (`subgame::Method`): Discounted CFR by
    /// default; DCFR+, PCFR+ and PDCFR+ are switches, off until judged (A3(b) of
    /// `docs/research/IDEAS.md`). The flop and preflop solvers keep Discounted CFR.
    pub method: subgame::Method,
    /// How the turn and river solves store their regrets and strategy sums
    /// (`subgame::Precision`): f64 by default; f32 is a switch, off until judged (A3(a)).
    pub precision: subgame::Precision,
    /// A floor on the opponent's range at every search root (ROADMAP 4.1 item 3,
    /// [`crate::floor`]): this share of its range at the street's start mixed back in, by
    /// mass, after the street's actions. After the flop the opponent's range is pruned first
    /// and the solve then takes it whole, the floored combos included (no [`Settings::prune`]
    /// for it). `None` (the default): no floor, every range and solve as before, bit for bit.
    /// A strategy change, off until judged.
    pub range_floor: Option<f64>,
    /// The six-max searcher's blind share (`blind=SHARE`,
    /// `docs/research/runs/search_next/PLAN.md`, repair 2): this share of every opponent's
    /// range at the start of a searched round is a blind guess, every hand alike. The ranges
    /// carried from round to round stay the betting's; only the solves take the mixture, and
    /// take it whole (each range's small weights are cut before the mixing, not after). 0 (the
    /// default): every range and solve as before, bit for bit. A strategy change, off until
    /// judged. Read by [`crate::six`] alone.
    pub blind: f64,
    /// Instead of one fixed share, one that grows with how unlike the file a player acts
    /// ([`crate::grow`], `blind=grow:START:WEIGHT`). `None` (the default): off, bit for bit.
    pub grow: Option<crate::grow::Grow>,
    /// The flop's leaf values are worked out on the spot instead of read from leaf tables
    /// ([`crate::live`], `live=98/16/s60` in a `search6:` name): the solve asks [`Extras::live`]. `None` (the
    /// default): off, bit for bit. A strategy change, off until judged. Read by [`crate::six`] alone.
    pub live: Option<crate::live::How>,
    /// The turn stops at the river card, with leaf values worked out on the spot, instead of going to the end of the
    /// hand (`live-turn=48/16/s60`). `None` (the default): off, bit for bit. A strategy change, off until judged.
    pub live_turn: Option<crate::live::How>,
}

impl Settings {
    /// Reads `stop=X` or `stop=FLOP/TURN`: where the solves of the flop and the turn stop, as shares of the pot
    /// that a perfect opponent could still win ([`Settings::flop_target`], [`Settings::turn_target`]).
    pub fn read_stops(&mut self, value: &str) -> Result<(), String> {
        let bad = || format!("stop={value}: a share of the pot such as 0.004, or two, FLOP/TURN");
        let share = |s: &str| s.parse::<f64>().ok().filter(|&x| x > 0.0 && x < 1.0).ok_or_else(bad);
        let (flop, turn) = value.split_once('/').unwrap_or((value, value));
        (self.flop_target, self.turn_target) = (share(flop)?, share(turn)?);
        Ok(())
    }

    /// A blind share is 0 (none) or a share strictly between 0 and 1.
    pub fn check_blind(&self) -> Result<(), String> {
        if self.blind == 0.0 || (self.blind > 0.0 && self.blind < 1.0) {
            Ok(())
        } else {
            Err(format!("a blind share is at least 0 and under 1, not {}", self.blind))
        }
    }

    /// Whether a blind guess goes into the opponents' ranges: then they come cut already, and
    /// the solves take them whole.
    pub fn guesses(&self) -> bool {
        self.blind > 0.0 || self.grow.is_some()
    }

    /// A range floor, when set, is a share strictly between 0 and 1.
    pub fn check_range_floor(&self) -> Result<(), String> {
        match self.range_floor {
            None => Ok(()),
            Some(f) => crate::floor::check(f),
        }
    }

    /// With a rake, only what has raked values: the turn leaf tables or the checked-down
    /// leaves at the end of the flop, and the blueprint before it. The preflop search
    /// ([`Settings::preflop`]) and value networks at the leaves ([`Settings::leaf_source`])
    /// are refused until their values are raked.
    pub fn check_rake(&self) -> Result<(), String> {
        if self.rake.is_none() {
            return Ok(());
        }
        if !self.rake.is_valid() {
            return Err(format!(
                "the rake {:?} is not a share of the pot",
                self.rake
            ));
        }
        if self.preflop.is_some() {
            return Err(
                "the preflop search has no raked values yet: turn it off with a rake".into(),
            );
        }
        if self.leaf_source != LeafSource::Tables {
            return Err(format!(
                "leaf source {} has no raked values yet: use the leaf tables with a rake",
                self.leaf_source.name()
            ));
        }
        Ok(())
    }

    /// The rake of the turn and river solves and the flop's ends: every hand there saw the
    /// flop, so no flop no drop has nothing to say.
    pub fn postflop_rake(&self) -> subgame::Rake {
        subgame_rake(&self.rake)
    }
}

/// A table's rake as `subgame` takes it, in the same chips, for a hand that saw the flop.
pub fn subgame_rake(rake: &Rake) -> subgame::Rake {
    if rake.is_none() {
        return subgame::Rake::NONE;
    }
    subgame::Rake::new(rake.basis_points, rake.cap.map(|c| c as f64))
}

/// What values the flop's leaves.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum LeafSource {
    /// The leaf tables, with the continuation strategies (Phase 7).
    #[default]
    Tables,
    /// F, a network at the end of the flop: one evaluation a leaf.
    Fnet,
    /// T, a network at the start of the turn, averaged over the turn card (49 evaluations
    /// a leaf): the timed variant.
    Tnet,
}

impl LeafSource {
    pub fn named(name: &str) -> Option<LeafSource> {
        match name {
            "tables" => Some(LeafSource::Tables),
            "fnet" => Some(LeafSource::Fnet),
            "tnet" => Some(LeafSource::Tnet),
            _ => None,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            LeafSource::Tables => "tables",
            LeafSource::Fnet => "fnet",
            LeafSource::Tnet => "tnet",
        }
    }

    /// The kind of network it takes, or `None` for the tables.
    pub fn net_kind(self) -> Option<valuenet::Kind> {
        match self {
            LeafSource::Tables => None,
            LeafSource::Fnet => Some(valuenet::Kind::FlopEnd),
            LeafSource::Tnet => Some(valuenet::Kind::Turn),
        }
    }
}

/// When and how the preflop is searched (see the crate README, "Preflop search").
#[derive(Clone, Debug, PartialEq)]
pub struct PreflopSettings {
    /// An opponent's raise is off the menu when its size, as a share of the pot, is more
    /// than this far from every raise of the menu there, relatively (0.2: more than 20%
    /// from the nearest). Only then is the preflop searched.
    pub trigger: f64,
    /// Exploitability target (share of the pot at the raise) and iteration cap.
    pub target: f64,
    pub iterations: u32,
}

impl Default for PreflopSettings {
    fn default() -> PreflopSettings {
        PreflopSettings {
            trigger: 0.2,
            target: 0.01,
            iterations: 400,
        }
    }
}

/// Who picks a continuation strategy (the blueprint, or biased toward folding, calling or
/// raising) at the flop's leaves.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum LeafChoice {
    /// The searcher's opponent only, as Modicum: 7 lanes of leaf tables are enough.
    #[default]
    Opponent,
    /// Both players, neither seeing the other's pick, as Pluribus: 16 lanes.
    Both,
}

impl LeafChoice {
    pub fn named(name: &str) -> Option<LeafChoice> {
        match name {
            "opponent" => Some(LeafChoice::Opponent),
            "both" => Some(LeafChoice::Both),
            _ => None,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            LeafChoice::Opponent => "opponent",
            LeafChoice::Both => "both",
        }
    }

    /// The fewest lanes a leaf table needs for this choice.
    pub fn lanes(self) -> usize {
        match self {
            LeafChoice::Opponent => MODICUM_LANES,
            LeafChoice::Both => BOTH_LANES,
        }
    }

    /// How many continuations each flop player (0 out of position: heads-up the big blind) picks from.
    pub fn choices(self, searcher: usize) -> [usize; 2] {
        match self {
            LeafChoice::Opponent => {
                let mut c = [1; 2];
                c[1 - searcher] = LANES;
                c
            }
            LeafChoice::Both => [LANES; 2],
        }
    }
}

/// Whether leaf tables have the lanes `choice` needs: 16 serve either choice, 7 only
/// [`LeafChoice::Opponent`].
pub fn check_lanes(lanes: usize, choice: LeafChoice) -> Result<(), String> {
    if lanes < choice.lanes() {
        return Err(format!(
            "the leaf tables have {} lanes; leaf choice \"{}\" needs {}",
            lanes,
            choice.name(),
            choice.lanes()
        ));
    }
    Ok(())
}

/// Whether leaf tables may value the leaves of a search at `rake`: their payoffs must have
/// been built at the same rake (none with none), since a table's shares are net of its rake.
pub fn check_table_rake(header: &crate::leaf::Header, rake: &Rake) -> Result<(), String> {
    let built = header.rake();
    if built == *rake {
        return Ok(());
    }
    let name = |r: &Rake| {
        if r.is_none() {
            "none".to_string()
        } else {
            format!(
                "{} basis points, cap {:?} chips, no flop no drop {}",
                r.basis_points, r.cap, r.no_flop_no_drop
            )
        }
    };
    Err(format!(
        "the leaf tables were built at rake {} and the search's is {}: build them at the \
         search's rake",
        name(&built),
        name(rake)
    ))
}

/// `play` by name: `average` or `final`.
pub fn play_named(name: &str) -> Option<Play> {
    match name {
        "average" => Some(Play::Average),
        "final" => Some(Play::Final),
        _ => None,
    }
}

/// The name of `play`.
pub fn play_name(play: Play) -> &'static str {
    match play {
        Play::Average => "average",
        Play::Final => "final",
    }
}

impl Default for Settings {
    fn default() -> Settings {
        Settings {
            flop_target: 0.01,
            flop_iterations: 400,
            turn_target: 0.02,
            turn_iterations: 300,
            river_target: 0.005,
            river_iterations: 1000,
            prune: 1e-3,
            turn_threads: 1,
            flop_parallel: true,
            turn_river_menu: river_menu_in_turn(),
            leaf_choice: LeafChoice::Opponent,
            play: Play::Average,
            leaf_values: LeafValues::F32,
            preflop: None,
            leaf_source: LeafSource::Tables,
            rake: Rake::NONE,
            method: subgame::Method::DCFR,
            precision: subgame::Precision::F64,
            range_floor: None,
            blind: 0.0,
            grow: None,
            live: None,
            live_turn: None,
        }
    }
}

/// The river inside a turn solve: a bet of three quarters of the pot or all in, and all
/// in over a bet.
pub fn river_menu_in_turn() -> Menus {
    river_menu_named("075").expect("a known menu")
}

/// River menus for turn solves by name: `allin` (check or all in), `075` (three quarters
/// of the pot or all in, then all in), `standard` (the blueprint's).
pub fn river_menu_named(name: &str) -> Option<Menus> {
    let mut m = Menus::standard();
    m.streets[3] = match name {
        "allin" => vec![vec![Size::AllIn]],
        "075" => vec![vec![Size::Pot(0.75), Size::AllIn], vec![Size::AllIn]],
        "standard" => return Some(m),
        _ => return None,
    };
    Some(m)
}

/// A solved street: its tree and the strategy of every decision node.
#[derive(Clone, Debug)]
pub struct StreetSolve {
    pub street: Street,
    pub tree: StreetTree,
    pub extras: Vec<Extra>,
    /// Each player's combos in the solve (lbr indices, sorted): 0 out of position (heads-up
    /// the big blind). Before
    /// the flop, starting-hand classes instead (all 169, in chart order).
    pub combos: [Vec<usize>; 2],
    /// By street-tree node: `[combo][action]` at decision nodes, empty elsewhere.
    pub strategy: Vec<Vec<f32>>,
    /// After the flop, when the last iteration is played ([`Settings::play`]): the average, laid out as `strategy`.
    pub average: Option<Vec<Vec<f32>>>,
    /// What [`Extras::choose`] chose, laid out as `strategy`: the moves that are really made. How hands are read stays the strategy's.
    pub chosen: Option<Vec<Vec<f32>>>,
    pub iterations: u32,
    pub exploitability: f64,
    pub ms: f64,
    /// Nodes of the tree the solver worked on (a turn's includes every river).
    pub solver_nodes: usize,
    /// The solve's work: its iterations times its solver nodes times the live combos of both
    /// players (Phase 7's cost model; [`Bound::work`] caps it).
    pub work: u64,
    /// The work cap cut the solve's iterations below its street's cap ([`Bound::work`]).
    pub work_capped: bool,
    /// The clock guard stopped the solve before its target or its cap ([`Bound::deadline`]).
    pub clock_stopped: bool,
    /// Flop leaves valued from the leaf tables, and checked down (before the flop: flop
    /// starts); and by a value network.
    pub table_leaves: usize,
    pub equity_leaves: usize,
    pub net_leaves: usize,
    /// A flop solve's leaves' reaches at one iteration, when asked for (Phase 9's harvest).
    pub harvest: Option<flop::Harvest>,
    /// Each combo's value at the root for both players (`subgame::exploit::root_values`),
    /// when asked for ([`solve_street_values`]): the turn and the river.
    pub root_values: Option<[Vec<f64>; 2]>,
    /// For each player, by lbr index over the 1,326 combos, each combo's value at the root
    /// of its best response against the other player's solved strategy, in chips as
    /// `root_values` (`subgame::exploit::best_response_root_values_for`): the combos in the
    /// solve and the ones left out of it (weight 0, or pruned) alike, NaN for the combos on
    /// the board. When asked for ([`Extras::best_response`]), on the turn and the river.
    pub best_response: Option<[Vec<f64>; 2]>,
    /// What a best response holding the range [`Extras::best_response_for`] gives wins against
    /// the solved strategy, in chips per deal, free at restricted nodes (L3's passes,
    /// `docs/research/runs/l3/DESIGN.md`, 5.4). When asked for.
    pub best_response_value: Option<f64>,
    /// L3's gift table of the player [`Extras::gifts`] names, by street-tree node: at each
    /// of its decisions, what each action gives away against the solved strategy, in chips
    /// per pair of hands there (`subgame::exploit::gift_table`, [`flop::Solver::gift_table`]);
    /// `None` at the other nodes. When asked for.
    pub gifts: Option<Vec<Option<Vec<f64>>>>,
    /// What the strategies of [`Extras::score`] win against the solved one. When asked for.
    pub scores: Option<Scores>,
}

/// Strategies of one player for the street, to score against the solve ([`Extras::score`];
/// the check of a searcher's play, [`crate::quality`]).
#[derive(Clone, Copy)]
pub struct Score<'a> {
    pub player: usize,
    /// Each strategy's `[combo][action]` rows by street-tree node, laid out as
    /// [`StreetSolve::strategy`] (the other player's nodes are not read).
    pub plays: &'a [Vec<Vec<f32>>],
}

/// What a [`Score`] found, in chips per deal, against the solved strategy of the other player.
#[derive(Clone, Debug, PartialEq)]
pub struct Scores {
    /// The player's best response.
    pub best: f64,
    /// Each strategy on the street, with the best play after it (the river after a turn, the
    /// pick at a flop's leaf). Never above `best`.
    pub plays: Vec<f64>,
}

/// Row `rows` of a [`Score`] at a node, `k` actions a row, each made a distribution.
fn score_rows(rows: &[f32], k: usize) -> Vec<f64> {
    let mut out: Vec<f64> = rows.iter().map(|&x| x.max(0.0) as f64).collect();
    for row in out.chunks_exact_mut(k) {
        let total: f64 = row.iter().sum();
        if total > 0.0 {
            row.iter_mut().for_each(|x| *x /= total);
        } else {
            row.fill(1.0 / k as f64);
        }
    }
    out
}

/// The nodes a [`Score`] of `player` holds, with how many actions each has.
fn score_nodes(tree: &StreetTree, player: usize) -> Vec<(usize, usize)> {
    let nodes = tree.nodes.iter().enumerate();
    nodes
        .filter_map(|(id, n)| match &n.kind {
            Kind::Decision {
                player: p, actions, ..
            } if *p == player => Some((id, actions.len())),
            _ => None,
        })
        .collect()
}

/// Every strategy of a [`Score`] has a row a combo at each of the player's nodes, and none of
/// them is frozen.
fn check_score(
    score: &Score<'_>,
    tree: &StreetTree,
    combos: usize,
    frozen: usize,
) -> Result<(), SolveError> {
    if frozen > 0 {
        return Err(SolveError("a street with frozen decisions can't be scored".into()));
    }
    let nodes = score_nodes(tree, score.player);
    let fits = |play: &Vec<Vec<f32>>| {
        play.len() == tree.nodes.len() && nodes.iter().all(|&(id, k)| play[id].len() == combos * k)
    };
    match score.plays.iter().all(fits) {
        true => Ok(()),
        false => Err(SolveError("a strategy to score does not fit the tree".into())),
    }
}

impl StreetSolve {
    /// Where the combo `combo` (an lbr index) of `player` is in the solve: its position in
    /// the player's list (its class's before the flop), or `None` when it is not in it.
    pub fn position(&self, player: usize, combo: usize) -> Option<usize> {
        let id = if self.street == Street::Preflop {
            abstract_game::preflop_class(combo_cards(combo)) as usize
        } else {
            combo
        };
        self.combos[player].binary_search(&id).ok()
    }

    /// The strategy of the combo at `pos` in `player`'s list at decision node `node`.
    pub fn row(&self, node: usize, pos: usize) -> &[f32] {
        let k = match &self.tree.nodes[node].kind {
            Kind::Decision { actions, .. } => actions.len(),
            _ => panic!("not a decision node"),
        };
        &self.strategy[node][pos * k..(pos + 1) * k]
    }

    /// The moves that are really made with the combo at `pos`: what was chosen ([`Extras::choose`]), or [`StreetSolve::row`].
    pub fn played(&self, node: usize, pos: usize) -> &[f32] {
        let row = self.row(node, pos);
        self.chosen.as_ref().map_or(row, |c| &c[node][pos * row.len()..(pos + 1) * row.len()])
    }
}

/// What a street solve starts from.
pub struct Inputs<'a> {
    /// The real state at the start of the street (made-up cards, real board seen).
    pub start: &'a State,
    /// The board cards face up on this street.
    pub board: &'a [Card],
    /// Each player's weights over the 1,326 combos (0 out of position: heads-up the big
    /// blind; at a table the first of [`crate::street::pot_seats`]).
    pub weights: [&'a [f64]; 2],
    pub extras: Vec<Extra>,
    /// Fixed strategies: the street's actions to a decision node, and `[combo][action]`.
    pub frozen: Vec<(Vec<Action>, Vec<f32>)>,
    /// The player searching (0 out of position): with [`LeafChoice::Opponent`], the other
    /// one picks at the flop's leaves.
    pub searcher: usize,
}

/// The prune for player `p`'s range in a solve: [`Settings::prune`], except the opponent's
/// (not `inputs.searcher`) with a range floor set, which is taken whole: it comes floored,
/// its model's part pruned already ([`crate::floor`]); and with a blind share
/// ([`Settings::blind`]), for the same reason.
pub(crate) fn prune_of(settings: &Settings, inputs: &Inputs<'_>, p: usize) -> f64 {
    if settings.guesses() || (settings.range_floor.is_some() && p != inputs.searcher) {
        0.0
    } else {
        settings.prune
    }
}

/// The combos of a range worth solving: not blocked by the board and at least
/// `prune` of the largest weight. Weights are scaled to a largest of 1.
pub fn live_combos(weights: &[f64], board: u64, prune: f64) -> (Vec<usize>, Vec<f64>) {
    let max = (0..NUM_COMBOS)
        .filter(|&c| !blocked(c, board))
        .map(|c| weights[c])
        .fold(0.0, f64::max);
    if max <= 0.0 {
        return (Vec::new(), Vec::new());
    }
    let (mut combos, mut w) = (Vec::new(), Vec::new());
    for c in 0..NUM_COMBOS {
        if !blocked(c, board) && weights[c] >= prune * max && weights[c] > 0.0 {
            combos.push(c);
            w.push(weights[c] / max);
        }
    }
    (combos, w)
}

/// [`live_combos`], also keeping the combos of `keep` that the board doesn't block, at their
/// weights on the same scale (0 where the range has none). Without `keep`, [`live_combos`].
pub fn live_combos_keeping(
    weights: &[f64],
    board: u64,
    prune: f64,
    keep: Option<&[usize]>,
) -> (Vec<usize>, Vec<f64>) {
    let Some(keep) = keep else {
        return live_combos(weights, board, prune);
    };
    let max = (0..NUM_COMBOS)
        .filter(|&c| !blocked(c, board))
        .map(|c| weights[c])
        .fold(0.0, f64::max);
    if max <= 0.0 {
        return (Vec::new(), Vec::new());
    }
    let mut kept = vec![false; NUM_COMBOS];
    for &c in keep {
        kept[c] = true;
    }
    let (mut combos, mut w) = (Vec::new(), Vec::new());
    for c in 0..NUM_COMBOS {
        let live = weights[c] >= prune * max && weights[c] > 0.0;
        if !blocked(c, board) && (live || kept[c]) {
            combos.push(c);
            w.push(weights[c].max(0.0) / max);
        }
    }
    (combos, w)
}

/// What a flop solve asks of the blueprint whose leaf tables value its leaves: a hand's
/// bucket on the flop (the tables' cells) and the abstract turn start a real state at the end
/// of the flop is read as (the tables' nodes). The heads-up [`blueprint::Blueprint`] is one,
/// and so is a table blueprint (Phase 8b, two-player pots at a table).
pub trait LeafBlueprint: Sync {
    /// The blueprint's bucket for `hole` on `board`.
    fn leaf_bucket(&self, hole: [Card; 2], board: &[Card]) -> u64;
    /// The abstract decision point `public` is read as, or `None` when the abstract game
    /// can't follow the hand.
    fn leaf_node(&self, public: &PublicState<'_>) -> Option<u32>;
    /// Every abstract decision point `public` can be read as, with the probability of each
    /// reading over the mapping's draws of the off-menu raises before it (the preflop
    /// search's leaves, [`solve_preflop`]). By default the one reading [`Self::leaf_node`]
    /// gives, at probability 1.
    fn leaf_nodes_mapped(&self, public: &PublicState<'_>) -> Vec<(u32, f64)> {
        self.leaf_node(public)
            .map(|n| vec![(n, 1.0)])
            .unwrap_or_default()
    }
    /// The key a leaf table indexes decision point `node` by: the node for tables of an
    /// unshared blueprint, its storage group for a shared one (design B's E4a,
    /// [`crate::leaf::Header::groups`]). Every leaf table lookup goes through it, by way of
    /// [`leaf_table_key`] (part 7 of
    /// `docs/research/runs/s1b/blueprint2/INTERFACES.md`).
    fn leaf_key(&self, node: u32) -> u32 {
        node
    }
}

/// The key leaf tables `lt` hold decision point `node` of `bp` under: its
/// [`LeafBlueprint::leaf_key`] (the node itself for tables of an unshared blueprint, its
/// storage group for a shared one's tables, [`crate::leaf::Representative::MedianSpr`]), or
/// the node itself for tables at every member of a shared blueprint's groups
/// ([`crate::leaf::Representative::EveryMember`], `!keyed_by_group()`). Every leaf table
/// lookup goes through it: the flop solve's ([`leaf_table`]), the preflop solve's mapped
/// readings ([`solve_preflop`]) and the value data's
/// ([`crate::valuedata::table_values`]). A table's values are shares of the pot, read at
/// the member's own pot, so one table serves every member of its group. The tables must
/// agree with the blueprint on storage ([`check_storage`]), which every reader checks before
/// its first lookup; with storage agreed, a key with no table can only be a leaf the plan
/// left out.
#[inline]
pub fn leaf_table_key<L: LeafBlueprint + ?Sized>(bp: &L, lt: &LeafTables, node: u32) -> u32 {
    match &lt.header.groups {
        Some(g) if !g.keyed_by_group() => node,
        _ => bp.leaf_key(node),
    }
}

/// Whether leaf tables with `header` may be read for a blueprint with group map `groups`
/// (`None` or the identity: unshared) and cells `cells`: storage agreed both ways
/// ([`crate::leaf::check_groups`]: tables keyed by group only for the blueprint whose groups
/// they record, and a blueprint with shared storage only with tables that record its groups)
/// and the cells the tables were built with ([`crate::cells::check_cells`]: exactly those,
/// or none for tables built on the blueprint's own flop buckets). Every reader of leaf
/// tables calls it before its first lookup: [`crate::six::Search6::new`],
/// [`crate::table_preflop::TablePreflop::new`], the loaders (`crate::agent`'s and
/// [`crate::six::Search6::open_with_cells`], before the tables load),
/// [`crate::agent::SearchAgent::new`] (a heads-up blueprint has neither groups nor cells) and
/// the value data.
pub fn check_storage(
    header: &crate::leaf::Header,
    groups: Option<&abstract_game::GroupMap>,
    cells: Option<&crate::cells::Cells>,
) -> Result<(), String> {
    crate::leaf::check_groups(header, groups)?;
    crate::cells::check_cells(header, cells)
}

impl<B: Bucketer + Sync> LeafBlueprint for blueprint::Blueprint<B> {
    fn leaf_bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.game().bucketer().bucket(hole, board)
    }
    fn leaf_node(&self, public: &PublicState<'_>) -> Option<u32> {
        self.decision_point(public)
    }
    fn leaf_nodes_mapped(&self, public: &PublicState<'_>) -> Vec<(u32, f64)> {
        self.decision_points_mapped(public)
    }
}

impl<B: Bucketer + Sync> LeafBlueprint for blueprint::TableBlueprint<B> {
    fn leaf_bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        self.game().bucketer().bucket(hole, board)
    }
    fn leaf_node(&self, public: &PublicState<'_>) -> Option<u32> {
        self.decision_point(public)
    }
    fn leaf_nodes_mapped(&self, public: &PublicState<'_>) -> Vec<(u32, f64)> {
        self.decision_points_mapped(public)
    }
    fn leaf_key(&self, node: u32) -> u32 {
        self.group_of(node)
    }
}

/// Why a street could not be solved.
#[derive(Clone, Debug)]
pub struct SolveError(pub String);

impl SolveError {
    /// A solve its [`Bound`] wouldn't let reach its minimum iterations: not played.
    pub fn bound() -> SolveError {
        SolveError(BOUND.into())
    }

    /// Whether this is [`SolveError::bound`].
    pub fn is_bound(&self) -> bool {
        self.0 == BOUND
    }
}

const BOUND: &str = "the bound allows fewer than the solve's minimum iterations";

/// A bound on one flop, turn or river solve: Kevin's 10 s limit (Phase 8b's plan, 2.3). The
/// default bounds nothing, and the solve is the one it always was.
#[derive(Clone, Copy, Debug, Default)]
pub struct Bound {
    /// The most work the solve may do: its iterations times its solver nodes times the live
    /// combos of both players (Phase 7's cost model; the exploitability checks are not
    /// counted, and a calibration's time per unit of work includes them). Turned into an
    /// iteration cap before the solve starts, so a capped solve still depends only on its
    /// inputs.
    pub work: Option<u64>,
    /// A clock guard: no iteration starts that, by the mean so far, wouldn't leave room for
    /// one more and the last check before this instant. A solve it stops depends on the
    /// machine and its load; matches leave it off.
    pub deadline: Option<Instant>,
    /// The fewest iterations a bounded solve must reach to be played (0: any). A work cap
    /// that allows fewer, or a clock that stops it with fewer, makes the solve
    /// [`SolveError::bound`]. A solve that reaches its exploitability target sooner is
    /// played.
    pub min_iterations: u32,
}

impl Bound {
    /// The iterations a solve of `unit` work an iteration may run, of `iterations` (its
    /// street's cap), and whether the work cap cut them; [`SolveError::bound`] below the
    /// minimum or with the deadline already past.
    pub fn iterations(&self, unit: u64, iterations: u32) -> Result<(u32, bool), SolveError> {
        if self.deadline.is_some_and(|d| Instant::now() >= d) {
            return Err(SolveError::bound());
        }
        let Some(work) = self.work else {
            return Ok((iterations, false));
        };
        let allowed = work / unit.max(1);
        if allowed < self.min_iterations.max(1) as u64 {
            return Err(SolveError::bound());
        }
        match u32::try_from(allowed) {
            Ok(a) if a < iterations => Ok((a, true)),
            _ => Ok((iterations, false)),
        }
    }

    /// The deadline as the milliseconds left from now (`subgame`'s budget).
    fn ms_left(&self) -> Option<f64> {
        self.deadline
            .map(|d| d.saturating_duration_since(Instant::now()).as_secs_f64() * 1000.0)
    }
}

/// Cached flop equity, keyed by the caller.
pub type EquityCache<'a> = &'a dyn Fn(&[Card], [&[usize]; 2]) -> Arc<Equity>;

/// Solves the street `inputs.start` is at the start of: a pot of two, heads-up or at a table
/// ([`crate::street::pot_seats`]), with `menus` at every decision (a heads-up [`Menus`] or a
/// table blueprint's `TableMenus`).
pub fn solve_street<P: LeafBlueprint + ?Sized>(
    bp: &P,
    leaf: Option<&LeafTables>,
    menus: &dyn Offers,
    settings: &Settings,
    inputs: &Inputs<'_>,
    equity: Option<EquityCache<'_>>,
) -> Result<StreetSolve, SolveError> {
    solve_street_with(bp, leaf, &Extras::default(), menus, settings, inputs, equity)
}

/// What a street solve may take besides the leaf tables: a value network for the flop's
/// leaves ([`Settings::leaf_source`] `fnet` or `tnet`), the harvest's seed (a flop solve
/// then keeps its leaves' reaches at one iteration, [`StreetSolve::harvest`]), and whether
/// to work out each combo's value at the root of a turn or river solve, and the
/// best-response values of the combos left out of it ([`StreetSolve::best_response`]).
///
/// And L3's (`docs/research/runs/l3/DESIGN.md`, 5.3 and 5.4): restricted nodes, combos kept
/// in the solve whatever the prune, a best response's value for a given range, and a
/// player's gift table. Left at their defaults, the solve is the one it always was.
#[derive(Default)]
pub struct Extras<'a> {
    pub net: Option<&'a dyn LeafNet>,
    pub harvest: Option<u64>,
    pub root_values: bool,
    pub best_response: bool,
    /// The bound on the flop, turn or river solve ([`Bound`]; none by default).
    pub bound: Bound,
    /// Asked at every decision node of the street's tree, with the node and the combos of
    /// the player to act in the solve (lbr indices, sorted): a restriction there, `(p,
    /// [combo][action] rows)` (`subgame::Game::restrict`, [`flop::Problem::restrict`]), or
    /// `None` to leave it free. p = 0 leaves it free too. A frozen node can't be restricted.
    pub restrict: Option<&'a Restrict<'a>>,
    /// A player who plays on from the street's ends as the blueprint does, or as other files do, with some chance, instead of picking his way
    /// ([`flop::Problem::plays_on`]). The flop and the turn.
    pub ends: Option<Ends<'a>>,
    /// The other player is one of several files for the whole round, with some chance ([`Beside`]). The flop and the turn, with leaves worked out on the spot; instead of the two above.
    pub beside: Option<Beside<'a>>,
    /// Moves that hands don't have while the solve runs ([`Bar`], `subgame::Game::bar`, [`flop::Problem::bar`]). A frozen node can't be barred.
    pub bar: Option<&'a Bar<'a>>,
    /// For each player, combos kept in the solve besides its live ones ([`live_combos_keeping`]).
    pub keep: [Option<&'a [usize]>; 2],
    /// A player and its weights over the 1,326 combos: the value of a best response holding
    /// that range's live combos ([`live_combos`] with the solve's prune for the player)
    /// against the solved strategy ([`StreetSolve::best_response_value`]). Every one of those
    /// combos must be in the solve ([`Extras::keep`]). Flop, turn and river.
    pub best_response_for: Option<(usize, &'a [f64])>,
    /// A player and a floor: its gift table against the solved strategy
    /// ([`StreetSolve::gifts`]). Flop, turn and river.
    pub gifts: Option<(usize, f64)>,
    /// Strategies to score against the solved one ([`StreetSolve::scores`]). Flop, turn and
    /// river.
    pub score: Option<Score<'a>>,
    /// The safeguard of a guessed range ([`Safe`]). The river only.
    pub safe: Option<Safe<'a>>,
    /// The river is played near the plain file ([`crate::anchor`]). The river only, and nothing else of these beside it but the bound.
    pub anchor: Option<crate::anchor::Anchor<'a>>,
    /// Which of the moves that it mixes the searcher really makes ([`Choose`]): the river, and the flop and the turn with leaves. The strategy itself stays as it is, [`StreetSolve::chosen`] stands
    /// beside it.
    pub choose: Option<Choose<'a>>,
    /// What works the flop's leaf values out when [`Settings::live`] asks for it. The flop only.
    pub live: Option<&'a dyn crate::live::LeafWorker>,
}

/// Who plays on from the ends of a street without a pick, and with what chance ([`Extras::ends`]). By the blueprint alone, or with `files` by it and by them.
#[derive(Clone, Copy)]
pub struct Ends<'a> {
    pub player: usize,
    pub chance: f64,
    /// The other files ([`crate::live::GoesOn`], up to four), and by end and hand how likely he is the blueprint or one of them: `[combo][`[`flop::WAYS`]`]`, the
    /// blueprint first and the files after the blueprint's own four ways. With them that player picks among all these ways where he picks; the other one has the ways that he has without.
    pub files: Option<(&'a [&'a dyn crate::live::GoesOn], &'a ByEnd<'a>)>,
}

/// Somebody who is with the chance `chance` one of several files for the whole round, our own or one of `files` ([`flop::Beside`], `lean-ends=hand` in `crate::lean`): each brings its own hands, plays
/// the round and goes on from its ends as it does, and with the rest of the chance he is free. What he pays is worked out for every hand of ours by itself ([`crate::live::LeafWorker::values_by_hand`]).
#[derive(Clone, Copy)]
pub struct Beside<'a> {
    pub player: usize,
    pub chance: f64,
    /// The files beside our own.
    pub files: &'a [&'a dyn crate::live::GoesOn],
    /// By file (our own first), node of the street's tree and combo of his in the solve: how often he gets there with it as that file, on any one scale for all.
    pub there: &'a There<'a>,
}

/// See [`Beside::there`]: asked with the tree and his combos in the solve.
pub type There<'a> = dyn Fn(&StreetTree, &[usize]) -> Vec<Vec<Vec<f64>>> + Sync + 'a;

/// Of the moves that a solve mixes with a hand, the one that wins the most if the other player is surely who [`Extras::restrict`] says, and not only now and then: he plays those rows at all his
/// decisions, goes on from the ends as [`Extras::ends`] says (without it as the blueprint does), and holds `hands`. The mixed moves are about equally good against the solve, so choosing among them costs next to
/// nothing there (`docs/research/runs/lean_on_several/EQUALS.md`). Worked out in the game of the solve itself, with every hand at once and without dice; from the choice on the player goes on choosing so.
#[derive(Clone, Copy)]
pub struct Choose<'a> {
    pub player: usize,
    /// Only moves that the solve makes at least so often with the hand.
    pub least: f64,
    /// Whether it may be a move that puts everything in.
    pub all_in: bool,
    /// What the other player holds if he is surely that one: a weight for each of the 1,326 combos.
    pub hands: &'a [f64],
}

/// Asked at an end of the street's tree, with the node and the player's combos in the solve.
pub type ByEnd<'a> = dyn Fn(&StreetTree, usize, &[usize]) -> Vec<f64> + Sync + 'a;

/// The safeguard of a guessed range (`crate::over`, `safe=SHARE`): beside the range the solve is given for the other player, this
/// share of all its hands is any hand, every one alike, and each of those may walk away at the start with the most it could win
/// against the searcher's plain file (`subgame::door`). Its range is then taken whole, hands of weight 0 too.
#[derive(Clone, Copy)]
pub struct Safe<'a> {
    pub share: f64,
    /// The plain file's play at a decision node of the searcher: `[combo][action]` rows for these combos.
    pub file: &'a FileRows<'a>,
}

/// [`Safe::file`]: the street's tree, a decision node's id and the combos of the player to act there.
pub type FileRows<'a> = dyn Fn(&StreetTree, usize, &[usize]) -> Vec<f64> + Sync + 'a;

/// The door of a safeguarded solve: the share's mass over the other player's combos, and what each could win against the file.
fn door(game: &subgame::Game, ids: &[usize], tree: &StreetTree, combos: &[Vec<usize>; 2], me: usize, safe: &Safe<'_>) -> subgame::Door {
    let them = 1 - me;
    let mut rows: Vec<Vec<f64>> = vec![Vec::new(); game.tree.nodes.len()];
    for (id, node) in tree.nodes.iter().enumerate() {
        if matches!(&node.kind, Kind::Decision { player, .. } if *player == me) {
            rows[ids[id]] = (safe.file)(tree, id, &combos[me]);
        }
    }
    let plain = subgame::Strategy { probs: rows };
    let value = subgame::exploit::best_response_root_values(game, &plain, them, false);
    let range: f64 = game.weights[them].iter().sum();
    let mass = safe.share / (1.0 - safe.share) * range / combos[them].len() as f64;
    subgame::Door { player: them, mass: vec![mass; combos[them].len()], value }
}

/// L3's restriction callback ([`Extras::restrict`]): the street's tree, a decision node's id
/// and the combos of the player to act there.
pub type Restrict<'a> = dyn Fn(&StreetTree, usize, &[usize]) -> Option<(f64, Vec<f64>)> + Sync + 'a;

/// The moves that hands don't have at a node: `[combo][action]` rows, true for a move that is barred. `None`: all moves are there.
pub type Bar<'a> = dyn Fn(&StreetTree, usize, &[usize]) -> Option<Vec<bool>> + 'a;

/// A restriction from [`Extras::restrict`] fits its node: a decision that isn't frozen, p in
/// [0, 1], a row per combo of the player to act, each a distribution.
fn check_restriction(
    tree: &StreetTree,
    id: usize,
    p: f64,
    rows: &[f64],
    combos: &[Vec<usize>; 2],
    frozen: bool,
) -> Result<(), SolveError> {
    let Kind::Decision {
        player, actions, ..
    } = &tree.nodes[id].kind
    else {
        return Err(SolveError("only a decision node can be restricted".into()));
    };
    let k = actions.len();
    let fits = (0.0..=1.0).contains(&p)
        && rows.len() == combos[*player].len() * k
        && rows.chunks_exact(k).all(|r| {
            r.iter().all(|&x| x >= 0.0) && (r.iter().sum::<f64>() - 1.0).abs() < 1e-6
        });
    if !fits {
        return Err(SolveError(format!("a restriction does not fit node {id}")));
    }
    if frozen && p > 0.0 {
        return Err(SolveError(format!("node {id} is frozen: it can't be restricted")));
    }
    Ok(())
}

/// The weights of the best response [`Extras::best_response_for`] asks for, over the solve's
/// combos of its player: the range's live combos at their scaled weights, 0 for the others.
fn best_response_weights(
    settings: &Settings,
    inputs: &Inputs<'_>,
    extras: &Extras<'_>,
    combos: &[Vec<usize>; 2],
) -> Result<Option<(usize, Vec<f64>)>, SolveError> {
    let Some((player, weights)) = extras.best_response_for else {
        return Ok(None);
    };
    let mask = card_mask(inputs.board);
    let (live, w) = live_combos(weights, mask, prune_of(settings, inputs, player));
    if live.is_empty() {
        return Err(SolveError("the best response's range is empty".into()));
    }
    let mut out = vec![0.0; combos[player].len()];
    for (c, x) in live.iter().zip(&w) {
        match combos[player].binary_search(c) {
            Ok(i) => out[i] = *x,
            Err(_) => {
                return Err(SolveError(
                    "the best response's range has combos the solve left out".into(),
                ))
            }
        }
    }
    Ok(Some((player, out)))
}

/// [`solve_street`] with [`Extras`].
pub fn solve_street_with<P: LeafBlueprint + ?Sized>(
    bp: &P,
    leaf: Option<&LeafTables>,
    extras: &Extras<'_>,
    menus: &dyn Offers,
    settings: &Settings,
    inputs: &Inputs<'_>,
    equity: Option<EquityCache<'_>>,
) -> Result<StreetSolve, SolveError> {
    settings.check_rake().map_err(SolveError)?;
    let street = inputs.start.street();
    if street == Street::River || street == Street::Turn && settings.live_turn.is_none() {
        return solve_late_street(menus, settings, inputs, extras);
    }
    let t0 = Instant::now();
    let mask = card_mask(inputs.board);
    let (c0, w0) = live_combos_keeping(
        inputs.weights[0],
        mask,
        prune_of(settings, inputs, 0),
        extras.keep[0],
    );
    let (c1, w1) = live_combos_keeping(
        inputs.weights[1],
        mask,
        prune_of(settings, inputs, 1),
        extras.keep[1],
    );
    if c0.is_empty() || c1.is_empty() {
        return Err(SolveError("a range is empty".into()));
    }
    let tree = StreetTree::build(inputs.start, menus, &inputs.extras);
    let mut frozen_ids = Vec::new();
    for (path, probs) in &inputs.frozen {
        let id = tree
            .walk(path)
            .map_err(|_| SolveError("a frozen decision is not in the tree".into()))?;
        frozen_ids.push((id, probs));
    }
    let combos = [c0, c1];
    let weights = [w0, w1];
    let mut out = StreetSolve {
        street,
        tree,
        extras: inputs.extras.clone(),
        combos,
        strategy: Vec::new(),
        average: None,
        iterations: 0,
        exploitability: 0.0,
        ms: 0.0,
        solver_nodes: 0,
        work: 0,
        work_capped: false,
        clock_stopped: false,
        table_leaves: 0,
        equity_leaves: 0,
        net_leaves: 0,
        harvest: None,
        root_values: None,
        best_response: None,
        best_response_value: None,
        chosen: None,
        gifts: None,
        scores: None,
    };
    match street {
        Street::Flop | Street::Turn => solve_flop(
            bp,
            leaf,
            extras,
            settings,
            inputs,
            &weights,
            &frozen_ids,
            equity,
            &mut out,
        )?,
        Street::River => unreachable!("solved above"),
        Street::Preflop => {
            return Err(SolveError(
                "the preflop is solved from a raise, with solve_preflop".into(),
            ))
        }
    }
    out.ms = t0.elapsed().as_secs_f64() * 1000.0;
    Ok(out)
}

fn check_frozen(
    tree: &StreetTree,
    id: usize,
    probs: &[f32],
    combos: &[Vec<usize>; 2],
) -> Result<(), SolveError> {
    match &tree.nodes[id].kind {
        Kind::Decision {
            player, actions, ..
        } if probs.len() == combos[*player].len() * actions.len() => Ok(()),
        _ => Err(SolveError("a frozen strategy does not fit its node".into())),
    }
}

fn solve_late(
    settings: &Settings,
    inputs: &Inputs<'_>,
    weights: &[Vec<f64>; 2],
    frozen: &[(usize, &Vec<f32>)],
    extras: &Extras<'_>,
    out: &mut StreetSolve,
) -> Result<(), SolveError> {
    let tree = &out.tree;
    let (mut target, iterations, threads) = match out.street {
        Street::Turn => (
            settings.turn_target,
            settings.turn_iterations,
            settings.turn_threads,
        ),
        _ => (settings.river_target, settings.river_iterations, 1),
    };
    let rivers: Vec<Option<StreetTree>> = if out.street == Street::Turn {
        tree.nodes
            .iter()
            .map(|n| match n.kind {
                Kind::End => Some(StreetTree::build(&n.state, &settings.turn_river_menu, &[])),
                _ => None,
            })
            .collect()
    } else {
        Vec::new()
    };
    let converted = to_subgame(tree, &rivers, inputs.board);
    let start = inputs.start;
    let seats = tree.seats;
    let spot = subgame::Spot {
        id: "search".into(),
        street: if out.street == Street::Turn {
            subgame::Street::Turn
        } else {
            subgame::Street::River
        },
        board: inputs
            .board
            .iter()
            .map(|&c| crate::cards::eval_card(c))
            .collect(),
        pot: start.pot() as f64,
        stacks: [
            start.stacks()[seats[0]] as f64,
            start.stacks()[seats[1]] as f64,
        ],
        max_raises: 0,
        sizes: std::array::from_fn(|_| subgame::spot::BetSizes {
            bets: Vec::new(),
            raises: Vec::new(),
            allin: false,
        }),
        river_sizes: None,
        ranges: [0, 1].map(|p| {
            out.combos[p]
                .iter()
                .zip(&weights[p])
                .map(|(&c, &w)| (subgame_combo(c), w))
                .collect()
        }),
        expected: Vec::new(),
        sha256: String::new(),
    };
    let mut game = subgame::Game::with_tree(spot, converted.tree)
        .map_err(|e| SolveError(e.0))?
        .with_rake(settings.postflop_rake());
    for &(id, probs) in frozen {
        check_frozen(tree, id, probs, &out.combos)?;
        game.freeze(converted.ids[id], probs.iter().map(|&p| p as f64).collect());
    }
    if let Some(restrict) = extras.restrict {
        for (id, node) in tree.nodes.iter().enumerate() {
            let Kind::Decision { player, .. } = &node.kind else {
                continue;
            };
            if let Some((p, rows)) = restrict(tree, id, &out.combos[*player]) {
                let is_frozen = frozen.iter().any(|&(f, _)| f == id);
                check_restriction(tree, id, p, &rows, &out.combos, is_frozen)?;
                if p > 0.0 {
                    game.restrict(converted.ids[id], p, rows);
                }
            }
        }
    }
    if let Some(bar) = extras.bar {
        for (id, node) in tree.nodes.iter().enumerate() {
            let Kind::Decision { player, .. } = &node.kind else { continue };
            if frozen.iter().any(|&(f, _)| f == id) {
                continue;
            }
            if let Some(rows) = bar(tree, id, &out.combos[*player]) {
                game.bar(converted.ids[id], rows);
            }
        }
    }
    if let Some(safe) = &extras.safe {
        if out.street != Street::River {
            return Err(SolveError("the safeguard is for the river".into()));
        }
        let door = door(&game, &converted.ids, tree, &out.combos, inputs.searcher, safe);
        // The guessed hands are only a part of all, and the solve is to be as close for them as without a door.
        target *= 1.0 - safe.share;
        game = game.with_door(door).map_err(|e| SolveError(e.0))?;
    }
    let unit = game.tree.nodes.len() as u64 * (out.combos[0].len() + out.combos[1].len()) as u64;
    let (iterations, capped) = extras.bound.iterations(unit, iterations)?;
    if let Some(anchor) = &extras.anchor {
        if out.street != Street::River || extras.safe.is_some() || extras.restrict.is_some() || !settings.rake.is_none() {
            return Err(SolveError("play near the file is for the river, without a safeguard, a restriction or a rake".into()));
        }
        let played = crate::anchor::play(&game, &converted.ids, tree, &out.combos, inputs.searcher, anchor, iterations, target);
        out.strategy = (0..tree.nodes.len())
            .map(|id| match tree.nodes[id].kind {
                Kind::Decision { .. } => played.strategy.probs[converted.ids[id]].iter().map(|&p| p as f32).collect(),
                _ => Vec::new(),
            })
            .collect();
        (out.iterations, out.exploitability) = (played.iterations, played.gap);
        out.solver_nodes = game.tree.nodes.len();
        (out.work, out.work_capped) = (played.iterations as u64 * unit, capped);
        return Ok(());
    }
    let solution = subgame::solve_as(
        &game,
        &subgame::SolveConfig {
            target_exploitability: target,
            max_iterations: Some(iterations),
            time_ms: extras.bound.ms_left(),
            threads,
            method: settings.method,
            precision: settings.precision,
        },
        settings.play,
    );
    let stopped =
        extras.bound.deadline.is_some() && solution.iterations < iterations && !solution.converged;
    if stopped && solution.iterations < extras.bound.min_iterations {
        return Err(SolveError::bound());
    }
    out.work = solution.iterations as u64 * unit;
    out.work_capped = capped;
    out.clock_stopped = stopped;
    let rows = |of: &subgame::Strategy| -> Vec<Vec<f32>> {
        tree.nodes
            .iter()
            .enumerate()
            .map(|(id, n)| match n.kind {
                Kind::Decision { .. } => of.probs[converted.ids[id]].iter().map(|&p| p as f32).collect(),
                _ => Vec::new(),
            })
            .collect()
    };
    out.strategy = rows(&solution.strategy);
    out.average = solution.average.as_ref().map(rows);
    out.iterations = solution.iterations;
    out.exploitability = solution.exploitability;
    out.solver_nodes = game.tree.nodes.len();
    if let Some(choose) = &extras.choose {
        if out.street != Street::River || extras.safe.is_some() {
            return Err(SolveError("a choice among the mixed moves is for the river, without the safeguard, or for a street with leaves".into()));
        }
        // He is surely the one whose rows he is held to, with the hands of that one.
        let (him, mut sigma) = (1 - choose.player, solution.strategy.clone());
        for &id in &converted.ids {
            if let Some((_, fixed)) = game.restricted_at(id).filter(|_| game.tree.nodes[id].player() == Some(him)) {
                sigma.probs[id] = fixed.to_vec();
            }
        }
        let hands: Vec<f64> = out.combos[him].iter().map(|&c| choose.hands[c]).collect();
        let (ours, mut may) = (may_take(tree, choose, |id| frozen.iter().any(|f| f.0 == id)), vec![Vec::new(); game.tree.nodes.len()]);
        ours.into_iter().enumerate().filter(|x| !x.1.is_empty()).for_each(|(id, x)| may[converted.ids[id]] = x);
        let took = subgame::exploit::choose(&game, &sigma, choose.player, &hands, &may, choose.least);
        let by_node: Vec<_> = (0..tree.nodes.len()).map(|id| if matches!(tree.nodes[id].kind, Kind::Decision { .. }) { took[converted.ids[id]].clone() } else { Vec::new() }).collect();
        out.chosen = Some(made(out.strategy.clone(), &by_node));
    }
    if extras.root_values {
        out.root_values = Some([0, 1].map(|p| {
            subgame::exploit::root_values(&game, &solution.strategy, p, threads > 1)
        }));
    }
    if extras.best_response {
        let mask = card_mask(inputs.board);
        let mut best = [vec![f64::NAN; NUM_COMBOS], vec![f64::NAN; NUM_COMBOS]];
        for (p, b) in best.iter_mut().enumerate() {
            let left: Vec<usize> = (0..NUM_COMBOS)
                .filter(|&c| !blocked(c, mask) && out.combos[p].binary_search(&c).is_err())
                .collect();
            // The solved combos stay at their weights and the left-out ones come after them
            // at 0: the other player's reach, and so every value, is the solve's.
            let range = game.spot.ranges[p]
                .iter()
                .copied()
                .chain(left.iter().map(|&c| (subgame_combo(c), 0.0)))
                .collect();
            let v = subgame::exploit::best_response_root_values_for(
                &game,
                &solution.strategy,
                p,
                range,
                threads > 1,
            )
            .map_err(|e| SolveError(e.0))?;
            for (&c, &x) in out.combos[p].iter().chain(&left).zip(&v) {
                b[c] = x;
            }
        }
        out.best_response = Some(best);
    }
    if let Some((j, floor)) = extras.gifts {
        let table = subgame::exploit::gift_table(&game, &solution.strategy, j, floor);
        out.gifts = Some(
            tree.nodes
                .iter()
                .enumerate()
                .map(|(id, n)| match n.kind {
                    Kind::Decision { .. } => table[converted.ids[id]].clone(),
                    _ => None,
                })
                .collect(),
        );
    }
    if let Some(score) = extras.score {
        check_score(&score, tree, out.combos[score.player].len(), frozen.len())?;
        let (p, probs) = (score.player, &solution.strategy);
        let nodes = score_nodes(tree, p);
        let mut held = game.clone();
        let plays = score.plays.iter().map(|play| {
            for &(id, k) in &nodes {
                held.restrict(converted.ids[id], 1.0, score_rows(&play[id], k));
            }
            subgame::exploit::restricted_best_response_value(&held, probs, p, threads > 1)
        });
        let plays = plays.collect();
        out.scores = Some(Scores {
            best: subgame::exploit::best_response_value(&game, probs, p, threads > 1),
            plays,
        });
    }
    if let Some((j, w)) = best_response_weights(settings, inputs, extras, &out.combos)? {
        let range = out.combos[j]
            .iter()
            .zip(&w)
            .map(|(&c, &x)| (subgame_combo(c), x))
            .collect();
        let v = subgame::exploit::best_response_value_for(
            &game,
            &solution.strategy,
            j,
            range,
            threads > 1,
        )
        .map_err(|e| SolveError(e.0))?;
        out.best_response_value = Some(v);
    }
    Ok(())
}

/// A flop leaf's table ([`Leaf::Table`]) from the leaf tables' table `d` (a decision
/// point's [`leaf_table_key`]): for each pair of local buckets (`global[p][local]`, each
/// player's flop buckets, or cells; 0 the big blind, out of position on the flop) and each
/// pair of picks (`c0` of the big blind, `c1` of the small blind, pair
/// `c0 * choices[1] + c1`), the big blind's pot share, read a cell (all its lanes) at a time.
/// `None` when `d` has no table.
pub fn leaf_table(
    lt: &LeafTables,
    d: u32,
    global: &[Vec<u64>; 2],
    choices: [usize; 2],
) -> Option<Vec<f32>> {
    let t = lt.node(d)?;
    let lanes = lt.header.lanes;
    let pairs: Vec<usize> = (0..choices[0])
        .flat_map(|c0| (0..choices[1]).map(move |c1| (c0, c1)))
        .map(|(c0, c1)| lane_of(lanes, c1, c0).expect("the lanes the choices need"))
        .collect();
    let mut cell = vec![0f32; lanes];
    let mut q = Vec::with_capacity(global[0].len() * global[1].len() * pairs.len());
    for &go in &global[0] {
        for &gi in &global[1] {
            t.cell(go as usize, gi as usize, &mut cell);
            q.extend(pairs.iter().map(|&lane| cell[lane]));
        }
    }
    Some(q)
}

/// The in-position player's pot shares at table `d` (a decision point's
/// [`leaf_table_key`]) of raked tables, laid out as [`leaf_table`]: 1 less the
/// out-of-position player's share and the rake's. `None` when `d` has no table or the tables
/// are unraked.
pub fn leaf_table_ip(
    lt: &LeafTables,
    d: u32,
    global: &[Vec<u64>; 2],
    choices: [usize; 2],
) -> Option<Vec<f32>> {
    let t = lt.node(d)?;
    let r = lt.node_rake(d)?;
    let lanes = lt.header.lanes;
    let pairs: Vec<usize> = (0..choices[0])
        .flat_map(|c0| (0..choices[1]).map(move |c1| (c0, c1)))
        .map(|(c0, c1)| lane_of(lanes, c1, c0).expect("the lanes the choices need"))
        .collect();
    let (mut cell, mut rake) = (vec![0f32; lanes], vec![0f32; lanes]);
    let mut q = Vec::with_capacity(global[0].len() * global[1].len() * pairs.len());
    for &go in &global[0] {
        for &gi in &global[1] {
            t.cell(go as usize, gi as usize, &mut cell);
            r.cell(go as usize, gi as usize, &mut rake);
            q.extend(pairs.iter().map(|&lane| 1.0 - cell[lane] - rake[lane]));
        }
    }
    Some(q)
}

#[allow(clippy::too_many_arguments)]
fn solve_flop<P: LeafBlueprint + ?Sized>(
    bp: &P,
    leaf: Option<&LeafTables>,
    extras: &Extras<'_>,
    settings: &Settings,
    inputs: &Inputs<'_>,
    weights: &[Vec<f64>; 2],
    frozen: &[(usize, &Vec<f32>)],
    equity: Option<EquityCache<'_>>,
    out: &mut StreetSolve,
) -> Result<(), SolveError> {
    let tree = &out.tree;
    let flop = inputs.board;
    let eq = match equity {
        Some(f) => f(flop, [&out.combos[0], &out.combos[1]]),
        None => Arc::new(match flop.len() {
            4 => crate::equity::turn_equity(flop, [&out.combos[0], &out.combos[1]]),
            _ => flop_equity(flop, [&out.combos[0], &out.combos[1]]),
        }),
    };
    // Local flop buckets per player.
    let mut global: [Vec<u64>; 2] = [Vec::new(), Vec::new()];
    let mut buckets: [Vec<u32>; 2] = [Vec::new(), Vec::new()];
    for p in 0..2 {
        let mut seen: Vec<u64> = Vec::new();
        for &c in &out.combos[p] {
            let g = bp.leaf_bucket(combo_cards(c), flop);
            let local = match seen.iter().position(|&x| x == g) {
                Some(i) => i,
                None => {
                    seen.push(g);
                    seen.len() - 1
                }
            };
            buckets[p].push(local as u32);
        }
        global[p] = seen;
    }
    let mut num_buckets = [global[0].len(), global[1].len()];
    let by_net = settings.leaf_source != LeafSource::Tables;
    let net = match (by_net, extras.net) {
        (false, _) => None,
        (true, Some(n)) if n.board_cards() == flop.len() => Some(NetSource {
            net: n,
            board: flop.to_vec(),
            behind: {
                let s = inputs.start.stacks();
                s[tree.seats[0]].min(s[tree.seats[1]]) as f64
            },
        }),
        (true, Some(n)) => {
            return Err(SolveError(format!(
                "the value network values leaves with {} board cards, not the flop's",
                n.board_cards()
            )))
        }
        (true, None) => {
            return Err(SolveError(format!(
                "leaf source {} needs a value network",
                settings.leaf_source.name()
            )))
        }
    };
    let mut choices = if by_net {
        [1, 1]
    } else {
        settings.leaf_choice.choices(inputs.searcher)
    };
    let by_files = extras.ends.and_then(|e| Some((e.player, e.files?)));
    // A turn comes here only when it stops at the river card ([`Settings::live_turn`]).
    let turn = flop.len() == 4;
    let (target, most) = match turn {
        true => (settings.turn_target, settings.turn_iterations),
        false => (settings.flop_target, settings.flop_iterations),
    };
    let leaf = leaf.filter(|_| !turn);
    let there = extras.beside.map(|his| (his, (his.there)(tree, &out.combos[his.player])));
    // By node, what each hand of the searcher gets from him at a leaf.
    let mut gets: Vec<Vec<f32>> = vec![Vec::new(); tree.nodes.len()];
    let mut live = match if turn { settings.live_turn } else { settings.live } {
        None if there.is_some() => return Err(SolveError("somebody beside the free player needs leaf values on the spot".into())),
        None => None,
        Some(_) if by_net || leaf.is_some() || !settings.rake.is_none() => {
            return Err(SolveError("leaf values on the spot go with no leaf tables, no value network and no rake".into()))
        }
        Some(how) => {
            let worker = extras.live.ok_or_else(|| SolveError("leaf values on the spot need the file".into()))?;
            let ends: Vec<&nlhe::State> = tree.nodes.iter().filter(|n| matches!(n.kind, Kind::End)).map(|n| &n.state).collect();
            let combos = [&out.combos[0][..], &out.combos[1][..]];
            let values = match (by_files, &there) {
                (Some(_), Some(_)) => return Err(SolveError("he goes on as the files do, or he is one of them for the whole round: one of the two".into())),
                (None, None) => worker.values(&how, flop, combos, &ends, choices),
                (None, Some((his, there))) => {
                    let at: Vec<usize> = (0..tree.nodes.len()).filter(|&id| matches!(tree.nodes[id].kind, Kind::End)).collect();
                    let there: Vec<Vec<Vec<f64>>> = at.iter().map(|&id| there.iter().map(|file| file[id].clone()).collect()).collect();
                    let his = crate::live::AsFiles { him: his.player, files: his.files, there: &there, equity: &eq };
                    let (values, hands) = worker.values_by_hand(&how, flop, combos, &ends, choices, &his).ok_or_else(|| SolveError("this file can't look at every hand by itself".into()))?;
                    at.iter().zip(hands).for_each(|(&id, hands)| gets[id] = hands.unwrap_or_default());
                    values
                }
                (Some((him, (files, _))), None) => {
                    let values = worker.values_beside(&how, flop, combos, &ends, choices, him, files);
                    choices[him] = flop::WAYS;
                    values.ok_or_else(|| SolveError("this file can't play on beside others".into()))?
                }
            };
            (buckets, num_buckets) = (values.classes, values.sizes);
            Some(values.tables.into_iter())
        }
    };
    if let (false, Some(lt)) = (by_net, leaf) {
        check_lanes(lt.header.lanes, settings.leaf_choice).map_err(SolveError)?;
        check_table_rake(&lt.header, &settings.rake).map_err(SolveError)?;
    }
    let raked = !settings.rake.is_none();
    let mut leaves = vec![Leaf::None; tree.nodes.len()];
    let mut ip_tables = vec![Vec::new(); if raked { tree.nodes.len() } else { 0 }];
    for (id, node) in tree.nodes.iter().enumerate() {
        if !matches!(node.kind, Kind::End) {
            continue;
        }
        if by_net {
            out.net_leaves += 1;
            leaves[id] = Leaf::Net;
            continue;
        }
        if let Some(tables) = &mut live {
            leaves[id] = match tables.next().flatten() {
                Some(q) => {
                    out.table_leaves += 1;
                    Leaf::Table(q)
                }
                None => {
                    out.equity_leaves += 1;
                    Leaf::Equity
                }
            };
            continue;
        }
        let table = leaf.and_then(|lt| {
            let public = PublicState::new(&node.state);
            // The leaf's own decision point, read at its own pot: the table is its group's
            // (or its own), in shares of the pot.
            let d = leaf_table_key(bp, lt, bp.leaf_node(&public)?);
            let q = leaf_table(lt, d, &global, choices)?;
            if raked {
                ip_tables[id] = leaf_table_ip(lt, d, &global, choices)?;
            }
            Some(q)
        });
        leaves[id] = match table {
            Some(q) => {
                out.table_leaves += 1;
                Leaf::Table(q)
            }
            None => {
                out.equity_leaves += 1;
                Leaf::Equity
            }
        };
    }
    let mut frozen_by_id: Vec<Option<Vec<f64>>> = vec![None; tree.nodes.len()];
    for &(id, probs) in frozen {
        check_frozen(tree, id, probs, &out.combos)?;
        frozen_by_id[id] = Some(probs.iter().map(|&p| p as f64).collect());
    }
    let mut problem = Problem {
        tree,
        combos: out.combos.clone(),
        weights: weights.clone(),
        pot: inputs.start.pot() as f64,
        equity: &eq,
        leaves,
        buckets,
        num_buckets,
        choices,
        frozen: frozen_by_id,
        restricted: Vec::new(),
        barred: Vec::new(),
        plays_on: [0.0; 2],
        goes_on: Vec::new(),
        net,
        rake: settings.postflop_rake(),
        ip_tables,
        beside: None,
    };
    if let Some((his, there)) = there {
        // Both on one scale: as many hands of his at the start of the round as the free player has.
        let all = |w: &[f64]| w.iter().sum::<f64>();
        let scale = all(&problem.weights[his.player]) / there.iter().map(|file| all(&file[0])).sum::<f64>();
        if !(scale.is_finite() && scale > 0.0) || extras.restrict.is_some() || extras.ends.is_some() || extras.choose.is_some() {
            return Err(SolveError("somebody beside the free player brings hands, and goes with no restriction, no other way to go on and no choice".into()));
        }
        let there = (0..tree.nodes.len()).map(|id| (0..problem.combos[his.player].len()).map(|h| scale * there.iter().map(|file| file[id][h]).sum::<f64>()).collect()).collect();
        problem.beside = Some(flop::Beside { player: 1 - his.player, share: his.chance, there, gets });
    }
    if let Some(restrict) = extras.restrict {
        for (id, node) in tree.nodes.iter().enumerate() {
            let Kind::Decision { player, .. } = &node.kind else {
                continue;
            };
            if let Some((p, rows)) = restrict(tree, id, &out.combos[*player]) {
                check_restriction(tree, id, p, &rows, &out.combos, problem.frozen[id].is_some())?;
                problem.restrict(id, p, rows);
            }
        }
    }
    if let Some(Ends { player, chance, files }) = extras.ends {
        problem.plays_on[player] = chance;
        if let Some((_, ways)) = files.filter(|_| choices[player] == flop::WAYS) {
            problem.goes_on = tree.nodes.iter().enumerate().map(|(id, _)| match &problem.leaves[id] {
                Leaf::Table(_) => ways(tree, id, &out.combos[player]),
                _ => Vec::new(),
            }).collect();
        }
    }
    if let Some(bar) = extras.bar {
        for (id, node) in tree.nodes.iter().enumerate() {
            let Kind::Decision { player, .. } = &node.kind else { continue };
            if problem.frozen[id].is_some() {
                continue;
            }
            if let Some(rows) = bar(tree, id, &out.combos[*player]) {
                problem.bar(id, rows);
            }
        }
    }
    let unit = tree.nodes.len() as u64 * (out.combos[0].len() + out.combos[1].len()) as u64;
    let (iterations, capped) = extras.bound.iterations(unit, most)?;
    let solution = flop::solve_until(
        &problem,
        target,
        iterations,
        settings.flop_parallel,
        settings.play,
        extras.harvest,
        extras.bound.deadline,
    );
    if solution.clock_stopped && solution.iterations < extras.bound.min_iterations {
        return Err(SolveError::bound());
    }
    if let Some(score) = extras.score {
        check_score(&score, tree, out.combos[score.player].len(), frozen.len())?;
        let sigma = flop::Sigma {
            node: solution.strategy.clone(),
            leaf: solution.picks.clone(),
        };
        let nodes = score_nodes(tree, score.player);
        let restricted = std::mem::take(&mut problem.restricted);
        let mut scored = |play: Option<&Vec<Vec<f32>>>| {
            problem.restricted = Vec::new();
            for &(id, k) in nodes.iter().filter(|_| play.is_some()) {
                problem.restrict(id, 1.0, score_rows(&play.expect("a play")[id], k));
            }
            let mut s = flop::Solver::new(&problem);
            s.parallel = settings.flop_parallel;
            s.held_response_to(score.player, &sigma)
        };
        out.scores = Some(Scores {
            best: scored(None),
            plays: score.plays.iter().map(|p| scored(Some(p))).collect(),
        });
        problem.restricted = restricted;
    }
    if let Some(choose) = &extras.choose {
        out.chosen = Some(chosen(&mut problem, &solution.strategy, choose, settings.flop_parallel));
    }
    let br = best_response_weights(settings, inputs, extras, &out.combos)?;
    if extras.gifts.is_some() || br.is_some() {
        let sigma = flop::Sigma {
            node: solution.strategy.clone(),
            leaf: solution.picks.clone(),
        };
        if let Some((j, floor)) = extras.gifts {
            let mut s = flop::Solver::new(&problem);
            s.parallel = settings.flop_parallel;
            out.gifts = Some(s.gift_table(j, &sigma, floor));
        }
        if let Some((j, w)) = br {
            // The same problem with the best response's range, free at every node.
            problem.weights[j] = w;
            problem.restricted = Vec::new();
            let mut s = flop::Solver::new(&problem);
            s.parallel = settings.flop_parallel;
            out.best_response_value = Some(s.best_response_to(j, &sigma));
        }
    }
    out.work = solution.iterations as u64 * unit;
    out.work_capped = capped;
    out.clock_stopped = solution.clock_stopped;
    let rows = |of: &Vec<Vec<f64>>| -> Vec<Vec<f32>> {
        tree.nodes
            .iter()
            .zip(of)
            .map(|(n, row)| match n.kind {
                Kind::Decision { .. } => row.iter().map(|&p| p as f32).collect(),
                _ => Vec::new(),
            })
            .collect()
    };
    out.strategy = rows(&solution.strategy);
    out.average = solution.average.as_ref().map(rows);
    out.iterations = solution.iterations;
    out.exploitability = solution.exploitability;
    out.solver_nodes = tree.nodes.len();
    out.harvest = solution.harvest;
    Ok(())
}

/// [`Extras::choose`] in the problem that was solved to `strategy`, which is left as it was.
fn chosen(problem: &mut Problem<'_>, strategy: &[Vec<f64>], choose: &Choose<'_>, parallel: bool) -> Vec<Vec<f32>> {
    let (tree, him) = (problem.tree, 1 - choose.player);
    let may = may_take(tree, choose, |id| problem.frozen[id].is_some());
    // For the time of one look he is surely the one whose rows he is held to.
    let hands = problem.combos[him].iter().map(|&c| choose.hands[c]).collect();
    let weights = std::mem::replace(&mut problem.weights[him], hands);
    let (restricted, plays_on) = (problem.restricted.clone(), problem.plays_on);
    problem.restricted.iter_mut().flatten().for_each(|r| r.p = 1.0);
    problem.plays_on[him] = 1.0;
    let mut solver = flop::Solver::new(problem);
    solver.parallel = parallel;
    // Before its first iteration a solver's strategy is his rows, and we put ours in.
    let mut sigma = solver.average();
    (0..may.len()).filter(|&id| !may[id].is_empty()).for_each(|id| sigma.node[id].clone_from(&strategy[id]));
    let took = solver.choose(choose.player, &sigma, may, choose.least);
    drop(solver);
    problem.weights[him] = weights;
    (problem.restricted, problem.plays_on) = (restricted, plays_on);
    made(strategy.iter().map(|rows| rows.iter().map(|&p| p as f32).collect()).collect(), &took)
}

/// The moves that are made: `rows` but for the hands that took one alone, by node.
fn made(mut rows: Vec<Vec<f32>>, took: &[Vec<Option<usize>>]) -> Vec<Vec<f32>> {
    for (rows, took) in rows.iter_mut().zip(took).filter(|x| !x.1.is_empty()) {
        let k = rows.len() / took.len();
        for (row, best) in rows.chunks_exact_mut(k).zip(took) {
            if let Some(best) = *best {
                row.fill(0.0);
                row[best] = 1.0;
            }
        }
    }
    rows
}

/// Which moves the one who chooses may take at each of its decisions that isn't `frozen`; nothing at the other nodes.
fn may_take(tree: &StreetTree, choose: &Choose<'_>, frozen: impl Fn(usize) -> bool) -> Vec<Vec<bool>> {
    tree.nodes.iter().enumerate().map(|(id, node)| match &node.kind {
        Kind::Decision { player, actions, .. } if *player == choose.player && !frozen(id) => {
            let public = PublicState::new(&node.state);
            actions.iter().map(|&a| choose.all_in || !crate::adviser::all_in(&public, a)).collect()
        }
        _ => Vec::new(),
    }).collect()
}

/// A turn or river solve with each combo's value at the root for both players
/// ([`StreetSolve::root_values`], in the order of [`StreetSolve::combos`]): the data job's
/// labels.
pub fn solve_street_values(
    menus: &dyn Offers,
    settings: &Settings,
    inputs: &Inputs<'_>,
) -> Result<StreetSolve, SolveError> {
    solve_street_values_with(menus, settings, inputs, false)
}

/// [`solve_street_values`], and with `best_response` the best-response values of the
/// combos left out of the solve ([`StreetSolve::best_response`]).
pub fn solve_street_values_with(
    menus: &dyn Offers,
    settings: &Settings,
    inputs: &Inputs<'_>,
    best_response: bool,
) -> Result<StreetSolve, SolveError> {
    match inputs.start.street() {
        Street::Turn | Street::River => {}
        s => return Err(SolveError(format!("values at the root of a turn or river solve, not the {s:?}"))),
    }
    let extras = Extras {
        root_values: true,
        best_response,
        ..Extras::default()
    };
    // The turn and the river don't use the blueprint or the leaf tables.
    solve_late_street(menus, settings, inputs, &extras)
}

pub(crate) fn solve_late_street(
    menus: &dyn Offers,
    settings: &Settings,
    inputs: &Inputs<'_>,
    extras: &Extras<'_>,
) -> Result<StreetSolve, SolveError> {
    let t0 = Instant::now();
    let street = inputs.start.street();
    let mask = card_mask(inputs.board);
    let (c0, w0) = live_combos_keeping(
        inputs.weights[0],
        mask,
        prune_of(settings, inputs, 0),
        extras.keep[0],
    );
    let (c1, w1) = live_combos_keeping(
        inputs.weights[1],
        mask,
        prune_of(settings, inputs, 1),
        extras.keep[1],
    );
    if c0.is_empty() || c1.is_empty() {
        return Err(SolveError("a range is empty".into()));
    }
    let tree = StreetTree::build(inputs.start, menus, &inputs.extras);
    let mut frozen_ids = Vec::new();
    for (path, probs) in &inputs.frozen {
        let id = tree
            .walk(path)
            .map_err(|_| SolveError("a frozen decision is not in the tree".into()))?;
        frozen_ids.push((id, probs));
    }
    let weights = [w0, w1];
    let mut out = StreetSolve {
        street,
        tree,
        extras: inputs.extras.clone(),
        combos: [c0, c1],
        strategy: Vec::new(),
        average: None,
        iterations: 0,
        exploitability: 0.0,
        ms: 0.0,
        solver_nodes: 0,
        work: 0,
        work_capped: false,
        clock_stopped: false,
        table_leaves: 0,
        equity_leaves: 0,
        net_leaves: 0,
        harvest: None,
        root_values: None,
        best_response: None,
        best_response_value: None,
        chosen: None,
        gifts: None,
        scores: None,
    };
    solve_late(
        settings,
        inputs,
        &weights,
        &frozen_ids,
        extras,
        &mut out,
    )?;
    out.ms = t0.elapsed().as_secs_f64() * 1000.0;
    Ok(out)
}

/// Solves the rest of the preflop from `inputs.start` (the state just after an opponent's
/// raise), over the 169 starting hands, with the flop starts valued from `leaf` (preflop
/// leaf tables, [`crate::leaf::Start::Flop`]) or checked down where there is none. A real
/// flop start is valued as the mix of the tables of every abstract flop start the
/// blueprint can read its line as ([`LeafBlueprint::leaf_nodes_mapped`]: the heads-up
/// [`blueprint::Blueprint::decision_points_mapped`] or the table's
/// [`blueprint::TableBlueprint::decision_points_mapped`]), weighted by the probability of
/// each reading, over the readings that reach a flop start (a raise read as all in ends the
/// abstract hand before the flop). `menus` are the blueprint's (a heads-up [`Menus`] or a
/// table blueprint's `TableMenus`). At a table (Phase 8b) `inputs.start` is a pot of two
/// ([`crate::street::pot_seats`]) and the folded seats' chips are the problem's dead chips.
/// `inputs.weights` are per combo; a class's weight is its combos' mean (they are equal
/// before the flop). Every class gets a strategy, so the list of each player is all 169.
pub fn solve_preflop<P: LeafBlueprint + ?Sized>(
    bp: &P,
    leaf: Option<&LeafTables>,
    menus: &dyn Offers,
    settings: &Settings,
    inputs: &Inputs<'_>,
) -> Result<StreetSolve, SolveError> {
    use crate::preflop::{self as pf, CLASSES};
    let t0 = Instant::now();
    if inputs.start.street() != Street::Preflop {
        return Err(SolveError("not a preflop state".into()));
    }
    let ps = settings.preflop.clone().unwrap_or_default();
    let weights = [0, 1].map(|p| {
        let w = pf::class_weights(inputs.weights[p]);
        let max = w.iter().cloned().fold(0.0, f64::max);
        if max > 0.0 {
            w.iter().map(|x| x / max).collect()
        } else {
            w
        }
    });
    if weights.iter().any(|w| w.iter().all(|&x| x <= 0.0)) {
        return Err(SolveError("a range is empty".into()));
    }
    let tree = StreetTree::build(inputs.start, menus, &inputs.extras);
    let all: Vec<usize> = (0..CLASSES).collect();
    let combos = [all.clone(), all];
    let mut frozen: Vec<Option<Vec<f64>>> = vec![None; tree.nodes.len()];
    for (path, probs) in &inputs.frozen {
        let id = tree
            .walk(path)
            .map_err(|_| SolveError("a frozen decision is not in the tree".into()))?;
        check_frozen(&tree, id, probs, &combos)?;
        frozen[id] = Some(probs.iter().map(|&p| p as f64).collect());
    }
    let choices = settings.leaf_choice.choices(inputs.searcher);
    if let Some(lt) = leaf {
        check_lanes(lt.header.lanes, settings.leaf_choice).map_err(SolveError)?;
        if lt.header.start != crate::leaf::Start::Flop || lt.header.buckets != CLASSES {
            return Err(SolveError("the leaf tables are not preflop tables".into()));
        }
    }
    let (mut table_leaves, mut equity_leaves) = (0, 0);
    let leaves: Vec<pf::Leaf<'_>> = tree
        .nodes
        .iter()
        .map(|node| {
            if !matches!(node.kind, Kind::End) {
                return pf::Leaf::None;
            }
            let table = leaf.and_then(|lt| {
                let public = PublicState::new(&node.state);
                // Each reading's table ([`leaf_table_key`]): its group's for a shared
                // blueprint's tables. The values are shares of the pot, converted at this
                // leaf's own committed and dead chips by the solve.
                let readings: Vec<(u32, f64)> = bp
                    .leaf_nodes_mapped(&public)
                    .into_iter()
                    .map(|(d, w)| (leaf_table_key(bp, lt, d), w))
                    .filter(|&(d, w)| w > 0.0 && lt.node(d).is_some())
                    .collect();
                let total: f64 = readings.iter().map(|r| r.1).sum();
                if readings.is_empty() || total <= 0.0 {
                    return None;
                }
                let mixes = (0..choices[0])
                    .flat_map(|c0| (0..choices[1]).map(move |c1| (c0, c1)))
                    .map(|(c0, c1)| {
                        let lane = lane_of(lt.header.lanes, c1, c0).expect("checked above");
                        readings
                            .iter()
                            .map(|&(d, w)| {
                                (w / total, lt.node(d).expect("a known table").lane(lane))
                            })
                            .collect::<pf::Mix<'_>>()
                    })
                    .collect::<Vec<_>>();
                Some(mixes)
            });
            match table {
                Some(qs) => {
                    table_leaves += 1;
                    pf::Leaf::Table(qs)
                }
                None => {
                    equity_leaves += 1;
                    pf::Leaf::Equity
                }
            }
        })
        .collect();
    let seats = tree.seats;
    let committed = [
        inputs.start.committed()[seats[0]] as f64,
        inputs.start.committed()[seats[1]] as f64,
    ];
    // The folded seats' chips (none heads-up, so 0 there and nothing changes).
    let dead = inputs.start.pot() as f64 - committed[0] - committed[1];
    let problem = pf::Problem {
        tree: &tree,
        weights,
        committed,
        dead,
        leaves,
        choices,
        frozen,
    };
    let solution = pf::solve_as(
        &problem,
        ps.target,
        ps.iterations,
        settings.flop_parallel,
        settings.play,
    );
    let strategy = tree
        .nodes
        .iter()
        .enumerate()
        .map(|(id, n)| match n.kind {
            Kind::Decision { .. } => solution.strategy[id].iter().map(|&p| p as f32).collect(),
            _ => Vec::new(),
        })
        .collect();
    let solver_nodes = tree.nodes.len();
    Ok(StreetSolve {
        street: Street::Preflop,
        tree,
        extras: inputs.extras.clone(),
        combos,
        strategy,
        average: None,
        iterations: solution.iterations,
        exploitability: solution.exploitability,
        ms: t0.elapsed().as_secs_f64() * 1000.0,
        solver_nodes,
        work: 0,
        work_capped: false,
        clock_stopped: false,
        table_leaves,
        equity_leaves,
        net_leaves: 0,
        harvest: None,
        root_values: None,
        best_response: None,
        best_response_value: None,
        chosen: None,
        gifts: None,
        scores: None,
    })
}

#[cfg(test)]
mod tests {
    use abstract_game::{preflop_class, TableGame, TableMenus};
    use blueprint::{StrategyFile, TableBlueprint};
    use cfr::{Mccfr, MccfrConfig, Sampling, Solver as _};
    use nlhe::Config;

    use super::*;
    use crate::adviser::all_in;
    use crate::cards::eval_card;
    use crate::over::{rows_as_read, Named, Over};
    use crate::six::Limit;

    /// The 169 starting hands, then the category of the best hand.
    #[derive(Clone, Copy, Debug)]
    struct Category;

    impl Bucketer for Category {
        fn num_buckets(&self, street: Street) -> u64 {
            if street == Street::Preflop { 169 } else { 9 }
        }
        fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
            if board.is_empty() {
                return preflop_class(hole) as u64;
            }
            let cards: Vec<eval::Card> = hole.iter().chain(board).map(|&c| eval_card(c)).collect();
            eval::eval(&cards).category() as u64
        }
    }

    fn file(seed: u64) -> Arc<TableBlueprint<Category>> {
        use Size::*;
        let bets = vec![vec![Pot(0.5), Pot(1.0), AllIn], vec![AllIn]];
        let menus = TableMenus::from_menus(&Menus { streets: [vec![vec![Times(3.0), AllIn], vec![AllIn]], bets.clone(), bets.clone(), bets], limp: true });
        let game = || TableGame::new(4, 20, &menus, Category, 1 << 22).unwrap();
        let mut solver = Mccfr::new(game(), MccfrConfig::new(Sampling::External, seed));
        solver.run(if cfg!(debug_assertions) { 300 } else { 3_000 });
        Arc::new(TableBlueprint::new(game(), StrategyFile::from_table_solver(&solver, None, None, 0.0).file).unwrap())
    }

    /// Half the time the other player follows another file here, and the moves are chosen as if he surely did. The ruler is the same round with him held to that file's rows and hands all
    /// the way, where every play of ours can be valued by itself ([`Extras::score`]).
    #[test]
    fn what_is_chosen_is_the_best_of_the_moves_that_are_mixed() {
        let (ours, other) = (file(5), file(6));
        let (mut dearer, mut same, mut moved) = (0, 0, 0);
        for (street, streets, seed) in [(Street::Flop, "flop+turn+river&live=8/4/s20", 1), (Street::Turn, "turn+river", 2), (Street::River, "turn+river", 3)] {
            let named = Named::parse(&format!("streets={streets}&live-turn=8/4/s20&iters=40/40/40&stop=0.0005@x")).unwrap();
            let menus = Arc::new(ours.game().menus().clone());
            let over = Over::new(Arc::clone(&ours), menus.clone(), named.settings, Limit::default(), true).unwrap().looking_on(ours.clone());
            let mut start = State::from_seed(&Config::new(&[2_000; 4], 50, 100, 0, 0).unwrap(), seed);
            [Action::RaiseTo(300), Action::Fold, Action::Fold, Action::Call].into_iter().for_each(|a| start.apply(a).unwrap());
            while start.street() != street {
                start.apply(Action::Check).unwrap();
            }
            let (mask, pot) = (card_mask(start.board()), start.pot() as f64);
            let any: Vec<f64> = (0..NUM_COMBOS).map(|c| f64::from(u8::from(!blocked(c, mask)))).collect();
            let high: Vec<f64> = any.iter().enumerate().map(|(c, x)| x * combo_cards(c).iter().map(|card| 1.0 + (card / 4) as f64).product::<f64>()).collect();
            for player in 0..2 {
                let solve = |his: &[f64], p: f64, choose: Option<Choose<'_>>, plays: &[Vec<Vec<f32>>]| {
                    let weights = if player == 0 { [&any[..], his] } else { [his, &any[..]] };
                    let inputs = Inputs { start: &start, board: start.board(), weights, extras: vec![], frozen: vec![], searcher: player };
                    let held = |t: &StreetTree, id: usize, c: &[usize]| {
                        matches!(&t.nodes[id].kind, Kind::Decision { player: q, .. } if *q != player).then(|| (p, rows_as_read(&*other, None, t, &[], id, c)))
                    };
                    let ends = Some(Ends { player: 1 - player, chance: p, files: None }).filter(|_| street != Street::River);
                    over.solve(street, &*menus, &inputs, Extras { restrict: Some(&held), ends, choose, score: (!plays.is_empty()).then_some(Score { player, plays }), ..Extras::default() }).unwrap()
                };
                let choose = |least, all_in| Some(Choose { player, least, all_in, hands: &high });
                let (plain, some, all) = (solve(&any, 0.5, None, &[]), solve(&any, 0.5, choose(0.05, false), &[]), solve(&any, 0.5, choose(0.0, true), &[]));
                assert!(plain.chosen.is_none() && plain.strategy == some.strategy && plain.strategy == all.strategy, "the strategy stays as it is");
                let mut plays = vec![some.chosen.clone().unwrap(), some.strategy.clone(), all.chosen.clone().unwrap()];
                for (id, node) in some.tree.nodes.iter().enumerate() {
                    let Kind::Decision { player: q, actions, .. } = &node.kind else { continue };
                    if *q != player {
                        assert_eq!(some.chosen.as_ref().unwrap()[id], some.strategy[id]);
                        continue;
                    }
                    for pos in 0..some.combos[player].len() {
                        let (mix, took) = (some.row(id, pos), some.played(id, pos));
                        let may = |a: usize| mix[a] >= 0.05 && !all_in(&PublicState::new(&node.state), actions[a]);
                        assert!(took == mix || (0..actions.len()).any(|a| took[a] == 1.0 && may(a)), "{mix:?} {took:?}");
                        moved += usize::from(took != mix);
                        // Every other thing that it could have done here with a few of the hands.
                        for a in (0..=actions.len()).filter(|_| pos % 151 == id % 151) {
                            let mut play = plays[0].clone();
                            let row = &mut play[id][pos * actions.len()..][..actions.len()];
                            if a == actions.len() {
                                row.copy_from_slice(mix);
                            } else if may(a) {
                                row.fill(0.0);
                                row[a] = 1.0;
                            }
                            if play != plays[0] {
                                plays.push(play);
                            }
                        }
                    }
                }
                let Scores { best, plays } = solve(&high, 1.0, None, &plays).scores.unwrap();
                let name = format!("{street:?}, player {player}, the pot {pot}: {best} and {:?} of {}", &plays[..3], plays.len());
                assert!((plays[2] - best).abs() < 1e-9 * pot, "every move allowed is the best reply: {name}");
                assert!(plays[0] > plays[1] + 0.001 * pot && plays[0] < best, "{name}");
                assert!(plays[3..].iter().all(|x| *x < plays[0] + 1e-9 * pot), "{name}");
                dearer += plays[3..].iter().filter(|x| **x < plays[0] - 1e-9 * pot).count();
                same += plays.len() - 3;
            }
        }
        assert!(moved > 1_000 && dearer > 20 && dearer * 3 > same, "{moved} hands chose, {dearer} of {same} other plays are dearer");
    }
}

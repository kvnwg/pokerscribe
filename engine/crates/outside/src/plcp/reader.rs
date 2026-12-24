//! The bot's file as a strategy: what it does with one hand, or with every hand at once.
//!
//! [`Reader`] is an [`lbr::Strategy`] like our own files (`blueprint::TableBlueprint`), so whatever
//! reads ours reads it too. The question that matters most is "every hand in one situation"
//! ([`Strategy::action_prob_for_range`], [`Reader::all_hands`]). It is answered card group by card group:
//! the file is asked at most 200 times, not 1,326. Each thread keeps the last situations' groups and the
//! last boards, because the attackers ask about the same situation once per move.

use std::cell::RefCell;
use std::path::Path;
use std::rc::Rc;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;

use arena::{Agent, Player, View};
use blueprint::table_match::OtherSeat;
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{Action, Card, State};
use serde_json::json;

use super::walk::{Moves, Walk, MAX_MOVES};
use super::{rule, Entries, Groups};
use crate::NOT_STORED;

/// How a name starts that asks for the reader: `plcp:FILE?tables=DIR`.
pub const PREFIX: &str = "plcp:";
/// The blinds its file was trained with.
const BLINDS: (u32, u32) = (50, 100);

/// Situations and boards one thread keeps (powers of two).
const NODES: usize = 256;
const BOARDS: usize = 32;

/// What the file holds for one card group: the chances in 255ths, which add up to 255.
type Stored = [u8; MAX_MOVES];
/// What the file holds for one situation, by card group; `None` where it holds nothing.
type Node = Box<[Option<Stored>]>;
/// The card group of every hand on one board ([`combo_index`]). Hands that hold a card of it: 0.
type Board = Box<[u16; NUM_COMBOS]>;

#[derive(Default)]
struct Kept {
    nodes: Vec<Option<(u64, u64, Rc<Node>)>>,
    boards: Vec<Option<(u64, u64, Rc<Board>)>>,
}

thread_local! {
    static KEPT: RefCell<Kept> = RefCell::default();
}

/// What `make` gives for `key`, kept in `slots` until another key takes its place.
fn kept<T>(
    slots: &mut Vec<Option<(u64, u64, Rc<T>)>>,
    size: usize,
    key: (u64, u64),
    make: impl FnOnce() -> T,
) -> Rc<T> {
    slots.resize_with(size, || None);
    let mixed = (key.1 ^ key.0).wrapping_mul(0x9E37_79B9_7F4A_7C15);
    let slot = &mut slots[(mixed >> 40) as usize % size];
    match slot {
        Some((a, b, value)) if (*a, *b) == key => Rc::clone(value),
        _ => {
            let value = Rc::new(make());
            *slot = Some((key.0, key.1, Rc::clone(&value)));
            value
        }
    }
}

/// One situation of a real hand, found in the bot's own game.
pub struct Situation {
    real: State,
    walk: Walk,
    /// The bot's moves there, as real ones. Two may be the same.
    moves: Moves,
}

impl Situation {
    /// The bot's moves, in the file's order.
    pub fn moves(&self) -> &[Action] {
        self.moves.as_slice()
    }

    /// A bet so far wasn't one of the bot's sizes.
    pub fn strange(&self) -> bool {
        self.walk.strange || self.walk.lost
    }

    /// The bot could no longer follow the hand.
    pub fn lost(&self) -> bool {
        self.walk.lost
    }
}

/// The bot's answer for one hand.
#[derive(Clone, Debug, PartialEq)]
pub struct Answer {
    /// Its moves and chances, those with chance 0 too, in the file's order.
    pub chances: Vec<(Action, f64)>,
    /// Whether they come from the file. If not, its rule has made the move.
    pub stored: bool,
}

/// What the bot does with every hand in one situation.
pub struct AllHands {
    /// Its moves. The same one may be there twice: then its chances add up.
    pub moves: Vec<Action>,
    /// By [`combo_index`], the chance of each of `moves`. All 0 for a hand that holds a card of the board.
    pub chances: Vec<[f32; MAX_MOVES + 1]>,
}

/// The bot's file, its card groups and its rule (module docs).
pub struct Reader {
    entries: Entries,
    groups: Groups,
    rule: rule::Tables,
    /// Tells two readers of one program apart in what a thread keeps.
    id: u64,
}

impl Reader {
    pub fn open(file: &Path, tables: &Path) -> std::io::Result<Reader> {
        static OPENED: AtomicU64 = AtomicU64::new(1);
        Ok(Reader {
            entries: Entries::open(file)?,
            groups: Groups::open(tables)?,
            rule: rule::Tables::default(),
            id: OPENED.fetch_add(1, Ordering::Relaxed),
        })
    }

    /// `FILE?tables=DIR`, the name without its [`PREFIX`].
    pub fn named(rest: &str) -> Result<Reader, String> {
        let (file, tables) = rest
            .split_once("?tables=")
            .ok_or_else(|| format!("{PREFIX}{rest}: {PREFIX}FILE?tables=DIR"))?;
        Reader::open(Path::new(file), Path::new(tables)).map_err(|e| format!("{PREFIX}{rest}: {e}"))
    }

    /// Drops what this thread keeps (for a measurement).
    pub fn forget() {
        KEPT.with_borrow_mut(|k| *k = Kept::default());
    }

    pub fn entries(&self) -> &Entries {
        &self.entries
    }

    /// Finds the situation in the bot's game. Its file is for six players, blinds of 50 and 100 and
    /// equal stacks; anything else is a mistake of the caller.
    pub fn situation(&self, public: &PublicState<'_>) -> Situation {
        let stacks = public.starting_stacks();
        assert!(
            stacks.len() == 6
                && stacks.iter().all(|&s| s == stacks[0])
                && (public.small_blind(), public.big_blind()) == BLINDS
                && public.ante() == 0,
            "the outside bot's file is for six equal stacks, blinds of 50 and 100 and no ante"
        );
        let (walk, real) = Walk::to(public);
        let moves = if walk.lost {
            Moves::none()
        } else {
            walk.real_moves(&walk.moves(), &real)
        };
        Situation { real, walk, moves }
    }

    /// An entry's chances, if it is one for this many moves. With another number it belongs to another
    /// situation that happens to have the same key.
    fn fits(stored: Option<&[u8]>, moves: usize) -> Option<Stored> {
        let stored = stored.filter(|s| s.len() == moves)?;
        let mut out = [0; MAX_MOVES];
        out[..moves].copy_from_slice(stored);
        Some(out)
    }

    fn stored(&self, at: &Situation, group: usize) -> Option<Stored> {
        Self::fits(self.entries.get(at.walk.key(group)), at.moves().len())
    }

    /// What the bot does with `hole`, to the last bit of its own arithmetic.
    pub fn answer(&self, at: &Situation, hole: [Card; 2], board: &[Card]) -> Answer {
        let stored = (!at.walk.lost).then(|| self.stored(at, self.groups.of(hole, board)));
        let Some(stored) = stored.flatten() else {
            let table = self.rule.at(board, rule::opponents(&at.real));
            let mut a = Action::Fold;
            table.wins([combo_index(hole[0], hole[1])].into_iter(), |_, w| {
                a = rule::answer(&at.real, w)
            });
            return Answer {
                chances: vec![(a, 1.0)],
                stored: false,
            };
        };
        let mut merged: Vec<(Action, f32)> = Vec::with_capacity(MAX_MOVES);
        for (&a, q) in at.moves().iter().zip(stored) {
            let p = q as f32 * (1.0 / 255.0);
            match merged.iter_mut().find(|m| m.0 == a) {
                Some(m) => m.1 += p,
                None => merged.push((a, p)),
            }
        }
        let all: f64 = merged.iter().map(|m| m.1 as f64).sum();
        Answer {
            chances: merged.iter().map(|&(a, p)| (a, p as f64 / all)).collect(),
            stored: true,
        }
    }

    /// The card group of every hand on `board`.
    fn board(&self, board: &[Card]) -> Rc<Board> {
        let key = board.iter().fold(1, |k, &c| k << 6 | c as u64);
        KEPT.with_borrow_mut(|k| {
            kept(&mut k.boards, BOARDS, (self.id, key), || {
                let dead = card_mask(board);
                let mut out = Box::new([0; NUM_COMBOS]);
                for (i, slot) in out.iter_mut().enumerate() {
                    let hand = combo_cards(i);
                    if card_mask(&hand) & dead == 0 {
                        *slot = self.groups.of(hand, board) as u16;
                    }
                }
                out
            })
        })
    }

    /// What the file holds for the situation, for every card group.
    fn node(&self, at: &Situation) -> Rc<Node> {
        // The number of the betting so far tells the street too.
        KEPT.with_borrow_mut(|k| {
            kept(&mut k.nodes, NODES, (self.id, at.walk.line()), || {
                let groups = 0..self.groups.counts[at.real.street().index()];
                let keys: Vec<u64> = groups.map(|g| at.walk.key(g)).collect();
                let mut out: Node = vec![None; keys.len()].into();
                self.entries
                    .get_many(&keys, |g, s| out[g] = Self::fits(s, at.moves().len()));
                out
            })
        })
    }

    /// Writes for each of `hands` whether the file has nothing stored for it here, so that the rule makes
    /// the move ([`Answer::stored`] for many hands at once).
    pub fn unstored(&self, public: &PublicState<'_>, hands: &[[Card; 2]], out: &mut [bool]) {
        let at = self.situation(public);
        if at.walk.lost {
            return out.fill(true);
        }
        let (groups, node) = (self.board(public.board()), self.node(&at));
        for (h, slot) in hands.iter().zip(out) {
            *slot = node[groups[combo_index(h[0], h[1])] as usize].is_none();
        }
    }

    /// What the bot does with every hand, in one call.
    pub fn all_hands(&self, public: &PublicState<'_>) -> AllHands {
        let at = self.situation(public);
        let dead = card_mask(public.board());
        let live = (0..NUM_COMBOS).filter(|&h| card_mask(&combo_cards(h)) & dead == 0);
        let mut moves = at.moves().to_vec();
        let mut chances = vec![[0.0; MAX_MOVES + 1]; NUM_COMBOS];
        let mut missing = Vec::new();
        if at.walk.lost {
            missing.extend(live);
        } else {
            let (groups, node) = (self.board(public.board()), self.node(&at));
            let chance = |q: u8| q as f32 / 255.0;
            let node: Vec<_> = node.iter().map(|s| s.map(|s| s.map(chance))).collect();
            for h in live {
                match &node[groups[h] as usize] {
                    Some(c) => chances[h][..MAX_MOVES].copy_from_slice(c),
                    None => missing.push(h),
                }
            }
        }
        if !missing.is_empty() {
            let table = self.rule.at(public.board(), rule::opponents(&at.real));
            table.wins(missing.into_iter(), |h, w| {
                let a = rule::answer(&at.real, w);
                let i = moves.iter().position(|&m| m == a).unwrap_or_else(|| {
                    moves.push(a);
                    moves.len() - 1
                });
                chances[h][i] = 1.0;
            });
        }
        AllHands { moves, chances }
    }
}

impl Strategy for Reader {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        let mut chances = self
            .answer(&self.situation(public), hole, public.board())
            .chances;
        // The server's order, the likeliest first: a seat that draws from this list then draws what it
        // would draw from the server's.
        chances.sort_by(|a, b| b.1.total_cmp(&a.1));
        for (a, p) in chances {
            if p > 0.0 {
                out.push(a, p);
            }
        }
    }

    fn action_prob_for_range(
        &self,
        public: &PublicState<'_>,
        action: Action,
        hands: &[[Card; 2]],
        out: &mut [f64],
    ) {
        let at = self.situation(public);
        let mut missing: Vec<(usize, usize)> = Vec::new();
        if at.walk.lost {
            missing.extend(hands.iter().map(|h| combo_index(h[0], h[1])).enumerate());
        } else {
            let mut counts = [0u32; MAX_MOVES];
            for (c, &m) in counts.iter_mut().zip(at.moves()) {
                *c = u32::from(m == action);
            }
            let node = self.node(&at);
            let hit = |s: &Option<Stored>| {
                let s = s.as_ref()?;
                let (mut hit, mut all) = (0, 0);
                for (&q, &c) in s.iter().zip(&counts) {
                    hit += q as u32 * c;
                    all += q as u32;
                }
                Some(hit as f64 / all as f64)
            };
            let by_group: Vec<Option<f64>> = node.iter().map(hit).collect();
            let groups = self.board(public.board());
            for (i, (h, slot)) in hands.iter().zip(out.iter_mut()).enumerate() {
                let h = combo_index(h[0], h[1]);
                match by_group[groups[h] as usize] {
                    Some(p) => *slot = p,
                    None => missing.push((i, h)),
                }
            }
        }
        if !missing.is_empty() {
            let table = self.rule.at(public.board(), rule::opponents(&at.real));
            let mut i = missing.iter().map(|m| m.0);
            table.wins(missing.iter().map(|m| m.1), |_, w| {
                let i = i.next().expect("one answer a hand");
                out[i] = f64::from(u8::from(rule::answer(&at.real, w) == action));
            });
        }
    }
}

/// How often the reader's seats decided from the file, and how often by the rule.
#[derive(Default)]
struct Counts {
    stored: AtomicU64,
    by_rule: AtomicU64,
    /// Decisions after a bet that isn't one of the bot's sizes.
    strange: AtomicU64,
}

/// The bot in one seat, read by us. It draws its move as the server does for the same question, so a
/// match against it is the match against the server, move for move.
struct Seat {
    reader: Arc<Reader>,
    counts: Arc<Counts>,
    chances: Vec<(Action, f64)>,
}

impl Player for Seat {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = lbr6::visible_state(view);
        let public = PublicState::new(&state);
        let at = self.reader.situation(&public);
        let answer = self.reader.answer(&at, view.hole(), view.board());
        let c = &self.counts;
        let slot = if answer.stored { &c.stored } else { &c.by_rule };
        slot.fetch_add(1, Ordering::Relaxed);
        c.strange
            .fetch_add(u64::from(at.strange()), Ordering::Relaxed);
        self.chances = answer.chances;
        drawn(&self.chances, rule::move_draw(view.rng().next_u64()))
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(&self.chances)
    }
}

/// The move that `u`, from 0 to 1, draws.
pub fn drawn(chances: &[(Action, f64)], mut u: f64) -> Action {
    for &(a, p) in chances {
        if u < p {
            return a;
        }
        u -= p;
    }
    chances.last().expect("at least one move").0
}

/// Seats that play from `reader`, and what they do counted in `counts`.
fn counted(name: &str, reader: Arc<Reader>, counts: Arc<Counts>) -> Agent {
    Agent::new(name, move || {
        Box::new(Seat {
            reader: Arc::clone(&reader),
            counts: Arc::clone(&counts),
            chances: Vec::new(),
        })
    })
}

/// Another strategy that draws its moves as the bot does, so that a version of the bot that plays one part of the hand
/// differently makes the same moves as the bot everywhere else, on the same cards.
struct Beside(Arc<dyn Strategy + Send + Sync>, Vec<(Action, f64)>);

impl Player for Beside {
    fn act(&mut self, view: &View<'_>) -> Action {
        let state = lbr6::visible_state(view);
        let mut probs = ActionProbs::new();
        self.0
            .action_probs(&PublicState::new(&state), view.hole(), &mut probs);
        self.1 = probs.as_slice().to_vec();
        drawn_as_the_bot(view, &mut self.1)
    }

    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        Some(&self.1)
    }
}

/// The move that the bot itself draws from `chances` at `view`: the same random number, over the moves in the file's order (fold, check or
/// call, then the raises by size). `chances` are put into that order.
pub fn drawn_as_the_bot(view: &View<'_>, chances: &mut [(Action, f64)]) -> Action {
    chances.sort_by_key(|&(a, _)| match a {
        Action::Fold => (0, 0),
        Action::Check | Action::Call => (1, 0),
        Action::RaiseTo(to) => (2, to),
    });
    drawn(chances, rule::move_draw(view.rng().next_u64()))
}

/// `strategy`, built on the bot's file, as an agent that draws as [`agent`] does.
pub fn agent_beside(name: &str, strategy: Arc<dyn Strategy + Send + Sync>) -> Agent {
    Agent::new(name, move || Box::new(Beside(Arc::clone(&strategy), Vec::new())))
}

/// The bot, read by us, as an agent of the arena.
pub fn agent(name: &str, reader: Arc<Reader>) -> Agent {
    counted(name, reader, Arc::default())
}

/// `lbr6`'s opponent for `plcp:FILE?tables=DIR`; `None` for other names.
pub fn opponent(spec: &str) -> Option<Result<lbr6::Opponent, String>> {
    let reader = Reader::named(spec.strip_prefix(PREFIX)?);
    Some(reader.map(|r| lbr6::Opponent::new(spec, Arc::new(r))))
}

/// `table-match`'s seat for `plcp:FILE?tables=DIR`; `None` for other names.
pub fn table_seat(name: &str) -> Option<Result<OtherSeat, String>> {
    let rest = name.strip_prefix(PREFIX)?;
    let reader = match Reader::named(rest) {
        Ok(r) => Arc::new(r),
        Err(e) => return Some(Err(e)),
    };
    let counts = Arc::new(Counts::default());
    let (shared, entries) = (Arc::clone(&counts), reader.entries.len());
    Some(Ok(OtherSeat {
        label: "plcp".into(),
        make: Box::new(move |n| counted(n, Arc::clone(&reader), Arc::clone(&shared))),
        spec: crate::table(),
        report: Box::new(move || {
            let n = |x: &AtomicU64| x.load(Ordering::Relaxed);
            json!({
                "decisions": n(&counts.stored) + n(&counts.by_rule),
                "sources": {"blueprint": n(&counts.stored), NOT_STORED: n(&counts.by_rule)},
                "after_a_strange_bet": n(&counts.strange),
                "entries": entries,
            })
        }),
    }))
}

#[cfg(test)]
mod tests {
    use super::super::tests::{file, temp};
    use super::*;
    use nlhe::Config;

    /// A reader of a made-up file for one situation before the flop. Its groups 0 to 99 have an entry.
    fn made_up(name: &str, state: &State) -> Reader {
        let (walk, _) = Walk::to(&PublicState::new(state));
        let n = walk.moves().as_slice().len();
        let entries: Vec<(u64, Vec<u8>)> = (0..100)
            .map(|g| {
                let mut chances = vec![0u8; n];
                chances[g % n] = 200 - g as u8;
                chances[(g + 1) % n] = 55 + g as u8;
                (walk.key(g), chances)
            })
            .collect();
        let dir = std::env::temp_dir().join(format!("plcp-{}-{name}-tables", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        std::fs::write(dir.join("meta.txt"), "buckets 200 200 200\n").unwrap();
        for (street, hands) in [
            ("flop", 1_286_792),
            ("turn", 13_960_050),
            ("river", 123_156_254),
        ] {
            // All zeros and no space on the disk: every hand is in group 0.
            let f = std::fs::File::create(dir.join(format!("{street}.u16"))).unwrap();
            f.set_len(hands * 2).unwrap();
        }
        let path = temp(name, &file(&entries));
        let reader = Reader::open(&path, &dir).unwrap();
        // The parts stay mapped.
        std::fs::remove_file(path).unwrap();
        std::fs::remove_dir_all(dir).unwrap();
        reader
    }

    #[test]
    fn one_hand_a_range_and_all_hands_get_the_same_answers() {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        for (name, hand) in [
            ("menu", vec![Action::RaiseTo(250)]),
            ("strange", vec![Action::RaiseTo(300), Action::Fold]),
            (
                "lost",
                vec![
                    Action::RaiseTo(200),
                    Action::Fold,
                    Action::Fold,
                    Action::Fold,
                    Action::Fold,
                    Action::RaiseTo(400),
                    Action::RaiseTo(700),
                    Action::RaiseTo(1200),
                ],
            ),
        ] {
            let mut state = State::from_seed(&config, 1);
            hand.iter().for_each(|&a| state.apply(a).unwrap());
            let public = PublicState::new(&state);
            let reader = made_up(name, &state);
            let hands: Vec<_> = (0..NUM_COMBOS).map(combo_cards).collect();
            let all = reader.all_hands(&public);
            let of_all = |h: usize, a: Action| -> f64 {
                let c = all.moves.iter().zip(all.chances[h]);
                c.filter(|m| *m.0 == a).map(|m| m.1 as f64).sum()
            };
            let at = reader.situation(&public);
            let mut unstored = vec![false; NUM_COMBOS];
            reader.unstored(&public, &hands, &mut unstored);
            for (&hand, &unstored) in hands.iter().zip(&unstored) {
                assert_eq!(reader.answer(&at, hand, &[]).stored, !unstored);
            }
            let mut by_rule = 0;
            for &a in &all.moves {
                let mut range = vec![0.0; NUM_COMBOS];
                reader.action_prob_for_range(&public, a, &hands, &mut range);
                for (h, &p) in range.iter().enumerate() {
                    let one = reader.answer(&at, hands[h], &[]);
                    by_rule += u32::from(!one.stored);
                    let one: f64 = one.chances.iter().filter(|c| c.0 == a).map(|c| c.1).sum();
                    assert!((one - p).abs() < 1e-6 && (of_all(h, a) - p).abs() < 1e-6);
                }
            }
            assert!(all
                .chances
                .iter()
                .all(|c| (c.iter().sum::<f32>() - 1.0).abs() < 1e-6));
            assert_eq!(at.lost(), name == "lost");
            assert!(by_rule > 0);
        }
    }

    #[test]
    fn a_version_built_on_the_bot_makes_the_bots_moves() {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        let reader = Arc::new(made_up("beside", &State::from_seed(&config, 1)));
        let played = |bot: Agent| {
            let mut agents = vec![bot];
            agents.extend(["random", "mixed"].map(|n| arena::bots::builtin(n).unwrap()));
            let mut match_config = arena::MatchConfig::new(&[0, 1, 2, 0, 1, 2], 300, 7);
            match_config.threads = 2;
            json!(arena::run_match(&match_config, &agents).unwrap().results)
        };
        let bot = played(agent("bot", Arc::clone(&reader)));
        assert_eq!(bot, played(agent_beside("bot", reader.clone())));
        // The usual way of seating a strategy draws other moves from the same chances.
        assert_ne!(bot, played(lbr6::agent::strategy_agent("bot", reader)));
    }

    #[test]
    fn a_number_draws_the_move_whose_part_it_falls_in() {
        let chances = [
            (Action::Fold, 0.25),
            (Action::Call, 0.0),
            (Action::RaiseTo(300), 0.75),
        ];
        assert_eq!(drawn(&chances, 0.2), Action::Fold);
        assert_eq!(drawn(&chances, 0.25), Action::RaiseTo(300));
        assert_eq!(drawn(&chances, 0.9999), Action::RaiseTo(300));
    }
}

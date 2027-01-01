//! Hands that were played somewhere else, with every card known, looked at with our own eyes: does the council take these players for weak ones, how well
//! do we guess their cards, and how well does our file foresee their moves (`docs/research/runs/real_strong/README.md`)?
//!
//! What somebody did is an observation and no label of good play: nothing learns from it. A player is a number: 0 for the one who is looked at apart
//! (Pluribus, or our own file at a table of ours) and 1 to 5 for the others, who are only ever counted together.

use std::sync::Arc;

use arena::{mix, Agent, View};
use council::account;
use council::agent::{Adviser, Council, Known};
use council::notes::{Notes, GATE};
use lbr::{card_mask, combo_cards, combo_index, ActionProbs, PublicState, Strategy, NUM_COMBOS};
use nlhe::{parse_card, Action, Card, Chips, Config, Deal, EvalRanker, State, Street};
use search::council_river::{Chair, Mix};
use search::floor;
use search::table::RoundRoot;
use serde_json::{json, Value};

use crate::reads::Searcher;
use crate::truth::{whole, Shared};

/// Players at a table.
pub const SEATS: usize = 6;
/// The shares of "any hand" that a guess is tried with.
pub const SHARES: [f64; 6] = [0.0, 0.05, 0.1, 0.2, 0.35, 0.5];
/// A guess counts as if it gave the hand that was there at least this, or one hand would decide every mean. Only a guess with no share of any hand comes
/// so low.
pub const LEAST_HAND: f64 = 1e-6;
/// The same for a move.
pub const LEAST_MOVE: f64 = 1e-3;

const BLINDS: [Chips; 2] = [50, 100];
const STACK: Chips = 10_000;
/// The salt of our frozen councils, for the deals on which a gift is priced.
const SALT: u64 = 1;

/// A hand that was played to its end. Everybody keeps the chair for the session, and the button moves.
#[derive(Clone)]
pub struct Played {
    pub session: u64,
    /// Its place in the session.
    pub place: usize,
    /// Who sits in each chair.
    pub ids: [u32; SEATS],
    pub end: State,
    /// By seat, as bits: who turned the cards up at the showdown.
    pub up: u8,
    /// How many cards of the board were seen.
    pub seen: usize,
}

fn cards(text: &str) -> Option<Vec<Card>> {
    (0..text.len().div_ceil(2)).map(|i| parse_card(text.get(2 * i..2 * i + 2)?)).collect()
}

fn named(cards: &[Card]) -> String {
    cards.iter().flat_map(|&c| [b"23456789TJQKA"[c as usize / 4] as char, b"cdhs"[c as usize % 4] as char]).collect()
}

impl Played {
    /// One line of a file of hands: `{"session", "place", "ids": [6 numbers], "button", "hole": ["AsKd", 6 of them], "board": "2c3d4h",
    /// "moves": ["f", "c", "r250"], "up": [6 of true and false], "end": [the stacks after it, or left out]}`. `c` checks or calls, `r250` raises so that the
    /// bet of the street is 250. Blinds 50 and 100, everybody starts with 10,000. It is played by the rules, and the stacks have to come out right.
    pub fn of_line(line: &str) -> Result<Played, String> {
        let v: Value = serde_json::from_str(line).map_err(|e| e.to_string())?;
        let bad = |what: &str| format!("{what}: not readable");
        let list = |key: &str| v[key].as_array().ok_or_else(|| bad(key));
        let number = |key: &str| v[key].as_u64().ok_or_else(|| bad(key));
        let hole: Option<Vec<[Card; 2]>> = list("hole")?.iter().map(|x| cards(x.as_str()?)?.try_into().ok()).collect();
        let hole = hole.filter(|x| x.len() == SEATS).ok_or_else(|| bad("hole"))?;
        let mut board = v["board"].as_str().and_then(cards).filter(|x| x.len() <= 5).ok_or_else(|| bad("board"))?;
        let seen = board.len();
        // The cards that never came are made up.
        let known = hole.iter().flatten().chain(&board).fold(0u64, |m, &c| m | 1 << c);
        board.extend((0..52 as Card).filter(|c| known >> c & 1 == 0).take(5 - seen));
        let deal = Deal::new(&hole, board.try_into().expect("five cards")).map_err(|_| "a card twice")?;
        let config = Config::new(&[STACK; SEATS], BLINDS[0], BLINDS[1], 0, number("button")? as usize).map_err(|_| "no such table")?;
        let mut end = State::new(&config, deal).map_err(|_| "a card twice")?;
        for word in list("moves")? {
            if end.board().len() > seen {
                return Err("a street without its cards".into());
            }
            let action = match word.as_str().ok_or_else(|| bad("moves"))? {
                "f" => Action::Fold,
                "c" if end.legal_actions().check => Action::Check,
                "c" => Action::Call,
                x => Action::RaiseTo(x.strip_prefix('r').and_then(|x| x.parse().ok()).ok_or_else(|| bad("moves"))?),
            };
            end.apply(action).map_err(|_| format!("{action}: against the rules"))?;
        }
        let stacks = end.final_stacks(&EvalRanker).ok_or("not played to the end")?;
        if let Some(said) = v["end"].as_array() {
            // Somebody else may cut a chip in two when a pot is split.
            if said.len() != SEATS || said.iter().zip(&stacks).any(|(x, &y)| x.as_f64().is_none_or(|x| (x - y as f64).abs() >= 1.0)) {
                return Err(format!("other stacks at the end: {:?}", &stacks[..SEATS]));
            }
        }
        let ids: Option<Vec<u32>> = list("ids")?.iter().map(|x| Some(x.as_u64()? as u32)).collect();
        let ids: [u32; SEATS] = ids.and_then(|x| x.try_into().ok()).ok_or_else(|| bad("ids"))?;
        if (0..SEATS as u32).any(|id| !ids.contains(&id)) {
            return Err("ids: everybody from 0 to 5 once".into());
        }
        let up = list("up")?.iter().enumerate().filter(|x| x.1.as_bool() == Some(true)).fold(0, |m, (seat, _)| m | 1 << seat);
        Ok(Played { session: number("session")?, place: number("place")? as usize, ids, end, up, seen })
    }

    /// The same line back.
    pub fn line(&self) -> String {
        let s = &self.end;
        let word = |a: Action| match a {
            Action::Fold => "f".to_string(),
            Action::Check | Action::Call => "c".to_string(),
            Action::RaiseTo(to) => format!("r{to}"),
        };
        let stacks = s.final_stacks(&EvalRanker).expect("the hand is over");
        json!({
            "session": self.session, "place": self.place, "ids": self.ids, "button": s.button(),
            "hole": (0..SEATS).map(|seat| named(&s.hole_cards(seat))).collect::<Vec<_>>(), "board": named(&s.board()[..self.seen]),
            "moves": s.history().iter().map(|m| word(m.action)).collect::<Vec<_>>(),
            "up": (0..SEATS).map(|seat| self.up >> seat & 1 == 1).collect::<Vec<_>>(), "end": stacks[..SEATS],
        })
        .to_string()
    }

    /// The hand before anybody has moved.
    pub fn start(&self) -> State {
        let s = &self.end;
        let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button());
        State::new(&config.expect("a hand that was played"), *s.deal()).expect("the same cards")
    }

    /// Every state in which somebody had to move, and the move.
    pub fn follow(&self, mut each: impl FnMut(&State, usize, Action)) {
        let mut at = self.start();
        for m in self.end.history() {
            each(&at, m.seat as usize, m.action);
            at.apply(m.action).expect("it was played");
        }
    }

    /// By seat, as bits: who has cards left at a showdown.
    pub fn showdown(&self) -> u8 {
        let live = self.end.active_mask();
        if live.count_ones() >= 2 { live } else { 0 }
    }

    fn known<'a>(&self, adviser: &'a Adviser, from: usize) -> Known<'a> {
        std::array::from_fn(|k| adviser.notes().get(&self.ids[(k + from) % SEATS]))
    }
}

/// Who turns the cards up at the end of a hand, by the usual rule: everybody if somebody still in is all in. Otherwise the last to bet or raise on the river
/// shows first, or else the first from the button on, and then in turn whoever isn't beaten by what already lies there.
pub fn turned_up(end: &State) -> u8 {
    let live = end.active_mask();
    let n = end.num_players();
    if live.count_ones() < 2 {
        return 0;
    }
    if (0..n).any(|seat| live >> seat & 1 == 1 && end.is_all_in(seat)) {
        return live;
    }
    let last = end.history().iter().rev().find(|m| m.street == Street::River && matches!(m.action, Action::RaiseTo(_)));
    let first = last.map_or(end.button() + 1, |m| m.seat as usize);
    let rank = |seat: usize| {
        let all = end.hole_cards(seat).into_iter().chain(end.board().iter().copied());
        all.fold(eval::Hand::new(), |h, c| h.add(eval::Card::from_index(c).expect("a card"))).eval()
    };
    let (mut best, mut up) = (None, 0);
    for seat in (0..n).map(|k| (first + k) % n).filter(|seat| live >> seat & 1 == 1) {
        if best.is_none_or(|x| rank(seat) >= x) {
            best = Some(rank(seat));
            up |= 1 << seat;
        }
    }
    up
}

/// Plays a session of `hands` at a table of ours: `file` in chair 0, `others` in the rest. The deals are numbered from `first`.
pub fn session(file: &Shared, others: &[Agent], seed: u64, session: u64, first: u64, hands: usize) -> Vec<Played> {
    let one = |place: usize| {
        let (_, end) = whole(file, others, seed, first + place as u64, false);
        Played { session, place, ids: std::array::from_fn(|seat| seat as u32), up: turned_up(&end), seen: end.board().len(), end }
    };
    (0..hands).map(one).collect()
}

/// Which of the two this player is counted with: 0 apart, 1 the others.
pub fn side(id: u32) -> usize {
    (id > 0) as usize
}

/// Parts of a session: up to 50 hands, to 100, to 150, and after.
pub const PARTS: usize = 4;

/// What a council saw and would have done behind the chairs of a session. Everything is added up over the chairs.
#[derive(Clone, Default, Debug, PartialEq)]
pub struct Watched {
    /// By [`side`] of the player who is watched, and by the part of the session, before each hand: hands, those in which the council is open against the
    /// player, and those in which the player's play alone says "surely unlike us".
    pub pairs: [[[u32; 3]; PARTS]; 2],
    /// By who is still in against the chair (0 alone, 0 and others, others alone): decisions, those at which the council was open, those at which it would
    /// have left the file with some of its moves, and the chance of that added up.
    pub decisions: [[f64; 4]; 3],
    /// By [`side`]: pairs at the session's end, what is left in their accounts, and the logarithm of the odds that the player isn't like us.
    pub last: [[f64; 3]; 2],
}

impl Watched {
    fn json(&self) -> Value {
        json!({"pairs": self.pairs, "decisions": self.decisions, "last": self.last})
    }
}

/// How well one guess at a player's hand did at the start of a street with two players: for each of [`SHARES`] the bits by which it told the hand that was
/// really there better than "any hand" does, and the bits it believed to tell.
#[derive(Clone, Debug, PartialEq)]
pub struct Guess {
    pub place: usize,
    pub street: usize,
    /// The chair that guesses, and the player whose hand it is.
    pub me: usize,
    pub other: usize,
    pub pot: Chips,
    /// How many hands there could be.
    pub hands: usize,
    pub told: Vec<f64>,
    pub believed: Vec<f64>,
}

/// The bits by which `weights`, one for each of the 1,326 hands, tell the hand `real` better than any hand alike, and those they expect to tell if they are
/// right. Hands with a card in `dead` can't be. The third: how many hands can.
pub fn told(weights: &[f64], dead: u64, real: usize) -> (f64, f64, usize) {
    let live: Vec<f64> = (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & dead == 0).map(|c| weights[c]).collect();
    let all: f64 = live.iter().sum();
    let n = live.len() as f64;
    // A guess without any hand left says nothing.
    let bits = |w: f64| (if all > 0.0 { (w / all).max(LEAST_HAND) } else { 1.0 / n } * n).log2();
    let believed = live.iter().filter(|&&w| w > 0.0).map(|&w| w / all * bits(w)).sum();
    (bits(weights[real]), believed, live.len())
}

/// The starts of a street with two players still in and something to do, with the two.
fn starts(hand: &Played, mut each: impl FnMut(&State, Street, [usize; 2])) {
    let mut street = Street::Preflop;
    hand.follow(|s, _, _| {
        if s.street() != street {
            street = s.street();
            if let Some(two) = RoundRoot::at(&PublicState::new(s), street).and_then(|r| r.heads_up()) {
                each(s, street, two);
            }
        }
    });
}

/// Today's guess of a thinker at each start of a street in a pot of two, by both players: every move read by the file, with each of [`SHARES`] of any hand.
/// `over`: a searcher on the file without a blind share.
pub fn guesses(hand: &Played, over: &Searcher) -> Vec<Guess> {
    assert!(!over.settings().guesses(), "the shares of any hand are put in here");
    let mut out = vec![];
    starts(hand, |s, street, two| {
        for (me, other) in [(two[0], two[1]), (two[1], two[0])] {
            let plain = over.guess_at(&PublicState::new(s), street, me);
            let (mine, theirs, board) = (s.hole_cards(me), s.hole_cards(other), card_mask(s.board()));
            let one = |share: f64| {
                let mut w = plain.seat(other).to_vec();
                floor::prune(&mut w, board, over.settings().prune);
                if share > 0.0 {
                    floor::apply(&mut w, &floor::uniform(), board, share);
                }
                told(&w, board | card_mask(&mine), combo_index(theirs[0], theirs[1]))
            };
            let all: Vec<_> = SHARES.iter().map(|&x| one(x)).collect();
            out.push(Guess {
                place: hand.place, street: street.index(), me, other, pot: s.pot(), hands: all[0].2,
                told: all.iter().map(|x| x.0).collect(), believed: all.iter().map(|x| x.1).collect(),
            });
        }
    });
    out
}

/// The council behind each of `chairs` for one session. It sees what the player there sees, keeps its notes and accounts over the hands in their order, and
/// says what it would do at every decision of that chair; it never plays. `all_up`: every showdown is seen, as at our own tables. Otherwise only the cards that
/// were really turned up. `mixes`: ways to put its models together to a guess of a player's hand, at the starts of [`guesses`] where it is open against the
/// player: their scores as [`Guess::told`].
pub fn watch(hands: &[Played], chairs: &[usize], council: &Arc<Council>, all_up: bool, mixes: &[Mix]) -> (Watched, Vec<Guess>) {
    let (mut out, mut guessed) = (Watched::default(), vec![]);
    let nothing_now = vec![0.0; council.library().len()];
    let surely = (GATE / (1.0 - GATE)).ln();
    let unlike = |notes: &Notes| notes.unlike_us(nothing_now.iter().copied());
    for &chair in chairs {
        let mut adviser = Adviser::new(Arc::clone(council));
        adviser.begin_session(0);
        for hand in hands {
            // Nothing here is drawn from it but the file's own dice.
            let seed = mix(mix(hand.session, hand.place as u64), chair as u64);
            let ids = &hand.ids;
            adviser.begin_hand(&View::new(&hand.start(), chair, seed).with_ids(ids));
            let open = council.open_against(SEATS, chair, &hand.known(&adviser, 0)).map(|x| x.is_some());
            for seat in (0..SEATS).filter(|&x| x != chair) {
                let row = &mut out.pairs[side(ids[seat])][(hand.place / 50).min(PARTS - 1)];
                let style = adviser.notes().get(&ids[seat]).is_some_and(|x| unlike(x) >= surely);
                row.iter_mut().zip([true, open[seat], style]).for_each(|(sum, x)| *sum += x as u32);
            }
            starts(hand, |s, street, two| {
                let Some(other) = two.iter().copied().find(|&x| x != chair).filter(|&x| two.contains(&chair) && open[x]) else { return };
                let file = CouncilsFile(council);
                let reading = Chair::new(council, hand.known(&adviser, hand.end.button()), &file).reads(s, chair, other);
                let (mine, theirs, board) = (s.hole_cards(chair), s.hole_cards(other), card_mask(s.board()));
                let list: Vec<usize> = (0..NUM_COMBOS).filter(|&c| card_mask(&combo_cards(c)) & board == 0).collect();
                let held: Vec<[Card; 2]> = list.iter().map(|&c| combo_cards(c)).collect();
                let one = |mix: &Mix| {
                    let mut w = vec![0.0; NUM_COMBOS];
                    list.iter().zip(mix.weights(&reading, &held)).for_each(|(&c, x)| w[c] = x);
                    told(&w, board | card_mask(&mine), combo_index(theirs[0], theirs[1]))
                };
                let all: Vec<_> = mixes.iter().map(one).collect();
                guessed.push(Guess {
                    place: hand.place, street: street.index(), me: chair, other, pot: s.pot(), hands: all.first().map_or(0, |x| x.2),
                    told: all.iter().map(|x| x.0).collect(), believed: all.iter().map(|x| x.1).collect(),
                });
            });
            hand.follow(|s, seat, _| {
                if seat != chair {
                    return;
                }
                let moves = adviser.chances(&View::new(s, chair, seed).with_ids(ids));
                let mut probs = ActionProbs::new();
                council.file().chances(&PublicState::new(s), s.hole_cards(chair), &mut probs);
                let same = |a: Action| probs.as_slice().iter().filter(|x| x.0 == a).map(|x| x.1).sum::<f64>();
                let left: f64 = moves.iter().map(|&(a, p)| (p - same(a)).max(0.0)).sum();
                let live: Vec<usize> = (0..SEATS).filter(|&x| x != chair && !s.is_folded(x)).map(|x| side(ids[x])).collect();
                let who = if !live.contains(&0) { 2 } else { live.contains(&1) as usize };
                let judged = adviser.judged();
                assert!(judged || left < 1e-9, "a council that is shut plays its file");
                let row = [1.0, judged as u8 as f64, (left > 1e-9) as u8 as f64, left];
                out.decisions[who].iter_mut().zip(row).for_each(|(sum, x)| *sum += x);
            });
            let net = hand.end.payouts(&EvalRanker).expect("the hand is over")[chair];
            let mucked = if all_up { 0 } else { hand.showdown() & !hand.up };
            adviser.end_hand(&View::finished(&hand.end, chair, seed, net).with_ids(ids).with_mucked(mucked));
        }
        for (id, notes) in (0..SEATS as u32).filter_map(|id| Some((id, adviser.notes().get(&id)?))) {
            let row = [1.0, notes.paid(), unlike(notes)];
            out.last[side(id)].iter_mut().zip(row).for_each(|(sum, x)| *sum += x);
        }
    }
    (out, guessed)
}

/// The council's file as anybody's strategy.
struct CouncilsFile<'a>(&'a Council);

impl Strategy for CouncilsFile<'_> {
    fn action_probs(&self, public: &PublicState<'_>, hole: [Card; 2], out: &mut ActionProbs) {
        self.0.file().chances(public, hole, out)
    }
}

/// What everybody at a showdown gave away in the hand by the council's book, less what they won by moves better than our file's, in big blinds
/// ([`account::paid`]): the side of the player, whether the cards were really turned up, and the sum.
pub fn gifts(hand: &Played, council: &Council) -> Vec<(usize, bool, f64)> {
    let live = hand.showdown();
    (0..SEATS).filter(|seat| live >> seat & 1 == 1).map(|seat| (side(hand.ids[seat]), hand.up >> seat & 1 == 1, account::paid(&hand.end, seat, council.file(), SALT))).collect()
}

/// The kinds of move: folding or checking, calling, raising.
pub const KINDS: usize = 3;
/// With the size of a raise: small, middle, large, and more than that or all in.
pub const FINE: usize = KINDS + 3;

/// What kind of move this is, and with its size. A raise before the flop is measured in bets, one after it in pots.
pub fn kind(s: &State, action: Action) -> [usize; 2] {
    let Action::RaiseTo(to) = action else {
        return if action == Action::Call { [1; 2] } else { [0; 2] };
    };
    let seat = s.current_player().expect("somebody to move");
    if to >= s.stacks()[seat] + s.bets()[seat] {
        return [2, FINE - 1];
    }
    let (now, mine) = (s.max_bet() as f64, s.bets()[seat] as f64);
    let (size, lines) = match s.street() {
        Street::Preflop => (to as f64 / now, [2.75, 4.5, f64::INFINITY]),
        _ => ((to as f64 - now) / (s.pot() as f64 + now - mine), [0.4, 0.8, 1.3]),
    };
    [2, lines.iter().position(|&line| size <= line).map_or(FINE - 1, |k| 2 + k)]
}

/// One move and what the files said of it.
#[derive(Clone, Debug, PartialEq)]
pub struct Foreseen {
    pub place: usize,
    pub street: usize,
    pub side: usize,
    pub kind: usize,
    /// For each file: the logarithm (base 2) of the chance it gave to a move of this kind with the hand that was held, what that would be on average if the
    /// file were right, and the same two with the size of a raise ([`FINE`]).
    pub by: Vec<[f64; 4]>,
    /// For each file the chances themselves: a check or a fold, a call, a bet or a raise.
    pub chances: Vec<[f64; KINDS]>,
    /// How many are still in the hand, and whether there is a bet to answer.
    pub left: usize,
    pub asked: bool,
}

/// How well each of `files` foresees every move of a hand, given the cards that the player really held.
pub fn foresee(hand: &Played, files: &[Shared]) -> Vec<Foreseen> {
    let mut out = vec![];
    hand.follow(|s, seat, action| {
        let did = kind(s, action);
        let by = |file: &Shared| {
            let mut probs = ActionProbs::new();
            file.action_probs(&PublicState::new(s), s.hole_cards(seat), &mut probs);
            let mut sums = [[0.0; FINE]; 2];
            for &(a, p) in probs.as_slice() {
                let k = kind(s, a);
                sums[0][k[0]] += p.max(0.0);
                sums[1][k[1]] += p.max(0.0);
            }
            let all: f64 = sums[0].iter().sum();
            let bits = |p: f64| (p / all).max(LEAST_MOVE).log2();
            let mean = |row: &[f64; FINE]| row.iter().filter(|&&p| p > 0.0).map(|&p| p / all * bits(p)).sum::<f64>();
            ([bits(sums[0][did[0]]), mean(&sums[0]), bits(sums[1][did[1]]), mean(&sums[1])], std::array::from_fn(|k| sums[0][k] / all))
        };
        let (by, chances) = files.iter().map(by).unzip();
        let left = (0..s.num_players()).filter(|&x| !s.is_folded(x)).count();
        out.push(Foreseen { place: hand.place, street: s.street().index(), side: side(hand.ids[seat]), kind: did[0], by, chances, left, asked: s.max_bet() > s.bets()[seat] });
    });
    out
}

/// Everything about one session, as a line for the reader. `chairs`: behind whom the council looks on. Without a searcher nobody's cards are guessed.
pub struct Look {
    pub over: Option<Arc<Searcher>>,
    pub council: Option<Arc<Council>>,
    pub files: Vec<Shared>,
    pub chairs: Vec<usize>,
    pub mixes: Vec<Mix>,
}

impl Look {
    pub fn session(&self, hands: &[Played]) -> Value {
        let short = |x: &f64| (x * 1e5).round() / 1e5;
        let row = |g: &Guess, who: &Played| json!([g.place, g.street, g.me, g.other, side(who.ids[g.me]), side(who.ids[g.other]), g.pot, g.hands, g.told.iter().map(short).collect::<Vec<_>>(), g.believed.iter().map(short).collect::<Vec<_>>()]);
        let rows = |all: &[Guess]| all.iter().map(|g| row(g, hands.iter().find(|h| h.place == g.place).expect("one of these hands"))).collect::<Vec<_>>();
        let guessed: Vec<Guess> = self.over.iter().flat_map(|over| hands.iter().flat_map(|h| guesses(h, over))).collect();
        let moves: Vec<Value> = hands.iter().flat_map(|h| foresee(h, &self.files))
            .map(|f| json!([f.place, f.street, f.side, f.kind, f.by.iter().map(|x| x.each_ref().map(short)).collect::<Vec<_>>(), f.chances.iter().map(|x| x.each_ref().map(short)).collect::<Vec<_>>(), f.left, f.asked as u8])).collect();
        let shown = hands.iter().filter(|h| h.showdown() != 0).fold([0u32; 4], |x, h| {
            let (live, up) = (h.showdown(), h.up);
            [x[0] + 1, x[1] + live.count_ones(), x[2] + up.count_ones(), x[3] + (turned_up(&h.end) == up) as u32]
        });
        let mut out = json!({"session": hands[0].session, "hands": hands.len(), "showdowns": shown, "guesses": rows(&guessed), "moves": moves});
        if let Some(council) = &self.council {
            out["gifts"] = json!(hands.iter().flat_map(|h| gifts(h, council)).map(|(s, up, x)| json!([s, up, short(&x)])).collect::<Vec<_>>());
            for (name, all_up) in [("turned up", false), ("all seen", true)] {
                let (watched, guessed) = watch(hands, &self.chairs, council, all_up, &self.mixes);
                let mut one = watched.json();
                one["guesses"] = json!(rows(&guessed));
                out[name] = one;
            }
        }
        out
    }
}

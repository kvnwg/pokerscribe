//! One recorded hand of a real table, played again by the rules. The lines come from `docs/research/runs/council/big_bets/pull.py`; they stay out of the
//! repo, and people are hashes in them. What somebody did is an observation and no label of good play.

use council::cards::{mask, Starts};
use council::people::Moods;
use council::spot::{Did, Seen, SEATS};
use folk::past::{entered, Past};
use nlhe::{parse_card, Action, Card, Chips, Config, Deal, EvalRanker, State};

/// Chips in a big blind.
pub const BB: Chips = 100;
/// So many chips a raise may be off by rounding.
const ROUNDING: Chips = 2;

pub struct Recorded {
    pub table: u64,
    /// Seconds from 1 July 2009.
    pub time: u32,
    pub people: [u64; SEATS],
    /// The hand before the first move. Hidden cards are made up, because the rules need some: nobody may read them.
    pub start: State,
    /// Which hands were turned up.
    pub shown: [bool; SEATS],
    pub moves: Vec<Action>,
    /// Won or lost by each, in big blinds.
    pub nets: [f32; SEATS],
    /// Who put chips in before the flop by choice.
    pub entered: [bool; SEATS],
}

/// A move of a line.
enum Said {
    Fold,
    Stay,
    To(Chips),
}

fn cards(text: &str) -> Option<Vec<Card>> {
    (0..text.len() / 2).map(|i| parse_card(text.get(2 * i..2 * i + 2)?)).collect()
}

fn six<T: Copy>(text: &str, read: impl Fn(&str) -> Option<T>) -> Option<[T; SEATS]> {
    text.split(' ').map(read).collect::<Option<Vec<T>>>()?.try_into().ok()
}

/// The move by the rules, or why there is none.
fn legal(s: &State, said: &Said) -> Result<Action, &'static str> {
    let may = s.legal_actions();
    match *said {
        Said::Fold if may.fold => Ok(Action::Fold),
        Said::Fold => Err("a fold for free"),
        Said::Stay if may.check => Ok(Action::Check),
        Said::Stay => Ok(Action::Call),
        Said::To(to) => {
            let range = may.raise.ok_or("a raise that isn't allowed")?;
            let near = to.clamp(range.min_to, range.max_to);
            if near.abs_diff(to) > ROUNDING {
                return Err("a raise of no allowed size");
            }
            Ok(Action::RaiseTo(if range.max_to - near <= ROUNDING { range.max_to } else { near }))
        }
    }
}

impl Recorded {
    /// Reads and plays a line, or says why that doesn't work.
    pub fn of_line(line: &str) -> Result<Recorded, &'static str> {
        let parts: Vec<&str> = line.trim_end().split('|').collect();
        let [table, time, _, people, stacks, small, shown, board, won, moves] = parts[..] else { return Err("not a line") };
        let hash = |x: &str| u64::from_str_radix(x, 16).ok();
        let number = |x: &str| x.parse::<Chips>().ok();
        let read = || Some((hash(table)?, time.parse().ok()?, six(people, hash)?, six(stacks, number)?, number(small)?));
        let (table, time, people, stacks, small) = read().ok_or("not readable")?;
        let up = six(shown, |x| Some(if x == "--" { None } else { Some(<[Card; 2]>::try_from(cards(x)?).ok()?) })).ok_or("not readable")?;
        let board = if board == "-" { vec![] } else { cards(board).ok_or("not readable")? };
        // Made up cards for all that nobody saw.
        let known = board.iter().chain(up.iter().flatten().flatten()).fold(0, |m, &c| m | 1 << c);
        let mut free = (0..52).filter(|&c: &Card| known & (1 << c) == 0);
        let mut card = || free.next().expect("cards enough");
        let hole = up.map(|x| x.unwrap_or_else(|| [card(), card()]));
        let five: Vec<Card> = (0..5).map(|i| board.get(i).copied().unwrap_or_else(&mut card)).collect();
        let deal = Deal::new(&hole, five.try_into().expect("five cards")).map_err(|_| "a card twice")?;
        let config = Config::new(&stacks, small, BB, 0, SEATS - 1).map_err(|_| "no such table")?;
        let start = State::new(&config, deal).map_err(|_| "a card twice")?;

        let (mut at, mut played) = (start.clone(), vec![]);
        for word in moves.split(' ') {
            let mut x = word.split(':');
            let seat: usize = x.next().and_then(|x| x.parse().ok()).ok_or("not readable")?;
            let said = match (x.next(), x.next()) {
                (Some("f"), None) => Said::Fold,
                (Some("c"), None) => Said::Stay,
                (Some("r"), Some(to)) => Said::To(number(to).ok_or("not readable")?),
                _ => return Err("not readable"),
            };
            if at.current_player() != Some(seat) {
                return Err("somebody else's turn");
            }
            if at.board().len() > board.len() {
                return Err("a street without its cards");
            }
            let action = legal(&at, &said)?;
            at.apply(action).map_err(|_| "against the rules")?;
            played.push(action);
        }
        if at.current_player().is_some() {
            return Err("not played to the end");
        }
        let won = if won == "-" { None } else { Some(six(won, number).ok_or("not readable")?) };
        Ok(Recorded {
            table,
            time,
            people,
            shown: up.map(|x| x.is_some()),
            moves: played,
            nets: nets(&at, won, &up),
            entered: std::array::from_fn(|seat| entered(at.history(), seat)),
            start,
        })
    }

    /// The hand before each move, and the move.
    pub fn follow(&self, mut each: impl FnMut(usize, &State, Action)) {
        let mut at = self.start.clone();
        for (i, &action) in self.moves.iter().enumerate() {
            each(i, &at, action);
            at.apply(action).expect("it was played before");
        }
    }

    pub fn seat_of(&self, person: u64) -> Option<usize> {
        self.people.iter().position(|&x| x == person)
    }
}

/// What everybody won or lost, in big blinds, as far as the record says: what they put in less what came back.
fn nets(end: &State, won: Option<[Chips; SEATS]>, up: &[Option<[Card; 2]>; SEATS]) -> [f32; SEATS] {
    let all = end.committed();
    let bb = |x: i64| x as f32 / BB as f32;
    let live: Vec<usize> = (0..SEATS).filter(|&i| !end.is_folded(i)).collect();
    let by_rules = won.is_none() && (live.len() < 2 || live.iter().all(|&i| up[i].is_some()));
    if by_rules {
        return end.payouts(&EvalRanker).expect("the hand is over").map(bb);
    }
    std::array::from_fn(|i| {
        let most = (0..SEATS).filter(|&j| j != i).map(|j| all[j]).max().unwrap_or(0);
        match won {
            Some(won) => bb(won[i] as i64 - all[i].min(most) as i64),
            // Nobody knows who won it.
            None if end.is_folded(i) => bb(-(all[i] as i64)),
            None => 0.0,
        }
    })
}

/// How big the bet is that the player to act faces: what they have to add over the pot before it, and only chips they can win or lose. `None`: it is free.
pub fn size(s: &State) -> Option<f64> {
    let me = s.current_player()?;
    let owed = (s.max_bet() - s.bets()[me]).min(s.stacks()[me]);
    if owed == 0 {
        return None;
    }
    let mine = s.committed()[me];
    let pot: Chips = s.committed().iter().map(|&x| x.min(mine + owed)).sum();
    Some(owed as f64 / (pot - owed) as f64)
}

/// Players still in, the one to act among them.
pub fn still_in(s: &State) -> usize {
    s.active_mask().count_ones() as usize
}

/// Somebody's moves in a hand, as the council's notes have them, and the cards they turned up.
pub struct Look {
    pub seen: Vec<Seen>,
    /// The board when they last acted, and at the end: hands with a card of it are out of the question.
    pub board: Vec<Card>,
    pub shown: Option<[Card; 2]>,
}

impl Look {
    pub fn at(hand: &Recorded, seat: usize, moods: &Moods) -> Look {
        let (mut seen, mut board, mut end) = (vec![], vec![], hand.start.clone());
        hand.follow(|_, s, action| {
            if s.current_player() == Some(seat) {
                seen.push(Seen::new(s, action).feeling(moods));
            }
            if s.board().len() > board.len() {
                board = s.board().to_vec();
            }
            end = s.clone();
        });
        let last = *hand.moves.last().expect("a move");
        let folded = end.is_folded(seat) || (end.current_player() == Some(seat) && Did::of(last) == Did::Fold);
        let shown = (hand.shown[seat] && !folded).then(|| hand.start.hole_cards(seat));
        Look { seen, board, shown }
    }

    pub fn dead(&self) -> u64 {
        mask(&self.board)
    }
}

/// Somebody who has sat for these hands, the last of them last.
pub fn moods<'a>(hands: impl Iterator<Item = &'a Recorded>, person: u64) -> Moods {
    let mut past = Past::default();
    for hand in hands {
        let seat = hand.seat_of(person).expect("they played it");
        past.add(hand.nets[seat], hand.entered[seat]);
    }
    past.moods()
}

/// By hand: the chance that somebody whose hands are weighed so holds none of its cards.
pub fn leaves(weights: &[f64]) -> Vec<f64> {
    let hands = &Starts::get().hands;
    let (mut by_card, mut all) = ([0.0; 52], 0.0);
    for (h, w) in hands.iter().zip(weights) {
        h.iter().for_each(|&c| by_card[c as usize] += w);
        all += w;
    }
    hands.iter().zip(weights).map(|(h, w)| ((all - by_card[h[0] as usize] - by_card[h[1] as usize] + w) / all).max(0.0)).collect()
}

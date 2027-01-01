//! Hands dealt for a spot and played out, for the council as a fixed strategy.
//!
//! The deals of a spot come from one stream, whose dice know the public hand and the salt and never
//! our cards. A deal holds the others' cards and the board to come, drawn as if we held nothing; it
//! counts for every hand of ours that shares no card with it. That is the right chance for the others'
//! cards given ours, and one stream then serves every hand we could hold.
//!
//! Many ways to play go down a dealt hand together ([`Way`]: a hand of ours, the move being tried and
//! how we play on). They part only where we act differently, and only the showdown is counted one by
//! one. The others' dice depend on the deal and their turn alone, so a way ends the same
//! whichever others go along with it.

use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Deal, EvalRanker, HandRanker, State};

use crate::cards::{mask, Starts, HANDS};
use crate::dice::{mix, Dice};
use crate::models::{Drawer, Held, Model};
use crate::people::Moods;
use crate::again::Again;
use crate::playout::{counted, lost, ANEW, BY_FILE, PLANS};
use crate::spot::{Facts, SEATS};
use crate::File;

/// One dealt hand.
pub struct Dealt<'a> {
    /// The spot with these cards; ours in it stand for nothing.
    pub at: State,
    /// Who plays each seat still in. `None` there: a copy of our file, or of [`Round::guests`].
    them: [Option<&'a Model>; SEATS],
    /// The cards a hand of ours can't hold.
    cards: u64,
    seed: u64,
    /// What each player's hand is to them, by seat and street, once looked at.
    held: Vec<((usize, usize), Held)>,
    /// What each player has been through at the table, by seat; 0 if nobody knows.
    moods: [Moods; SEATS],
}

impl Dealt<'_> {
    /// The same hand among players with these moods.
    pub(crate) fn feeling(self, moods: [Moods; SEATS]) -> Self {
        Dealt { moods, ..self }
    }

    pub fn clashes(&self, hand: u64) -> bool {
        self.cards & hand != 0
    }

    /// The dice of seat `p` for its `turn`-th move after the spot.
    pub(crate) fn dice(&self, p: usize, turn: u8) -> Dice {
        Dice::new(mix(self.seed, (p as u64) << 8 | turn as u64))
    }

    /// What the model in seat `p` does at `s`, this hand as it went on.
    pub(crate) fn acts(&mut self, s: &State, p: usize, dice: &mut Dice) -> Action {
        let model = self.them[p].expect("everybody still in has a model");
        let (street, seed) = (s.street().index(), self.seed);
        let at = self.held.iter().position(|x| x.0 == (p, street)).unwrap_or_else(|| {
            let mut dice = Dice::new(mix(seed ^ 0x4E1D, (p as u64) << 8 | street as u64));
            self.held.push(((p, street), model.hold(s.hole_cards(p), s.board(), &mut dice)));
            self.held.len() - 1
        });
        model.act_feeling(s, &self.held[at].1, &self.moods[p], dice)
    }
}

/// Draws that clash are thrown away; after this many a clashing hand is replaced by any other.
const TRIES: u32 = 200;

/// The deal at `s` that `seed` gives. `draw` picks who seat `live[k]` is and what they may hold.
pub fn dealt<'a, 'd>(
    s: &State,
    live: &[usize],
    seed: u64,
    mut draw: impl FnMut(usize, &mut Dice) -> (Option<&'a Model>, &'d Drawer),
) -> Dealt<'a> {
    let starts = Starts::get();
    let mut dice = Dice::new(seed);
    let board = mask(s.board());
    let mut hole = s.deal().hole;
    let mut them = [None; SEATS];
    let mut tries = 0;
    let mut used = 'again: loop {
        let mut used = board;
        tries += 1;
        for (k, &seat) in live.iter().enumerate() {
            let (who, hands) = draw(k, &mut dice);
            let mut hand = hands.at(dice.unit());
            while (tries > TRIES || hands.total() <= 0.0) && used & mask(&hand) != 0 {
                hand = starts.hands[dice.below(HANDS)];
            }
            if used & mask(&hand) != 0 {
                continue 'again;
            }
            used |= mask(&hand);
            (them[seat], hole[seat]) = (who, hand);
        }
        break used;
    };
    let mut full = [0; 5];
    for (k, card) in full.iter_mut().enumerate() {
        *card = s.board().get(k).copied().unwrap_or_else(|| dice.card(&mut used));
    }
    // The rest of the deal is never looked at: us and those who folded.
    let mut spare = (0..52 as Card).filter(|c| used & 1 << c == 0);
    for seat in (0..s.num_players()).filter(|p| !live.contains(p)) {
        hole[seat] = [spare.next().expect("a card"), spare.next().expect("a card")];
    }
    Dealt {
        at: s.with_deal(Deal { hole, board: full }).expect("different cards"),
        them,
        cards: used,
        seed: mix(seed, 0xABCD),
        held: vec![],
        moods: Default::default(),
    }
}

/// One way for us to play a dealt hand.
#[derive(Clone, Copy, Debug)]
pub struct Way {
    /// Which of the hands asked about.
    pub hand: u32,
    /// How we play on, one of [`PLANS`], [`BY_FILE`] or [`ANEW`].
    pub plan: u8,
    /// Where the result goes.
    pub to: u32,
    /// The next move: at first the one being tried.
    pub next: Action,
}

/// Our hands on the boards of the deal being played.
pub struct Ours<'a> {
    hands: &'a [[Card; 2]],
    /// [`crate::fixed::Weighing::real_draws`].
    real_draws: bool,
    /// What a hand is to the plans, by street. Not a number until it is asked for.
    worth: [Vec<f64>; 4],
    /// At the showdown; 0 until it is asked for.
    rank: Vec<u32>,
    /// [`crate::fixed::Weighing::boards`].
    boards: u32,
}

impl<'a> Ours<'a> {
    pub fn new(hands: &'a [[Card; 2]], real_draws: bool) -> Ours<'a> {
        Ours {
            hands,
            real_draws,
            worth: std::array::from_fn(|_| vec![f64::NAN; hands.len()]),
            rank: vec![0; hands.len()],
            boards: 0,
        }
    }

    /// Where everybody is all in before the river, the mean of so many boards counts, and with one card to come that of every card. 0: the board that was dealt.
    pub fn on_boards(self, boards: u32) -> Ours<'a> {
        Ours { boards, ..self }
    }

    /// Another deal: the streets after `street` get other cards.
    fn forget(&mut self, street: usize) {
        self.worth[street + 1..].iter_mut().for_each(|w| w.fill(f64::NAN));
        self.rank.fill(0);
    }

    fn worth(&mut self, s: &State, hand: usize) -> f64 {
        let x = &mut self.worth[s.street().index()][hand];
        if x.is_nan() {
            let starts = Starts::get();
            let cards = self.hands[hand];
            *x = if s.board().is_empty() { starts.place[starts.at(cards)] } else { counted(self.real_draws, cards, s.board()) };
        }
        *x
    }

    fn rank(&mut self, board: &[Card], hand: usize) -> u32 {
        let x = &mut self.rank[hand];
        if *x == 0 {
            *x = rank(self.hands[hand], board);
        }
        *x
    }
}

fn rank([a, b]: [Card; 2], board: &[Card]) -> u32 {
    EvalRanker.rank7(&[a, b, board[0], board[1], board[2], board[3], board[4]])
}

/// Everybody's strength at a showdown, known beforehand: by each seat's first card.
struct Known([(Card, u32); SEATS]);

impl HandRanker for Known {
    fn rank7(&self, cards: &[Card; 7]) -> u32 {
        self.0.iter().find(|x| x.0 == cards[0]).expect("a seat's cards").1
    }
}

/// Plays `ways` of the player `us` down one dealt hand. Everybody else is a model, and we play on by
/// the plans, one of which may be our own file; or, with `file`, everybody plays on by our file.
pub struct Round<'t, 'a> {
    pub us: usize,
    pub deal: &'t mut Dealt<'a>,
    pub ours: &'t mut Ours<'a>,
    pub file: Option<&'t dyn File>,
    /// Our file for the ways with the plan [`BY_FILE`], where the others are models.
    pub own: Option<&'t dyn File>,
    /// Who is asked at each later decision of ours, for the ways with the plan [`ANEW`].
    pub anew: Option<&'t Again<'t>>,
    /// Who plays the seats without a model where the others have one ([`crate::fixed::Others::with_guests`]).
    pub guests: Option<&'t dyn File>,
    /// Our chips at the end, by [`Way::to`].
    pub results: &'t mut [i32],
    pub probs: &'t mut ActionProbs,
}

impl Round<'_, '_> {
    pub fn play(&mut self, ways: &mut [Way]) {
        self.ours.forget(self.deal.at.street().index());
        let at = self.deal.at.clone();
        self.part(at, ways, [0; SEATS]);
    }

    fn write(&mut self, ways: &[Way], chips: i32) {
        ways.iter().for_each(|w| self.results[w.to as usize] = chips);
    }

    /// Everybody makes their next move at `s`, where it is our turn.
    fn part(&mut self, s: State, mut ways: &mut [Way], turns: [u8; SEATS]) {
        while let Some(first) = ways.first() {
            let action = first.next;
            let mut same = 1;
            for i in 1..ways.len() {
                if ways[i].next == action {
                    ways.swap(i, same);
                    same += 1;
                }
            }
            let (group, rest) = ways.split_at_mut(same);
            if action == Action::Fold {
                self.write(group, lost(&s, self.us) as i32);
            } else {
                let mut after = s.clone();
                after.apply(action).expect("a legal move");
                self.follow(after, group, turns);
            }
            ways = rest;
        }
    }

    /// The hand goes on from `s`, the same for all of `ways`, until we act differently.
    fn follow(&mut self, mut s: State, ways: &mut [Way], mut turns: [u8; SEATS]) {
        while let Some(p) = s.current_player() {
            turns[p] += 1;
            let mut dice = self.deal.dice(p, turns[p]);
            let action = if p != self.us {
                self.theirs(&s, p, &mut dice)
            } else {
                self.next(&s, ways, &mut dice);
                let action = ways[0].next;
                if ways.iter().any(|w| w.next != action) {
                    return self.part(s, ways, turns);
                }
                if action == Action::Fold {
                    return self.write(ways, lost(&s, self.us) as i32);
                }
                action
            };
            s.apply(action).expect("a legal move");
        }
        self.end(&s, ways);
    }

    fn theirs(&mut self, s: &State, p: usize, dice: &mut Dice) -> Action {
        let hand = s.hole_cards(p);
        if let Some(file) = self.file.or(self.guests.filter(|_| self.deal.them[p].is_none())) {
            self.probs.clear();
            file.chances(&PublicState::new(s), hand, self.probs);
            return self.probs.sample(dice.unit()).expect("the file has a move");
        }
        self.deal.acts(s, p, dice)
    }

    /// Fills in what each of `ways` does at `s`.
    fn next(&mut self, s: &State, ways: &mut [Way], dice: &mut Dice) {
        if let Some(file) = self.file {
            let u = dice.unit();
            for w in ways {
                self.probs.clear();
                file.chances(&PublicState::new(s), self.ours.hands[w.hand as usize], self.probs);
                w.next = self.probs.sample(u).expect("the file has a move");
            }
            return;
        }
        let luck = (dice.unit(), dice.unit());
        // Our own file among the plans, by the same dice: the other plans play as they would without it.
        if ways.iter().any(|w| w.plan == BY_FILE) {
            let own = self.own.expect("our file, for the ways that play on by it");
            let mut by_it: Vec<&mut Way> = ways.iter_mut().filter(|w| w.plan == BY_FILE).collect();
            let hands: Vec<[Card; 2]> = by_it.iter().map(|w| self.ours.hands[w.hand as usize]).collect();
            own.chances_of_each(&PublicState::new(s), &hands, self.probs, &mut |i, probs| {
                by_it[i].next = probs.sample(luck.0).expect("the file has a move");
            });
        }
        if ways.iter().any(|w| w.plan == ANEW) {
            let anew = self.anew.expect("somebody to ask, for the ways that ask again");
            let mut again: Vec<&mut Way> = ways.iter_mut().filter(|w| w.plan == ANEW).collect();
            let hands: Vec<usize> = again.iter().map(|w| w.hand as usize).collect();
            again.iter_mut().zip(anew.moves(s, &hands)).for_each(|(w, action)| w.next = action);
        }
        if ways.iter().all(|w| w.plan >= BY_FILE) {
            return;
        }
        let f = Facts::of(s);
        if let [w] = ways {
            w.next = PLANS[w.plan as usize].act(s, &f, self.ours.worth(s, w.hand as usize), luck);
            return;
        }
        let moves = PLANS.each_ref().map(|plan| plan.moves(s, &f, luck));
        for w in ways.iter_mut().filter(|w| w.plan < BY_FILE) {
            w.next = moves[w.plan as usize].with(self.ours.worth(s, w.hand as usize));
        }
    }

    /// Everybody is all in at `s` and only `lay` cards of the board lay there then. Which others would come has nothing to do with what anybody did, so the mean over many boards says the
    /// same as the one that was dealt, with less luck.
    fn all_in(&mut self, s: &State, lay: usize, ways: &[Way]) {
        let (us, left) = (self.us, s.active_mask());
        let them: Vec<usize> = (0..s.num_players()).filter(|&p| p != us && left & 1 << p != 0).collect();
        let mut done: Vec<(u32, i32)> = vec![];
        for w in ways {
            let chips = done.iter().find(|x| x.0 == w.hand).map(|x| x.1).unwrap_or_else(|| {
                // What can still come: not the others' cards, nor ours. So a hand of ours meets the same boards whichever others are asked about beside it.
                let hand = self.ours.hands[w.hand as usize];
                let gone = self.deal.cards & !mask(s.board()) | mask(&s.board()[..lay]) | mask(&hand);
                let mut known = Known([(255, 0); SEATS]);
                let mut count = |board: &[Card; 5]| {
                    them.iter().for_each(|&p| known.0[p] = (s.hole_cards(p)[0], rank(s.hole_cards(p), board)));
                    known.0[us] = (s.hole_cards(us)[0], rank(hand, board));
                    s.payouts(&known).expect("the hand is over")[us] as i64
                };
                let mut board: [Card; 5] = s.board().try_into().expect("a whole board");
                let (mut sum, mut n) = (0, 0);
                if lay == 4 {
                    for c in (0..52 as Card).filter(|c| gone & 1 << c == 0) {
                        board[4] = c;
                        sum += count(&board);
                        n += 1;
                    }
                } else {
                    for k in 0..self.ours.boards {
                        let (mut dice, mut used) = (Dice::new(mix(self.deal.seed ^ 0xB0A2D5, k as u64)), gone);
                        board[lay..].iter_mut().for_each(|c| *c = dice.card(&mut used));
                        sum += count(&board);
                        n += 1;
                    }
                }
                let chips = (sum as f64 / n as f64).round() as i32;
                done.push((w.hand, chips));
                chips
            });
            self.results[w.to as usize] = chips;
        }
    }

    /// The hand is over at `s`: counts our chips with each hand.
    fn end(&mut self, s: &State, ways: &[Way]) {
        let us = self.us;
        let left = s.active_mask();
        if left.count_ones() == 1 {
            let chips = s.payouts(&EvalRanker).expect("the hand is over")[us];
            return self.write(ways, chips as i32);
        }
        // How many cards lay there when somebody moved for the last time.
        let lay = s.history().last().map_or(5, |m| [0, 3, 4, 5][m.street.index()]);
        if self.ours.boards > 0 && lay < 5 {
            return self.all_in(s, lay, ways);
        }
        let mut known = Known([(255, 0); SEATS]);
        for p in (0..s.num_players()).filter(|&p| p != us && left & 1 << p != 0) {
            let hand = s.hole_cards(p);
            known.0[p] = (hand[0], rank(hand, s.board()));
        }
        let them: Vec<u32> = known.0.iter().map(|x| x.1).filter(|&x| x > 0).collect();
        // Only who beats whom counts, so a few cases stand for all our hands.
        let mut cases = [i32::MIN; 3usize.pow(SEATS as u32 - 1)];
        for w in ways {
            let mine = self.ours.rank(s.board(), w.hand as usize);
            let case = them.iter().fold(0, |case, x| case * 3 + (mine.cmp(x) as i32 + 1) as usize);
            let chips = &mut cases[case];
            if *chips == i32::MIN {
                known.0[us] = (s.hole_cards(us)[0], mine);
                *chips = s.payouts(&known).expect("the hand is over")[us] as i32;
            }
            self.results[w.to as usize] = *chips;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::models::{library_with, Kind};
    use lbr::Strategy;
    use nlhe::Config;

    /// Plays by the hand's strength, mixes, and raises to a size that no plan knows.
    struct Ladder;

    impl Strategy for Ladder {
        fn action_probs(&self, public: &PublicState<'_>, hand: [Card; 2], out: &mut ActionProbs) {
            let (legal, starts) = (public.legal_actions(), Starts::get());
            let x = if public.board().is_empty() { 1.0 - starts.place[starts.at(hand)] } else { counted(false, hand, public.board()) };
            let raise = if legal.raise.is_some() { x * x * 0.6 } else { 0.0 };
            if legal.check {
                out.push(Action::Check, 1.0 - raise);
            } else {
                out.push(Action::Fold, (1.0 - raise) * (1.0 - x));
                out.push(Action::Call, (1.0 - raise) * x);
            }
            if let Some(r) = legal.raise {
                out.push(Action::RaiseTo((r.min_to + 137).min(r.max_to)), raise);
            }
        }
    }

    impl File for Ladder {}

    /// The same hand played out alone, move by move, where we play on by the file.
    fn alone(deal: &Dealt<'_>, us: usize, hand: [Card; 2], first: Action) -> i32 {
        let mut cards = *deal.at.deal();
        cards.hole[us] = hand;
        let mut spare = (0..52 as Card).filter(|c| (deal.cards | mask(&hand)) & 1 << c == 0);
        for seat in (0..SEATS).filter(|&p| p != us && deal.them[p].is_none()) {
            cards.hole[seat] = [spare.next().unwrap(), spare.next().unwrap()];
        }
        let mut s = deal.at.with_deal(cards).expect("different cards");
        s.apply(first).expect("a legal move");
        let mut turns = [0u64; SEATS];
        while let Some(p) = s.current_player() {
            turns[p] += 1;
            let mut dice = Dice::new(mix(deal.seed, (p as u64) << 8 | turns[p]));
            let action = if p == us {
                let mut probs = ActionProbs::new();
                Ladder.chances(&PublicState::new(&s), hand, &mut probs);
                probs.sample(dice.unit()).unwrap()
            } else {
                let street = s.street().index() as u64;
                let model = deal.them[p].unwrap();
                let held = model.hold(s.hole_cards(p), s.board(), &mut Dice::new(mix(deal.seed ^ 0x4E1D, (p as u64) << 8 | street)));
                model.act_feeling(&s, &held, &deal.moods[p], &mut dice)
            };
            if p == us && action == Action::Fold {
                return lost(&s, us) as i32;
            }
            s.apply(action).unwrap();
        }
        s.payouts(&EvalRanker).unwrap()[us] as i32
    }

    /// Our own file as a fifth plan: it plays a hand out as if it were alone, and the four beside it play as they do without it.
    #[test]
    fn our_file_plays_on_as_it_would_alone_and_disturbs_no_plan() {
        let library = library_with(&[Kind::Learned, Kind::Invented], 1, None, None);
        let game = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        let anything = Drawer::new([1.0; HANDS].into_iter());
        let (mut counted_ways, mut after_the_flop, mut parted) = (0, 0, 0);
        for number in 0..40u64 {
            let mut s = State::from_seed(&game, 1_318_841_000 + number);
            let mut dice = Dice::new(number);
            while let Some(us) = s.current_player() {
                let live: Vec<usize> = (0..6).filter(|&p| p != us && !s.is_folded(p)).collect();
                let hands: Vec<[Card; 2]> = (0..6).map(|_| Starts::get().hands[dice.below(HANDS)]).filter(|h| mask(h) & mask(s.board()) == 0).collect();
                let deal = || {
                    dealt(&s, &live, mix(number, 77), |k, dice| (Some(&library[k % 2][dice.below(library[k % 2].len())]), &anything))
                };
                let with = deal();
                let hands: Vec<[Card; 2]> = hands.into_iter().filter(|h| !with.clashes(mask(h))).collect();
                let moves: Vec<Action> = crate::rule::moves(&s).into_iter().filter(|a| *a != Action::Fold).collect();
                let lines = PLANS.len() + 1;
                let all: Vec<Way> = (0..hands.len() * moves.len() * lines)
                    .map(|to| Way { hand: (to / lines / moves.len()) as u32, plan: (to % lines) as u8, to: to as u32, next: moves[to / lines % moves.len()] })
                    .collect();
                let play = |mut ways: Vec<Way>, own: Option<&dyn File>| {
                    let mut deal = deal();
                    let mut results = vec![i32::MIN; all.len()];
                    let (mut ours, mut probs) = (Ours::new(&hands, false), ActionProbs::new());
                    Round { us, deal: &mut deal, ours: &mut ours, file: None, own, anew: None, guests: None, results: &mut results, probs: &mut probs }.play(&mut ways);
                    results
                };
                let five = play(all.clone(), Some(&Ladder));
                let four = play(all.iter().copied().filter(|w| w.plan != BY_FILE).collect(), None);
                for w in &all {
                    let to = w.to as usize;
                    if w.plan == BY_FILE {
                        assert_eq!(five[to], alone(&with, us, hands[w.hand as usize], w.next), "{:?} at {}", w, s.board().len());
                        counted_ways += 1;
                        after_the_flop += !s.board().is_empty() as usize;
                        parted += (0..PLANS.len()).all(|k| five[to - 1 - k] != five[to]) as usize;
                    } else {
                        assert_eq!(five[to], four[to], "a plan beside our file");
                    }
                }
                // On with the hand: everybody stays in more often than not, so that there are flops.
                let next = crate::rule::moves(&s);
                let stay: Vec<Action> = next.iter().copied().filter(|a| *a != Action::Fold).collect();
                s.apply(if dice.unit() < 0.25 && next.contains(&Action::Fold) { Action::Fold } else { stay[dice.below(stay.len()).min(1)] }).unwrap();
            }
        }
        assert!(counted_ways > 500 && after_the_flop > 100 && parted > 50, "{counted_ways} {after_the_flop} {parted}");
    }

    /// Many boards for an all-in: the same in the mean with less luck, nothing else changes, and each hand gets what it gets alone.
    #[test]
    fn an_all_in_is_counted_over_many_boards() {
        let library = library_with(&[Kind::Learned, Kind::Invented], 1, None, None);
        let game = Config::new(&[3_000; 6], 50, 100, 0, 0).unwrap();
        let anything = Drawer::new([1.0; HANDS].into_iter());
        let (mut apart, mut changed, mut spread) = ((0.0, 0.0, 0.0), 0, [0.0; 2]);
        for number in 0..12u64 {
            let mut s = State::from_seed(&game, 1_318_841_000 + number);
            let mut dice = Dice::new(number);
            while let Some(us) = s.current_player() {
                let live: Vec<usize> = (0..6).filter(|&p| p != us && !s.is_folded(p)).collect();
                let mut hands: Vec<[Card; 2]> = vec![];
                for hand in std::iter::repeat_with(|| Starts::get().hands[dice.below(HANDS)]).filter(|h| mask(h) & mask(s.board()) == 0).take(3) {
                    hands.push(hand);
                }
                let moves: Vec<Action> = crate::rule::moves(&s).into_iter().filter(|a| *a != Action::Fold).collect();
                for k in 0..30 {
                    let deal = || dealt(&s, &live, mix(number, k), |k, dice| (Some(&library[k % 2][dice.below(library[k % 2].len())]), &anything));
                    let fits: Vec<[Card; 2]> = hands.iter().copied().filter(|h| !deal().clashes(mask(h))).collect();
                    let lines = PLANS.len();
                    let play = |hands: &[[Card; 2]], boards: u32| {
                        let mut ways: Vec<Way> = (0..hands.len() * moves.len() * lines)
                            .map(|to| Way { hand: (to / lines / moves.len()) as u32, plan: (to % lines) as u8, to: to as u32, next: moves[to / lines % moves.len()] })
                            .collect();
                        let (mut results, mut deal) = (vec![i32::MIN; ways.len()], deal());
                        let (mut ours, mut probs) = (Ours::new(hands, false).on_boards(boards), ActionProbs::new());
                        Round { us, deal: &mut deal, ours: &mut ours, file: None, own: None, anew: None, guests: None, results: &mut results, probs: &mut probs }.play(&mut ways);
                        results
                    };
                    let (one, many) = (play(&fits, 0), play(&fits, 40));
                    let alone: Vec<i32> = fits.iter().flat_map(|h| play(&[*h], 40)).collect();
                    assert_eq!(many, alone, "a hand meets its own boards");
                    assert!(s.board().len() < 5 || one == many, "no card comes any more");
                    let mean = |x: &[i32]| x.iter().map(|&x| x as f64).sum::<f64>() / x.len().max(1) as f64;
                    for (one, many) in one.iter().zip(&many).filter(|x| x.0 != x.1) {
                        changed += 1;
                        // Nobody wins more than everything, and no single board decides.
                        assert!((-3_000..=15_000).contains(many), "{one} {many}");
                    }
                    let d = mean(&many) - mean(&one);
                    apart = (apart.0 + 1.0, apart.1 + d, apart.2 + d * d);
                    spread[0] += mean(&one).powi(2);
                    spread[1] += mean(&many).powi(2);
                }
                let next = crate::rule::moves(&s);
                let stay: Vec<Action> = next.iter().copied().filter(|a| *a != Action::Fold).collect();
                s.apply(if dice.unit() < 0.25 && next.contains(&Action::Fold) { Action::Fold } else { stay[dice.below(stay.len()).min(1)] }).unwrap();
            }
        }
        let (n, sum, squares) = apart;
        let se = ((squares - sum * sum / n) / (n - 1.0) / n).sqrt();
        assert!(changed > 1000 && (sum / n).abs() < 3.0 * se, "{changed} {} {se}", sum / n);
        assert!(spread[1] < 0.9 * spread[0], "{spread:?}");
    }
}

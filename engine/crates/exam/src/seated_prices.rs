//! Two bots with a memory in one chair among players who can't be read as a strategy, and what the first wins more than the second, calmly.
//!
//! [`crate::forks`] holds everybody's cards as they were dealt where weak players sit, so one move other in a big pot costs or brings the whole pot, and two bots that both plan
//! ahead are 15 big blinds a hand apart. Here every such decision is tried on many deals: the others' hands are drawn anew, as what they did in this hand allows, the board runs out
//! by chance, and each of the two bots' moves is played on over the same deals. The idea is `more_price`'s (`docs/research/runs/council/rest/more_planning/`), with four differences:
//!
//! - **Nobody's book is opened.** Whether a player would have done what he did with another hand is found out by asking the player who sits there, move by move
//!   ([`Pricing::pools`]): a hand stays if he does the same with it (a raise is a raise, whatever its size). So the exam's own people can sit here, as in [`crate::forks`].
//! - **The two bots' chances are priced**, not one move of each: `sum over moves of (p of the first - p of the second) x what the move is worth`. A bot that mixes adds no luck.
//! - **A coin says before each hand which of the two plays it.** What a bot gains by the spots it comes to later is left out of such a figure where the old bot always plays, and counted
//!   twice where the new one does; half and half, it nearly cancels.
//! - Strong strangers may sit beside the weak ones ([`Five::Mixed`]).
//!
//! **What it leaves out:** after the move that is tried a third bot plays on for both ([`Pricing::on`]: our council without its plan), and both keep their notes and accounts from the same hands.
//! `tests/seated_prices.rs` holds it against plain chips.

use std::sync::Arc;
use std::time::Instant;

use arena::{all_in_equity, mix, Agent, Player, View};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Config, Deal, EvalRanker, Rng, State};

use crate::arrivals::{self, Arrivals};
use crate::forks::{weak_chairs, Five, New, Remembers, Row, Shared, Sums, HERO};
use crate::people::unit;
use crate::tables::{table, OTHERS};

const PLAYERS: usize = OTHERS + 1;

/// What a bot sees at a table of these people, by seat ([`Sitting::ids`]). Without them it takes everybody for a new player in every hand, and remembers nothing.
fn sees<'a>(state: &'a State, own: u64, ids: &'a [u32]) -> View<'a> {
    View::new(state, HERO, mix(own, 40)).with_ids(ids)
}

/// Of every player so many hands are drawn at most to find those that fit, for each hand that is wanted.
const TRIES: usize = 60;

/// The way in which the figure stands in a row: that of our own hand (`exam::forks::Hands::Own`), as nobody else's cards are averaged by a strategy.
const WAY: usize = 1;

pub struct Pricing {
    /// The plain file: only the chips' yardstick.
    pub plain: Shared,
    /// What the first wins more than the second.
    pub bots: [New; 2],
    /// Who plays on for both after the move that is tried. It must say how it plays a hand by its notes ([`Remembers::this_hand`]).
    pub on: New,
    /// [`Five::Weak`], [`Five::Mixed`] or [`Five::People`], whose mood then goes up and down with the hands that are played here (in a row of prices the coin says by whom).
    pub five: Five,
    pub players: u64,
    pub seed: u64,
    pub hands: u64,
    /// So many deals for each decision at which the two differ. None: plain chips alone ([`Pricing::plain_chips`]).
    pub deals: usize,
    /// Which of the two plays every hand, for the tests: with the first one playing and the second one playing on, the figure is exact. None: the coin says it.
    pub leads: Option<usize>,
    /// The others leave now and then, and new people sit down in their chairs ([`crate::arrivals`]). `None`: the same six for the whole session.
    pub arrivals: Option<Arrivals>,
}

/// The five others as they sit there now.
struct Sitting<'a> {
    job: &'a Pricing,
    number: u64,
    others: Vec<Other>,
    /// Who sits where, by seat, and the number of the next one to come. Nobody changes the seat.
    ids: [u32; PLAYERS],
    next: u32,
    /// They remember what happens to them ([`Five::People`]).
    live: bool,
}

impl Sitting<'_> {
    /// Hand `k` of the session is dealt: whoever has left since the last one is replaced.
    fn deal(&mut self, k: u64, state: &State, own: u64) -> Result<(), String> {
        for who in self.job.arrivals.map_or(vec![], |x| x.before(self.job.seed, self.number, k, &mut self.next)) {
            self.ids[who.chair + 1] = who.id;
            if let Other::Asked(player) = &mut self.others[who.chair] {
                *player = arrivals::drawn(self.number, who, |n| self.job.people(n))?.player();
                if self.live {
                    player.begin_session(self.number);
                }
            }
        }
        self.each(|player, seat| player.begin_hand(&View::new(state, seat, dice(own, state, seat))));
        Ok(())
    }

    fn each(&mut self, tell: impl Fn(&mut dyn Player, usize)) {
        for (k, other) in self.others.iter_mut().enumerate().filter(|_| self.live) {
            if let Other::Asked(player) = other {
                tell(player.as_mut(), k + 1);
            }
        }
    }

    /// The hand that counts for their mood is over.
    fn ended(&mut self, state: &State, own: u64) {
        let nets = state.payouts(&EvalRanker).expect("the hand is over");
        self.each(|player, seat| player.end_hand(&View::finished(state, seat, dice(own, state, seat), nets[seat])));
    }
}

/// Somebody at the table: a player who is asked, or a strategy.
enum Other {
    Asked(Box<dyn Player>),
    Says(Shared),
}

/// Folding, checking, calling, raising.
fn did(action: Action) -> usize {
    match action {
        Action::Fold => 0,
        Action::Check => 1,
        Action::Call => 2,
        Action::RaiseTo(_) => 3,
    }
}

impl Other {
    fn act(&mut self, state: &State, seat: usize, seed: u64, probs: &mut ActionProbs) -> Action {
        match self {
            Other::Asked(player) => {
                let view = View::new(state, seat, seed);
                let action = player.act(&view);
                if state.legal_actions().allows(action) { action } else { view.check_or_fold() }
            }
            Other::Says(strategy) => {
                probs.clear();
                strategy.action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
                probs.sample(unit(&mut Rng::new(seed))).expect("a play")
            }
        }
    }

    /// Whether he does `action` at `state` with the hand he holds there, by the dice of `seed`.
    fn fits(&mut self, state: &State, seat: usize, action: Action, seed: u64, probs: &mut ActionProbs) -> bool {
        match self {
            Other::Asked(_) => did(self.act(state, seat, seed, probs)) == did(action),
            Other::Says(strategy) => {
                probs.clear();
                strategy.action_probs(&PublicState::new(state), state.hole_cards(seat), probs);
                let all: f64 = probs.as_slice().iter().map(|x| x.1).sum();
                unit(&mut Rng::new(seed)) * all < probs.as_slice().iter().filter(|x| x.0 == action).map(|x| x.1).sum::<f64>()
            }
        }
    }
}

/// The deal in which `seat` holds `hand`: whoever had one of these cards gets the one that `seat` had in its place.
fn swapped(deal: &Deal, seat: usize, hand: [Card; 2]) -> Deal {
    let mut out = *deal;
    for (i, &new) in hand.iter().enumerate() {
        let old = out.hole[seat][i];
        if old != new {
            let other = |c: &mut Card| *c = if *c == new { old } else if *c == old { new } else { *c };
            out.hole.iter_mut().flatten().chain(&mut out.board).for_each(other);
        }
    }
    out
}

/// Two different cards that aren't in `used`.
fn two_cards(rng: &mut Rng, used: u64) -> [Card; 2] {
    let mut one = |used: u64| loop {
        let c = (unit(rng) * 52.0) as Card;
        if used >> c & 1 == 0 {
            return c;
        }
    };
    let a = one(used);
    [a, one(used | 1 << a)]
}

fn mask(cards: &[Card]) -> u64 {
    cards.iter().fold(0, |m, &c| m | 1 << c)
}

/// What the seat that counts wins in a hand that is over for it.
fn chips(state: &State, seed: u64) -> f64 {
    if state.is_folded(HERO) {
        return -(state.committed()[HERO] as f64);
    }
    match all_in_equity(state, Some((arena::DEFAULT_MAX_RUNOUTS, seed))) {
        Some(all) => all[HERO],
        None => state.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64,
    }
}

/// The dice of a decision at the table: the same for whoever sits there.
fn dice(own: u64, state: &State, seat: usize) -> u64 {
    mix(mix(own, 100 + seat as u64), state.history().len() as u64)
}

/// The move on which `u` falls.
fn drawn(said: &[(Action, f64)], u: f64) -> Action {
    let mut sum = 0.0;
    let it = said.iter().find(|x| {
        sum += x.1;
        u < sum
    });
    it.or(said.iter().rev().find(|x| x.1 > 0.0)).expect("a play").0
}

impl Pricing {
    /// For each of the others hands that fit what he did so far: his own, and up to [`Pricing::deals`] more. Each candidate is any hand that the board and our own cards leave him, and it stays
    /// if at every decision that he had he does with it what he did. So a hand is in here as often as he would play it so.
    fn pools(&self, state: &State, others: &mut [Other], rng: &mut Rng, probs: &mut ActionProbs) -> Vec<Vec<[Card; 2]>> {
        let config = Config::new(state.starting_stacks(), state.small_blind(), state.big_blind(), state.ante(), state.button()).expect("a hand that is played");
        let mut at = State::new(&config, *state.deal()).expect("the same cards");
        let mut decisions: Vec<Vec<(State, Action)>> = vec![vec![]; PLAYERS];
        for m in state.history() {
            if m.seat as usize != HERO {
                decisions[m.seat as usize].push((at.clone(), m.action));
            }
            at.apply(m.action).expect("a legal move");
        }
        let known = mask(&state.hole_cards(HERO)) | mask(state.board());
        (0..PLAYERS)
            .map(|seat| {
                if seat == HERO {
                    return vec![];
                }
                let mut pool = vec![state.hole_cards(seat)];
                for _ in 0..TRIES * self.deals {
                    if pool.len() > self.deals {
                        break;
                    }
                    let hand = two_cards(rng, known);
                    let deal = swapped(state.deal(), seat, hand);
                    let fits = |(s, action): &(State, Action)| others[seat - 1].fits(&s.with_deal(deal).expect("different cards"), seat, *action, rng.next_u64(), probs);
                    if decisions[seat].iter().all(fits) {
                        pool.push(hand);
                    }
                }
                pool
            })
            .collect()
    }

    /// What each of `moves` brings the seat that counts, in chips, in the mean of the same deals. `on` plays on for it.
    fn price(&self, state: &State, moves: &[Action], seed: u64, others: &mut [Other], on: &dyn Strategy, probs: &mut ActionProbs) -> Vec<f64> {
        let mut rng = Rng::new(seed);
        let pools = self.pools(state, others, &mut rng, probs);
        let mut sums = vec![0.0; moves.len()];
        for k in 0..self.deals {
            let mut deal = *state.deal();
            let mut used = loop {
                let mut used = mask(&state.hole_cards(HERO)) | mask(state.board());
                let free = (1..PLAYERS).all(|p| {
                    let hand = pools[p][(unit(&mut rng) * pools[p].len() as f64) as usize];
                    let free = used & mask(&hand) == 0;
                    used |= mask(&hand);
                    deal.hole[p] = hand;
                    free
                });
                if free {
                    break used;
                }
            };
            for c in &mut deal.board[state.board().len()..] {
                *c = two_cards(&mut rng, used)[0];
                used |= 1 << *c;
            }
            let (dealt, dice) = (state.with_deal(deal).expect("different cards"), mix(seed, 1 + k as u64));
            for (sum, &action) in sums.iter_mut().zip(moves) {
                let mut at = dealt.clone();
                at.apply(action).expect("a legal move");
                while let Some(seat) = at.current_player().filter(|_| !at.is_folded(HERO)) {
                    let seed = mix(mix(dice, seat as u64), at.history().len() as u64);
                    let action = if seat == HERO {
                        probs.clear();
                        on.action_probs(&PublicState::new(&at), at.hole_cards(HERO), probs);
                        probs.sample(unit(&mut Rng::new(seed))).expect("a play")
                    } else {
                        others[seat - 1].act(&at, seat, seed, probs)
                    };
                    at.apply(action).expect("a legal move");
                }
                *sum += if at.is_folded(HERO) { -(at.committed()[HERO] as f64) } else { at.payouts(&EvalRanker).expect("the hand is over")[HERO] as f64 };
            }
        }
        sums.iter().map(|x| x / self.deals as f64).collect()
    }

    /// The people of a table number.
    fn people(&self, number: u64) -> Result<Vec<Agent>, String> {
        match &self.five {
            Five::Weak(kind) | Five::Mixed(kind, ..) => table(*kind, self.players, number),
            Five::People(seats) => seats(number),
            _ => Err("prices on deals drawn anew are for weak players and for mixed tables".into()),
        }
    }

    /// The five others of a table number, as they sit down.
    fn sits(&self, number: u64) -> Result<Sitting<'_>, String> {
        let strong = match &self.five {
            Five::Mixed(_, weak, strong) => weak_chairs(*weak, number).map(|w| (!w).then(|| Arc::clone(strong))),
            _ => [false; OTHERS].map(|_| None),
        };
        let others = self.people(number)?.iter().zip(strong).map(|(x, strong)| strong.map_or_else(|| Other::Asked(x.player()), Other::Says)).collect();
        let mut out = Sitting { job: self, number, others, ids: arrivals::FIRST, next: PLAYERS as u32, live: matches!(self.five, Five::People(_)) };
        out.each(|player, _| player.begin_session(number));
        Ok(out)
    }

    fn deal(&self, deal: u64) -> Result<(State, u64), String> {
        let own = mix(mix(self.seed, 0x666f_726b), deal);
        let config = Config::new(&[10_000; PLAYERS], 50, 100, 0, deal as usize % PLAYERS).map_err(|e| e.to_string())?;
        Ok((State::from_seed(&config, own), own))
    }

    /// Plain chips alone, no prices: each of the two bots plays the whole session by itself, with the same people, cards and dice, and with books of its own. What the first one wins more.
    /// It stands in the chips and in the way of the prices. `forks`: the hands that didn't go the same way.
    pub fn plain_chips(&self, number: u64) -> Result<Row, String> {
        let from = number * self.hands;
        let (mut won, mut went, mut sums) = ([vec![], vec![]], [vec![], vec![]], Sums::default());
        for k in 0..2 {
            let (mut sitting, mut bot, mut probs) = (self.sits(number)?, (self.bots[k])(), ActionProbs::new());
            bot.begin_session(number);
            for deal in from..from + self.hands {
                let (mut state, own) = self.deal(deal)?;
                sitting.deal(deal - from, &state, own)?;
                bot.begin_hand(&sees(&state, own, &sitting.ids));
                while let Some(seat) = state.current_player() {
                    let action = if seat == HERO {
                        let from = Instant::now();
                        let said = bot.chances(&sees(&state, own, &sitting.ids));
                        sums.thinking += from.elapsed().as_secs_f64();
                        sums.decisions += 1;
                        let all: f64 = said.iter().map(|x| x.1).sum();
                        drawn(&said, unit(&mut Rng::new(dice(own, &state, HERO))) * all)
                    } else {
                        sitting.others[seat - 1].act(&state, seat, dice(own, &state, seat), &mut probs)
                    };
                    state.apply(action).expect("a legal move");
                }
                let net = state.payouts(&EvalRanker).expect("the hand is over")[HERO];
                bot.end_hand(&View::finished(&state, HERO, mix(own, 40), net).with_ids(&sitting.ids));
                sitting.ended(&state, own);
                won[k].push(chips(&state, own));
                went[k].push(state.history().iter().map(|m| (m.seat, m.action)).collect::<Vec<_>>());
            }
        }
        let each: Vec<[f64; 6]> = (0..self.hands as usize).map(|i| [0.0, 0.0, won[0][i] - won[1][i], won[0][i] - won[1][i], 0.0, i as f64]).collect();
        sums.chips = each.iter().map(|x| x[3]).sum();
        sums.ways[WAY] = sums.chips;
        sums.forks = went[0].iter().zip(&went[1]).filter(|(a, b)| a != b).count() as _;
        Ok(Row { number, hands: self.hands, file: won[1].iter().sum(), arms: vec![sums], each: vec![each], forks: vec![vec![]] })
    }

    /// One table number: its people, and a session of hands.
    pub fn row(&self, number: u64) -> Result<Row, String> {
        if self.deals == 0 {
            return self.plain_chips(number);
        }
        let mut sitting = self.sits(number)?;
        let (mut bots, mut on) = (self.bots.each_ref().map(|new| new()), (self.on)());
        bots.iter_mut().chain([&mut on]).for_each(|x| x.begin_session(number));
        let (mut sums, mut out_file, mut each) = (Sums::default(), 0.0, vec![]);
        let mut probs = ActionProbs::new();
        for deal in number * self.hands..(number + 1) * self.hands {
            let (start, own) = self.deal(deal)?;
            let dice = |state: &State, seat: usize| dice(own, state, seat);
            sitting.deal(deal - number * self.hands, &start, own)?;
            let (others, ids) = (&mut sitting.others, sitting.ids);
            // The plain file by itself, on the same cards and dice.
            let mut state = start.clone();
            while let Some(seat) = state.current_player().filter(|_| !state.is_folded(HERO)) {
                let action = if seat == HERO {
                    probs.clear();
                    self.plain.action_probs(&PublicState::new(&state), state.hole_cards(seat), &mut probs);
                    probs.sample(unit(&mut Rng::new(dice(&state, seat)))).expect("a play")
                } else {
                    others[seat - 1].act(&state, seat, dice(&state, seat), &mut probs)
                };
                state.apply(action).expect("a legal move");
            }
            let file = chips(&state, own);
            out_file += file;

            let mut state = start;
            let begins = sees(&state, own, &ids);
            bots.iter_mut().chain([&mut on]).for_each(|x| x.begin_hand(&begins));
            let plays_on = on.this_hand().ok_or("whoever plays on must say how it plays a hand by its notes")?;
            let leads = self.leads.unwrap_or((unit(&mut Rng::new(mix(own, 0x6c65_6164))) * 2.0) as usize);
            let mut worth = 0.0;
            while let Some(seat) = state.current_player() {
                let action = if seat == HERO {
                    let (view, from) = (sees(&state, own, &ids), Instant::now());
                    let said = [bots[0].chances(&view), bots[1].chances(&view)];
                    on.chances(&view);
                    sums.thinking += from.elapsed().as_secs_f64();
                    sums.decisions += 1;
                    let all = said.each_ref().map(|x| x.iter().map(|y| y.1).sum::<f64>());
                    let mut moves: Vec<(Action, f64)> = vec![];
                    for (k, said) in said.iter().enumerate() {
                        for &(action, p) in said {
                            let p = [1.0, -1.0][k] * p / all[k];
                            match moves.iter_mut().find(|x| x.0 == action) {
                                Some(x) => x.1 += p,
                                None => moves.push((action, p)),
                            }
                        }
                    }
                    moves.retain(|x| x.1.abs() > 1e-6);
                    if !moves.is_empty() {
                        let from = Instant::now();
                        let actions: Vec<Action> = moves.iter().map(|x| x.0).collect();
                        let prices = self.price(&state, &actions, mix(own, 0x7072_6963 + state.history().len() as u64), others, &*plays_on, &mut probs);
                        let value: f64 = prices.iter().zip(&moves).map(|(v, x)| v * x.1).sum();
                        worth += value;
                        sums.streets[state.street() as usize] += value;
                        sums.forks += 1;
                        sums.pricing += from.elapsed().as_secs_f64();
                    }
                    let u = unit(&mut Rng::new(dice(&state, HERO))) * all[leads];
                    drawn(&said[leads], u)
                } else {
                    others[seat - 1].act(&state, seat, dice(&state, seat), &mut probs)
                };
                state.apply(action).expect("a legal move");
            }
            let net = state.payouts(&EvalRanker).expect("the hand is over")[HERO];
            let ended = View::finished(&state, HERO, mix(own, 40), net).with_ids(&ids);
            bots.iter_mut().chain([&mut on]).for_each(|x| x.end_hand(&ended));
            sitting.ended(&state, own);
            // By the coin each plays half of the hands, so each counts twice there. If one always plays, the other one has to be the plain file.
            let won = [1.0, -1.0][leads] * if self.leads.is_none() { 2.0 } else { 1.0 } * (chips(&state, own) - file);
            sums.ways[WAY] += worth;
            sums.chips += won;
            each.push([0.0, 0.0, worth, won, 0.0, (deal - number * self.hands) as f64]);
        }
        Ok(Row { number, hands: self.hands, file: out_file, arms: vec![sums], each: vec![each], forks: vec![vec![]] })
    }
}

/// A strategy in a chair: it remembers nothing.
pub struct Says(pub Shared);

impl Remembers for Says {
    fn begin_session(&mut self, _: u64) {}
    fn begin_hand(&mut self, _: &View<'_>) {}
    fn chances(&mut self, view: &View<'_>) -> Vec<(Action, f64)> {
        let mut probs = ActionProbs::new();
        let state = blueprint::seat::visible_state(view);
        self.0.action_probs(&PublicState::new(&state), view.hole(), &mut probs);
        probs.as_slice().to_vec()
    }
    fn end_hand(&mut self, _: &View<'_>) {}
    fn this_hand(&self) -> Option<Shared> {
        Some(Arc::clone(&self.0))
    }
}

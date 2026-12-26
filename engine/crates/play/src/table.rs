//! The table: one hand after the other, one move at a time.
//!
//! A *place* is a player's chair, 0 to n - 1 clockwise, and stays theirs for the whole session: it is the number by
//! which the others remember them ([`View::player_id`]). A *seat* is counted from the button and changes every hand, as in
//! the arena: the button is seat 0.

use arena::{mix, Decisions, EvalRanker, HandRecord, Player, Scorer, View, DEFAULT_MAX_RUNOUTS};
use nlhe::{card_string, Action, Card, Chips, Config, Deal, Rake, State, Street, MAX_PLAYERS};
use serde_json::{json, Value};

use crate::seats::{Adviser, Seat};

/// Who has the button in the session's hands.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Order {
    /// This place first, then clockwise, as at any table.
    Clockwise(usize),
    /// As `arena::play_sessions` moves its players: place 0 first, then the other way round. Only to compare with it.
    Arena,
}

#[derive(Clone, Debug)]
pub struct Settings {
    pub stack: Chips,
    pub small_blind: Chips,
    pub big_blind: Chips,
    /// The session's cards and the players' private numbers come from this, and from the session's number.
    pub seed: u64,
    pub session: u64,
    pub order: Order,
}

impl Settings {
    /// 100 big blinds, blinds of 50 and 100, as in the exam.
    pub fn new(seed: u64) -> Settings {
        Settings { stack: 10_000, small_blind: 50, big_blind: 100, seed, session: 0, order: Order::Clockwise(0) }
    }
}

/// The hand on the table.
struct Hand {
    state: State,
    /// By seat: the place that sits there, the exam's `ids`.
    places: Vec<u32>,
    /// By seat: the player's private number for the hand.
    seeds: Vec<u64>,
    deal_seed: u64,
    /// The adviser's answer at the person's decision, with the number of moves before it.
    advice: Option<(usize, Vec<(Action, f64)>)>,
    /// Illegal moves of the bots, each replaced as in the arena.
    illegal: u32,
    /// Once it is over.
    end: Option<End>,
}

struct End {
    /// By seat, in chips.
    net: Vec<i64>,
    /// The same with the luck of the cards after an all-in taken out.
    fair: Vec<f64>,
}

pub struct Table {
    game: Config,
    settings: Settings,
    /// By place.
    seats: Vec<Seat>,
    /// By place; `None` for the person.
    players: Vec<Option<Box<dyn Player>>>,
    adviser: Option<Adviser>,
    /// Hands dealt.
    dealt: u64,
    hand: Option<Hand>,
}

fn street_name(street: Street) -> &'static str {
    ["preflop", "flop", "turn", "river"][street.index()]
}

fn cards(cards: &[Card]) -> Vec<String> {
    cards.iter().map(|&c| card_string(c)).collect()
}

impl Hand {
    fn view(&self, seat: usize) -> View<'_> {
        match &self.end {
            Some(end) => View::finished(&self.state, seat, self.seeds[seat], end.net[seat]),
            None => View::new(&self.state, seat, self.seeds[seat]),
        }
        .with_ids(&self.places)
    }

    fn seat_of(&self, place: usize) -> usize {
        self.places.iter().position(|&p| p as usize == place).expect("everybody has a seat")
    }

    fn place_to_act(&self) -> Option<usize> {
        self.state.current_player().map(|seat| self.places[seat] as usize)
    }
}

impl Table {
    /// A new session. At most one chair is a person's, and an adviser needs one.
    pub fn new(seats: Vec<Seat>, mut adviser: Option<Adviser>, settings: Settings) -> Result<Table, String> {
        let stacks = vec![settings.stack; seats.len()];
        let game = Config::new(&stacks, settings.small_blind, settings.big_blind, 0, 0).map_err(|e| e.to_string())?;
        let people = seats.iter().filter(|s| matches!(s, Seat::Person)).count();
        if people > 1 {
            return Err(format!("{people} people: this table is for one"));
        }
        if people == 0 && adviser.is_some() {
            return Err("an adviser, but nobody to advise".into());
        }
        if matches!(settings.order, Order::Clockwise(first) if first >= seats.len()) {
            return Err("the button starts at a chair of the table".into());
        }
        let player = |seat: &Seat| match seat {
            Seat::Person => None,
            Seat::Bot(agent) => Some(agent.player()),
        };
        let mut players: Vec<_> = seats.iter().map(player).collect();
        players.iter_mut().flatten().for_each(|p| p.begin_session(settings.session));
        if let Some(adviser) = &mut adviser {
            adviser.begin_session(settings.session);
        }
        Ok(Table { game, settings, seats, players, adviser, dealt: 0, hand: None })
    }

    pub fn person(&self) -> Option<usize> {
        self.seats.iter().position(|s| matches!(s, Seat::Person))
    }

    /// The hand's final state with every card, once it is over.
    pub fn finished(&self) -> Option<&State> {
        self.hand.as_ref().filter(|h| h.end.is_some()).map(|h| &h.state)
    }

    fn running(&self) -> Result<&Hand, String> {
        self.hand.as_ref().filter(|h| h.end.is_none()).ok_or("no hand is being played".into())
    }

    /// Deals the next hand, everybody with a full stack again.
    pub fn deal(&mut self) -> Result<(), String> {
        if self.running().is_ok() {
            return Err("the hand isn't over yet".into());
        }
        let (n, h) = (self.seats.len(), self.dealt);
        let turn = (h % n as u64) as usize;
        let place = |seat: usize| match self.settings.order {
            Order::Clockwise(first) => (first + turn + seat) % n,
            Order::Arena => (seat + n - turn) % n,
        };
        let places: Vec<u32> = (0..n).map(|seat| place(seat) as u32).collect();
        // The arena's seeds (`arena::play_sessions`): one for the cards, one for each player whatever their seat.
        let deal_seed = mix(mix(self.settings.seed, self.settings.session), h);
        let seeds = places.iter().map(|&p| mix(mix(deal_seed, 1), 100 + p as u64)).collect();
        let state = State::new(&self.game, Deal::from_seed(deal_seed, n, 0)).map_err(|e| e.to_string())?;
        let hand = Hand { state, places, seeds, deal_seed, advice: None, illegal: 0, end: None };
        for seat in 0..n {
            let place = hand.places[seat] as usize;
            match &mut self.players[place] {
                Some(player) => player.begin_hand(&hand.view(seat)),
                None => {
                    if let Some(adviser) = &mut self.adviser {
                        adviser.begin_hand(&hand.view(seat));
                    }
                }
            }
        }
        self.dealt += 1;
        self.hand = Some(hand);
        self.after_a_move();
        Ok(())
    }

    /// The place whose turn it is.
    pub fn to_act(&self) -> Option<usize> {
        self.hand.as_ref().and_then(Hand::place_to_act)
    }

    /// The bot whose turn it is moves.
    pub fn bot_moves(&mut self) -> Result<(), String> {
        let place = self.running()?.place_to_act().expect("a running hand waits for somebody");
        let hand = self.hand.as_mut().expect("it is running");
        let player = self.players[place].as_mut().ok_or("it is the person's turn")?;
        let seat = hand.seat_of(place);
        let mut action = player.act(&hand.view(seat));
        let legal = hand.state.legal_actions();
        if !legal.allows(action) {
            hand.illegal += 1;
            action = if legal.check { Action::Check } else { Action::Fold };
        }
        hand.state.apply(action).expect("a legal move");
        self.after_a_move();
        Ok(())
    }

    /// The person moves. A move the rules don't allow is an error and changes nothing.
    pub fn person_moves(&mut self, action: Action) -> Result<(), String> {
        let hand = self.running()?;
        if hand.place_to_act() != self.person() {
            return Err("it isn't your turn".into());
        }
        if !hand.state.legal_actions().allows(action) {
            return Err(format!("{action} isn't allowed here"));
        }
        let hand = self.hand.as_mut().expect("it is running");
        let heard = hand.advice.as_ref().is_some_and(|(at, _)| *at == hand.state.history().len());
        if let Some(adviser) = self.adviser.as_mut().filter(|_| !heard) {
            adviser.unheard(&hand.view(hand.state.current_player().expect("the person's turn")));
        }
        hand.state.apply(action).expect("a legal move");
        self.after_a_move();
        Ok(())
    }

    /// What the adviser would do in the person's chair, with the person's cards: each move and its chance. Asked twice
    /// at one decision, it gives the same answer.
    pub fn advice(&mut self) -> Result<&[(Action, f64)], String> {
        let hand = self.running()?;
        if hand.place_to_act() != self.person() {
            return Err("it isn't your turn".into());
        }
        let adviser = self.adviser.as_mut().ok_or("nobody was asked to advise at this table")?;
        let hand = self.hand.as_mut().expect("it is running");
        let moves = hand.state.history().len();
        if hand.advice.as_ref().is_none_or(|(at, _)| *at != moves) {
            let seat = hand.state.current_player().expect("the person's turn");
            let chances = adviser.chances(&hand.view(seat));
            hand.advice = Some((moves, chances));
        }
        Ok(&hand.advice.as_ref().expect("just written").1)
    }

    /// Ends the hand if that was its last move: pays it out and lets everybody see the end.
    fn after_a_move(&mut self) {
        let hand = self.hand.as_mut().expect("a hand on the table");
        if !hand.state.is_terminal() {
            return;
        }
        let n = self.seats.len();
        let payouts = hand.state.payouts(&EvalRanker).expect("the hand is over");
        let mut fair = [0.0; MAX_PLAYERS];
        for (x, &p) in fair.iter_mut().zip(&payouts) {
            *x = p as f64;
        }
        // As the exam scores a hand (`arena::play_sessions`).
        let record = HandRecord {
            deal: self.dealt - 1,
            replay: 0,
            seed: mix(hand.deal_seed, 99),
            agents: &[0; MAX_PLAYERS][..n],
            state: &hand.state,
            payouts: &payouts[..n],
            decisions: &Decisions::new(),
            rake: Rake::NONE,
        };
        arena::AllInEquity { max_runouts: Some(DEFAULT_MAX_RUNOUTS) }.score(&record, &mut fair[..n]);
        hand.end = Some(End { net: payouts[..n].to_vec(), fair: fair[..n].to_vec() });
        for seat in 0..n {
            match &mut self.players[hand.places[seat] as usize] {
                Some(player) => player.end_hand(&hand.view(seat)),
                None => {
                    if let Some(adviser) = &mut self.adviser {
                        adviser.end_hand(&hand.view(seat));
                    }
                }
            }
        }
    }

    /// What the person sees, as plain data. Everything is by place. The cards of the others are there only after a
    /// showdown, for those who didn't fold. Without a person nobody's cards are.
    pub fn seen(&self) -> Value {
        let Some(hand) = &self.hand else {
            return json!({ "hand": 0, "over": true, "places": [] });
        };
        let s = &hand.state;
        let place = |seat: usize| hand.places[seat];
        let me = self.person().map(|p| hand.view(hand.seat_of(p)));
        let over = hand.end.is_some();
        let chair = |p: usize| {
            let seat = hand.seat_of(p);
            json!({
                "person": self.person() == Some(p),
                "stack": s.stacks()[seat],
                "bet": s.bets()[seat],
                "paid": s.committed()[seat],
                "folded": s.is_folded(seat),
                "all_in": s.is_all_in(seat),
                "cards": me.and_then(|v| v.shown(seat)).map(|c| cards(&c)),
            })
        };
        let legal = (!over && self.to_act() == self.person()).then(|| s.legal_actions()).map(|l| {
            json!({
                "fold": l.fold, "check": l.check, "call": l.call,
                "raise": l.raise.map(|r| [r.min_to, r.max_to]),
            })
        });
        let moves = s.history().iter().map(|m| {
            let (name, to) = match m.action {
                Action::Fold => ("fold", None),
                Action::Check => ("check", None),
                Action::Call => ("call", None),
                Action::RaiseTo(to) => ("raise", Some(to)),
            };
            json!({ "street": street_name(m.street), "place": place(m.seat as usize), "action": name, "to": to, "added": m.added })
        });
        json!({
            "hand": self.dealt,
            "over": over,
            "street": street_name(s.street()),
            "board": cards(s.board()),
            "pot": s.pot(),
            "button": place(s.button()),
            "small_blind": place(s.small_blind_seat()),
            "big_blind": place(s.big_blind_seat()),
            "blinds": [s.small_blind(), s.big_blind()],
            "to_act": self.to_act(),
            "places": (0..self.seats.len()).map(chair).collect::<Vec<_>>(),
            "legal": legal,
            "moves": moves.collect::<Vec<_>>(),
            "result": self.result(),
        })
    }

    /// How the hand ended, by place: what everybody won or lost, and who got which pot with what.
    fn result(&self) -> Option<Value> {
        let hand = self.hand.as_ref()?;
        let (s, end) = (&hand.state, hand.end.as_ref()?);
        let n = self.seats.len();
        let by_place = |f: &dyn Fn(usize) -> Value| (0..n).map(|p| f(hand.seat_of(p))).collect::<Vec<_>>();
        let showdown = s.active_mask().count_ones() >= 2;
        let strength = |seat: usize| {
            let all: Vec<_> = s.hole_cards(seat).iter().chain(s.board()).map(|&c| eval::Card::from_index(c).expect("a card")).collect();
            eval::eval(&all).value()
        };
        let shows = |seat: usize| showdown && !s.is_folded(seat);
        let all = s.pots();
        let pots = all.as_slice().iter().filter(|p| p.amount > 0).map(|pot| {
            let mut who: Vec<usize> = (0..n).filter(|i| pot.eligible & (1 << i) != 0).collect();
            if showdown {
                let best = who.iter().map(|&i| strength(i)).max();
                who.retain(|&i| Some(strength(i)) == best);
            }
            json!({ "amount": pot.amount, "winners": who.iter().map(|&i| hand.places[i]).collect::<Vec<_>>() })
        });
        let word = |seat: usize| shows(seat).then(|| eval::HandRank::from_value(strength(seat)).expect("a hand").category().name());
        Some(json!({
            "showdown": showdown,
            "net": by_place(&|i| end.net[i].into()),
            "fair": by_place(&|i| end.fair[i].into()),
            "stacks": by_place(&|i| (self.settings.stack as i64 + end.net[i]).into()),
            "made": by_place(&|i| word(i).into()),
            "pots": pots.collect::<Vec<_>>(),
            "illegal": hand.illegal,
        }))
    }

    /// Everybody's cards by place, once the hand is over.
    pub fn all_cards(&self) -> Result<Vec<Vec<String>>, String> {
        let hand = self.hand.as_ref().filter(|h| h.end.is_some()).ok_or("the hand isn't over yet")?;
        Ok((0..self.seats.len()).map(|p| cards(&hand.state.hole_cards(hand.seat_of(p)))).collect())
    }
}

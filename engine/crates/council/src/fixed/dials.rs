//! [`judge_by`] for many dials at once: the play-outs are made once, and every dial picks its move from the same ones. What a dial turns here is only what is made of the
//! play-outs when they are there: the errors taken off, how much copies of ourselves count, and how loud each kind of model is. So no bot plays by this; it is for asking what
//! many small changes are worth for the price of one (`docs/research/runs/council/rest/dials/README.md`).

use super::*;

/// The most kinds of model a council has here.
pub const KINDS: usize = 8;

/// What a dial makes of the play-outs.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Dial {
    /// [`Weighing::margin`]. Where the council plans ahead, its later decisions inside the play-outs keep the margin of the council that leads.
    pub margin: f64,
    /// [`Weighing::hedge`].
    pub hedge: f64,
    /// By kind, in the council's order: the logarithm of how many times its usual say it has in the average. Inside the play-outs every kind keeps its usual say.
    pub say: [f64; KINDS],
}

/// The move of each of `dials` with one hand of ours, where the file makes `home`: for each to the letter what [`judge_by`] says with its words, as long as the council doesn't plan
/// ahead. `weighing` is that of the council that leads: its deals, its plans, what it allows.
#[allow(clippy::too_many_arguments)]
pub(crate) fn judge_dials<'a>(
    s: &State,
    others: &'a Others<'a>,
    order: &[usize],
    (hand, home): ([Card; 2], Action),
    followed: &mut Followed,
    file: &dyn File,
    weighing: &Weighing,
    dials: &[Dial],
    seed: u64,
    clock: &'a Clock,
) -> Vec<Action> {
    let &Weighing { agree, keep, deals, allowed, by_file, raises, real_draws, ahead, .. } = weighing;
    assert!(!agree && !raises && keep == 0.0, "the dials turn a plain average over the kinds");
    let times = |n: usize| (n as f64 * deals).round() as usize;
    let looks = [times(FIRST), times(SECOND)];
    let mut all = moves(s);
    let tried = all.len();
    let home = all.iter().position(|a| *a == home).unwrap_or_else(|| {
        all.push(home);
        all.len() - 1
    });
    let all = all;
    let place = allowed.place(s.board(), false);
    let may = |a: usize| allowed.may(hand, place.as_deref(), all[home], all[a]);
    // By dial: the moves still in the race, each with the least that it grants them.
    let mut races: Vec<Vec<(usize, f64)>> = vec![(0..tried).filter(|&a| a != home && may(a) != May::No).map(|a| (a, f64::MAX)).collect(); dials.len()];
    let played = |races: &[Vec<(usize, f64)>]| {
        let mut all: Vec<usize> = races.iter().flatten().map(|x| x.0).collect();
        if !all.is_empty() {
            all.push(home);
        }
        all.sort_unstable();
        all.dedup();
        all
    };
    let (us, masks, hands) = (others.us, [mask(&hand)], [hand]);
    let mut ours = Ours::new(&hands, real_draws);
    let mut probs = lbr::ActionProbs::new();
    let mut ways: Vec<Way> = vec![];
    let folded = lost(s, us) as i32;
    let guests: Vec<Option<Drawer>> = others.guests_hold(followed, file);
    let their_file = others.guests.map(|x| x.1.unwrap_or(file));
    let again = ahead.map(|x| Again::new(others, order, followed, file, &hands, weighing, x, seed));
    let named = |plan: u8| if plan == BY_FILE && !by_file { ANEW } else { plan };
    let mut kinds: Vec<_> = vec![];
    for (second, look) in looks.into_iter().enumerate() {
        let (first, asked) = (second == 0, played(&races));
        if asked.is_empty() {
            break;
        }
        let mut counted = true;
        for (turn, &kind) in order.iter().enumerate() {
            if first {
                let (suspects, guests) = (&others.of_kind(kind, followed).suspects, &guests);
                let deal = move |seed| {
                    dealt(s, &others.live, seed, |k, dice| {
                        if let Some(hands) = &guests[k] {
                            return (None, hands);
                        }
                        let (model, hands) = pick(&suspects[k], dice);
                        (Some(model), hands)
                    })
                    .feeling(others.moods)
                };
                let stream = Stream { deals: vec![], seed: mix(seed, 1 + kind as u64), deal, clock, most: times(MOST) };
                kinds.push((stream, vec![0], Results::new(1, all.len(), weighing.plans(), folded, looks)));
            }
            let (stream, from, results) = &mut kinds[turn];
            if !first {
                asked.iter().for_each(|&a| results.look_again(results.slot(0, a), folded));
            }
            let mut open = [true];
            each(stream, &masks, &mut open, from, look, |deal, with| {
                ways.clear();
                for &(_, had) in with {
                    for &a in asked.iter().filter(|&&a| all[a] != Action::Fold) {
                        for (plan, place) in results.places(results.slot(0, a)) {
                            ways.push(Way { hand: 0, plan: named(plan), to: (place + had) as u32, next: all[a] });
                        }
                    }
                }
                let results = &mut results.chips;
                Round { us, deal, ours: &mut ours, file: None, own: by_file.then_some(file), anew: again.as_ref(), guests: their_file, results, probs: &mut probs }.play(&mut ways);
            });
            counted &= open[0];
        }
        // What every kind says of every move, once for all dials.
        let mut gains: Vec<Vec<(f64, f64)>> = vec![vec![]; all.len()];
        asked.iter().filter(|&&a| a != home).for_each(|&a| gains[a] = kinds.iter().map(|x| x.2.gain(0, a, home)).collect());
        let usual: Vec<f64> = order.iter().map(|&kind| others.share(kind)).collect();
        for (dial, race) in dials.iter().zip(&mut races) {
            let shares: Vec<f64> = order.iter().zip(&usual).map(|(&kind, x)| x + dial.say[kind]).collect();
            let most = shares.iter().copied().fold(f64::MIN, f64::max);
            let shares: Vec<f64> = shares.iter().map(|x| (x - most).exp()).collect();
            let whole = shares.iter().sum::<f64>();
            race.retain_mut(|(a, least)| {
                if may(*a) == May::Agreed {
                    let worst = gains[*a].iter().map(|(mean, se)| mean + if first { 1.5 } else { -dial.margin } * se).fold(f64::MAX, f64::min);
                    if !first {
                        *least = worst;
                    }
                    return counted && worst > 0.0;
                }
                let of = gains[*a].iter().zip(&shares);
                let (sum, squares) = of.fold((0.0, 0.0), |(sum, squares), ((mean, se), share)| (sum + share * mean, squares + (share * se).powi(2)));
                let (mean, se) = (sum / whole, squares.sqrt() / whole);
                if first {
                    return counted && mean + 1.5 * se > 0.0;
                }
                *least = mean - dial.margin * se;
                counted && *least > 0.0
            });
        }
    }
    // What each move brings against copies of our file, all deals together, for the dials that ask.
    let left = played(&races);
    let (mut safe, mut open) = (vec![0i64; all.len()], [true]);
    if !left.is_empty() && dials.iter().any(|x| x.hedge > 0.0) {
        let copies = others.copies(followed, file);
        let deal = |seed| dealt(s, &others.live, seed, |k, _: &mut Dice| (None, &copies[k]));
        let mut stream = Stream { deals: vec![], seed: mix(seed, 0x57A0), deal, clock, most: MOST };
        let mut chips = vec![];
        each(&mut stream, &masks, &mut open, &mut [0], HEDGE_HANDS as usize, |deal, _| {
            ways.clear();
            chips.clear();
            for &a in &left {
                if all[a] != Action::Fold {
                    ways.push(Way { hand: 0, plan: 0, to: chips.len() as u32, next: all[a] });
                }
                chips.push(folded);
            }
            let results = &mut chips;
            Round { us, deal, ours: &mut ours, file: Some(file), own: None, anew: None, guests: None, results, probs: &mut probs }.play(&mut ways);
            left.iter().zip(&chips).for_each(|(&a, &x)| safe[a] += x as i64);
        });
    }
    let value = |a: usize| safe[a] as f64 / HEDGE_HANDS as f64;
    let pick = |(dial, race): (&Dial, &Vec<(usize, f64)>)| {
        let (mut best, hedge) = ((0.0, home), dial.hedge);
        for &(a, least) in race.iter().filter(|_| hedge == 0.0 || open[0]) {
            let worth = if hedge == 0.0 { least } else { (1.0 - hedge) * least + hedge * (value(a) - value(home)) };
            if worth > best.0 {
                best = (worth, a);
            }
        }
        all[best.1]
    };
    dials.iter().zip(&races).map(pick).collect()
}

//! The network behind the folk (`engine/crates/folk`), in a crate of its own so that the council can ask the same kind of
//! network (`engine/crates/council/src/people.rs`) without the folk's tables. No file of people is in here.

use arena::View;
use nlhe::{Action, Chips};

pub mod held;
pub mod net;
pub mod num;
pub mod past;
pub mod spot;

use net::{Net, INSIDE};
use num::pick_at;
use spot::{after, before, raise_of, size_kind, AFTER, BEFORE, MOODS};

/// Numbers of a spot on either side of the flop, and where the moods come after them.
pub const NUMBERS: usize = AFTER + MOODS;

/// Writes the spot of the player to act, and says how many numbers it has. The moods come after them.
pub fn numbers(view: &View<'_>, x: &mut [f32; NUMBERS]) -> usize {
    if view.board().is_empty() {
        before(view, (&mut x[..BEFORE]).try_into().expect("the right length"));
        BEFORE
    } else {
        after(view, (&mut x[..AFTER]).try_into().expect("the right length"));
        AFTER
    }
}

/// Where a raise goes: a size people use, or all in if hardly anything would be left. `x` in [0, 1) picks the kind of size and
/// `inside`, below [`INSIDE`], one of the sizes in it.
pub fn raise(net: &Net, view: &View<'_>, side: usize, deep: &[f32], traits: &[f32], x: f64, inside: usize) -> Action {
    debug_assert!(inside < INSIDE);
    let size = pick_at(&net.sizes(side, deep, traits), x);
    let x = net.used(size_kind(view), size, inside);
    let to = raise_of(view, x).round() as Chips;
    let me = view.seat();
    let all = view.stacks()[me] + view.bets()[me];
    let pot = view.pot() as f64 + to.min(all) as f64 - view.bets()[me] as f64;
    if all.saturating_sub(to) as f64 <= 0.25 * pot {
        return view.raise_to(all);
    }
    view.raise_to(to)
}

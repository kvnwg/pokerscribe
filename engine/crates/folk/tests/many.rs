//! Many hands at once must play as one hand at a time does.

use folk::held::{KINDS, STARTS};
use folk::net::Net;
use folk::spot::{AFTER, BEFORE, MOODS};

/// The net asked as the player asks it, for one hand, and for all hands at once, as a council does: the same but for the order of the sums.
#[test]
fn all_hands_at_once_are_the_same_as_one_by_one() {
    let mut rng = nlhe::Rng::new(11);
    for person in folk::persons(1_317_842, 5, 4).expect("a tuning seed") {
        let (net, seat, _): (&std::sync::Arc<Net>, _, _) = person.open();
        for street in 0..4 {
            let side = (street > 0) as usize;
            let spot: Vec<f32> = (0..MOODS + if side == 0 { BEFORE } else { AFTER }).map(|_| rng.below(1000) as f32 / 700.0 - 0.3).collect();
            let deep = net.deep(side, &spot, &seat[side]);
            let stance = net.stance(side, &net.part(side, &spot), &seat[side]);
            assert!(stance.deep.iter().zip(&deep).all(|(a, b)| (a - b).abs() < 1e-3 * (1.0 + b.abs())));
            let sizes = |hand| (net.sizes(side, &deep, net.traits(street, hand)), net.sizes_of(side, &stance, net.traits(street, hand)));
            assert!((0..60).map(sizes).all(|(a, b)| a.iter().zip(b).all(|(a, b)| (a - b).abs() < 1e-5)));
            let hands: Vec<u8> = (0..if side == 0 { STARTS } else { KINDS } as u8).collect();
            for (call, raise) in [(true, true), (true, false), (false, true), (false, false)] {
                let one = |&hand: &u8| net.does(&stance, net.traits(street, hand as usize), call, raise);
                for which in 0..3 {
                    let all = net.does_with(&stance, street, &hands, call, raise, which);
                    assert!(hands.iter().zip(&all).all(|(hand, x)| (one(hand)[which] - x).abs() < 1e-5));
                    // Whatever others are asked about.
                    assert!(hands.iter().zip(&all).all(|(&hand, x)| net.does_with(&stance, street, &[hand], call, raise, which)[0].to_bits() == x.to_bits()));
                }
                let moves = |&hand: &u8| net.moves(side, &deep, net.traits(street, hand as usize), call, raise);
                assert!(hands.iter().all(|hand| one(hand).iter().zip(moves(hand)).all(|(a, b)| (a - b).abs() < 1e-5)));
            }
        }
    }
}

//! `sure=X` and `rise=X`: how sure the council must be that a player is unlike us, at the start and more with every hand (`docs/research/runs/council/alone/README.md`).

use council::agent::{Named, Trial};
use council::notes::GATE;

#[test]
fn the_word_is_read_with_its_rules() {
    let of = |x: &str| Trial::split(&format!("sure={x}")).map(|(trial, rest)| (trial.sure, rest));
    assert_eq!(Trial::default().sure, GATE);
    assert_eq!(of("0.999"), Ok((0.999, String::new())));
    assert_eq!(Trial::split(&format!("sure={GATE}")).unwrap().0, Trial::default(), "the usual line said out loud");
    for wrong in ["0.9", "1", "1.5", "nan", "on", ""] {
        assert!(of(wrong).is_err(), "sure={wrong} was taken");
    }
    let named = Named::parse("FILE?kinds=G&notes=on&gate=on&pays=0.19&credit=60&copies=2&counts=now&sure=0.999&salt=1").expect("a name");
    assert_eq!(named.trial.sure, 0.999);
}

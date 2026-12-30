//! The two candidates for the council's version after the next one are what their page says, and nothing else about them is new.

use council::agent::{Named, Options, Trial};
use council::fitted::Pull;
use council::fixed::{Allowed, Bluffs};
use council::models::Kind;

/// The councils of `docs/research/runs/council/after_next/PLAN.md` are what the page says.
#[test]
fn the_versions_after_the_next() {
    let v1b = "salt=1&home=seat&pays=0.15&credit=7.5&agree=off&bluffs=agree";
    let [name, five] = ["", "&kinds=GTDRP"].map(|more| format!("file?{v1b}{more}"));
    let named = Named::parse(&name).expect("a name");
    let trial = Trial { agree: false, allowed: Allowed { bluffs: Bluffs::Agreed, ..Allowed::default() }, ..Trial::default() };
    assert_eq!((named.trial, named.options.kinds.clone()), (trial, Kind::ALL.to_vec()));
    // X1 is V1b with a fifth kind, and may be an agent's name.
    let x1 = Named::parse(&five).expect("a name");
    assert_eq!(x1.trial, trial);
    assert_eq!(x1.options.kinds, Kind::ALL.into_iter().chain([Kind::People]).collect::<Vec<_>>());
    let four = Options { kinds: Kind::ALL.to_vec(), ..x1.options };
    assert_eq!(four, named.options, "nothing else is different");
    // X2 is X1 with fitted models. The manager opened names to them on 29 December 2026, for a council that is trusted more where it sits alone
    // (`docs/research/runs/council/alone/README.md`). An exam still refuses them: `NOT_IN_AN_EXAM` in `tools/exam/make_config.py`.
    let words = format!("{v1b}&kinds=GTDRP&pull=1:1:0.03");
    let (x2, rest) = Trial::split(&words).expect("a trial");
    assert_eq!(x2, Trial { pull: Some(Pull { before: 1.0, after: 1.0, floor: 0.03, share: 0.0, cut: 0.0 }), ..trial });
    assert_eq!(rest, "salt=1&home=seat&pays=0.15&credit=7.5&kinds=GTDRP");
    let text = format!("file?{words}");
    let named = Named::parse(&text).expect("a name");
    assert_eq!((named.trial, named.options), (x2, Named::parse(&five).expect("a name").options), "a name says the same as the trial's words");
}

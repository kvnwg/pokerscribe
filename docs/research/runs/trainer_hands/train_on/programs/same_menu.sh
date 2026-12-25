#!/bin/bash
# same_menu.sh : B's own moves (outside/src/plcp/walk.rs, copied from there line by line) against abstract_game's, at every decision point of B's game. About 2 minutes with the build and the count of its size. Leaves nothing in the engine.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)/engine"; X=crates/blueprint/examples/same_menu.rs W=crates/outside/src/plcp/walk.rs; mkdir -p crates/blueprint/examples; trap 'rm -f $X; rmdir crates/blueprint/examples 2>/dev/null || true' EXIT
after="0.5,1,a/1,a/1,a/-" before="0.4,0.6,1,2,a/0.75,1.25,a/1,a/a/-"
MENU="spec:limp=all open_sb=~ pre_hu=$before pre_mw=$before"; for s in flop turn river; do MENU="$MENU ${s}_hu=$after ${s}_mw=$after"; done
{ echo 'use nlhe::{Action, State, Street}; pub const MAX_MOVES: usize = 7;'
sed -n '/^const MAX_RAISES/p;/^fn sizes/,/^}/p' $W
echo '#[derive(Clone, Copy, Debug, PartialEq)]'; sed -n '/^pub struct Moves/,/^}/p;/^impl Moves/,/^}/p;/^struct Pot/,/^}/p' $W
echo 'impl Pot {'; sed -n '/^    fn at(s: &State) -> Pot/,/^    }/p' $W; echo '}'
sed -n '/^pub fn passive/,/^}/p;/^fn moves(/,/^}/p' $W
cat <<'E'
struct Count { points: u64, moves: u64, different: u64 }
fn walk(s: &State, raises: u32, menu: &abstract_game::TableMenus, c: &mut Count) {
    if s.current_player().is_none() { return; }
    let mut ours = Vec::new(); menu.actions(s, &mut ours);
    c.points += 1; c.moves += ours.len() as u64; c.different += (moves(s, raises).as_slice() != ours.as_slice()) as u64;
    for a in ours {
        let mut n = s.clone(); n.apply(a).unwrap();
        walk(&n, if n.street() != s.street() { 0 } else { raises + matches!(a, Action::RaiseTo(_)) as u32 }, menu, c);
    }
}
fn main() {
    let menu = blueprint::table_menus(&std::env::args().nth(1).unwrap()).unwrap();
    let mut c = Count { points: 0, moves: 0, different: 0 };
    walk(&abstract_game::table_root(6, 100).unwrap(), 0, &menu, &mut c);
    println!("{} decision points, {} moves, {} decision points where the two differ", c.points, c.moves, c.different);
}
E
} > $X
cargo run --release -q -p blueprint --example same_menu -- "$MENU"
cargo run --release -q -p blueprint --bin blueprint -- size --players 6 --stack 100 --menu "$MENU" --buckets 200

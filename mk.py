"""Applies the audit's scratch change to a checkout: python3 mk.py from the repository's root, after
population.rs (with RANKING_HERE) is in engine/crates/abstract_game/src/."""
import re
X="engine/crates/"
def sub(path, pairs):
    t=open(X+path).read()
    for old,new in pairs:
        assert t.count(old)>=1, (path, old[:60]); t=t.replace(old,new,1)
    open(X+path,"w").write(t)
rank=re.search(r'const PREFLOP_RANKING: \[&str; 169\] = \[\n(.*?)\n\];',open(X+"oppmodel/src/bin/oppmodel/simbots.rs").read(),re.S).group(1)
sub("abstract_game/src/population.rs",[("RANKING_HERE",rank)])
sub("abstract_game/src/lib.rs",[("mod ranker;","mod population;\nmod ranker;")])
sub("cfr/src/game.rs",[("    /// True where negative-regret pruning","""    /// AUDIT: which other seats are bots in a traversal for `player` (0: none).
    fn draw_outsiders(&self, _player: usize, _rng: &mut Rng) -> u64 {
        0
    }

    /// AUDIT: the action index a bot seat `q` takes, `None` for a learner.
    fn outsider(&self, _state: &Self::State, _q: usize, _types: u64, _rng: &mut Rng) -> Option<usize> {
        None
    }

    /// True where negative-regret pruning""")])
call="self.external(w, &c, player, walk, boosted, depth + 1)"
sub("cfr/src/mccfr.rs",[
 ("self.external(w, &root, p, Walk { prune, boost }, false, 0);","let types = self.game.draw_outsiders(p, &mut w.rng);\n                    self.external(w, &root, p, Walk { prune, boost }, false, 0, types, 1.0);"),
 ("    fn external(","    #[allow(clippy::too_many_arguments)]\n    fn external("),
 ("        boosted: bool,\n        depth: usize,\n    ) -> f64 {","        boosted: bool,\n        depth: usize,\n        types: u64,\n        reach: f64,\n    ) -> f64 {"),
 (call,call[:-1]+", types, reach)"),
 ("            Node::Player(q) => {\n                let mut f = w.scratch.take(depth);","""            Node::Player(q) => {
                if types != 0 && q != player {
                    if let Some(i) = self.game.outsider(s, q, types, &mut w.rng) {
                        let c = child(&self.game, s, i as crate::game::Action);
                        return self.external(w, &c, player, walk, boosted, depth + 1, types, reach);
                    }
                }
                let mut f = w.scratch.take(depth);"""),
 ("                let v = if q == player {\n                    let threshold","""                let v = if q == player {
                    // At a table with bots no other seat's nodes keep this seat's average where
                    // only bots lead, so the learner adds its own, by its own reach.
                    if types != 0 && reach > 0.0 {
                        if let Some(sum) = sum {
                            self.sums.add(sum, &f.probs, reach * (self.game.num_players() - 1) as f64);
                        }
                    }
                    let threshold"""),
 ("self.external(w, &c, player, walk, bi, depth + 1)","self.external(w, &c, player, walk, bi, depth + 1, types, reach * f.probs[i])"),
 (call,call[:-1]+", types, reach)"),
])
sub("abstract_game/src/table_game.rs",[
 ("    edges: Vec<TableEdge>,\n    endings: Vec<Ending>,\n}","    edges: Vec<TableEdge>,\n    endings: Vec<Ending>,\n    spots: Vec<crate::population::Spot>,\n}"),
 ("        let first = self.edges.len();\n        self.nodes.push(TableNode {","""        let first = self.edges.len();
        self.spots.push(crate::population::Spot {
            current: state.max_bet() as u16,
            bet: state.bets()[player] as u16,
            stack: state.stacks()[player] as u16,
            pot: state.pot() as u16,
        });
        self.nodes.push(TableNode {"""),
 ("    fn prune_exempt(&self, state: &TableState) -> bool {","""    fn draw_outsiders(&self, player: usize, rng: &mut Rng) -> u64 {
        crate::population::draw(self.players, player, rng)
    }

    fn outsider(&self, state: &TableState, q: usize, types: u64, rng: &mut Rng) -> Option<usize> {
        let kind = (types >> (10 * q)) & 1023;
        if kind == 0 {
            return None;
        }
        let node = &self.tree.nodes[state.node as usize];
        let spot = &self.tree.spots[state.node as usize];
        let n = self.players;
        let hole = [state.cards[2 * q], state.cards[2 * q + 1]];
        let board = &state.cards[2 * n..2 * n + node.street.board_len()];
        Some(crate::population::choose(kind, spot, hole, board, self.tree.actions(state.node), rng))
    }

    fn prune_exempt(&self, state: &TableState) -> bool {"""),
])
print("patched")

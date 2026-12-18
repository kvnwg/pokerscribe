//! Explicit game trees for the tests: the paper's hand-worked Examples 1 to 3, and random small
//! games with private types and public actions (the theorem's checks).

use cfr::{Action, Game, InfoKey, Node, Rng};

use crate::toy::{PubSeq, Toy};

#[derive(Clone, Debug)]
pub enum Kind {
    Terminal(Vec<f64>),
    Chance(Vec<(usize, f64)>),
    Player {
        player: usize,
        key: InfoKey,
        children: Vec<usize>,
    },
}

#[derive(Clone, Debug)]
pub struct TreeNode {
    pub kind: Kind,
    /// The public state, `None` while private information is being dealt.
    pub public: Option<PubSeq>,
    /// Each player's private information here.
    pub private: Vec<u32>,
}

/// A game given as its nodes; node 0 is the root.
#[derive(Clone, Debug, Default)]
pub struct TreeGame {
    pub players: usize,
    pub nodes: Vec<TreeNode>,
}

impl TreeGame {
    pub fn new(players: usize) -> Self {
        TreeGame {
            players,
            nodes: Vec::new(),
        }
    }

    fn add(&mut self, kind: Kind, public: Option<PubSeq>, private: Vec<u32>) -> usize {
        self.nodes.push(TreeNode {
            kind,
            public,
            private,
        });
        self.nodes.len() - 1
    }

    /// Adds a terminal with these payoffs.
    pub fn terminal(&mut self, payoffs: &[f64], public: PubSeq) -> usize {
        let private = vec![0; self.players];
        self.add(Kind::Terminal(payoffs.to_vec()), Some(public), private)
    }

    /// Adds a decision of `player` at information set `key`.
    pub fn decision(
        &mut self,
        player: usize,
        key: InfoKey,
        children: &[usize],
        public: PubSeq,
    ) -> usize {
        let private = vec![0; self.players];
        self.add(
            Kind::Player {
                player,
                key,
                children: children.to_vec(),
            },
            Some(public),
            private,
        )
    }

    /// Moves `root` to index 0 (the builders add children first).
    pub fn rooted(mut self, root: usize) -> Self {
        self.nodes.swap(0, root);
        let fix = |i: usize| {
            if i == 0 {
                root
            } else if i == root {
                0
            } else {
                i
            }
        };
        for n in &mut self.nodes {
            match &mut n.kind {
                Kind::Player { children, .. } => children.iter_mut().for_each(|c| *c = fix(*c)),
                Kind::Chance(out) => out.iter_mut().for_each(|(c, _)| *c = fix(*c)),
                Kind::Terminal(_) => {}
            }
        }
        self
    }
}

impl Game for TreeGame {
    type State = usize;

    fn num_players(&self) -> usize {
        self.players
    }

    fn root(&self) -> usize {
        0
    }

    fn node(&self, s: &usize) -> Node {
        match &self.nodes[*s].kind {
            Kind::Terminal(_) => Node::Terminal,
            Kind::Chance(_) => Node::Chance,
            Kind::Player { player, .. } => Node::Player(*player),
        }
    }

    fn chance_outcomes(&self, s: &usize, out: &mut Vec<(Action, f64)>) {
        if let Kind::Chance(o) = &self.nodes[*s].kind {
            out.extend(o.iter().enumerate().map(|(i, &(_, p))| (i as Action, p)));
        }
    }

    fn legal_actions(&self, s: &usize, out: &mut Vec<Action>) {
        if let Kind::Player { children, .. } = &self.nodes[*s].kind {
            out.extend(0..children.len() as Action);
        }
    }

    fn apply(&self, s: &mut usize, a: Action) {
        *s = match &self.nodes[*s].kind {
            Kind::Player { children, .. } => children[a as usize],
            Kind::Chance(o) => o[a as usize].0,
            Kind::Terminal(_) => panic!("no action at a terminal"),
        }
    }

    fn info_key(&self, s: &usize) -> InfoKey {
        match &self.nodes[*s].kind {
            Kind::Player { key, .. } => *key,
            _ => panic!("not a decision"),
        }
    }

    fn utility(&self, s: &usize, p: usize) -> f64 {
        match &self.nodes[*s].kind {
            Kind::Terminal(u) => u[p],
            _ => panic!("not a terminal"),
        }
    }
}

impl Toy for TreeGame {
    fn public(&self, s: &usize) -> Option<PubSeq> {
        self.nodes[*s].public
    }

    fn private(&self, s: &usize, p: usize) -> u32 {
        self.nodes[*s].private[p]
    }

    fn kind(&self, _s: &usize, a: Action) -> usize {
        (a as usize).min(2)
    }

    fn in_hand(&self, _s: &usize, _p: usize) -> bool {
        true
    }

    fn round_raises(&self, _s: &usize) -> usize {
        0
    }

    fn card_leaf(&self, _s: &usize) -> bool {
        false
    }

    fn history_id(&self, s: &usize) -> u128 {
        *s as u128
    }
}

fn seq(t: &[u8]) -> PubSeq {
    PubSeq::from_tokens(t)
}

/// The paper's Example 1 (activation). Players: i = 0, j = 1. `j` moves first: d (action 0)
/// ends with (-1, +1), enter (action 1) reaches S (public state [1]) where i alone acts: a'
/// (action 0) gives (0, 0), a (action 1) gives (+1, -1). Keys: j's 1, i's 2.
pub fn example1() -> TreeGame {
    let mut g = TreeGame::new(2);
    let d = g.terminal(&[-1.0, 1.0], seq(&[0]));
    let a0 = g.terminal(&[0.0, 0.0], seq(&[1, 0]));
    let a1 = g.terminal(&[1.0, -1.0], seq(&[1, 1]));
    let s = g.decision(0, 2, &[a0, a1], seq(&[1]));
    let root = g.decision(1, 1, &[d, s], PubSeq::EMPTY);
    g.rooted(root)
}

/// The paper's Example 2 (cross-opponent transfer). Players i = 0, j = 1, k = 2 (k has no
/// action). One simultaneous move: i in {a' (0), a (1)}, then j in {stay (0), d (1)} without
/// seeing i's. Payoffs: (a', .) (0, 0, 0); (a, stay) (0, -1, +1); (a, d) (-1, 0, +1). The
/// subgame is the whole game (public state empty, the root its only entry). Keys: i's 1, j's 2.
pub fn example2() -> TreeGame {
    let mut g = TreeGame::new(3);
    let hidden = Some(PubSeq::from_tokens(&[9]));
    let t = |g: &mut TreeGame, u: &[f64]| {
        let private = vec![0; 3];
        g.add(Kind::Terminal(u.to_vec()), hidden, private)
    };
    let a0s = t(&mut g, &[0.0, 0.0, 0.0]);
    let a0d = t(&mut g, &[0.0, 0.0, 0.0]);
    let a1s = t(&mut g, &[0.0, -1.0, 1.0]);
    let a1d = t(&mut g, &[-1.0, 0.0, 1.0]);
    let j_after_a0 = g.add(
        Kind::Player {
            player: 1,
            key: 2,
            children: vec![a0s, a0d],
        },
        hidden,
        vec![0; 3],
    );
    let j_after_a1 = g.add(
        Kind::Player {
            player: 1,
            key: 2,
            children: vec![a1s, a1d],
        },
        hidden,
        vec![0; 3],
    );
    let root = g.decision(0, 1, &[j_after_a0, j_after_a1], PubSeq::EMPTY);
    g.rooted(root)
}

/// The paper's Example 3, the leak. i = 0, j = 1; j moves first: d (0) ends with (0, 0), enter
/// (1) reaches S (public state [1]) where i acts: a' (0) gives (0, 0), a (1) gives (0, -1).
pub fn example3_leak() -> TreeGame {
    let mut g = TreeGame::new(2);
    let d = g.terminal(&[0.0, 0.0], seq(&[0]));
    let a0 = g.terminal(&[0.0, 0.0], seq(&[1, 0]));
    let a1 = g.terminal(&[0.0, -1.0], seq(&[1, 1]));
    let s = g.decision(0, 2, &[a0, a1], seq(&[1]));
    let root = g.decision(1, 1, &[d, s], PubSeq::EMPTY);
    g.rooted(root)
}

/// The paper's Example 3, self-harm. i = 0, j = 1, zero-sum; i alone acts at the root (the
/// subgame is the whole game): a (0) gives (1, -1), a' (1) gives (0, 0).
pub fn example3_self_harm() -> TreeGame {
    let mut g = TreeGame::new(2);
    let a = g.terminal(&[1.0, -1.0], seq(&[0]));
    let a0 = g.terminal(&[0.0, 0.0], seq(&[1]));
    let root = g.decision(0, 1, &[a, a0], PubSeq::EMPTY);
    g.rooted(root)
}

/// A random game: each of `players` players is dealt one of `types` private types (chance,
/// random probabilities), then a random public tree (every action public, some public chance
/// nodes, random acting players) of at most `depth` steps. Payoffs random per types and
/// terminal; zero-sum if `zero_sum`. Keys: player, own type << 4, public node << 8.
pub fn random_game(
    rng: &mut Rng,
    players: usize,
    types: usize,
    depth: usize,
    zero_sum: bool,
) -> TreeGame {
    // The public tree's shape, shared by every deal.
    #[derive(Clone)]
    enum Shape {
        End,
        Chance(Vec<(usize, f64)>),
        Act(usize, Vec<usize>),
    }
    let mut shape: Vec<(Shape, PubSeq)> = Vec::new();
    fn grow(
        rng: &mut Rng,
        shape: &mut Vec<(Shape, PubSeq)>,
        players: usize,
        depth: usize,
        at: usize,
        public: PubSeq,
    ) -> usize {
        let me = shape.len();
        shape.push((Shape::End, public));
        if at > 0 && (at >= depth || rng.next_f64() < 0.2) {
            return me;
        }
        let kind = if at > 0 && rng.next_f64() < 0.15 {
            let p = 0.2 + 0.6 * rng.next_f64();
            let mut out = Vec::new();
            for (o, q) in [(0u8, p), (1, 1.0 - p)] {
                let mut next = public;
                next.push(4 + o);
                out.push((grow(rng, shape, players, depth, at + 1, next), q));
            }
            Shape::Chance(out)
        } else {
            let player = rng.below(players);
            let actions = 2 + rng.below(2);
            let mut out = Vec::new();
            for a in 0..actions {
                let mut next = public;
                next.push(a as u8);
                out.push(grow(rng, shape, players, depth, at + 1, next));
            }
            Shape::Act(player, out)
        };
        shape[me].0 = kind;
        me
    }
    grow(rng, &mut shape, players, depth, 0, PubSeq::EMPTY);

    let mut g = TreeGame::new(players);
    // Instantiate the shape below every deal; returns the node of shape node `i`.
    fn build(
        g: &mut TreeGame,
        rng: &mut Rng,
        shape: &[(Shape, PubSeq)],
        i: usize,
        types: &[u32],
        zero_sum: bool,
    ) -> usize {
        let n = types.len();
        let (kind, public) = shape[i].clone();
        let private = types.to_vec();
        match kind {
            Shape::End => {
                let mut u: Vec<f64> = (0..n).map(|_| 4.0 * rng.next_f64() - 2.0).collect();
                if zero_sum {
                    let mean = u.iter().sum::<f64>() / n as f64;
                    u.iter_mut().for_each(|x| *x -= mean);
                }
                g.add(Kind::Terminal(u), Some(public), private)
            }
            Shape::Chance(out) => {
                let kids: Vec<(usize, f64)> = out
                    .iter()
                    .map(|&(c, p)| (build(g, rng, shape, c, types, zero_sum), p))
                    .collect();
                g.add(Kind::Chance(kids), Some(public), private)
            }
            Shape::Act(player, out) => {
                let kids: Vec<usize> = out
                    .iter()
                    .map(|&c| build(g, rng, shape, c, types, zero_sum))
                    .collect();
                let key = player as u64 | (types[player] as u64) << 4 | (i as u64) << 8;
                g.add(
                    Kind::Player {
                        player,
                        key,
                        children: kids,
                    },
                    Some(public),
                    private,
                )
            }
        }
    }
    // The deal: player 0's type, then player 1's, and so on.
    fn deal(
        g: &mut TreeGame,
        rng: &mut Rng,
        shape: &[(Shape, PubSeq)],
        types: &mut Vec<u32>,
        players: usize,
        count: usize,
        zero_sum: bool,
    ) -> usize {
        if types.len() == players {
            return build(g, rng, shape, 0, types, zero_sum);
        }
        let w: Vec<f64> = (0..count).map(|_| 0.2 + rng.next_f64()).collect();
        let total: f64 = w.iter().sum();
        let mut kids = Vec::new();
        for (t, x) in w.iter().enumerate() {
            types.push(t as u32);
            kids.push((
                deal(g, rng, shape, types, players, count, zero_sum),
                x / total,
            ));
            types.pop();
        }
        let mut private = types.clone();
        private.resize(players, 0);
        g.add(Kind::Chance(kids), None, private)
    }
    let root = deal(
        &mut g,
        rng,
        &shape,
        &mut Vec::new(),
        players,
        types,
        zero_sum,
    );
    g.rooted(root)
}

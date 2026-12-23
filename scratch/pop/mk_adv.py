"""Second scratch change, on top of mk.py: restricted-response training (POP_ADV=1). The agent and
the free opponents ("adversaries") keep separate regrets; the bots meet the agent only.
    python3 scratch/pop/mk_adv.py     from the repository's root, once."""
X="engine/crates/cfr/src/"
def sub(path, pairs):
    t=open(X+path).read()
    for old,new in pairs:
        n=t.count(old); assert n==1 or (n==2 and "self.lookup(s, n, q)" in old), (path, n, old[:70])
        t=t.replace(old,new,1)   # external() stands before outcome(), which has the same lookup lines
    open(X+path,"w").write(t)
sub("mccfr.rs",[
 ("    pub regret: Regrets,\n    pub sums: Sums,\n}","    pub regret: Regrets,\n    pub sums: Sums,\n    /// AUDIT: the adversaries' regrets (POP_ADV=1), laid out as the agent's.\n    pub adv: Option<Regrets>,\n}"),
 ("            sums: Sums::new(),\n        };","            sums: Sums::new(),\n            adv: std::env::var(\"POP_ADV\")\n                .is_ok_and(|v| v == \"1\")\n                .then(|| Regrets::new(cfg.storage, cfg.regret_floor)),\n        };"),
 ("                        self.regret.ensure(offset);\n                        self.sums.ensure(offset);\n","                        self.regret.ensure(offset);\n                        self.sums.ensure(offset);\n                        if let Some(adv) = &self.adv {\n                            adv.ensure(offset);\n                        }\n"),
 ("                core.regret.ensure(slot);\n","                core.regret.ensure(slot);\n                if let Some(adv) = &core.adv {\n                    adv.ensure(slot);\n                }\n"),
 ("""                    let types = self.game.draw_outsiders(p, &mut w.rng);
                    self.external(w, &root, p, Walk { prune, boost }, false, 0, types, 1.0);""",
  """                    let mut types = self.game.draw_outsiders(p, &mut w.rng);
                    if self.adv.is_some() {
                        // The adversary at p learns against the agent in another seat.
                        let k = w.rng.below(self.game.num_players() - 1);
                        let agent = if k >= p { k + 1 } else { k };
                        let free = 1u64 << 63 | (agent as u64 + 1) << 60;
                        self.external(w, &root, p, Walk { prune, boost }, false, 0, free, 1.0);
                        types |= 1 << 63;
                    }
                    self.external(w, &root, p, Walk { prune, boost }, false, 0, types, 1.0);"""),
 ("""                let (off, sum) = self.lookup(s, n, q);
                f.probs.resize(n, 0.0);
                self.regret.matching(off, &mut f.probs);
                let v = if q == player {""",
  """                let (off, sum) = self.lookup(s, n, q);
                f.probs.resize(n, 0.0);
                // Restricted response: bit 63 on; bits 60 to 62 the agent's seat + 1, or 0 where
                // the learner is the agent. Every other free seat plays the adversaries' regrets.
                let split = types >> 63 != 0;
                // Every other seat a bot: their play never changes, so weighting this seat's average
                // by their reach is harmless. Beside learners it isn't (their reach moves with time).
                let solo = types != 0
                    && (0..self.game.num_players()).all(|k| k == player || types >> (10 * k) & 1023 != 0);
                let seat = (types >> 60 & 7) as usize;
                let agent = if seat == 0 { player } else { seat - 1 };
                let (regret, sum) = match &self.adv {
                    Some(adv) if split && q != agent => (adv, None),
                    _ => (&self.regret, sum),
                };
                regret.matching(off, &mut f.probs);
                let v = if q == player {"""),
 ("                            && self.regret.get(off + i) < threshold","                            && regret.get(off + i) < threshold"),
 ("                        self.regret\n                            .update_weighted(","                        regret\n                            .update_weighted("),
 ("                        self.regret.update(off, &f.values, v, &f.explored);\n                    }\n                    v\n                } else {\n                    if let Some(sum) = sum {",
  "                        regret.update(off, &f.values, v, &f.explored);\n                    }\n                    v\n                } else {\n                    if let Some(sum) = sum {"),
 ("                    if types != 0 && reach > 0.0 {","                    if solo && reach > 0.0 {"),
 ("                            self.sums.add(sum, &f.probs, reach * (self.game.num_players() - 1) as f64);",
  "                            let k = if split { 1 } else { self.game.num_players() - 1 };\n                            self.sums.add(sum, &f.probs, reach * k as f64);"),
 ("        self.core.regret.scale_all(self.core.places.used_slots(), d);\n","        self.core.regret.scale_all(self.core.places.used_slots(), d);\n        if let Some(adv) = &mut self.core.adv {\n            adv.scale_all(self.core.places.used_slots(), d);\n        }\n"),
])
t=open(X+"checkpoint.rs").read()
old="                self.core.sums.dump(used_sums, |bytes| out.bytes(bytes))?;\n"
assert t.count(old)==1
t=t.replace(old,old+"                if let Some(adv) = &self.core.adv {\n                    adv.dump(used, |bytes| out.bytes(bytes))?;\n                }\n")
old="""            .load(used_sums as usize, |bytes| inp.bytes(bytes))?;
        finish(&mut inp)?;"""
assert t.count(old)==1
t=t.replace(old,"""            .load(used_sums as usize, |bytes| inp.bytes(bytes))?;
        if let Some(adv) = &mut solver.core.adv {
            adv.load(used as usize, |bytes| inp.bytes(bytes))?;
        }
        finish(&mut inp)?;""")
open(X+"checkpoint.rs","w").write(t)
print("patched for POP_ADV")

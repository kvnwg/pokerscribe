# The council, frozen

**24 December 2026. This is no adoption and no launch.** It fixes what an exam would test, before anybody outside this work shows it a new kind of
weak player. Whether it sits the exam is the owner's decision (`PLAN.md`, "For the owner").

**The version:** *with* memory (notes and gate), hedge 0.3. In full:

```
council:FILE?tables=DIR&read=never-all-in+near-all-in&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat
```

It is the same as the shorter name that was measured, `FILE?tables=DIR&read=never-all-in+near-all-in&map=1&salt=1&home=seat`. A test holds the two together
(`the_frozen_name_is_the_version_that_was_measured`).

| Setting | Value | What it is |
| --- | --- | --- |
| `FILE`, `DIR` | open | The strategy file and its card tables. Best the exam's fixed file (R+): then all it wins more comes from the council |
| `read` | `never-all-in+near-all-in` | How the file reads bets it doesn't know, as in every exam |
| `map` | 1 | The file stays on the disk. It changes no move |
| `kinds` | `GTDR` | All four kinds of model: invented (300), learned (16), doubles (16), amateurs (200) |
| `notes`, `gate` | on | Remember each player for the session. Act only if everybody still in is 95% sure to be unlike our file |
| `hedge` | 0.3 | How much a loss against copies of our file counts |
| `salt` | 1 | The same spot always gets the same answer |
| `asked`, `set` | 12, 0 | The twelve models of each kind that fit a player best |
| `home` | `seat` | Our file's own moves stay truly random |
| `loudest`, `limit` | not set | No cap on what one hand may say, no time limit |

**Fixed in the code, without a switch:** the models are drawn with seed 1 (`library_seed`); 24 deals a kind for a first look, then 72 more; 100 deals against copies of our
file; every kind must see a gain after one standard error; the gate at 95%.

**The code:** the folder `engine/` as git's tree `049f2219db4bc91724626342f3e745374d5fb9dd`. Any change to a move of the council is a new version and
needs a new freeze.

**On which grounds.** The rule in `PLAN.md`, step 1: safe among strong strangers (+0.4 ± 0.3), against players who change, and at the three weak kinds
(+16.4 ± 0.5, 1,500 sessions). Step 1b: the small attacker wins -0.3 ± 0.2 more. **What it fails:** the two-step attack, +18.4 ± 4.3 where the line is +5. That belongs on its
label. **At a kind of weak player nobody here had seen**, opened after the freeze: +32.3 ± 2.8 (`PLAN.md`, "The blind check").

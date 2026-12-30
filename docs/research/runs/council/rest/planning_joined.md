# Planning ahead, joined with the lock: fresh eyes on commit 08c0c2532

**Status, 30 December 2026, 17:50 UTC: FIRST WORD, not the answer.** The manager's order of 17:16 UTC, before tonight's exam. $0, lab file, this machine.

- **One mistake so far, and it is in a test, not in the engine.** `it_plans_only_against_those_whom_a_weak_kind_explains` (`engine/crates/council/tests/again.rs`) fails on 08c0c2532 and on everything after it that has the same file (3 passed, 1 failed). So the pull request's check would be red. **Why:** the council turns every hand so that the button sits in the first chair and counts the notes by these chairs (`turned`, `known_at`). The test hands its notes over by the old chairs, so some of them lie at the wrong player, and one player still in has none. **The mend is one line** ([again.patch](planning_joined/again.patch), `.map(|s| turned(&s))`). With it all 4 pass. Real play uses the right chairs.
- (a) **The clashes are solved as I meant them.** I solved them once more by myself, without looking at the commit. The two agree in every line but for the order of two fields. What is left over is `trust=`, the sample for whoever strikes, and new seeds.
- (b), (c), (d): playing.

# Mark 3's census on Kevin's Mac (candidate (b)'s cost): brief

3 Dec 2026, S1b - 1 for Manager Fred. ROADMAP 4.2 and 4.5: before S1b.0 ranks (b), a census at
$0 narrows its cost. Mark 3 plays against itself at blueprint speed, and the census counts the
share of hands reaching each street, the share multiway, and the decisions a hand by street and
players in. The cost model's f (in at the flop), m (of those, three or more) and multiway
decisions a hand are guesses today (4.5: low 0.20, 0.2; central 0.25, 0.3; high 0.30, 0.4).
This replaces them with Mark 3's own figures. $0: nothing rented. Minutes on the Mac.

## Result (4 Dec 2026)

Run on Kevin's Mac at about 00:25 UTC by this brief exactly (main at 0a623f81, 4 threads), it
printed `N DONE` in 8.2 s:

| | Mark 3 (N) | The lab R0 (stand-in) |
| --- | ---: | ---: |
| f, the share of seat-hands in at the flop | 0.1870 | 0.1655 |
| m, the share of those with three or more players | 0.1281 | 0.1181 |
| Multiway postflop decisions a hand | 0.2727 | 0.2339 |

Both sit under 4.5's low case (f 0.20, m 0.2). ROADMAP 4.5's cost model now uses Mark 3's f and
m. The split by street is in `~/mark3-census/n.json` on the Mac, not in the repository.

## What runs

`search census` (`engine/crates/search/README.md`, "The census"): one table file in every seat,
200,000 deals, the counts of every finished hand. The match itself is the arena's, scored as
all-in equity; its result among six copies of one file isn't read.

| Run | Agent | Seed |
| --- | --- | --- |
| The census | Mark 3 with `read=never-all-in` (N, R0's read rule), 200,000 deals, 4 threads | 1,301,521 |

R0 is Mark 3 with N and P (`../../roadmap/r0.json`).
- **N** changes only how a raise off the menu is read. Among copies of one file, every raise is
  on its menu (the stand-in's off-tree share is 0), so N plays exactly as Mark 3 as built. On
  the stand-in both gave the same counts, so the as-built run isn't repeated.
- **P**, the purified file, isn't on the Mac. Purifying moves every mixed choice to its most
  likely action, which can change how often hands reach the flop. P's census runs wherever the
  purified file is (BR6 on Mark 3's job writes it on its machine). It is not part of this
  brief, and the figures here are Mark 3's with N.

**Reading**: reported, never judged. The figures go into ROADMAP 4.5's cost model for (b)
(f, m, multiway decisions a hand by street), in place of its guesses, before S1b.0 ranks (b).

**Stand-in** (3 Dec 2026, a cloud session's container, 2 threads): the lab R0 (the 64M lab file
purified, k10, `read=never-all-in`), 200,000 deals on seed 1,301,522, 4.1 s, 0.79 GB at its
peak (`census/lab_r0.json`):
- f 0.166, m 0.118;
- postflop decisions 2.69 a hand (0.449 a seat), of them multiway 0.234 a hand (0.039 a seat);
- by street, multiway decisions a hand: flop 0.160, turn 0.053, river 0.021.

The lab file is coarse (k10) and plays tight, so these sit under 4.5's low case. Mark 3's are
the figures that count.

## Brief

For Kevin to run by hand in Terminal on his Mac (zsh, `~/pokerscribe`). Every command starts
with `cd ~/pokerscribe && `, so it works from any folder. Nothing in it plays on any poker site:
it is Mark 3 against itself inside the engine.

- Keep the Mac plugged in, with the lid open, until step 3 prints its line. It takes minutes.
- Everything goes to `~/mark3-census`. Never delete `~/phase8/six-lean-1`, `~/abstraction` or
  `~/mark3`.

**1. Update and build.** Each line should end with `UPDATE OK`, `BUILD OK` and the two paths.

```zsh
cd ~/pokerscribe && git checkout main && git pull --ff-only && test -z "$(git status --porcelain --untracked-files=no)" && ls docs/research/runs/s1b/b_lab/CENSUS_MAC.md && echo UPDATE OK
cd ~/pokerscribe && caffeinate -i cargo build --release --manifest-path engine/Cargo.toml -p search --bin search && echo BUILD OK
cd ~/pokerscribe && ls -l ~/phase8/six-lean-1/strategy-1024000000.bps ~/abstraction/k200 && mkdir -p ~/mark3-census
```

**2. The census.** It writes one long line to a file, then prints `N DONE`. The second command
shows f, m, the multiway decisions a hand and the seconds.

```zsh
cd ~/pokerscribe && caffeinate -i engine/target/release/search census --strategy "$HOME/phase8/six-lean-1/strategy-1024000000.bps?read=never-all-in" --tables $HOME/abstraction/k200 --map on --deals 200000 --seed 1301521 --threads 4 --out ~/mark3-census/n.json > /dev/null 2> ~/mark3-census/n.err && echo N DONE || tail -5 ~/mark3-census/n.err
cd ~/pokerscribe && python3 -c 'import json, os; d = json.load(open(os.path.expanduser("~/mark3-census/n.json"))); print(*(f"{k} {d[k]:.4f}" for k in ("f", "m", "multiway_decisions_a_hand", "seconds")))'
```

If it prints an error in place of `N DONE`, stop and send the manager those lines.

**3. The zip.** Send `~/mark3-census-results.zip` to the manager (in Finder: Go, Home).

```zsh
cd ~/pokerscribe && git rev-parse --short HEAD > ~/mark3-census/commit.txt && (cd ~/mark3-census && zip -q -r ../mark3-census-results.zip .) && ls -l ~/mark3-census-results.zip
```

## Checked at $0 in a cloud container

3 Dec 2026. Every command from step 1's build on was taken from this file and run under zsh
with a stand-in home: the lab R0 file in Mark 3's place, k10 tables in k200's, and `caffeinate`
as a pass-through. The update line was run without its `git checkout main && git pull`, since
the branch isn't merged yet.
- The build printed `BUILD OK` (1 minute 25 s from a clean target).
- The census printed `N DONE` in 3.9 s.
- The summary line printed f 0.1655, m 0.1181 and 0.2339 multiway decisions a hand.
- The zip held the census line, its log and the commit.
- Before N's run was the only one, the same deals as built gave the same four figures.

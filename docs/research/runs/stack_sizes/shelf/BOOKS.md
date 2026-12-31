# The shelf's two free books: what came out ($0, no file in this repository)

**Like you're five:** here stands which books are printed, how thick they are, and their fingerprints. Whether they are any good, `CHECK.md` asks afterwards.

| | `two-50` | `six-25` |
| --- | --- | --- |
| **Status** | **Whole, 30 December, 15:35 UTC** | **Whole, 30 December, 20:31 UTC** |
| For | Two players, 50 blinds each | Six players, 25 blinds each |
| Practice | 40 million rounds, 3 h 18 min on 4 cores | 160 million rounds, 4 h 54 min on 4 cores |
| Numbers in it | 207,221,645, as planned | 600,364,383, as planned |
| Memory at most | 3.5 GB | 8.9 GB |
| Settings | `two-50.json` here | `six-25.json` here |

**`two-50` in figures:** between 20 and 40 million rounds its moves still changed by 0.090 (the trainer's own measure). At the lowest value the trainer allows lie 1.3% of the numbers before the flop, 0.6% on the flop and 0.3% on the river. The small forms were checked against the big files, number by number. **None of this says how well it plays.**

**`six-25` in figures:** between 80 and 160 million rounds its moves still changed by 0.046. At the lowest value lie 0.1% of the numbers before the flop, 0.3% on the flop and 0.2% on the river. Its small forms were checked in the same way.

| File | Bytes | sha256 |
| --- | ---: | --- |
| `two-50.bps` | 414,445,144 | `f798291c8e97b1065c59e6af29dd68d731c0bfe52039c93872f9bbed7574e64e` |
| `two-50-10000000.small.bps` | 175,458,838 | `eedd03b30b2dca40cdd41253a7fbfac3f89eb646ac05a7e39b62d0716b382afd` |
| `two-50-20000000.small.bps` | 180,428,973 | `b164e34e39748b67ee17a00530be1dd62ab0df5c53006af0be970fd1b4e65a1e` |
| `two-50-40000000.small.bps` | 182,451,118 | `851a3ffd67cfdc0f054868ac8e63cf46c30eeba05ab8b0dee254462b56035f9c` |
| `six-25.bps` | 1,200,730,530 | `e45fd5fad78fece7478c3613e8e64624f55bdb0474d2fcb2929351476171faf3` |
| `six-25-40000000.small.bps` | 82,363,729 | `4e658ececdedd2190f7d33aa2829b52d755feaabcee4ddd3ef719bc3e98ead1b` |
| `six-25-80000000.small.bps` | 87,669,331 | `d18162bd34dff1b7d26c6eb80c9babc6d26e42da0bbea969715725de6ccd77c5` |
| `six-25-160000000.small.bps` | 91,612,936 | `7e28610fe937edf99a05004d4a497b1d012126e11dddaa9a744cadeb52fa62a0` |

**The big file is the one after the last round; the `small` one with the last number is the same book in its small form.** All of them lie in `/root/shelf` on this session's machine, which isn't kept for ever: they should travel soon.

**The files of the check** (settings in `check.py`, all trained by 22:20 UTC, 1 h 38 min together, $0):

| File | Bytes | sha256 |
| --- | ---: | --- |
| `small-50.bps` | 9,048,275 | `93b181e04ea019a440de148db505289a8e460a3e68745f45e55cc9f8d3655534` |
| `small-100.bps` | 19,062,678 | `8cf3aba299c1081067b453d77fcf92d86aa287703e14b6dc3aa5f254760b6140` |
| `odd2.bps` | 1,759,933 | `ffe6ddb753c042295a442b53eb1855b067df7593e35f53d9a0155422b4b7355b` |
| `third2.bps` | 2,280,749 | `6f9bb24f1d17f9e446b3401d04187bc946d2a249672579caa11c6be86346c19a` |
| `mwi25.bps` | 517,728,365 | `e3dd469e19ede8aefff51ea67dfc1b20b28094c462b8f186dd9e80559e8b8077` |
| `odd25.bps` | 45,515,783 | `375f15f359acd0d9224b91fdd5ece5e3ad82b38a74d2be58201c96bf4874ba25` |

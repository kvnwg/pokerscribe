"""What the check for holes says in words, for ../../../exam/after/prepare.py --job: the bar is the exam's own, at most 5 bb/100 more than from R+."""
import json
import os

R_PLUS = (1.18, 0.46)       # what BR6 wins from R+ in R+'s own tree, from the third exam (../../../exam/next/RESULTS.md)
BIG_TREE = 1.66             # and from big-tree in its own (../../../exam/after/RESULTS.md): beside it, no bar
MOST = 5.0


def br6(folder: str) -> list:
    with open(os.path.join(folder, "after-br6--answer.jsonl"), encoding="utf-8") as f:
        x = json.loads(f.read().strip().splitlines()[-1])
    won, se = x["value"]["bb_per_100"], x["value"]["std_err"]
    more = won - R_PLUS[0]
    said = (f"**No hole: BR6 wins {more:+.2f} more from the new file than from R+, and {MOST:g} are allowed.**" if more <= MOST else
            f"**A HOLE: BR6 wins {more:+.2f} more from the new file than from R+, and only {MOST:g} are allowed.** The owner hears it at once. The file doesn't become ours without their word.")
    return [said, f"BR6 wins {won:+.2f} ± {se:.2f} from the new file in its own tree, a copy for every line, {R_PLUS[0]:+.2f} ± {R_PLUS[1]:.2f} from R+ in R+'s and {BIG_TREE:+.2f} from big-tree in its own "
            f"(bb/100 of play money, {x['iterations']:,} iterations, {x['train_seconds'] / 60:.0f} minutes, {(x.get('peak_resident_bytes') or 0) / 1e9:.0f} GB at most). The bar is on the figures as they are, errors not counted, as in every exam."]


READERS = {"br6": br6}

"""What the check for holes says in words, for ../../../exam/after/prepare.py --job: the bar is the exam's own, at most 5 bb/100 more than from R+."""
import json
import os

R_PLUS = (1.18, 0.46)       # what BR6 wins from R+ in R+'s own tree, from the third exam (../../../exam/next/RESULTS.md)
FIVE = (5.55, 0.54)         # and from `five`, our best bot's file, in its own (../../../exam/fourth/RESULTS.md): beside it, no bar
FIVES_SEATS = (29.7, -13.2, -30.5, 11.3, 15.7, 20.2)
SEATS = ("the button", "the small blind", "the big blind", "first to act", "second", "third")
MOST = 5.0


def br6(folder: str) -> list:
    with open(os.path.join(folder, "after-br6--answer.jsonl"), encoding="utf-8") as f:
        x = json.loads(f.read().strip().splitlines()[-1])
    won, se = x["value"]["bb_per_100"], x["value"]["std_err"]
    more = won - R_PLUS[0]
    said = (f"**No hole: BR6 wins {more:+.2f} more from the new file than from R+, and {MOST:g} are allowed.**" if more <= MOST else
            f"**A HOLE: BR6 wins {more:+.2f} more from the new file than from R+, and only {MOST:g} are allowed.** The owner hears it at once. The file doesn't become ours without their word.")
    out = [said, f"BR6 wins {won:+.2f} ± {se:.2f} from the new file in its own tree, a copy for every line, {R_PLUS[0]:+.2f} ± {R_PLUS[1]:.2f} from R+ in R+'s and {FIVE[0]:+.2f} ± {FIVE[1]:.2f} from `five` in its own "
           f"(bb/100 of play money, {x['iterations']:,} iterations, {x['train_seconds'] / 60:.0f} minutes, {(x.get('peak_resident_bytes') or 0) / 1e9:.0f} GB at most). The bar is on the figures as they are, errors not counted, as in every exam."]
    if won + 2 * se < 0:
        out.append("**But BR6 loses to it, and whoever plays the file's own moves against the file wins 0.** So BR6 has learned too little here, or something is wrong, and `No hole` can't be believed yet. The manager looks first.")
    if x["value"].get("by_seat"):
        out.append("By BR6's seat, from the new file and (from `five`): " + ", ".join(f"{who} {v[0]:+.1f} ({old:+.1f})" for who, v, old in zip(SEATS, x["value"]["by_seat"], FIVES_SEATS)) + ".")
    return out


READERS = {"br6": br6}

"""The rows of PLAN.md: who sits where, on which cards, how many. play.py plays them and read.py reads them. Nothing else says what a row is."""

# Row: the table; the bots in the chair that counts; whose plain file the play-outs go on with; the deals' seed; hands in a table number; how many numbers;
# pots under so many big blinds on the flop are looked at only now and then; the ways of averaging. The weak tables: their people's seed, and the first of their numbers
# (which people sit there).
STRONG = {"hands": 300, "whole": 10, "ways": "own,all"}
KIND = {"hands": 300, "whole": 20, "ways": "own", "players": 1316638, "first": 500000, "plain": "plain-big", "arms": ["ours", "yard"], "count": 120}
ROWS = {
    "ours-among-yards": {"table": "bot:{yard}", "arms": ["ours"], "plain": "plain-big", "seed": 1320201, "count": 800, **STRONG},
    "yard-among-ours": {"table": "bot:{ours}", "arms": ["yard"], "plain": "plain-four", "seed": 1320202, "count": 800, **STRONG},
    "outside": {"table": "strong:{BOT}", "arms": ["ours", "yard"], "plain": "plain-big", "seed": 1320203, "count": 750, **STRONG},
    "formula": {"table": "formula", "seed": 1320204, **KIND},
    "amateur": {"table": "amateur", "seed": 1320205, **KIND},
    "learned": {"table": "learned", "seed": 1320206, **KIND},
}
# The cheap twin of a row: the plain files alone in the same chair, on the same cards and then on many more. Nobody thinks there. Where two bots meet, the plain file of the
# five sits in for them. read.py takes what the files alone win from the twin, and from the row itself only the rest.
OF = {"ours": "plain-four", "yard": "plain-big"}      # the file under a bot
TIMES = 4      # so many times the row's numbers
TWINS = {}
for _n, _x in list(ROWS.items()):
    _seat = {"bot:{yard}": "strong:{plain-big}", "bot:{ours}": "strong:{plain-four}"}.get(_x["table"], _x["table"])
    TWINS[_n] = _n + "-files"
    ROWS[TWINS[_n]] = {**_x, "table": _seat, "arms": [f for f in map(OF.get, _x["arms"]) if f != _x["plain"]], "count": TIMES * _x["count"]}
WEAK = ("formula", "amateur", "learned")
PRACTICE = 1320216      # and the four after it: 1,320,216 to 1,320,220 are never counted
PRACTICE_FIRST = 490000      # the people of a practice at a weak table
PAIRS = 300      # as in the exam (../../exam/thinker/kit/settings-FOUR.json)

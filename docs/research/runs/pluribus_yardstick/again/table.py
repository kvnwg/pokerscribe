"""The rows of PLAN.md: who sits where, on which cards, how many. play.py plays them and read.py reads them. Nothing else says what a row is."""

# Row: the table; the bots in the chair that counts; whose plain file the play-outs go on with; the deals' seed; hands in a table number; how many numbers;
# the ways of averaging. The weak tables: their people's seed, and the first of their numbers (which people sit there).
ROWS = {
    "ours-among-yards": {"table": "bot:{yard}", "arms": ["ours"], "plain": "plain-big", "seed": 1320201, "hands": 100, "count": 700, "ways": "own,all"},
    "yard-among-ours": {"table": "bot:{ours}", "arms": ["yard"], "plain": "plain-four", "seed": 1320202, "hands": 100, "count": 700, "ways": "own,all"},
    "outside": {"table": "strong:{BOT}", "arms": ["ours", "best", "yard"], "plain": "plain-big", "seed": 1320203, "hands": 100, "count": 700, "ways": "own,all"},
    "formula": {"table": "formula", "arms": ["ours", "best", "yard"], "plain": "plain-big", "seed": 1320204, "hands": 300, "count": 100, "ways": "own", "players": 1316638, "first": 500000},
    "amateur": {"table": "amateur", "arms": ["ours", "best", "yard"], "plain": "plain-big", "seed": 1320205, "hands": 300, "count": 100, "ways": "own", "players": 1316638, "first": 500000},
    "learned": {"table": "learned", "arms": ["ours", "best", "yard"], "plain": "plain-big", "seed": 1320206, "hands": 300, "count": 100, "ways": "own", "players": 1316638, "first": 500000},
}
WEAK = ("formula", "amateur", "learned")
PRACTICE = 1320216      # and the four after it: 1,320,216 to 1,320,220 are never counted
PRACTICE_FIRST = 490000      # the people of a practice at a weak table
PAIRS, WHOLE_FROM = 300, 20      # as in the exam (../../exam/thinker/kit/settings-FOUR.json)

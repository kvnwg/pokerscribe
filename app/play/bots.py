"""Who can sit at the table, under plain names, and where a strategy file is looked for."""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from app.config.settings import app_data_dir

# How our own files read a bet they don't know. `tiny-first` is the mend for tiny bets (the owner, 26 December 2026): a street's first bet
# that is far smaller than any the file learned is no longer answered with the folds that belong to its smallest one.
READ = "read=never-all-in+near-all-in+tiny-first"
# The braver council (the owner, 30 December 2026): it trusts longer and dares more against players who are surely weak
# (docs/research/runs/exam/braver/FROZEN_BRAVER.md). A test holds the page, the exam it passed and this line together.
COUNCIL = "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&" \
          "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
# The same council where nobody else at the table is ours (docs/research/runs/exam/told/FROZEN_NEXT.md): it is told so (`shared=off`), behind a lock and
# a cap against people who only pretend to be weak (`fits=`, `shout=`), and it plans its later moves against whoever plays like a weak player (`ahead=`, `trust=`).
# Never where a second bot of ours sits. A test holds the page, the exam it passed and this line together.
ALONE = "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&" \
        "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&" \
        "fits=10:0.3&shout=1&ahead=12:2&trust=10:0.3&shared=off"
# What that bot does beside it: on the river its council's guess of the others' cards goes into the thinking, and after a fourth raise that is called
# it doesn't call the last chips with anything.
GUESS, REST = "hands=posterior@river:", "unless=lost"
# The mend for very big raises before the flop (the owner, 26 December 2026): answers learned beside the finished file, in a small file of their
# own. If it lies beside the strategy file under this name, our bot plays with it once somebody raises to 1.6 times our largest size or more
# (docs/research/runs/council/FROZEN_BIG_RAISES.md).
MEND, MEND_FROM = "big-raises.patch", "from=1.6"
PATCHED = "patched:"
# How our best bot thinks: on the flop, the turn and the river, and never a move that the file makes less than one time in a hundred. `D` of the exam it passed
# (docs/research/runs/exam/thinker/kit/settings-D.json). A test holds the two together.
SEARCH = "streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
BOTH = "both:"
OUTSIDE = "plcp:"

# The weak players come from the exam's tuning tables. The others are held out: nobody may get to know them.
TUNING_SEEDS = (1_316_601, 1_316_700)
WEAK = {
    "formula": ("Weak players, simple", "Five made-up players. Each has fixed habits: too loose, too careful, too wild."),
    "amateur": ("Weak players, amateurs", "Five typical beginners: they call too much, get attached to a pair, chase draws."),
    "learned": ("Weak players, like real people", "Five players who play the way people did in recorded hands."),
}

# Chairs around the table besides the person's.
OTHERS = 5
# What a person types in PokerScribe's folder: where, for the engine part, for a small bot, and to start. On Windows one
# script does all of it, whatever is still missing.
if sys.platform.startswith("win"):
    TERMINAL, ENGINE, MAKE, START = "PowerShell", r".\play_windows.cmd", r".\play_windows.cmd -NewBot", r".\play_windows.cmd"
else:
    TERMINAL, ENGINE, MAKE, START = "the Terminal", "./tools/play/setup_engine.sh", "./tools/play/make_bot.sh", "./run_mac.sh --play"


@dataclass(frozen=True)
class Lineup:
    key: str
    title: str
    about: str
    needs_file: bool


LINEUPS = [
    Lineup("both", "Our best bot",
           "Our strategy file, the council that watches how you play and uses it, and after the flop the bot thinks the hand through.", True),
    Lineup("council", "Our bot without thinking", "The strategy file and the council, no thinking.", True),
    Lineup("file", "Our bot alone", "Only the strategy file. It plays the same against everybody.", True),
    *(Lineup(kind, title, about, False) for kind, (title, about) in WEAK.items()),
    Lineup("mix", "A mix", "Two of our best bots, and one weak player of each kind.", True),
]
BY_KEY = {x.key: x for x in LINEUPS}


@dataclass(frozen=True)
class Strategy:
    """A strategy file under the engine's names: with the council on top, and alone. Both with the mend that lies beside it, if one does."""

    council: str
    alone: str
    label: str
    both: str = ""  # with the council on top and thinking below it: our best bot. Empty for a file that isn't ours
    told: str = ""  # our best bot where no second one of ours sits: it is told so. Empty for a file that isn't ours, and for a bot given by its whole name

    @property
    def best(self) -> str:
        """The strongest player that this file can be: one of ours is thought through, another's plays under the council alone."""
        return self.both or self.council

    @classmethod
    def of(cls, text: str) -> "Strategy":
        """From what a person gives: a file, FILE.bps?tables=DIR, plcp:FILE?tables=DIR, blueprint:FILE?..., patched:FILE?...|MEND, or a whole
        name council:FILE?... (then that very council plays), or both:council:FILE?...|... (then that very bot thinks)."""
        text = text.strip()
        thinks = text if text.startswith(BOTH) else None
        text, _, mend = text.removeprefix(BOTH).partition("|")
        mend = mend if text.startswith(PATCHED) else ""
        text = text.removeprefix(PATCHED)
        whole = text if text.startswith("council:") else None
        rest = text.removeprefix("council:").removeprefix("blueprint:")
        path, _, options = rest.partition("?")
        given = dict(x.partition("=")[::2] for x in options.split("&") if x)
        outside = path.startswith(OUTSIDE)
        file = Path(path.removeprefix(OUTSIDE)).expanduser()
        tables = given.get("tables")
        if tables is None and (file.parent / "tables").is_dir():
            tables = str(file.parent / "tables")  # where make_bot.sh puts them
        with_tables = f"tables={Path(tables).expanduser()}" if tables else ""
        mend = mend or given.get("patch", "")
        if not (mend or whole or outside) and (file.parent / MEND).is_file():
            mend = f"{file.parent / MEND}?{MEND_FROM}"

        def name(*options: str) -> str:
            options = [x for x in (with_tables, *options) if x]
            return (OUTSIDE if outside else "") + str(file) + ("?" + "&".join(options) if options else "")

        read = [] if outside else [f"read={given['read']}" if "read" in given else READ]
        alone = name() if outside else "blueprint:" + name(*read, "map=1")
        if mend:
            alone = f"{PATCHED}{alone}|{mend}"
        council = whole or "council:" + name(*read, "map=1", f"patch={mend}" if mend else "", COUNCIL)
        both = thinks or ("" if outside else f"{BOTH}{council}|over:{SEARCH}@{alone}")
        told = "" if whole or thinks or outside else f"{BOTH}{GUESS}{council.replace(COUNCIL, ALONE)}|over:{SEARCH}&{REST}@{alone}"
        return cls(council, alone, file.name, both, told)

    @property
    def file(self) -> Path:
        return Path(self.alone.removeprefix(PATCHED).removeprefix("blueprint:").removeprefix(OUTSIDE).partition("?")[0])

    @property
    def mend(self) -> Optional[Path]:
        """The file with its answers to very big raises before the flop, or None if it plays without."""
        return Path(self.alone.rpartition("|")[2].partition("?")[0]) if self.alone.startswith(PATCHED) else None

    def problem(self) -> Optional[str]:
        """What is missing, in plain words; None if the files are there."""
        if not self.file.is_file():
            return f"The strategy file isn't there: {self.file}"
        _, _, options = self.alone.partition("|")[0].partition("?")
        tables = next((x.removeprefix("tables=") for x in options.split("&") if x.startswith("tables=")), None)
        if tables and not Path(tables).is_dir():
            return f"The strategy file is there, but not its folder of card groups: {tables}"
        if self.mend and not self.mend.is_file():
            return f"The strategy file is there, but not its mend for very big raises: {self.mend}"
        return None


def home_made() -> Path:
    """Where make_bot.sh puts the small bot."""
    return app_data_dir() / "bot" / "strategy.bps"


def find(text: str = "") -> Tuple[Optional[Strategy], str]:
    """The strategy to play with, or None and what to do about it, in plain words."""
    if text.strip():
        strategy = Strategy.of(text)
        problem = strategy.problem()
        return (None, problem) if problem else (strategy, "")
    if home_made().is_file():
        strategy = Strategy.of(str(home_made()))
        problem = strategy.problem()
        return (None, problem) if problem else (strategy, "")
    return None, "There is no strategy file on this computer yet. Our bot can't play without one."


@dataclass(frozen=True)
class Chair:
    name: str   # as the engine knows the player
    label: str  # what the window says under the player's name


def table(key: str, strategy: Optional[Strategy], dice: random.Random) -> List[Chair]:
    """The five others, clockwise from the person's left. New weak players every time."""
    weak = lambda kind, chair: Chair(f"{kind}:{dice.randint(*TUNING_SEEDS)}/{dice.randrange(1_000_000)}#{chair}",
                                     {"formula": "weak, simple", "amateur": "weak, amateur", "learned": "weak, like a person"}[kind])
    if key in WEAK:
        seed, number = dice.randint(*TUNING_SEEDS), dice.randrange(1_000_000)
        return [Chair(f"{key}:{seed}/{number}#{k}", WEAK[key][0].split(", ")[1]) for k in range(OTHERS)]
    if strategy is None:
        raise ValueError("this table needs a strategy file")
    if key == "both":
        if not strategy.both:
            raise ValueError("this strategy file isn't one of ours: only ours can be played by the bot that thinks")
        return [Chair(strategy.both, "our best bot")] * OTHERS
    council, alone = Chair(strategy.council, "our bot, no thinking"), Chair(strategy.alone, "our bot, file alone")
    if key == "mix":
        best = Chair(strategy.best, "our best bot")
        five = [best, best, *(weak(kind, k) for k, kind in enumerate(WEAK))]
        dice.shuffle(five)
        return five
    return [council if key == "council" else alone] * OTHERS


def can_sit(key: str, strategy: Optional[Strategy]) -> bool:
    """Whether this table can be played with this file. Only one of ours can be thought through."""
    return not BY_KEY[key].needs_file or (strategy is not None and (key != "both" or bool(strategy.both)))


def adviser(key: str, strategy: Optional[Strategy]) -> Optional[str]:
    """Who answers "What would our bot do here?": the bot at the table, and our best one at a table of weak players, where it is the only one of ours."""
    if strategy is None:
        return None
    if key in WEAK and strategy.told:
        return strategy.told
    return {"file": strategy.alone, "council": strategy.council}.get(key) or strategy.best

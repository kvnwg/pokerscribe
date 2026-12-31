# The play table

A window with a poker table. You sit in one seat, our bots sit in the other five. It is play chips only, on your own computer,
without the internet.

**Only want to play against our best bot?** [PLAY_OUR_BEST_BOT.md](PLAY_OUR_BEST_BOT.md) is the short way, step by step.

![Your turn, dark](play_table_dark.png)

## Start it

On a Mac or on Linux. For Windows see [below](#on-a-windows-pc).

In the Terminal, in PokerScribe's folder. The first two steps are done once.

**1. The engine part.** It needs Rust, a free programming language. If Rust or Apple's command line tools are missing, the script
says so and prints the line that installs them.

```
./tools/play/setup_engine.sh
```

**2. A small bot of your own.** Your Mac makes it by itself: the bot plays six million rounds against itself. You can go on
working. The weak players need no such file, so you can also skip this step and play them first.

```
./tools/play/make_bot.sh
```

**3. The table.**

```
./run_mac.sh --play
```

Or press **Play our bots** in PokerScribe's window. While PokerScribe watches the screen it won't open the table: the two never run
together.

| Step | How long | On the disk while it works | On the disk afterwards |
| --- | --- | --- | --- |
| Rust, if it isn't there | a few minutes | 0.6 GB | 0.6 GB (more with Apple's tools, if those are missing too) |
| The engine part | about 1 minute | 0.3 GB | 0.01 GB |
| The small bot | about 12 minutes | 0.7 GB | 0.46 GB |

Have about 1 GB of free disk for a while: the setup needs it while it works.

These were measured on a Linux machine with 4 processor cores, not on a Mac. Making the bot took 1.7 GB of memory there. At the
table the program took about 0.5 GB, and most of that is the file, which the computer can put aside when it needs the room.

## On a Windows PC

One script does everything. It needs Python and Rust, which are free. If one is missing, it says so and prints the line that installs it.

**1. Get PokerScribe.** On its GitHub page: the green button **Code**, then **Download ZIP**. Right-click the file, **Extract All**. Open the folder that has
`play_windows.cmd` in it.

**2. Open PowerShell there.** Click into the address bar of the folder's window, type `powershell`, press Enter.

**3. Type this:**

```
.\play_windows.cmd
```

The first time it will most likely ask for these two. Press any key, so that the blinking cursor comes back. Then copy each line, press Enter, wait for it to end, then type `.\play_windows.cmd` again:

```
winget install -e --id Python.Python.3.13
winget install -e --id Rustlang.Rustup --override "-y --profile minimal --default-host x86_64-pc-windows-gnu"
```

Then it works by itself for 15 to 30 minutes, longer on an old PC: it builds the engine part, makes a small bot, and opens the table. From then on the
same line opens the table at once. A double-click on `play_windows.cmd` does the same.

| Step | How long | On the disk afterwards |
| --- | --- | --- |
| Python and Rust | 1 to 2 minutes with a fast connection | 0.9 GB for Rust, a little more for Python |
| The table's own Python packages | under a minute | 0.3 GB |
| The engine part | 1.5 to 2 minutes | almost nothing |
| The small bot | 10 to 15 minutes, and 1 to 1.5 to build the program that makes it | 0.5 GB |

Measured on two rented Windows machines with 4 processor threads, not on a PC at home. Have about 3 GB of free disk before the first time. About 2 GB of it stay
in use, PokerScribe itself included.

| Want | Type |
| --- | --- |
| Play with another file | `.\play_windows.cmd -Bot "FILE"` |
| Build the engine part again, after an update of PokerScribe | `.\play_windows.cmd -Again` |
| Make the small bot again | `.\play_windows.cmd -NewBot` |

- **No Visual Studio.** If Rust's installer says it needs Microsoft's build tools, ignore it: the script uses a kind of Rust that doesn't.
- **After a double-click Windows may warn about a file from the internet:** "More info", then "Run anyway". The script is a text file, so you can read it first.
- Your hands are kept in `Documents\PokerScribe hands` in your user folder, the small bot in `%APPDATA%\PokerScribe\bot`.

## Play

Everybody has 100 big blinds, 10,000 chips, full again every hand. The blinds are 50 and 100.

| Do | Button | Key |
| --- | --- | --- |
| Fold | Fold | F |
| Check or call | Check, Call | C |
| Bet or raise | Half pot, Pot, All in, the slider or the number, then the green button | R, then type, then Enter |
| Next hand | Next hand | Enter |

The green button always says what it will do: "Raise to 850". While checking is free, Fold is grey.

**Against whom** (top left):

| Choice | Who sits there | Needs a file |
| --- | --- | --- |
| Our best bot | Five of them. Each watches how you play for the whole session and uses it, and from the flop on it thinks the hand through | yes, one of ours |
| Our bot without thinking | The same five without the thinking | yes |
| Our bot alone | Five of our bots that play the same against everybody | yes |
| Weak players, simple | Five made-up players with fixed habits | no |
| Weak players, amateurs | Five typical beginners | no |
| Weak players, like real people | Five players who learned from recorded hands | no |
| A mix | Two of our best bots, and one weak player of each kind | yes |

A new choice starts a new session: new players, a new score, and our bots have forgotten everything. The weak players are new
every time.

**What would our bot do here?** Shows how often our bot would make each move with your cards in your seat. The hand is then marked
as one where you asked, and the score says in how many hands you did.

**The score** counts big blinds won, and per 100 hands with one standard error after the ±. A few hundred hands still say little.
"Without all-in luck" counts what you would win on average when everything was in before the last card.

**Show all cards afterwards** turns up everybody's cards once a hand is over. Without it you see what you would see at a real table.

**Your hands** are kept on your computer only, in `Documents/PokerScribe hands`, one file a session. There is no name in them: you
are "You". It is the PHH format, which `tools/phh` reads.

![The hand is over, with all cards shown, light](play_table_light.png)

## How strong is the small bot?

Weak players lose to it almost as they do to our big file. Measured at the exam's three weak tables, in big blinds won per 100
hands, one standard error after the ±:

| At the table of | The small bot | R4, our full-size file | The small bot with the council |
| --- | --- | --- | --- |
| Weak players, simple | +24.3 ± 1.2 | +24.2 ± 1.0 | 14.6 ± 2.4 more than without |
| Weak players, amateurs | +6.8 ± 1.5 | +12.8 ± 1.3 | 14.0 ± 2.7 more |
| Weak players, like real people | +28.1 ± 1.4 | +34.1 ± 1.3 | 10.1 ± 2.2 more |

So it is level with R4 at one table and about 6 behind at the other two. R4's figures come from the first exam, on other cards.
**Against strong players it is surely weaker than that**: it sorts hands into 10 groups a street where R4 has 200, and R4 was
trained for much longer. Among five of B0, our old rule engine, it lost
5.1 ± 6.0, where a file of the big size once won 2.5 ± 3.2 and 8.4 ± 3.2. That is a rough sign and no more.
Among five of the strong outside bot it loses 7.3 ± 0.3 (`docs/research/runs/watch_bot/README.md`).

Longer training would help a little against the amateurs (2.5 million rounds: +2.4, 6 million: +6.8) and nothing that could
be seen at the other two tables. That is why the script stops at six million.

## Another file

### Where a big file goes

Anywhere you like, on any disk of the computer. **One rule: the folder `tables` with its card groups lies beside the file.** Then the table finds it by itself:

```
bots
  big-tree
    strategy.bps
    tables
      flop.abs
      turn.abs
      river.abs
```

**One file more for our best bot, `big-raises.patch`, 15 MB, beside `strategy.bps`:** the mend for very big raises before the flop (`docs/research/runs/council/FROZEN_BIG_RAISES.md`).
If it lies there, our bot plays with it, and the window says "Its mend for very big raises is in." Without it our bot plays all the same. Each of our files has its own (`docs/research/runs/exam/thinker/FROZEN_FIVE.md`): never put one file's mend beside another file.

In the table's window: **Settings, Choose,** and pick `strategy.bps`. The table remembers it. A good place is a folder `bots` in your user folder. On the inside disk
it opens and plays faster than from a USB stick.

### By name

On the command line, with the same names as everywhere in the engine:

```
./run_mac.sh --play --against both --bot "FILE.bps?tables=FOLDER"
```

`FILE.bps?tables=FOLDER` is one of our files with its card groups, `plcp:FILE?tables=FOLDER` the outside bot's, and a whole `council:...` name
is taken as it is, and so is a whole `both:COUNCIL|SEARCHER` name with `--against both`. `both` is our best bot for any table, as frozen in `docs/research/runs/exam/braver/FROZEN_BRAVER.md` (with the file `five`; at a table of weak players, where it is the only one of ours, the advice comes from our best bot since 31 December 2026, which is told so: `docs/research/runs/exam/told/FROZEN_NEXT.md`; with `big-tree` it is the one before it, `FROZEN_EVERY_STREET.md` there); `council` is the same without the thinking (`docs/research/runs/council/FROZEN_TINY_FIRST.md`). With `big-raises.patch` beside the file both play with it (`FROZEN_BIG_RAISES.md` there). A file is read from the
disk piece by piece, never loaded whole, so its size matters for the disk and not for the memory.

### Our full-size bot, in the small form

The file `big-tree` has 16.5 GB. **In the small form it has 0.99 GB, and not one answer changed** (`docs/research/runs/exam/after2/RESULTS.md`). It was made on 25 December 2026 and lies in
the project's storage. The newer `five`, our best bot's file since 27 December, has 11 GB, and 0.75 GB in the small form. The table plays either form.

**How to get it and play, step by step, on a Mac and on a PC: [PLAY_OUR_BEST_BOT.md](PLAY_OUR_BEST_BOT.md).**

- **The engine part must be from 26 December 2026 or later:** an older one doesn't know how our bot reads tiny bets and very big raises, and the window says so. Again: `./tools/play/setup_engine.sh --again`, on Windows `.\play_windows.cmd -Again`.
- **Without the Mac:** Google's own program gets the file too (on Windows `winget install -e --id Google.CloudSDK`, then `gcloud.cmd auth login` with the project's account). But then you need the name of the storage,
  which isn't in this repository, and the three card files, which don't lie beside the bot's file there. So the copy from the Mac is simpler.
- **Back to the small bot:** Settings, and empty the field with the file.

**What to expect,** measured on Linux with 4 cores and a lab file of the same tree, with fewer card groups. On a Mac only the engine's part has been timed (the line that says so), on a real PC nothing yet:

| | |
| --- | --- |
| The window opens with it in | about 10 seconds. The small bot needs about 3 |
| Memory | about 1.1 GB. More is used only while it is free |
| A bot without thinking takes | mostly a few thousandths of a second, half a second at the longest |
| Our best bot takes | before the flop nothing you notice. On the flop mostly half a second, on the turn 0.7, on the river 0.1. One turn in 20 takes more than 2.6 seconds, and the longest of 948 moves after the flop took 4.4 (the real file, 400 hands with `tools/play/seconds_a_move.py`, 26 December 2026) |
| The same at a table of weak players, where it plans its later moves too | on a Mac with 8 cores half of its moves took under a third of a second, 19 of 20 under 2 seconds, and the longest of 167 took 3.4. The table opened in about 20 seconds (the real file, 94 hands with `tools/play/seconds_a_move.py --against amateur`, 31 December 2026) |
| Disk | 1.13 GB for the folder: the file and its card groups |

## What it can't do yet

- **Nobody has sat at the table with our full-size bot yet.** Its file was made and checked, and lab files of the same tree were played here. Until you have it the small bot stands in.
- Nobody has tried it on a Mac or on a PC at home yet. It was built and tested on Linux, and a robot plays it on a Windows machine at GitHub.
- B0, the old rule engine, can't sit at the table. It is a Python program and the table's players live in the engine.
- Only this one game: six players, 100 big blinds, no ante, no rake. No tournaments, no smaller tables.
- With equal chips for everybody there are no side pots. The engine would split them right.
- The council's memory ends with the session. It doesn't know you from yesterday.
- No review of old hands in the window. The files are there for it.

## What it never does

It has no contact with a poker site, reads no screen and clicks nowhere (rule 4). Its bots remember a player and use it, so it runs as a
program of its own: the engine refuses to open the table in a program that has the screen reader loaded.

## For whoever works on it

The window is `app/play`, the engine part `engine/crates/play`. Tests: `app/tests/test_play_table.py` (a robot plays 300 hands with the
window's own buttons) and `cargo test --release -p play` (the council plays here move for move as in the exam). Seeds: 1,317,701 to
1,317,720 (`docs/research/seeds.json`, "play-table"): 1,317,701 the small bot's card groups, 1,317,702 its training, 1,317,703 and 1,317,704 its match against B0.

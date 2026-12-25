# The play table on a Windows PC ($0)

**It works on Windows,** as far as a rented machine at GitHub can show it. The results are at the end. The guide for the owner: `docs/PLAY_TABLE.md`, "On a Windows PC".

**READY FOR THE PR, the owner's page,** 25 December 2026, 16:48 UTC. Commit: `6d0bceb7`, with main as of `839e92be`. After it only this line changed. Title: "Play against our best bot: a page for the owner, on the Mac and on a PC".
The Windows trial of the page is green (below). The first pull request of this page, the table on Windows, is merged (#400).

## The plan

**Written on 25 December 2026, before the first run on Windows.** The second part of the job in `README.md`. The owner wants to play against the big bot on a
PC. We don't know which system it has, so the table has to work on Windows as well as on Linux and macOS. It has never run on Windows.

## What the owner gets

**One script, `play_windows.cmd`,** in PokerScribe's folder. Typed or double-clicked, it does everything that is still missing and then opens the table: a Python
environment with the one package the table needs, the engine part, a small bot of the PC's own, the window. The second time only the window is left to do. It calls
`tools/play/windows.ps1`, because Windows doesn't start a PowerShell script by itself.

Two programs have to be there first: Python and Rust. If one is missing, the script says so and prints the line that installs it. So it is three lines at most.

**No Visual Studio.** Rust on Windows usually needs Microsoft's build tools, several GB. Rust has a second kind for Windows (`x86_64-pc-windows-gnu`) that brings all it
needs. The script always uses that one.

## What changes in the code

- Our crates: only what doesn't build on Windows, with `cfg`. Nothing changes on Linux or macOS. The check: the program `exam` is the same before and after, byte for
  byte, or `same_council.py` runs again. The code mark changes either way and is written down again.
- The app: the window names the Windows script on Windows, and the old ones elsewhere.
- Tests: where one says `/x/file`, it accepts the way Windows writes paths. None gets weaker on Linux or macOS.

## The check

A new workflow, `.github/workflows/windows-play.yml`, by hand and on pull requests that touch the table or the engine under it. The checks we have don't change. Two jobs:

1. **As the owner does it.** The script runs on a fresh Windows machine, with a tiny bot. Then `app/tests/test_play_table.py` against what the script built, with no test
   skipped, and hands against the tiny bot itself, in the old form and in the small one.
2. **`cargo test --release -p play`,** and the small form's tests, with Microsoft's tools, which that machine has.

While it is being made it also tries the lines that install Python and Rust. They are left out at the end: they test other people's servers.

## What it can't show

A real PC with a screen and a person in front of it, Windows 10 and 11 as people have them at home (the machine runs Windows Server), and the big file itself.

## Results, 25 December 2026

**From a bare PC to an open table: 2 lines that install Python and Rust, and 1 that does the rest.** Tried on a machine from which both had been taken off before.

| Step | One machine | Another | On the disk |
| --- | --- | --- | --- |
| Python and Rust, with `winget` | 72 s | 89 s | 0.91 GB for Rust. Python's part wasn't measured |
| The Python environment | 6 s | 9 s | 0.26 GB |
| The engine part | 84 s | 125 s | 0.33 GB at the most while it builds, nothing afterwards |
| The program that makes the bot | 65 s | 92 s | the same 0.33 GB |
| The small bot, 6 million rounds on 4 threads | 10.1 min | 14.4 min | 0.46 GB |
| **The third line, all of it** | **12 min 46 s** | **18 min 10 s** | **0.72 GB stay** |

Both machines have 4 processor threads and a very fast connection. A PC at home will take longer for what it downloads. PokerScribe's own folder has 0.4 GB.

- **The same bot as on Linux.** Made with 1 thread and 20,000 rounds on both: the card groups are the same files, and every number of the strategy is the same. The robot's 40 hands against it are the same too, card for card.
- **The small form works there, and changes nothing:** 160,397,865 numbers asked, 0 different, and the same 40 hands from both forms.
- **The table's tests:** all 34 passed, none skipped. A robot plays 300 hands with the window's own buttons.
- **The owner's own line** opens the table, it stays open, and it closes without an error. A second start has nothing left to do.
- **Building again while a table is open:** the script asks to close it, waits, and goes on by itself. Windows deletes no file that is in use.

## The owner's page, step by step

**`docs/PLAY_OUR_BEST_BOT.md` was tried as it stands,** twice, on fresh machines without Python and Rust. The trial read the line to type from the page itself. A small bot stood in for the big one.

| Step | First time | Second time |
| --- | --- | --- |
| Unpack the ZIP file, 0.21 GB and 14,878 files, with Windows' own program | 66 s | 57 s |
| Python and Rust, by the two lines the script shows | 98 s | 69 s |
| The page's line, until the table is open | 141 s | 108 s |
| The next start, as with a double-click | 3 s | 3 s |

On the disk afterwards: Rust 0.91 GB, Python 0.16, PokerScribe with its packages 0.68, the ZIP file 0.21. With the folder of the big bot, 1.13, that makes 3.1 GB.

The trial isn't kept in the workflow. It is in the pull request's history, commit `3b2c3ef4`, the job `guide`.

## What had to change

- **Our crates:** Windows takes no hints on how a file will be read, and has no Unix count of the time and memory a program used. Both are left out there, with `cfg`.
- **Linux is untouched.** The programs are the same before and after, byte for byte (below).
- **The window:**
  - It names the Windows script when something is missing.
  - On a small or enlarged screen everything is drawn a little smaller. Else the buttons would lie below the edge of the screen.
  - The gaps in the column on the right are 2 to 4 points smaller, on every system. Windows' letters are taller, and one line lay on the advice.
- **The hand files** end their lines the same way on every system.
- **The table remembers the file named on the start line at once,** on every system. Before, it did so only if its window was closed properly. On Windows the script would then have made a small bot that nobody asked for.
- **The script waits for a key only where it must.** After an error a double-clicked window would close unread. A line typed with options needs no wait: there the wait would swallow the first letter of the next line
  that somebody pastes. Typed without options it still waits, and the guide says so.
- **No new package,** and nothing from Microsoft to install.

## The council's hands and the code's mark

**Main's code and this one give the same programs.** `exam`, `lbr6`, `blueprint` and `search` were built from main (`bdf1ffb0`) and from this branch, at the same place and without the line numbers in their error messages. All four are the
same, byte for byte. So on Linux every bot and every council plays the same hands with either, the fourth exam's new council too. Today's council also played its 14 tables again, 528 sessions: the same to the last digit.

**The mark is another one all the same,** because it is taken from the text of the code. Here it is `7794dcccda40b7aa`, on main `6fb7f69f4c616221`.

**So the fourth exam needs a new mark before it starts.** Its `settings.json` holds `6fb7f69f4c616221`, and step 2 of its launch refuses any other code. Whoever changes the council's code next, or launches with this code, writes the mark of that day there. `prepare.py code` says it.

## What isn't shown

- **A real PC at home,** with a person in front of it. The machine runs Windows Server. Windows 10 and 11 weren't tried.
- **Windows' warnings,** as a person sees them after a download with the browser. In the lasting check the machine gets PokerScribe with `git`. In the trial above it got the real ZIP file, with Windows' mark
  "from the internet", but a program did the clicking.
- **The big file.** This session has no access to the project's storage, so only the small bot's file was tried on Windows.
- **The way of the big file to a PC.** The guide's lines were tried on Linux, in a made-up home folder, with a lab file of the same tree and a stand-in for the storage: the download, the start, the second start without the file's name, and the folder copied to a path with a space and a foreign letter. The robot's 40 hands were the same from both folders. With the real file nobody has done it.
- **A Mac.** Nothing here ran on one.

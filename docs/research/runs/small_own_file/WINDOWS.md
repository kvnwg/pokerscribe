# The play table on a Windows PC ($0)

**The plan, written on 25 December 2026, before the first run on Windows.** The second part of the job in `README.md`. The owner wants to play against the big bot on a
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

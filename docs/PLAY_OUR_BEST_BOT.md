# Play against our best bot

Play chips only, on your own computer, without the internet. You sit among five of our best bot. Each of them watches how you play and uses it, and from the flop on it thinks the hand through.

**Start with the Mac,** also if you want to play on the PC: the bot's file comes to the Mac first.

| | On the Mac | On a PC |
| --- | --- | --- |
| Free disk you need | about 2 GB | about 4 GB |
| Of it stays in use | 1.1 GB | about 3 GB |
| The first time takes | about 10 minutes, most of it waiting | 10 to 20 minutes, most of it waiting, and the copying |
| Every time after that | 10 seconds | 10 seconds |

The times are estimates for home. On a rented Windows machine with a very fast connection the PC's steps took 5 minutes.

## On your Mac

Press Cmd and the space bar, type `Terminal`, press Enter. A window opens. Copy each grey box below into it, one after the other, and press Enter. Wait until it is through: then the line with the blinking cursor is back.

**Enough room?** The apple at the top left, **System Settings**, **General**, **Storage** shows how much is free. With 2 GB you can start. If you have less: empty the Trash, and delete big files you no longer need from Downloads. Leave the folders `pokerscribe`, `abstraction` and `bots` alone.

**1. Get the newest PokerScribe.**

```
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only
```

**2. Build the engine part.** It takes a few minutes and ends with "Done". If something is missing, it says so and shows the line that installs it.

```
cd ~/pokerscribe && ./tools/play/setup_engine.sh --again
```

**3. Get the bot,** 1.1 GB. The last line must be "The bot is there."

```
cd ~/pokerscribe && mkdir -p ~/bots/big-tree/tables && cp -f ~/abstraction/k200/{flop,turn,river}.abs ~/bots/big-tree/tables/ && { [ -s ~/bots/big-tree/strategy.bps ] || { python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-after-2.env artifacts --download ~/bots/big-tree --only 'after-big-tree-small.bps' && mv -f ~/bots/big-tree/after-big-tree-small.bps ~/bots/big-tree/strategy.bps; }; } && echo "The bot is there."
```

If the last line is another one, do this step again, as often as you like. If the connection broke off, it starts the download from the beginning. If the bot is there already, it is through at once. If it says that you have to log in, do this first. It opens the browser:

```
cd ~/pokerscribe && gcloud auth login
```

**4. Play.** The table opens after about 10 seconds. Press the green button.

```
cd ~/pokerscribe && ./run_mac.sh --play --against both --bot ~/bots/big-tree/strategy.bps
```

**From the next time on** this is enough. The table remembers the bot:

```
cd ~/pokerscribe && ./run_mac.sh --play
```

**You set it up before 27 December 2026?** Since then our best bot thinks before it moves and no longer folds good hands to tiny bets. Do steps 1, 2 and 4 again, that's all: the bot's file stays the same. On a PC: steps 2 to 4 of the next part.

**The mend for very big raises (new, 26 December 2026).** Our bot used to answer a raise to 6 blinds as if it were one to 2 and a half. Now it has learned answers for that, in one small file more: `big-raises.patch`, 15 MB. It has to lie in `bots`, `big-tree`, beside `strategy.bps`. It is a piece of our bot, so it isn't in this public repository: **ask Claude in the chat, and it puts the file there.** Do steps 1 and 2 again first. When it is in, the table says so at the top: "Its mend for very big raises is in." Without it our bot plays as before. For a PC: copy the folder `big-tree` once more, or only this one file.

**A stronger file (new, 27 December 2026).** Our best bot stands on a new strategy file now, `five`, 0.75 GB. The steps above still bring the one before it, `big-tree`. The new file isn't in this public repository: **ask Claude in the chat, and it puts the file and its own `big-raises.patch` into `bots`, `five`.** Then do steps 1 and 2 again and start once with this line:

```
cd ~/pokerscribe && ./run_mac.sh --play --against both --bot ~/bots/five/strategy.bps
```

Each file has its own mend: never copy `big-raises.patch` from one of the two folders into the other.

## On a PC with Windows

First do step 3 on the Mac. Steps 1, 2 and 4 there aren't needed for the PC.

**1. Take the bot to the PC.** On the Mac: in the Finder press Shift, Cmd and H, open the folder `bots`, and copy the whole folder `big-tree` to a USB stick or into your cloud drive. On the PC: open the Explorer, click into the address bar at the top, type
`%USERPROFILE%`, press Enter. Make a new folder there, call it `bots`, and put `big-tree` into it. Wait until everything is copied before you take the stick out. If the Mac is short of room and you only want to play on the PC, you can now delete the folder `bots` on the Mac.

**2. Get PokerScribe.** Open its page on GitHub in the browser. Click the green button **Code**, then **Download ZIP**. Right-click the file you got, then **Extract All**.

**3. Open PowerShell.** Open the new folder until you see `play_windows.cmd` in it. Click into the address bar at the top, type `powershell`, press Enter. A new window opens.

**4. Play.** Copy this line into the new window and press Enter:

```
.\play_windows.cmd -Against both -Bot "$HOME\bots\big-tree\strategy.bps"
```

The first time it probably says that Python and Rust are missing, and shows a line for each that installs it. Copy the line, press Enter, wait until it is through. If it asks whether you agree, type `Y` and press Enter; if Windows asks for permission, click Yes.
Then copy the line from step 4 again and press Enter. It works for some minutes by itself, then the table opens.

**From the next time on** double-click `play_windows.cmd`. The table remembers the bot.

## At the table

| Do | Key |
| --- | --- |
| Fold | F |
| Check or call | C |
| Bet or raise | R, then the number, then Enter |
| Next hand | Enter |

Everything has a button too. **What would our bot do here?** shows how our bot would play your cards. All the rest is in [PLAY_TABLE.md](PLAY_TABLE.md).

## How it thinks

| | |
| --- | --- |
| Before the flop | It plays from its file and from what it has seen of you, at once |
| On the flop, the turn and the river | It works the rest of the hand out before it moves: mostly half a second to a second, 5 seconds at the longest in 700 hands (measured on Linux with 4 cores) |
| Memory it uses | About 2 GB, and it stops growing there (the same measurement) |

To play against it without the thinking, choose **Our bot without thinking** at the table, in the list of who sits there. **What would our bot do here?** asks the bot that sits at the table.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| "The strategy file isn't there" | The folder is in the wrong place. In `bots` there must be `big-tree`, and in that `strategy.bps` and the folder `tables` |
| The table doesn't say "Its mend for very big raises is in" | The file `big-raises.patch` isn't in `big-tree` yet. The bot plays without it, only it answers very big raises before the flop badly |
| "No space left on device", or the Mac says that its disk is full | Nothing is broken. Make room ("Enough room?", above), then do the step that stopped again |
| Windows warns about a file from the internet | "More info", then "Run anyway" |
| "There is no strategy file on this computer yet" | Start once with the long line from step 4 |
| Anything else | Copy what the window says and give it to Claude |

## What was tried, and what not

- **The PC's steps:** all of them, one after the other, on a rented Windows machine that had neither Python nor Rust, on 25 December 2026. A program did them, nobody clicked. A small bot stood in for the big one, and lay on that machine's own disk instead of a stick.
- **The Mac's steps 3 and 4:** on Linux, with a stand-in for the storage and for the bot. Step 3 also a second time, after a broken connection, with the Terminal closed in the middle, and with a full disk.
- **Not yet:** a real Mac, a real PC, and the real file of our best bot.
- **The PC's 3 GB:** the bot 1.1, Python and Rust 1.1, PokerScribe 0.9 with its ZIP file.

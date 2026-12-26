# The week bot

A six-max no-limit hold'em bot for 100 big blinds, blinds 50 and 100, written in one go by an AI assistant
without looking at the project's own strategy code. What it is for and how it did: `../README.md`.

**How it plays**
- **Self-play.** Monte Carlo CFR with sampled opponents on four threads (`src/train.rs`), about an hour and a half.
  It doesn't remember the whole hand. It looks at a short description of the situation (`Hand::situation`: places,
  who raised, stack against pot, size of the last bet, who bet last on earlier streets) and at a card group.
- **Card groups** (`src/groups.rs`). 200 a street, k-means on a hand's chance against eight kinds of starting hands
  and on how that chance is spread over the cards to come.
- **Odd bets and odd players are part of training.** Every bet size is stretched at random, and now and then a seat
  plays loosely, so limps, tiny bets and huge bets are nothing new.
- **The river between two players is solved on the spot** (`src/river.rs`), every hand by itself, about 25 ms. What the
  two may hold follows from the trained play at every move before.
- Never met in training: the most similar situation; if there is none, pot odds.

It sees one question at a time and keeps nothing: the door doesn't say who is who or what was shown down, so it keeps
no notes on its opponents.

**Files**: `weekbot.bin.xz` (the trained play). `groups.bin` (the card groups, 202 MB) is not here: `weekbot groups
groups.bin` makes it in a minute and a half, always the same.

```bash
cargo build --release
xz -dk weekbot.bin.xz && ./target/release/weekbot groups groups.bin
./target/release/weekbot serve groups.bin weekbot.bin 8391      # POST /v1/act on 127.0.0.1
./target/release/weekbot match groups.bin weekbot.bin bot calls,folds,wild,random,tight 2000 1 0
```

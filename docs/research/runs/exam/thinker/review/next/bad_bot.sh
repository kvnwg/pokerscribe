#!/bin/bash
# One bad bot at a weak table, counted in the next exam's new way or in the two old ones (../../REVIEW.md, "The next exam's program").
#   ENGINE=path/to/forks bash bad_bot.sh more|alone formula|amateur|learned SEED FIRST COUNT
# It is the file, but on the last card it searches one single round, so it plays there almost at random. The council over it never opens (pays=99), and against it stands the file itself.
# more: whole rivers, both in one chair, by the exam's own words. alone: by itself, its plain chips and its forks one by one.
F="blueprint:$HOME/bots/big-tree/strategy.bps?tables=$HOME/bots/k200&read=never-all-in+near-all-in+tiny-first&map=1"
C="council:${F#blueprint:}&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=99&credit=7.5"
A="both:$C|over:streets=river&iters=1/1@$F"
[ "$1" = more ] && arms="more:$A than $C,$A" && how="--rivers whole --pairs 1" || { arms=$A; how="--pairs 4"; }
"${ENGINE:-engine/target/release/examples/forks}" --plain "$F" --arms "$arms" --table "$2" --players 1316601 --seed "$3" --first "$4" --count "$5" --hands 300 $how --ways own --whole-from 20 --threads 4 --each no

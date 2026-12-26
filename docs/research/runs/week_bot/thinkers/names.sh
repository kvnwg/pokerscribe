S=${S:?a folder outside the repo with k200, groups.bin, weekbot.bin and the build}
F="blueprint:$HOME/bots/big-tree/strategy.bps?tables=$S/k200&read=never-all-in+near-all-in+tiny-first&map=1"
OLD="blueprint:$HOME/bots/big-tree/strategy.bps?tables=$S/k200&read=never-all-in+near-all-in&map=1"
C="over:streets=river&blind=0.2&known=0.01@$F"
D="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$F"
WK="week:$S/groups.bin@$S/weekbot.bin"
X=$S/engine-think/release/examples/forks

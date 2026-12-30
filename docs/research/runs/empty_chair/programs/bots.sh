# The names of our bots, to be read with `. bots.sh` once FILE, CARDS and MEND are set (`five`, its 200 card groups and its mend; ../../exam/thinker/FROZEN_FIVE.md).
W="tables=$CARDS&read=never-all-in+near-all-in+tiny-first&map=1"
file="blueprint:$FILE?$W"
mended="patched:$file|$MEND?from=1.6"
THINK="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
thinking="over:$THINK@$mended"
council="council:$FILE?$W&patch=$MEND?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
best="both:$council|$thinking"

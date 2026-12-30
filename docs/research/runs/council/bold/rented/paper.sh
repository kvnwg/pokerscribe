#!/bin/bash
# The sums on paper of RESULTS.md, from the repo's top folder: ROWS=folder (rows.tar.xz unpacked) bash docs/research/runs/council/bold/rented/paper.sh > reading-paper.txt
# The strikes and what they are booked: reading-strikes.txt, the worst one of each way (trap-all after gives:6; average: after small:1), and reading-lone.txt for one of ours alone. No booking was measured there: that of the five is lent, and once more without.
P="python3 docs/research/runs/council/bold/safety/paper.py"; A=${ROWS:?}/safety/pay; B=$A/formula,$A/amateur,$A/learned
U=strike=0.364/0.085,books=0.092/0.013; D=1.031/0.120
echo "# five of ours, at the prices of the plan and at the ones that hold"
$P plan $A/five today-0.06,pays=0.06,$U today-0.11,pays=0.11,$U agreed-0.19,pays=0.06,$U,bold=0.19:1,strike2=$D,books2=0.120/0.020 agreed-0.26,pays=0.06,$U,bold=0.26:1,strike2=$D,books2=0.120/0.020 agreed-0.26-usual-0.11,pays=0.11,$U,bold=0.26:1,strike2=$D,books2=0.120/0.020 V2-0.19,pays=0.19,strike=$D,books=0.120/0.020,credit=5 V2-0.26,pays=0.26,strike=$D,books=0.120/0.020,credit=5
echo "# one of ours alone among weak players"
U1=strike=0.096/0.038,books=0.092/0.013; D1=0.227/0.059
$P plan $B today-0.06,many=1,pays=0.06,$U1 agreed-0.19,many=1,pays=0.06,$U1,bold=0.19:1,strike2=$D1,books2=0.120/0.020 agreed-0.26,many=1,pays=0.06,$U1,bold=0.26:1,strike2=$D1,books2=0.120/0.020 V2-0.19,many=1,pays=0.19,strike=$D1,books=0.120/0.020,credit=5 V2-0.26,many=1,pays=0.26,strike=$D1,books=0.120/0.020,credit=5
echo "# the credits, five of ours"
$P credit $A/five today-0.06,pays=0.06,$U agreed-0.19,pays=0.06,$U,bold=0.19:1,strike2=$D,books2=0.120/0.020 --credits 7.5,15,30,60
$P credit $A/five V2-0.19,pays=0.19,strike=$D,books=0.120/0.020 --credits 5,7.5,15,30,60
echo "# the credits, one of ours alone"
$P credit $B agreed-0.19,many=1,pays=0.06,$U1,bold=0.19:1,strike2=$D1,books2=0.120/0.020 --credits 7.5,15,30,60
$P credit $B V2-0.19,many=1,pays=0.19,strike=$D1,books=0.120/0.020 --credits 5,15,30,60
echo "# from which price on V2 is as safe as today's, and the candidate"
$P plan $A/five $(for f in 0.15 0.16 0.17; do echo V2-$f,pays=$f,strike=$D,books=0.120/0.020,credit=5; done) $(for f in 0.20 0.21; do echo agreed-$f,pays=0.06,$U,bold=$f:1,strike2=$D,books2=0.120/0.020; done) | tail -n +2
echo "# the same for one of ours alone"
$P plan $B $(for f in 0.35 0.5 0.7 1.0; do echo V2-$f,many=1,pays=$f,strike=$D1,books=0.120/0.020,credit=5 agreed-$f,many=1,pays=0.06,$U1,bold=$f:1,strike2=$D1,books2=0.120/0.020; done) | tail -n +2
echo "# one of ours alone, the strikes booked like anything else"
$P plan $B today-0.06,many=1,pays=0.06,strike=0.096/0.038 agreed-0.19,many=1,pays=0.06,strike=0.096/0.038,bold=0.19:1,strike2=$D1 V2-0.19,many=1,pays=0.19,strike=$D1,credit=5 | tail -n +2
python3 "$(dirname "$0")/more.py"

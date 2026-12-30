#!/bin/bash
# README.md, section 9: how long the book, the book with the river thinking, and the whole bot on its shelf think about a move at a table of two. Practice cards, a quiet machine, $0.
#   CLOCK=.../release/examples/two_clock BOOK=this book SMALL=the small book CARDS=k200 OUT=folder bash clock.sh
# CLOCK is engine/crates/search/examples/two_clock.rs built with main's commit e5cc58666 (the whole bot's name needs the shelf). It only reports; speed is never a gate.
set -uo pipefail
W="tables=${CARDS:?}&read=never-all-in+near-all-in+tiny-first&map=1"; mkdir -p "${OUT:?}"; echo "blueprint:${BOOK:?}?$W" > "$OUT/two.shelf"
book="blueprint:$BOOK?$W" small="blueprint:${SMALL:?}?$W" T="streets=river&blind=0.2&known=0.01&menu=six-lean"
C="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
echo "load before: $(cut -d' ' -f1-3 /proc/loadavg)"
time_it() { echo "== $1, $2 threads"; RAYON_NUM_THREADS=$2 "${CLOCK:?}" "$3" "$small" "$4" 1321060 | sed "s#$BOOK#BOOK#g; s#$CARDS#CARDS#g; s#$OUT#OUT#g" || echo "FAILED"; }
time_it "the book alone" 1 "$book" "${FEW:-100000}"
time_it "the book with the river thinking" 1 "over:$T@$book" "${SOME:-5000}"
time_it "the book with the river thinking" 4 "over:$T@$book" "${SOME:-5000}"
time_it "the whole bot (council, one book on its shelf, river thinking)" 4 "both:council:shelf:$OUT/two.shelf?$C|over:$T@shelf:$OUT/two.shelf" "${SOME:-5000}"

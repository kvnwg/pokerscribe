#!/bin/bash
# README.md, section 8: the whole bot on a shelf, with and without the two-player book, every move, chance and note compared. Practice cards, $0.
#   OUT=folder LOOK=.../release/examples/shelf_look FIVE=five's file MEND=its patch BOOK=this book CARDS=k200 bash shelf.sh PLAYERS FIRST SECOND SESSIONS HANDS SEED
# FIRST and SECOND: two (this book alone), five (the six-player file with its mend) or both. LOOK is main's engine/crates/search/examples/shelf_look.rs with
# shelf_look_players.diff on it, built from main's commit e5cc58666.
set -uo pipefail
S=${OUT:?}; W="tables=${CARDS:?}&read=never-all-in+near-all-in+tiny-first&map=1"; mkdir -p "$S"
echo "blueprint:${BOOK:?}?$W" > "$S/two.shelf"; echo "patched:blueprint:${FIVE:?}?$W|${MEND:?}?from=1.6" > "$S/five.shelf"; cat "$S/five.shelf" "$S/two.shelf" > "$S/both.shelf"
C="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
T="streets=river&blind=0.2&known=0.01&menu=six-lean"
n() { echo "both:council:shelf:$S/$1.shelf?$C|over:$T@shelf:$S/$1.shelf"; }
PLAYERS=$1 "${LOOK:?}" 100 "$4" "$5" "$6" 1 "$(n "$2")" "$(n "$3")"

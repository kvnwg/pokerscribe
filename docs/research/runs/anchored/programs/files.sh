# The players by their full names, for rivers.sh and forks.sh: source this from the repository's root.
# BIG: our best file in its small form (it never goes into the repository). B: the outside bot's small file (../../outside_bot/small/get.sh), in the folder OUTSIDE. O: our own stranger (../../search_road/programs/files.sh other).
export L=${L:-$HOME/search-road} BIN=$PWD/engine/target/release
READ="read=never-all-in+near-all-in&map=1"
export BIG="blueprint:${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}?tables=$L/k200&$READ" O="blueprint:$L/other.bps?tables=$L/other&$READ"
export OUTSIDE=${OUTSIDE:-$L/B}; export B="plcp:$OUTSIDE/B-small.plcp?tables=$OUTSIDE/buckets-200"
export TRUTH=$BIN/examples/truth FORKS=$BIN/examples/forks

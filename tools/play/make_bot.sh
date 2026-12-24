#!/usr/bin/env bash
# Makes a small bot to play against, on this computer: it sorts the poker hands into groups and then plays some million
# rounds against itself. The bot is a file in the app's own folder; docs/PLAY_TABLE.md has its size and its strength.
set -euo pipefail
cd "$(dirname "$0")/../.."
. tools/play/common.sh

[ -x .venv/bin/python ] || ./setup_mac.sh
home=$(.venv/bin/python -c 'from app.play.bots import home_made; print(home_made().parent)')
if [ -f "$home/strategy.bps" ] && [ "${1:-}" != "--again" ]; then
  echo "There is a bot already: $home"
  echo "To make it anew:  ./tools/play/make_bot.sh --again"
  exit 0
fi
[ "${1:-}" = "--again" ] && shift
need_rust
mkdir -p "$home"
need_disk 2 "$home"
building_folder

echo "Building the program that makes the bot (a few minutes)."
cargo build --release --locked --quiet --manifest-path engine/Cargo.toml -p play --bin small-bot
# Made beside the old one, which stays until the new one is whole.
new="$home/new"
rm -rf "$new"
mkdir "$new"
awake=()
command -v caffeinate >/dev/null 2>&1 && awake=(caffeinate -i) # a Mac that falls asleep would stop the work
${awake[@]+"${awake[@]}"} "$CARGO_TARGET_DIR/release/small-bot" "$new" "$@"
rm -rf "$home/tables" "$home/strategy.bps"
mv "$new/tables" "$home/tables"
mv "$new/strategy.bps" "$home/strategy.bps"
rm -rf "$new"
echo
echo "Your bot is ready: $home ($(du -sh "$home" | cut -f1))"
echo "Start the table with:  ./run_mac.sh --play"

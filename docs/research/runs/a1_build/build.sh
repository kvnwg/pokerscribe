#!/bin/bash
# build.sh: the three builds compared, from the same commit, into $TGT.
#   base    the default release profile (this PR's profile switched off)
#   lto     the profile in engine/Cargo.toml (lto = "fat", codegen-units = 1)
#   ltonat  the same, and RUSTFLAGS="-C target-cpu=native"
set -euo pipefail
. "$(dirname "$0")/common.sh"
cd "$REPO/engine"
build() {
  local v=$1; shift
  /usr/bin/time -f "$v: %e s wall, %U s user" env "$@" CARGO_TARGET_DIR="$TGT/$v" \
    cargo build --release --locked --workspace --bins --examples
}
build base CARGO_PROFILE_RELEASE_LTO=false CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16
build lto
build ltonat RUSTFLAGS="-C target-cpu=native"

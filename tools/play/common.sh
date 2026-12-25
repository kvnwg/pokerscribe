# Shared by the two scripts here (sourced, not run). Works with the bash 3.2 that macOS brings.

need_rust() {
  # A fresh install of Rust is found in a new Terminal window only, so look where it goes.
  command -v cargo >/dev/null 2>&1 || PATH="$HOME/.cargo/bin:$PATH"
  if ! command -v cargo >/dev/null 2>&1; then
    echo "This needs Rust, the language the engine is written in (free, about 0.6 GB). Install it with this line,"
    echo "then start this again:"
    echo
    echo "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal"
    exit 1
  fi
  if ! command -v cc >/dev/null 2>&1 || { [ "$(uname)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1; }; then
    echo "This needs Apple's command line tools. Install them with this line, then start this again:"
    echo
    echo "xcode-select --install"
    exit 1
  fi
}

# need_disk GB FOLDER: stops if the disk with FOLDER has less free.
need_disk() {
  local free
  free=$(df -Pk "$2" | awk 'NR == 2 { print int($4 / 1000000) }')
  if [ "$free" -lt "$1" ]; then
    echo "This needs about $1 GB of free disk while it works, and there is less than that ($free GB)."
    exit 1
  fi
}

# Everything that is built goes to a folder that is removed at the end, also after an error or Ctrl+C.
building_folder() {
  CARGO_TARGET_DIR=$(mktemp -d "${TMPDIR:-/tmp}/pokerscribe-build.XXXXXX")
  export CARGO_TARGET_DIR
  trap 'rm -rf "$CARGO_TARGET_DIR"' EXIT
  trap 'exit 130' INT TERM
  # Quicker to build, and the same moves: linking the whole engine as one piece takes minutes and much memory.
  export CARGO_PROFILE_RELEASE_LTO=off CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16
}

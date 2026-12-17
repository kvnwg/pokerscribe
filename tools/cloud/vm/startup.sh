#!/bin/bash
# PokerScribe training machine: setup, run by Google as root at every boot (startup-script).
#
# The first boot downloads the bundle from the bucket (the supervisor, run.json, the trainer's
# config, and the trainer, or the engine's source to build it), installs the systemd service
# pscloud-trainer and starts it. Later boots find the same bundle installed and only make sure
# the service runs (it is enabled, so systemd starts it at boot anyway).
#
# If the setup fails, the log goes to the bucket (logs/startup-*.log), the run is marked failed
# (state.json) and the machine powers off, so a broken machine doesn't sit there billing.
#
# Everything it needs comes from the instance metadata set by `python -m tools.cloud launch`:
# pscloud-store (gs://<bucket>/runs/<run>) and pscloud-bundle-version.
#
# The tests run it in a sandbox: PSCLOUD_ROOT prefixes every path it writes, PSCLOUD_METADATA_URL
# replaces the metadata server (a file:// folder works), PSCLOUD_POWEROFF the power-off command,
# PSCLOUD_RETRY_WAIT the first retry delay, and stub commands come first on PATH.
# It keeps to bash 3.2 so the test also runs on macOS.
#
# -E (errtrace): the ERR trap below also runs for a command that fails inside a function, a
# $(...) or a ( ... ). Without it, a failure in build_trainer (say) ended the script with no
# log in the bucket and no power-off, and the machine sat there billing (Phase 6 calibration,
# 27 Nov 2026).
set -Eeuo pipefail

ROOT="${PSCLOUD_ROOT:-}"
META="${PSCLOUD_METADATA_URL:-http://metadata.google.internal/computeMetadata/v1/instance/attributes/}"
POWEROFF="${PSCLOUD_POWEROFF:-systemctl poweroff}"
OPT=/opt/pscloud
BUNDLE=$OPT/bundle
VAR=/var/lib/pscloud
UNITS=/etc/systemd/system
export CLOUDSDK_CORE_DISABLE_PROMPTS=1

mkdir -p "$ROOT$BUNDLE/config" "$ROOT$VAR/checkpoints" "$ROOT$UNITS"
LOG="$ROOT$VAR/startup.log"
STORE=""

log() {
  printf '%s pscloud startup: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" | tee -a "$LOG" >&2
}

fail() {
  trap - ERR
  if [ "${BASH_SUBSHELL:-0}" -gt 0 ]; then
    exit 1          # in a $(...) or ( ... ): the main script sees it fail and comes here
  fi
  log "FAILED: $1"
  if [ -n "$STORE" ] && command -v gcloud >/dev/null 2>&1; then
    gcloud storage cp "$LOG" \
      "$STORE/logs/startup-$(hostname)-$(date -u +%Y%m%dT%H%M%SZ).log" >/dev/null 2>&1 || true
    python3 -c 'import json, sys, time
print(json.dumps({"state": "failed", "at": time.time(), "session": None,
                  "detail": "machine setup failed: " + sys.argv[1]}))' "$1" \
      | gcloud storage cp - "$STORE/state.json" >/dev/null 2>&1 || true
  fi
  log "powering off"
  $POWEROFF || true
  exit 1
}
trap 'fail "line $LINENO: $BASH_COMMAND"' ERR

attr() {
  curl -sf --max-time 10 -H "Metadata-Flavor: Google" "$META$1" || true
}

retry() {  # retry <attempts> <command...>
  local attempts=$1 i=1 wait="${PSCLOUD_RETRY_WAIT:-5}"
  shift
  until "$@"; do
    if [ "$i" -ge "$attempts" ]; then
      log "gave up after $attempts attempts: $*"
      return 1
    fi
    log "retrying in ${wait} s ($i of $attempts failed): $*"
    sleep "$wait"
    i=$((i + 1))
    wait=$((wait * 2))
    if [ "$wait" -gt 60 ]; then wait=60; fi
  done
}

apt_install() {
  DEBIAN_FRONTEND=noninteractive apt-get update -q
  DEBIAN_FRONTEND=noninteractive apt-get install -y -q "$@"
}

install_gcloud() {
  log "gcloud is missing: installing google-cloud-cli from Google's apt repository"
  apt_install apt-transport-https ca-certificates gnupg curl
  curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg \
    | gpg --dearmor --yes -o /usr/share/keyrings/cloud.google.gpg
  echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" \
    > /etc/apt/sources.list.d/google-cloud-sdk.list
  apt_install google-cloud-cli
}

fetch() {  # fetch <name in bundle/>: download to the same name under $BUNDLE
  local dest="$ROOT$BUNDLE/$1"
  mkdir -p "$(dirname "$dest")"
  retry 6 gcloud storage cp "$STORE/bundle/$1" "$dest.part"
  mv -f "$dest.part" "$dest"
}

mget() {  # mget <key>: a value from the bundle's manifest.json
  python3 -c 'import json, sys
v = json.load(open(sys.argv[1])).get(sys.argv[2], "")
print("true" if v is True else "false" if v is False else v)' "$ROOT$BUNDLE/manifest.json" "$1"
}

# A Python trainer in build mode (TRAINER_PYTHON_MODULE: tools/s1b_bp2/job.py, say) builds more
# from the engine source with cargo (its bindings, lbr6). A machine that downloads the run's
# trainer instead of building it gets the source and the pinned Rust here too, so a preemption
# before the job has kept its own builds doesn't strand the run (Route L's review, M3). Only
# that path calls this; build_trainer does the same steps for its own build.
engine_source_and_rust() {
  local src="$ROOT$OPT/src" tool
  tool="$(mget rust_toolchain)"
  fetch engine-src.tar.gz
  rm -rf "$src"
  mkdir -p "$src"
  tar -xzf "$ROOT$BUNDLE/engine-src.tar.gz" -C "$src"
  if ! command -v cc >/dev/null 2>&1; then
    retry 3 apt_install build-essential
  fi
  export RUSTUP_HOME="$ROOT$OPT/rust/rustup" CARGO_HOME="$ROOT$OPT/rust/cargo"
  export PATH="$PATH:$CARGO_HOME/bin"
  if ! command -v cargo >/dev/null 2>&1; then
    log "installing Rust ($tool) with rustup"
    retry 3 sh -c "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \
      | sh -s -- -y --profile minimal --no-modify-path --default-toolchain $tool"
  fi
  log "the engine source and Rust ($tool) for the Python trainer's own builds"
}

build_trainer() {
  local version=$1 src="$ROOT$OPT/src" bin pkg feat tool
  bin="$(mget cargo_bin)"
  pkg="$(mget cargo_package)"
  feat="$(mget cargo_features)"
  tool="$(mget rust_toolchain)"
  fetch engine-src.tar.gz
  rm -rf "$src"
  mkdir -p "$src"
  tar -xzf "$ROOT$BUNDLE/engine-src.tar.gz" -C "$src"
  if ! command -v cc >/dev/null 2>&1; then
    retry 3 apt_install build-essential
  fi
  export RUSTUP_HOME="$ROOT$OPT/rust/rustup" CARGO_HOME="$ROOT$OPT/rust/cargo"
  export PATH="$PATH:$CARGO_HOME/bin"
  if ! command -v cargo >/dev/null 2>&1; then
    log "installing Rust ($tool) with rustup"
    retry 3 sh -c "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \
      | sh -s -- -y --profile minimal --no-modify-path --default-toolchain $tool"
  fi
  local args
  args=(build --release --bin "$bin")
  if [ -n "$pkg" ]; then args=("${args[@]}" -p "$pkg"); fi
  if [ -n "$feat" ]; then args=("${args[@]}" --features "$feat"); fi
  if [ "$(mget has_lock)" = "true" ]; then args=("${args[@]}" --locked); fi
  log "building the trainer: cargo ${args[*]}"
  local out="$ROOT$VAR/cargo-build.log" rc=0
  (cd "$src/engine" && cargo "${args[@]}") >"$out" 2>&1 || rc=$?
  cat "$out" >>"$LOG"
  if [ "$rc" -ne 0 ]; then
    # The end of cargo's output on the serial console too, where it's easiest to read.
    tail -n 40 "$out" | sed 's/^/cargo: /' >&2
    fail "cargo build exited with status $rc (its output is above)"
  fi
  cp "$src/engine/target/release/$bin" "$ROOT$BUNDLE/trainer"
  # The next machine of this run downloads this instead of building again.
  retry 3 gcloud storage cp "$ROOT$BUNDLE/trainer" "$STORE/bundle/trainer-built-$version"
  log "built $bin and saved it to the bucket"
}

install_wheels() {  # install_wheels <requirements in bundle/>: the pinned wheels into $OPT/venv
  local req="$ROOT$BUNDLE/$1" venv="$ROOT$OPT/venv" out="$ROOT$VAR/pip.log" rc=0 first=1 url
  local args
  args=(install --require-hashes --no-deps --only-binary=:all: --no-cache-dir --retries 5
        --timeout 60 --disable-pip-version-check)
  while IFS= read -r url; do
    if [ "$first" = 1 ]; then args=("${args[@]}" --index-url "$url"); first=0
    else args=("${args[@]}" --extra-index-url "$url"); fi
  done < <(python3 -c 'import json, sys
for u in json.load(open(sys.argv[1])).get("python_indexes", []):
    print(u)' "$ROOT$BUNDLE/manifest.json")
  if ! python3 -c 'import ensurepip, venv' >/dev/null 2>&1; then
    retry 3 apt_install python3-venv
  fi
  rm -rf "$venv"
  python3 -m venv "$venv"
  log "installing the pinned Python wheels of $1 into $OPT/venv: pip ${args[*]}"
  "$venv/bin/python" -m pip "${args[@]}" -r "$req" >"$out" 2>&1 || rc=$?
  cat "$out" >>"$LOG"
  if [ "$rc" -ne 0 ]; then
    tail -n 30 "$out" | sed 's/^/pip: /' >&2
    rm -rf "$venv"
    if grep -q "DO NOT MATCH THE HASHES" "$out"; then
      fail "a Python wheel does not match its pinned sha256 in $1: nothing was installed (pip's output is above)"
    fi
    fail "pip could not install the pinned Python wheels of $1: status $rc (its output is above)"
  fi
  log "installed the pinned Python wheels in $OPT/venv"
}

write_units() {
  local timeout
  timeout="$(mget stop_timeout_seconds)"
  cat > "$ROOT$UNITS/pscloud-trainer.service" <<EOF
[Unit]
Description=PokerScribe training run (tools/cloud supervisor)
Wants=network-online.target
After=network-online.target
StartLimitIntervalSec=3600
StartLimitBurst=5
OnFailure=pscloud-on-failure.service

[Service]
Type=simple
ExecStart=/usr/bin/python3 $BUNDLE/supervisor.py --run-config $BUNDLE/run.json
WorkingDirectory=$VAR
Restart=on-failure
RestartSec=30
# Every process in the service gets SIGTERM at a stop: the trainer saves, the supervisor
# uploads what it saved. Both then have this long before SIGKILL (a Spot preemption cuts it
# to about 30 seconds, or 2 minutes plus 30 seconds with the notice).
KillMode=control-group
TimeoutStopSec=$timeout
LimitNOFILE=1048576
Environment=PYTHONUNBUFFERED=1
Environment=CLOUDSDK_CORE_DISABLE_PROMPTS=1

[Install]
WantedBy=multi-user.target
EOF
  cat > "$ROOT$UNITS/pscloud-on-failure.service" <<EOF
[Unit]
Description=PokerScribe training run: save the log and power off after the supervisor failed

[Service]
Type=oneshot
ExecStart=/bin/bash $OPT/on-failure.sh
EOF
  cat > "$ROOT$OPT/on-failure.sh" <<EOF
#!/bin/bash
# systemd runs this when pscloud-trainer failed 5 times within an hour: the supervisor's log
# goes to the bucket, the run is marked failed, and the machine powers off.
export CLOUDSDK_CORE_DISABLE_PROMPTS=1
STORE=$(printf '%q' "$STORE")
boot=\$(cat /proc/sys/kernel/random/boot_id 2>/dev/null || date +%s)
journalctl -u pscloud-trainer.service -n 2000 --no-pager \\
  | gcloud storage cp - "\$STORE/logs/\$boot-supervisor-failed.log" || true
python3 -c 'import json, time
print(json.dumps({"state": "failed", "at": time.time(), "session": None,
                  "detail": "the supervisor kept failing: see logs/*-supervisor-failed.log"}))' \\
  | gcloud storage cp - "\$STORE/state.json" || true
$POWEROFF
EOF
  chmod 755 "$ROOT$OPT/on-failure.sh"
}

# --- main ---

command -v curl >/dev/null 2>&1 || retry 3 apt_install curl
STORE="$(attr pscloud-store)"
VERSION="$(attr pscloud-bundle-version)"
[ -n "$STORE" ] || fail "no pscloud-store in the instance metadata"
[ -n "$VERSION" ] || fail "no pscloud-bundle-version in the instance metadata"
log "run bucket $STORE, bundle $VERSION"
command -v python3 >/dev/null 2>&1 || retry 3 apt_install python3
command -v gcloud >/dev/null 2>&1 || retry 3 install_gcloud

installed="$(cat "$ROOT$OPT/installed-version" 2>/dev/null || true)"
if [ "$installed" != "$VERSION" ]; then
  log "installing bundle $VERSION"
  fetch manifest.json
  got="$(mget version)"
  [ "$got" = "$VERSION" ] || fail "the bucket has bundle $got, the metadata says $VERSION: launch again"
  fetch supervisor.py
  fetch run.json
  fetch "config/$(mget config_name)"
  # TRAINER_FILES (the bucket tables, say): each to the same name under $BUNDLE/files/.
  python3 -c 'import json, sys
for n in json.load(open(sys.argv[1])).get("extra_files", []):
    print(n)' "$ROOT$BUNDLE/manifest.json" > "$ROOT$OPT/extra-files.txt"
  while IFS= read -r extra; do
    fetch "$extra"
  done < "$ROOT$OPT/extra-files.txt"
  if [ -s "$ROOT$OPT/extra-files.txt" ]; then
    log "installed $(wc -l < "$ROOT$OPT/extra-files.txt" | tr -d ' ') trainer file(s) in $BUNDLE/files"
  fi
  if [ "$(mget mode)" = "copy" ]; then
    fetch trainer
  elif gcloud storage ls "$STORE/bundle/trainer-built-$VERSION" >/dev/null 2>&1; then
    log "a machine of this run already built the trainer: downloading it"
    fetch "trainer-built-$VERSION"
    mv -f "$ROOT$BUNDLE/trainer-built-$VERSION" "$ROOT$BUNDLE/trainer"
    if [ -n "$(mget python_module)" ]; then
      engine_source_and_rust
    fi
  else
    build_trainer "$VERSION"
  fi
  chmod 755 "$ROOT$BUNDLE/trainer"
  # TRAINER_PYTHON_MODULE: the built binary is the module's engine (PSCLOUD_ENGINE_BIN), and
  # the trainer is the module, run from the packages under $BUNDLE/python.
  module="$(mget python_module)"
  if [ -n "$module" ] && [ "$(mget mode)" = "build" ]; then
    mv -f "$ROOT$BUNDLE/trainer" "$ROOT$BUNDLE/engine-bin"
    # TRAINER_PYTHON_REQUIREMENTS: the module runs in a venv with exactly the pinned wheels.
    python=/usr/bin/python3
    req="$(mget python_requirements)"
    if [ -n "$req" ]; then
      fetch "$req"
      install_wheels "$req"
      python=$OPT/venv/bin/python
    fi
    cat > "$ROOT$BUNDLE/trainer" <<EOF
#!/bin/sh
# The trainer: python3 -m $module, with the built $(mget cargo_bin) as its engine.
export PYTHONPATH=$BUNDLE/python
export PSCLOUD_ENGINE_BIN=$BUNDLE/engine-bin
exec $python -m $module "\$@"
EOF
    chmod 755 "$ROOT$BUNDLE/trainer"
    log "the trainer is python3 -m $module, its engine $BUNDLE/engine-bin"
  fi
  write_units
  echo "$VERSION" > "$ROOT$OPT/installed-version"
  log "bundle $VERSION installed"
fi

systemctl daemon-reload
systemctl enable pscloud-trainer.service
systemctl start --no-block pscloud-trainer.service
log "pscloud-trainer is running (journalctl -u pscloud-trainer -f)"

# The trained attacker ABR6 (tools/abr6, its registered learner T3: 33.5 million of its own decisions, all bet sizes), for helper.sh. One core a training, about 90 minutes.
# learned_ready: Python with PyTorch, the engine's module and the program that scores.
learned_ready() {
  PY=$L/venv/bin/python; export PY
  [ -x "$L/venv/bin/maturin" ] || { python3 -m venv "$L/venv" && "$L/venv/bin/pip" install -q numpy maturin && "$L/venv/bin/pip" install -q -r tools/valuenet/requirements.txt --index-url https://download.pytorch.org/whl/cpu; } || return 1
  VIRTUAL_ENV=$L/venv PATH=$L/venv/bin:$PATH maturin develop --release -m engine/crates/py/Cargo.toml || return 1
  (cd engine && cargo build --release -p abr6 --bin abr6) || return 1
  "$PY" -c 'import dataclasses, json; from tools.abr6 import spec; print(json.dumps(dataclasses.asdict(spec.TABLE_FIX)))' > "$L/t3.json"
}
# learned_one NAME TARGET SEED: trains it against five of the target (goes on after a stop), then plays it on fresh deals, from all six seats; a line a deal.
learned_one() {
  local name=$1 target=$2 seed=$3 run="$L/learned/$1-$3" f="$OUT/$1.learned-$3.0.csv"
  [ -s "$f" ] && return
  mkdir -p "$run"
  [ -s "$run/done.json" ] || "$PY" -m tools.abr6.train table --against "$target" ${TABLES:+--tables "$TABLES"} --grid wide-t --seed "$seed" --config "$L/t3.json" ${LENGTH:+--length "$LENGTH"} --out "$run" > "$run/log.txt" 2>&1 || { say "$name $seed FAILED"; tail -3 "$run/log.txt"; return 1; }
  cp "$run/metrics.jsonl" "$OUT/$name-$seed-training.jsonl"; cp "$run/manifest.json" "$OUT/$name-$seed-manifest.json"
  "$BIN/abr6" eval --policy "$(ls "$run"/policy-*.json | sort -V | tail -1)" --against "$target" ${TABLES:+--tables "$TABLES"} --grid wide-t --load map --deals "${DEALS:-100000}" --seed "${SEED:-1319569}" --threads 1 --pick sample --out "$f.json" --deal-rows "$f.new" > "$run/eval.txt" 2>&1 || { say "$name $seed scoring FAILED"; tail -3 "$run/eval.txt"; return 1; }
  mv "$f.new" "$f"; say "$name learned $seed"
}
# learned NAME TARGET NAME TARGET ...: all of them with two seeds, four at a time.
learned() {
  local seed k
  learned_ready || return 1
  for seed in ${SEEDS:-1319567 1319568}; do
    for ((k = 1; k < $#; k += 2)); do
      while [ "$(jobs -rp | wc -l)" -ge 4 ]; do wait -n; done
      learned_one "${!k}" "${@:k+1:1}" "$seed" &
    done
  done
  wait
  for seed in ${SEEDS:-1319567 1319568}; do for ((k = 1; k < $#; k += 2)); do [ -s "$OUT/${!k}.learned-$seed.0.csv" ] || return 1; done; done
}

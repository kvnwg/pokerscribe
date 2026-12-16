# Arm Vlm trained in arm C's container

Arm Vlm of Route L's free check, trained in the container that trained arm C, so both arms'
strategy files come from one source (amendment 1). `train.sh` and `specs/Vlm.json` here are
byte-identical copies of `../train.sh` and `../specs/Vlm.json` (sha256s in
`results/Vlm/setup.json`). They run from this folder only so that their records go to
`results/Vlm/` here and do not touch the prep worker's `../results/Vlm/`.

    bash runner_c/train.sh Vlm 1024000000

Strategy files and checkpoints stay outside the repository in `/root/fc/runs/Vlm`; each one's
sha256 is in `results/Vlm/train.jsonl`. Arm C's are in `/root/fc/runs/C` and `../results/C/`.

**Stopped as unneeded (16 Dec 2026).** The cloud arms finished, so this $0 fallback was stopped
part way through the 128M stage, at 122,011,154 iterations (stages 16M, 32M and 64M finished).
`results/Vlm/stopped.json` has the partial files' sha256s; the files stay in the container.

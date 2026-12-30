#!/bin/bash
# The job of README.md on one machine, called by the lab job (../../../lab_machine/). What it does: play.py.
exec python3 "$(dirname "$0")/play.py" "$@"

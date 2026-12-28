#!/bin/bash
# The exam on one rented machine, called by the lab job (../../../lab_machine/). What it does: play.py. The kit's programs read the exam's name from EXAM.
exec python3 "$(dirname "$0")/play.py" "$@"

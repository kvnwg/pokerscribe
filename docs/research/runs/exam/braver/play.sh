#!/bin/bash
# The exam of the braver council on one rented machine, called by the lab job (../../lab_machine/): braver.py, which plays with ../thinker/kit and ../thinker/rented/play.py.
exec python3 "$(dirname "$0")/braver.py" "$@"

cd /root/on; f=""; for x in "$@"; do [ -f $x ] && f="$f $x"; done
JOBS=1 nice -n 19 bash vs.sh 1317618 100000 $f; echo "second done"

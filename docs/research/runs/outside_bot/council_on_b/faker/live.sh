cd ${OUT:?a folder for the raw rows, with strikes/ in it}; T=${T:?engine/target/release of the build}
B="plcp:${B:?the .plcp file}?tables=${TABLES:?the folder of its card groups}"; O='salt=1&home=seat&pays=0.06&credit=7.5'
$T/examples/faker --file "$B" --council "$O" --how limps:1 --fill 1 --wise 1 --tables 1316627 --seed 1317160 --sessions 80 --hands 300 --threads 12 --out wise_never.csv > wise_never.log 2>&1
echo "live ended $? $(date -u +%H:%M)" >> done.log

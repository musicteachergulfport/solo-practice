#!/bin/bash
# Runs the checks against dist/, a few at a time (a minute or two).   tests/run.sh   or   tests/run.sh screen transport
cd "$(dirname "$0")"; mkdir -p out
if [ $# -gt 0 ]; then T="$*"; else T=$(ls *.js | grep -v lib.js | sed 's/\.js$//'); fi
run(){ timeout 170 node $1.js > out/$1.log 2>&1 || echo "FAIL $1 stopped early or timed out" >> out/$1.log; }
L=""
for t in $T; do run $t & L="$L out/$t.log"; while [ $(jobs -r | wc -l) -ge 3 ]; do wait -n; done; done
wait
echo "$(cat $L | grep -c '^PASS') passed"
if grep -HE 'FAIL|ERR|Error|PAGE' $L; then exit 1; fi
echo "all good"

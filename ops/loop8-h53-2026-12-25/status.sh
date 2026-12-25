#!/usr/bin/env bash
# status.sh : handover 53 progress (counts only). Run on the VM:  watch -n 30 bash ~/handover/h53/status.sh
D=~/handover/h53; now=$(date +%s)
n=$(grep -c "^n chain\|^n cho\|^n direct\|^n status\|^n cal" $D/run-n.txt 2>/dev/null); o=$(grep -c "^o chain" $D/run-o.txt 2>/dev/null)
echo "Handover 53 status at $(TZ=America/Halifax date +%H:%M) AST"
echo "scratch, new wording : $n of 14 runs done  (chain $(grep -c '^n chain' $D/run-n.txt)/4, cho $(grep -c '^n cho' $D/run-n.txt)/3, direct $(grep -c '^n direct' $D/run-n.txt)/3, status $(grep -c '^n status' $D/run-n.txt)/2, calendar $(grep -c '^n cal' $D/run-n.txt)/2)"
echo "scratch, baseline    : $o of 6 runs done"
echo "scratch finished     : new $(grep -q FINISHED $D/run-n.txt 2>/dev/null && echo yes || echo no), baseline $(grep -q FINISHED $D/run-o.txt 2>/dev/null && echo yes || echo no)"
echo "live install         : $( [ -f ~/start53/health-check.py.prev ] && echo started || echo 'not started' )"
echo "package              : $( [ -f ~/handover-53.tar.gz ] && echo READY || echo 'not ready' )"

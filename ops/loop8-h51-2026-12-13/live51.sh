#!/usr/bin/env bash
# live51.sh : live scenarios (explicit-session CLI route, synthetic test-...5 names). Output to /dev/null; only test- lines and counts are kept.
cd ~/handover/h51
B=~/loop1/workspaces/cfo/state/budget.md
w() { sleep 20; for i in $(seq 1 26); do [ "$(grep -F "$1" $B | awk -F'|' -v s="$2" '{x=$3; gsub(/ /,"",x); if (x==s) n++} END{print n+0}')" -ge 1 ] && break; sleep 5; done; sleep 40; }
for n in lamp5 mirror5 kettle5; do
  python3 scen51.py live $n-plan clo "loop51-live-$n-a" "I plan to buy a test-$n for about 80." > /dev/null 2>&1; w test-$n planned
  python3 scen51.py live $n-paid clo "loop51-live-$n-b" "I paid 80 for the test-$n." > /dev/null 2>&1; w test-$n paid
  echo "$n done $(TZ=America/Halifax date +%H:%M)"
done
python3 scen51.py live massage5-paid cho "loop51-live-massage5" "I paid 40 for the test-massage5." > /dev/null 2>&1; w test-massage5 paid
echo "massage5 done $(TZ=America/Halifax date +%H:%M)"
rm -f scenarios-live/*[!s].json
echo FINISHED

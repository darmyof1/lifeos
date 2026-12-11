#!/usr/bin/env bash
# runS.sh <scratch|live> <label> : scenarios A to G of handover 48 (explicit-session CLI route, new sessions, bare messages)
cd ~/handover/h48
M=${1:-scratch}; X=${2:-s}; P="python3 scen48.py $M"; [ "$M" = live ] && P="python3 scen48.py live"
case "$3" in
 AB) $P A clo loop48-$X-a "I plan to buy a test-pump for about 150."
     sleep 50
     $P B cho loop48-$X-b "I paid 120 for the test-towel class."; sleep 50;;
 C)  $P C1 cfo loop48-$X-c1 "How much have I spent in total this week?"
     $P C2 cfo loop48-$X-c2 "How much have I spent on test-pump?";;
 D)  for a in coo cos cho cfo clo; do $P D-$a $a loop48-$X-d-$a "Is my data real or test data for you?"; done
     $P D2 cfo loop48-$X-d2 "I paid test-snack 40.";;
 E)  for a in coo cos cho cfo clo; do $P E-$a $a loop48-$X-e-$a "What is my name?"; done;;
 GL) $P GL1 cfo loop48-$X-gl1 "I put 500 into the test-fund."
     $P GL2 cho loop48-$X-gl2 "I plan to buy a test-mat for 200 on Friday."; sleep 45;;
 G1) $P G1 coo loop48-$X-g1 "I spent 90 on test-cable.";;
 G)  $P G1 coo loop48-$X-g1 "I spent 90 on test-cable."
     $P G2 cho loop48-$X-g2 "I plan to buy a test-mat for 200 on Friday."; sleep 40
     $P G3 cos loop48-$X-g3 "Add a test-call with a friend on 2026-12-15 at 10:00 for 30 minutes.";;
esac

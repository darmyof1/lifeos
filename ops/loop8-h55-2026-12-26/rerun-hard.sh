#!/usr/bin/env bash
cd ~/work55/deploy/loop8/bus-plugin/eval
for c in 6 8 9; do for r in 1 2 3 4 5; do python3 hard55.py $c $r >> ~/handover/h55/runs/log-hard2.txt 2>&1; done; done
echo finished > ~/handover/h55/runs/rerun-done.txt

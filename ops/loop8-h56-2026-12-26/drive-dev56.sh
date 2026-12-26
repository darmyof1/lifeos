#!/usr/bin/env bash
cd ~/work56/deploy/loop8/bus-step1/eval
RUN_TAG=dev2 python3 run56.py old10 1 > ~/handover/h56/runs/log-dev2-old10-r1.txt 2>&1
for c in 1 2 3 4; do RUN_TAG=dev2 python3 hard56.py $c 1 >> ~/handover/h56/runs/log-dev2-hard.txt 2>&1; done
echo finished > ~/handover/h56/runs/dev2-done.txt

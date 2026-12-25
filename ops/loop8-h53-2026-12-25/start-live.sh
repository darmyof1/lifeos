#!/usr/bin/env bash
# waits until 04:05 AST (after the 04:00 session reset), then runs the live tests once
until [ "$(TZ=America/Halifax date +%H%M)" -ge 0405 ] && [ "$(TZ=America/Halifax date +%H%M)" -lt 0500 ]; do sleep 10; done
python3 ~/handover/h53/live53.py
echo FINISHED

#!/usr/bin/env bash
# gw56.sh <name> <port> start|stop|reset : scratch gateway control (handover 56). reset = stop, wait, restore the seed state, clear the bus store, notice and alert records,
# agent sessions and agent memory, start. Only touches ~/scratch56-<name>. Stop waits for the old gateway to leave (a run can drain for ~35 s), then kill -9.
N="$1"; PORT="$2"; ACT="$3"; S=$HOME/scratch56-$N; L=$S/home/loop1
export OPENCLAW_STATE_DIR=$L/state OPENCLAW_CONFIG_PATH=$L/state/openclaw.json OPENCLAW_GATEWAY_PORT=$PORT
alive() { for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$L/state$" && return 0; done; return 1; }
stop() { for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$L/state$" && kill -TERM $p; done
  for i in $(seq 1 90); do alive || return 0; sleep 1; done
  for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$L/state$" && kill -9 $p; done; sleep 2; }
start() { set -a; . ~/loop1/openai.env; set +a; HOME=$S/home nohup openclaw gateway run --port $PORT > $S/gw.log 2>&1 & echo $! > $S/gw.pid
  for i in $(seq 1 90); do grep -q "http server listening" $S/gw.log 2>/dev/null && { echo started; return 0; }; sleep 1; done; echo "START FAILED"; return 1; }
case "$ACT" in
  start) start;;
  stop) stop;;
  reset) stop
    for a in coo cos cho cfo clo; do rm -rf $L/workspaces/$a/state $L/workspaces/$a/memory; cp -a $S/seed/$a $L/workspaces/$a/state; mkdir -p $L/workspaces/$a/memory; rm -f $L/state/agents/$a/agent/openclaw-agent.sqlite*; done
    rm -f $L/bus/bus.sqlite $L/bus/bus.sqlite-wal $L/bus/bus.sqlite-shm $L/bus/notices.jsonl $S/alerts-recorded.txt
    start;;
esac

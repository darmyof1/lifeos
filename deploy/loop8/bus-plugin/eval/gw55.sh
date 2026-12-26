#!/usr/bin/env bash
# gw55.sh <name> <port> start|stop|reset : scratch gateway control (handover 55). reset = stop, wait, restore seed state, clear the bus store,
# agent sessions and agent memory, start. Only touches ~/scratch55-<name>.
N="$1"; PORT="$2"; ACT="$3"; S=$HOME/scratch55-$N
export OPENCLAW_STATE_DIR=$S/gw OPENCLAW_CONFIG_PATH=$S/gw/openclaw.json OPENCLAW_GATEWAY_PORT=$PORT BUS_DB=$S/bus.sqlite BUS_WORKSPACES=$S/ws BUS_NOTIFY_RECORD=$S/notices-sent.jsonl
alive() { for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$S/gw$" && return 0; done; return 1; }
stop() { for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$S/gw$" && kill -TERM $p; done
  for i in $(seq 1 90); do alive || return 0; sleep 1; done
  for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$S/gw$" && kill -9 $p; done; sleep 2; }
start() { set -a; . ~/loop1/openai.env; set +a; HOME=$S/home nohup openclaw gateway run --port $PORT > $S/gw.log 2>&1 & echo $! > $S/gw.pid
  for i in $(seq 1 90); do grep -q "http server listening" $S/gw.log 2>/dev/null && { echo started; return 0; }; sleep 1; done; echo "START FAILED"; return 1; }
case "$ACT" in
  start) start;;
  stop) stop;;
  reset) stop
    for a in coo cos cho cfo clo; do rm -rf $S/ws/$a/state $S/ws/$a/memory; cp -a $S/seed/$a $S/ws/$a/state; mkdir -p $S/ws/$a/memory; rm -f $S/gw/agents/$a/agent/openclaw-agent.sqlite*; done
    rm -f $S/bus.sqlite $S/bus.sqlite-wal $S/bus.sqlite-shm $S/notices-sent.jsonl
    start;;
esac

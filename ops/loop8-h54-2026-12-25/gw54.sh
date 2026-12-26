#!/usr/bin/env bash
# gw54.sh <name> <port> start|stop|reset : start/stop a scratch gateway with the bus env; reset = stop, restore the seed state, remove the bus store, start.
N="$1"; PORT="$2"; ACT="$3"; S=$HOME/scratch37-$N
export BUS_DB=$S/bus.sqlite BUS_WORKSPACES=$S/ws
case "$ACT" in
  start|stop) bash ~/handover/h54/gw48.sh "$N" "$PORT" "$ACT";;
  reset) bash ~/handover/h54/gw48.sh "$N" "$PORT" stop
    for i in $(seq 1 120); do alive=0; for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$S/gw$" && alive=1; done; [ $alive = 0 ] && break; sleep 1; done
    [ $alive = 0 ] || { for p in $(pgrep -f '^openclaw-gateway$'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^OPENCLAW_STATE_DIR=$S/gw$" && kill -9 $p; done; sleep 2; }
    for a in cos cfo cho clo coo; do rm -rf $S/ws/$a/state; cp -a $S/seed/$a $S/ws/$a/state; done
    rm -f $S/bus.sqlite $S/bus.sqlite-wal $S/bus.sqlite-shm
    bash ~/handover/h54/gw48.sh "$N" "$PORT" start;;
esac

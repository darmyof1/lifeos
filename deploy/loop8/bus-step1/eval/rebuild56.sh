#!/usr/bin/env bash
# rebuild56.sh <name> <port> : stops the scratch gateway, rebuilds the scratch copy of the live layout and installs the bus on it with the REAL install script (handover 56, scratch only).
H="$(cd "$(dirname "$0")" && pwd)"
bash $H/gw56.sh "$1" "$2" stop; python3 $H/mk56.py "$1" "$2" | tail -1; bash $H/inst56.sh "$1" | tail -3

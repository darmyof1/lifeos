#!/usr/bin/env bash
# inst56.sh <name> [--dry-run] : runs the REAL install script of bus step 1 against the scratch copy ~/scratch56-<name> (handover 56). The gateway of that scratch copy must be stopped.
S=$HOME/scratch56-$1; L=$S/home/loop1; shift
LOOP1_STATE=$L/state LOOP1_WORKSPACES=$L/workspaces LOOP1_BUS_DIR=$L/bus LOOP1_BACKUPS=$L/backups/bus-step1 BUS_INSTALL_SCRATCH=1 LOOP1_ALERT_COMMAND=$S/home/bin/notify-recorder.sh \
  bash $HOME/work56/deploy/loop8/bus-step1/bus-step1-install.sh "$@"

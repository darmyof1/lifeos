#!/usr/bin/env bash
# instroll56.sh : install and rollback of bus step 1 on a fresh scratch copy of the live layout (handover 56). Shows that the install changes only what it should
# and that the rollback gives the same files back. No gateway is started. Prints counts and yes/no only.
set -uo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; N=56r; S=$HOME/scratch56-$N; L=$S/home/loop1
python3 $H/mk56.py $N 18989 | tail -1
snap() { (cd $L && find state workspaces -type f ! -path '*/.git/*' ! -path 'state/agents/*' | sort | while read f; do echo "$(sha256sum < "$f" | cut -c1-16) $f"; done); }
snap > $S/s0.txt
bash $H/inst56.sh $N --dry-run >/dev/null 2>&1; snap > $S/s1.txt; cmp -s $S/s0.txt $S/s1.txt && echo "dry run: nothing changed" || echo "dry run: CHANGED FILES"
bash $H/inst56.sh $N | tail -1 | cut -c1-60
snap > $S/s2.txt; echo "after install, files that changed or are new:"; diff $S/s0.txt $S/s2.txt | grep '^[<>]' | awk '{print $3}' | sort -u | sed 's/^/   /'
bash $H/inst56.sh $N | tail -1 | cut -c1-70; snap > $S/s3.txt; cmp -s $S/s2.txt $S/s3.txt && echo "second install: nothing changed" || echo "second install: CHANGED FILES"
touch $L/bus/bus.sqlite
LOOP1_STATE=$L/state LOOP1_WORKSPACES=$L/workspaces LOOP1_BUS_DIR=$L/bus LOOP1_BACKUPS=$L/backups/bus-step1 BUS_INSTALL_SCRATCH=1 bash $H/../bus-step1-rollback.sh | tail -1 | cut -c1-60
snap > $S/s4.txt; cmp -s $S/s0.txt $S/s4.txt && echo "after rollback: every file is as before the install" || { echo "after rollback: DIFFERENT FILES"; diff $S/s0.txt $S/s4.txt | head; }
ls $L/state/extensions | tr '\n' ' '; echo; ls $L/bus

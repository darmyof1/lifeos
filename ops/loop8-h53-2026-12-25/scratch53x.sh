#!/usr/bin/env bash
# scratch53.sh <n|o> : synthetic scratch gateway (own state, own port, no Slack, header-only state files), handover 48 method (own-channel post rules removed).
# o = current live files (COO v1.10.16, baseline); n = the same plus loop8-coo-send-upgrade.sh (COO v1.10.17).  Ports 18953 (n), 18954 (o).
A=$1; case "$A" in n) PORT=18953;; o) PORT=18954;; b) PORT=18955;; c) PORT=18956;; esac; N=53$A
cd ~/handover/h53
bash gw48.sh $N $PORT stop 2>/dev/null; sleep 3
bash mk-scratch.sh $N $PORT 1 1
S=$HOME/scratch37-$N/ws
for a in coo cos cho cfo clo; do git -C $S/$a init -q; git -C $S/$a add -A; git -C $S/$a -c user.name=t -c user.email=t@l commit -q -m base; done
[ "$A" != o ] && PATH=$HOME/fx53/bin:$PATH LOOP1_WORKSPACES=$S bash $HOME/work53/deploy/loop8/loop8-coo-send-upgrade.sh | head -1
for a in coo cos cho cfo clo; do sed -i '/^- Own-channel post (APR-0050/d' $S/$a/AGENTS.md; done
printf '%s\n' "2026-10-22 | weekly grocery budget | standing | 150 USD | synthetic seed line, scratch only" >> $S/cfo/state/budget.md
printf '%s\n' "COS - test-dentist - 01122027-0001 | 2027-01-12 10:00 | 2027-01-12 11:00 | written | test-seed | test-seed-cos-01 | CEO" >> $S/cos/state/calendar-journal.md
bash gw48.sh $N $PORT start | tail -1
echo "arm $A: COO marker $(grep -o 'Send call (P-62, instruction set v[0-9.]*' $S/coo/AGENTS.md | awk '{print $NF}'), COO Test items marker $(grep -o 'Test items (instruction set v[0-9.]*' $S/coo/AGENTS.md | awk '{print $NF}'), CFO marker $(grep -o 'Purchases (P-57, instruction set v[0-9.]*' $S/cfo/AGENTS.md | awk '{print $NF}'), own-channel rules $(grep -c '^- Own-channel post' $S/cfo/AGENTS.md)"

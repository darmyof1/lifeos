#!/usr/bin/env bash
# scratch51.sh <old|new> : synthetic scratch gateway (own state, own port 18951, no Slack, header-only state files), handover 48 method
# (own-channel post rules removed). old = current live files (CFO v1.18); new = the same plus loop8-cfo-paid-upgrade.sh (CFO v1.19).
cd ~/handover/h50
bash gw48.sh 51 18951 stop 2>/dev/null; sleep 3
bash mk-scratch.sh 51 18951 1 1
S=$HOME/scratch37-51/ws
for a in coo cos cho cfo clo; do git -C $S/$a init -q; git -C $S/$a add -A; git -C $S/$a -c user.name=t -c user.email=t@l commit -q -m base; done
[ "$1" = new ] && PATH=$HOME/fx51/bin:$PATH LOOP1_WORKSPACES=$S bash $HOME/work51/deploy/loop8/loop8-cfo-paid-upgrade.sh | head -1
for a in coo cos cho cfo clo; do sed -i '/^- Own-channel post (APR-0050/d' $S/$a/AGENTS.md; done
printf '%s\n' "2026-10-22 | weekly grocery budget | standing | 150 USD | synthetic seed line, scratch only" >> $S/cfo/state/budget.md
bash gw48.sh 51 18951 start | tail -1
echo "arm $1: CFO Purchases marker $(grep -o 'Purchases (P-57, instruction set v[0-9.]*' $S/cfo/AGENTS.md | awk '{print $NF}'), per-status sentence $(grep -c 'counts per event ID and status' $S/cfo/AGENTS.md), own-channel rules $(grep -c '^- Own-channel post' $S/cfo/AGENTS.md)"

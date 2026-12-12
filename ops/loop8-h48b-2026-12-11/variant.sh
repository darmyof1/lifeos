#!/usr/bin/env bash
# variant.sh : rebuild the scratch gateway (synthetic, no Slack, own port) from the CURRENT live instruction files (v1.16), then apply the repo script loop8-cfo-reply-upgrade.sh (APR-0154) in scratch.
cd ~/handover/h48b
bash gw48.sh 48b 18949 stop 2>/dev/null; sleep 3
bash mk-scratch.sh 48b 18949 1 1
S=$HOME/scratch37-48b/ws
for a in coo cos cho cfo clo; do d=$S/$a; git -C $d init -q; git -C $d add -A; git -C $d -c user.name=t -c user.email=t@l commit -q -m "base"; done
export PATH=$HOME/fx48b/bin:$PATH LOOP1_WORKSPACES=$S
bash $HOME/work48b/deploy/loop8/loop8-cfo-reply-upgrade.sh
[ "${NOOWN:-0}" = 1 ] && for a in coo cos cho cfo clo; do sed -i '/^- Own-channel post (APR-0050/d' $S/$a/AGENTS.md; done   # H48 method: scratch has no Slack, so that rule would only trigger a FAILURE send of its own
export PATH=$(echo $PATH | sed "s#$HOME/fx48b/bin:##")
bash gw48.sh 48b 18949 start | tail -1
echo "scratch: new sentence $(grep -c 'never use sessions_send to the COO to confirm' $S/cfo/AGENTS.md), old sentence $(grep -c 'do not use sessions_send to answer the COO' $S/cfo/AGENTS.md), own-channel rules (cfo) $(grep -c "^- Own-channel post" $S/cfo/AGENTS.md), v1.17 marker $(grep -c 'instruction set v1.17' $S/cfo/AGENTS.md)"

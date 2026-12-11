#!/usr/bin/env bash
# variant.sh <v0|v1|v2|v3> : rebuild the scratch gateway (synthetic, no Slack) from the CURRENT live instruction files.
# v0 current live files | v1 the defect-fix script as written (Part B candidate) | v2 = v1 plus the CFO own-channel post rule line removed (experiment only, to isolate the cause; never shipped)
# v3 = v1 without Part B (--no-part-b)
V=$1; cd ~/handover/h48
bash gw48.sh 48 18948 stop 2>/dev/null; sleep 3
bash mk-scratch.sh 48 18948 1 1
S=$HOME/scratch37-48/ws
for a in coo cos cho cfo clo; do d=$S/$a; git -C $d init -q; git -C $d add -A; git -C $d -c user.name=t -c user.email=t@l commit -q -m "Loop 8 purchase rule v0 (APR-0148)"; done
export PATH=$HOME/fx48/bin:$PATH LOOP1_WORKSPACES=$S
case $V in v1|v2|v5|v6|v7) bash $HOME/work48/deploy/loop8/loop8-defect-fix-upgrade.sh >/dev/null;; v4) bash $HOME/work48/deploy/loop8/loop8-defect-fix-upgrade.sh --no-part-b >/dev/null;; v9) bash $HOME/work48/deploy/loop8/loop8-defect-fix-upgrade.sh >/dev/null;; v3) bash $HOME/work48/deploy/loop8/loop8-defect-fix-upgrade.sh --no-part-b >/dev/null;; esac
[ $V = v2 -o $V = v4 ] && sed -i '/^- Own-channel post (APR-0050/d' $S/cfo/AGENTS.md
# v5 = v1 plus the own-channel post rule removed from every scratch file (scratch has no Slack, so that rule would only trigger the FAILURE path; experiment only, never shipped)
W1="Answer in your normal reply; do not use sessions_send to answer the COO."
W2="Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it."
W3="Do not send the COO any message about a PURCHASE message (no confirmation and no retry), because the COO is waiting for your normal reply and a send to it fails."
[ $V = v6 ] && sed -i "s|$W1|$W2|" $S/cfo/AGENTS.md
[ $V = v7 ] && sed -i "s|$W1|$W3|" $S/cfo/AGENTS.md
[ $V = v5 -o $V = v6 -o $V = v7 ] && for a in coo cos cho cfo clo; do sed -i '/^- Own-channel post (APR-0050/d' $S/$a/AGENTS.md; done
export PATH=$(echo $PATH | sed "s#$HOME/fx48/bin:##")
bash gw48.sh 48 18948 start | tail -1
echo "variant $V: cfo reply rule: $(grep -c 'do not use sessions_send to answer the COO' $S/cfo/AGENTS.md) own-channel rule: $(grep -c '^- Own-channel post' $S/cfo/AGENTS.md) real-data rules: $(grep -c '^- Real data' $S/cfo/AGENTS.md)"

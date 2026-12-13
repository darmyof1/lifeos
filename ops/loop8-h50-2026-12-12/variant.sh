#!/usr/bin/env bash
# variant.sh : rebuild the scratch gateway (synthetic, no Slack, own port) from the CURRENT live instruction files (COO v1.10.15, CHO v1.14, CFO v1.17, CLO v1.6),
# apply the repo script loop8-p60-upgrade.sh in scratch, seed synthetic lines (a standing grocery line, one test calendar entry). NOOWN=1: the own-channel post rule is removed in scratch (handover 48 method: scratch has no Slack).
cd ~/handover/h50
bash gw48.sh 50 18950 stop 2>/dev/null; sleep 3
bash mk-scratch.sh 50 18950 1 1
S=$HOME/scratch37-50/ws
for a in coo cos cho cfo clo; do d=$S/$a; git -C $d init -q; git -C $d add -A; git -C $d -c user.name=t -c user.email=t@l commit -q -m "base"; done
export PATH=$HOME/fx50/bin:$PATH LOOP1_WORKSPACES=$S
[ "${NOP60:-0}" = 1 ] || bash $HOME/work50/deploy/loop8/loop8-p60-upgrade.sh | tail -5
[ "${NOOWN:-0}" = 1 ] && for a in coo cos cho cfo clo; do sed -i '/^- Own-channel post (APR-0050/d' $S/$a/AGENTS.md; done
case "${VAR:-}" in
  V1) python3 - "$S" <<'PY'
import sys
f=sys.argv[1]+"/cfo/AGENTS.md"; s=open(f).read()
new="append a new line for the weekly grocery budget (date, the new amount with its currency, the reason in one sentence, run ID, event ID) and say why in one sentence. Never edit the old line; the newest grocery line is the current budget."
old="adjust the weekly grocery budget line and say why in one sentence."
assert s.count(new)==1; open(f,"w").write(s.replace(new,old))
PY
  ;;
  V2) for a in coo cho cfo clo; do sed -i 's/Record it like any other item when the CEO tells you about it\. //' $S/$a/AGENTS.md; done ;;
esac
export PATH=$(echo $PATH | sed "s#$HOME/fx50/bin:##")
printf '%s\n' "2026-10-22 | weekly grocery budget | standing | 150 USD | synthetic seed line, scratch only" >> $S/cfo/state/budget.md
printf '%s\n' "COS - test-dentist - 01122027-0001 | 2027-01-12 10:00 | 2027-01-12 11:00 | written | test-seed | test-seed-cos-01 | CEO" >> $S/cos/state/calendar-journal.md
printf '%s\n' "COS - test-dentist - 01122027-0001 | 2027-01-12 10:00 | 2027-01-12 11:00 | pushed | test-seed | test-seed-cos-01 | CEO" >> $S/cos/state/calendar-journal.md
bash gw48.sh 50 18950 start | tail -1
echo "variant ${VAR:-none} nop60=${NOP60:-0}: record-it sentence $(grep -c 'Record it like any other item' $S/cfo/AGENTS.md) (cfo); grocery append sentence $(grep -c 'append a new line for the weekly grocery budget' $S/cfo/AGENTS.md); old grocery sentence $(grep -c 'adjust the weekly grocery' $S/cfo/AGENTS.md)"; echo "scratch: test-items rule new text $(grep -c 'Record it like any other item' $S/cfo/AGENTS.md) (cfo), $(grep -c 'Record it like any other item' $S/clo/AGENTS.md) (clo); grocery append sentence $(grep -c 'append a new line for the weekly grocery budget' $S/cfo/AGENTS.md); old grocery sentence $(grep -c 'adjust the weekly grocery' $S/cfo/AGENTS.md); own-channel rules (cfo) $(grep -c '^- Own-channel post' $S/cfo/AGENTS.md); v1.18 marker $(grep -c 'instruction set v1.18' $S/cfo/AGENTS.md)"

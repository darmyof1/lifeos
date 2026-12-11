#!/usr/bin/env bash
# overlay.sh : copy the repo candidate AGENTS.md and USER.md (work48) into the scratch workspaces (scratch only)
W=${1:-$HOME/work48}; S=$HOME/scratch37-48/ws
for p in coo:executive cos:executive cho:department cfo:department clo:department; do a=${p%%:*}; d=${p##*:}
  cp $W/agent-files/$d/$a/AGENTS.md $S/$a/AGENTS.md; cp $W/agent-files/$d/$a/USER.md $S/$a/USER.md; done

#!/usr/bin/env bash
# hashes48.sh <out> : sha256 of the config, the crontab, the plugin files, and the instruction files (no content)
{ echo "config $(sha256sum < $HOME/loop1/state/openclaw.json | cut -c1-64)"
  echo "crontab $(crontab -l | sha256sum | cut -c1-64)"
  for f in $(find $HOME/loop1/state/extensions -type f -not -path '*/node_modules/*' | sort); do echo "plugin ${f#$HOME/loop1/state/extensions/} $(sha256sum < $f | cut -c1-64)"; done
  for a in coo cos cho cfo clo; do for f in AGENTS.md USER.md SOUL.md IDENTITY.md; do echo "$a/$f $(sha256sum < $HOME/loop1/workspaces/$a/$f | cut -c1-64)"; done; done
  echo "health-check.py $(sha256sum < $HOME/loop1/health-check.py | cut -c1-64)"
  for f in gcal_sync.py gcal_busy.py gcal_common.py gcal_sync_cron.sh; do echo "gcal/$f $(sha256sum < $HOME/lifeos-ro/scripts/gcal/$f | cut -c1-64)"; done; } > "$1"

#!/usr/bin/env bash
# fp48.sh <out> : counts and hashes only (no content): per state file: lines, sha256 of the whole file, name
W=$HOME/loop1/workspaces
for a in coo cos cho cfo clo; do for f in $W/$a/state/*; do [ -f "$f" ] && echo "$(wc -l < $f) $(sha256sum < $f | cut -c1-64) $a/state/$(basename $f)"; done; done > "$1"

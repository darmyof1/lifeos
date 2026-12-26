#!/usr/bin/env bash
# backup-restore56.sh <scratch name> : the restore test of handover 56 (point 9), scratch only. Runs the REAL scripts/ops/backup-weekly.sh on a copy of the scratch layout with a
# THROW-AWAY key pair (the live backup key is never touched; the backup script gets a keyring with the public key only, the secret key opens the archive afterwards),
# then scripts/ops/restore-bus-check.sh on the decrypted archive against the store it was made from. Prints counts only.
set -uo pipefail
S=$HOME/scratch56-$1; L=$S/home/loop1; T=$S/bktest; REPO=$HOME/work56
rm -rf "$T"; mkdir -p "$T/home/loop1/state" "$T/home/loop1/bus" "$T/gpg-secret" "$T/gpg-public"; chmod 700 "$T/gpg-secret" "$T/gpg-public"
cp -a "$L/workspaces" "$T/home/loop1/workspaces"; cp "$L/state/openclaw.json" "$T/home/loop1/state/openclaw.json"
python3 -c "import sqlite3,sys; s=sqlite3.connect('file:'+sys.argv[1]+'?mode=ro',uri=True); d=sqlite3.connect(sys.argv[2]); s.backup(d); d.close()" "$L/bus/bus.sqlite" "$T/home/loop1/bus/bus.sqlite" || { echo "no store to back up"; exit 1; }
cp "$L/bus/notices.jsonl" "$T/home/loop1/bus/" 2>/dev/null || true
GNUPGHOME="$T/gpg-secret" gpg --batch --passphrase '' --quick-gen-key "scratch backup test" default default never >/dev/null 2>&1 || { echo "key generation failed"; exit 1; }
FPR="$(GNUPGHOME="$T/gpg-secret" gpg --batch --list-keys --with-colons | awk -F: '/^fpr/ {print $10; exit}')"
GNUPGHOME="$T/gpg-secret" gpg --batch --export "$FPR" | GNUPGHOME="$T/gpg-public" gpg --batch --import >/dev/null 2>&1
echo "$FPR" > "$T/home/loop1/backup-key-fingerprint"
HOME="$T/home" GNUPGHOME="$T/gpg-public" LOOP1_BUS_DIR="$T/home/loop1/bus" BK_DATE=20261226-0300 bash "$REPO/scripts/ops/backup-weekly.sh" --execute | tail -2
A="$(ls "$T/home/loop1/backups/"lifeos-backup-*.tar.gpg | head -1)"
GNUPGHOME="$T/gpg-secret" gpg --batch --yes -o "$T/backup.tar" --decrypt "$A" >/dev/null 2>&1 || { echo "decrypt failed"; exit 1; }
bash "$REPO/scripts/ops/restore-bus-check.sh" "$T/backup.tar" "$T/home/loop1/bus/bus.sqlite"; rc=$?
# a store that changed after the backup must be reported as different
python3 -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute(\"insert into notices (event_id, ts, text) values ('x-later', 1, 'later')\"); c.commit()" "$T/home/loop1/bus/bus.sqlite"
bash "$REPO/scripts/ops/restore-bus-check.sh" "$T/backup.tar" "$T/home/loop1/bus/bus.sqlite" | tail -1
echo "restore check exit code (first run): $rc"

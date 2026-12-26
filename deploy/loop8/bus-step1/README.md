# Bus step 1: purchases on the bus (APR-0158, handovers 55 and 56)

Purchases go over the bus; calendar, budget, records and questions stay the old way (the plugin refuses other types with "not on the bus yet").

Files
- `bus-step1-install.sh [--dry-run]`  checks, backs up, installs. Stops (nothing written) when any rule other than the ones it replaces still speaks of PURCHASE messages, and names the rule.
- `bus-step1-rollback.sh [--dry-run] [backup folder]`  undoes only what the install did, using the manifest in its backup folder. Later changes stay. If an installed line was changed afterwards it stops before writing and says which file.
- `step1.py`, `rules.py`  the edits: old Purchases rule out, one "Purchases on the bus" rule in (coo, cho, cfo, clo); two sentences about PURCHASE messages out of the COO's Send call (P-62) rule.
- `eval/`  the scratch tests of handover 56 (scratch copy of the live layout, 15 purchase requests, 10 old-way requests, four hard cases). Scratch only.

Also changed for this step: the health check (`bus_lines_status`: every bus line is in its file once; the purchase landing counter is dropped while the bus is on), `scripts/ops/backup-weekly.sh` (bus store in the backup), `scripts/ops/restore-bus-check.sh` (restore test), `scripts/ops/gateway-error-alert.sh` (one phone alert per hour for a billing or login error; its crontab line is in the file header and is installed by the CEO-approved live step only).

Rollback after a live install: stop the gateway, `bash ~/lifeos-ro/deploy/loop8/bus-step1/bus-step1-rollback.sh`, start the gateway; put back the crontab, health check and backup script from the backup folder (~/start56).

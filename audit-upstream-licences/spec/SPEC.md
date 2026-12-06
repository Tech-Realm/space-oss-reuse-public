# audit-upstream-licences

Audit the upstream licences recorded in pack.yaml files against GitHub's current values and report drift

## Goal
We notice when an upstream we rely on changes licence (e.g. NocoDB 2026, Redis 8) before it bites a client project.

## Steps
1. `oss_index.py audit <space>/*/pack.yaml` (live, uses gh).
2. For each drift: update pack.yaml `upstream`, re-check `license_flag`, tell the owner if a client project is affected.
3. Run monthly.

## Edge cases
- Open-core repos report NOASSERTION; a recorded license_flag counts as acknowledged.

## Don'ts
- Don't auto-change flags without reading the new LICENSE.

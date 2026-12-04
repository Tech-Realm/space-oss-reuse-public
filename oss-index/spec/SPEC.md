# oss-index

Given a need (e.g. 'open-source CRM with WhatsApp'), find open-source candidates and rank them by licence, stars, activity, releases and self-host ease

## Goal
For any need we get a short, ranked list of reusable open-source projects with licence risks flagged, in under a minute.

## Steps
1. `oss_index.py search "<need>" --n 10` (gh CLI if logged in, else public GitHub API; plus awesome-selfhosted).
3. Shortlist 2-3; check docs/demo; record the pick as `upstream:` in the pack.
4. Offline/CI: `oss_index.py score candidates.json`.

## Edge cases
- Unauthenticated GitHub API allows 10 search requests/min: use gh auth for bulk.
- NOASSERTION licences: open the LICENSE file; many are open-core.

## Don'ts
- Don't treat stars as quality alone.
- Don't vendor upstream code into packs.

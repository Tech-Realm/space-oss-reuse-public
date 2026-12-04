<!-- lp:generated:start -->
# Open-source reuse (find, score, audit upstreams) (public packs): pack index

Space `oss-reuse-public` · category enterprise · visibility public-approved · owner waleed

## enterprise

### audit-upstream-licences 1.0.0

Audit the upstream licences recorded in pack.yaml files against GitHub's current values and report drift

Goal: We notice when an upstream we rely on changes licence (e.g. NocoDB 2026, Redis 8) before it bites a client project.

- path: `audit-upstream-licences/`
- keys: none
- tools: python3
- tested with: claude-opus-4
- checks: L2 test-verified · 1/1 via gh-cli · reliability 7/7

### oss-index 1.0.0

Given a need (e.g. 'open-source CRM with WhatsApp'), find open-source candidates and rank them by licence, stars, activity, releases and self-host ease

Goal: For any need we get a short, ranked list of reusable open-source projects with licence risks flagged, in under a minute.

- path: `oss-index/`
- keys: none
- tools: python3
- tested with: claude-opus-4
- checks: L2 test-verified · 2/2 via gh-cli · reliability 7/7
<!-- lp:generated:end -->

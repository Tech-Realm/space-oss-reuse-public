# Evidence: oss-index

Recorded by `lp pack check` in the TechRealm sandbox (lp 1.0.7). Re-run it yourself: `logicpacks pack check oss-index`.

## Checks

```yaml
# Run with the pack folder as the working directory (lp pack check does this).
checks:
  - name: offline-scoring-and-flags
    run: "python3 code/oss_index.py score outcome/fixtures/candidates.json --now 2026-12-04 --json | python3 -c \"import json,sys;r=json.load(sys.stdin);print(r[0]['repo'],r[-1]['flags'],[x['repo'] for x in r if any('copyleft-network' in f for f in x['flags'])])\""
    expect_stdout: "example/crm-permissive ['archived'] ['example/crm-agpl']"
  - name: live-github-search
    run: "python3 code/oss_index.py search 'open-source CRM' --n 3 --no-awesome"
    expect_regex: "^score"
    timeout: 120
    network: true
```

## Version 1.0.0: 7 of 7 recorded runs passed

| when | route | inputs | env | result | secs |
|---|---|---|---|---|---|
| 2026-12-04T00:27:12 | gh-cli | default | darwin-a8f040c2 | PASS | 8.82 |
| 2026-12-04T18:00:09 | gh-cli | default | darwin-a8f040c2 | PASS | 10.36 |
| 2026-12-04T18:00:19 | gh-cli | default | darwin-a8f040c2 | PASS | 9.34 |
| 2026-12-04T18:00:32 | gh-cli | default | darwin-a8f040c2 | PASS | 13.56 |
| 2026-12-04T18:13:04 | gh-cli | default | darwin-a8f040c2 | PASS | 17.09 |
| 2026-12-04T18:13:16 | gh-cli | default | darwin-a8f040c2 | PASS | 12.08 |
| 2026-12-04T18:13:31 | gh-cli | default | darwin-a8f040c2 | PASS | 15.46 |

## Inputs (fixtures)

- `outcome/fixtures/candidates.json`


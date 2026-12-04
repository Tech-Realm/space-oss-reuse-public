# Evidence: audit-upstream-licences

Recorded by `lp pack check` in the TechRealm sandbox (lp 1.0.7). Re-run it yourself: `logicpacks pack check audit-upstream-licences`.

## Checks

```yaml
# Run with the pack folder as the working directory (lp pack check does this).
checks:
  - name: drift-detected-offline
    run: "python3 code/oss_index.py audit outcome/fixtures/pack-sample.yaml --live outcome/fixtures/live-licences.json"
    expect_regex: "DRIFT 1"
```

## Version 1.0.0: 7 of 7 recorded runs passed

| when | route | inputs | env | result | secs |
|---|---|---|---|---|---|
| 2026-12-04T00:27:03 | gh-cli | default | darwin-a8f040c2 | PASS | 0.15 |
| 2026-12-04T17:59:59 | gh-cli | default | darwin-a8f040c2 | PASS | 0.25 |
| 2026-12-04T17:59:59 | gh-cli | default | darwin-a8f040c2 | PASS | 0.24 |
| 2026-12-04T18:00:00 | gh-cli | default | darwin-a8f040c2 | PASS | 0.35 |
| 2026-12-04T18:12:45 | gh-cli | default | darwin-a8f040c2 | PASS | 1.75 |
| 2026-12-04T18:12:46 | gh-cli | default | darwin-a8f040c2 | PASS | 0.6 |
| 2026-12-04T18:12:47 | gh-cli | default | darwin-a8f040c2 | PASS | 1.18 |

## Inputs (fixtures)

- `outcome/fixtures/live-licences.json`
- `outcome/fixtures/pack-sample.yaml`


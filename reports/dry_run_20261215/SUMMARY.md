# Dry-run 2026-12-15 — both agents

Synthetic only. No write-back. No auto-merge.

## Agent 1
- `BATCH-DRYRUN-A1` — 25 tickets, 25 actions, FINISHED
- Manifest: `batches/BATCH-DRYRUN-A1.manifest.json`
- Approval: `approval_queue/agent1_BATCH-DRYRUN-A1_*`

## Agent 2
- `INBOX-DRYRUN-STATUS` → INC100261 status path
- `INBOX-DRYRUN-LOWCONF` → INC-LOWCONF-DEMO human_review

## PII fields scrubbed (inspection)

Deterministic + NER placeholders observed:

| Field | Token form |
|-------|------------|
| email | `Email_N` |
| phone | `Phone_N` |
| card | `Card_N` |
| national ID / SSN | `NationalID_N` |
| IPv4 | `IP_N` |
| password | `Password_redacted` |
| API key / token | `APIKey_N` |
| private key block | `PrivateKey_N` |
| person name | `Person_N` |
| address | `Address_N` |
| DOB | `DOB_N` |

Second-detector catch net present; quarantine path blocks model boundary when residual high-confidence PII remains. Originals vaulted under `vault/`.

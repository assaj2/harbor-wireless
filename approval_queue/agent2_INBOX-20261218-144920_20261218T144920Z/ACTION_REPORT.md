# agent2 triage INBOX-20261218-144920 (1 tickets) — approval required, no auto-merge

- **Agent:** agent2
- **batch_id:** `INBOX-20261218-144920`
- **Write-back:** disabled (read-only v1)
- **total tickets:** 1
- **succeeded count:** 1
- **failed count:** 0
- **Actions queued:** 1

## FAILED_TICKETS

_None — all tickets in this run completed without exception._

## Trace index (one line per task)

| Ticket ID | Trace file | Proposed action | Status | Failure |
|-----------|------------|-----------------|--------|---------|
| INC-DEMO-001 | `demos/traces/INC-DEMO-001_TRACE.md` | propose_routine_plan | succeeded |  |

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC-DEMO-001 | propose_routine_plan | routine | 0.96 | batch_review |

## Evidence detail

### INC-DEMO-001 — propose_routine_plan

This is the known stale cached credential issue. 1. Clear the saved VPN credentials. 2. Sign in again with the new password. 3. Reconnect and test that the connection stays up. A human approves this plan before it is sent.

Description: GlobalProtect VPN disconnects about a minute after a password change with authentication failed. Email sign-in still works.

Status: `OPEN_AWAITING_HUMAN`

Evidence:
- VPN/GlobalProtect disconnects after about a minute
- error is authentication failed
- started after a password change
- email sign-in still works
- known fix is a stale cached VPN credential
- pattern=vpn_globalprotect_drops_after_password_change_authentication_failed
- cause=stale_cached_credential
- golden=demos/golden/INC-DEMO-001.json
- human_approval=required

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.

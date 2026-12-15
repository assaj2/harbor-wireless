# Walkthrough A — Duplicate cluster (VPN ERR-VPN-22)

**Synthetic only.** Parent `INC100400`, 14-ticket cluster `CLUSTER-VPN22`.

## Story

1. **Parent kept:** `INC100400` — first VPN failure with `ERR-VPN-22` on system `VPN`.
2. **One reply:** `INC100401` (or first child) — proposed `reply_and_link` to parent with evidence
   (same error code, same system, within 24h).
3. **Close remainder:** remaining cluster members proposed `close_as_duplicate` with evidence.
4. **Approval:** all actions land in PR approval queue — **no ServiceNow write-back**.

## Evidence rules fired

- same `error_code=ERR-VPN-22`
- same `system=VPN`
- within 24h window
- related_ticket linkage where present

## Failure mode called out

**Wrong merge:** if error codes collide across unrelated outages, humans reject the PR.
Access/protected never auto-merged into close.

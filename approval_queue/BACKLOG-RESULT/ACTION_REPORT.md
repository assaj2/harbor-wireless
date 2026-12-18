# Backlog result — approval required, no auto-merge

- **Source batch:** `agent1_20261210005019_20261210T005049Z` (511 actions)
- **Counts by type in source batch:** status 103, routine 10, access 31, new 37, complex 22, protected 155, duplicate 99, stale 54
- **propose_close_stale:** 54 of 511 — low share, most results are human review, status replies, duplicates and suggest-only
- **Approval:** human decides every row. Nothing auto-merges, nothing writes back.
- **Rows below:** 3 per type from the source batch where available; Other, Malformed, Low-confidence and Action flow rows are the existing example tickets, labelled Demo example / Recorded.

| Ticket ID | Type | Proposed action | Confidence | Status | Result link |
|---|---|---|---|---|---|
| INC100003 | Status | `reply_with_status` | 0.93 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100003) |
| INC100005 | Status | `reply_with_status` | 0.93 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100005) |
| INC100010 | Status | `reply_with_status` | 0.93 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100010) |
| INC100420 | Routine | `human_review` | 0.29 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100420) |
| INC100424 | Routine | `human_review` | 0.29 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100424) |
| INC100432 | Routine | `human_review` | 0.29 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100432) |
| INC100221 | Access | `human_review` | 0.67 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100221) |
| INC100222 | Access | `human_review` | 0.67 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100222) |
| INC100223 | Access | `human_review` | 0.67 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100223) |
| INC100011 | New | `human_review` | 0.21 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100011) |
| INC100035 | New | `human_review` | 0.21 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100035) |
| INC100071 | New | `human_review` | 0.21 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100071) |
| INC100357 | Complex | `human_review` | 0.66 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100357) |
| INC100359 | Complex | `human_review` | 0.67 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100359) |
| INC100360 | Complex | `human_review` | 0.67 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100360) |
| INC100001 | Protected | `human_review` | 0.22 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100001) |
| INC100201 | Protected | `suggest_only` | 0.87 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100201) |
| INC100002 | Protected | `human_review` | 0.21 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100002) |
| INC-OTHER-001 | Other / unclassified | `human_review` | 0.42 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-other-001) · Demo example |
| INC100400 | Duplicate | `keep_as_parent` | 0.99 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100400) |
| INC100401 | Duplicate | `reply_and_link` | 0.97 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100401) |
| INC100402 | Duplicate | `close_as_duplicate` | 0.96 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc100402) |
| INC-MALFORMED-001 | Malformed / failed | `human_review` | — | `FAILED` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-malformed-001) · Recorded |
| INC-LOWCONF-DEMO | Low-confidence | `human_review` | 0.37 | `OPEN_AWAITING_HUMAN` | [Dashboard](https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-lowconf-demo) · Recorded |
| INC-ACTION-DUP-001 | Action flow — duplicate merged | `action_flow_merge_then_tool_call` | 0.97 | `OPEN_AWAITING_HUMAN` | [GitHub example](https://github.com/assaj2/harbor-wireless/blob/main/demos/examples/INC-ACTION-DUP-001.md) · Demo example |
| INC-ACTION-TOOL-001 | Action flow — tool call | `action_flow_tool_call` | 0.96 | `OPEN_AWAITING_HUMAN` | [GitHub example](https://github.com/assaj2/harbor-wireless/blob/main/demos/examples/INC-ACTION-TOOL-001.md) · Demo example |

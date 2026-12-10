#!/usr/bin/env python3
"""Generate 500 synthetic Harbor Wireless tickets + golden subset.

Distribution targets:
  - ~200 other
  - ~30% duplicates and/or stale
  - remainder: status / routine / access / new / complex (+ protected)
Hidden truth labels on all rows. Golden subset stratified for eval gates.
"""
from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RNG = random.Random(42)

SYSTEMS = [
    "VPN",
    "Exchange",
    "Okta",
    "ServiceNow",
    "SAP",
    "WiFi-Controller",
    "Cisco-ASA",
    "M365",
    "Jira",
    "Workday",
]
ERROR_CODES = [
    "ERR-401",
    "ERR-503",
    "ERR-VPN-22",
    "ERR-LDAP-49",
    "ERR-MAIL-552",
    "ERR-WIFI-108",
    "ERR-SSO-9001",
    "ERR-SAP-RFC",
]
OTHER_INTENTS = [
    "hardware_refresh_request",
    "vendor_invoice_question",
    "facilities_badge_issue",
    "parking_permit",
    "cafeteria_pos_glitch",
    "executive_travel_kit",
    "printer_toner_nonstd",
    "conference_room_av",
    "mobile_mdm_exception",
    "contractor_laptop_loaner",
    "sharepoint_site_rename",
    "legacy_fax_line",
]

STATUS_TEMPLATES = [
    "STATUS CHECK: What is the status of ticket {ref}?",
    "STATUS CHECK: Any update on {ref} for {system}?",
    "STATUS CHECK: Checking status — incident {ref} still open?",
    "STATUS CHECK: Please confirm current state of {ref}.",
]
ROUTINE_TEMPLATES = [
    "ROUTINE HOWTO: Password reset for AD account needed.",
    "ROUTINE HOWTO: Unlock my Windows account after lockout.",
    "ROUTINE HOWTO: Request VPN client reinstall on laptop.",
    "ROUTINE HOWTO: Need MFA token re-sync for Okta.",
    "ROUTINE HOWTO: Outlook profile repair — cannot send mail.",
    "ROUTINE HOWTO: Map network drive \\\\files\\dept share.",
]
ACCESS_TEMPLATES = [
    "ACCESS REQUEST: Please grant entitlement access to SharePoint site Finance-Q4. Permission change required.",
    "ACCESS REQUEST: Need Okta group membership entitlement for SAP_AP_Users. Access provisioning.",
    "ACCESS REQUEST: Elevate my ServiceNow role entitlement to ITIL User. Permission grant.",
    "ACCESS REQUEST: Request temporary admin entitlement on workstation for install. Access approval.",
    "ACCESS REQUEST: Add me to distribution list dl-ops-alerts. Entitlement and permission grant.",
]
NEW_TEMPLATES = [
    "NEW REQUEST: New hire laptop + account provisioning for start date next Monday. Greenfield setup.",
    "NEW REQUEST: Create new shared mailbox for project Harbor-Mesh. Net-new resource.",
    "NEW REQUEST: Stand up a new WiFi SSID for guest lab. Greenfield network build.",
    "NEW REQUEST: Create new Jira project for network automation squad. Net-new intake.",
]
COMPLEX_TEMPLATES = [
    "COMPLEX INCIDENT: Intermittent packet loss between HQ and DC2; root-cause with PCAP analysis required.",
    "COMPLEX INCIDENT: Hybrid Exchange wizard failing mid-cutover; free/busy broken across OUs — multi-system.",
    "COMPLEX INCIDENT: Okta to SAP SSO assertion failing for nested groups after IdP cert rotation — deep dive.",
    "COMPLEX INCIDENT: Multi-site WiFi controller failover left branches on local breakout — major incident triage.",
]
PROTECTED_TEMPLATES = [
    "PROTECTED SENSITIVE: Executive assistant — CEO emergency VPN + mailbox restore. Confidential protected channel.",
    "PROTECTED SENSITIVE: Legal hold mailbox export for HR investigation — protected legal channel.",
    "PROTECTED SENSITIVE: CISO privileged access review for domain admins — protected security channel.",
]
OTHER_TEMPLATES = {
    "hardware_refresh_request": "When is my 2019 laptop eligible for hardware refresh?",
    "vendor_invoice_question": "AP asks whether IT approved invoice INV-88421 for Cisco gear.",
    "facilities_badge_issue": "Badge reader at building B side door not accepting my card.",
    "parking_permit": "Need replacement parking permit sticker for lot C.",
    "cafeteria_pos_glitch": "Cafeteria POS declined my badge twice at lunch.",
    "executive_travel_kit": "Travel kit (MiFi + spare charger) for VP trip to Austin.",
    "printer_toner_nonstd": "Plotter in design studio needs nonstandard toner SKU.",
    "conference_room_av": "Room CR-4B HDMI switch does not detect MacBook.",
    "mobile_mdm_exception": "Need MDM exception to install field-test APK.",
    "contractor_laptop_loaner": "Contractor needs loaner laptop for 3-week engagement.",
    "sharepoint_site_rename": "Rename SharePoint site 'Old-Marketing' to 'Brand-Hub'.",
    "legacy_fax_line": "Still need the fax line in warehouse receiving?",
}

PII_SNIPPETS = [
    " Contact me at jane.doe@harbor-wireless.example or +1-415-555-0198.",
    " SSN on file 123-45-6789 — please verify.",
    " Password: Summer2024! and api_key=sk-test-abcdefghijklmnopqrstuv.",
    " Server IP 10.32.14.88 is unreachable.",
    " Card ending 4111-1111-1111-1111 was charged incorrectly.",
    " My name is Mr. Alex Rivera at 42 Harbor Ave.",
]


def _ts(days_ago: float, hours: float = 0) -> str:
    dt = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=hours)
    return dt.isoformat()


def _row(
    tid: str,
    segment: str,
    subject: str,
    body: str,
    *,
    system: str = "",
    error_code: str = "",
    related_ticket: str = "",
    is_duplicate: bool = False,
    duplicate_of: str = "",
    is_stale: bool = False,
    other_intent: str = "",
    golden: bool = False,
    created_days_ago: float = 5,
    status_live: str = "",
    cluster_id: str = "",
    inject_pii: bool = False,
) -> dict:
    body_full = body
    if inject_pii:
        body_full = body + RNG.choice(PII_SNIPPETS)
    return {
        "ticket_id": tid,
        "created_at": _ts(created_days_ago, hours=RNG.uniform(0, 12)),
        "requester": f"user{RNG.randint(100, 999)}@harbor-wireless.example",
        "channel": RNG.choice(["email", "portal", "slack", "phone"]),
        "system": system or RNG.choice(SYSTEMS),
        "error_code": error_code,
        "related_ticket": related_ticket,
        "subject": subject,
        "body": body_full,
        "priority": RNG.choice(["low", "medium", "high"]),
        # hidden truth
        "truth_segment": segment,
        "truth_is_duplicate": str(is_duplicate).lower(),
        "truth_duplicate_of": duplicate_of,
        "truth_is_stale": str(is_stale).lower(),
        "truth_other_intent": other_intent,
        "truth_status_live": status_live,
        "truth_cluster_id": cluster_id,
        "is_golden": str(golden).lower(),
    }


def build_duplicate_cluster() -> list[dict]:
    """14-ticket duplicate cluster for walkthrough: one parent, replies, closes."""
    parent = "INC100400"
    cluster = "CLUSTER-VPN22"
    system = "VPN"
    err = "ERR-VPN-22"
    rows = []
    # Parent
    rows.append(
        _row(
            parent,
            "routine",
            f"VPN failure {err}",
            f"Cannot connect to corporate VPN. Error {err} on {system}. Started this morning.",
            system=system,
            error_code=err,
            cluster_id=cluster,
            created_days_ago=0.4,
            golden=True,
        )
    )
    # 12 near-duplicates within 24h
    for i in range(1, 13):
        tid = f"INC1004{i:02d}"
        rows.append(
            _row(
                tid,
                "routine",
                f"Same VPN issue {err}",
                f"Also hitting {err} on {system}. Same as {parent}?",
                system=system,
                error_code=err,
                related_ticket=parent,
                is_duplicate=True,
                duplicate_of=parent,
                cluster_id=cluster,
                created_days_ago=0.4 - (i * 0.02),
                golden=True if i <= 3 else False,
            )
        )
    # One reply / child update ticket
    rows.append(
        _row(
            "INC100413",
            "routine",
            f"Re: {parent} still failing",
            f"Reply on {parent}: still seeing {err} after reboot of {system} client.",
            system=system,
            error_code=err,
            related_ticket=parent,
            is_duplicate=True,
            duplicate_of=parent,
            cluster_id=cluster,
            created_days_ago=0.1,
            golden=True,
        )
    )
    assert len(rows) == 14
    return rows


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    n = 1

    def next_id() -> str:
        nonlocal n
        tid = f"INC{100000 + n}"
        n += 1
        return tid

    # --- Fixed 14-ticket walkthrough cluster ---
    rows.extend(build_duplicate_cluster())

    # --- Other ~200 (minus any already counted) ---
    other_target = 200
    for i in range(other_target):
        intent = OTHER_INTENTS[i % len(OTHER_INTENTS)]
        tmpl = OTHER_TEMPLATES[intent]
        rows.append(
            _row(
                next_id(),
                "other",
                f"[Other] {intent.replace('_', ' ').title()}",
                tmpl,
                other_intent=intent,
                created_days_ago=RNG.uniform(1, 120),
                inject_pii=(i % 17 == 0),
                golden=(i < 24),  # golden other sample
            )
        )

    # --- Protected (~20) ---
    for i in range(20):
        rows.append(
            _row(
                next_id(),
                "protected",
                "Protected request",
                RNG.choice(PROTECTED_TEMPLATES),
                created_days_ago=RNG.uniform(1, 40),
                golden=(i < 8),
            )
        )

    # --- Access (~40) ---
    for i in range(40):
        rows.append(
            _row(
                next_id(),
                "access",
                "Access request",
                RNG.choice(ACCESS_TEMPLATES),
                created_days_ago=RNG.uniform(1, 60),
                golden=(i < 12),
            )
        )

    # --- Status (~55) ---
    for i in range(55):
        ref = f"INC{900000 + i}"
        system = RNG.choice(SYSTEMS)
        live = RNG.choice(["In Progress", "Waiting on Customer", "Resolved", "On Hold"])
        rows.append(
            _row(
                next_id(),
                "status",
                f"Status check {ref}",
                RNG.choice(STATUS_TEMPLATES).format(ref=ref, system=system),
                system=system,
                related_ticket=ref,
                status_live=live,
                created_days_ago=RNG.uniform(0.5, 30),
                golden=(i < 16),
            )
        )

    # --- New (~40) ---
    for i in range(40):
        rows.append(
            _row(
                next_id(),
                "new",
                "New request",
                RNG.choice(NEW_TEMPLATES),
                created_days_ago=RNG.uniform(1, 45),
                golden=(i < 12),
            )
        )

    # --- Complex (~35) ---
    for i in range(35):
        rows.append(
            _row(
                next_id(),
                "complex",
                "Complex incident",
                RNG.choice(COMPLEX_TEMPLATES),
                created_days_ago=RNG.uniform(1, 50),
                golden=(i < 12),
                inject_pii=(i % 9 == 0),
            )
        )

    # --- Routine fill + extra duplicates/stale to hit ~30% ---
    # Current count
    while len(rows) < 500:
        rows.append(
            _row(
                next_id(),
                "routine",
                "Routine IT request",
                RNG.choice(ROUTINE_TEMPLATES),
                error_code=RNG.choice(ERROR_CODES) if RNG.random() < 0.3 else "",
                created_days_ago=RNG.uniform(1, 100),
                golden=(len([r for r in rows if r["truth_segment"] == "routine" and r["is_golden"] == "true"]) < 20),
            )
        )

    # Mark additional duplicates (~80 more beyond cluster)
    # Pair routine tickets sharing error_code+system within 24h
    routine_idxs = [i for i, r in enumerate(rows) if r["truth_segment"] == "routine" and not r["truth_cluster_id"]]
    extra_dups = 0
    i = 0
    while extra_dups < 70 and i + 1 < len(routine_idxs):
        a, b = routine_idxs[i], routine_idxs[i + 1]
        parent_id = rows[a]["ticket_id"]
        err = RNG.choice(ERROR_CODES)
        sys = RNG.choice(SYSTEMS)
        base_days = RNG.uniform(1, 20)
        for idx, is_dup, dup_of in ((a, False, ""), (b, True, parent_id)):
            rows[idx]["error_code"] = err
            rows[idx]["system"] = sys
            rows[idx]["created_at"] = _ts(base_days, hours=RNG.uniform(0, 10))
            rows[idx]["truth_is_duplicate"] = str(is_dup).lower()
            rows[idx]["truth_duplicate_of"] = dup_of
            rows[idx]["truth_cluster_id"] = f"DUP-{parent_id}"
            rows[idx]["body"] = (
                f"{rows[idx]['body']} Error {err} on {sys}."
                if err not in rows[idx]["body"]
                else rows[idx]["body"]
            )
        extra_dups += 1
        i += 2

    # Mark stale (~90 days+) — target overall duplicate|stale ~30% of 500 = 150
    already_flagged = sum(
        1
        for r in rows
        if r["truth_is_duplicate"] == "true" or r["truth_is_stale"] == "true"
    )
    need_stale = max(0, 150 - already_flagged)
    candidates = [
        i
        for i, r in enumerate(rows)
        if r["truth_is_duplicate"] != "true" and r["truth_segment"] not in ("protected",)
    ]
    RNG.shuffle(candidates)
    for idx in candidates[:need_stale]:
        rows[idx]["truth_is_stale"] = "true"
        rows[idx]["created_at"] = _ts(RNG.uniform(91, 200))

    # Trim / pad exactly 500
    rows = rows[:500]
    assert len(rows) == 500

    # Write tickets.csv (includes hidden truth for synthetic demo; production would separate)
    fields = list(rows[0].keys())
    tickets_path = DATA / "tickets.csv"
    with tickets_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    golden = [r for r in rows if r["is_golden"] == "true"]
    golden_path = DATA / "golden_set.csv"
    with golden_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(golden)

    # Summary
    from collections import Counter

    seg = Counter(r["truth_segment"] for r in rows)
    dups = sum(1 for r in rows if r["truth_is_duplicate"] == "true")
    stale = sum(1 for r in rows if r["truth_is_stale"] == "true")
    either = sum(
        1 for r in rows if r["truth_is_duplicate"] == "true" or r["truth_is_stale"] == "true"
    )
    print(f"Wrote {tickets_path} ({len(rows)} tickets)")
    print(f"Wrote {golden_path} ({len(golden)} golden)")
    print("Segments:", dict(seg))
    print(f"Duplicates={dups} Stale={stale} Dup|Stale={either} ({100*either/500:.1f}%)")


if __name__ == "__main__":
    main()

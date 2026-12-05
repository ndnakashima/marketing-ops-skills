#!/usr/bin/env python3
"""List Sunset Policy: assign subscribers to engagement tiers and write segment files.

Usage: sunset.py subscribers.csv --email COL [--click COL] [--open COL] [--signup COL] [--purchase COL]
       [--visit COL] [--customer COL] [--active 90] [--at-risk 180] [--dormant 365] [--grace 30]
       [--asof YYYY-MM-DD] [--out segments]
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, date, timezone

csv.field_size_limit(10**8)

FORMATS = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ",
           "%m/%d/%Y", "%m/%d/%Y %H:%M", "%m/%d/%Y %H:%M:%S", "%m/%d/%y", "%d/%m/%Y", "%Y/%m/%d", "%b %d, %Y",
           "%d %b %Y", "%B %d, %Y"]
RECENCY = ["active", "cooling", "at_risk", "dormant"]
TIERS = RECENCY + ["never_engaged", "opens_only", "no_dates"]
FIELDS = ["email", "tier", "days_since_engagement", "days_since_open", "customer", "note"]
YES = ("yes", "true", "1", "y", "customer")


def parse(value, bad):
    s = str(value or "").strip()
    if not s:
        return None
    if re.fullmatch(r"\d{10}(\d{3})?", s):
        return datetime.fromtimestamp(int(s[:10]), timezone.utc).date()
    no_tz = re.sub(r"([+-]\d{2}:?\d{2}|Z)$", "", s) if "T" in s else s
    for fmt in FORMATS:
        try:
            return datetime.strptime(s if fmt.endswith("Z") else no_tz, fmt).date()
        except ValueError:
            continue
    bad[s] += 1
    return None


def main():
    p = argparse.ArgumentParser(description="Engagement tiers for a sunset policy")
    p.add_argument("file")
    p.add_argument("--email", required=True)
    for col in ("click", "open", "signup", "purchase", "visit", "customer"):
        p.add_argument("--" + col)
    p.add_argument("--active", type=int, default=90)
    p.add_argument("--at-risk", type=int, default=180)
    p.add_argument("--dormant", type=int, default=365)
    p.add_argument("--grace", type=int, default=30)
    p.add_argument("--asof")
    p.add_argument("--out", default="segments")
    a = p.parse_args()
    if not a.active < a.at_risk < a.dormant:
        sys.exit("Windows must increase: --active < --at-risk < --dormant")
    signals = [c for c in (a.click, a.purchase, a.visit) if c]
    if not (signals or a.open or a.signup):
        sys.exit("Give at least one date column (--click, --purchase, --visit, --open or --signup)")
    today = datetime.strptime(a.asof, "%Y-%m-%d").date() if a.asof else date.today()
    with open(a.file, newline="", encoding="utf-8-sig", errors="replace") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit("No rows")
    for col in [a.email, *signals, *(c for c in (a.open, a.signup, a.customer) if c)]:
        if col not in rows[0]:
            sys.exit(f"Column '{col}' not found. Columns: {list(rows[0].keys())}")

    def recency_tier(days):
        for limit, tier in ((a.active, 0), (a.at_risk, 1), (a.dormant, 2)):
            if days <= limit:
                return tier
        return 3

    # Assign tiers
    bad = Counter()
    out, counts, customers = [], Counter(), Counter()
    for r in rows:
        dates = [d for d in (parse(r.get(c), bad) for c in signals) if d]
        last_real = max(dates) if dates else None
        last_open = parse(r.get(a.open), bad) if a.open else None
        signup = parse(r.get(a.signup), bad) if a.signup else None
        days_real = (today - last_real).days if last_real else None
        days_open = (today - last_open).days if last_open else None
        note = ""
        if last_real:
            level = recency_tier(days_real)
            if days_open is not None and days_open < days_real and level > 0 and recency_tier(days_open) <= level - 1:
                level, note = level - 1, "recent opens moved up one tier"
            tier = RECENCY[level]
        elif last_open:
            tier, note = "opens_only", f"last open {days_open} days ago, no click/purchase/visit"
        elif signup:
            in_grace = (today - signup).days <= a.grace
            tier, note = ("active", "within grace period") if in_grace else ("never_engaged", "")
        else:
            tier = "no_dates"
        is_customer = bool(a.customer) and str(r.get(a.customer, "")).strip().lower() in YES
        if is_customer:
            customers[tier] += 1
        counts[tier] += 1
        out.append({"email": (r.get(a.email) or "").strip().lower(), "tier": tier,
                    "days_since_engagement": "" if days_real is None else days_real,
                    "days_since_open": "" if days_open is None else days_open,
                    "customer": "yes" if is_customer else "", "note": note})

    # Write segments
    os.makedirs(a.out, exist_ok=True)

    def write(name, data):
        with open(os.path.join(a.out, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(data)

    write("all_tiers.csv", out)
    for tier in TIERS:
        if counts[tier]:
            write(f"{tier}.csv", [o for o in out if o["tier"] == tier])
    n = len(out)
    summary = {
        "as_of": today.isoformat(),
        "subscribers": n,
        "windows_days": {"active": a.active, "at_risk_starts": a.at_risk, "dormant_starts": a.dormant, "grace": a.grace},
        "signals_used": {"real": signals, "opens": a.open, "signup": a.signup},
        "tiers": {t: {"count": counts[t], "share": round(counts[t] / n, 4)} for t in TIERS if counts[t]},
        "sunset_candidates": counts["dormant"] + counts["never_engaged"],
        "re_engagement_candidates": counts["at_risk"],
        "customers_by_tier": dict(customers) if a.customer else None,
        "unparsed_dates": dict(bad.most_common(10)),
    }
    if not signals:
        summary["warning"] = "No click, purchase or visit column. Tiers rely on opens or signup only, which Apple MPP makes unreliable."
    with open(os.path.join(a.out, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

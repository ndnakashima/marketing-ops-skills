#!/usr/bin/env python3
"""List Sunset Policy: assign subscribers to engagement tiers and write segment files.

By Naomi D. Nakashima, helpmenaomi.com. Standard library only.

  python3 sunset.py subscribers.csv --email Email [--click C] [--open O] [--signup S]
      [--purchase P] [--visit V] [--customer COL] [--active 90] [--at-risk 180]
      [--dormant 365] [--grace 30] [--asof YYYY-MM-DD] [--out segments]
"""
import argparse, csv, json, os, re, sys
from collections import Counter
from datetime import datetime, date, timezone

csv.field_size_limit(10**8)
FORMATS = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ",
           "%m/%d/%Y", "%m/%d/%Y %H:%M", "%m/%d/%Y %H:%M:%S", "%m/%d/%y", "%d/%m/%Y", "%Y/%m/%d", "%b %d, %Y",
           "%d %b %Y", "%B %d, %Y"]
TIERS = ["active", "cooling", "at_risk", "dormant", "never_engaged", "opens_only", "no_dates"]


def parse(v, bad):
    s = str(v or "").strip()
    if not s:
        return None
    if re.fullmatch(r"\d{10}(\d{3})?", s):  # unix seconds or ms
        return datetime.fromtimestamp(int(s[:10]), timezone.utc).date()
    s2 = re.sub(r"([+-]\d{2}:?\d{2}|Z)$", "", s) if "T" in s else s
    for f in FORMATS:
        try:
            return datetime.strptime(s2 if f[-1] != "Z" else s, f).date()
        except ValueError:
            continue
    bad[s] += 1
    return None


def main():
    p = argparse.ArgumentParser(description="Engagement tiers for a sunset policy")
    p.add_argument("file")
    p.add_argument("--email", required=True)
    for f in ("click", "open", "signup", "purchase", "visit", "customer"):
        p.add_argument("--" + f)
    p.add_argument("--active", type=int, default=90)
    p.add_argument("--at-risk", type=int, default=180)
    p.add_argument("--dormant", type=int, default=365)
    p.add_argument("--grace", type=int, default=30)
    p.add_argument("--asof")
    p.add_argument("--out", default="segments")
    a = p.parse_args()
    if not (a.active < a.at_risk < a.dormant):
        sys.exit("Windows must increase: --active < --at-risk < --dormant")
    signals = [c for c in (a.click, a.purchase, a.visit) if c]
    if not (signals or a.open or a.signup):
        sys.exit("Give at least one date column (--click, --purchase, --visit, --open or --signup)")
    today = datetime.strptime(a.asof, "%Y-%m-%d").date() if a.asof else date.today()
    with open(a.file, newline="", encoding="utf-8-sig", errors="replace") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit("No rows")
    for c in [a.email] + signals + [x for x in (a.open, a.signup, a.customer) if x]:
        if c not in rows[0]:
            sys.exit(f"Column '{c}' not found. Columns: {list(rows[0].keys())}")

    bad = Counter()
    def tier_for(days):
        if days <= a.active: return "active"
        if days <= a.at_risk: return "cooling"
        if days <= a.dormant: return "at_risk"
        return "dormant"
    order = ["active", "cooling", "at_risk", "dormant"]
    out, counts, cust_counts = [], Counter(), Counter()
    for r in rows:
        real = [d for d in (parse(r.get(c), bad) for c in signals) if d]
        last_real = max(real) if real else None
        last_open = parse(r.get(a.open), bad) if a.open else None
        signup = parse(r.get(a.signup), bad) if a.signup else None
        days_real = (today - last_real).days if last_real else None
        days_open = (today - last_open).days if last_open else None
        note = ""
        if last_real:
            t = tier_for(days_real)
            if days_open is not None and days_open < days_real and order.index(t) > 0:
                better = order[order.index(t) - 1]
                if order.index(tier_for(days_open)) <= order.index(better):
                    t, note = better, "recent opens moved up one tier"
        elif last_open:
            t, note = "opens_only", f"last open {days_open} days ago, no click/purchase/visit"
        elif signup:
            t = "active" if (today - signup).days <= a.grace else "never_engaged"
            note = "within grace period" if t == "active" else ""
        else:
            t = "no_dates"
        is_cust = bool(a.customer) and str(r.get(a.customer, "")).strip().lower() in ("yes", "true", "1", "y", "customer")
        if is_cust:
            cust_counts[t] += 1
        counts[t] += 1
        out.append({"email": (r.get(a.email) or "").strip().lower(), "tier": t,
                    "days_since_engagement": days_real if days_real is not None else "",
                    "days_since_open": days_open if days_open is not None else "",
                    "customer": "yes" if is_cust else "", "note": note})

    os.makedirs(a.out, exist_ok=True)
    fields = ["email", "tier", "days_since_engagement", "days_since_open", "customer", "note"]
    def write(name, data):
        with open(os.path.join(a.out, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(data)
    write("all_tiers.csv", out)
    for t in TIERS:
        sel = [o for o in out if o["tier"] == t]
        if sel:
            write(f"{t}.csv", sel)
    n = len(out)
    summary = {
        "as_of": today.isoformat(), "subscribers": n,
        "windows_days": {"active": a.active, "at_risk_starts": a.at_risk, "dormant_starts": a.dormant, "grace": a.grace},
        "signals_used": {"real": signals, "opens": a.open, "signup": a.signup},
        "tiers": {t: {"count": counts[t], "share": round(counts[t] / n, 4)} for t in TIERS if counts[t]},
        "sunset_candidates": counts["dormant"] + counts["never_engaged"],
        "re_engagement_candidates": counts["at_risk"],
        "customers_by_tier": dict(cust_counts) if a.customer else None,
        "unparsed_dates": dict(bad.most_common(10)),
    }
    if not signals:
        summary["warning"] = "No click, purchase or visit column. Tiers rely on opens or signup only, which Apple MPP makes unreliable."
    with open(os.path.join(a.out, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

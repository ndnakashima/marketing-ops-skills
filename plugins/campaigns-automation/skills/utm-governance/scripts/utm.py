#!/usr/bin/env python3
"""UTM Governance: build tagged links and audit source/medium exports.

Usage: utm.py build links.csv [--out tagged.csv] [--allowed-mediums email,cpc,...]
       utm.py audit export.csv (--source COL --medium COL | --source-medium COL) [--sessions COL] [--campaign COL]
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

csv.field_size_limit(10**8)

GA4_MEDIUM = [
    (r"^(email|e-mail|e_mail|e mail)$", "Email"),
    (r"^(.*cp.*|ppc|retargeting|paid.*)$", "Paid (Search/Social/Shopping/Video/Other, by source)"),
    (r"^(display|banner|expandable|interstitial|cpm)$", "Display"),
    (r"^(social|social-network|social-media|sm|social network|social media)$", "Organic Social"),
    (r"^organic$", "Organic Search"),
    (r"^(referral|app|link)$", "Referral"),
    (r"^affiliate$", "Affiliates"),
    (r"^audio$", "Audio"),
    (r"^sms$", "SMS"),
    (r"(push$|mobile|notification)", "Mobile Push Notifications"),
    (r"video", "Organic Video"),
    (r"^\((none|not set)\)$", "Direct / not set"),
]
SUGGEST = {"newsletter": "email", "e-blast": "email", "eblast": "email", "edm": "email", "mail": "email",
           "emailmarketing": "email", "hubspot": "email", "klaviyo": "email", "mailchimp": "email",
           "linkedin": "social (or paid-social with a paid placement)", "facebook": "social (or paid-social)",
           "instagram": "social (or paid-social)", "twitter": "social", "x": "social", "post": "social",
           "ads": "cpc", "ad": "cpc", "adwords": "cpc", "google_ads": "cpc", "sem": "cpc", "search": "cpc",
           "partner": "referral", "partners": "referral", "qr": "referral", "print": "referral", "event": "referral",
           "webinar": "referral", "podcast": "audio", "text": "sms", "banner_ad": "display", "programmatic": "display"}
SOURCE_ALIASES = {"lnkd.in": "linkedin", "linkedin.com": "linkedin", "lnkd": "linkedin", "li": "linkedin",
                  "fb": "facebook", "facebook.com": "facebook", "m.facebook.com": "facebook", "l.facebook.com": "facebook",
                  "ig": "instagram", "instagram.com": "instagram", "t.co": "twitter", "twitter.com": "twitter", "x.com": "twitter",
                  "google.com": "google", "googleads": "google", "adwords": "google", "bing.com": "bing", "yt": "youtube",
                  "youtube.com": "youtube", "m.youtube.com": "youtube"}
PII = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def ga4_channel(medium):
    medium = (medium or "").strip().lower()
    return next((channel for rx, channel in GA4_MEDIUM if re.search(rx, medium)), None)


def clean(value):
    return re.sub(r"\s+", "-", (value or "").strip().lower())


def build(a):
    allowed = [m.strip() for m in a.allowed_mediums.split(",")] if a.allowed_mediums else None
    with open(a.file, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    out, warns = [], []
    for i, r in enumerate(rows, start=2):
        url = (r.get("url") or "").strip()
        if not url:
            warns.append(f"row {i}: no url")
            continue
        params = {k: clean(r.get(k)) for k in ("source", "medium", "campaign", "content", "term")}
        for k in ("source", "medium", "campaign"):
            if not params[k]:
                warns.append(f"row {i}: missing {k}")
        medium = params["medium"]
        if medium and allowed and medium not in allowed:
            warns.append(f"row {i}: medium '{medium}' not in allowed list")
        if medium and not ga4_channel(medium):
            warns.append(f"row {i}: medium '{medium}' won't map to a GA4 default channel (Unassigned)")
        if any(PII.search(v) for v in params.values()):
            warns.append(f"row {i}: looks like an email address in a UTM value; remove it")
        parts = urlsplit(url)
        query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
        query += [("utm_" + k, v) for k, v in params.items() if v]
        tagged = urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query, safe="-_.~"), parts.fragment))
        out.append({**r, "tagged_url": tagged})
    fields = (list(rows[0].keys()) if rows else []) + ["tagged_url"]
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(f"Wrote {len(out)} tagged links to {a.out}")
    for msg in warns:
        print("WARN", msg)


def num(value):
    try:
        return float(str(value).replace(",", "")) if value not in (None, "") else 1.0
    except ValueError:
        return 1.0


def audit(a):
    with open(a.file, newline="", encoding="utf-8-sig") as fh:
        lines = [l for l in fh.read().splitlines() if l.strip() and not l.startswith("#")]
    rows = list(csv.DictReader(lines))
    if not rows:
        sys.exit("No rows found")
    cols = list(rows[0].keys())
    for name in (a.source, a.medium, a.source_medium, a.sessions, a.campaign):
        if name and name not in cols:
            sys.exit(f"Column '{name}' not found. Columns: {cols}")
    if not ((a.source and a.medium) or a.source_medium):
        sys.exit("Give --source and --medium, or --source-medium")

    data = []
    for r in rows:
        if a.source_medium:
            src, _, med = (r.get(a.source_medium) or "").partition(" / ")
        else:
            src, med = r.get(a.source) or "", r.get(a.medium) or ""
        data.append({"source": src, "medium": med,
                     "campaign": r.get(a.campaign, "") if a.campaign else "",
                     "sessions": num(r.get(a.sessions)) if a.sessions else 1.0})
    total = sum(d["sessions"] for d in data) or 1
    unit = "sessions" if a.sessions else "rows"
    report = {"total_" + unit: total}

    # Case and spacing splits
    splits = {}
    for field in ("source", "medium", "campaign"):
        groups = defaultdict(Counter)
        for d in data:
            if d[field]:
                groups[clean(d[field])][d[field]] += d["sessions"]
        splits[field] = sorted(({"normalized": k, "variants": dict(v), unit: sum(v.values())}
                                for k, v in groups.items() if len(v) > 1), key=lambda x: -x[unit])
    report["case_or_spacing_splits"] = splits

    # Mediums GA4 can't map
    unmapped = Counter()
    for d in data:
        if d["medium"] and not ga4_channel(d["medium"]):
            unmapped[d["medium"]] += d["sessions"]
    report["mediums_landing_in_unassigned"] = [
        {"medium": m, unit: s, "share": round(s / total, 4),
         "suggest": SUGGEST.get(clean(m).replace("-", "_"), SUGGEST.get(clean(m), "pick from the allowed list"))}
        for m, s in unmapped.most_common()]

    # Near-duplicate sources
    sources = Counter()
    for d in data:
        if d["source"]:
            sources[clean(d["source"])] += d["sessions"]
    canon = defaultdict(list)
    for src, n in sources.items():
        base = SOURCE_ALIASES.get(src, re.sub(r"^(www\.|m\.|l\.)", "", src))
        base = re.sub(r"\.(com|net|org|io|co)$", "", base)
        base = re.sub(r"[_-](ads?|paid|organic|social)$", "", base)
        canon[base].append((src, n))
    keys = sorted(canon, key=lambda k: -sum(n for _, n in canon[k]))
    for i, x in enumerate(keys):
        if x not in canon:
            continue
        for y in keys[i + 1:]:
            if y in canon and len(x) > 3 and SequenceMatcher(None, x, y).ratio() > 0.85:
                canon[x] += canon.pop(y)
    near = [{"canonical": k, "variants": dict(v), unit: sum(n for _, n in v)} for k, v in canon.items() if len(v) > 1]
    report["near_duplicate_sources"] = sorted(near, key=lambda x: -x[unit])

    # Personal data
    report["possible_personal_data"] = sorted({v for d in data for v in (d["source"], d["medium"], d["campaign"])
                                               if v and PII.search(v)})[:20]

    affected = sum(d["sessions"] for d in data if (d["medium"] and not ga4_channel(d["medium"]))
                   or any(d[f] and d[f] != clean(d[f]) for f in ("source", "medium")))
    report["share_of_" + unit + "_affected"] = round(affected / total, 4)
    print(json.dumps(report, indent=2, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="UTM build and audit")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("file")
    b.add_argument("--out", default="tagged.csv")
    b.add_argument("--allowed-mediums")
    u = sub.add_parser("audit")
    u.add_argument("file")
    for flag in ("source", "medium", "source-medium", "sessions", "campaign"):
        u.add_argument("--" + flag)
    a = p.parse_args()
    if a.cmd == "build":
        build(a)
    else:
        audit(a)


if __name__ == "__main__":
    main()

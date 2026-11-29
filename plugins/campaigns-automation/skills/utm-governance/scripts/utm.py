#!/usr/bin/env python3
"""UTM Governance: build tagged links and audit source/medium exports.

By Naomi D. Nakashima, helpmenaomi.com. Standard library only.

  python3 utm.py build links.csv --out tagged.csv [--allowed-mediums email,cpc,...]
  python3 utm.py audit export.csv --source COL --medium COL [--sessions COL] [--campaign COL]
  python3 utm.py audit export.csv --source-medium "Session source / medium" [--sessions COL]
"""
import argparse, csv, json, re, sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

csv.field_size_limit(10**8)

# Mediums GA4's default channel group recognizes (simplified; see references/ga4-channels.md)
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
    m = (medium or "").strip().lower()
    for rx, ch in GA4_MEDIUM:
        if re.search(rx, m):
            return ch
    return None


def clean(v):
    v = (v or "").strip().lower()
    return re.sub(r"[\s]+", "-", v)


def build(a):
    allowed = [x.strip() for x in a.allowed_mediums.split(",")] if a.allowed_mediums else None
    rows = list(csv.DictReader(open(a.file, newline="", encoding="utf-8-sig")))
    out, warns = [], []
    for i, r in enumerate(rows, start=2):
        url = (r.get("url") or "").strip()
        if not url:
            warns.append(f"row {i}: no url"); continue
        p = {k: clean(r.get(k)) for k in ("source", "medium", "campaign", "content", "term")}
        for k in ("source", "medium", "campaign"):
            if not p[k]:
                warns.append(f"row {i}: missing {k}")
        if p["medium"] and allowed and p["medium"] not in allowed:
            warns.append(f"row {i}: medium '{p['medium']}' not in allowed list")
        if p["medium"] and not ga4_channel(p["medium"]):
            warns.append(f"row {i}: medium '{p['medium']}' won't map to a GA4 default channel (Unassigned)")
        if any(PII.search(v) for v in p.values()):
            warns.append(f"row {i}: looks like an email address in a UTM value; remove it")
        s = urlsplit(url)
        q = [(k, v) for k, v in parse_qsl(s.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
        q += [("utm_" + k, v) for k, v in p.items() if v]
        tagged = urlunsplit((s.scheme, s.netloc, s.path, urlencode(q, safe="-_.~"), s.fragment))
        out.append({**r, "tagged_url": tagged})
    fields = list(rows[0].keys()) + ["tagged_url"] if rows else ["tagged_url"]
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(out)
    print(f"Wrote {len(out)} tagged links to {a.out}")
    for wmsg in warns:
        print("WARN", wmsg)


def num(v):
    try:
        return float(str(v).replace(",", "")) if v not in (None, "") else 1.0
    except ValueError:
        return 1.0


def audit(a):
    fh = open(a.file, newline="", encoding="utf-8-sig")
    lines = fh.read().splitlines()
    # GA4 CSV exports start with '#' comment lines
    lines = [l for l in lines if not l.startswith("#") and l.strip()]
    rows = list(csv.DictReader(lines))
    if not rows:
        sys.exit("No rows found")
    cols = rows[0].keys()
    def col(name):
        if name and name not in cols:
            sys.exit(f"Column '{name}' not found. Columns: {list(cols)}")
        return name
    S, M, SM, SE, CA = col(a.source), col(a.medium), col(a.source_medium), col(a.sessions), col(a.campaign)
    if not ((S and M) or SM):
        sys.exit("Give --source and --medium, or --source-medium")
    data = []
    for r in rows:
        if SM:
            parts = (r.get(SM) or "").split(" / ", 1)
            src, med = parts[0], (parts[1] if len(parts) > 1 else "")
        else:
            src, med = r.get(S) or "", r.get(M) or ""
        data.append({"source": src, "medium": med, "campaign": r.get(CA, "") if CA else "", "sessions": num(r.get(SE)) if SE else 1.0})
    total = sum(d["sessions"] for d in data) or 1
    unit = "sessions" if SE else "rows"
    report = {"total_" + unit: total}

    # 1. case/spacing splits
    splits = {}
    for field in ("source", "medium", "campaign"):
        g = defaultdict(Counter)
        for d in data:
            if d[field]:
                g[clean(d[field])][d[field]] += d["sessions"]
        splits[field] = [{"normalized": k, "variants": dict(v), unit: sum(v.values())} for k, v in g.items() if len(v) > 1]
        splits[field].sort(key=lambda x: -x[unit])
    report["case_or_spacing_splits"] = splits

    # 2. unmappable mediums
    um = Counter()
    for d in data:
        if d["medium"] and not ga4_channel(d["medium"]):
            um[d["medium"]] += d["sessions"]
    report["mediums_landing_in_unassigned"] = [
        {"medium": m, unit: s, "share": round(s / total, 4), "suggest": SUGGEST.get(clean(m).replace("-", "_"), SUGGEST.get(clean(m), "pick from the allowed list"))}
        for m, s in um.most_common()]

    # 3. near-duplicate sources
    srcs = Counter()
    for d in data:
        if d["source"]:
            srcs[clean(d["source"])] += d["sessions"]
    canon = defaultdict(list)
    for s_, n in srcs.items():
        base = SOURCE_ALIASES.get(s_, re.sub(r"^(www\.|m\.|l\.)", "", s_))
        base = re.sub(r"\.(com|net|org|io|co)$", "", base)
        base = re.sub(r"[_-](ads?|paid|organic|social)$", "", base)
        canon[base].append((s_, n))
    keys = sorted(canon, key=lambda k: -sum(n for _, n in canon[k]))
    for i, x in enumerate(keys):
        if x not in canon:
            continue
        for y in keys[i + 1:]:
            if y in canon and len(x) > 3 and SequenceMatcher(None, x, y).ratio() > 0.85:
                canon[x] += canon.pop(y)
    near = [{"canonical": k, "variants": dict(v), unit: sum(n for _, n in v)} for k, v in canon.items() if len(v) > 1]
    report["near_duplicate_sources"] = sorted(near, key=lambda x: -x[unit])

    # 4. PII
    report["possible_personal_data"] = sorted({v for d in data for v in (d["source"], d["medium"], d["campaign"]) if v and PII.search(v)})[:20]

    affected = sum(d["sessions"] for d in data if (d["medium"] and not ga4_channel(d["medium"]))
                   or any(d[f] and d[f] != clean(d[f]) for f in ("source", "medium")))
    report["share_of_" + unit + "_affected"] = round(affected / total, 4)
    print(json.dumps(report, indent=2, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="UTM build and audit")
    sp = p.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build"); b.add_argument("file"); b.add_argument("--out", default="tagged.csv"); b.add_argument("--allowed-mediums")
    u = sp.add_parser("audit"); u.add_argument("file")
    for f in ("source", "medium", "source-medium", "sessions", "campaign"):
        u.add_argument("--" + f)
    a = p.parse_args()
    build(a) if a.cmd == "build" else audit(a)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""CRM Export Cleanup: dedupe and standardize a contact CSV, logging every change.

Usage: clean_contacts.py contacts.csv --email Email [--first COL] [--last COL] [--company COL]
       [--title COL] [--country COL] [--state COL] [--phone COL] [--date COL] [--out DIR]
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

csv.field_size_limit(10**8)

EMAIL_RE = re.compile(r"^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*\.[a-z]{2,}$")
ROLE = {"info", "sales", "admin", "support", "contact", "hello", "office", "marketing", "help", "team", "billing",
        "accounts", "accounting", "hr", "jobs", "careers", "noreply", "no-reply", "donotreply", "webmaster", "service",
        "enquiries", "inquiries", "media", "press", "legal", "privacy", "abuse", "postmaster", "orders", "customerservice"}
DISPOSABLE = {"mailinator.com", "guerrillamail.com", "10minutemail.com", "tempmail.com", "temp-mail.org", "yopmail.com",
              "trashmail.com", "sharklasers.com", "getnada.com", "dispostable.com", "maildrop.cc", "throwawaymail.com",
              "fakeinbox.com", "mintemail.com", "mohmal.com", "emailondeck.com", "tempinbox.com", "spamgourmet.com",
              "mailnesia.com", "burnermail.io", "33mail.com", "inboxkitten.com", "tempr.email", "discard.email"}
TYPOS = {"gmial.com": "gmail.com", "gmai.com": "gmail.com", "gmail.co": "gmail.com", "gamil.com": "gmail.com",
         "gnail.com": "gmail.com", "hotmial.com": "hotmail.com", "hotmail.co": "hotmail.com", "yaho.com": "yahoo.com",
         "yahoo.co": "yahoo.com", "outlok.com": "outlook.com", "iclod.com": "icloud.com"}

COUNTRIES = {
 "US": ("United States", ["usa", "u.s.", "u.s.a.", "united states of america", "america", "us"]),
 "CA": ("Canada", ["can"]), "MX": ("Mexico", ["méxico"]), "GB": ("United Kingdom", ["uk", "u.k.", "great britain", "england", "scotland", "wales", "northern ireland", "britain", "gbr"]),
 "IE": ("Ireland", ["eire", "republic of ireland"]), "DE": ("Germany", ["deutschland", "deu"]), "FR": ("France", ["fra"]),
 "ES": ("Spain", ["españa", "espana"]), "IT": ("Italy", ["italia"]), "NL": ("Netherlands", ["the netherlands", "holland", "nederland"]),
 "BE": ("Belgium", []), "CH": ("Switzerland", ["schweiz", "suisse"]), "AT": ("Austria", ["österreich"]), "SE": ("Sweden", ["sverige"]),
 "NO": ("Norway", ["norge"]), "DK": ("Denmark", ["danmark"]), "FI": ("Finland", ["suomi"]), "PL": ("Poland", ["polska"]),
 "PT": ("Portugal", []), "CZ": ("Czechia", ["czech republic"]), "GR": ("Greece", []), "IL": ("Israel", []),
 "AE": ("United Arab Emirates", ["uae", "u.a.e."]), "SA": ("Saudi Arabia", ["ksa"]), "TR": ("Turkey", ["türkiye", "turkiye"]),
 "IN": ("India", ["ind"]), "CN": ("China", ["prc", "people's republic of china"]), "JP": ("Japan", ["jpn"]),
 "KR": ("South Korea", ["korea", "republic of korea", "korea, republic of"]), "SG": ("Singapore", []), "HK": ("Hong Kong", []),
 "TW": ("Taiwan", []), "PH": ("Philippines", []), "MY": ("Malaysia", []), "ID": ("Indonesia", []), "TH": ("Thailand", []),
 "VN": ("Vietnam", ["viet nam"]), "AU": ("Australia", ["aus"]), "NZ": ("New Zealand", ["nz"]), "BR": ("Brazil", ["brasil"]),
 "AR": ("Argentina", []), "CL": ("Chile", []), "CO": ("Colombia", []), "PE": ("Peru", []), "ZA": ("South Africa", ["rsa"]),
 "NG": ("Nigeria", []), "KE": ("Kenya", []), "EG": ("Egypt", []), "PK": ("Pakistan", []), "RO": ("Romania", []), "HU": ("Hungary", []),
 "UA": ("Ukraine", []), "LU": ("Luxembourg", []), "IS": ("Iceland", []), "CR": ("Costa Rica", []), "PR": ("Puerto Rico", []),
}
US_STATES = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
 "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii",
 "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
 "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
 "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
 "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
 "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
 "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
 "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming"}
CA_PROV = {"AB": "Alberta", "BC": "British Columbia", "MB": "Manitoba", "NB": "New Brunswick", "NL": "Newfoundland and Labrador",
 "NS": "Nova Scotia", "NT": "Northwest Territories", "NU": "Nunavut", "ON": "Ontario", "PE": "Prince Edward Island",
 "QC": "Quebec", "SK": "Saskatchewan", "YT": "Yukon"}

SENIORITY = [("C-level", r"\b(chief|ceo|cfo|cmo|coo|cto|cio|cro|ciso|cpo|founder|co-founder|owner|president)\b"),
             ("VP", r"\b(vp|svp|evp|avp|vice president|head of)\b"),
             ("Director", r"\b(director|dir\.)\b"),
             ("Manager", r"\b(manager|mgr|lead|supervisor|team lead)\b"),
             ("Individual contributor", r"\b(specialist|analyst|coordinator|associate|administrator|admin|engineer|developer|consultant|representative|rep|executive|designer|strategist|assistant|intern)\b")]
FUNCTION = [("Marketing", r"marketing|demand gen|growth|brand|content|seo|cmo|communications|pr\b|social|lifecycle|email"),
            ("Sales", r"\bsales|account exec|business development|\bbdr\b|\bsdr\b|\bae\b|revenue|cro\b|account manager"),
            ("Ops", r"\bops\b|operations|revops|coo\b"),
            ("IT", r"\bit\b|information technology|cio\b|cto\b|engineer|developer|ciso|security|systems|data"),
            ("Finance", r"financ|cfo\b|accounting|controller|treasur"),
            ("HR", r"\bhr\b|human resources|people|talent|recruit"),
            ("Product", r"product|cpo\b|ux|design"),
            ("Customer success", r"customer success|support|service|cx\b"),
            ("Executive", r"\bceo\b|founder|owner|president|general manager")]


COLUMN_ARGS = ("email", "first", "last", "company", "title", "country", "state", "phone", "date")


def key(value):
    return " ".join(value.lower().replace(".", "").split())


def build_lookup(table):
    lookup = {}
    for code, (name, aliases) in table.items():
        for alias in [code, name, *aliases]:
            lookup[key(alias)] = (code, name)
    return lookup


COUNTRY_LOOKUP = build_lookup(COUNTRIES)
STATE_LOOKUP = build_lookup({code: (name, []) for code, name in {**US_STATES, **CA_PROV}.items()})


def norm_name(value):
    value = " ".join(value.split())
    if value and (value.isupper() or value.islower()):
        value = " ".join(w.lower() if re.fullmatch(r"de|da|del|la|van|von|der|di|le", w, re.I) else w[:1].upper() + w[1:].lower()
                         for w in value.split(" "))
        value = re.sub(r"\b(Mc|O')([a-z])", lambda m: m.group(1) + m.group(2).upper(), value)
        value = re.sub(r"-([a-z])", lambda m: "-" + m.group(1).upper(), value)
    return value


def classify_email(email):
    if not email:
        return "missing"
    if not EMAIL_RE.match(email):
        return "malformed"
    local, domain = email.rsplit("@", 1)
    if domain in DISPOSABLE:
        return "disposable"
    if local.split("+")[0] in ROLE:
        return "role-based"
    return "valid"


def first_match(patterns, text):
    return next((label for label, rx in patterns if re.search(rx, text)), "") if text else ""


def filled(value):
    return bool(str(value or "").strip())


def main():
    p = argparse.ArgumentParser(description="Clean a CRM contact export")
    p.add_argument("file")
    p.add_argument("--out", default="cleaned")
    for col in COLUMN_ARGS:
        p.add_argument("--" + col, help=f"column name for {col}")
    p.add_argument("--key", choices=["email", "email+company"], default="email")
    p.add_argument("--winner", choices=["complete", "first", "recent"], default="complete")
    p.add_argument("--country-format", choices=["name", "code"], default="name")
    p.add_argument("--fix-typos", action="store_true", help="correct common free-mail domain typos (gmial.com etc.)")
    a = p.parse_args()
    if not a.email:
        sys.exit("--email column is required")
    if a.winner == "recent" and not a.date:
        sys.exit("--winner recent needs --date")

    with open(a.file, newline="", encoding="utf-8-sig", errors="replace") as fh:
        try:
            dialect = csv.Sniffer().sniff(fh.read(4096), delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        fh.seek(0)
        rows = list(csv.DictReader(fh, dialect=dialect))
    if not rows:
        sys.exit("No rows found")
    cols = list(rows[0].keys())
    for col in COLUMN_ARGS:
        name = getattr(a, col)
        if name and name not in cols:
            sys.exit(f"Column '{name}' not found. Columns: {cols}")

    log, review = [], []
    rules = Counter()
    unknown = defaultdict(Counter)

    def change(row, col, old, new, rule):
        if old != new:
            log.append({"row": row, "column": col, "old": old, "new": new, "rule": rule})
            rules[rule] += 1

    # Standardize each row
    for sheet_row, r in enumerate(rows, start=2):
        r["_row"] = sheet_row
        for col in cols:
            if isinstance(r.get(col), str) and r[col] != r[col].strip():
                change(sheet_row, col, r[col], r[col].strip(), "trim whitespace")
                r[col] = r[col].strip()

        email = re.sub(r"^mailto:", "", (r.get(a.email) or "").strip().lower().strip("<>.,;'\""))
        rule = "normalize email"
        if "@" in email:
            local, domain = email.rsplit("@", 1)
            if domain in TYPOS:
                if a.fix_typos:
                    email, rule = f"{local}@{TYPOS[domain]}", "fix email domain typo"
                else:
                    unknown["possible_email_typo"][domain] += 1
        change(sheet_row, a.email, r.get(a.email) or "", email, rule)
        r[a.email] = email
        r["email_status"] = classify_email(email)

        for col in (a.first, a.last):
            if col:
                name = norm_name(r.get(col) or "")
                change(sheet_row, col, r.get(col) or "", name, "fix name casing")
                r[col] = name
        if a.country and r.get(a.country):
            hit = COUNTRY_LOOKUP.get(key(r[a.country]))
            if hit:
                value = hit[1] if a.country_format == "name" else hit[0]
                change(sheet_row, a.country, r[a.country], value, "standardize country")
                r[a.country] = value
            else:
                unknown["country"][r[a.country]] += 1
        if a.state and r.get(a.state):
            hit = STATE_LOOKUP.get(key(r[a.state]))
            if hit:
                change(sheet_row, a.state, r[a.state], hit[1], "standardize state/province")
                r[a.state] = hit[1]
            else:
                unknown["state"][r[a.state]] += 1
        if a.phone:
            r["phone_digits"] = re.sub(r"\D", "", r.get(a.phone) or "")
        if a.title:
            title = (r.get(a.title) or "").lower()
            r["title_seniority"] = first_match(SENIORITY, title)
            r["title_function"] = first_match(FUNCTION, title)

    # Merge duplicates
    keep, groups = [], defaultdict(list)
    for r in rows:
        if r["email_status"] in ("missing", "malformed"):
            review.append({**r, "review_reason": f"email {r['email_status']}"})
            continue
        group = r[a.email]
        if a.key == "email+company" and a.company:
            group += "|" + (r.get(a.company) or "").lower()
        groups[group].append(r)
    merged = 0
    for group in groups.values():
        if a.winner == "complete":
            group.sort(key=lambda r: -sum(filled(r.get(c)) for c in cols))
        elif a.winner == "recent":
            group.sort(key=lambda r: r.get(a.date) or "", reverse=True)
        winner = group[0]
        for loser in group[1:]:
            for col in cols:
                if not filled(winner.get(col)) and filled(loser.get(col)):
                    change(winner["_row"], col, "", loser[col], f"filled from duplicate row {loser['_row']}")
                    winner[col] = loser[col]
            review.append({**loser, "review_reason": f"duplicate of row {winner['_row']} (merged)"})
            merged += 1
        keep.append(winner)
    keep.sort(key=lambda r: r["_row"])

    # Write outputs
    os.makedirs(a.out, exist_ok=True)

    def write(name, data, fields):
        with open(os.path.join(a.out, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(data)

    extra = ["email_status"] + (["phone_digits"] if a.phone else []) + (["title_seniority", "title_function"] if a.title else [])
    write("import_ready.csv", keep, cols + extra)
    write("needs_review.csv", review, ["_row", "review_reason"] + cols + ["email_status"])
    write("change_log.csv", log, ["row", "column", "old", "new", "rule"])
    summary = {
        "rows_in": len(rows),
        "rows_out": len(keep),
        "duplicates_merged": merged,
        "rows_to_review": len(review),
        "email_status": dict(Counter(r["email_status"] for r in rows)),
        "changes_by_rule": dict(rules.most_common()),
        "unrecognized_values": {k: dict(v.most_common(15)) for k, v in unknown.items()},
        "title_seniority": dict(Counter(r["title_seniority"] or "(unmapped)" for r in keep)) if a.title else {},
        "title_function": dict(Counter(r["title_function"] or "(unmapped)" for r in keep)) if a.title else {},
    }
    with open(os.path.join(a.out, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

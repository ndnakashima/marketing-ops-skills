#!/usr/bin/env python3
"""Lead Scoring Model Builder: find predictors and back-test a scoring model.

Usage: score.py analyze leads.csv --outcome COL [--positive yes] [--columns "A,B,C"] [--min-n 20] [--bands 4]
       score.py backtest leads.csv --model model.json --outcome COL [--positive yes] [--out scored.csv]
"""
import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict

csv.field_size_limit(10**8)


def load(path):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit("No rows found")
    return rows


def positives(arg):
    return {p.strip().lower() for p in arg.split(",")}


def is_pos(value, pos):
    return str(value or "").strip().lower() in pos


def to_num(value):
    try:
        return float(str(value).replace(",", "").replace("$", "").strip())
    except (ValueError, TypeError):
        return None


def bander(cuts):
    def band(value):
        x = to_num(value)
        if x is None:
            return "(blank)"
        lo = None
        for cut in cuts:
            if x < cut:
                return f"< {cut:g}" if lo is None else f"{lo:g} to < {cut:g}"
            lo = cut
        return f">= {cuts[-1]:g}" if cuts else "all"
    return band


def category(value):
    return str(value).strip().lower() or "(blank)"


def points(lift):
    if lift <= 0:
        return -25
    if 0.8 <= lift <= 1.25:
        return 0
    return max(-25, min(25, round(10 * math.log2(lift))))


def analyze(a):
    rows = load(a.file)
    if a.outcome not in rows[0]:
        sys.exit(f"Outcome column '{a.outcome}' not found")
    pos = positives(a.positive)
    y = [is_pos(r.get(a.outcome), pos) for r in rows]
    n, k = len(rows), sum(y)
    base = k / n if n else 0
    print(f"Leads: {n}  Positive outcomes: {k}  Baseline conversion: {base:.2%}")
    if k < 30:
        print("WARNING: fewer than 30 positive outcomes. Treat results as directional.")
    cols = [c.strip() for c in a.columns.split(",")] if a.columns else [c for c in rows[0] if c != a.outcome]

    out = []
    for col in cols:
        if col not in rows[0]:
            print(f"skip: column '{col}' not found")
            continue
        vals = [r.get(col, "") for r in rows]
        nums = [to_num(v) for v in vals if str(v).strip()]
        known = [x for x in nums if x is not None]
        numeric = bool(nums) and len(known) / len(nums) > 0.9 and len(set(known)) > 6
        if not numeric and len({str(v).strip().lower() for v in vals}) > max(50, n // 10):
            print(f"skip: '{col}' has too many distinct values to score directly. Derive a feature first "
                  f"(e.g. email -> personal vs work domain, title -> seniority).")
            continue
        if numeric:
            xs = sorted(known)
            key = bander(sorted({xs[int(len(xs) * i / a.bands)] for i in range(1, a.bands)}))
        else:
            key = category
        groups = defaultdict(lambda: [0, 0])
        for v, converted in zip(vals, y):
            g = groups[key(v)]
            g[0] += 1
            g[1] += converted
        for val, (count, conv) in groups.items():
            rate = conv / count if count else 0
            lift = rate / base if base else 0
            enough = count >= a.min_n
            out.append({"column": col, "value": val, "leads": count, "conversions": conv, "conv_rate": round(rate, 4),
                        "lift": round(lift, 2), "suggested_points": points(lift) if enough else None,
                        "note": "" if enough else "too few records"})

    out.sort(key=lambda r: (r["column"], -r["lift"]))
    current = None
    for r in out:
        if r["column"] != current:
            current = r["column"]
            print(f"\n== {current} ==")
            print(f"  {'value':30} {'leads':>7} {'conv':>6} {'rate':>7} {'lift':>6} {'pts':>5}")
        pts = "" if r["suggested_points"] is None else f"{r['suggested_points']:+d}"
        print(f"  {r['value'][:30]:30} {r['leads']:>7} {r['conversions']:>6} {r['conv_rate']:>7.1%} {r['lift']:>6.2f} {pts:>5}  {r['note']}")
    path = a.out or "predictors.csv"
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()) if out else ["column"])
        w.writeheader()
        w.writerows(out)
    print(f"\nSuggested points = 10 x log2(lift), capped at +/-25, zero when lift is between 0.8 and 1.25. Wrote {path}")


def match(rule, row):
    s = str(row.get(rule["column"]) or "").strip()
    op, val = rule["op"], rule.get("value")
    if op == "exists":
        return bool(s)
    if not s:
        return op in ("!=", "not in")
    lower = s.lower()
    if op in ("==", "!="):
        x, v = to_num(s), to_num(val)
        equal = x == v if x is not None and v is not None else lower == str(val).lower()
        return equal if op == "==" else not equal
    if op in ("in", "not in"):
        hit = lower in {str(v).lower() for v in val}
        return hit if op == "in" else not hit
    if op == "contains":
        return str(val).lower() in lower
    if op == "regex":
        return re.search(val, s, re.I) is not None
    x = to_num(s)
    if x is None:
        return False
    return {">=": x >= val, "<=": x <= val, ">": x > val, "<": x < val}.get(op, False)


def score_row(model, row):
    lanes = defaultdict(float)
    for rule in model["rules"]:
        lane = rule.get("lane", "score")
        if rule["op"] == "per":
            x = to_num(row.get(rule["column"]))
            if x:
                pts = x / (rule.get("value") or 1) * rule["points"]
                lanes[lane] += min(pts, rule["max"]) if "max" in rule else pts
        elif match(rule, row):
            lanes[lane] += rule["points"]
    total = sum(lanes.values())
    if "cap" in model:
        total = min(total, model["cap"])
    return total, dict(lanes)


def backtest(a):
    rows = load(a.file)
    with open(a.model, encoding="utf-8") as fh:
        model = json.load(fh)
    pos = positives(a.positive)
    for rule in model["rules"]:
        if rule["column"] not in rows[0]:
            print(f"WARNING: rule column '{rule['column']}' not in file; rule never fires")
    scored = []
    for r in rows:
        total, lanes = score_row(model, r)
        scored.append((total, lanes, is_pos(r.get(a.outcome), pos), r))
    n, k = len(scored), sum(s[2] for s in scored)
    base = k / n if n else 0
    print(f"Model: {model.get('name', '')}  Leads: {n}  Conversions: {k}  Baseline: {base:.2%}\n")

    totals = sorted(s[0] for s in scored)
    lo, hi = totals[0], totals[-1]
    step = 10 if hi - lo > 40 else 5
    starts = range(math.floor(lo / step) * step, math.floor(hi) + 1, step)

    def stats(group):
        conv = sum(s[2] for s in group)
        rate = conv / len(group)
        return conv, rate, rate / base if base else 0

    print("Conversion by score band")
    print(f"  {'band':>13} {'leads':>7} {'conv':>6} {'rate':>7} {'lift':>6}")
    for b in starts:
        group = [s for s in scored if b <= s[0] < b + step]
        if group:
            conv, rate, lift = stats(group)
            print(f"  {f'{b:g} to {b + step - 1:g}':>13} {len(group):>7} {conv:>6} {rate:>7.1%} {lift:>6.2f}")
    print("\nThreshold options (score >= threshold becomes MQL)")
    print(f"  {'threshold':>9} {'MQLs':>7} {'% of leads':>10} {'MQL conv':>9} {'lift':>6} {'% of conversions caught':>24}")
    for b in starts:
        group = [s for s in scored if s[0] >= b]
        if group:
            conv, rate, lift = stats(group)
            print(f"  {b:>9g} {len(group):>7} {len(group) / n:>10.1%} {rate:>9.1%} {lift:>6.2f} {conv / k if k else 0:>24.1%}")

    lanes = sorted({lane for s in scored for lane in s[1]})
    path = a.out or "scored.csv"
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) + [f"score_{l}" for l in lanes] + ["score_total"])
        w.writeheader()
        for total, by_lane, _, r in scored:
            w.writerow({**r, **{f"score_{l}": round(by_lane.get(l, 0), 2) for l in lanes}, "score_total": round(total, 2)})
    print(f"\nWrote {path}")


def main():
    p = argparse.ArgumentParser(description="Lead scoring analysis and back-test")
    sub = p.add_subparsers(dest="cmd", required=True)
    an = sub.add_parser("analyze")
    bt = sub.add_parser("backtest")
    for cmd in (an, bt):
        cmd.add_argument("file")
        cmd.add_argument("--outcome", required=True)
        cmd.add_argument("--positive", default="yes,true,1,y")
        cmd.add_argument("--out")
    an.add_argument("--columns")
    an.add_argument("--min-n", type=int, default=20)
    an.add_argument("--bands", type=int, default=4)
    bt.add_argument("--model", required=True)
    a = p.parse_args()
    if a.cmd == "analyze":
        analyze(a)
    else:
        backtest(a)


if __name__ == "__main__":
    main()

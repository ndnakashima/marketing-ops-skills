#!/usr/bin/env python3
"""Lead Scoring Model Builder: find predictors and back-test a scoring model.

By Naomi D. Nakashima, helpmenaomi.com. Standard library only.

  python3 score.py analyze leads.csv --outcome COL --positive yes --columns "A,B,C" [--min-n 20] [--bands 4]
  python3 score.py backtest leads.csv --model model.json --outcome COL --positive yes [--out scored.csv]
"""
import argparse, csv, json, math, re, sys
from collections import defaultdict

csv.field_size_limit(10**8)


def load(path):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit("No rows found")
    return rows


def is_pos(v, positives):
    return str(v or "").strip().lower() in positives


def to_num(v):
    try:
        return float(str(v).replace(",", "").replace("$", "").strip())
    except (ValueError, TypeError):
        return None


def analyze(a):
    rows = load(a.file)
    pos = {p.strip().lower() for p in a.positive.split(",")}
    if a.outcome not in rows[0]:
        sys.exit(f"Outcome column '{a.outcome}' not found")
    y = [is_pos(r.get(a.outcome), pos) for r in rows]
    n, k = len(rows), sum(y)
    base = k / n if n else 0
    print(f"Leads: {n}  Positive outcomes: {k}  Baseline conversion: {base:.2%}")
    if k < 30:
        print("WARNING: fewer than 30 positive outcomes. Treat results as directional.")
    cols = [c.strip() for c in a.columns.split(",")] if a.columns else [c for c in rows[0] if c != a.outcome]
    out = []
    for c in cols:
        if c not in rows[0]:
            print(f"skip: column '{c}' not found"); continue
        vals = [r.get(c, "") for r in rows]
        nums = [to_num(v) for v in vals if str(v).strip()]
        numeric = len(nums) > 0 and sum(x is not None for x in nums) / len(nums) > 0.9 and len({x for x in nums if x is not None}) > 6
        groups = defaultdict(lambda: [0, 0])
        if not numeric and len({str(v).strip().lower() for v in vals}) > max(50, n // 10):
            print(f"skip: '{c}' has too many distinct values to score directly. Derive a feature first "
                  f"(e.g. email -> personal vs work domain, title -> seniority)."); continue
        if numeric:
            xs = sorted(x for x in nums if x is not None)
            cuts = sorted({xs[int(len(xs) * i / a.bands)] for i in range(1, a.bands)})
            def band(v):
                x = to_num(v)
                if x is None:
                    return "(blank)"
                lo = None
                for cpt in cuts:
                    if x < cpt:
                        return f"< {cpt:g}" if lo is None else f"{lo:g} to < {cpt:g}"
                    lo = cpt
                return f">= {cuts[-1]:g}" if cuts else "all"
            keyf = band
        else:
            keyf = lambda v: (str(v).strip().lower() or "(blank)")
        for v, yy in zip(vals, y):
            g = groups[keyf(v)]; g[0] += 1; g[1] += yy
        for val, (cnt, conv) in groups.items():
            rate = conv / cnt if cnt else 0
            lift = rate / base if base else 0
            if cnt < a.min_n:
                pts, note = None, "too few records"
            else:
                pts = 0 if 0.8 <= lift <= 1.25 else max(-25, min(25, round(10 * math.log2(lift)))) if lift > 0 else -25
                note = ""
            out.append({"column": c, "value": val, "leads": cnt, "conversions": conv, "conv_rate": round(rate, 4),
                        "lift": round(lift, 2), "suggested_points": pts, "note": note})
    out.sort(key=lambda r: (r["column"], -r["lift"]))
    cur = None
    for r in out:
        if r["column"] != cur:
            cur = r["column"]; print(f"\n== {cur} ==")
            print(f"  {'value':30} {'leads':>7} {'conv':>6} {'rate':>7} {'lift':>6} {'pts':>5}")
        pts = "" if r["suggested_points"] is None else f"{r['suggested_points']:+d}"
        print(f"  {r['value'][:30]:30} {r['leads']:>7} {r['conversions']:>6} {r['conv_rate']:>7.1%} {r['lift']:>6.2f} {pts:>5}  {r['note']}")
    with open(a.out or "predictors.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()) if out else ["column"]); w.writeheader(); w.writerows(out)
    print(f"\nSuggested points = 10 x log2(lift), capped at +/-25, zero when lift is between 0.8 and 1.25. Wrote {a.out or 'predictors.csv'}")


def match(rule, row):
    raw = row.get(rule["column"])
    s = str(raw or "").strip()
    op, val = rule["op"], rule.get("value")
    if op == "exists":
        return bool(s)
    if not s:
        return op in ("!=", "not in")
    sl = s.lower()
    if op in ("==", "!="):
        nx, nv = to_num(s), to_num(val)
        eq = (nx == nv) if nx is not None and nv is not None else sl == str(val).lower()
        return eq if op == "==" else not eq
    if op in ("in", "not in"):
        hit = sl in {str(v).lower() for v in val}
        return hit if op == "in" else not hit
    if op == "contains":
        return str(val).lower() in sl
    if op == "regex":
        return re.search(val, s, re.I) is not None
    x = to_num(s)
    if x is None:
        return False
    return {">=": x >= val, "<=": x <= val, ">": x > val, "<": x < val}.get(op, False)


def score_row(model, row):
    lanes = defaultdict(float)
    for r in model["rules"]:
        if r["op"] == "per":
            x = to_num(row.get(r["column"]))
            if x:
                p = x / (r.get("value") or 1) * r["points"]
                lanes[r.get("lane", "score")] += min(p, r["max"]) if "max" in r else p
        elif match(r, row):
            lanes[r.get("lane", "score")] += r["points"]
    total = sum(lanes.values())
    if "cap" in model:
        total = min(total, model["cap"])
    return total, dict(lanes)


def backtest(a):
    rows = load(a.file)
    model = json.load(open(a.model, encoding="utf-8"))
    pos = {p.strip().lower() for p in a.positive.split(",")}
    for r in model["rules"]:
        if r["column"] not in rows[0]:
            print(f"WARNING: rule column '{r['column']}' not in file; rule never fires")
    scored = []
    for r in rows:
        t, lanes = score_row(model, r)
        scored.append((t, lanes, is_pos(r.get(a.outcome), pos), r))
    n, k = len(scored), sum(s[2] for s in scored)
    base = k / n if n else 0
    print(f"Model: {model.get('name', '')}  Leads: {n}  Conversions: {k}  Baseline: {base:.2%}\n")
    totals = sorted(s[0] for s in scored)
    lo, hi = totals[0], totals[-1]
    step = 10 if hi - lo > 40 else 5
    start = math.floor(lo / step) * step
    print("Conversion by score band")
    print(f"  {'band':>13} {'leads':>7} {'conv':>6} {'rate':>7} {'lift':>6}")
    b = start
    while b <= hi:
        grp = [s for s in scored if b <= s[0] < b + step]
        if grp:
            c = sum(s[2] for s in grp); rate = c / len(grp)
            print(f"  {f'{b:g} to {b + step - 1:g}':>13} {len(grp):>7} {c:>6} {rate:>7.1%} {rate / base if base else 0:>6.2f}")
        b += step
    print("\nThreshold options (score >= threshold becomes MQL)")
    print(f"  {'threshold':>9} {'MQLs':>7} {'% of leads':>10} {'MQL conv':>9} {'lift':>6} {'% of conversions caught':>24}")
    b = start
    while b <= hi:
        grp = [s for s in scored if s[0] >= b]
        if grp:
            c = sum(s[2] for s in grp); rate = c / len(grp)
            print(f"  {b:>9g} {len(grp):>7} {len(grp) / n:>10.1%} {rate:>9.1%} {rate / base if base else 0:>6.2f} {c / k if k else 0:>24.1%}")
        b += step
    lanes = sorted({l for s in scored for l in s[1]})
    out = a.out or "scored.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        fields = list(rows[0].keys()) + [f"score_{l}" for l in lanes] + ["score_total"]
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        for t, ln, _, r in scored:
            w.writerow({**r, **{f"score_{l}": round(ln.get(l, 0), 2) for l in lanes}, "score_total": round(t, 2)})
    print(f"\nWrote {out}")


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    an = sp.add_parser("analyze"); bt = sp.add_parser("backtest")
    for x in (an, bt):
        x.add_argument("file"); x.add_argument("--outcome", required=True)
        x.add_argument("--positive", default="yes,true,1,y"); x.add_argument("--out")
    an.add_argument("--columns"); an.add_argument("--min-n", type=int, default=20); an.add_argument("--bands", type=int, default=4)
    bt.add_argument("--model", required=True)
    a = p.parse_args()
    analyze(a) if a.cmd == "analyze" else backtest(a)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Email Preflight: pre-send checks for marketing email HTML.

By Naomi D. Nakashima, helpmenaomi.com. Standard library only.

Usage:
  python3 preflight.py email.html [--subject S] [--domains a.com,b.com]
                                  [--headers headers.txt] [--json]
"""
import argparse, json, re, sys
from html.parser import HTMLParser
from urllib.parse import urlparse, parse_qs

SHORTENERS = {"bit.ly", "tinyurl.com", "goo.gl", "ow.ly", "t.co", "is.gd", "buff.ly",
              "rebrand.ly", "cutt.ly", "shorturl.at", "tiny.cc"}
SOCIAL = re.compile(r"(^|\.)(linkedin|facebook|instagram|twitter|x|youtube|tiktok|threads)\.com$", re.I)
UNSUB = re.compile(r"unsub|opt.?out|preferences|manage.?subscription", re.I)
GENERIC = re.compile(r"^(click here|here|read more|learn more|more|link|this)$", re.I)
HIDDEN = re.compile(r"display\s*:\s*none|max-height\s*:\s*0|opacity\s*:\s*0|mso-hide|font-size\s*:\s*0", re.I)
UNSUPPORTED = {"script", "form", "iframe", "video", "embed", "object"}
VOID = {"img", "br", "hr", "meta", "link", "input", "area", "base", "col", "source", "wbr"}


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements = []          # (tag, attrs dict, index)
        self.links = []             # dicts: href, text
        self.text = []
        self.css = []
        self.title = ""
        self._a = None
        self._in = {"style": 0, "title": 0, "script": 0}
        self._stack = []            # open elements: [tag, attrs, text parts]

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        self.elements.append((tag, a, len(self.elements)))
        if "style" in a:
            self.css.append(a["style"])
        if tag in self._in:
            self._in[tag] += 1
        if tag == "a":
            self._a = {"href": a.get("href", None), "text": []}
        if tag not in VOID:
            self._stack.append([tag, a, [], len(self.elements) - 1])

    def handle_endtag(self, tag):
        if tag in self._in and self._in[tag]:
            self._in[tag] -= 1
        if tag == "a" and self._a is not None:
            self._a["text"] = re.sub(r"\s+", " ", "".join(self._a["text"])).strip()
            self.links.append(self._a)
            self._a = None
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                closed = self._stack[i]
                del self._stack[i:]
                txt = "".join(closed[2])
                for s in self._stack:
                    s[2].append(txt)
                self.elements[closed[3]] = (closed[0], closed[1], closed[3], txt)
                break

    def handle_data(self, data):
        if self._in["style"]:
            self.css.append(data); return
        if self._in["script"]:
            return
        if self._in["title"]:
            self.title += data; return
        self.text.append(data)
        if self._a is not None:
            self._a["text"].append(data)
        if self._stack:
            self._stack[-1][2].append(data)


def run(html, subject="", domains="", headers=""):
    R = []
    add = lambda st, cat, t, d="": R.append({"status": st, "area": cat, "check": t, "detail": d})
    d = Doc(); d.feed(html); d.close()
    text = re.sub(r"\s+", " ", " ".join(d.text)).strip()
    css = "\n".join(d.css)
    els = d.elements
    tags = lambda name: [e for e in els if e[0] == name]

    # Size & rendering
    kb = len(html.encode("utf-8")) / 1024
    if kb > 102:
        add("fail", "Size", f"HTML is {kb:.1f} KB, over Gmail's ~102 KB clipping limit",
            "Gmail hides the rest behind 'View entire message', often including the footer and unsubscribe link.")
    elif kb > 85:
        add("warn", "Size", f"HTML is {kb:.1f} KB, close to Gmail's ~102 KB clip", "ESP link tracking adds bytes at send time.")
    else:
        add("pass", "Size", f"HTML is {kb:.1f} KB, under Gmail's ~102 KB clip")
    bad = {t: len(tags(t)) for t in UNSUPPORTED if tags(t)}
    ext_css = [e for e in tags("link") if "stylesheet" in e[1].get("rel", "").lower()]
    if ext_css:
        bad["external stylesheet"] = len(ext_css)
    if bad:
        add("warn", "Rendering", "Elements most inboxes strip or block: " + ", ".join(f"{k} x{v}" for k, v in bad.items()),
            "Gmail and Outlook remove or ignore scripts, forms, iframes, video and external CSS.")
    else:
        add("pass", "Rendering", "No scripts, forms, iframes, video or external stylesheets")

    # Images
    imgs = tags("img")
    if imgs:
        no_alt = [e for e in imgs if "alt" not in e[1]]
        if no_alt:
            add("fail", "Images", f"{len(no_alt)} of {len(imgs)} images have no alt attribute",
                "Missing: " + ", ".join((e[1].get("src", "") .split("/")[-1] or "(no src)") for e in no_alt[:5]))
        else:
            add("pass", "Images", "Every image has an alt attribute")
        empty = [e for e in imgs if e[1].get("alt", None) == ""]
        if empty:
            add("info", "Images", f"{len(empty)} image(s) use alt=\"\" (decorative)", "Fine for spacers; make sure none carry words or a CTA.")
        no_w = [e for e in imgs if "width" not in e[1]]
        if no_w:
            add("warn", "Images", f"{len(no_w)} image(s) lack a width attribute", "Outlook for Windows ignores CSS widths.")
        else:
            add("pass", "Images", "All images set a width attribute")
        for label, test in (("load over http://", lambda s: s.lower().startswith("http:")),
                            ("are base64-embedded (blocked by many clients)", lambda s: s.lower().startswith("data:"))):
            n = [e for e in imgs if test(e[1].get("src", ""))]
            if n:
                add("warn", "Images", f"{len(n)} image(s) {label}")
        nosrc = [e for e in imgs if not e[1].get("src", "").strip()]
        if nosrc:
            add("fail", "Images", f"{len(nosrc)} image(s) have an empty src")
        if len(text) < 300:
            add("warn", "Images", f"Very little live text ({len(text)} characters) next to {len(imgs)} image(s)",
                "Image-heavy emails look spammy to filters and go blank with images off.")
    else:
        add("info", "Images", "No images found")

    # Links
    links = d.links
    dead = [l for l in links if l["href"] is None or l["href"].strip() in ("", "#") or l["href"].strip().lower().startswith("javascript:")]
    if dead:
        add("fail", "Links", f"{len(dead)} link(s) go nowhere (empty, # or javascript:)", ", ".join(repr(l["text"] or "(no text)") for l in dead[:5]))
    else:
        add("pass", "Links", f"No empty or placeholder links ({len(links)} total)")
    web = []
    for l in links:
        try:
            u = urlparse((l["href"] or "").strip())
        except ValueError:
            continue
        if u.scheme in ("http", "https") and u.hostname:
            web.append((l, u))
    insecure = [u for l, u in web if u.scheme == "http"]
    if insecure:
        add("warn", "Links", f"{len(insecure)} link(s) use http://", ", ".join(u.netloc + u.path for u in insecure[:5]))
    short = sorted({u.hostname for l, u in web if u.hostname.lower() in SHORTENERS})
    if short:
        add("warn", "Links", "Public link shorteners: " + ", ".join(short), "Filters penalize them. Use your own domain or a branded short domain.")
    else:
        add("pass", "Links", "No public link shorteners")
    gen = [l for l in links if GENERIC.match(l["text"] or "")]
    if gen:
        add("warn", "Accessibility", f"{len(gen)} link(s) say only '{gen[0]['text']}'", "Link text should say where it goes.")

    # UTMs
    dl = [re.sub(r"^https?://", "", x.strip().lower()).split("/")[0] for x in domains.split(",") if x.strip()]
    def owned(l, u):
        h = u.hostname.lower()
        if UNSUB.search((l["href"] or "") + " " + (l["text"] or "")) or SOCIAL.search(h):
            return False
        return any(h == x or h.endswith("." + x) for x in dl) if dl else h not in SHORTENERS
    own = [(l, u) for l, u in web if owned(l, u)]
    if own:
        qs = [{k: v[0] for k, v in parse_qs(u.query).items()} for l, u in own]
        miss = [own[i][1] for i, q in enumerate(qs) if not all(q.get(k) for k in ("utm_source", "utm_medium", "utm_campaign"))]
        if miss:
            add("warn", "Tracking", f"{len(miss)} of {len(own)} content links missing utm_source, utm_medium or utm_campaign",
                ", ".join(u.netloc + u.path for u in miss[:5]))
        else:
            add("pass", "Tracking", f"All {len(own)} content links carry source, medium and campaign")
        camps = sorted({q["utm_campaign"] for q in qs if q.get("utm_campaign")})
        if len(camps) > 1:
            add("warn", "Tracking", f"{len(camps)} different utm_campaign values in one email", ", ".join(camps))
        messy = sorted({v for q in qs for k, v in q.items() if k.startswith("utm_") and re.search(r"[A-Z\s]", v)})
        if messy:
            add("warn", "Tracking", "UTM values with capitals or spaces (GA4 is case-sensitive)", ", ".join(messy[:6]))
        if not dl:
            add("info", "Tracking", "Pass --domains to limit UTM checks to the sender's own sites")

    # Compliance
    if any(UNSUB.search((l["href"] or "") + " " + (l["text"] or "")) for l in links):
        add("pass", "Compliance", "Unsubscribe or preferences link found in the body")
    else:
        add("fail", "Compliance", "No visible unsubscribe link", "Ignore only if the ESP injects the footer at send time.")
    H = {}
    for line in re.sub(r"\r?\n[ \t]+", " ", headers).splitlines():
        m = re.match(r"^([\w-]+):\s*(.*)$", line)
        if m:
            H[m.group(1).lower()] = m.group(2)
    if not headers.strip():
        add("info", "Compliance", "No headers given; one-click unsubscribe not checked",
            "Gmail and Yahoo require List-Unsubscribe + List-Unsubscribe-Post (RFC 8058) for bulk senders.")
    else:
        lu = H.get("list-unsubscribe")
        if not lu:
            add("fail", "Compliance", "No List-Unsubscribe header")
        elif re.search(r"<https://", lu, re.I):
            add("pass", "Compliance", "List-Unsubscribe has an https URL")
        else:
            add("warn", "Compliance", "List-Unsubscribe has no https URL", "A mailto: alone doesn't qualify for one-click.")
        if re.search(r"list-unsubscribe=one-click", H.get("list-unsubscribe-post", ""), re.I):
            add("pass", "Compliance", "List-Unsubscribe-Post: List-Unsubscribe=One-Click is set")
        else:
            add("fail", "Compliance", "Missing List-Unsubscribe-Post: List-Unsubscribe=One-Click")
    addr = re.compile(r"\b\d{1,6}\s+[\w.]+(\s[\w.]+)*\s(street|st|avenue|ave|road|rd|blvd|boulevard|lane|ln|drive|dr|way|court|ct|place|pl|highway|hwy)\b"
                      r"|p\.?\s?o\.?\s?box\s*\d+|\b[A-Z]{2}\s+\d{5}(-\d{4})?\b|\b[A-Z]\d[A-Z]\s?\d[A-Z]\d\b", re.I)
    if addr.search(text):
        add("pass", "Compliance", "Looks like a postal address is included")
    else:
        add("warn", "Compliance", "No postal address detected", "CAN-SPAM requires a physical postal address.")

    # Accessibility
    html_el = tags("html")
    if html_el and html_el[0][1].get("lang"):
        add("pass", "Accessibility", "lang is set on the html tag")
    else:
        add("warn", "Accessibility", "No lang attribute on the html tag")
    if d.title.strip():
        add("pass", "Accessibility", "Document has a title")
    else:
        add("warn", "Accessibility", "No <title>")
    tbl = tags("table")
    layout = [e for e in tbl if e[1].get("role") != "presentation"]
    if tbl:
        if layout:
            add("warn", "Accessibility", f"{len(layout)} of {len(tbl)} tables lack role=\"presentation\"")
        else:
            add("pass", "Accessibility", "All tables are marked role=\"presentation\"")
    if any(e[0] in ("h1", "h2", "h3") for e in els):
        add("pass", "Accessibility", "Uses real headings")
    else:
        add("info", "Accessibility", "No heading tags")
    small = [float(m) for m in re.findall(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", css, re.I) if float(m) < 14]
    if small:
        add("warn", "Accessibility", f"Text set below 14px (smallest {min(small):g}px)")

    # Mobile & dark mode
    metas = tags("meta")
    if any(e[1].get("name", "").lower() == "viewport" for e in metas):
        add("pass", "Mobile", "Has a viewport meta tag")
    else:
        add("warn", "Mobile", "No viewport meta tag")
    wide = [e for e in els if re.match(r"^\d+$", e[1].get("width", "")) and int(e[1]["width"]) > 640]
    if wide:
        add("warn", "Mobile", f"{len(wide)} element(s) wider than 640px")
    has_cs = any(e[1].get("name", "").lower() in ("color-scheme", "supported-color-schemes") for e in metas)
    if has_cs or re.search(r"prefers-color-scheme", css, re.I):
        add("pass", "Dark mode", "Declares dark mode support")
    else:
        add("warn", "Dark mode", "No color-scheme meta or prefers-color-scheme styles", "Apple Mail and Outlook will invert colors on their own.")

    # Content
    body_start = next((e[2] for e in els if e[0] == "body"), 0)
    early = [e for e in els if e[2] > body_start][:15]
    pre = next((e for e in early if HIDDEN.search(e[1].get("style", "")) and len(e) > 3 and e[3].strip()), None)
    if pre:
        n = len(pre[3].strip())
        add("warn" if n < 40 or n > 140 else "pass", "Content", f"Preheader found ({n} characters)", pre[3].strip()[:100])
    else:
        add("warn", "Content", "No hidden preheader text", "The inbox preview will show whatever text comes first.")
    mt = sorted(set(re.findall(r"\{\{[^}]{1,40}\}\}|\{%[^%]{1,60}%\}|\*\|[A-Z0-9_:]{1,30}\|\*|%%[^%\s]{1,30}%%|\[(?:first_?name|firstname|name|company)\]", html, re.I)))
    if mt:
        nofb = [t for t in mt if t.startswith("{{") and not re.search(r"default|\|\||fallback|or\s", t)]
        add("warn" if nofb else "info", "Content", f"{len(mt)} merge tag(s) found",
            ("No fallback on: " + ", ".join(nofb) + ". " if nofb else "") + "All: " + " ".join(mt[:10]))
    ph = re.search(r"lorem ipsum|\bTODO\b|\bTBD\b|\bTK\b|\bxxx+\b|\[insert[^\]]*\]|placeholder", text, re.I)
    if ph:
        add("fail", "Content", f"Placeholder text left in: '{ph.group(0)}'", "..." + text[max(0, ph.start() - 30):ph.start() + 60] + "...")
    else:
        add("pass", "Content", "No lorem ipsum, TODO or TBD placeholders")
    s = subject.strip()
    if s:
        issues = []
        if len(s) > 60: issues.append(f"{len(s)} characters (phones cut off around 40-60)")
        if len(s) > 8 and s == s.upper() and re.search(r"[A-Z]", s): issues.append("all caps")
        if re.search(r"!{2,}|\?{2,}|\${2,}", s): issues.append("repeated punctuation")
        if re.search(r"\b(free|act now|guaranteed|winner|urgent|100%)", s, re.I): issues.append("wording spam filters watch for")
        if issues:
            add("warn", "Subject", "Subject line: " + "; ".join(issues), s)
        else:
            add("pass", "Subject", f"Subject line is {len(s)} characters, no caps or spam wording")
    return R


def main():
    p = argparse.ArgumentParser(description="Pre-send checks for marketing email HTML")
    p.add_argument("file")
    p.add_argument("--subject", default="")
    p.add_argument("--domains", default="")
    p.add_argument("--headers", default="")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    html = open(a.file, encoding="utf-8", errors="replace").read()
    hdr = open(a.headers, encoding="utf-8", errors="replace").read() if a.headers else ""
    R = run(html, a.subject, a.domains, hdr)
    order = {"fail": 0, "warn": 1, "info": 2, "pass": 3}
    R.sort(key=lambda r: order[r["status"]])
    c = {k: sum(r["status"] == k for r in R) for k in order}
    score = max(0, 100 - c["fail"] * 10 - c["warn"] * 3)
    verdict = f"Fix {c['fail']} issue(s) before sending" if c["fail"] else ("Send with care" if c["warn"] > 2 else "Cleared for send")
    if a.json:
        print(json.dumps({"score": score, "verdict": verdict, "counts": c, "results": R}, indent=2)); return
    print(f"EMAIL PREFLIGHT  score {score}/100  |  {verdict}")
    print(f"fails {c['fail']}  warnings {c['warn']}  notes {c['info']}  passed {c['pass']}\n")
    for r in R:
        print(f"[{r['status'].upper():4}] {r['area']}: {r['check']}")
        if r["detail"]:
            print(f"        {r['detail']}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Email Preflight: pre-send checks for marketing email HTML.

Usage: preflight.py email.html [--subject S] [--domains a.com,b.com] [--headers headers.txt] [--json]
"""
import argparse
import json
import re
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlparse, parse_qs

SHORTENERS = {"bit.ly", "tinyurl.com", "goo.gl", "ow.ly", "t.co", "is.gd", "buff.ly",
              "rebrand.ly", "cutt.ly", "shorturl.at", "tiny.cc"}
SOCIAL = re.compile(r"(^|\.)(linkedin|facebook|instagram|twitter|x|youtube|tiktok|threads)\.com$", re.I)
UNSUB = re.compile(r"unsub|opt.?out|preferences|manage.?subscription", re.I)
GENERIC = re.compile(r"^(click here|here|read more|learn more|more|link|this)$", re.I)
HIDDEN = re.compile(r"display\s*:\s*none|max-height\s*:\s*0|opacity\s*:\s*0|mso-hide|font-size\s*:\s*0", re.I)
ADDRESS = re.compile(
    r"\b\d{1,6}\s+[\w.]+(\s[\w.]+)*\s(street|st|avenue|ave|road|rd|blvd|boulevard|lane|ln|drive|dr|way|court|ct|place|pl|highway|hwy)\b"
    r"|p\.?\s?o\.?\s?box\s*\d+|\b[A-Z]{2}\s+\d{5}(-\d{4})?\b|\b[A-Z]\d[A-Z]\s?\d[A-Z]\d\b", re.I)
MERGE_TAG = re.compile(r"\{\{[^}]{1,40}\}\}|\{%[^%]{1,60}%\}|\*\|[A-Z0-9_:]{1,30}\|\*|%%[^%\s]{1,30}%%"
                       r"|\[(?:first_?name|firstname|name|company)\]", re.I)
PLACEHOLDER = re.compile(r"lorem ipsum|\bTODO\b|\bTBD\b|\bTK\b|\bxxx+\b|\[insert[^\]]*\]|placeholder", re.I)
UNSUPPORTED = ("script", "form", "iframe", "video", "embed", "object")
VOID = {"img", "br", "hr", "meta", "link", "input", "area", "base", "col", "source", "wbr"}
ORDER = {"fail": 0, "warn": 1, "info": 2, "pass": 3}


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements, self.links, self.text, self.css = [], [], [], []
        self.title = ""
        self._link = None
        self._open = []
        self._inside = {"style": 0, "title": 0, "script": 0}

    def handle_starttag(self, tag, attrs):
        attrs = {k.lower(): v or "" for k, v in attrs}
        self.elements.append({"tag": tag, "attrs": attrs, "text": ""})
        if "style" in attrs:
            self.css.append(attrs["style"])
        if tag in self._inside:
            self._inside[tag] += 1
        if tag == "a":
            self._link = {"href": attrs.get("href", ""), "text": []}
        if tag not in VOID:
            self._open.append((len(self.elements) - 1, []))

    def handle_endtag(self, tag):
        if self._inside.get(tag):
            self._inside[tag] -= 1
        if tag == "a" and self._link:
            self._link["text"] = " ".join("".join(self._link["text"]).split())
            self.links.append(self._link)
            self._link = None
        for i in range(len(self._open) - 1, -1, -1):
            idx, parts = self._open[i]
            if self.elements[idx]["tag"] == tag:
                del self._open[i:]
                text = "".join(parts)
                self.elements[idx]["text"] = text
                for _, parent in self._open:
                    parent.append(text)
                break

    def handle_data(self, data):
        if self._inside["style"]:
            self.css.append(data)
        elif self._inside["title"]:
            self.title += data
        elif not self._inside["script"]:
            self.text.append(data)
            if self._link:
                self._link["text"].append(data)
            if self._open:
                self._open[-1][1].append(data)


def is_unsub(link):
    return bool(UNSUB.search(link["href"] + " " + link["text"]))


def run(html, subject="", domains="", headers=""):
    results = []

    def add(status, area, check, detail=""):
        results.append({"status": status, "area": area, "check": check, "detail": detail})

    doc = Doc()
    doc.feed(html)
    doc.close()
    text = " ".join(" ".join(doc.text).split())
    css = "\n".join(doc.css)
    els = doc.elements
    by_tag = Counter(e["tag"] for e in els)

    def tags(name):
        return [e for e in els if e["tag"] == name]

    # Size and rendering
    kb = len(html.encode("utf-8")) / 1024
    if kb > 102:
        add("fail", "Size", f"HTML is {kb:.1f} KB, over Gmail's ~102 KB clipping limit",
            "Gmail hides the rest behind 'View entire message', often including the footer and unsubscribe link.")
    elif kb > 85:
        add("warn", "Size", f"HTML is {kb:.1f} KB, close to Gmail's ~102 KB clip", "ESP link tracking adds bytes at send time.")
    else:
        add("pass", "Size", f"HTML is {kb:.1f} KB, under Gmail's ~102 KB clip")
    bad = {t: by_tag[t] for t in UNSUPPORTED if by_tag[t]}
    ext_css = sum("stylesheet" in e["attrs"].get("rel", "").lower() for e in tags("link"))
    if ext_css:
        bad["external stylesheet"] = ext_css
    if bad:
        add("warn", "Rendering", "Elements most inboxes strip or block: " + ", ".join(f"{k} x{v}" for k, v in bad.items()),
            "Gmail and Outlook remove or ignore scripts, forms, iframes, video and external CSS.")
    else:
        add("pass", "Rendering", "No scripts, forms, iframes, video or external stylesheets")

    # Images
    imgs = [e["attrs"] for e in tags("img")]
    if imgs:
        no_alt = [a for a in imgs if "alt" not in a]
        if no_alt:
            add("fail", "Images", f"{len(no_alt)} of {len(imgs)} images have no alt attribute",
                "Missing: " + ", ".join(a.get("src", "").split("/")[-1] or "(no src)" for a in no_alt[:5]))
        else:
            add("pass", "Images", "Every image has an alt attribute")
        decorative = sum(a.get("alt") == "" for a in imgs)
        if decorative:
            add("info", "Images", f"{decorative} image(s) use alt=\"\" (decorative)", "Fine for spacers; make sure none carry words or a CTA.")
        no_width = sum("width" not in a for a in imgs)
        if no_width:
            add("warn", "Images", f"{no_width} image(s) lack a width attribute", "Outlook for Windows ignores CSS widths.")
        else:
            add("pass", "Images", "All images set a width attribute")
        for prefix, label in (("http:", "load over http://"), ("data:", "are base64-embedded (blocked by many clients)")):
            count = sum(a.get("src", "").lower().startswith(prefix) for a in imgs)
            if count:
                add("warn", "Images", f"{count} image(s) {label}")
        no_src = sum(not a.get("src", "").strip() for a in imgs)
        if no_src:
            add("fail", "Images", f"{no_src} image(s) have an empty src")
        if len(text) < 300:
            add("warn", "Images", f"Very little live text ({len(text)} characters) next to {len(imgs)} image(s)",
                "Image-heavy emails look spammy to filters and go blank with images off.")
    else:
        add("info", "Images", "No images found")

    # Links
    links = doc.links
    dead = [l for l in links if l["href"].strip() in ("", "#") or l["href"].strip().lower().startswith("javascript:")]
    if dead:
        add("fail", "Links", f"{len(dead)} link(s) go nowhere (empty, # or javascript:)",
            ", ".join(repr(l["text"] or "(no text)") for l in dead[:5]))
    else:
        add("pass", "Links", f"No empty or placeholder links ({len(links)} total)")
    web = []
    for l in links:
        try:
            url = urlparse(l["href"].strip())
        except ValueError:
            continue
        if url.scheme in ("http", "https") and url.hostname:
            web.append((l, url))
    insecure = [u for _, u in web if u.scheme == "http"]
    if insecure:
        add("warn", "Links", f"{len(insecure)} link(s) use http://", ", ".join(u.netloc + u.path for u in insecure[:5]))
    short = sorted({u.hostname for _, u in web if u.hostname.lower() in SHORTENERS})
    if short:
        add("warn", "Links", "Public link shorteners: " + ", ".join(short), "Filters penalize them. Use your own domain or a branded short domain.")
    else:
        add("pass", "Links", "No public link shorteners")
    generic = [l for l in links if GENERIC.match(l["text"])]
    if generic:
        add("warn", "Accessibility", f"{len(generic)} link(s) say only '{generic[0]['text']}'", "Link text should say where it goes.")

    # UTMs
    own_domains = [re.sub(r"^https?://", "", d.strip().lower()).split("/")[0] for d in domains.split(",") if d.strip()]

    def is_content_link(link, url):
        host = url.hostname.lower()
        if is_unsub(link) or SOCIAL.search(host):
            return False
        if own_domains:
            return any(host == d or host.endswith("." + d) for d in own_domains)
        return host not in SHORTENERS

    content = [(u, {k: v[0] for k, v in parse_qs(u.query).items()}) for l, u in web if is_content_link(l, u)]
    if content:
        missing = [u for u, q in content if not all(q.get(k) for k in ("utm_source", "utm_medium", "utm_campaign"))]
        if missing:
            add("warn", "Tracking", f"{len(missing)} of {len(content)} content links missing utm_source, utm_medium or utm_campaign",
                ", ".join(u.netloc + u.path for u in missing[:5]))
        else:
            add("pass", "Tracking", f"All {len(content)} content links carry source, medium and campaign")
        campaigns = sorted({q["utm_campaign"] for _, q in content if q.get("utm_campaign")})
        if len(campaigns) > 1:
            add("warn", "Tracking", f"{len(campaigns)} different utm_campaign values in one email", ", ".join(campaigns))
        messy = sorted({v for _, q in content for k, v in q.items() if k.startswith("utm_") and re.search(r"[A-Z\s]", v)})
        if messy:
            add("warn", "Tracking", "UTM values with capitals or spaces (GA4 is case-sensitive)", ", ".join(messy[:6]))
        if not own_domains:
            add("info", "Tracking", "Pass --domains to limit UTM checks to the sender's own sites")

    # Compliance
    if any(is_unsub(l) for l in links):
        add("pass", "Compliance", "Unsubscribe or preferences link found in the body")
    else:
        add("fail", "Compliance", "No visible unsubscribe link", "Ignore only if the ESP injects the footer at send time.")
    if not headers.strip():
        add("info", "Compliance", "No headers given; one-click unsubscribe not checked",
            "Gmail and Yahoo require List-Unsubscribe + List-Unsubscribe-Post (RFC 8058) for bulk senders.")
    else:
        found = dict(m.groups() for m in re.finditer(r"^([\w-]+):[ \t]*(.*)$", re.sub(r"\r?\n[ \t]+", " ", headers), re.M))
        found = {k.lower(): v for k, v in found.items()}
        unsub = found.get("list-unsubscribe")
        if not unsub:
            add("fail", "Compliance", "No List-Unsubscribe header")
        elif re.search(r"<https://", unsub, re.I):
            add("pass", "Compliance", "List-Unsubscribe has an https URL")
        else:
            add("warn", "Compliance", "List-Unsubscribe has no https URL", "A mailto: alone doesn't qualify for one-click.")
        if re.search(r"list-unsubscribe=one-click", found.get("list-unsubscribe-post", ""), re.I):
            add("pass", "Compliance", "List-Unsubscribe-Post: List-Unsubscribe=One-Click is set")
        else:
            add("fail", "Compliance", "Missing List-Unsubscribe-Post: List-Unsubscribe=One-Click")
    if ADDRESS.search(text):
        add("pass", "Compliance", "Looks like a postal address is included")
    else:
        add("warn", "Compliance", "No postal address detected", "CAN-SPAM requires a physical postal address.")

    # Accessibility
    root = tags("html")
    if root and root[0]["attrs"].get("lang"):
        add("pass", "Accessibility", "lang is set on the html tag")
    else:
        add("warn", "Accessibility", "No lang attribute on the html tag")
    if doc.title.strip():
        add("pass", "Accessibility", "Document has a title")
    else:
        add("warn", "Accessibility", "No <title>")
    tables = tags("table")
    if tables:
        layout = sum(t["attrs"].get("role") != "presentation" for t in tables)
        if layout:
            add("warn", "Accessibility", f"{layout} of {len(tables)} tables lack role=\"presentation\"")
        else:
            add("pass", "Accessibility", "All tables are marked role=\"presentation\"")
    if by_tag["h1"] or by_tag["h2"] or by_tag["h3"]:
        add("pass", "Accessibility", "Uses real headings")
    else:
        add("info", "Accessibility", "No heading tags")
    small = [float(s) for s in re.findall(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", css, re.I) if float(s) < 14]
    if small:
        add("warn", "Accessibility", f"Text set below 14px (smallest {min(small):g}px)")

    # Mobile and dark mode
    meta_names = [e["attrs"].get("name", "").lower() for e in tags("meta")]
    if "viewport" in meta_names:
        add("pass", "Mobile", "Has a viewport meta tag")
    else:
        add("warn", "Mobile", "No viewport meta tag")
    wide = sum(e["attrs"].get("width", "").isdecimal() and int(e["attrs"]["width"]) > 640 for e in els)
    if wide:
        add("warn", "Mobile", f"{wide} element(s) wider than 640px")
    if {"color-scheme", "supported-color-schemes"} & set(meta_names) or re.search(r"prefers-color-scheme", css, re.I):
        add("pass", "Dark mode", "Declares dark mode support")
    else:
        add("warn", "Dark mode", "No color-scheme meta or prefers-color-scheme styles", "Apple Mail and Outlook will invert colors on their own.")

    # Content
    body = next((i for i, e in enumerate(els) if e["tag"] == "body"), 0)
    preheader = next((e["text"].strip() for e in els[body + 1:body + 16]
                      if HIDDEN.search(e["attrs"].get("style", "")) and e["text"].strip()), "")
    if preheader:
        n = len(preheader)
        add("warn" if n < 40 or n > 140 else "pass", "Content", f"Preheader found ({n} characters)", preheader[:100])
    else:
        add("warn", "Content", "No hidden preheader text", "The inbox preview will show whatever text comes first.")
    merge_tags = sorted(set(MERGE_TAG.findall(html)))
    if merge_tags:
        no_fallback = [t for t in merge_tags if t.startswith("{{") and not re.search(r"default|\|\||fallback|or\s", t)]
        add("warn" if no_fallback else "info", "Content", f"{len(merge_tags)} merge tag(s) found",
            ("No fallback on: " + ", ".join(no_fallback) + ". " if no_fallback else "") + "All: " + " ".join(merge_tags[:10]))
    ph = PLACEHOLDER.search(text)
    if ph:
        add("fail", "Content", f"Placeholder text left in: '{ph.group(0)}'", "..." + text[max(0, ph.start() - 30):ph.start() + 60] + "...")
    else:
        add("pass", "Content", "No lorem ipsum, TODO or TBD placeholders")
    s = subject.strip()
    if s:
        issues = []
        if len(s) > 60:
            issues.append(f"{len(s)} characters (phones cut off around 40-60)")
        if len(s) > 8 and s == s.upper() and re.search(r"[A-Z]", s):
            issues.append("all caps")
        if re.search(r"!{2,}|\?{2,}|\${2,}", s):
            issues.append("repeated punctuation")
        if re.search(r"\b(free|act now|guaranteed|winner|urgent|100%)", s, re.I):
            issues.append("wording spam filters watch for")
        if issues:
            add("warn", "Subject", "Subject line: " + "; ".join(issues), s)
        else:
            add("pass", "Subject", f"Subject line is {len(s)} characters, no caps or spam wording")
    return results


def main():
    p = argparse.ArgumentParser(description="Pre-send checks for marketing email HTML")
    p.add_argument("file")
    p.add_argument("--subject", default="")
    p.add_argument("--domains", default="")
    p.add_argument("--headers", default="")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    with open(a.file, encoding="utf-8", errors="replace") as f:
        html = f.read()
    headers = ""
    if a.headers:
        with open(a.headers, encoding="utf-8", errors="replace") as f:
            headers = f.read()

    results = sorted(run(html, a.subject, a.domains, headers), key=lambda r: ORDER[r["status"]])
    counts = {k: sum(r["status"] == k for r in results) for k in ORDER}
    score = max(0, 100 - counts["fail"] * 10 - counts["warn"] * 3)
    if counts["fail"]:
        verdict = f"Fix {counts['fail']} issue(s) before sending"
    else:
        verdict = "Send with care" if counts["warn"] > 2 else "Cleared for send"

    if a.json:
        print(json.dumps({"score": score, "verdict": verdict, "counts": counts, "results": results}, indent=2))
        return
    print(f"EMAIL PREFLIGHT  score {score}/100  |  {verdict}")
    print(f"fails {counts['fail']}  warnings {counts['warn']}  notes {counts['info']}  passed {counts['pass']}\n")
    for r in results:
        print(f"[{r['status'].upper():4}] {r['area']}: {r['check']}")
        if r["detail"]:
            print(f"        {r['detail']}")


if __name__ == "__main__":
    main()

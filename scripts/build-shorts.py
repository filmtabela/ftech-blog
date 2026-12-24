#!/usr/bin/env python3
"""Daily FTech Shorts: pick technology cards from the public shorts feed and rebuild
site/shorts/index.html. Standard library only; no API, no tokens, no cost.
Cards credit only the original news publishers."""
import datetime, html, json, pathlib, re, sys, urllib.request
from html.parser import HTMLParser

FEED = "https://www.theplatinumcapital.com/shorts"
OUT = pathlib.Path(__file__).resolve().parent.parent / "site" / "shorts"
KEEP = 20
TECH = re.compile(r"tech|cyber|\bAI\b", re.I)
BANNED = re.compile(r"\bTPC\b|platinum capital|\bimran\b", re.I)
VOID = {"img", "br", "input", "meta", "link", "hr", "source", "area", "base", "col", "embed", "wbr"}

class Cards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items, self.cur, self.stack = [], None, []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = (a.get("class") or "").split()
        if tag == "li" and "shorts-card" in cls:
            self.cur = {"id": a.get("id", ""), "meta": "", "headline": "", "text": "", "sources": [], "photo": None, "credit": ""}
            self.stack = []
        if self.cur is None:
            return
        if tag == "img" and (a.get("src") or "").startswith("https://images.pexels.com/"):
            self.cur["photo"] = a["src"]
        if tag in VOID:
            return
        role = None
        if tag == "h2": role = "headline"
        elif tag == "figcaption": role = "credit"
        elif "shorts-text" in cls: role = "text"
        elif "shorts-sources" in cls: role = "sources"
        elif tag == "p" and "uppercase" in cls: role = "meta"
        elif tag == "a" and any(r == "sources" for _, r in self.stack) and (a.get("href") or "").startswith("https://"):
            role = "source"; self.cur["sources"].append({"name": "", "url": a["href"]})
        self.stack.append((tag, role))
    def handle_endtag(self, tag):
        if self.cur is None or tag in VOID:
            return
        while self.stack:
            t, _ = self.stack.pop()
            if t == tag:
                break
        if tag == "li" and not self.stack:
            self.items.append(self.cur); self.cur = None
    def handle_data(self, data):
        if self.cur is None or not self.stack:
            return
        role = self.stack[-1][1]
        if role == "source":
            self.cur["sources"][-1]["name"] += data
        elif role in ("meta", "headline", "text", "credit"):
            self.cur[role] += data

def from_feed():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (FortuneTech shorts builder)"})
    p = Cards(); p.feed(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))
    if not p.items:
        sys.exit("No cards found in the feed: page layout changed or fetch blocked. Nothing updated.")
    out = []
    for c in p.items:
        category, _, date = (x.strip() for x in c["meta"].partition("·"))
        if not TECH.search(category):
            continue
        day = datetime.datetime.strptime(date, "%d %B %Y").date().isoformat()
        credit = re.sub(r"^Photo:\s*|(\s+on Pexels)?\s*/\s*Pexels\s*$", "", c["credit"].strip())
        photo = c["photo"] if credit else None
        out.append({"id": c["id"], "date": day, "headline": c["headline"].strip(), "text": c["text"].strip(),
                    "sources": c["sources"], "photo": photo, "credit": credit if photo else ""})
    return out

def clean(x):
    if not (x["headline"] and x["text"] and x["sources"]):
        return False
    return not BANNED.search(json.dumps(x, ensure_ascii=False))

def render(items):
    e = lambda s: html.escape(s, quote=True)
    cards = []
    for x in items:
        d = datetime.date.fromisoformat(x["date"])
        when = f"{d.day} {d:%B %Y}"
        top = (f'<figure class="top"><img src="{e(x["photo"])}" alt="" loading="lazy"><figcaption>Photo: {e(x["credit"])} / Pexels</figcaption></figure>'
               if x["photo"] else '<div class="top band" aria-hidden="true">Technology</div>')
        links = ", ".join(f'<a href="{e(s["url"])}" target="_blank" rel="noopener noreferrer nofollow">{e(s["name"])}</a>' for s in x["sources"])
        first = x["sources"][0]
        cards.append(f'''<li class="card" id="{e(x["id"])}">{top}
<div class="body"><p class="meta">Technology · {when}</p><h2>{e(x["headline"])}</h2><p class="text">{e(x["text"])}</p>
<p class="src">Sources: {links}</p>
<p class="cta"><a href="{e(first["url"])}" target="_blank" rel="noopener noreferrer nofollow">Read the full story at {e(first["name"])} →</a></p>
<button class="share" type="button" data-title="{e(x["headline"])}">Share this story</button></div></li>''')
    template = (pathlib.Path(__file__).parent / "shorts-template.html").read_text(encoding="utf-8")
    return template.replace("<!--CARDS-->", "\n".join(cards))

def main():
    data = OUT / "data.json"
    old = json.loads(data.read_text(encoding="utf-8")) if data.exists() else []
    new = [] if "--offline" in sys.argv else from_feed()
    print(f"{len(new)} technology cards read from the feed")
    merged = {x["id"]: x for x in old + new if clean(x)}
    items = sorted(merged.values(), key=lambda x: (x["date"], x["id"]), reverse=True)[:KEEP]
    if not items:
        sys.exit("No usable cards. Nothing updated.")
    OUT.mkdir(parents=True, exist_ok=True)
    data.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (OUT / "index.html").write_text(render(items), encoding="utf-8")
    print(f"{len(items)} cards written")

if __name__ == "__main__":
    main()

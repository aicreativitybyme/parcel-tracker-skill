#!/usr/bin/env python3
"""Builds the parcel tracker pages from <data>/*.json (Anna's tracker, shared as the TRACK skill).

  python3 build.py --data tracker-data --out .    -> tracker.html (full, private) + tracker-film.html (screen-safe)
  python3 build.py ... --today 2026-10-19          (pretend it is another day, for testing)

tracker-film.html never contains order numbers, tracking numbers, links, the inbox
address or anything else private. It is built from a stripped copy of the data, so
nothing private is even hidden in the file.
"""
import datetime as dt
import html
import json
import sys
from pathlib import Path

from view import page

HERE = Path(__file__).resolve().parent
def _arg(name, default):
    return Path(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
DATA = _arg("--data", Path("tracker-data"))
OUT = _arg("--out", DATA.parent if DATA.parent != Path("") else Path("."))


def load(name, default=None):
    p = DATA / name
    if not p.exists() and default is not None:
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def d(s):
    return dt.date.fromisoformat(s) if s else None


def nice_date(x):
    return x.strftime("%a, %b ") + str(x.day)


def short_date(x):
    return x.strftime("%b ") + str(x.day)


def auto_name(n):
    n = n.split(" | ")[0].split(", ")[0].strip(" .")
    return " ".join(n.replace("  ", " ").split()[:6])


def build_items(today):
    raw = load("items.json")
    names = load("names.json", {})
    rules = load("rules.json")
    marks = {k.lower(): v for k, v in load("marks.json", {"marks": {}}).get("marks", {}).items()}
    try:
        photos = load("photos.json", {})
    except (FileNotFoundError, ValueError):
        photos = {}
    import re as _re
    def _words(n):
        return set(w for w in _re.findall(r"[a-z0-9äöü]+", n.lower()) if len(w) > 1 and w not in ("the", "and", "with", "for"))
    def photo_for(name, shop):
        name = name.strip()
        if shop == "Massimo Dutti":  # its names are exact, so never guess between similar pieces
            return photos.get(name, "")
        best, bs = "", 0.0
        for alt, url in photos.items():
            if alt.startswith(name[:40]):
                return url
            a, b = _words(alt), _words(name)
            if a and b:
                sc = len(a & b) / min(len(a), len(b))
                if sc > bs:
                    best, bs = url, sc
        return best if bs >= 0.6 else ""
    fields = raw["fields"]
    items = []
    for row in raw["rows"]:
        it = dict(zip(fields, row))
        it["title"] = names.get(it["name"]) or auto_name(it["name"])
        it["detail"] = " · ".join(x for x in [
            ("Size " + it["size"]) if it["size"] else "", it["colour"]] if x)
        rule = rules.get(it["shop"], {})
        it["how"] = it["return_how"] or rule.get("how", "")
        # last day to send back
        deadline, sure = d(it["return_deadline"]), True
        if not deadline and rule:
            start = d(it["shipped"] if rule.get("from") == "shipped" else it["delivered"]) or d(it["delivered"])
            if start:
                deadline, sure = start + dt.timedelta(days=rule["days"]), rule.get("sure", False)
        it["deadline"], it["deadline_sure"] = deadline, sure
        it["mark"] = marks.get(it["title"].lower()) or marks.get(it["name"].lower())
        it["photo"] = photo_for(it["name"], it["shop"])
        items.append(it)
    return raw, items


def sort_lists(items, today):
    arriving, sending, deciding, done = [], [], [], []
    month_ago = today - dt.timedelta(days=30)
    for it in items:
        st = it["state"]
        if st in ("ordered", "shipped", "out"):
            arriving.append(it)
        elif st == "return_started":
            sending.append(it)
        elif st in ("return_dropped", "return_done", "refunded"):
            closed = d(it["closed"]) or d(it["return_dropped"])
            if closed and closed >= month_ago:
                it["done_label"] = ("Refunded " if st == "refunded" else "Sent back " if st == "return_dropped" else "Returned ") + short_date(closed)
                it["done_date"] = closed
                done.append(it)
        elif st == "delivered":
            dl = it["deadline"]
            if it["mark"] == "send back":
                sending.append(it)
            elif it["mark"] == "keep" or not dl or dl < today:
                end = dl or d(it["delivered"])
                if end and end >= month_ago:
                    it["done_label"] = "Kept"
                    it["done_date"] = end
                    done.append(it)
            else:
                deciding.append(it)
    far = dt.date(2100, 1, 1)
    arriving.sort(key=lambda i: d(i["expected"]) or far)
    sending.sort(key=lambda i: i["deadline"] or far)
    deciding.sort(key=lambda i: i["deadline"] or far)
    done.sort(key=lambda i: i["done_date"], reverse=True)
    return arriving, sending, deciding, done


def finance(items, lists, today):
    """Money for this calendar month, from item prices in the order emails."""
    def when(it):
        return d(it.get("ordered")) or d(it["shipped"]) or d(it["delivered"])
    def price(it):
        try:
            return float(it.get("price") or 0)
        except ValueError:
            return 0.0
    back_states = ("return_started", "return_dropped", "return_done", "refunded")
    month = [i for i in items if when(i) and when(i).year == today.year and when(i).month == today.month and price(i)]
    first = today.replace(day=1)
    prev_end = first - dt.timedelta(days=1)
    prev = [i for i in items if when(i) and when(i).year == prev_end.year and when(i).month == prev_end.month and price(i)]
    spent = sum(price(i) for i in month)
    back = sum(price(i) for i in month if i["state"] in back_states or i["mark"] == "send back")
    refunded = sum(price(i) for i in month if i["state"] in ("return_done", "refunded"))
    shops = {}
    for i in month:
        sh = shops.setdefault(i["shop"], {"spent": 0.0, "back": 0.0, "n": 0})
        sh["spent"] += price(i); sh["n"] += 1
        if i["state"] in back_states or i["mark"] == "send back":
            sh["back"] += price(i)
    arriving, sending, deciding, done = lists
    return {
        "month": today.strftime("%B"), "prev_month": prev_end.strftime("%B"),
        "spent": spent, "back": back, "kept": spent - back, "refunded": refunded, "waiting": back - refunded,
        "open": sum(price(i) for i in deciding), "on_way": sum(price(i) for i in arriving),
        "prev_spent": sum(price(i) for i in prev), "n": len(month),
        "rate": round(100 * back / spent) if spent else 0,
        "shops": sorted(shops.items(), key=lambda kv: -kv[1]["spent"]),
    }


def main():
    today = dt.date.today()
    if "--today" in sys.argv:
        today = d(sys.argv[sys.argv.index("--today") + 1])
    raw, items = build_items(today)
    lists = sort_lists(items, today)
    raw["finance"] = finance(items, lists, today)
    raw.setdefault("owner", load("settings.json", {}).get("owner", "My"))
    OUT.mkdir(parents=True, exist_ok=True)
    keep = {n: load(n, {}) for n in ("items.json", "names.json", "rules.json", "marks.json", "photos.json", "settings.json")}
    full = page(raw, lists, today, film=False)
    full = full.replace("</body>", '<script type="application/json" id="tracker-data">' + json.dumps(keep, ensure_ascii=False).replace("</", "<\\/") + "</script></body>", 1)
    (OUT / "tracker.html").write_text(full, encoding="utf-8")
    safe = {"synced": raw["synced"], "finance": raw["finance"], "owner": raw["owner"]}
    for it in items:  # strip everything private before the film page is built
        it["order"] = it["track"] = it["mail"] = ""
    (OUT / "tracker-film.html").write_text(page(safe, lists, today, film=True), encoding="utf-8")
    a, s, dcd, dn = lists
    print(f"arriving {len(a)} · sending back {len(s)} · still time {len(dcd)} · done {len(dn)}")
    print(OUT / "tracker.html")
    print(OUT / "tracker-film.html")


if __name__ == "__main__":
    main()

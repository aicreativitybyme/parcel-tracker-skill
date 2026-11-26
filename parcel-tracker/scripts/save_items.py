#!/usr/bin/env python3
"""Checks the items Claude found in the order emails and saves them as <data>/items.json.

  python3 save_items.py --data tracker-data new_items.json

new_items.json = a list of objects, one per item (field names below). Unknown fields are dropped,
missing ones become "". Every problem is printed so Claude can fix it and run this again.
Exit code 1 = nothing saved.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

FIELDS = ["shop", "name", "size", "colour", "order", "state", "assumed_delivered", "shipped", "delivered",
          "expected_from", "expected", "return_started", "return_deadline", "return_how", "return_dropped",
          "closed", "track", "mail", "ordered", "price"]
STATES = ["ordered", "shipped", "out", "delivered", "return_started", "return_dropped", "return_done", "refunded"]
DATES = ["assumed_delivered", "shipped", "delivered", "expected_from", "expected", "return_started",
         "return_deadline", "return_dropped", "closed", "ordered"]


def main():
    args = sys.argv[1:]
    data = Path("tracker-data")
    if "--data" in args:
        i = args.index("--data"); data = Path(args[i + 1]); del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    items = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    if isinstance(items, dict) and "items" in items:
        items = items["items"]
    problems, warns, rows = [], [], []
    for n, it in enumerate(items, 1):
        label = f'item {n} ({it.get("shop", "?")}: {str(it.get("name", "?"))[:40]})'
        if not it.get("shop") or not it.get("name"):
            problems.append(f"{label}: needs shop and name")
        st = it.get("state", "")
        if st not in STATES:
            problems.append(f"{label}: state '{st}' must be one of {', '.join(STATES)}")
        for k in DATES:
            v = str(it.get(k, "") or "")
            if v and not re.fullmatch(r"20\d\d-\d\d-\d\d", v):
                problems.append(f"{label}: {k} '{v}' must look like 2026-11-24")
            elif v:
                try:
                    dt.date.fromisoformat(v)
                except ValueError:
                    problems.append(f"{label}: {k} '{v}' is not a real date")
        if st in ("delivered", "return_started", "return_dropped", "return_done", "refunded") and not (it.get("delivered") or it.get("assumed_delivered") or it.get("shipped")):
            warns.append(f"{label}: no delivered or shipped date, so no 'about' return deadline for it")
        if st in ("return_done", "refunded", "return_dropped") and not (it.get("closed") or it.get("return_dropped")):
            warns.append(f"{label}: no closed / return_dropped date, so it may not show under Done")
        price = it.get("price", "")
        if price not in ("", None):
            try:
                price = round(float(str(price).replace("€", "").replace("$", "").replace("£", "").replace(",", ".").strip()), 2)
            except ValueError:
                problems.append(f"{label}: price '{price}' must be a number like 49.95"); price = ""
        row = [str(it.get(k, "") or "") for k in FIELDS]
        row[FIELDS.index("price")] = price if price not in (None,) else ""
        rows.append(row)
    if problems:
        print("NOT SAVED. Fix these and run again:")
        for p in problems:
            print("  - " + p)
        sys.exit(1)
    for w in warns:
        print("  note: " + w)
    data.mkdir(parents=True, exist_ok=True)
    old = data / "items.json"
    keep = json.loads(old.read_text(encoding="utf-8")) if old.exists() else {}
    out = {"synced": dt.date.today().isoformat(), "inbox": keep.get("inbox", ""), "fields": FIELDS, "rows": rows}
    old.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    counts = {s: sum(1 for r in rows if r[5] == s) for s in STATES}
    print(f"saved {len(rows)} items · " + " · ".join(f"{k} {v}" for k, v in counts.items() if v))
    long = sorted({r[1] for r in rows if len(r[1]) > 38})
    names = json.loads((data / "names.json").read_text(encoding="utf-8")) if (data / "names.json").exists() else {}
    missing = [n for n in long if n not in names]
    if missing:
        print("long names with no short name yet (add plain short names to names.json):")
        for n in missing:
            print("  " + n)


if __name__ == "__main__":
    main()

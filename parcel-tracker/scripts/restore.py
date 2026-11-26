#!/usr/bin/env python3
"""Gets the tracker's data back out of an old tracker.html (it is stored inside the page).

  python3 restore.py tracker.html --data tracker-data

Use it when the person attaches last week's tracker.html in a new chat: their items, short names,
return windows, keep / send back choices and photos come back, then you only add the new emails.
"""
import json
import re
import sys
from pathlib import Path

args = sys.argv[1:]
data = Path("tracker-data")
if "--data" in args:
    i = args.index("--data"); data = Path(args[i + 1]); del args[i:i + 2]
if not args:
    sys.exit(__doc__)
page = Path(args[0]).read_text(encoding="utf-8")
m = re.search(r'<script type="application/json" id="tracker-data">(.*?)</script>', page, re.S)
if not m:
    sys.exit("No saved data in this page (it may be a film-mode page or an older version). Start fresh instead.")
saved = json.loads(m.group(1).replace("<\\/", "</"))
data.mkdir(parents=True, exist_ok=True)
for name, value in saved.items():
    if value:
        (data / name).write_text(json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8")
rows = saved.get("items.json", {}).get("rows", [])
print(f"restored {len(rows)} items, synced {saved.get('items.json', {}).get('synced', '?')}, into {data}")

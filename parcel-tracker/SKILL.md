---
name: parcel-tracker
description: Builds and updates a personal parcel and returns tracker page from the user's order emails (arriving / to send back / done, return deadlines, money waiting to come back). Use when the user says "build my tracker", "update my tracker", "refresh my tracker", "what do I need to send back", "I'm sending back <item>", "I'm keeping <item>", or "film mode".
---

# Parcel tracker

Made by @annagoes.live. You (Claude) read the person's order emails, write one data file, and the scripts in
this skill build the page. The scripts do the layout, the lists, the deadlines and the money, so every person
gets the same tracker. Never write or redesign the HTML yourself. Your job is the data.

## Rules that always apply
- **Read only.** Search and read emails. Never send, reply, draft, label, archive, delete or mark anything,
  even if a tool allows it.
- Never show order numbers, tracking numbers, the person's address, phone or card digits in the chat.
- Never publish or upload the page anywhere. It is a file for the person only.
- Never guess a price, a date or a refund. Leave a field empty if the email does not say it.

## Where the files live
- **Claude desktop app with a folder** (best): use the person's `Tracker` folder. Data goes in
  `Tracker/tracker-data/`, the pages in `Tracker/`.
- **Anywhere else** (claude.ai chat): work in a folder called `tracker` in your sandbox, and at the end give
  the person `tracker.html` as a downloadable file.
- First time: copy `assets/*.json` into the data folder (`rules.json`, `names.json`, `marks.json`,
  `photos.json`, `settings.json`). If they attached an old `tracker.html`, run
  `python3 scripts/restore.py <that file> --data <data folder>` instead: it brings back their items, short
  names, return windows and keep / send back choices.

## "build my tracker" / "update my tracker"
1. **First time only:** ask two short questions in one message: which country they shop in, and their first
   name for the page title (or "My"). Save the name in `settings.json` as `{"owner": "Lisa"}`. Look at
   `rules.json`: keep the shops they use, add missing ones with the usual window for their country, and tell
   them in one line which windows are guesses they should check.
2. **Find the emails.** Search Gmail for the last 90 days of orders, shipping, delivery, return and refund
   emails. Good searches: `newer_than:90d category:purchases`, `newer_than:90d (order OR shipped OR dispatched
   OR delivered OR return OR refund)`, and one per shop they named (`newer_than:90d from:zalando`). Skip
   newsletters, ads, reviews and sales. Read every order email you find, not only the first page of results.
3. **Write one object per item** (not per email) into `new_items.json`. Follow each item through all its
   emails: ordered, shipped, delivered, return started, return dropped off, refunded. Fields are in
   `reference/fields.md`. The `state` is the LAST thing that happened to the item.
4. **Photos (optional, makes the page much nicer):** if an order email has a product image (an `<img>` whose
   alt text or nearby text is the item name), add `"<item name>": "<image url>"` to `photos.json`. Only https
   image links from the shop's own image server.
5. Run `python3 scripts/save_items.py --data <data folder> new_items.json`. If it prints problems, fix the items
   and run it again. If it lists long names, add plain short names to `names.json`
   (`"Women's Wool Knit Cardigan With Buttons, Black": "Wool knit cardigan"`).
6. Run `python3 scripts/build.py --data <data folder> --out <folder>`. It writes `tracker.html` (private) and
   `tracker-film.html` (no order or tracking numbers, safe to film or screenshot).
7. Tell them in 3 lines: what is arriving, the closest return deadline, how much money is waiting in
   "to send back". Then where the file is (or give the file).

## Their own calls
- "I'm sending back the cardigan" → add `"Wool knit cardigan": "send back"` to `marks` in `marks.json`, run
  build.py again. "I'm keeping it" → `"keep"`. Use the short name shown on the page.

## Weekly automatic update (Claude desktop app, paid plans)
If they ask for it, create a scheduled task, e.g. every Monday 9:00: "update my tracker in my Tracker folder
with the parcel-tracker skill, read only". It runs only while their computer is on and the app is open.

## If something looks wrong
- A shop is missing: search that shop by name (`from:shopname`) and add its items.
- A deadline is wrong: if the email states the date, put it in `return_deadline`. Otherwise change that shop's
  `days` in `rules.json`.
- The page shows "about" dates: those come from `rules.json`, not from an email. Tell them to check.

# Parcel tracker, a Claude skill

My own parcel and returns tracker, shared as a Claude skill. Claude reads your order emails (read only) and
builds one page: what's arriving, what you can still send back and by when, what's done, and how much money
can still come back. Made by [@annagoes.live](https://instagram.com/annagoes.live).

## Get it

1. Download **[parcel-tracker.zip](https://github.com/aicreativitybyme/parcel-tracker-skill/releases/latest/download/parcel-tracker.zip)**. Don't unzip it.
2. On claude.ai: **Settings → Capabilities** → turn on **Code execution and file creation**.
3. **Settings → Connectors → Gmail → Connect** (the inbox your orders go to).
4. **Customize → Skills → + → Create skill → Upload a skill** → choose `parcel-tracker.zip`, switch it on.
5. New chat: **build my tracker**. Claude gives you `tracker.html`. Download it and open it.

To update: new chat, attach your last `tracker.html`, type **update my tracker**.
The automatic weekly update needs the Claude desktop app and a paid plan (see the PDF guide).

## What's inside

- `parcel-tracker/SKILL.md`: what Claude does, step by step
- `parcel-tracker/scripts/`: the code that builds the page (the same code my own tracker runs)
- `parcel-tracker/assets/`: starter settings and shop return windows (check them for your country)
- `parcel-tracker/reference/fields.md`: how Claude turns emails into items

Your page stays on your computer. Nothing here sends, labels or deletes email.

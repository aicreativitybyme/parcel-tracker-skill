"""The look of the shopping tracker. build.py does the data; this file only draws it.

Nothing private is added here: in film mode build.py has already blanked order, track and mail,
and this file only prints those fields when film is False.
"""
import datetime as dt
import html


def d(s):
    return dt.date.fromisoformat(s) if s else None


def nice_date(x):
    return x.strftime("%a, %b ") + str(x.day)


def short_date(x):
    return x.strftime("%b ") + str(x.day)


def esc(s):
    return html.escape(s or "")


def track_url(it):
    t = it["track"]
    if t == "amz" and it["order"]:
        return "https://www.amazon.de/your-orders/order-details?orderID=" + it["order"]
    if t.startswith("H"):
        return "https://www.myhermes.de/empfangen/sendungsverfolgung/sendungsinformation#" + t
    if t.isdigit():
        return "https://www.dhl.de/de/privatkunden/pakete-empfangen/verfolgen.html?piececode=" + t
    return ""


def tone_for(n):
    return "urgent" if n <= 3 else "soon" if n <= 7 else "calm"


def private_bar(it, kind, film, inbox):
    if film:
        return ""
    links = []
    tu = track_url(it)
    if tu and kind == "arriving":
        links.append(f'<a href="{esc(tu)}" target="_blank">Track →</a>')
    if it["mail"]:
        links.append(f'<a href="https://mail.google.com/mail/u/?authuser={esc(inbox)}#all/{esc(it["mail"])}" target="_blank">Email →</a>')
    order = f'<span class="order">Order {esc(it["order"])}</span>' if it["order"] else ""
    return f'<div class="private">{order}{"".join(links)}</div>'


def photo(it, cls=""):
    if it.get("photo"):
        return (f'<div class="ph {cls}"><img src="{esc(it["photo"])}" alt="{esc(it["title"])}" '
                f'referrerpolicy="no-referrer" draggable="false" '
                f'onerror="this.parentNode.classList.add(\'ph-empty\');this.outerHTML=\'<span>{esc(it["shop"][:1])}</span>\'"></div>')
    return f'<div class="ph ph-empty {cls}"><span>{esc(it["shop"][:1])}</span></div>'


def sticker(text, cls="", style=""):
    return f'<span class="sticker {cls}" style="{style}">{text}</span>'


def chip(text, cls=""):
    return f'<span class="chip {cls}">{esc(text)}</span>'


def arrival_text(it, today):
    e, ef = d(it["expected"]), d(it["expected_from"])
    if not e:
        return "On its way", ""
    n = (e - today).days
    if ef and ef != e and n >= 0:
        return f"{short_date(ef)} – {e.day}", "Arriving"
    if n < 0:
        return f"Was due {short_date(e)}", "Late"
    if n == 0:
        return "Today", "Arriving"
    if n == 1:
        return "Tomorrow", "Arriving"
    if n < 7:
        return e.strftime("%A"), "Arriving"
    return short_date(e), "Arriving"


def arriving_card(it, i, today, film, inbox):
    big, small = arrival_text(it, today)
    step = {"ordered": 1, "shipped": 2, "out": 3}.get(it["state"], 2)
    steps = "".join(f'<i class="{"on" if s <= step else ""}"></i>' for s in (1, 2, 3, 4))
    return (f'<li class="card arr" style="--i:{i}"><div class="media">{photo(it)}<div class="mb">'
            f'<div class="card-top">{chip(it["shop"])}{chip(small or "Arriving", "butter")}</div>'
            f'<div class="title">{esc(it["title"])}</div>'
            f'<div class="big">{esc(big)}</div></div></div>'
            f'<div class="steps">{steps}</div><div class="steplabels"><span>Ordered</span><span>Shipped</span><span>Out</span><span>Home</span></div>'
            f'{private_bar(it, "arriving", film, inbox)}</li>')


def return_card(it, i, today, film, inbox, kind):
    dl = it["deadline"]
    count, bar, by, tone = "", "", "", "calm"
    if dl:
        n = (dl - today).days
        tone = "late" if n < 0 else tone_for(n)
        label = "Closed" if n < 0 else "Last day" if n == 0 else "1 day left" if n == 1 else f"{n} days left"
        count = chip(label, tone)
        pct = max(0, min(100, round(100 * n / 30)))
        bar = f'<div class="window {tone}"><span style="--w:{pct}%"></span></div>'
        about = "" if it["deadline_sure"] else "about "
        by = f'<div class="by">Last day {about}{nice_date(dl)}</div>'
    detail = f'<div class="detail">{esc(it["detail"])}</div>' if it["detail"] else ""
    how = f'<div class="how">{esc(it["how"])}</div>' if it["how"] else ""
    btns = ""
    if kind == "deciding":
        btns = ('<div class="choose"><button data-act="send back">Send back <span>→</span></button>'
                '<button data-act="keep" class="ghost">Keep it</button></div>')
    if dl and tone == "urgent":
        detail += sticker("last call", "s-pill s-pink s-on-photo")
    reveal = ('<div class="reveal" aria-hidden="true"><span class="rv-send">Send back →</span>'
              '<span class="rv-keep">← Keep it</span></div>') if kind == "deciding" else ""
    return (f'<li class="card ret {kind} {tone}" style="--i:{i}" data-key="{esc(it["title"].lower())}">{reveal}<div class="face">'
            f'<div class="media">{photo(it)}<div class="mb"><div class="card-top">{chip(it["shop"])}{count}</div>'
            f'<div class="title">{esc(it["title"])}</div>{detail}</div></div>{by}{bar}{how}{btns}'
            f'{private_bar(it, kind, film, inbox)}</div></li>')


def done_row(it, i, film, inbox):
    kept = it["done_label"] == "Kept"
    check = ('<svg class="check" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11"/>'
             '<path d="M7 12.5l3.2 3.2L17 9"/></svg>')
    return (f'<li class="done-row {"kept" if kept else "back"}" style="--i:{i}"><div class="dph">{photo(it, "small")}{check}</div><div class="body">'
            f'<div class="title">{esc(it["title"])}</div><div class="meta2">{esc(it["shop"])}</div></div>'
            f'{chip(it["done_label"], "butter" if kept else "sage")}</li>')


def eur(x, cents=False):
    return ("€{:,.2f}" if cents else "€{:,.0f}").format(x).replace(",", " ")


def money_section(f):
    if not f or not f["spent"]:
        return ""
    trend = ""
    if f["prev_spent"]:
        diff = f["spent"] - f["prev_spent"]
        word = "less" if diff < 0 else "more"
        trend = f'<span class="trend {"down" if diff < 0 else "up"}">{eur(abs(diff))} {word} than {f["prev_month"]}</span>'
    top = max(v["spent"] for _, v in f["shops"]) or 1
    rows = ""
    for i, (shop, v) in enumerate(f["shops"]):
        kept = v["spent"] - v["back"]
        w = 100 * v["spent"] / top
        kp = 100 * kept / v["spent"] if v["spent"] else 0
        rows += (f'<li class="shoprow" style="--i:{i}"><div class="sr-top"><b>{esc(shop)}</b><span>{eur(v["spent"])}'
                 f' <i>· {v["n"]} items</i></span></div><div class="sr-bar" style="--w:{w:.1f}%">'
                 f'<span class="kept" style="width:{kp:.1f}%"></span><span class="sent"></span></div>'
                 f'<div class="sr-sub"><span class="k">kept {eur(kept)}</span><span class="s">sent back {eur(v["back"])}</span></div></li>')
    r = f["rate"]
    ring = (f'<svg class="ring" viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="50" class="track"/>'
            f'<circle cx="60" cy="60" r="50" class="fill" pathLength="100" style="--p:{r}"/></svg>'
            f'<div class="ring-n"><b data-count="{r}">{r}</b><i>%</i><span>sent back</span></div>')
    return f'''<section id="money" class="money"><div class="board-head"><span class="chip pink">My money · {f["month"]}</span>
<h2><span data-money="{f["spent"]:.2f}">{eur(f["spent"])}</span> ordered in {f["month"]}.</h2>
<p class="money-lead">{eur(f["back"])} went back. I really kept <b>{eur(f["kept"])}</b>. {trend}</p>
<span class="sticker s-hand" style="--rot:-6deg">not bad, right?</span></div>
<div class="money-grid">
<div class="mcard m-spent"><span class="chip">Ordered</span><b data-money="{f["spent"]:.2f}">{eur(f["spent"])}</b><small>{f["n"]} items this month</small></div>
<div class="mcard m-back"><span class="chip pink">Sent back</span><b data-money="{f["back"]:.2f}">{eur(f["back"])}</b><small>{eur(f["refunded"])} refunded{(" · " + eur(f["waiting"]) + " on its way back") if f["waiting"] >= 1 else ", all of it"}</small></div>
<div class="mcard m-kept"><span class="chip sage">Kept</span><b data-money="{f["kept"]:.2f}">{eur(f["kept"])}</b><small>what I really spent</small></div>
<div class="mcard m-open"><span class="chip butter">Can still get back</span><b data-money="{f["open"]:.2f}">{eur(f["open"])}</b><small>if I return what is still open</small></div>
<div class="mcard m-ring">{ring}</div>
<div class="mcard m-shops"><div class="ms-head"><span class="chip">By shop</span><span class="legend"><i class="k"></i>kept <i class="s"></i>sent back</span></div><ul>{rows}</ul></div>
</div></section>'''


def page(raw, lists, today, film):
    arriving, sending, deciding, done = lists
    inbox = raw.get("inbox", "")
    synced = d(raw["synced"])
    back = sending + deciding
    nxt = min((i for i in back if i["deadline"] and i["deadline"] >= today), key=lambda i: i["deadline"], default=None)
    n_ret = sum(1 for i in done if i["done_label"] != "Kept")

    # headline
    line1 = f'<span class="n" data-count="{len(arriving)}">{len(arriving)}</span> on the way.'
    line2 = (f'<span class="n" data-count="{len(back)}">{len(back)}</span> can go back.')
    if nxt:
        dn = (nxt["deadline"] - today).days
        sub = ("The next return deadline is <b>today</b>." if dn == 0 else
               "The next return deadline is <b>tomorrow</b>." if dn == 1 else
               f"The next return deadline is in <b>{dn} days</b>.")
    else:
        sub = "Nothing has to go back right now."
    sub += f" {n_ret} returns done this month."

    # floating stack on the right
    stack = []
    if nxt:
        dn = (nxt["deadline"] - today).days
        stack.append(
            f'<div class="float f1 {tone_for(dn)}">{chip("Next return", "pink")}'
            f'<div class="ticker" data-deadline="{nxt["deadline"].isoformat()}">'
            f'<span><b data-u="d">{dn}</b><i>days</i></span><span><b data-u="h">00</b><i>hrs</i></span>'
            f'<span><b data-u="m">00</b><i>min</i></span><span><b data-u="s">00</b><i>sec</i></span></div>'
            f'<div class="f-row">{photo(nxt, "tiny")}<div><div class="f-title">{esc(nxt["title"])}</div><div class="f-sub">{esc(nxt["shop"])} · last day {nice_date(nxt["deadline"])}</div></div></div>'
            f'{sticker(f"{dn} days!", "s-round s-pink", "right:-14px;top:-16px;--rot:12deg") if dn > 1 else ""}</div>')
    if arriving:
        a = arriving[0]
        big, _ = arrival_text(a, today)
        stack.append(f'<div class="float f2">{photo(a, "wide")}{chip("On the way", "butter")}<div class="f-title">{esc(a["title"])}</div>'
                     f'<div class="f-big">{esc(big)}</div></div>')
    # polaroids: something still to decide on, and something already sent back
    pol = [i for i in deciding if i.get("photo")][:1] + [i for i in done if i.get("photo") and i["done_label"] != "Kept"][:1]
    for k, it in enumerate(pol):
        cap = "still deciding" if k == 0 else "sent back"
        stack.append(f'<div class="float pola p{k + 1}"><i class="tape"></i>{photo(it, "pola-ph")}<div class="pola-cap">{cap}</div></div>')
    stack.append(f'<div class="float f3"><svg class="check" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11"/><path d="M7 12.5l3.2 3.2L17 9"/></svg>'
                 f'<div><b>{len(done)}</b> done this month</div></div>')

    def odo(n):
        cols = "".join(f'<span class="odo-col" style="--d:{d}">' + "".join(f"<i>{k}</i>" for k in range(10)) + "</span>" for d in str(n))
        return f'<span class="odo" aria-label="{n}">{cols}</span>'
    if arriving:
        a0 = arriving[0]
        big0, _ = arrival_text(a0, today)
        step0 = {"ordered": 1, "shipped": 2, "out": 3}.get(a0["state"], 2)
        arr_sub = f'{esc(a0["title"])} · {esc(big0)}'
    else:
        step0, arr_sub = 1, "nothing on its way"
    pct = {1: 8, 2: 50, 3: 72}.get(step0, 50)
    fan = [i for i in back if i.get("photo")]
    avs = "".join(f'<span class="av" style="--k:{k}"><img src="{esc(i["photo"])}" alt="" referrerpolicy="no-referrer" draggable="false" onerror="this.parentNode.remove()"></span>'
                  for k, i in enumerate(fan[:5]))
    if len(back) > 5:
        avs += f'<span class="av more" style="--k:5">+{len(back) - 5}</span>'
    if nxt:
        dn0 = (nxt["deadline"] - today).days
        back_sub = '<i class="pulse"></i>next deadline ' + ("today" if dn0 == 0 else "tomorrow" if dn0 == 1 else f"in {dn0} days")
    else:
        back_sub = "nothing waiting"
    widget = (f'<div class="widget" role="group" aria-label="today">'
              f'<div class="w-row w-arr" tabindex="0"><div class="w-num">{odo(len(arriving))}</div>'
              f'<div class="w-txt"><b>on the way</b><span>{arr_sub}</span></div>'
              f'<div class="w-viz track" style="--p:{pct}%"><span class="t-line"><span class="t-fill"></span></span>'
              f'<i class="t-stop" style="left:0"></i><i class="t-stop" style="left:50%"></i><i class="t-stop end" style="left:100%"></i>'
              f'<span class="parcel"></span><span class="t-lab l0">ordered</span><span class="t-lab l1">shipped</span><span class="t-lab l2">home</span></div></div>'
              f'<div class="w-row w-back" tabindex="0"><div class="w-num pink">{odo(len(back))}</div>'
              f'<div class="w-txt"><b>can go back</b><span>{back_sub}</span></div>'
              f'<div class="w-viz fan">{avs}</div></div></div>')

    arr_html = "".join(arriving_card(it, i, today, film, inbox) for i, it in enumerate(arriving)) or '<li class="empty">Nothing on its way.</li>'
    send_html = "".join(return_card(it, i, today, film, inbox, "sending") for i, it in enumerate(sending))
    dec_html = "".join(return_card(it, i + len(sending), today, film, inbox, "deciding") for i, it in enumerate(deciding))
    shown = done[:12]
    done_html = "".join(done_row(it, i, film, inbox) for i, it in enumerate(shown)) or '<li class="empty">Nothing closed yet.</li>'
    if len(done) > len(shown):
        done_html += f'<li class="empty more">+ {len(done) - len(shown)} more this month</li>'

    toggle = ('<a class="pill-dark ghosty" href="tracker.html">Exit film mode</a>' if film
              else '<a class="pill-dark" href="tracker-film.html">Film mode <span>→</span></a>')
    return TEMPLATE.format(
        owner=html.escape(raw.get("owner", "My") if raw.get("owner", "My").lower() in ("my", "our") else raw.get("owner") + "'s", quote=False),
        title="Shopping desk" + (" · film" if film else ""),
        css=CSS, js=JS, film_class="film" if film else "",
        today=today.strftime("%a · %b ") + str(today.day), updated=nice_date(synced), toggle=toggle,
        line1=line1, line2=line2, sub=sub, stack="".join(stack), widget=widget,
        hero_sticker=(sticker(f'{eur(raw["finance"]["open"])}<small>can still come back</small>', "s-burst s-butter", "--rot:-10deg")
                      if raw.get("finance") and raw["finance"]["open"] >= 1 else ""),
        n_arr=len(arriving), n_back=len(back), n_done=len(done),
        arr=arr_html, send=send_html, dec=dec_html or '<li class="empty">No open return windows.</li>',
        dec_hidden="" if deciding else " hidden", done=done_html, money=money_section(raw.get("finance")),
        done_sub=f"{n_ret} sent back · {len(done) - n_ret} kept",
    )


CSS = """
:root{--paper:#FBF8F1;--white:#FFFFFF;--ink:#1F2219;--ink2:#4A5040;--ink3:#8A8F7C;--ink4:#B9BCAE;--line:#ECE8DC;
--butter:#F5E9B8;--butter1:#FDF8E6;--butter6:#8F7C2E;--pink:#F7CFD3;--pink1:#FDF0F1;--pink6:#B44E5A;
--sage:#A9B98F;--sage1:#EEF2E6;--sage6:#5E6D48;--out:cubic-bezier(.23,1,.32,1);
--sh:0 1px 2px rgba(31,34,25,.04),0 18px 40px -22px rgba(31,34,25,.28)}
*{box-sizing:border-box}
html{background:var(--paper)}
body{margin:0;color:var(--ink);font:15px/1.5 Manrope,system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums;
background:radial-gradient(1200px 420px at 50% -120px,rgba(247,207,211,.55),transparent 70%),var(--paper);min-height:100vh}
a{color:inherit}
.wrap{max-width:1180px;margin:0 auto;padding:0 32px 40px}

/* nav */
nav{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:22px 0}
.word{font:800 15px Poppins,sans-serif;letter-spacing:-.02em;white-space:nowrap}
.word small{font:700 10.5px Manrope,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--ink3);margin-left:10px}
.links{display:flex;gap:26px;font-weight:700;font-size:14px;color:var(--ink2)}
.links a{text-decoration:none}
.pill-dark{display:inline-flex;align-items:center;gap:8px;background:var(--ink);color:var(--paper);text-decoration:none;font:800 13px Manrope,sans-serif;padding:10px 16px;border-radius:999px;white-space:nowrap;transition:transform .16s var(--out)}
.pill-dark:active{transform:scale(.97)}
.pill-dark.ghosty{background:transparent;color:var(--ink4);font-weight:600;padding:10px 0}

/* hero */
.hero{display:grid;grid-template-columns:1.15fr 1fr;gap:40px;align-items:center;padding:46px 0 56px}
.chip{display:inline-flex;align-items:center;font:800 10.5px/1 Manrope,sans-serif;letter-spacing:.14em;text-transform:uppercase;padding:6px 9px;border-radius:999px;background:var(--white);color:var(--ink2);box-shadow:inset 0 0 0 1px var(--line);white-space:nowrap}
.chip.pink{background:var(--pink);color:var(--pink6);box-shadow:none}
.chip.butter{background:var(--butter);color:var(--butter6);box-shadow:none}
.chip.sage{background:var(--sage1);color:var(--sage6);box-shadow:none}
.chip.urgent,.chip.late{background:var(--pink);color:var(--pink6);box-shadow:none}
.chip.soon{background:var(--butter);color:var(--butter6);box-shadow:none}
.chip.calm{background:var(--sage1);color:var(--sage6);box-shadow:none}
.hero h1{margin:18px 0 0;font:800 clamp(48px,6.3vw,88px)/.92 Poppins,system-ui,sans-serif;letter-spacing:-.05em}
.hero h1 .l{display:block}
.hero h1 .n{display:inline-block;min-width:.6em}
.hero h1 .l2 .n{color:var(--pink6)}
.lead{margin:22px 0 0;max-width:30em;font-size:17px;line-height:1.55;color:var(--ink2)}
.lead b{color:var(--ink)}
.cta{display:flex;gap:12px;align-items:center;margin-top:26px;flex-wrap:wrap}
.cta .soft{font-weight:700;font-size:13.5px;color:var(--ink3);display:inline-flex;align-items:center;gap:8px}
.cta .soft::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--sage)}

.stack{position:relative;height:550px}
.float{position:absolute;background:var(--white);border-radius:22px;box-shadow:var(--sh);padding:18px;animation:drop .8s var(--out) both}
.f1{width:330px;right:40px;top:10px;transform:rotate(-3deg);animation-delay:.15s;--r:-3deg}
.f2{width:250px;left:0;top:220px;transform:rotate(4deg);animation-delay:.3s;--r:4deg}
.f3{left:270px;right:auto;bottom:-4px;display:flex;align-items:center;gap:10px;padding:12px 16px 12px 12px;border-radius:999px;transform:rotate(-2deg);animation-delay:.45s;--r:-2deg;font-weight:700;color:var(--ink2)}
.f3 b{font:800 18px Poppins,sans-serif;color:var(--ink)}.f3{white-space:nowrap}
.f-title{font:800 18px/1.25 Poppins,sans-serif;letter-spacing:-.02em;margin-top:12px}
.f-sub{font-size:13px;color:var(--ink3);font-weight:600;margin-top:3px}
.f-big{font:800 34px/1 Poppins,sans-serif;letter-spacing:-.04em;margin-top:8px;color:var(--butter6)}
.ticker{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:14px}
.ticker span{background:var(--paper);border-radius:12px;text-align:center;padding:9px 0 7px}
.ticker span:first-child{background:var(--pink1)}
.ticker b{display:block;font:800 30px/1 Poppins,sans-serif;letter-spacing:-.03em}
.f1.urgent .ticker span:first-child b{color:var(--pink6)}
.ticker i{font:800 9.5px Manrope,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--ink3);font-style:normal}
.ticker b.tick{animation:tick .35s var(--out)}

/* board with folder tabs */
.board-head{text-align:center;margin:10px 0 24px}
.board-head h2{margin:12px 0 0;font:800 clamp(28px,3.4vw,40px)/1.05 Poppins,sans-serif;letter-spacing:-.04em}
.tabs{display:flex;gap:4px;padding-left:22px;position:relative;z-index:1;overflow-x:auto;scrollbar-width:none}
.tab{border:0;font:800 11px Manrope,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--ink3);background:transparent;padding:12px 16px 10px;border-radius:14px 14px 0 0;cursor:pointer;white-space:nowrap;transition:background-color .2s ease,color .2s ease}
.tab[aria-selected=true]{background:var(--butter1);color:var(--ink)}
.tab b{color:var(--ink4);margin-left:6px}
.tab[aria-selected=true] b{color:var(--butter6)}
.board{background:var(--butter1);border-radius:26px;padding:22px;box-shadow:inset 0 0 0 1px rgba(143,124,46,.08)}
.lanes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;align-items:start}
.lane-head{display:flex;align-items:baseline;justify-content:space-between;padding:0 4px 12px}
.lane-head h3{margin:0;font:800 11px Manrope,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--ink2)}
.lane-head .num{font:800 30px/1 Poppins,sans-serif;letter-spacing:-.04em}
.lane.send .num{color:var(--pink6)}.lane.arr .num{color:var(--butter6)}.lane.done .num{color:var(--sage6)}
.lane-sub{font-size:12.5px;color:var(--ink3);font-weight:600;padding:0 4px 10px;margin-top:-6px}
ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.card{background:var(--white);border-radius:18px;padding:14px 15px 15px;box-shadow:0 1px 2px rgba(31,34,25,.05),0 10px 24px -18px rgba(31,34,25,.3);animation:rise .55s var(--out) both;animation-delay:calc(var(--i)*55ms + var(--lane,0ms) + 300ms)}
.lane.send{--lane:100ms}.lane.done{--lane:200ms}
.card-top{display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap}
.title{font:700 16px/1.3 Manrope,sans-serif;margin-top:10px;letter-spacing:-.01em}
.big{font:800 26px/1 Poppins,sans-serif;letter-spacing:-.04em;margin-top:8px}
.detail{color:var(--ink3);font-size:13px;font-weight:600;margin-top:2px}
.by{font-weight:800;font-size:13.5px;margin-top:8px}
.how{color:var(--ink3);font-size:12.5px;margin-top:6px;line-height:1.45}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin-top:12px}
.steps i{height:5px;border-radius:3px;background:var(--line)}
.steps i.on{background:var(--butter)}
.steps i.on:nth-child(2){background:#E8D47F}
.steps i.on:nth-child(3){background:var(--sage)}
.steplabels{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin-top:5px;font-size:10px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--ink4)}
.window{height:5px;border-radius:3px;background:var(--line);margin-top:9px;overflow:hidden}
.window span{display:block;height:100%;width:var(--w);border-radius:3px;background:var(--sage);transform-origin:left;animation:grow .9s var(--out) both;animation-delay:calc(var(--i)*55ms + 600ms)}
.window.urgent span,.window.late span{background:#E8A1A9}
.window.soon span{background:#E8D47F}
.card.ret.urgent{box-shadow:inset 0 0 0 1.5px var(--pink),0 10px 24px -18px rgba(180,78,90,.5)}
.card.sending{box-shadow:inset 0 0 0 2px var(--pink6)}
.divider{display:flex;align-items:center;gap:10px;margin:14px 4px 10px;font:800 10.5px Manrope,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--ink3)}
.divider::after{content:"";flex:1;height:1px;background:var(--line)}
.sending-list:empty{display:none}
.choose{display:flex;gap:8px;margin-top:12px}
button{font:800 12.5px Manrope,sans-serif;border:0;border-radius:999px;padding:8px 14px;background:var(--ink);color:var(--paper);cursor:pointer;transition:transform .16s var(--out),background-color .2s ease}
button.ghost{background:transparent;color:var(--ink2);box-shadow:inset 0 0 0 1.5px var(--line)}
button:active{transform:scale(.97)}
@media (hover:hover) and (pointer:fine){button:not(.tab):hover{background:#3A3F31}button.ghost:hover{background:var(--paper)}}
.done-row{display:flex;align-items:center;gap:12px;background:var(--white);border-radius:16px;padding:11px 12px;animation:rise .5s var(--out) both;animation-delay:calc(var(--i)*45ms + var(--lane,0ms) + 300ms)}
.done-row .body{flex:1;min-width:0}
.done-row .title{margin:0;font-size:14.5px;color:var(--ink2)}
.done-row .chip{letter-spacing:.06em;padding:5px 8px}
.meta2{font:800 10px Manrope,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--ink4);margin-top:3px}
.check{flex:none;width:24px;height:24px}
.check circle{fill:var(--sage1)}
.check path{fill:none;stroke:var(--sage6);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:16;stroke-dashoffset:16;animation:draw .5s var(--out) forwards;animation-delay:calc(var(--i,0)*45ms + 800ms)}
.done-row.kept .check circle{fill:var(--butter)}
.done-row.kept .check path{stroke:var(--butter6)}
.empty{color:var(--ink3);font-size:13.5px;padding:8px 4px}
.more{font-weight:700}
.lane[hidden]{display:none}
.private{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:10px;padding-top:9px;border-top:1px dashed var(--line);font-size:12px}
.private a{font-weight:800;text-decoration:none;color:var(--ink)}
.order{color:var(--ink4);margin-right:auto}

/* footer bar */
.foot{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-top:22px;padding:14px 18px;background:var(--white);border-radius:999px;box-shadow:inset 0 0 0 1px var(--line);font-size:13.5px;color:var(--ink2)}
.foot b{color:var(--ink)}
.foot .chip{background:var(--sage1);color:var(--sage6);box-shadow:none}

@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes drop{from{opacity:0;transform:translateY(16px) rotate(0deg) scale(.97)}to{opacity:1;transform:rotate(var(--r))}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes tick{from{opacity:.35;transform:translateY(-4px)}to{opacity:1;transform:none}}

/* ---- apple-style effects ---- */
nav{position:sticky;top:0;z-index:20;margin:0 -32px;padding:16px 32px;background:rgba(251,248,241,.62);-webkit-backdrop-filter:blur(18px) saturate(180%);backdrop-filter:blur(18px) saturate(180%);transition:box-shadow .3s ease}
nav.scrolled{box-shadow:0 1px 0 rgba(255,255,255,.7) inset,0 10px 30px -18px rgba(31,34,25,.35)}
.float{touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none;will-change:transform}
.float.grab{cursor:grabbing;box-shadow:0 2px 4px rgba(31,34,25,.06),0 34px 60px -24px rgba(31,34,25,.45)}
@keyframes drop{from{opacity:0;filter:blur(12px);transform:translateY(22px) rotate(0deg) scale(.94)}to{opacity:1;filter:blur(0);transform:rotate(var(--r))}}
@keyframes rise{from{opacity:0;filter:blur(6px);transform:translateY(12px) scale(.985)}to{opacity:1;filter:blur(0);transform:none}}
.tabs{position:relative}
.tab{position:relative;z-index:1;background:transparent!important}
.tab-ind{position:absolute;left:0;bottom:0;height:100%;width:0;background:var(--butter1);border-radius:14px 14px 0 0;z-index:0;will-change:transform}
.lane{transition:opacity .25s ease,transform .35s var(--out)}
.lane.enter{opacity:0;transform:translateY(8px)}
.card.ret{padding:0;background:transparent;position:relative;overflow:hidden;box-shadow:none}
.card.ret .face{position:relative;z-index:1;background:var(--white);border-radius:18px;padding:14px 15px 15px;box-shadow:0 1px 2px rgba(31,34,25,.05),0 10px 24px -18px rgba(31,34,25,.3);touch-action:pan-y;will-change:transform}
.card.ret.urgent .face{box-shadow:inset 0 0 0 1.5px var(--pink),0 10px 24px -18px rgba(180,78,90,.5)}
.card.sending .face{box-shadow:inset 0 0 0 2px var(--pink6)}
.card.ret.urgent,.card.sending{box-shadow:none}
.reveal{position:absolute;inset:0;border-radius:18px;display:flex;justify-content:space-between;align-items:center;padding:0 20px;font:800 12px Manrope,sans-serif;letter-spacing:.12em;text-transform:uppercase;background:var(--pink);color:var(--pink6)}
.reveal.left{background:var(--butter);color:var(--butter6)}
.reveal span{opacity:var(--o,0);transform:scale(calc(.9 + var(--o,0)*.1));transition:opacity .1s linear}
.reveal .rv-keep{display:none}.reveal.left .rv-keep{display:block}.reveal.left .rv-send{display:none}
.hint{display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:700;color:var(--ink3);margin:-4px 4px 10px}
.hint i{font-style:normal;display:inline-block;animation:nudge 2.4s var(--out) infinite}
@keyframes nudge{0%,60%,100%{transform:none}70%{transform:translateX(5px)}80%{transform:translateX(-4px)}90%{transform:translateX(2px)}}
.card:active{transition:transform .1s ease-out}
.card.arr:active,.done-row:active{transform:scale(.985)}
.pop{animation:pop .45s var(--out)}
@keyframes pop{0%{transform:scale(.96)}60%{transform:scale(1.02)}100%{transform:none}}
@media (prefers-reduced-transparency:reduce){nav{background:var(--paper);backdrop-filter:none;-webkit-backdrop-filter:none}}
@media (max-width:520px){nav{margin:0 -16px;padding:12px 16px}}


/* ---- money ---- */
.money{margin:10px 0 64px;scroll-margin-top:80px}
.money-lead{margin:12px auto 0;max-width:34em;color:var(--ink2);font-size:16px}
.money-lead b{color:var(--sage6)}
.trend{display:inline-block;margin-left:6px;font-weight:800;font-size:13px;padding:3px 9px;border-radius:999px}
.trend.down{background:var(--sage1);color:var(--sage6)}.trend.up{background:var(--pink1);color:var(--pink6)}
.money-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.mcard{background:var(--white);border-radius:22px;padding:18px;box-shadow:0 1px 2px rgba(31,34,25,.05),0 14px 32px -22px rgba(31,34,25,.3);animation:rise .6s var(--out) both;animation-delay:.2s}
.mcard>b{display:block;font:800 clamp(30px,3.4vw,44px)/1 Poppins,sans-serif;letter-spacing:-.045em;margin:16px 0 6px}
.mcard small{color:var(--ink3);font-weight:600;font-size:12.5px}
.m-back>b{color:var(--pink6)}.m-kept>b{color:var(--sage6)}.m-open>b{color:var(--butter6)}
.m-back{background:var(--pink1)}.m-kept{background:var(--sage1)}.m-open{background:var(--butter1)}
.m-ring{grid-column:span 1;display:flex;align-items:center;justify-content:center;position:relative;min-height:190px}
.ring{width:150px;height:150px;transform:rotate(-90deg)}
.ring circle{fill:none;stroke-width:12;stroke-linecap:round}
.ring .track{stroke:var(--sage1)}
.ring .fill{stroke:var(--pink);stroke-dasharray:100;stroke-dashoffset:calc(100 - var(--p));animation:ring 1.4s var(--out) both;animation-delay:.5s}
@keyframes ring{from{stroke-dashoffset:100}}
.ring-n{position:absolute;text-align:center;line-height:1}
.ring-n b{font:800 40px Poppins,sans-serif;letter-spacing:-.04em;color:var(--pink6)}
.ring-n i{font:800 18px Poppins,sans-serif;font-style:normal;color:var(--pink6)}
.ring-n span{display:block;margin-top:6px;font:800 10px Manrope,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--ink3)}
.m-shops{grid-column:span 3}
.ms-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.legend{display:flex;gap:8px;align-items:center;font-size:12px;font-weight:700;color:var(--ink3)}
.legend i{width:10px;height:10px;border-radius:3px;display:inline-block}
.legend .k,.sr-bar .kept{background:var(--sage)}.legend .s,.sr-bar .sent{background:var(--pink)}
.shoprow{animation:rise .5s var(--out) both;animation-delay:calc(var(--i)*70ms + .4s)}
.shoprow+.shoprow{margin-top:12px}
.sr-top{display:flex;justify-content:space-between;align-items:baseline;font-size:14px}
.sr-top b{font-weight:800}.sr-top span{font:800 15px Poppins,sans-serif;letter-spacing:-.02em}.sr-top i{font:600 12px Manrope,sans-serif;font-style:normal;color:var(--ink3)}
.sr-bar{height:12px;width:var(--w);border-radius:6px;overflow:hidden;display:flex;margin-top:6px;background:var(--pink);transform-origin:left;animation:grow 1s var(--out) both;animation-delay:calc(var(--i)*70ms + .5s)}
.sr-bar .sent{flex:1}
.sr-sub{display:flex;gap:12px;font-size:12px;font-weight:700;margin-top:5px}
.sr-sub .k{color:var(--sage6)}.sr-sub .s{color:var(--pink6)}
@media (max-width:860px){.money-grid{grid-template-columns:1fr 1fr}.m-shops{grid-column:span 2}.m-ring{grid-column:span 2}}


/* ---- photos ---- */
.ph{flex:none;width:72px;height:72px;border-radius:14px;background:#fff;box-shadow:inset 0 0 0 1px var(--line);overflow:hidden;display:flex;align-items:center;justify-content:center;position:relative}
.ph img{width:100%;height:100%;object-fit:contain;padding:6px;display:block;transition:transform .35s var(--out)}
.ph-empty{background:var(--sage1);box-shadow:none}.ph-empty span{font:800 26px Poppins,sans-serif;color:var(--sage6)}
@media (hover:hover) and (pointer:fine){.card:hover .ph img{transform:scale(1.08) rotate(-2deg)}}
.media{display:flex;gap:12px;align-items:flex-start}.mb{flex:1;min-width:0}
.media .title{margin-top:8px}
.ph.small{width:40px;height:40px;border-radius:10px}.ph.small img{padding:3px}
.dph{position:relative;flex:none}.dph .check{position:absolute;right:-6px;bottom:-6px;width:20px;height:20px;filter:drop-shadow(0 1px 1px rgba(31,34,25,.15))}
.ph.tiny{width:48px;height:48px;border-radius:12px}
.f-row{display:flex;gap:12px;align-items:center;margin-top:12px}.f-row .f-title{margin-top:0}
.ph.wide{width:100%;height:120px;border-radius:14px;margin-bottom:12px;background:var(--paper)}
.f2{width:260px}
.pola{background:#fff;padding:10px 10px 0;border-radius:6px;width:150px;box-shadow:0 2px 4px rgba(31,34,25,.06),0 22px 40px -22px rgba(31,34,25,.4)}
.pola .ph.pola-ph{width:100%;height:130px;border-radius:2px;box-shadow:none;background:var(--paper)}
.pola-cap{font:600 22px/1 Caveat,cursive;color:var(--ink2);text-align:center;padding:9px 0 11px}
.tape{position:absolute;left:50%;top:-12px;width:66px;height:22px;margin-left:-33px;background:rgba(245,233,184,.85);transform:rotate(-4deg);box-shadow:0 1px 2px rgba(31,34,25,.08)}
.p2 .tape{background:rgba(247,207,211,.85);transform:rotate(5deg)}
.p1{left:auto;right:-6px;top:200px;--r:6deg;transform:rotate(6deg);animation-delay:.55s;z-index:0}
.p2{left:-40px;top:-14px;--r:-9deg;transform:rotate(-9deg);animation-delay:.65s;z-index:0;width:130px}
.p2 .ph.pola-ph{height:110px}
.f1,.f2,.f3{z-index:1}

/* ---- stickers ---- */
.sticker{position:absolute;z-index:3;display:inline-flex;align-items:center;justify-content:center;flex-direction:column;text-align:center;
font:800 13px/1.05 Poppins,sans-serif;letter-spacing:-.01em;transform:rotate(var(--rot,0deg));pointer-events:none;opacity:0}
.sticker.in{animation:slap .55s cubic-bezier(.2,1.6,.4,1) both}
html.still .sticker{opacity:1}
@keyframes slap{0%{opacity:0;transform:rotate(calc(var(--rot,0deg) - 14deg)) scale(1.6)}60%{opacity:1}100%{opacity:1;transform:rotate(var(--rot,0deg)) scale(1)}}
.s-pink{background:var(--pink);color:var(--pink6)}
.s-butter{background:var(--butter);color:var(--butter6)}
.s-sage{background:var(--sage);color:#fff}
.s-round{width:74px;height:74px;border-radius:50%;box-shadow:0 8px 18px -8px rgba(180,78,90,.55),inset 0 0 0 3px rgba(255,255,255,.55);font-size:15px}
.s-burst{width:150px;height:150px;font-size:26px;letter-spacing:-.04em;
clip-path:polygon(50% 0%,57% 12%,69% 4%,72% 17%,85% 14%,83% 27%,96% 30%,89% 41%,100% 50%,89% 59%,96% 70%,83% 73%,85% 86%,72% 83%,69% 96%,57% 88%,50% 100%,43% 88%,31% 96%,28% 83%,15% 86%,17% 73%,4% 70%,11% 59%,0% 50%,11% 41%,4% 30%,17% 27%,15% 14%,28% 17%,31% 4%,43% 12%)}
.s-burst small{display:block;font:800 10px/1.2 Manrope,sans-serif;letter-spacing:.08em;text-transform:uppercase;margin-top:4px;max-width:90px}
.hero>div:first-child{position:relative}
.hero .s-burst{position:absolute;right:28px;top:34px;width:128px;height:128px;font-size:23px}
.s-mini{position:relative;width:88px;height:88px;font-size:13px;margin-left:auto;margin-right:10px;color:#fff}
.lane-head{align-items:center}
.s-pill{position:relative;display:inline-flex;font:800 10.5px Manrope,sans-serif;letter-spacing:.12em;text-transform:uppercase;padding:6px 10px;border-radius:6px;margin-top:8px;box-shadow:0 4px 10px -6px rgba(180,78,90,.6)}
.s-hand{position:relative;display:inline-block;margin-top:10px;font:700 30px/1 Caveat,cursive;color:var(--pink6);letter-spacing:0}
.board-head{position:relative}

/* ---- confetti ---- */
.confetti{position:fixed;left:0;top:0;width:9px;height:9px;border-radius:2px;pointer-events:none;z-index:50;will-change:transform}


@media (max-width:520px){
 .stack{height:560px}.f2{width:236px;top:330px}.f3{bottom:0}
 .p1{left:auto;right:6px;top:250px;width:130px}.p1 .ph.pola-ph{height:100px}.p2{display:none}
 .ph{width:60px;height:60px}.ph.wide{height:100px}
 .hero .s-burst{right:-4px;top:18px;width:100px;height:100px;font-size:17px}.s-burst small{font-size:8.5px;max-width:70px}
 .s-mini{width:74px;height:74px;font-size:11px}
}


/* ---- wordmark ---- */
.word{display:inline-flex;align-items:center;gap:12px;text-decoration:none;color:var(--ink);font:800 24px/1 Poppins,sans-serif;letter-spacing:-.035em;white-space:nowrap}
.word em{font-style:normal;background:linear-gradient(transparent 58%,var(--butter) 58%,var(--butter) 92%,transparent 92%);padding:0 .04em}
.mark{display:inline-grid;grid-template-columns:repeat(3,10px);gap:4px}
.mark b{width:10px;height:10px;border-radius:50%;display:block;background:var(--butter);transition:transform .3s var(--out)}
.mark b:nth-child(2){background:var(--pink)}.mark b:nth-child(3){background:var(--sage)}
@media (hover:hover) and (pointer:fine){.word:hover .mark b{transform:translateY(-3px)}.word:hover .mark b:nth-child(2){transition-delay:.04s}.word:hover .mark b:nth-child(3){transition-delay:.08s}}
@media (max-width:520px){.word{font-size:19px;gap:9px}.mark{grid-template-columns:repeat(3,8px);gap:3px}.mark b{width:8px;height:8px}}


/* ---- big name headline ---- */
.hero h1.name{margin:18px 0 0;font:800 clamp(58px,8vw,108px)/.88 Poppins,system-ui,sans-serif;letter-spacing:-.055em}
.hero h1.name .l{display:block}
.hero h1.name em{font-style:normal;padding:0 .04em;background:linear-gradient(var(--butter),var(--butter)) no-repeat 0 88%/0% 36%;transition:background-size 1.1s var(--out) .35s}
html.ready .hero h1.name em,html.still .hero h1.name em{background-size:100% 36%}
.word span{opacity:0;transform:translateY(6px);transition:opacity .3s ease,transform .4s var(--out)}
nav.named .word span{opacity:1;transform:none}

/* ---- today widget ---- */
.widget{margin-top:24px;background:var(--white);border-radius:24px;box-shadow:0 1px 2px rgba(31,34,25,.05),0 22px 44px -26px rgba(31,34,25,.35);max-width:520px;overflow:hidden}
.w-row{display:grid;grid-template-columns:auto minmax(0,1fr) 170px;align-items:center;gap:16px;padding:16px 20px;cursor:pointer;outline:none;transition:background-color .2s ease}
.w-row+.w-row{border-top:1px solid var(--line)}
@media (hover:hover) and (pointer:fine){.w-row:hover{background:var(--paper)}}
.w-row:active{transform:scale(.995)}
.w-num{font:800 64px/1 Poppins,sans-serif;letter-spacing:-.05em;color:var(--ink);min-width:.7em}
.w-num.pink{color:var(--pink6)}
.odo{display:inline-flex;height:1em;overflow:hidden;line-height:1;vertical-align:top}
.odo-col{display:flex;flex-direction:column;transform:translateY(0);transition:transform 1.3s cubic-bezier(.18,1.25,.3,1)}
.odo-col i{display:block;height:1em;font-style:normal}
.w-on .odo-col,html.still .odo-col{transform:translateY(calc(var(--d) * -1em))}
.w-txt b{display:block;font:800 19px/1.1 Poppins,sans-serif;letter-spacing:-.025em}
.w-txt span{display:flex;align-items:center;gap:7px;margin-top:4px;font-size:13px;font-weight:600;color:var(--ink3)}
.w-txt span i{font-style:normal;color:var(--ink4)}
.pulse{width:8px;height:8px;border-radius:50%;background:var(--pink6);flex:none;box-shadow:0 0 0 0 rgba(180,78,90,.45);animation:ping 1.8s ease-out infinite}
@keyframes ping{0%{box-shadow:0 0 0 0 rgba(180,78,90,.45)}80%,100%{box-shadow:0 0 0 9px rgba(180,78,90,0)}}

/* delivery track */
.track{position:relative;height:46px}
.t-line{position:absolute;left:0;right:0;top:20px;height:4px;border-radius:2px;background:var(--line);overflow:hidden}
.t-fill{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--butter),#E8D47F);transition:width 1.5s cubic-bezier(.3,1.15,.4,1) .35s}
.w-on .t-fill,html.still .t-fill{width:var(--p)}
.t-stop{position:absolute;top:17px;width:10px;height:10px;margin-left:-5px;border-radius:50%;background:#fff;box-shadow:inset 0 0 0 2px var(--line)}
.t-stop.end{box-shadow:inset 0 0 0 2px var(--sage);background:var(--sage1)}
.parcel{position:absolute;top:6px;left:0;width:24px;height:22px;margin-left:-12px;border-radius:5px;background:#E8D47F;box-shadow:inset 0 -3px 0 rgba(143,124,46,.25),0 6px 10px -6px rgba(143,124,46,.7);transition:left 1.5s cubic-bezier(.3,1.15,.4,1) .35s}
.parcel::before{content:"";position:absolute;left:50%;top:0;bottom:0;width:5px;margin-left:-2.5px;background:var(--pink)}
.parcel::after{content:"";position:absolute;left:3px;right:3px;top:-3px;height:4px;border-radius:2px 2px 0 0;background:#DCC56A}
.w-on .parcel,html.still .parcel{left:var(--p);animation:hop .5s var(--out) 1.75s}
@keyframes hop{0%,100%{transform:translateY(0)}40%{transform:translateY(-7px) rotate(-6deg)}70%{transform:translateY(0) rotate(2deg)}}
.t-lab{position:absolute;top:32px;font:800 9px Manrope,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--ink4)}
.t-lab.l0{left:0}.t-lab.l1{left:50%;transform:translateX(-50%)}.t-lab.l2{right:0;color:var(--sage6)}

/* photo fan */
.fan{display:flex;justify-content:flex-end;padding-right:4px}
.av{width:40px;height:40px;border-radius:50%;background:#fff;box-shadow:0 0 0 3px #fff,0 6px 12px -6px rgba(31,34,25,.4);margin-left:-12px;overflow:hidden;display:flex;align-items:center;justify-content:center;
opacity:0;transform:translateX(calc((5 - var(--k)) * 14px)) scale(.6);transition:transform .7s cubic-bezier(.2,1.45,.4,1) calc(var(--k) * 70ms + .45s),opacity .3s ease calc(var(--k) * 70ms + .45s)}
.av img{width:100%;height:100%;object-fit:contain;padding:4px}
.av.more{background:var(--pink);color:var(--pink6);font:800 13px Poppins,sans-serif}
.w-on .av,html.still .av{opacity:1;transform:none}
@media (hover:hover) and (pointer:fine){.w-back:hover .av{transform:translateY(-3px)}.w-back:hover .av:nth-child(even){transform:translateY(2px)}}

@media (max-width:520px){
 .hero h1.name{font-size:62px}
 .w-row{grid-template-columns:auto 1fr;padding:14px 16px;gap:4px 14px}
 .w-viz{grid-column:1 / -1;margin-top:6px}
 .w-num{font-size:54px}
 .fan{justify-content:flex-start;padding-left:12px}
}

html.still *,html.still *::before,html.still *::after{animation:none!important;transition:none!important}
html.still .check path{stroke-dashoffset:0}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-delay:0ms!important}}

@media (max-width:1000px){.links{display:none}.hero{grid-template-columns:1fr;gap:10px;padding:26px 0 40px}.stack{height:580px;max-width:520px}}
@media (min-width:600px) and (max-width:1000px){.stack{height:360px;max-width:none}.f1{width:56%;left:0;right:auto;top:30px}.f2{width:38%;left:auto;right:0;top:0}.f3{left:4%;bottom:0}}
@media (max-width:860px){.lanes{grid-template-columns:1fr}.board{padding:16px}}
@media (max-width:520px){
 .wrap{padding:0 16px 32px}nav{margin:0 -16px;padding:12px 16px}.word small{display:none}.pill-dark{padding:9px 13px;font-size:12px}
 .hero h1{font-size:46px}.lead{font-size:15.5px}
 .stack{height:600px;margin-top:6px}.f1{width:auto;left:10px;right:10px;top:16px}.f2{width:230px;top:262px;left:2px}.f2 .f-big{font-size:28px}.f2 .f-title{font-size:16px}.f3{bottom:0;left:auto;right:2px}.p1{top:290px!important;right:2px!important;width:128px!important}.p2{display:none}.cta .soft{display:none}
 .ticker b{font-size:26px}.board-head{margin-bottom:16px}.tabs{padding-left:12px}.tab{padding:11px 12px 9px}
 .foot{border-radius:22px}
}
"""

JS = """
(function(){
  var still=/still/.test(location.search+location.hash); if(still)document.documentElement.classList.add('still');
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- tiny spring (damping ratio + response, like Apple's) ----
  function spring(o){
    var k=Math.pow(2*Math.PI/o.response,2),c=4*Math.PI*o.damping/o.response,x=o.from,v=o.v||0,last=null,id,done=false;
    if(reduce||still){o.onUpdate(o.to,0);o.onDone&&o.onDone();return{stop:function(){}}}
    function f(ts){if(last===null)last=ts;var dt=Math.min(.032,(ts-last)/1000);last=ts;
      for(var i=0;i<4;i++){var acc=-k*(x-o.to)-c*v;v+=acc*dt/4;x+=v*dt/4}
      o.onUpdate(x,v);
      if(Math.abs(v)<4&&Math.abs(x-o.to)<.4){o.onUpdate(o.to,0);done=true;o.onDone&&o.onDone();return}
      id=requestAnimationFrame(f)}
    id=requestAnimationFrame(f);return{stop:function(){cancelAnimationFrame(id)}};
  }
  function project(v,d){d=d||.99;return (v/1000)*d/(1-d)}
  function rubber(over,dim){var c=.55;return (over*dim*c)/(dim+c*Math.abs(over))}
  function velocity(h){if(h.length<2)return{x:0,y:0};var a=h[0],b=h[h.length-1],dt=Math.max(1,b.t-a.t)/1000;return{x:(b.x-a.x)/dt,y:(b.y-a.y)/dt}}
  function buzz(){try{navigator.vibrate&&navigator.vibrate(10)}catch(e){}}

  // ---- stickers slap on when they come into view ----
  var stickers=document.querySelectorAll('.sticker');
  if(still||reduce||!('IntersectionObserver' in window)){stickers.forEach(function(s){s.style.opacity=1})}
  else{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){var el=e.target;setTimeout(function(){el.classList.add('in')},400);io.unobserve(el)}})},{threshold:.6});stickers.forEach(function(s){io.observe(s)})}

  // ---- confetti in her three colors ----
  function confetti(x,y){
    if(reduce||still)return;var cols=['#F5E9B8','#F7CFD3','#A9B98F','#E8D47F','#E8A1A9'];
    for(var i=0;i<26;i++){(function(){
      var p=document.createElement('i');p.className='confetti';p.style.background=cols[i%cols.length];if(i%3===0)p.style.borderRadius='50%';
      document.body.appendChild(p);var a=Math.random()*Math.PI*2,sp=260+Math.random()*320,vx=Math.cos(a)*sp,vy=Math.sin(a)*sp-260,px=x,py=y,rot=Math.random()*360,vr=(Math.random()-.5)*720,t0=null;
      function f(ts){if(!t0)t0=ts;var dt=1/60;vy+=900*dt;vx*=.985;px+=vx*dt;py+=vy*dt;rot+=vr*dt;var life=(ts-t0)/1000;
        p.style.transform='translate('+px+'px,'+py+'px) rotate('+rot+'deg)';p.style.opacity=Math.max(0,1-life/1.1);
        if(life<1.1)requestAnimationFrame(f);else p.remove()}
      requestAnimationFrame(f)})()}
  }

  // ---- headline swipe + today widget ----
  setTimeout(function(){document.documentElement.classList.add('ready')},60);
  document.querySelectorAll('.w-row').forEach(function(row,i){
    function play(){row.classList.remove('w-on');void row.offsetWidth;row.classList.add('w-on')}
    setTimeout(play,still?0:250+i*180);
    row.addEventListener('click',play);row.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();play()}});
  });

  // ---- frosted nav ----
  var nav=document.querySelector('nav'),nameEl=document.querySelector('h1.name');
  function onScroll(){nav.classList.toggle('scrolled',scrollY>8);nav.classList.toggle('named',nameEl?nameEl.getBoundingClientRect().bottom<70:true)}addEventListener('scroll',onScroll,{passive:true});onScroll();

  // ---- countdown ----
  var t=document.querySelector('.ticker');
  if(t){
    var end=new Date(t.dataset.deadline+'T23:59:59');
    var els={d:t.querySelector('[data-u=d]'),h:t.querySelector('[data-u=h]'),m:t.querySelector('[data-u=m]'),s:t.querySelector('[data-u=s]')};
    function pad(n){return (n<10?'0':'')+n}
    function set(el,v){if(el.textContent!==v){el.textContent=v;if(!still){el.classList.remove('tick');void el.offsetWidth;el.classList.add('tick')}}}
    function run(){var ms=Math.max(0,end-new Date()),s=Math.floor(ms/1000);
      set(els.d,String(Math.floor(s/86400)));set(els.h,pad(Math.floor(s%86400/3600)));set(els.m,pad(Math.floor(s%3600/60)));set(els.s,pad(s%60))}
    run();setInterval(run,1000);
  }

  // ---- numbers count up ----
  document.querySelectorAll('[data-count]').forEach(function(el){
    var to=+el.dataset.count;if(reduce||still||to<2)return;var t0=null;
    function step(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/800),e=1-Math.pow(1-p,3);el.textContent=Math.round(to*e);if(p<1)requestAnimationFrame(step)}
    el.textContent='0';requestAnimationFrame(step);setTimeout(function(){el.textContent=to},1000);
  });

  document.querySelectorAll('[data-money]').forEach(function(el){
    var to=+el.dataset.money;function fmt(v){return '€'+Math.round(v).toLocaleString('en').replace(/,/g,' ')}
    if(reduce||still||to<5)return;var t0=null;
    function step(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/1100),e=1-Math.pow(1-p,3);el.textContent=fmt(to*e);if(p<1)requestAnimationFrame(step)}
    el.textContent=fmt(0);requestAnimationFrame(step);setTimeout(function(){el.textContent=fmt(to)},1400);
  });

  // ---- hero cards: grab, fling, spring home; gentle parallax on desktop ----
  var hero=document.querySelector('.hero');
  document.querySelectorAll('.float').forEach(function(el,idx){
    var r=parseFloat(getComputedStyle(el).getPropertyValue('--r'))||0,st={x:0,y:0,px:0,py:0,tx:0,ty:0},sx,sy,h=[],sp=[],grabbing=false,live=false;
    function render(){el.style.transform='translate('+(st.x+st.px)+'px,'+(st.y+st.py)+'px) rotate('+(r+st.x*.04)+'deg)'}
    function takeOver(){if(!live){live=true;el.style.animation='none';el.style.opacity=1;el.style.filter='none';render()}}
    el.addEventListener('animationend',takeOver);if(still)takeOver();
    el.addEventListener('pointerdown',function(e){takeOver();sp.forEach(function(s){s.stop()});grabbing=true;el.setPointerCapture(e.pointerId);
      sx=e.clientX-st.x;sy=e.clientY-st.y;h=[{x:st.x,y:st.y,t:performance.now()}];el.classList.add('grab');el.style.zIndex=5});
    el.addEventListener('pointermove',function(e){if(!grabbing)return;st.x=e.clientX-sx;st.y=e.clientY-sy;h.push({x:st.x,y:st.y,t:performance.now()});if(h.length>5)h.shift();render()});
    function release(){if(!grabbing)return;grabbing=false;el.classList.remove('grab');var v=velocity(h);
      sp=[spring({from:st.x,to:0,v:v.x,damping:.62,response:.55,onUpdate:function(x){st.x=x;render()}}),
          spring({from:st.y,to:0,v:v.y,damping:.62,response:.55,onUpdate:function(y){st.y=y;render()},onDone:function(){el.style.zIndex=''}})]}
    el.addEventListener('pointerup',release);el.addEventListener('pointercancel',release);
    if(matchMedia('(hover:hover) and (pointer:fine)').matches&&!reduce&&!still){
      var depth=[14,24,10][idx]||12;
      hero.addEventListener('pointermove',function(e){var b=hero.getBoundingClientRect();st.tx=((e.clientX-b.left)/b.width-.5)*depth;st.ty=((e.clientY-b.top)/b.height-.5)*depth;if(!loop)tickP()});
      hero.addEventListener('pointerleave',function(){st.tx=0;st.ty=0;if(!loop)tickP()});
      var loop=false;function tickP(){loop=true;st.px+=(st.tx-st.px)*.12;st.py+=(st.ty-st.py)*.12;if(live)render();
        if(Math.abs(st.tx-st.px)>.05||Math.abs(st.ty-st.py)>.05)requestAnimationFrame(tickP);else loop=false}
    }
  });

  // ---- folder tabs with a sliding indicator ----
  var tabs=document.querySelectorAll('.tab'),lanes=document.querySelectorAll('.lane'),ind=document.querySelector('.tab-ind'),ix={x:0,w:0},isp=[];
  function placeInd(tab,animate){var x=tab.offsetLeft,w=tab.offsetWidth;isp.forEach(function(s){s.stop()});
    function draw(){ind.style.transform='translateX('+ix.x+'px)';ind.style.width=ix.w+'px'}
    if(!animate){ix.x=x;ix.w=w;draw();return}
    isp=[spring({from:ix.x,to:x,damping:.85,response:.38,onUpdate:function(v){ix.x=v;draw()}}),spring({from:ix.w,to:w,damping:1,response:.38,onUpdate:function(v){ix.w=v;draw()}})]}
  var current=document.querySelector('.tab[aria-selected=true]');
  function initInd(){placeInd(current,false)}
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(initInd);initInd();addEventListener('resize',initInd);
  tabs.forEach(function(b){b.addEventListener('click',function(){
    current=b;tabs.forEach(function(x){x.setAttribute('aria-selected',x===b)});placeInd(b,true);
    var f=b.dataset.f;lanes.forEach(function(l){var show=f==='all'||l.dataset.f===f;if(show&&l.hidden){l.hidden=false;l.classList.add('enter');requestAnimationFrame(function(){requestAnimationFrame(function(){l.classList.remove('enter')})})}else if(!show)l.hidden=true});
    document.querySelector('.lanes').style.gridTemplateColumns=(f==='all'&&innerWidth>860)?'':'1fr';
  })});

  // ---- send back / keep: buttons or swipe, remembered in this browser ----
  var KEY='shoppingTrackerMarks',marks={};try{marks=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
  var sendList=document.querySelector('.sending-list'),decList=document.querySelector('.deciding-list'),doneList=document.querySelector('.lane.done ul');
  function bump(sel,n){document.querySelectorAll(sel).forEach(function(el){el.textContent=Math.max(0,+el.textContent+n)})}
  function apply(li,act,fresh){
    var c=li.querySelector('.choose');if(c)c.remove();var rv=li.querySelector('.reveal');if(rv)rv.remove();
    var face=li.querySelector('.face');if(face)face.style.transform='';
    if(act==='send back'){li.classList.remove('deciding');li.classList.add('sending');sendList.appendChild(li);if(fresh){li.classList.add('pop')}}
    else{
      var row=document.createElement('li');row.className='done-row kept'+(fresh?' pop':'');
      row.innerHTML='<svg class="check" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11"/><path d="M7 12.5l3.2 3.2L17 9"/></svg><div class="body"><div class="title"></div><div class="meta2"></div></div><span class="chip butter">Kept</span>';
      row.querySelector('.title').textContent=li.querySelector('.title').textContent;
      row.querySelector('.meta2').textContent=li.querySelector('.chip').textContent;
      doneList.insertBefore(row,doneList.firstChild);li.remove();bump('[data-n=back]',-1);bump('[data-n=done]',1);
    }
    if(!decList.querySelector('.card')){var d=document.querySelector('.divider'),hn=document.querySelector('.hint');if(d)d.hidden=true;if(hn)hn.hidden=true}
  }
  function commit(li,act,x,v){
    var k=li.dataset.key;marks[k]=act;try{localStorage.setItem(KEY,JSON.stringify(marks))}catch(e){}buzz();
    var bx=li.getBoundingClientRect();confetti(bx.left+bx.width/2,bx.top+bx.height/2);
    var face=li.querySelector('.face'),w=li.offsetWidth*(act==='send back'?1.15:-1.15);
    spring({from:x||0,to:w,v:v||0,damping:1,response:.3,onUpdate:function(p){face.style.transform='translateX('+p+'px) rotate('+(p*.012)+'deg)'},
      onDone:function(){apply(li,act,true)}});
  }
  document.querySelectorAll('.card.deciding').forEach(function(li){
    var k=li.dataset.key;if(marks[k]){apply(li,marks[k]);return}
    li.querySelectorAll('.choose button').forEach(function(b){b.addEventListener('click',function(){commit(li,b.dataset.act,0,0)})});
    var face=li.querySelector('.face'),rv=li.querySelector('.reveal'),sx,sy,x=0,h=[],mode=null,sp=null;
    function draw(){face.style.transform='translateX('+x+'px) rotate('+(x*.012)+'deg)';rv.classList.toggle('left',x<0);rv.style.setProperty('--o',Math.min(1,Math.abs(x)/110))}
    face.addEventListener('pointerdown',function(e){if(e.target.closest('button,a'))return;if(sp)sp.stop();sx=e.clientX-x;sy=e.clientY;mode='maybe';h=[{x:x,y:0,t:performance.now()}]});
    face.addEventListener('pointermove',function(e){if(!mode)return;var dx=e.clientX-sx,dy=e.clientY-sy;
      if(mode==='maybe'){if(Math.abs(dx)>10&&Math.abs(dx)>Math.abs(dy)){mode='drag';face.setPointerCapture(e.pointerId)}else if(Math.abs(dy)>10){mode=null;return}else return}
      var lim=li.offsetWidth*.42;x=Math.abs(dx)>lim?Math.sign(dx)*(lim+rubber(Math.abs(dx)-lim,li.offsetWidth)):dx;
      h.push({x:x,y:0,t:performance.now()});if(h.length>5)h.shift();draw()});
    function up(){if(mode!=='drag'){mode=null;return}mode=null;var v=velocity(h).x,proj=x+project(v);
      if(proj>130)commit(li,'send back',x,v);else if(proj<-130)commit(li,'keep',x,v);
      else sp=spring({from:x,to:0,v:v,damping:.8,response:.35,onUpdate:function(p){x=p;draw()}})}
    face.addEventListener('pointerup',up);face.addEventListener('pointercancel',up);
  });
})();
"""

TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@700;800&family=Manrope:wght@500;600;700;800&family=Caveat:wght@600;700&display=swap" rel="stylesheet">
<style>{css}</style></head>
<body class="{film_class}"><div class="wrap">
<nav><a class="word" href="#"><i class="mark" aria-hidden="true"><b></b><b></b><b></b></i><span>{owner} <em>shopping</em> desk</span></a>
<div class="links"><a href="#money">Money</a><a href="#board">Arriving</a><a href="#board">Returns</a><a href="#board">Done</a></div>{toggle}</nav>

<header class="hero"><div>
<span class="chip pink">Today · {today}</span>
<h1 class="name"><span class="l">{owner}</span><span class="l"><em>shopping</em> desk</span></h1>{hero_sticker}
<p class="lead">{sub}</p>
{widget}
<div class="cta"><a class="pill-dark" href="#board">See my parcels <span>→</span></a><span class="soft">Synced from Gmail · {updated}</span></div>
</div><div class="stack">{stack}</div></header>
{money}

<section id="board"><div class="board-head"><span class="chip butter">My parcels</span><h2>Nothing gets forgotten.</h2></div>
<div class="tabs" role="tablist"><span class="tab-ind" aria-hidden="true"></span>
<button class="tab" role="tab" aria-selected="true" data-f="all">All</button>
<button class="tab" role="tab" aria-selected="false" data-f="arr">Arriving<b>{n_arr}</b></button>
<button class="tab" role="tab" aria-selected="false" data-f="send">Send back<b data-n="back">{n_back}</b></button>
<button class="tab" role="tab" aria-selected="false" data-f="done">Done<b data-n="done">{n_done}</b></button></div>
<div class="board"><div class="lanes">
<div class="lane arr" data-f="arr"><div class="lane-head"><h3>Arriving</h3><span class="num">{n_arr}</span></div><ul>{arr}</ul></div>
<div class="lane send" data-f="send"><div class="lane-head"><h3>To send back</h3><span class="num" data-n="back">{n_back}</span></div>
<div class="lane-sub">Closest deadline first</div><ul class="sending-list">{send}</ul>
<div class="divider"{dec_hidden}>Still time to decide</div><div class="hint"{dec_hidden}><i>↔</i> Swipe right to send back, left to keep</div><ul class="deciding-list">{dec}</ul></div>
<div class="lane done" data-f="done"><div class="lane-head"><h3>Done</h3><span class="sticker s-burst s-sage s-mini" style="--rot:8deg">all sorted</span><span class="num" data-n="done">{n_done}</span></div>
<div class="lane-sub">{done_sub} · last 30 days</div><ul>{done}</ul></div>
</div></div>
<div class="foot"><span>claude reads my order emails and keeps this list. <b>I just open it.</b></span><span class="chip">Read only · nothing sent</span></div>
</section>
</div><script>{js}</script></body></html>
"""

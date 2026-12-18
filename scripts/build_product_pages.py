#!/usr/bin/env python3
"""
build_product_pages.py
----------------------
مصدر واحد: products.json
  1) يحدّث مصفوفة المنتجات داخل index.html (بين /*PRODUCTS:START*/ و /*PRODUCTS:END*/)
  2) يبني صفحة لكل منتج: products/<slug>.html (SEO + Schema + مقالات مرتبطة)
  3) يبني صفحة كل المنتجات: products/index.html
يُشغَّل من GitHub Actions بعد كل مقال جديد، أو يدوياً بعد تعديل products.json.
"""
import json, os, re, html
from datetime import datetime, timezone

ROOT     = os.path.join(os.path.dirname(__file__), "..")
SITE_URL = "https://donialabstech.online"
WA       = "https://wa.me/213674661737"
OG_IMG   = f"{SITE_URL}/images/og-donia-labs-tech.jpg"

def esc(s): return html.escape(str(s or ""), quote=True)

def load(path, default):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError:
        return default

def page_url(p): return f"products/{p['slug']}.html"

STATUS = {"live": "متاح الآن", "sale": "للبيع", "soon": "قريباً"}

# ── 1) index.html ────────────────────────────────────────────────────────────
def js_products(products):
    arr = []
    for p in products:
        o = {"u": p.get("url") or "", "pg": page_url(p), "g": p.get("glyph", "core"),
             "c": p.get("colors", ["#2e8bff", "#12306e"]), "n": p["name"],
             "s": p["cat"], "d": p["desc"]}
        if p.get("img"): o["img"] = p["img"]
        if p.get("status") == "sale": o["sale"] = True
        if p.get("status") == "soon": o["soon"] = True
        if p.get("isNew"): o["nw"] = True
        arr.append(o)
    return "const products=" + json.dumps(arr, ensure_ascii=False, separators=(",", ":")) + ";"

def update_index(products):
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f: s = f.read()
    new = "/*PRODUCTS:START*/" + js_products(products) + "/*PRODUCTS:END*/"
    s2, n = re.subn(r"/\*PRODUCTS:START\*/.*?/\*PRODUCTS:END\*/", lambda m: new, s, flags=re.S)
    if n != 1:
        print("::warning::index.html: لم أجد علامات PRODUCTS — لم يتغيّر قسم المنتجات"); return
    if s2 != s:
        with open(path, "w", encoding="utf-8") as f: f.write(s2)
    print(f"index.html: {len(products)} منتجاً")

# ── 2/3) الصفحات ─────────────────────────────────────────────────────────────
CSS = """*{margin:0;padding:0;box-sizing:border-box}
:root{--night:#071634;--deep:#0b2150;--lapis:#12306e;--gold:#e9b949;--gold2:#f7dc8a;--blue:#2e8bff;--cyan:#22d3ee;--ice:#e9eefb;--mist:#a7b6d8;--line:rgba(233,185,73,.22);--line2:rgba(167,182,216,.16)}
body{font:17px/1.8 "IBM Plex Sans Arabic","Alexandria",system-ui,sans-serif;background:var(--night);color:var(--ice);direction:rtl}
a{color:inherit}
.wrap{max-width:1000px;margin:0 auto;padding:0 20px}
.top{display:flex;justify-content:space-between;align-items:center;padding:18px 0;border-bottom:1px solid var(--line2)}
.top a{text-decoration:none;font-weight:700}.top .b{color:var(--gold2)}
.crumb{font-size:14px;color:var(--mist);margin:22px 0 0}.crumb a{text-decoration:none;color:var(--mist)}
.hero{padding:36px 0 30px;display:grid;grid-template-columns:96px 1fr;gap:24px;align-items:center}
.ico{width:96px;height:96px;border-radius:28px;display:grid;place-items:center;font:800 34px "Alexandria",sans-serif;color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 20px 40px -16px rgba(46,139,255,.6)}
.cat{color:var(--gold2);font-weight:600;font-size:15px}
h1{font:800 clamp(28px,5vw,44px)/1.2 "Alexandria",sans-serif;margin:4px 0 10px}
.lead{color:var(--mist);font-size:18px;max-width:65ch}
.badge{display:inline-flex;gap:6px;align-items:center;font-size:13px;font-weight:700;border:1px solid var(--line2);border-radius:999px;padding:3px 12px;margin-inline-start:6px;vertical-align:middle}
.badge.live{color:#7ee2a8}.badge.soon{color:var(--gold2)}.badge.new{background:linear-gradient(90deg,var(--gold),var(--gold2));color:var(--night);border:0}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 0}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 24px;border-radius:999px;font-weight:700;text-decoration:none;border:1px solid var(--line2)}
.btn.gold{background:linear-gradient(90deg,var(--gold),var(--gold2));color:var(--night);border:0}
section{padding:26px 0;border-top:1px solid var(--line2)}
h2{font:800 24px "Alexandria",sans-serif;margin-bottom:14px;color:var(--gold2)}
ul.f{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
ul.f li{background:rgba(18,48,110,.45);border:1px solid var(--line2);border-radius:16px;padding:14px 16px}
ul.f li::before{content:"✓ ";color:var(--cyan);font-weight:800}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.card{display:block;text-decoration:none;background:linear-gradient(160deg,rgba(18,48,110,.6),rgba(11,33,80,.6));border:1px solid var(--line2);border-radius:20px;padding:18px;transition:border-color .2s,transform .2s}
.card:hover{border-color:var(--gold);transform:translateY(-2px)}
.card h3{font:700 19px "Alexandria",sans-serif;margin:4px 0 6px}.card p{color:var(--mist);font-size:15px}
.posts a{display:block;padding:10px 0;border-bottom:1px dashed var(--line2);text-decoration:none}.posts a:hover{color:var(--gold2)}
footer{text-align:center;color:var(--mist);font-size:14px;padding:30px 0;border-top:1px solid var(--line)}
@media(max-width:600px){.hero{grid-template-columns:1fr}.ico{width:72px;height:72px;font-size:26px;border-radius:22px}}"""

def shell(title, desc, canonical, body, jsonld):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc[:160])}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc[:160])}">
<meta property="og:image" content="{OG_IMG}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="DONIA LABS TECH">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/favicon-32.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Alexandria:wght@700;800&family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<div class="top"><a class="b" href="/">DONIA LABS TECH</a><a href="/products/">كل المنتجات</a></div>
{body}
</div>
<footer>© DONIA LABS TECH — <a href="/">donialabstech.online</a> · <a href="{WA}" target="_blank" rel="noopener">واتساب</a></footer>
</body>
</html>
"""

def initials(p):
    n = p["name"]["en"] if isinstance(p["name"], dict) else p["name"]
    w = [x for x in re.split(r"\W+", n) if x]
    return (w[0][0] + (w[1][0] if len(w) > 1 else "")).upper() if w else "D"

def badges(p):
    st = p.get("status", "live")
    b = f'<span class="badge {"soon" if st=="soon" else "live"}">{STATUS.get(st, "")}</span>'
    if p.get("isNew"): b += '<span class="badge new">جديد</span>'
    return b

def related_posts(p, articles, limit=6):
    keys = [p["name"]["en"].split("—")[0].strip(), p["name"]["ar"].split("—")[0].strip()]
    keys += [k for k in p.get("keywords", []) if re.search(r"[A-Za-z]", k) and len(k) > 4]
    keys = [k.lower() for k in keys if k]
    hits = [a for a in articles if any(k in (a.get("title", "") + " " + " ".join(a.get("tags", []))).lower() for k in keys)]
    return hits[:limit]

def product_page(p, products, articles):
    name, cat, desc = p["name"]["ar"], p["cat"]["ar"], p["desc"]["ar"]
    canonical = f"{SITE_URL}/{page_url(p)}"
    c1, c2 = p.get("colors", ["#2e8bff", "#12306e"])
    btns = []
    if p.get("url") and p.get("status") != "soon":
        btns.append(f'<a class="btn gold" href="{esc(p["url"])}" target="_blank" rel="noopener">افتح {esc(p["name"]["en"].split("—")[0].strip())}</a>')
    msg = f"السلام عليكم، أريد معلومات عن {p['name']['en'].split('—')[0].strip()}"
    btns.append(f'<a class="btn" href="{WA}?text={esc(msg)}" target="_blank" rel="noopener">{"أعلمني عند الإطلاق" if p.get("status")=="soon" else "اطلب عرضاً على واتساب"}</a>')
    feats = "".join(f"<li>{esc(f)}</li>" for f in p.get("features", []))
    feat_sec = f'<section><h2>ماذا يقدّم؟</h2><ul class="f">{feats}</ul></section>' if feats else ""
    aud = f'<section><h2>لمن هذا المنتج؟</h2><p class="lead">{esc(p["audience"])}</p></section>' if p.get("audience") else ""
    posts = related_posts(p, articles)
    post_sec = ('<section><h2>مقالات عن المنتج</h2><div class="posts">' +
                "".join(f'<a href="/{esc(a["url"])}">{esc(a["title"])}</a>' for a in posts) +
                "</div></section>") if posts else ""
    others = [o for o in products if o["slug"] != p["slug"] and o.get("status") != "soon"][:3]
    oth = "".join(card(o) for o in others)
    body = f"""<p class="crumb"><a href="/">الرئيسية</a> › <a href="/products/">المنتجات</a> › {esc(name)}</p>
<div class="hero"><div class="ico" style="background:linear-gradient(145deg,{c1},{c2})">{esc(initials(p))}</div>
<div><span class="cat">{esc(cat)}</span><h1>{esc(name)} {badges(p)}</h1><p class="lead">{esc(desc)}</p>
<div class="cta">{''.join(btns)}</div></div></div>
{feat_sec}{aud}{post_sec}
<section><h2>منتجات أخرى من DONIA LABS TECH</h2><div class="grid">{oth}</div></section>"""
    app = {"@type": "SoftwareApplication", "name": p["name"]["en"].split("—")[0].strip(),
           "alternateName": name, "description": desc, "applicationCategory": "BusinessApplication",
           "operatingSystem": "Web", "inLanguage": "ar", "url": canonical,
           "publisher": {"@type": "Organization", "name": "DONIA LABS TECH", "url": SITE_URL}}
    if p.get("url") and p.get("status") != "soon": app["sameAs"] = p["url"]
    ld = {"@context": "https://schema.org", "@graph": [app, {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE_URL + "/"},
        {"@type": "ListItem", "position": 2, "name": "المنتجات", "item": SITE_URL + "/products/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": canonical}]}]}
    return shell(f"{name} | DONIA LABS TECH", f"{cat} — {desc}", canonical, body, ld)

def card(p):
    return (f'<a class="card" href="/{page_url(p)}"><span class="cat">{esc(p["cat"]["ar"])}</span>'
            f'<h3>{esc(p["name"]["ar"])} {badges(p)}</h3><p>{esc(p["desc"]["ar"])}</p></a>')

def index_page(products):
    canonical = f"{SITE_URL}/products/"
    live = [p for p in products if p.get("status") != "soon"]
    soon = [p for p in products if p.get("status") == "soon"]
    body = f"""<p class="crumb"><a href="/">الرئيسية</a> › المنتجات</p>
<div style="padding:30px 0 10px"><span class="cat">مختبر الأفكار الذكية</span><h1>منتجات DONIA LABS TECH</h1>
<p class="lead">منصات وتطبيقات جزائرية في التعليم والأمن الرقمي والصحة والفلاحة والعمل الخيري. اختر منتجاً لتعرف تفاصيله.</p></div>
<section><h2>متاحة الآن</h2><div class="grid">{''.join(card(p) for p in live)}</div></section>
{f'<section><h2>قريباً</h2><div class="grid">{"".join(card(p) for p in soon)}</div></section>' if soon else ''}"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "منتجات DONIA LABS TECH",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/{page_url(p)}",
                               "name": p["name"]["ar"]} for i, p in enumerate(products)]}
    return shell("منتجات DONIA LABS TECH | مختبر الأفكار الذكية",
                 "كل منتجات DONIA LABS TECH: DONIA SMART SCHOOL، DONIA SMART TEACHER، DONIA SMART STOCK، DONIA SHIELD وغيرها.",
                 canonical, body, ld)

def main():
    products = load("products.json", {"products": []})["products"]
    articles = load("blog/index.json", {"articles": []}).get("articles", [])
    os.makedirs(os.path.join(ROOT, "products"), exist_ok=True)
    for p in products:
        with open(os.path.join(ROOT, page_url(p)), "w", encoding="utf-8") as f:
            f.write(product_page(p, products, articles))
    with open(os.path.join(ROOT, "products", "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(products))
    update_index(products)
    print(f"products/: {len(products)} صفحة + الفهرس")

if __name__ == "__main__":
    main()

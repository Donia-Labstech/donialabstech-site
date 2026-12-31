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
# الرأس والتذييل والتنسيق والقراءة الصوتية و QR في site_shell.py (مشتركة مع صفحات التطبيقات)
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_shell import shell, qr_block

APP_STATUS = {"open": "الاختبار مفتوح", "review": "ينتظر موافقة Google", "live": "متاح على Google Play", "soon": "قيد التطوير"}

def linked_app(p, apps):
    return next((a for a in apps if a.get("product") == p["slug"]), None)

def app_box(a):
    if not a: return ""
    st = a.get("status")
    if st == "live":
        btn = f'<a class="btn gold" href="{esc(a["store"])}" target="_blank" rel="noopener">نزّله من Google Play</a>'
        txt, url = "التطبيق متاح للجميع على Google Play.", a["store"]
    else:
        btn = f'<a class="btn gold" href="/testers/">كن مختبراً مجاناً</a> <a class="btn" href="/apps/{esc(a["id"])}.html">صفحة التطبيق</a>'
        txt = "تطبيق أندرويد في مرحلة الاختبار المغلق على Google Play. انضم إلى مجموعة المختبرين وجرّبه قبل الجميع."
        url = a["join"]
    return (f'<section><div class="box"><div><span class="cat">تطبيق Google Play</span>'
            f'<h2 style="margin:4px 0 8px">{esc(a["name"]["ar"])} <span class="badge {esc(st)}">{APP_STATUS.get(st, "")}</span></h2>'
            f'<p>{esc(txt)}</p><div class="cta">{btn}</div></div>'
            f'{qr_block(url, "امسح الرمز بهاتفك")}</div></section>')

def initials(p):
    n = p["name"]["en"] if isinstance(p["name"], dict) else p["name"]
    w = [x for x in re.split(r"\W+", n) if x]
    return (w[0][0] + (w[1][0] if len(w) > 1 else "")).upper() if w else "D"

def ico_html(p):
    if p.get("img") and not p["img"].startswith("http"):
        src = "/" + p["img"].lstrip("/")
        return f'<img src="{esc(src)}" alt="" width="96" height="96" style="width:100%;height:100%;object-fit:cover;border-radius:inherit">'
    return esc(initials(p))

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

def product_page(p, products, articles, apps=()):
    name, cat, desc = p["name"]["ar"], p["cat"]["ar"], p["desc"]["ar"]
    canonical = f"{SITE_URL}/{page_url(p)}"
    c1, c2 = p.get("colors", ["#2e8bff", "#12306e"])
    btns = []
    if p.get("url") and p.get("status") != "soon":
        lbl = (p.get("cta") or {}).get("ar") or f'افتح {p["name"]["en"].split("—")[0].strip()}'
        btns.append(f'<a class="btn gold" href="{esc(p["url"])}" target="_blank" rel="noopener">{esc(lbl)}</a>')
    if (p.get("buy") or {}).get("url"):
        btns.append(f'<a class="btn gold" href="{esc(p["buy"]["url"])}" target="_blank" rel="noopener">{esc(p["buy"].get("ar") or "اشترِ الآن")}</a>')
    msg = f"السلام عليكم، أريد معلومات عن {p['name']['en'].split('—')[0].strip()}"
    btns.append(f'<a class="btn" href="{WA}?text={esc(msg)}" target="_blank" rel="noopener">{"أعلمني عند الإطلاق" if p.get("status")=="soon" else "اطلب عرضاً على واتساب"}</a>')
    feats = "".join(f"<li>{esc(f)}</li>" for f in p.get("features", []))
    feat_sec = f'<section><h2>ماذا يقدّم؟</h2><ul class="f">{feats}</ul></section>' if feats else ""
    aud = f'<section><h2>لمن هذا المنتج؟</h2><p class="lead">{esc(p["audience"])}</p></section>' if p.get("audience") else ""
    price_sec = ""
    if (p.get("price") or {}).get("ar"):
        pr = p["price"]
        price_sec = (f'<section><div class="box"><div><h2>السعر</h2><p class="lead">{esc(pr["ar"])}</p>'
                     + (f'<p>{esc(pr["note"])}</p>' if pr.get("note") else "") + '</div>'
                     + (qr_block(p["url"], "امسح الرمز لتجرب العرض") if p.get("url") else "") + '</div></section>')
    intl_sec = ""
    for lg, head in (("fr", "Version française"), ("en", "English version")):
        t = (p.get("intl") or {}).get(lg)
        if not t: continue
        li = "".join(f"<li>{esc(f)}</li>" for f in t.get("features", []))
        bt = ""
        if p.get("url"): bt += f'<a class="btn gold" href="{esc(p["url"])}" target="_blank" rel="noopener">{esc(t.get("cta", "Demo"))}</a>'
        if (p.get("buy") or {}).get("url"): bt += f'<a class="btn" href="{esc(p["buy"]["url"])}" target="_blank" rel="noopener">{esc(t.get("buy", "Buy"))}</a>'
        intl_sec += (f'<section><details lang="{lg}" dir="ltr" style="text-align:left"><summary style="cursor:pointer;font-weight:800;font-size:1.1em">{head}</summary>'
                     f'<h2>{esc(t.get("title", ""))}</h2><p class="lead">{esc(t.get("desc", ""))}</p>'
                     + (f'<ul class="f">{li}</ul>' if li else "")
                     + (f'<p class="lead">{esc(t["price"])}</p>' if t.get("price") else "")
                     + (f'<div class="cta">{bt}</div>' if bt else "") + '</details></section>')
    posts = related_posts(p, articles)
    post_sec = ('<section><h2>مقالات عن المنتج</h2><div class="posts">' +
                "".join(f'<a href="/{esc(a["url"])}">{esc(a["title"])}</a>' for a in posts) +
                "</div></section>") if posts else ""
    others = [o for o in products if o["slug"] != p["slug"] and o.get("status") != "soon"][:3]
    oth = "".join(card(o) for o in others)
    body = f"""<p class="crumb"><a href="/">الرئيسية</a> › <a href="/products/">المنتجات</a> › {esc(name)}</p>
<div class="hero"><div class="ico" style="background:linear-gradient(145deg,{c1},{c2})">{ico_html(p)}</div>
<div><span class="cat">{esc(cat)}</span><h1>{esc(name)} {badges(p)}</h1><p class="lead">{esc(desc)}</p>
<div class="cta">{''.join(btns)}</div></div></div>
{app_box(linked_app(p, apps))}{feat_sec}{aud}{price_sec}{intl_sec}{post_sec}
<section><div class="box"><div><h2>شارك {esc(name)}</h2><p>امسح الرمز لفتح هذه الصفحة على هاتفك، أو أرسلها لمن يحتاجها.</p></div>{qr_block(canonical, "رابط صفحة المنتج")}</div></section>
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
    return shell(f"{name} | DONIA LABS TECH", f"{cat} — {desc}", canonical, body, ld, active="/products/", qr=True, back="/products/")

def card(p):
    return (f'<a class="card" href="/{page_url(p)}"><span class="cat">{esc(p["cat"]["ar"])}</span>'
            f'<h3>{esc(p["name"]["ar"])} {badges(p)}</h3><p>{esc(p["desc"]["ar"])}</p></a>')

def index_page(products):
    canonical = f"{SITE_URL}/products/"
    live = [p for p in products if p.get("status") != "soon"]
    soon = [p for p in products if p.get("status") == "soon"]
    body = f"""<p class="crumb"><a href="/">الرئيسية</a> › المنتجات</p>
<div style="padding:30px 0 10px"><span class="cat">مختبر الأفكار الذكية</span><h1>منتجات DONIA LABS TECH</h1>
<p class="lead">منصات وتطبيقات جزائرية في التعليم والأمن الرقمي والصحة والفلاحة والعمل الخيري. اختر منتجاً لتعرف تفاصيله.</p>\n<div class="cta"><a class="btn gold" href="/apps/">تطبيقاتنا على Google Play</a><a class="btn" href="/#contact">اطلب حلاً لمشروعك</a></div></div>
<section><h2>متاحة الآن</h2><div class="grid">{''.join(card(p) for p in live)}</div></section>
{f'<section><h2>قريباً</h2><div class="grid">{"".join(card(p) for p in soon)}</div></section>' if soon else ''}"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "منتجات DONIA LABS TECH",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/{page_url(p)}",
                               "name": p["name"]["ar"]} for i, p in enumerate(products)]}
    return shell("منتجات DONIA LABS TECH | مختبر الأفكار الذكية",
                 "كل منتجات DONIA LABS TECH: DONIA SMART SCHOOL، DONIA SMART TEACHER، DONIA SMART STOCK، DONIA SHIELD وغيرها.",
                 canonical, body, ld, active="/products/")

def main():
    products = load("products.json", {"products": []})["products"]
    articles = load("blog/index.json", {"articles": []}).get("articles", [])
    apps = load("apps.json", {"apps": []}).get("apps", [])
    os.makedirs(os.path.join(ROOT, "products"), exist_ok=True)
    for p in products:
        with open(os.path.join(ROOT, page_url(p)), "w", encoding="utf-8") as f:
            f.write(product_page(p, products, articles, apps))
    with open(os.path.join(ROOT, "products", "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(products))
    update_index(products)
    print(f"products/: {len(products)} صفحة + الفهرس")

if __name__ == "__main__":
    main()

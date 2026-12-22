#!/usr/bin/env python3
"""
build_apps.py
-------------
مصدر واحد: apps.json (تطبيقات DONIA LABS TECH على Google Play)
  1) يحدّث مصفوفة التطبيقات داخل index.html (بين /*APPS:START*/ و /*APPS:END*/) وعدّادات الواجهة
  2) يبني صفحة لكل تطبيق: apps/<id>.html (SEO + Schema + QR + قراءة صوتية)
  3) يبني صفحة كل التطبيقات: apps/index.html
  4) يحدّث قائمة التطبيقات داخل testers/index.html (صفحة «كن مختبراً») دون لمس بقية الصفحة
تطبيق جديد = كائن واحد في apps.json + أيقونته في images/apps/
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_shell import shell, qr_block, esc, SITE_URL

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

STATUS = {"open": "الاختبار مفتوح", "review": "ينتظر موافقة Google", "live": "متاح على Google Play", "soon": "قيد التطوير"}

def load(path, default):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError:
        return default

def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    old = open(full, encoding="utf-8").read() if os.path.exists(full) else None
    if old != text:
        with open(full, "w", encoding="utf-8") as f: f.write(text)

def primary(a):
    """الرابط الأساسي للتطبيق: المتجر إن كان منشوراً، وإلا رابط الاختبار."""
    return a["store"] if a.get("status") == "live" else a.get("join") or a.get("store")

# ── 1) index.html ────────────────────────────────────────────────────────────
def update_index(apps, products):
    path = os.path.join(ROOT, "index.html")
    s = open(path, encoding="utf-8").read()
    arr = [{"id": a["id"], "st": a["status"], "ic": a["icon"], "c": a.get("colors", ["#2e8bff", "#12306e"]),
            "n": a["name"], "d": a["desc"], "b": a.get("bonus"), "j": a.get("join"), "s": a.get("store")}
           for a in apps if a.get("status") != "hidden"]
    new = "/*APPS:START*/const apps=" + json.dumps(arr, ensure_ascii=False, separators=(",", ":")) + ";/*APPS:END*/"
    s2, n = re.subn(r"/\*APPS:START\*/.*?/\*APPS:END\*/", lambda m: new, s, flags=re.S)
    if n != 1:
        print("::warning::index.html: لم أجد علامات APPS"); return
    live = sum(1 for p in products if p.get("status") != "soon")
    s2 = re.sub(r'(<b data-n=")\d+(" id="nProd">)\d+', lambda m: f"{m.group(1)}{live}{m.group(2)}{live}", s2)
    s2 = re.sub(r'(<b data-n=")\d+(" id="nApps">)\d+', lambda m: f"{m.group(1)}{len(arr)}{m.group(2)}{len(arr)}", s2)
    if s2 != s:
        with open(path, "w", encoding="utf-8") as f: f.write(s2)
    print(f"index.html: {len(arr)} تطبيقات، {live} منتجاً متاحاً")

# ── 2/3) الصفحات ─────────────────────────────────────────────────────────────
def badge(a):
    st = a.get("status", "soon")
    return f'<span class="badge {esc(st)}">{STATUS.get(st, "")}</span>'

def app_card(a):
    return (f'<a class="card appc" href="/apps/{esc(a["id"])}.html"><img src="/{esc(a["icon"])}" alt="" width="64" height="64" loading="lazy">'
            f'<div><h3>{esc(a["name"]["ar"])}</h3>{badge(a)}<p style="margin-top:6px">{esc(a["desc"]["ar"])}</p></div></a>')

def app_page(a, apps, products, cfg):
    name, desc, st = a["name"]["ar"], a["desc"]["ar"], a.get("status")
    canonical = f"{SITE_URL}/apps/{a['id']}.html"
    c1, c2 = a.get("colors", ["#2e8bff", "#12306e"])
    prod = next((p for p in products if p["slug"] == a.get("product")), None)
    if st == "live":
        btns = f'<a class="btn gold" href="{esc(a["store"])}" target="_blank" rel="noopener">نزّله من Google Play</a>'
    elif st in ("open", "review"):
        btns = (f'<a class="btn gold" href="/testers/">كن مختبراً مجاناً</a>'
                f'<a class="btn" href="{esc(a["join"])}" target="_blank" rel="noopener">رابط الاختبار على Google Play</a>')
    else:
        btns = '<a class="btn gold" href="/#contact">أعلمني عند الإطلاق</a>'
    if prod:
        btns += f'<a class="btn" href="/products/{esc(prod["slug"])}.html">عن المنتج</a>'
    bonus = f'<p class="lead" style="color:var(--gold2);margin-top:10px">🎁 {esc(a["bonus"]["ar"])}</p>' if a.get("bonus") else ""
    note = ('<p class="lead" style="font-size:15px;margin-top:10px">رابط الاختبار يعمل بعد موافقة Google. انضم إلى المجموعة الآن لتكون جاهزاً.</p>'
            if st == "review" else "")
    steps = ""
    if st in ("open", "review"):
        steps = f"""<section><h2>كيف تجرّبه؟ ثلاث خطوات</h2><ol class="steps">
<li><div><b>انضم إلى مجموعة المختبرين</b><br><span style="color:var(--mist)">من <a href="{esc(cfg.get("group", "/testers/"))}" target="_blank" rel="noopener">صفحة المجموعة</a>، بنفس حساب Gmail الموجود في متجر Play على هاتفك.</span></div></li>
<li><div><b>اضغط «أصبح مختبِراً»</b><br><span style="color:var(--mist)">من <a href="{esc(a["join"])}" target="_blank" rel="noopener">رابط الاختبار</a>.</span></div></li>
<li><div><b>ثبّت التطبيق وأبقِه 14 يوماً</b><br><span style="color:var(--mist)">وأرسل لنا ملاحظاتك: ما أعجبك وما يحتاج تحسيناً.</span></div></li>
</ol><div class="cta"><a class="btn" href="/testers/">الدليل الكامل والأسئلة الشائعة</a></div></section>"""
    others = "".join(app_card(o) for o in apps if o["id"] != a["id"] and o.get("status") != "hidden")
    body = f"""<p class="crumb"><a href="/">الرئيسية</a> › <a href="/apps/">التطبيقات</a> › {esc(name)}</p>
<div class="hero"><div class="ico" style="background:linear-gradient(145deg,{c1},{c2})"><img src="/{esc(a["icon"])}" alt="أيقونة {esc(name)}" width="104" height="104"></div>
<div><span class="cat">تطبيق أندرويد · Google Play</span><h1>{esc(name)} {badge(a)}</h1><p class="lead">{esc(desc)}</p>{bonus}{note}
<div class="cta">{btns}</div></div></div>
<section><div class="box"><div><h2>على الحاسوب؟</h2><p>امسح الرمز بهاتفك لتفتح {"صفحة التطبيق في متجر Play" if st == "live" else "رابط الاختبار مباشرة"}.</p></div>{qr_block(primary(a), "امسح بهاتفك")}</div></section>
{steps}
{f'<section><h2>تطبيقات أخرى من DONIA</h2><div class="grid">{others}</div></section>' if others else ''}"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "MobileApplication", "name": a["name"]["en"], "alternateName": name, "description": desc,
         "operatingSystem": "Android", "applicationCategory": a.get("category", "UtilitiesApplication"),
         "url": canonical, "image": f"{SITE_URL}/{a['icon']}", "sameAs": a.get("store"),
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "DZD"},
         "publisher": {"@type": "Organization", "name": "DONIA LABS TECH", "url": SITE_URL}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "التطبيقات", "item": SITE_URL + "/apps/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": canonical}]}]}
    return shell(f"{name} | تطبيق DONIA LABS TECH على Google Play", f"{name}: {desc}", canonical, body, ld,
                 active="/apps/", qr=True, back="/apps/")

def index_page(apps, cfg):
    canonical = f"{SITE_URL}/apps/"
    vis = [a for a in apps if a.get("status") != "hidden"]
    testing = [a for a in vis if a.get("status") in ("open", "review")]
    live = [a for a in vis if a.get("status") == "live"]
    soon = [a for a in vis if a.get("status") == "soon"]
    sec = lambda t, xs: f'<section><h2>{t}</h2><div class="grid">{"".join(app_card(a) for a in xs)}</div></section>' if xs else ""
    body = f"""<p class="crumb"><a href="/">الرئيسية</a> › التطبيقات</p>
<div class="box" style="margin-top:26px"><div><span class="cat">Google Play · مطوّر DONIA LABS TECH</span>
<h1>تطبيقاتنا على Google Play</h1>
<p class="lead">تطبيقات أندرويد جزائرية من مختبر الأفكار الذكية. بعضها في الاختبار المغلق الآن: انضم مجاناً، جرّبه قبل الجميع، وساعدنا في إطلاقه.</p>
<div class="cta"><a class="btn gold" href="/testers/">كن مختبراً مجاناً</a><a class="btn" href="/products/">كل المنتجات</a></div></div>
<div><img src="/images/donia-testers-poster-540.webp" alt="ملصق: كن مختبراً لتطبيقاتنا" width="220" height="220" style="border-radius:18px;display:block"></div></div>
{sec("في الاختبار الآن", testing)}{sec("متاحة للجميع", live)}{sec("قيد التطوير", soon)}"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "تطبيقات DONIA LABS TECH على Google Play",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/apps/{a['id']}.html",
                               "name": a["name"]["ar"]} for i, a in enumerate(vis)]}
    return shell("تطبيقات DONIA LABS TECH على Google Play | كن مختبراً",
                 "تطبيقات أندرويد من DONIA LABS TECH: " + "، ".join(a["name"]["ar"] for a in vis) + ". انضم إلى الاختبار مجاناً.",
                 canonical, body, ld, active="/apps/", og_img=f"{SITE_URL}/images/donia-testers-poster.jpg")

# ── 4) testers/index.html ────────────────────────────────────────────────────
def update_testers(apps, cfg):
    path = os.path.join(ROOT, "testers", "index.html")
    if not os.path.exists(path): return
    s = open(path, encoding="utf-8").read()
    m = re.search(r"const CFG = (\{.*?\});\n", s, re.S)
    if not m:
        print("::warning::testers/index.html: لم أجد CFG"); return
    c = json.loads(m.group(1))
    c["groupUrl"] = cfg.get("group", c.get("groupUrl"))
    c["groupEmail"] = cfg.get("groupEmail", c.get("groupEmail"))
    c["apps"] = [{"id": a["id"], "status": "open" if a["status"] in ("open", "live") else "review",
                  "icon": "../" + a["icon"], "pkg": a["package"], "name": a["name"], "desc": a["desc"],
                  "bonus": a.get("bonus"), "join": a["join"], "store": a["store"]}
                 for a in apps if a.get("status") in ("open", "review", "live")]
    new = "const CFG = " + json.dumps(c, ensure_ascii=False) + ";\n"
    s2 = s[:m.start()] + new + s[m.end():]
    if s2 != s:
        with open(path, "w", encoding="utf-8") as f: f.write(s2)
    print(f"testers/index.html: {len(c['apps'])} تطبيقات")

def main():
    data = load("apps.json", {"apps": []})
    apps, cfg = data.get("apps", []), data.get("testers", {})
    products = load("products.json", {"products": []}).get("products", [])
    for a in apps:
        if a.get("status") != "hidden":
            write(f"apps/{a['id']}.html", app_page(a, apps, products, cfg))
    write("apps/index.html", index_page(apps, cfg))
    update_testers(apps, cfg)
    update_index(apps, products)
    print(f"apps/: {len(apps)} صفحة + الفهرس")

if __name__ == "__main__":
    main()

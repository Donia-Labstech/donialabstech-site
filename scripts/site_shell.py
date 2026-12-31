#!/usr/bin/env python3
"""
site_shell.py — قالب مشترك لصفحات المنتجات والتطبيقات (رأس، تذييل، تنسيق، قراءة صوتية، QR).
تستعمله build_product_pages.py و build_apps.py حتى تبدو كل الصفحات الفرعية بنفس الهوية.
"""
import json, html

SITE_URL = "https://donialabstech.online"
WA       = "https://wa.me/213674661737"
MAIL     = "contact@donialabstech.online"
OG_IMG   = f"{SITE_URL}/images/og-donia-labs-tech.jpg"

def esc(s): return html.escape(str(s or ""), quote=True)

NAV = [("/#services", "الخدمات"), ("/products/", "المنتجات"), ("/apps/", "التطبيقات"),
       ("/#blog", "المدونة"), ("/testers/", "كن مختبراً"), ("/#contact", "تواصل")]

CSS = """*{margin:0;padding:0;box-sizing:border-box}
:root{--night:#071634;--deep:#0b2150;--lapis:#12306e;--gold:#e9b949;--gold2:#f7dc8a;--blue:#2e8bff;--cyan:#22d3ee;--ice:#e9eefb;--mist:#a7b6d8;--ok:#3ddc84;--line:rgba(233,185,73,.22);--line2:rgba(167,182,216,.16)}
html{scroll-behavior:smooth}
body{font:17px/1.8 "IBM Plex Sans Arabic","Alexandria",system-ui,sans-serif;background:radial-gradient(900px 500px at 90% -10%,rgba(46,139,255,.16),transparent 60%),var(--night);color:var(--ice);direction:rtl;min-height:100vh}
a{color:inherit}
:focus-visible{outline:2px solid var(--gold2);outline-offset:3px;border-radius:6px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
.hdr{position:sticky;top:0;z-index:20;background:rgba(7,22,52,.88);backdrop-filter:blur(10px);border-bottom:1px solid var(--line2)}
.hdr .wrap{display:flex;align-items:center;gap:14px;height:66px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;font-weight:800;letter-spacing:.3px}
.brand img{width:38px;height:38px;border-radius:50%}
.brand small{display:block;font-weight:600;font-size:11px;color:var(--gold2);line-height:1.2}
.hdr nav{margin-inline-start:auto;display:flex;gap:2px}
.hdr nav a{padding:7px 12px;border-radius:999px;text-decoration:none;color:var(--mist);font-size:15px;font-weight:600}
.hdr nav a:hover,.hdr nav a[aria-current]{color:var(--ice);background:rgba(255,255,255,.06)}
.hdr nav a.t{color:var(--gold2)}
.mb{display:none;margin-inline-start:auto;background:none;border:1px solid var(--line2);color:var(--ice);border-radius:12px;width:44px;height:40px;font-size:20px;cursor:pointer}
@media(max-width:860px){.mb{display:block}.hdr nav{display:none;position:fixed;inset:66px 0 auto;flex-direction:column;background:rgba(7,22,52,.98);padding:12px 20px 20px;border-bottom:1px solid var(--line2)}.hdr nav.open{display:flex}.hdr nav a{font-size:18px;padding:12px}}
.bk{display:inline-flex;align-items:center;gap:6px;margin-top:18px;padding:7px 16px;border-radius:999px;border:1px solid var(--line);color:var(--gold2);text-decoration:none;font-weight:700;font-size:14px}.bk:hover{background:var(--gold);color:var(--night)}
.crumb{font-size:14px;color:var(--mist);margin:22px 0 0}.crumb a{text-decoration:none;color:var(--mist)}.crumb a:hover{color:var(--gold2)}
.hero{padding:34px 0 30px;display:grid;grid-template-columns:104px 1fr;gap:26px;align-items:center}
.ico{width:104px;height:104px;border-radius:28px;display:grid;place-items:center;overflow:hidden;font:800 34px "Alexandria",sans-serif;color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 20px 40px -16px rgba(46,139,255,.6)}
.ico img{width:100%;height:100%;object-fit:cover}
.cat{color:var(--gold2);font-weight:700;font-size:15px}
h1{font:800 clamp(28px,5vw,44px)/1.25 "Alexandria",sans-serif;margin:4px 0 10px}
.lead{color:var(--mist);font-size:18px;max-width:66ch}
.badge{display:inline-flex;gap:6px;align-items:center;font-size:13px;font-weight:700;border:1px solid var(--line2);border-radius:999px;padding:3px 12px;margin-inline-start:6px;vertical-align:middle;font-family:"IBM Plex Sans Arabic",sans-serif}
.badge::before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor}
.badge.live,.badge.open{color:#7ee2a8}.badge.soon,.badge.review{color:var(--gold2)}.badge.sale{color:#7cc4ff}
.badge.new{background:linear-gradient(90deg,var(--gold),var(--gold2));color:var(--night);border:0}.badge.new::before{display:none}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 0}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 24px;border-radius:999px;font-weight:700;text-decoration:none;border:1px solid var(--line2);background:transparent;color:var(--ice);font-family:inherit;font-size:16px;cursor:pointer;transition:transform .15s,border-color .15s}
.btn:hover{transform:translateY(-2px);border-color:var(--gold)}
.btn.gold{background:linear-gradient(90deg,var(--gold),var(--gold2));color:var(--night);border:0}
.btn.sm{min-height:40px;padding:0 16px;font-size:14px}
section{padding:28px 0;border-top:1px solid var(--line2)}
h2{font:800 24px "Alexandria",sans-serif;margin-bottom:14px;color:var(--gold2)}
ul.f{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
ul.f li{background:rgba(18,48,110,.45);border:1px solid var(--line2);border-radius:16px;padding:14px 16px}
ul.f li::before{content:"✓ ";color:var(--cyan);font-weight:800}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.card{display:block;text-decoration:none;background:linear-gradient(160deg,rgba(18,48,110,.6),rgba(11,33,80,.6));border:1px solid var(--line2);border-radius:20px;padding:18px;transition:border-color .2s,transform .2s}
.card:hover{border-color:var(--gold);transform:translateY(-2px)}
.card h3{font:700 19px "Alexandria",sans-serif;margin:4px 0 6px}.card p{color:var(--mist);font-size:15px}
.appc{display:grid;grid-template-columns:64px 1fr;gap:14px;align-items:start}
.appc img{width:64px;height:64px;border-radius:18px}
.posts a{display:block;padding:10px 0;border-bottom:1px dashed var(--line2);text-decoration:none}.posts a:hover{color:var(--gold2)}
.box{display:grid;grid-template-columns:1fr auto;gap:22px;align-items:center;background:linear-gradient(150deg,rgba(46,139,255,.12),rgba(233,185,73,.08));border:1px solid var(--line);border-radius:22px;padding:22px}
.box p{color:var(--mist)}
.qr{background:#fff;border-radius:16px;padding:10px;width:150px;height:150px;display:grid;place-items:center}
.qr img,.qr canvas{width:130px!important;height:130px!important}
.qrcap{font-size:13px;color:var(--mist);text-align:center;margin-top:6px;max-width:150px}
.steps{counter-reset:s;list-style:none;display:grid;gap:10px}
.steps li{counter-increment:s;display:grid;grid-template-columns:36px 1fr;gap:12px;align-items:start}
.steps li::before{content:counter(s);width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:var(--gold);color:var(--night);font-weight:800}
.voice{position:fixed;inset-inline-start:18px;bottom:18px;z-index:30;display:flex;gap:8px}
.voice button{width:50px;height:50px;border-radius:50%;border:1px solid var(--line);background:rgba(11,33,80,.92);color:var(--ice);font-size:20px;cursor:pointer;box-shadow:0 10px 30px -10px #000}
.voice button[aria-pressed=true]{background:var(--gold);color:var(--night)}
.ftr{border-top:1px solid var(--line);margin-top:30px;padding:30px 0;color:var(--mist);font-size:14px}
.ftr .wrap{display:flex;flex-wrap:wrap;gap:10px 26px;justify-content:space-between;align-items:center}
.ftr nav{display:flex;flex-wrap:wrap;gap:6px 18px}.ftr a{text-decoration:none}.ftr a:hover{color:var(--gold2)}
@media(max-width:640px){.hero{grid-template-columns:1fr}.ico{width:80px;height:80px;border-radius:22px}.box{grid-template-columns:1fr}.qr{margin:0 auto}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}"""

# قراءة الصفحة بصوت عالٍ + أوامر صوتية بسيطة بالميكروفون (كلها داخل المتصفح، بلا خادم)
VOICE_JS = r"""(function(){
var say=document.getElementById('vSay'),mic=document.getElementById('vMic'),synth=window.speechSynthesis;
var EMO;try{EMO=new RegExp('[\\p{Extended_Pictographic}\\u{1F1E6}-\\u{1F1FF}\\u{1F3FB}-\\u{1F3FF}\\u{FE0F}\\u{FE0E}\\u{200D}\\u{20E3}]','gu')}catch(e){EMO=/[\uD83C-\uDBFF][\uDC00-\uDFFF]|[\u2600-\u27BF\uFE0F\uFE0E\u200D\u20E3]/g}
function clean(t){return String(t).replace(/https?:\/\/\S+/g,' ').replace(/\b(?:www\.)?[\w-]+(?:\.[\w-]+)*\.(?:com|online|org|net|app|dev|io|me|site)\b\S*/gi,' ').replace(EMO,'').replace(/[*_#`>|~•▪●◦«»“”\u2190-\u21FF\u2300-\u23FF\u25A0-\u25FF\u2700-\u27BF\u00B7\u2039\u203A\u2023\u2026]/g,' ').replace(/\s+/g,' ').trim()}
function text(){var m=document.querySelector('main');return m?clean(m.innerText).slice(0,4000):''}
function voice(){var v=synth?synth.getVoices():[];return v.find(function(x){return /^ar/i.test(x.lang)})||null}
if(!synth){say.hidden=true}else{say.addEventListener('click',function(){
 if(synth.speaking){synth.cancel();say.setAttribute('aria-pressed','false');return}
 var u=new SpeechSynthesisUtterance(text());u.lang='ar-SA';var v=voice();if(v)u.voice=v;
 u.onend=u.onerror=function(){say.setAttribute('aria-pressed','false')};
 say.setAttribute('aria-pressed','true');synth.speak(u)})}
var R=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!R){mic.hidden=true}else{mic.addEventListener('click',function(){
 var r=new R();r.lang='ar-DZ';r.interimResults=false;mic.setAttribute('aria-pressed','true');
 r.onresult=function(e){var t=(e.results[0][0].transcript||'').toLowerCase();
  function has(){for(var i=0;i<arguments.length;i++)if(t.indexOf(arguments[i])>-1)return true;return false}
  if(has('اقرأ','read','lire'))say.click();
  else if(has('مختبر','تجرب','tester'))location.href='/testers/';
  else if(has('تطبيق','apps'))location.href='/apps/';
  else if(has('منتج','products'))location.href='/products/';
  else if(has('واتساب','تواصل','contact'))location.href='/#contact';
  else if(has('رئيسي','home','accueil'))location.href='/';};
 r.onend=r.onerror=function(){mic.setAttribute('aria-pressed','false')};r.start()})}
var mb=document.querySelector('.mb'),nv=document.getElementById('nav');
if(mb)mb.addEventListener('click',function(){var o=nv.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
document.querySelectorAll('[data-qr]').forEach(function(el){try{new QRCode(el,{text:el.dataset.qr,width:130,height:130,colorDark:'#071634',colorLight:'#ffffff',correctLevel:QRCode.CorrectLevel.M})}catch(e){el.innerHTML='<a style="color:#071634;font-size:12px;word-break:break-all" href="'+el.dataset.qr+'">'+el.dataset.qr+'</a>'}});
})();"""

def header(active=""):
    cur, tst = ' aria-current="page"', ' class="t"'
    links = "".join(
        f'<a href="{h}"{cur if h == active else ""}{tst if h == "/testers/" else ""}>{t}</a>'
        for h, t in NAV)
    return f"""<header class="hdr"><div class="wrap">
<a class="brand" href="/"><img src="/images/favicon-192.png" alt="" width="38" height="38"><span>DONIA LABS TECH<small>مختبر الأفكار الذكية</small></span></a>
<nav id="nav" aria-label="القائمة">{links}</nav>
<button class="mb" type="button" aria-controls="nav" aria-expanded="false" aria-label="القائمة">☰</button>
</div></header>"""

def footer():
    return f"""<footer class="ftr"><div class="wrap">
<span>© DONIA LABS TECH · مختبر الأفكار الذكية</span>
<nav aria-label="روابط"><a href="/products/">المنتجات</a><a href="/apps/">التطبيقات</a><a href="/testers/">كن مختبراً</a><a href="/#blog">المدونة</a><a href="{WA}" target="_blank" rel="noopener">واتساب</a><a href="mailto:{MAIL}">{MAIL}</a><a href="/privacy-policy.html">الخصوصية</a></nav>
</div></footer>"""

def shell(title, desc, canonical, body, jsonld, active="", og_img=None, qr=False, back="/"):
    qr_lib = '<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>' if qr else ""
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; font-src 'self' data: https://fonts.gstatic.com https://cdnjs.cloudflare.com; img-src 'self' data: blob: https:; media-src 'self' data: blob:; connect-src 'self' https://donia-site-chat.daoud1touina.workers.dev https://formspree.io https://cloudflareinsights.com; frame-src 'self' https://www.youtube.com https://www.youtube-nocookie.com; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self' https://formspree.io; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc[:160])}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#071634">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc[:160])}">
<meta property="og:image" content="{og_img or OG_IMG}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="DONIA LABS TECH">
<meta property="og:locale" content="ar_DZ">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/favicon-32.png">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Alexandria:wght@700;800&family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
{header(active)}
<main class="wrap">
<a class="bk" href="{back}" onclick="if(document.referrer.indexOf(location.host)>-1&&history.length>1){{history.back();return false}}">→ رجوع</a>
{body}
</main>
{footer()}
<div class="voice"><button id="vSay" type="button" aria-pressed="false" title="اقرأ الصفحة بصوت عالٍ" aria-label="اقرأ الصفحة بصوت عالٍ">🔊</button><button id="vMic" type="button" aria-pressed="false" title="قل: اقرأ، تطبيقات، مختبر، منتجات، تواصل" aria-label="أوامر صوتية">🎤</button></div>
{qr_lib}
<script>{VOICE_JS}</script>
<script src="/greetings/donia-greetings.js" data-site="company" data-donia-greet defer></script>
</body>
</html>
"""

def qr_block(url, caption):
    return f'<div><div class="qr" data-qr="{esc(url)}" role="img" aria-label="{esc(caption)}"></div><p class="qrcap">{esc(caption)}</p></div>'

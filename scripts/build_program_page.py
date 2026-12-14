#!/usr/bin/env python3
"""
بناء صفحة البرنامج التدريبي — ثلاث لغات (عربي/ألماني/إنكليزي) بمبدّل حي.

الصور مضمّنة base64 فتشتغل الصفحة بدون إنترنت.
مصدر الصور: free-exercise-db (ملكية عامة). التمارين غير الموجودة تُرسم SVG.

نموذج اللغة: كل نص قابل للترجمة هو {"ar":…, "de":…, "en":…} بملف البيانات.
تُطبع اللغات الثلاث بالصفحة وتُبدَّل بجافاسكربت — بدون إنترنت وبدون إعادة بناء.

    python3 build_v2.py <data.json> <exercise-db> <out.html>
"""
import base64, io, json, sys, urllib.parse
from pathlib import Path

try:
    from PIL import Image
    _PIL = True
except ImportError:
    _PIL = False

MAXW, QUALITY = 210, 58
YT = "https://www.youtube.com/results?search_query="
LANGS = ("ar", "de", "en")
RTL = {"ar"}

ICON_PLAY = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
             '<path d="M8 5v14l11-7z"/></svg>')
ICON_SWAP = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
             'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" '
             'aria-hidden="true"><path d="M12 5v14M19 12l-7 7-7-7"/></svg>')


def shrink(raw):
    if not _PIL:
        return raw
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > MAXW:
        im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    return b.getvalue()


def t(v, lang):
    """نص قد يكون dict متعدد اللغات أو نصاً عادياً."""
    return v.get(lang, v.get("ar", "")) if isinstance(v, dict) else (v or "")


def L(v, tag="span", cls=""):
    """يطبع النص بثلاث لغات؛ الظاهر منها واحدة."""
    if not isinstance(v, dict):
        return f'<{tag} class="{cls}">{v}</{tag}>' if v else ""
    c = (cls + " ").strip()
    return "".join(
        f'<{tag} class="{c}l" data-l="{lg}"{"" if lg == "ar" else " hidden"}>'
        f'{v.get(lg, "")}</{tag}>' for lg in LANGS)


# ── أشكال مرسومة لما لا صورة له ────────────────────────────────────
def svg(b, vb="0 0 200 140"):
    return (f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" '
            f'class="draw" role="img">{b}</svg>')


S = {
 "chintuck": svg('<g fill="none" stroke="currentColor" stroke-width="3" '
  'stroke-linecap="round" stroke-linejoin="round">'
  '<path d="M40 120 L40 40" stroke-dasharray="5 6" opacity=".35"/>'
  '<circle cx="72" cy="42" r="20"/><path d="M72 62 L72 118"/>'
  '<path d="M88 50 L104 50" opacity=".4"/><circle cx="128" cy="42" r="20"/>'
  '<path d="M128 62 L128 118"/><path d="M144 44 L134 44"/>'
  '<path d="M112 34 L100 42 L112 50" stroke-width="4"/></g>'),
 "deadbug": svg('<g fill="none" stroke="currentColor" stroke-width="3" '
  'stroke-linecap="round" stroke-linejoin="round">'
  '<path d="M20 104 L180 104" opacity=".3"/><circle cx="52" cy="92" r="13"/>'
  '<path d="M65 96 L128 96"/><path d="M60 88 L36 62" stroke-width="4"/>'
  '<path d="M128 96 L136 66 L158 56" stroke-width="4"/>'
  '<path d="M128 96 L142 96 L166 100" opacity=".55"/>'
  '<path d="M68 92 L84 74" opacity=".55"/></g>'),
 "birddog": svg('<g fill="none" stroke="currentColor" stroke-width="3" '
  'stroke-linecap="round" stroke-linejoin="round">'
  '<path d="M18 112 L182 112" opacity=".3"/><path d="M58 58 L132 58"/>'
  '<circle cx="46" cy="58" r="12"/><path d="M70 60 L70 112"/>'
  '<path d="M124 60 L124 112"/><path d="M58 54 L28 40" stroke-width="4"/>'
  '<path d="M132 58 L166 76" stroke-width="4"/></g>'),
 "wallangel": svg('<g fill="none" stroke="currentColor" stroke-width="3" '
  'stroke-linecap="round" stroke-linejoin="round">'
  '<path d="M30 12 L30 130" stroke-width="5" opacity=".45"/>'
  '<circle cx="52" cy="34" r="12"/><path d="M46 46 L46 118"/>'
  '<path d="M46 60 L74 60 L74 40" stroke-width="4"/>'
  '<path d="M46 74 L70 74 L70 92" stroke-width="4" opacity=".45" '
  'stroke-dasharray="4 5"/>'
  '<circle cx="140" cy="34" r="12"/><path d="M134 46 L134 118"/>'
  '<path d="M134 58 L162 58 L162 26" stroke-width="4"/>'
  '<path d="M134 58 L108 58 L108 26" stroke-width="4"/>'
  '<path d="M118 12 L118 130" stroke-width="5" opacity=".45"/>'
  '<path d="M88 66 A22 22 0 0 1 96 84" stroke-dasharray="4 5" opacity=".5"/>'
  '</g>'),
 "hiphinge": svg('<g fill="none" stroke="currentColor" stroke-width="3" '
  'stroke-linecap="round" stroke-linejoin="round">'
  '<path d="M14 122 L186 122" opacity=".3"/><circle cx="52" cy="30" r="12"/>'
  '<path d="M52 42 L52 78"/><path d="M52 78 L48 122"/>'
  '<path d="M40 20 L40 92" stroke-width="4" opacity=".8"/>'
  '<circle cx="140" cy="46" r="12"/><path d="M148 54 L172 82"/>'
  '<path d="M172 82 L166 122"/>'
  '<path d="M132 38 L182 96" stroke-width="4" opacity=".8"/>'
  '<path d="M104 62 A34 34 0 0 1 112 88" stroke-dasharray="4 5" opacity=".45"/>'
  '</g>'),
}


def imgs(db, ex, n=2):
    if "svg" in ex:
        return f'<div class="shot drawn">{S[ex["svg"]]}</div>'
    out = []
    for i in range(n):
        p = db / "exercises" / ex["img"] / f"{i}.jpg"
        if p.exists():
            b = base64.b64encode(shrink(p.read_bytes())).decode()
            out.append(f'<img src="data:image/jpeg;base64,{b}" alt="" loading="lazy">')
    if not out:
        return '<div class="shot"><div class="noimg">—</div></div>'
    return f'<div class="shot">{"".join(out)}</div>'


def mini(db, it, cls=""):
    if "svg" in it:
        return f'<div class="mini drawn {cls}">{S[it["svg"]]}</div>'
    p = db / "exercises" / it["img"] / "0.jpg"
    if not p.exists():
        return f'<div class="mini {cls}"><div class="noimg">—</div></div>'
    b = base64.b64encode(shrink(p.read_bytes())).decode()
    return (f'<div class="mini {cls}"><img src="data:image/jpeg;base64,{b}" '
            f'alt="" loading="lazy"></div>')


def yt_link(q, label, cls="yt"):
    return (f'<a class="{cls}" href="{YT + urllib.parse.quote(q)}" target="_blank" '
            f'rel="noopener">{ICON_PLAY}{L(label)}</a>')


def spec(lbl, val):
    return f'<div class="sp"><span class="sl">{L(lbl)}</span>' \
           f'<span class="sv">{L(val)}</span></div>'


def ex_card(db, ex, n, ui):
    tier = ex.get("tier", "a")
    badge = f'<span class="tier {tier}">{L(ui["extra" if tier=="b" else "core"])}</span>'
    sp = "".join([spec(ui["sets"], ex["sets"]), spec(ui["reps"], ex["reps"]),
                  spec(ui["rest"], ex["rest"]), spec(ui["rpe"], ex["rpe"])])
    cue = f'<div class="cue">{L(ex["cue"], "p")}</div>' if ex.get("cue") else ""
    return f"""
<article class="card glass t{tier}">
  <div class="tag">{n:02d}</div>{badge}
  {imgs(db, ex)}
  <div class="body">
    <h3 class="en" dir="ltr">{ex['en']}</h3>
    <p class="de" dir="ltr">{ex['de']}</p>
    {L(ex['ar'], 'p', 'ar')}
    <div class="specs">{sp}</div>
    {cue}
    {yt_link(ex['yt'], ui['watch'])}
  </div>
</article>"""


def warm_card(db, ex, ui):
    return f"""
<article class="card warm glass">
  {imgs(db, ex, 1)}
  <div class="body">
    <h3 class="en" dir="ltr">{ex['en']}</h3>
    <p class="de" dir="ltr">{ex['de']}</p>
    {L(ex['ar'], 'p', 'ar')}
    <div class="specs one">{spec(ui['reps'], ex['reps'])}</div>
    <div class="cue">{L(ex['cue'], 'p')}</div>
    {yt_link(ex['yt'], ui['watch'])}
  </div>
</article>"""


def daily_card(db, it, ui):
    return f"""
<article class="card daily glass">
  {imgs(db, it, 1)}
  <div class="body">
    <h3 class="en" dir="ltr">{it['en']}</h3>
    {L(it['ar'], 'p', 'ar')}
    <div class="specs one">{spec(ui['reps'], it['reps'])}</div>
    <div class="cue">{L(it['cue'], 'p')}</div>
    {yt_link(it['yt'], ui['watch'])}
  </div>
</article>"""


def fb_card(db, f, ui):
    a = f["alt"]
    return f"""
<article class="fbc glass">
  <div class="side no">
    {mini(db, f)}
    <div class="lbl no">{L(ui['forbidden'])}</div>
    {yt_link(f['yt'], ui['watch_fb'], 'yt no')}
  </div>
  <div class="mid">
    <h3 class="en" dir="ltr">{f['en']}</h3>
    {L(f['ar'], 'p', 'ar')}
    <div class="why">{L(f['why'], 'p')}</div>
    <div class="swap">
      <span class="arrow">{ICON_SWAP}{L(ui['swap'])}</span>
      <div class="altrow">
        {mini(db, a, "sm")}
        <div>
          <div class="en alt" dir="ltr">{a['en']}</div>
          {L(a['ar'], 'div', 'ar alt')}
          {yt_link(a['yt'], ui['watch_alt'])}
        </div>
      </div>
    </div>
  </div>
</article>"""


CSS = """/* ═══ ١ · primitive ═══ */
:root{
  --ink-deep:#030304; --ink-base:#050506; --ink-raise:#0C0C11;
  --indigo-400:#7F8CF0; --indigo-deco:#5E6AD2;  /* زخرفي فقط — هالات ضوئية، لا يحمل نصاً */
  --green-500:#22C55E; --red-500:#EF4444;
  --white:#FFFFFF; --fg-100:#EDEDEF; --fg-500:#A2A8B3;
  --glass-a:.05; --glass-b:.08; --blur:15px;
  --sp-1:4px; --sp-2:8px; --sp-3:12px; --sp-4:16px; --sp-5:24px; --sp-6:36px;
  --fs-xs:12px; --fs-sm:13.5px; --fs-base:15px; --fs-lg:18px; --fs-xl:23px;
  --r:16px; --r-sm:10px; --r-pill:999px;
  --dur:220ms; --ease:cubic-bezier(.16,1,.3,1); --tap:44px;
}
/* ═══ ٢ · semantic ═══ */
:root{
  --color-bg:var(--ink-base); --color-raise:var(--ink-raise);
  --color-fg:var(--fg-100);   --color-muted:var(--fg-500);
  --color-primary:var(--indigo-400);
  --color-on-primary:var(--ink-deep);
  --color-allow:var(--green-500);   /* دلالي — يبقى */
  --color-forbid:var(--red-500);    /* دلالي — يبقى */
  --glass:rgba(255,255,255,var(--glass-a));
  --glass-hi:rgba(255,255,255,.09);
  --hair:rgba(255,255,255,var(--glass-b));
  --glow:rgba(127,140,240,.22);
}
/* ═══ ٣ · component ═══ */
:root{
  --card-bg:var(--glass); --card-border:var(--hair); --card-r:var(--r);
  --chip-bg:rgba(255,255,255,.06);
  --badge-core:var(--color-allow); --badge-extra:var(--chip-bg);
  --link-fg:var(--color-primary);  --alt-fg:var(--color-allow);
  --spec-fg:var(--color-primary);  --forbid-edge:rgba(239,68,68,.45);
}

*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{
  background:var(--color-bg);color:var(--color-fg);direction:rtl;
  font-family:"Tajawal",system-ui,sans-serif;font-size:var(--fs-base);
  line-height:1.75;padding-bottom:72px;-webkit-text-size-adjust:100%;
  min-height:100vh;position:relative;overflow-x:hidden;
}
/* تدرّج أساسي — لا أسود صافٍ (يسبب تلطّخ على OLED) */
body:before{content:"";position:fixed;inset:0;z-index:-2;
  background:linear-gradient(180deg,#0A0A0F 0%,var(--ink-deep) 100%)}
/* هالات ضوئية محيطة */
.blob{position:fixed;border-radius:50%;filter:blur(70px);z-index:-1;
  pointer-events:none;opacity:.10;background:var(--indigo-deco)}
.blob.b1{width:420px;height:420px;top:-120px;right:-90px;
  animation:drift1 26s ease-in-out infinite alternate}
.blob.b2{width:360px;height:360px;bottom:8%;left:-110px;
  background:var(--indigo-400);opacity:.07;
  animation:drift2 32s ease-in-out infinite alternate}
@keyframes drift1{to{transform:translate(-50px,70px) scale(1.12)}}
@keyframes drift2{to{transform:translate(60px,-50px) scale(1.08)}}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *,.blob{transition:none!important;animation:none!important}
}
.en,.tag,.sv,.sl,.eyebrow,.wd,.lg{font-family:"Barlow Condensed","Tajawal",sans-serif;
  letter-spacing:.012em}
.de{font-family:"Barlow","Tajawal",sans-serif}
.wrap{max-width:920px;margin:0 auto;padding:0 var(--sp-4)}

/* ── سطح زجاجي مشترك ── */
.glass{background:var(--card-bg);border:1px solid var(--card-border);
  border-radius:var(--card-r);backdrop-filter:blur(var(--blur));
  -webkit-backdrop-filter:blur(var(--blur))}

header{padding:var(--sp-5) 0;margin-bottom:var(--sp-4)}
.plate{padding:var(--sp-5);position:relative;overflow:hidden}
.plate:before{content:"";position:absolute;inset:0 0 auto;height:1px;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.28),transparent)}
.eyebrow{color:var(--color-primary);font-size:var(--fs-sm);letter-spacing:.2em;
  text-transform:uppercase;margin-bottom:var(--sp-2)}
h1{font-size:clamp(26px,6.4vw,40px);font-weight:700;line-height:1.18;
  letter-spacing:-.01em}
.sub{color:var(--color-muted);font-size:var(--fs-sm);margin-top:6px}
.frame{display:flex;flex-direction:column;gap:var(--sp-1);margin-top:var(--sp-4)}
.frow{display:flex;justify-content:space-between;gap:var(--sp-3);
  background:var(--chip-bg);padding:11px var(--sp-4);font-size:var(--fs-sm);
  border-radius:var(--r-sm)}
.frow b{color:var(--color-muted);font-weight:400;flex:0 0 auto}
.notice{border-right:2px solid var(--color-primary);
  background:rgba(127,140,240,.10);padding:var(--sp-3) var(--sp-4);
  margin-top:var(--sp-4);font-size:var(--fs-sm);
  border-radius:0 var(--r-sm) var(--r-sm) 0}

nav{position:sticky;top:0;z-index:40;
  background:rgba(5,5,6,.72);backdrop-filter:blur(18px) saturate(140%);
  -webkit-backdrop-filter:blur(18px) saturate(140%);
  border-bottom:1px solid var(--hair);margin-bottom:var(--sp-5)}
.tabs{display:flex;gap:6px;overflow-x:auto;padding:10px var(--sp-4);
  max-width:920px;margin:0 auto;scrollbar-width:none;align-items:center}
.tabs::-webkit-scrollbar{display:none}
.tab,.lg{flex:0 0 auto;background:var(--chip-bg);border:1px solid var(--hair);
  color:var(--color-muted);min-height:var(--tap);padding:0 var(--sp-4);
  border-radius:var(--r-pill);cursor:pointer;font:inherit;font-size:var(--fs-sm);
  white-space:nowrap;transition:all var(--dur) var(--ease)}
.tab:hover,.lg:hover{color:var(--color-fg);background:var(--glass-hi)}
.tab:active,.lg:active{transform:scale(.97)}
.tab[aria-selected="true"]{background:var(--color-primary);
  border-color:var(--color-primary);color:var(--color-on-primary);font-weight:700;
  box-shadow:0 0 20px var(--glow)}
.tab:focus-visible,.lg:focus-visible{outline:2px solid var(--color-fg);
  outline-offset:2px}
.langs{display:flex;gap:5px;margin-left:var(--sp-3);
  padding-left:var(--sp-3);border-left:1px solid var(--hair)}
.lg{padding:0 var(--sp-3);text-transform:uppercase;letter-spacing:.1em;
  font-size:var(--fs-xs)}
.lg[aria-pressed="true"]{background:var(--color-fg);color:var(--ink-deep);
  border-color:var(--color-fg);font-weight:700}
[data-l][hidden]{display:none}

section[hidden]{display:none}
h2{font-size:var(--fs-xl);margin:var(--sp-6) 0 var(--sp-2);line-height:1.3;
  font-weight:700;letter-spacing:-.005em;display:flex;align-items:center;
  gap:var(--sp-3)}
h2:before{content:"";width:3px;height:1.05em;border-radius:2px;
  background:var(--color-primary);box-shadow:0 0 12px var(--glow);flex:0 0 auto}
.lead{color:var(--color-muted);font-size:var(--fs-sm);margin-bottom:var(--sp-4);
  max-width:68ch}

.week{display:flex;flex-direction:column;gap:6px}
.wrow{display:grid;grid-template-columns:96px 1fr;gap:var(--sp-3);
  padding:var(--sp-3) var(--sp-4);font-size:var(--fs-sm);align-items:center;
  min-height:var(--tap);transition:all var(--dur) var(--ease)}
.wrow[data-go]{cursor:pointer}
.wrow[data-go]:hover{background:var(--glass-hi);transform:translateX(-3px)}
.wrow[data-go]:active{transform:scale(.99)}
.wrow.rest{opacity:.62}
.wd{color:var(--color-primary);font-size:var(--fs-base);font-weight:600}

/* ── بطاقة التمرين ── */
.card{display:grid;grid-template-columns:168px 1fr;margin-bottom:var(--sp-3);
  overflow:hidden;position:relative;transition:all var(--dur) var(--ease)}
.card:hover{background:var(--glass-hi);transform:translateY(-2px);
  box-shadow:0 12px 32px rgba(0,0,0,.36)}
.tag{position:absolute;top:var(--sp-2);right:var(--sp-2);
  background:rgba(5,5,6,.66);backdrop-filter:blur(8px);color:var(--color-fg);
  font-size:var(--fs-xs);font-weight:600;padding:3px 9px;z-index:2;
  border-radius:var(--r-pill);border:1px solid var(--hair)}
.tier{position:absolute;top:var(--sp-2);left:var(--sp-2);font-size:11px;
  padding:3px 10px;z-index:2;border-radius:var(--r-pill);
  font-family:"Tajawal",sans-serif;backdrop-filter:blur(8px)}
.tier.a{background:var(--badge-core);color:var(--ink-deep);font-weight:700}
.tier.b{background:rgba(5,5,6,.66);color:var(--color-muted);
  border:1px solid var(--hair)}
.shot{background:#E9ECF1;display:flex;align-items:center;overflow:hidden}
.shot img{width:50%;height:164px;object-fit:cover;display:block;
  filter:brightness(.95) contrast(1.03)}
.shot.drawn{background:rgba(255,255,255,.03);color:var(--color-primary);
  padding:var(--sp-3);justify-content:center}
.draw{width:100%;height:auto;max-height:140px}
.noimg{color:var(--color-muted);font-size:var(--fs-xs);padding:var(--sp-5);
  text-align:center;width:100%}
.body{padding:var(--sp-4)}
.en{font-size:var(--fs-lg);font-weight:600;line-height:1.24}
.de{font-size:var(--fs-xs);color:var(--color-muted);margin-top:1px}
.ar{font-size:var(--fs-sm);margin:6px 0 var(--sp-3)}
/* المواصفات كأقراص */
.specs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:var(--sp-3)}
.sp{background:var(--chip-bg);border:1px solid var(--hair);
  border-radius:var(--r-pill);padding:5px var(--sp-3);display:flex;
  align-items:baseline;gap:6px}
.sl{font-size:11px;color:var(--color-muted);text-transform:uppercase;
  letter-spacing:.07em}
.sv{font-size:var(--fs-sm);color:var(--spec-fg);font-weight:600}
.cue{font-size:var(--fs-sm);color:var(--color-muted);line-height:1.72;
  border-right:2px solid var(--hair);padding-right:var(--sp-3);
  margin-bottom:var(--sp-3)}
.yt{display:inline-flex;align-items:center;gap:7px;font-size:var(--fs-sm);
  color:var(--link-fg);text-decoration:none;
  border:1px solid rgba(127,140,240,.4);background:rgba(127,140,240,.09);
  padding:0 var(--sp-4);min-height:var(--tap);border-radius:var(--r-pill);
  cursor:pointer;transition:all var(--dur) var(--ease)}
.yt:hover{background:var(--link-fg);color:var(--color-on-primary);
  box-shadow:0 0 18px var(--glow)}
.yt:active{transform:scale(.97)}
.yt:focus-visible{outline:2px solid var(--color-fg);outline-offset:2px}
.yt svg{width:15px;height:15px;flex:0 0 auto}
.card.warm{grid-template-columns:136px 1fr}
.card.warm .shot,.card.warm .shot img{height:126px}
.card.warm .shot img{width:100%}
.card.daily .shot img{width:100%}

.divider{display:flex;align-items:center;gap:var(--sp-3);
  margin:var(--sp-5) 0 var(--sp-4);color:var(--color-muted);font-size:var(--fs-xs);
  text-align:center}
.divider:before,.divider:after{content:"";flex:1;height:1px;
  background:linear-gradient(90deg,transparent,var(--hair),transparent)}
.divider span{flex:0 1 auto;max-width:76%;line-height:1.65}
.note{padding:var(--sp-4);margin:var(--sp-3) 0;font-size:var(--fs-sm);
  line-height:1.78;border-radius:var(--r-sm);border:1px solid var(--hair)}
.note b{display:block;margin-bottom:5px}
.note.ok{border-right:2px solid var(--color-allow);background:rgba(34,197,94,.08)}
.note.ok b{color:var(--color-allow)}
.note.warn{border-right:2px solid var(--color-primary);
  background:rgba(127,140,240,.10)}
.note.warn b{color:var(--color-primary)}
.phase{padding:var(--sp-3) var(--sp-4);margin-bottom:var(--sp-3);
  font-size:var(--fs-sm)}
.phase b{color:var(--color-primary);font-weight:600}
.wtitle{display:flex;align-items:baseline;gap:var(--sp-3);flex-wrap:wrap;
  margin:var(--sp-6) 0 var(--sp-3)}
.wtitle h3{font-size:var(--fs-lg);font-weight:700;display:flex;
  align-items:center;gap:10px}
.wtitle h3:before{content:"";width:3px;height:1em;border-radius:2px;
  background:var(--color-primary)}
.wtitle .sub2{color:var(--color-muted);font-size:var(--fs-sm);flex:1 1 240px}

/* ── الممنوعات: الأحمر يبقى ── */
.hazard{height:12px;margin:var(--sp-6) 0 0;border-radius:var(--r) var(--r) 0 0;
  background:repeating-linear-gradient(45deg,var(--color-forbid) 0 13px,
    transparent 13px 26px);opacity:.85}
.danger{border:1px solid var(--forbid-edge);border-top:none;
  background:rgba(239,68,68,.055);padding:var(--sp-5);
  border-radius:0 0 var(--r) var(--r);backdrop-filter:blur(var(--blur))}
.danger h2:before{background:var(--color-forbid);box-shadow:none}
.fbc{display:grid;grid-template-columns:140px 1fr;margin-bottom:var(--sp-3);
  overflow:hidden;border-color:var(--forbid-edge);
  transition:all var(--dur) var(--ease)}
.fbc:hover{background:var(--glass-hi);transform:translateY(-2px)}
.side{display:flex;flex-direction:column}
.mini{background:#E9ECF1;flex:1;display:flex;align-items:center;
  justify-content:center;min-height:104px;overflow:hidden}
.mini img{width:100%;height:100%;object-fit:cover;display:block;
  filter:brightness(.95) contrast(1.03)}
.mini.drawn{background:rgba(255,255,255,.03);color:var(--color-primary);
  padding:var(--sp-2)}
.mini.drawn svg{max-height:84px;width:100%}
.mini.sm{width:72px;height:72px;min-height:0;flex:0 0 72px;
  border-radius:var(--r-sm);border:1px solid var(--hair)}
.mini.sm.drawn{color:var(--alt-fg)}
.lbl.no{background:var(--color-forbid);color:var(--ink-deep);
  font-size:var(--fs-xs);font-weight:700;text-align:center;padding:5px}
.yt.no{color:var(--color-forbid);border-color:rgba(239,68,68,.45);
  background:rgba(239,68,68,.10);font-size:var(--fs-xs);border-radius:0;
  border-width:1px 0 0 0;min-height:40px;justify-content:center;padding:0 6px}
.yt.no:hover{background:var(--color-forbid);color:var(--ink-deep);box-shadow:none}
.mid{padding:var(--sp-4)}
.why{font-size:var(--fs-sm);color:var(--color-muted);line-height:1.72;
  border-right:2px solid var(--forbid-edge);padding-right:var(--sp-3);
  margin:var(--sp-2) 0 var(--sp-3)}
.swap{border-top:1px dashed var(--hair);padding-top:var(--sp-3)}
.arrow{display:flex;align-items:center;gap:6px;color:var(--alt-fg);
  font-size:var(--fs-xs);margin-bottom:var(--sp-2);font-weight:700}
.arrow svg{width:13px;height:13px}
.altrow{display:flex;gap:var(--sp-3);align-items:center}
.en.alt{font-size:var(--fs-base);color:var(--alt-fg);font-weight:600}
.ar.alt{font-size:var(--fs-xs);color:var(--color-muted);margin:2px 0 var(--sp-2)}
.altrow .yt{font-size:var(--fs-xs);padding:0 var(--sp-3);min-height:40px;
  color:var(--alt-fg);border-color:rgba(34,197,94,.4);
  background:rgba(34,197,94,.09)}
.altrow .yt:hover{background:var(--alt-fg);color:var(--ink-deep);box-shadow:none}
.stops{list-style:none}
.stops li{padding:11px 26px 11px 0;border-bottom:1px solid var(--hair);
  font-size:var(--fs-sm);position:relative}
.stops li:before{content:"";position:absolute;right:0;top:19px;width:8px;
  height:8px;background:var(--color-forbid);border-radius:2px;
  box-shadow:0 0 10px rgba(239,68,68,.5)}
.stops li:last-child{border:none}
.emerg{background:var(--color-forbid);color:var(--ink-deep);
  padding:var(--sp-4);font-weight:700;margin-top:var(--sp-4);
  font-size:var(--fs-sm);border-radius:var(--r-sm)}

.targets{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--sp-2);
  margin-bottom:var(--sp-4)}
.tgt{background:var(--chip-bg);border:1px solid var(--hair);
  border-radius:var(--r-sm);padding:var(--sp-4) var(--sp-2);text-align:center}
.tv{display:block;font-family:"Barlow Condensed",sans-serif;font-size:26px;
  font-weight:700;color:var(--color-primary);line-height:1.1}
.tl{display:block;font-size:var(--fs-xs);color:var(--color-muted);margin-top:4px}
.meals{display:flex;flex-direction:column;overflow:hidden;
  margin-bottom:var(--sp-4)}
.meal{display:grid;grid-template-columns:110px 1fr 68px;gap:var(--sp-3);
  padding:var(--sp-3) var(--sp-4);border-bottom:1px solid var(--hair);
  align-items:baseline;font-size:var(--fs-sm)}
.meal:last-child{border-bottom:none}
.mname{color:var(--color-primary);font-weight:600}
.mtext{line-height:1.7}
.mkcal{font-family:"Barlow Condensed",sans-serif;color:var(--color-muted);
  text-align:left;font-size:var(--fs-base)}
.amt{display:inline-block;font-family:"Barlow Condensed",sans-serif;
  color:var(--color-allow);font-weight:600;margin-left:var(--sp-3)}
.hint{display:block;color:var(--color-muted);font-size:var(--fs-xs);margin-top:2px}
@media(max-width:560px){
  .targets{grid-template-columns:repeat(2,1fr)}
  .meal{grid-template-columns:1fr;gap:2px}
  .mkcal{text-align:right}
}
.list{display:flex;flex-direction:column;gap:6px}
.li{background:var(--chip-bg);border:1px solid var(--hair);
  border-radius:var(--r-sm);padding:var(--sp-3) var(--sp-4);font-size:var(--fs-sm)}
.li b{color:var(--color-primary);font-weight:600;display:block;
  font-size:var(--fs-sm);margin-bottom:2px}
.num{counter-reset:w}
.num .li{counter-increment:w;padding-right:46px;position:relative}
.num .li:before{content:counter(w);position:absolute;right:var(--sp-4);
  top:11px;color:var(--color-primary);font-family:"Barlow Condensed",sans-serif;
  font-size:var(--fs-lg);font-weight:600;opacity:.75}
footer{margin-top:var(--sp-6);padding:var(--sp-4);color:var(--color-muted);
  font-size:var(--fs-xs);line-height:1.85}

@media(max-width:768px){
  .card,.card.warm{grid-template-columns:1fr}
  .shot{border-bottom:1px solid var(--hair);height:150px}
  .shot img{height:150px}
  .card.warm .shot,.card.warm .shot img{height:126px}
}
@media(max-width:560px){
  .wrow{grid-template-columns:80px 1fr}
  .fbc{grid-template-columns:112px 1fr}
  .altrow{flex-wrap:wrap}
  .langs{margin-left:var(--sp-2);padding-left:var(--sp-2)}
}
@media print{nav,.blob{display:none}section[hidden]{display:block!important}}
"""

JS = """
const LANGS=['ar','de','en'], RTL=['ar'];
function setLang(lg){
  document.documentElement.lang=lg;
  document.documentElement.dir=RTL.includes(lg)?'rtl':'ltr';
  document.querySelectorAll('[data-l]').forEach(el=>{
    el.hidden = el.dataset.l!==lg;
  });
  document.querySelectorAll('.lg').forEach(b=>
    b.setAttribute('aria-pressed', b.dataset.lg===lg));
}
document.querySelectorAll('.lg').forEach(b=>
  b.addEventListener('click',()=>setLang(b.dataset.lg)));

const tabs=[...document.querySelectorAll('.tab')];
const secs=[...document.querySelectorAll('section')];
function show(id){
  tabs.forEach(t=>t.setAttribute('aria-selected',t.dataset.t===id));
  secs.forEach(s=>s.hidden=(s.id!==id));
  window.scrollTo({top:0,behavior:'smooth'});
}
tabs.forEach(t=>t.addEventListener('click',()=>show(t.dataset.t)));
document.querySelectorAll('[data-go]').forEach(el=>
  el.addEventListener('click',()=>show(el.dataset.go)));
setLang('ar');
"""


def build(d, db, out):
    ui = d["ui"]
    tabs = ['<div class="langs">' + "".join(
        f'<button class="lg" data-lg="{lg}" aria-pressed="{str(lg=="ar").lower()}">'
        f'{lg}</button>' for lg in LANGS) + "</div>"]
    tabs.append('<button class="tab" data-t="over" aria-selected="true">'
                + L(ui["tab_over"]) + '</button>')
    tabs += [f'<button class="tab" data-t="{s["id"]}" aria-selected="false">'
             + L(s["num"]) + '</button>' for s in d["sessions"]]
    tabs += ['<button class="tab" data-t="daily" aria-selected="false">'
             + L(ui["tab_daily"]) + '</button>',
             '<button class="tab" data-t="food" aria-selected="false">'
             + L(ui["tab_food"]) + '</button>',
             '<button class="tab" data-t="rules" aria-selected="false">'
             + L(ui["tab_rules"]) + '</button>',
             '<button class="tab" data-t="prog" aria-selected="false">'
             + L(ui["tab_prog"]) + '</button>']

    frame = "".join(f'<div class="frow"><b>{L(k)}</b><span>{L(v)}</span></div>'
                    for k, v in d["frame"])
    week = "".join(
        f'<div class="wrow glass{"" if sid else " rest"}"'
        f'{f" data-go={sid}" if sid else ""}>'
        f'<span class="wd">{L(day)}</span><span>{L(lab)}</span></div>'
        for day, lab, sid in d["week"])

    over = f"""<section id="over">
<h2>{L(ui['frame'], 'span')}</h2>
<div class="frame">{frame}</div>
<div class="note ok glass"><b>{L(ui['sleep_h'])}</b>{L(d['sleep_note'], 'span')}</div>
<div class="note warn glass"><b>{L(ui['weight_h'])}</b>{L(d['weight_note'], 'span')}</div>
<h2>{L(d['split']['title'], 'span')}</h2>
<p class="lead">{L(d['split']['body'], 'span')}</p>
<div class="frame">
  <div class="frow"><b>1&ndash;6</b><span>{L(d['split']['a'])}</span></div>
  <div class="frow"><b>7&ndash;9</b><span>{L(d['split']['b'])}</span></div>
</div>
<h2>{L(ui['week'], 'span')}</h2>
<p class="lead">{L(ui['week_lead'], 'span')}</p>
<div class="week">{week}</div>
<h2>{L(ui['missing'], 'span')}</h2>
<p class="lead">{L(ui['missing_lead'], 'span')}</p>
<div class="list num">{"".join(f'<div class="li">{L(m)}</div>'
                               for m in d["missing"])}</div>
</section>"""

    sess = ""
    for s in d["sessions"]:
        warm = "".join(warm_card(db, w, ui) for w in s["warmup_items"])
        parts, seen = [], False
        for i, e in enumerate(s["exercises"]):
            if e.get("tier") == "b" and not seen:
                seen = True
                parts.append(f'<div class="divider"><span>'
                             f'{L(ui["divider"])}</span></div>')
            parts.append(ex_card(db, e, i + 1, ui))
        sess += f"""<section id="{s['id']}" hidden>
<h2>{L(s['num'], 'span')} &mdash; {L(s['title'], 'span')}</h2>
<div class="wtitle"><h3>{L(ui['warmup'], 'span')}</h3>
  <span class="sub2">{L(s['warmup_note'], 'span')}</span></div>
{warm}
<div class="wtitle"><h3>{L(ui["exercises"], "span")}</h3></div>
{"".join(parts)}
<div class="phase glass"><b>{L(ui['cooldown'])}</b> {L(s['cooldown'], 'span')}</div>
</section>"""

    dl = d["daily"]
    daily = f"""<section id="daily" hidden>
<h2>{L(dl['title'], 'span')}</h2>
<p class="lead">{L(dl['note'], 'span')}</p>
{"".join(daily_card(db, i, ui) for i in dl['items'])}
</section>"""

    rules = f"""<section id="rules" hidden>
<h2>{L(ui['fb_title'], 'span')}</h2>
<p class="lead">{L(d['forbidden_note'], 'span')}</p>
<p class="lead">{L(ui['fb_lead'], 'span')}</p>
<div class="note warn glass">{L(d['forbidden_why_alt_video'], 'span')}</div>
{"".join(fb_card(db, f, ui) for f in d["forbidden"])}
<div class="hazard"></div>
<div class="danger">
  <h2 style="margin-top:0;border-color:var(--color-forbid)">
    {L(ui['stop_title'], 'span')}</h2>
  <ul class="stops">{"".join(f'<li>{L(x)}</li>' for x in d["stop"])}</ul>
  <div class="emerg">{L(d['emergency'], 'span')}</div>
</div>
</section>"""

    N = d["nutrition"]
    tg = "".join(f'<div class="tgt"><span class="tv">{L(v)}</span>'
                 f'<span class="tl">{L(k)}</span></div>' for k, v in N["targets"])
    src = "".join(
        f'<div class="li"><b>{L(a)}</b><span class="amt">{L(b)}</span>'
        f'<span class="hint">{L(c)}</span></div>' for a, b, c in N["sources"]["rows"])
    days = ""
    for day in N["days"]:
        rows = "".join(
            f'<div class="meal"><div class="mname">{L(m)}</div>'
            f'<div class="mtext">{L(txt)}</div>'
            f'<div class="mkcal">{kc}</div></div>'
            for m, txt, kc in day["meals"])
        days += (f'<div class="wtitle"><h3>{L(day["name"], "span")}</h3></div>'
                 f'<div class="meals glass">{rows}</div>')
    rules = "".join(f'<div class="li">{L(r)}</div>' for r in N["rules"])
    food = f"""<section id="food" hidden>
<h2>{L(N['title'], 'span')}</h2>
<div class="note warn glass">{L(N['provisional'], 'span')}</div>
<h2>{L(ui['targets'], 'span')}</h2>
<div class="targets">{tg}</div>
<div class="note glass" style="border-right:2px solid var(--color-primary)">
  <b>{L(ui['how'])}</b>{L(N['how'], 'span')}</div>
<div class="note ok glass">{L(N['protein_note'], 'span')}</div>
<h2>{L(N['sources']['title'], 'span')}</h2>
<div class="list">{src}</div>
{days}
<h2>{L(ui['rules_food'], 'span')}</h2>
<div class="list num">{rules}</div>
<div class="note warn glass">{L(N['gap'], 'span')}</div>
</section>"""

    prog = f"""<section id="prog" hidden>
<h2>{L(ui['prog_title'], 'span')}</h2>
<div class="list">{"".join(f'<div class="li"><b>{L(k)}</b>{L(v)}</div>'
                           for k, v in d["progress"])}</div>
<h2>{L(ui['work_title'], 'span')}</h2>
<p class="lead">{L(ui['work_lead'], 'span')}</p>
<div class="list num">{"".join(f'<div class="li">{L(w)}</div>'
                               for w in d["work"])}</div>
</section>"""

    html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t(d['title'], 'ar')}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&family=Barlow+Condensed:wght@500;600;700&family=Barlow:wght@400;500&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="blob b1"></div><div class="blob b2"></div>
<header><div class="wrap"><div class="plate glass">
  <div class="eyebrow">{d['gym']} &mdash; {L(d['weeks'])}</div>
  <h1>{L(d['title'], 'span')}</h1>
  <div class="sub">{L(d['block'], 'span')}</div>
  <div class="notice">{L(d['notice'], 'span')}</div>
</div></div></header>
<nav><div class="tabs" role="tablist">{"".join(tabs)}</div></nav>
<main class="wrap">{over}{sess}{daily}{food}{rules}{prog}
<footer class="glass">{L(d['ui']['footer'], 'span')}</footer>
</main>
<script>{JS}</script>
</body></html>"""
    Path(out).write_text(html, encoding="utf-8")
    print(f"تم البناء: {out}  ({Path(out).stat().st_size/1024:.0f} كيلوبايت)")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(1)
    build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")),
          Path(sys.argv[2]), sys.argv[3])

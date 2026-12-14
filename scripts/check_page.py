#!/usr/bin/env python3
"""فاحص جودة لصفحات البرامج — يطبّق قائمة تحقق ui-ux-pro-max."""
import re, sys, pathlib

def lum(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    c = [x/12.92 if x <= .03928 else ((x+.055)/1.055)**2.4 for x in c]
    return .2126*c[0] + .7152*c[1] + .0722*c[2]

def ratio(a, b):
    l1, l2 = sorted([lum(a), lum(b)], reverse=True)
    return (l1+.05)/(l2+.05)

def check(path):
    h = pathlib.Path(path).read_text(encoding='utf-8')
    out = []
    A = out.append

    # ١. لا إيموجي كأيقونة
    emoji = re.findall(r'[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]', h)
    A(("لا إيموجي كأيقونة", not emoji, f"{len(emoji)} إيموجي" if emoji else "نظيف"))

    # ٢. توكنز مو ألوان خام بالمكوّنات
    body = h[h.index('</style>'):] if '</style>' in h else h
    raw = re.findall(r'style="[^"]*#[0-9a-fA-F]{3,6}', body)
    A(("لا ألوان خام بالـ HTML", not raw, f"{len(raw)} موضع" if raw else "كلها توكنز"))
    A(("توكنز ثلاثية الطبقات", h.count('--color-') > 8
       and (h.count('--ink-') > 2 or h.count('--slate-') > 2),
       f"{len(set(re.findall(r'--[a-z0-9-]+:', h)))} توكن"))

    # ٣. الوصولية
    A(("focus-visible موجود", ':focus-visible' in h, ""))
    A(("prefers-reduced-motion", 'prefers-reduced-motion' in h, ""))
    A(("lang و dir", 'lang="ar"' in h and 'dir="rtl"' in h, ""))
    A(("viewport meta", 'name="viewport"' in h, ""))
    A(("كل الصور فيها alt", h.count('<img') == h.count('alt='),
       f"{h.count('<img')} صورة"))
    A(("SVG فيها aria-hidden أو role",
       h.count('<svg') <= h.count('aria-hidden') + h.count('role="img"'),
       f"{h.count('<svg')} عنصر"))

    # ٤. مساحات اللمس ≥ 44px
    taps = re.findall(r'min-height:var\(--tap\)', h)
    A(("مساحة لمس للعناصر الأساسية", len(taps) >= 2, f"{len(taps)} عنصر"))

    # ٥. مدة الحركة ضمن 150-300ms — نفحص إعلانات CSS فقط، مو كل الملف
    css = h[h.index('<style>'):h.index('</style>')] if '<style>' in h else ''
    decls = re.findall(r'(?:transition|animation)(?:-duration)?:[^;}]+', css)
    durs = [int(x) for d in decls for x in re.findall(r'(\d+)ms', d)]
    durs += [int(x) for x in re.findall(r'--dur[a-z-]*:\s*(\d+)ms', css)]
    A(("مدة الانتقال 150-300ms", all(150 <= d <= 300 for d in durs) if durs else True,
       f"{sorted(set(durs))}"))

    # ٦. نقاط الاستجابة
    bps = sorted({int(x) for x in re.findall(r'max-width:(\d+)px', h)})
    A(("نقاط استجابة متعددة", len(bps) >= 2, f"{bps}"))

    # ٧. التباين
    m = re.search(r'--ink-base:\s*(#\w{6})', h) or re.search(r'--slate-950:\s*(#\w{6})', h)
    bg = m.group(1) if m else '#050506'
    # السطح الزجاجي الفعلي = أبيض بشفافية فوق الأساس
    ga = re.search(r'--glass-a:\s*\.(\d+)', h)
    a = float('.' + ga.group(1)) if ga else 0.0
    bb = [int(bg.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)]
    surf = '#%02X%02X%02X' % tuple(round(255*a + c*(1-a)) for c in bb)
    bad = []
    # التوكنز المنتهية بـ -deco زخرفية (هالات، توهّج) ولا تحمل نصاً
    used = [v for k, v in re.findall(
        r'--((?:color-)?[a-z]*(?:indigo|green|red|fg)[a-z0-9-]*):\s*(#\w{6})', h)
        if not k.endswith('-deco')]
    for hexv in set(used):
        r = ratio(hexv, surf)
        if r < 4.5: bad.append(f"{hexv} {r:.1f}:1")
    A(("تباين ≥ 4.5:1", not bad, "; ".join(bad) if bad else "كل الألوان ناجحة"))

    # ٨. لا تخزين متصفح (ممنوع بالـ artifacts)
    A(("لا localStorage", 'localStorage' not in h and 'sessionStorage' not in h, ""))

    # ٨ب. الزجاجية — من إرشادات ui-ux-pro-max
    mb = re.search(r'--blur:\s*(\d+)px', h)
    main = int(mb.group(1)) if mb else 0
    A(("ضبابية الأسطح 10-20 بكسل", 10 <= main <= 20, f"{main}px"))
    A(("بادئة webkit للضبابية", h.count('-webkit-backdrop-filter') >= 1, ""))
    A(("حدّ شعري شفاف", 'rgba(255,255,255,.08' in h or '--glass-b:.08' in h, ""))
    A(("لا أسود صافٍ", '#000000' not in h and '#000;' not in h, ""))
    A(("الحركة تتوقف مع reduced-motion",
       'animation:none' in h.replace(' ', ''), ""))
    A(("انحناء موحّد للكروت", '--r:16px' in h, ""))

    # ٩. تعدد اللغات
    langs = re.findall(r'data-l="(\w+)"', h)
    counts = {l: langs.count(l) for l in set(langs)}
    balanced = len(set(counts.values())) == 1 if counts else False
    A(("كل نص بثلاث لغات", balanced and len(counts) == 3,
       f"{counts}" if counts else "لا يوجد"))
    A(("مبدّل لغة موجود", h.count('class="lg"') >= 3,
       f"{h.count(chr(39)+'lg'+chr(39)) or h.count('class=\"lg\"')} زر"))
    A(("العربية هي الظاهرة افتراضياً",
       'data-l="ar"' in h and h.count('data-l="ar" hidden') == 0, ""))
    A(("JS يضبط lang و dir", "documentElement.lang" in h
       and "documentElement.dir" in h, ""))

    # ١٠. سلامة القوالب
    A(("لا عناصر قالب مكسورة", not re.findall(r'\{[a-z_]+[\[\']', h), ""))

    ok = sum(1 for _, p, _ in out if p)
    for name, passed, note in out:
        print(f"  {'✓' if passed else '✗'} {name:<32} {note}")
    print(f"\n  {ok}/{len(out)} — الحجم {round(len(h.encode())/1024)} كيلوبايت")
    return ok == len(out)

if __name__ == '__main__':
    sys.exit(0 if check(sys.argv[1]) else 1)

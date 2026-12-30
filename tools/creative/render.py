"""Creative CertsClub carousels. Usage: python3 tools/creative/render.py post.json outdir
Writes slide1.jpg.. (1080x1350). Exits 1 if any text overflows or a font/theme/art is wrong.
Post JSON: vendor, code, theme (beam|notes|poster|countdown|terminal|blocks|magazine|night|transit|comic|stamp|sunrise), art, date (calendar art), slides[], caption.
In titles, *word* is highlighted. Slide types:
 cover  {kicker,title,sub,chip}        compare {title,left:{tag,head,text},right:{...},note}
 bars   {title,items:[[name,"17%"]],note}   bignum {num,title,text}
 list   {title,items:[[head,text]]}     facts {title,items:[[label,value]],note}
 cta    {title,text}
"""
import html, json, os, re, sys, base64
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = ("beam", "notes", "poster", "countdown", "terminal", "blocks", "magazine", "night", "transit", "comic", "stamp", "sunrise")

def fonts():
    out = []
    for f in sorted(os.listdir(HERE + "/fonts")):
        m = re.match(r"(.+)-latin-(\d+)-normal\.woff2", f)
        if m:
            b = base64.b64encode(open(f"{HERE}/fonts/{f}", "rb").read()).decode()
            out.append(f"@font-face{{font-family:'{m[1]}';font-weight:{m[2]};src:url(data:font/woff2;base64,{b})}}")
    return "".join(out)

def e(t): return html.escape(str(t), quote=False)
def hl(t): return re.sub(r"\*(.+?)\*", r"<mark>\1</mark>", e(t))
def num(p): return float(re.findall(r"[\d.]+", p)[-1])

# ---------- illustrations: --a accent, --l line, --s surface, --s2 second surface ----------
def g(body, vb="0 0 400 400"): return f'<svg class="art" viewBox="{vb}" fill="none" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
CLOUD = "M95 290a70 70 0 0 1-6-139 105 105 0 0 1 203-24 82 82 0 0 1 17 163z"
SHIELD = "M200 60l110 38v92c0 76-46 124-110 152-64-28-110-76-110-152V98z"
def art(kind, p):
    L, A, S, S2 = "var(--l)", "var(--a)", "var(--s)", "var(--s2)"
    if kind == "cloud":
        return g(f'<path d="{CLOUD}" fill="{S2}" transform="translate(18 20)"/><path d="{CLOUD}" fill="{S}" stroke="{L}" stroke-width="7"/>'
          f'<g stroke="{A}" stroke-width="8"><path d="M140 290v52h-46M200 290v80M260 290v52h46"/></g>'
          f'<g fill="{A}"><circle cx="86" cy="342" r="13"/><circle cx="200" cy="378" r="13"/><circle cx="314" cy="342" r="13"/></g>'
          + "".join(f'<rect x="135" y="{y}" width="130" height="30" rx="7" fill="{S2}" stroke="{L}" stroke-width="5"/><circle cx="156" cy="{y+15}" r="5" fill="{A}"/><path d="M196 {y+15}h48" stroke="{L}" stroke-width="5"/>' for y in (150, 190, 230)))
    if kind == "shield":
        return g(f'<path d="{SHIELD}" fill="{S2}" transform="translate(16 18)"/><path d="{SHIELD}" fill="{S}" stroke="{A}" stroke-width="9"/><path d="M200 88l84 29v74c0 58-34 96-84 120z" fill="{S2}" opacity=".6"/>'
          f'<rect x="145" y="180" width="110" height="86" rx="14" fill="{L}"/><path d="M166 180v-26a34 34 0 0 1 68 0v26" stroke="{L}" stroke-width="16"/><circle cx="200" cy="215" r="12" fill="{S}"/><path d="M200 220v22" stroke="{S}" stroke-width="9"/>')
    if kind == "books":
        c = e(p["code"])
        def bk(x, y, w, col, t, fg): return (f'<path d="M{x} {y}l26-20h{w}l-26 20z" fill="{S}"/><path d="M{x+w} {y}l26-20v50l-26 20z" fill="{L}"/>'
          f'<path d="M{x+w+6} {y+8}l18-14M{x+w+6} {y+20}l18-14M{x+w+6} {y+32}l18-14" stroke="{S}" stroke-width="2"/><rect x="{x}" y="{y}" width="{w}" height="50" rx="5" fill="{col}"/>'
          f'<text x="{x+w/2}" y="{y+34}" text-anchor="middle" font-family="barlow-condensed" font-weight="700" font-size="28" fill="{fg}">{t}</text>')
        return g(bk(40, 320, 290, S2, "PRACTICE", L) + bk(62, 262, 262, A, c, "var(--ink)") + bk(34, 204, 280, L, "REVIEW", "var(--ink)")
          + f'<path d="M150 184V78h70c30 0 46 14 46 42s-16 42-46 42h-34" stroke="{A}" stroke-width="0"/>'
          + f'<path d="M126 60h108l-10 66c-4 24-22 38-44 38s-40-14-44-38z" fill="{A}"/><path d="M128 76H96c0 34 16 50 42 52M232 76h32c0 34-16 50-42 52" stroke="{A}" stroke-width="10"/><path d="M180 164v14M148 182h64" stroke="{A}" stroke-width="14"/><path d="M180 78l9 18 20 3-14 14 3 20-18-9-18 9 3-20-14-14 20-3z" fill="{S}"/>')
    if kind == "calendar":
        mo, d, yr = p["date"]
        return g(f'<rect x="58" y="84" width="300" height="290" rx="22" fill="{S2}"/><rect x="44" y="70" width="300" height="290" rx="22" fill="{L}"/><path d="M44 92a22 22 0 0 1 22-22h256a22 22 0 0 1 22 22v52H44z" fill="{A}"/>'
          f'<path d="M92 44v44M296 44v44" stroke="{S}" stroke-width="16"/><text x="194" y="127" text-anchor="middle" font-family="barlow-condensed" font-weight="700" font-size="44" fill="var(--ink)">{e(mo)} {e(yr)}</text>'
          f'<text x="194" y="308" text-anchor="middle" font-family="anton" font-size="164" fill="var(--ink)">{e(d)}</text><path d="M344 296l-64 64h42a22 22 0 0 0 22-22z" fill="{S2}"/>')
    if kind == "firewall":
        b = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="46" rx="6" fill="{S if (i+r)%3 else S2}" stroke="{L}" stroke-width="5"/>' for r, y in enumerate(range(150, 350, 50)) for i, (x, w) in enumerate([(50, 96), (150, 96), (250, 96)] if r % 2 == 0 else [(50, 46), (100, 96), (200, 96), (300, 46)]))
        return g(b + f'<path d="M200 40c10 50 62 62 62 122a62 62 0 0 1-124 0c0-30 18-42 24-66 14 10 18 22 18 34 18-20 26-50 20-90z" fill="{A}"/><path d="M202 130c4 24 26 28 26 54a27 27 0 0 1-54 0c0-22 22-28 28-54z" fill="{L}"/>')
    if kind == "network":
        pts = [(200, 200), (80, 100), (320, 90), (70, 290), (330, 300), (200, 360), (200, 50)]
        return g("".join(f'<path d="M200 200L{x} {y}" stroke="{L}" stroke-width="6"/>' for x, y in pts[1:]) + f'<path d="M80 100L200 50 320 90 330 300 200 360 70 290z" stroke="{L}" stroke-width="6"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="{54 if i==0 else 28}" fill="{A if i in (0,2,3) else S}" stroke="{L}" stroke-width="6"/>' for i, (x, y) in enumerate(pts)) + '<path d="M178 200l16 16 30-34" stroke="var(--ink)" stroke-width="11"/>')
    if kind == "chip":
        pins = "".join(f'<path d="M{v} 60v50M{v} 290v50M60 {v}h50M290 {v}h50"/>' for v in (140, 180, 220, 260))
        return g(f'<g stroke="{A}" stroke-width="10">{pins}</g><rect x="100" y="100" width="200" height="200" rx="24" fill="{S}" stroke="{L}" stroke-width="8"/><rect x="138" y="138" width="124" height="124" rx="14" fill="{A}"/><text x="200" y="224" text-anchor="middle" font-family="anton" font-size="68" fill="var(--ink)">AI</text>')
    if kind == "database":
        return g("".join(f'<path d="M80 {y}v64c0 24 54 42 120 42s120-18 120-42v-64" fill="{S if i%2 else S2}" stroke="{L}" stroke-width="7"/><ellipse cx="200" cy="{y}" rx="120" ry="40" fill="{A if i==2 else S}" stroke="{L}" stroke-width="7"/><circle cx="112" cy="{y+56}" r="7" fill="{A}"/>' for i, y in enumerate((260, 180, 100))))
    if kind == "code":
        return g(f'<rect x="52" y="82" width="320" height="250" rx="22" fill="{S2}"/><rect x="36" y="66" width="320" height="250" rx="22" fill="{S}" stroke="{L}" stroke-width="7"/><path d="M36 118h320" stroke="{L}" stroke-width="7"/><g fill="{A}"><circle cx="66" cy="92" r="8"/><circle cx="92" cy="92" r="8"/><circle cx="118" cy="92" r="8"/></g><path d="M140 166l-46 46 46 46M252 166l46 46-46 46" stroke="{L}" stroke-width="15"/><path d="M218 152l-44 120" stroke="{A}" stroke-width="15"/>')
    if kind == "chart":
        return g("".join(f'<rect x="{60+i*76}" y="{340-h}" width="54" height="{h}" rx="8" fill="{A if i==3 else S if i%2 else S2}" stroke="{L}" stroke-width="6"/>' for i, h in enumerate((90, 140, 190, 260))) + f'<path d="M50 200l84-54 70 30 110-110" stroke="{L}" stroke-width="9"/><path d="M272 62h46v46" stroke="{L}" stroke-width="9"/><path d="M40 350h320" stroke="{L}" stroke-width="9"/>')
    if kind == "target":
        return g("".join(f'<circle cx="190" cy="215" r="{r}" fill="{c}" stroke="{L}" stroke-width="6"/>' for r, c in ((145, S), (98, S2), (50, A))) + f'<path d="M190 215L320 85" stroke="{L}" stroke-width="12"/><path d="M300 105l4-54 46-20v40h40l-20 46z" fill="{A}" stroke="{L}" stroke-width="6"/>')
    raise SystemExit(f"unknown art: {kind}")

CSS = """
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1350px;overflow:hidden}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;padding:84px;display:flex;flex-direction:column;background:var(--bg);color:var(--fg);font-family:'instrument-sans';font-weight:500}
.bgd{position:absolute;inset:0;z-index:0}.top,.main,.foot{position:relative;z-index:1}
.top{display:flex;justify-content:space-between;align-items:center;font:600 32px 'instrument-sans'}
.top b{font-weight:700}.main{flex:1;min-height:0;display:flex;flex-direction:column;padding:44px 0 34px}
.foot{display:flex;justify-content:space-between;align-items:center;font:600 32px 'instrument-sans'}
.dots{display:flex;gap:10px}.dots i{width:46px;height:9px;border-radius:9px;background:var(--dim)}.dots i.on{background:var(--a)}
h1,h2{font-family:var(--hf);font-weight:var(--hw);line-height:var(--lh);letter-spacing:var(--ls);text-wrap:balance}
h1{font-size:var(--h1)}h2{font-size:var(--h2)}mark{background:none;color:var(--a)}
.kick{font:600 42px var(--kf);color:var(--k);margin-bottom:18px}.sub{font-size:41px;line-height:1.36;margin-top:28px;color:var(--soft);max-width:860px}
.chip{align-self:flex-start;margin-top:34px;padding:16px 30px;border-radius:14px;background:var(--a);color:var(--ink);font:700 38px 'instrument-sans'}
.cover .main{justify-content:flex-end}.cover .art{position:absolute;right:-24px;top:10px;width:470px;height:470px}
.body{flex:1;display:flex;flex-direction:column;justify-content:center;margin-top:36px;min-height:0}
.note{font-size:34px;line-height:1.35;color:var(--soft);margin-top:30px}
.bar{margin:0 0 var(--bg-gap,34px)}.bar p{display:flex;justify-content:space-between;gap:24px;font-weight:600;font-size:var(--bf,40px);margin-bottom:12px}.bar p b{color:var(--k);white-space:nowrap}
.track{height:var(--bh,30px);border-radius:8px;background:var(--dim)}.track i{display:block;height:100%;border-radius:8px;background:var(--l2)}.bar.top1 .track i{background:var(--a)}
.li{display:flex;gap:32px;align-items:flex-start;padding:26px 0}.li+.li{border-top:3px solid var(--dim)}.li>b{flex:none;width:76px;height:76px;border-radius:50%;background:var(--a);color:var(--ink);font:700 42px/76px 'instrument-sans';text-align:center}
.li h3{font:700 44px/1.15 'instrument-sans'}.li p{font-size:36px;line-height:1.34;color:var(--soft);margin-top:8px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:26px}.card{background:var(--card);border-radius:24px;padding:38px 36px;min-height:270px;display:flex;flex-direction:column;justify-content:space-between}
.card span{font:600 34px 'instrument-sans';color:var(--csoft)}.card strong{font-family:var(--hf);font-weight:var(--hw);font-size:74px;line-height:1.04;color:var(--cfg)}.card.hot{background:var(--a)}.card.hot span,.card.hot strong{color:var(--ink)}
.cmp{display:flex;flex-direction:column;gap:26px}.cmp .card{min-height:0;gap:14px}.cmp .card p{font-size:37px;line-height:1.34;color:var(--csoft)}.cmp .hot p{color:var(--ink)}
.big{font-family:'anton';font-size:360px;line-height:1;color:var(--a);letter-spacing:-6px}
.cta .main{justify-content:center}.cta .art{width:400px;height:400px;margin-bottom:34px}.url{margin-top:48px;padding:34px 0;border-radius:22px;background:var(--a);color:var(--ink);text-align:center;font:700 58px 'instrument-sans'}

.beam{--bg:#081226;--fg:#f5f7fb;--soft:#b9c6dc;--dim:#1d2f50;--a:#ffb938;--k:#ffb938;--ink:#14100a;--l:#dfe9fa;--l2:#5d8fe0;--s:#15305d;--s2:#2b5aa5;--card:#122446;--cfg:#fff;--csoft:#b9c6dc;--hf:'barlow-condensed';--hw:700;--lh:.96;--ls:-1px;--h1:148px;--h2:98px;--kf:'barlow-condensed'}
.beam .bgd{background:linear-gradient(62deg,transparent 0 73%,rgba(255,185,56,.95) 73% 73.35%,rgba(255,185,56,.13) 73.35% 84%,transparent 84%),repeating-linear-gradient(0deg,rgba(120,160,225,.08) 0 2px,transparent 2px 54px),repeating-linear-gradient(90deg,rgba(120,160,225,.08) 0 2px,transparent 2px 54px)}
.beam:not(.cover) .bgd{background:linear-gradient(62deg,transparent 0 90%,rgba(255,185,56,.95) 90% 90.3%,rgba(255,185,56,.12) 90.3%),repeating-linear-gradient(0deg,rgba(120,160,225,.07) 0 2px,transparent 2px 54px),repeating-linear-gradient(90deg,rgba(120,160,225,.07) 0 2px,transparent 2px 54px)}

.notes{--bg:#f3f6ee;--fg:#17352b;--soft:#486157;--dim:#d3ded0;--a:#ff6b4a;--k:#d9431f;--ink:#fff;--l:#17352b;--l2:#2f7d62;--s:#fff;--s2:#a9d8c2;--card:#fff;--cfg:#17352b;--csoft:#486157;--hf:'bricolage-grotesque';--hw:800;--lh:1;--ls:-3px;--h1:122px;--h2:80px;--kf:'caveat-brush'}
.notes .bgd{background:repeating-linear-gradient(0deg,#dbe8dc 0 2px,transparent 2px 45px),repeating-linear-gradient(90deg,#dbe8dc 0 2px,transparent 2px 45px)}
.notes .kick{font-size:62px;font-weight:400;transform:rotate(-2deg);transform-origin:left}.notes mark{color:inherit;background:linear-gradient(101deg,transparent 1%,#ffe45c 3% 96%,transparent 98%) 0 72%/100% 58% no-repeat;padding:0 10px;margin:0 -10px}
.notes .card,.notes .li,.notes .bar{position:relative}.notes .card{border:4px solid #17352b;border-radius:8px;box-shadow:10px 10px 0 #a9d8c2}.notes .card.hot{background:#ffe45c}.notes .card.hot span,.notes .card.hot strong,.notes .hot p{color:#17352b}.notes .chip,.notes .url{border-radius:8px;transform:rotate(-1.5deg);background:#17352b}

.poster{--bg:#2a1163;--fg:#fff;--soft:#d9ccff;--dim:#46289a;--a:#c8f542;--k:#c8f542;--ink:#1a0b40;--l:#fff;--l2:#9c7bff;--s:#4a27b0;--s2:#7a4dff;--card:#3b1c88;--cfg:#fff;--csoft:#d9ccff;--hf:'anton';--hw:400;--lh:1.06;--ls:0;--h1:140px;--h2:88px;--kf:'instrument-sans'}
.poster .bgd{background:radial-gradient(circle at 82% 17%,#6b3bf0 0 285px,transparent 287px),radial-gradient(circle at 82% 17%,transparent 0 325px,#46289a 327px 335px,transparent 337px)}.poster:not(.cover) .bgd{background:radial-gradient(circle at 102% 2%,#6b3bf0 0 220px,transparent 222px)}

.countdown{--bg:#d92b1c;--fg:#fff;--soft:#ffe1d6;--dim:#b01c10;--a:#ffd23f;--k:#ffd23f;--ink:#2a0905;--l:#fff8ee;--l2:#ffa184;--s:#8f1208;--s2:#a5180c;--card:#ab190d;--cfg:#fff;--csoft:#ffe1d6;--hf:'anton';--hw:400;--lh:1.06;--ls:0;--h1:138px;--h2:88px;--kf:'space-mono'}
.countdown .bgd{background:repeating-linear-gradient(-45deg,#ffd23f 0 34px,#2a0905 34px 68px) 0 0/100% 30px no-repeat,repeating-linear-gradient(-45deg,#ffd23f 0 34px,#2a0905 34px 68px) 0 100%/100% 30px no-repeat}.countdown .kick{font-weight:700;font-size:34px}

.terminal{--bg:#0c1f1a;--fg:#eafff4;--soft:#a3c9b8;--dim:#1c3d33;--a:#3df29b;--k:#3df29b;--ink:#06120e;--l:#eafff4;--l2:#4b9f7e;--s:#14332a;--s2:#23594a;--card:#14332a;--cfg:#eafff4;--csoft:#a3c9b8;--hf:'space-mono';--hw:700;--lh:1.08;--ls:-5px;--h1:98px;--h2:66px;--kf:'space-mono'}
.terminal .bgd{inset:40px;border:4px solid #2b5f4f;border-radius:30px;background:linear-gradient(#17392f 0 96px,transparent 96px)}.terminal .bgd:before{content:"";position:absolute;right:40px;top:36px;width:24px;height:24px;border-radius:50%;background:#ffcf4a;box-shadow:-42px 0 #ff7a66}
.terminal .top{margin-top:-14px;padding:0 6px}.terminal .main{padding-top:64px}.terminal.cover .art{top:44px;right:0;width:420px;height:420px}.terminal .kick{font-weight:700;font-size:36px}.terminal .kick:before{content:"> "}.terminal .card strong{font-size:52px;letter-spacing:-2px}.terminal .chip,.terminal .url{border-radius:8px}

.blocks{--bg:#ffd6e4;--fg:#26123f;--soft:#5d3f74;--dim:#f5b3cb;--a:#2447ff;--k:#2447ff;--ink:#fff;--l:#26123f;--l2:#ff5a36;--s:#fff;--s2:#ffb01f;--card:#fff;--cfg:#26123f;--csoft:#5d3f74;--hf:'bricolage-grotesque';--hw:800;--lh:.98;--ls:-4px;--h1:128px;--h2:82px;--kf:'instrument-sans'}
.blocks .bgd{background:linear-gradient(#ff5a36,#ff5a36) 0 0/50% 560px no-repeat,linear-gradient(#ffb01f,#ffb01f) 100% 0/50% 560px no-repeat}.blocks:not(.cover) .bgd{background:linear-gradient(#ffb01f,#ffb01f) 100% 0/150px 150px no-repeat,linear-gradient(#ff5a36,#ff5a36) 100% 150px/75px 75px no-repeat}
.blocks.cover .art{left:50%;right:auto;transform:translateX(-50%);top:-24px;width:460px;height:460px}.blocks .card{border-radius:0}.blocks .chip,.blocks .url,.blocks .track,.blocks .track i{border-radius:0}

.magazine{--bg:#e9edf0;--fg:#101820;--soft:#4b5962;--dim:#cbd3d8;--a:#00796b;--k:#00796b;--ink:#fff;--l:#101820;--l2:#7f939d;--s:#fff;--s2:#86cfc3;--card:#fff;--cfg:#101820;--csoft:#4b5962;--hf:'barlow-condensed';--hw:700;--lh:.9;--ls:-3px;--h1:186px;--h2:112px;--kf:'instrument-sans'}
.magazine .bgd{border-top:26px solid #101820}.magazine.cover .main{justify-content:flex-start;padding-top:60px}.magazine.cover .art{top:auto;bottom:0;right:-10px;width:520px;height:520px}.magazine.cover .sub{max-width:760px}.magazine .card{border-radius:0;border-top:10px solid #101820}.magazine .card.hot{border-color:#101820}.magazine .chip,.magazine .url{border-radius:0}

.night{--bg:#101014;--fg:#fff;--soft:#c0bfd0;--dim:#2c2b38;--a:#ff8a5c;--k:#ffb199;--ink:#1c0d07;--l:#fff;--l2:#7f7be8;--s:#3532a0;--s2:#5b57d9;--card:#22212d;--cfg:#fff;--csoft:#c0bfd0;--hf:'bricolage-grotesque';--hw:700;--lh:1.02;--ls:-3px;--h1:116px;--h2:80px;--kf:'instrument-sans'}
.night .bgd{background:radial-gradient(ellipse 900px 560px at 50% 0,#4a45d6,transparent 72%)}.night:not(.cover) .bgd{background:radial-gradient(ellipse 760px 420px at 50% 100%,#3a36b0,transparent 72%)}.night.cover,.night.cta{text-align:center}.night.cover .art{left:50%;right:auto;transform:translateX(-50%);width:480px;height:480px}.night.cover .main,.night.cta .main{align-items:center}.night .chip{align-self:center;border-radius:99px}.night .url{width:100%;border-radius:99px}

.transit{--bg:#fff;--fg:#0a2342;--soft:#4a5f7a;--dim:#dce5ee;--a:#e4002b;--k:#c70026;--ink:#fff;--l:#0a2342;--l2:#0077c8;--s:#e6f1fa;--s2:#8cc4ea;--card:#e6f1fa;--cfg:#0a2342;--csoft:#4a5f7a;--hf:'instrument-sans';--hw:700;--lh:1.02;--ls:-4px;--h1:118px;--h2:76px;--kf:'instrument-sans'}
.transit .bgd{background:linear-gradient(#e4002b,#e4002b) 34px 0/16px 100% no-repeat,linear-gradient(#0077c8,#0077c8) 0 42px/100% 16px no-repeat}.transit .bgd:before{content:"";position:absolute;left:18px;top:26px;width:48px;height:48px;border-radius:50%;background:#fff;border:10px solid #0a2342}.transit .top{padding-top:10px}.transit .li>b{border-radius:14px}

.comic{--bg:#19c3e6;--fg:#0c0c0c;--soft:#0b3944;--dim:#0fa3c2;--a:#ffe600;--k:#0c0c0c;--ink:#0c0c0c;--l:#0c0c0c;--l2:#ff3d7f;--s:#fff;--s2:#ff3d7f;--card:#fff;--cfg:#0c0c0c;--csoft:#333;--hf:'anton';--hw:400;--lh:1.16;--ls:0;--h1:134px;--h2:86px;--kf:'caveat-brush'}
.comic .bgd{background:radial-gradient(circle,rgba(255,255,255,.55) 0 7px,transparent 8px) 0 0/34px 34px;-webkit-mask:linear-gradient(215deg,#000,transparent 48%)}.comic .kick{font-size:62px;font-weight:400}.comic mark{background:linear-gradient(transparent 17%,#ffe600 17% 85%,transparent 85%);color:#0c0c0c;padding:0 14px;margin:0 -6px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.comic .card,.comic .url,.comic .chip,.comic .track{border:6px solid #0c0c0c;border-radius:10px}.comic .card{box-shadow:12px 12px 0 #0c0c0c}.comic .grid,.comic .cmp{gap:38px;padding-right:12px}.comic .track{background:#fff;height:calc(var(--bh,30px) + 10px)}.comic .track i{border-radius:0}.comic .li>b{border:6px solid #0c0c0c;line-height:64px}.comic .big{color:#fff;-webkit-text-stroke:10px #0c0c0c;paint-order:stroke fill}

.stamp{--bg:#c99a63;--fg:#2b1608;--soft:#4b2c14;--dim:#b2834c;--a:#8c1d18;--k:#7a1612;--ink:#fff3df;--l:#2b1608;--l2:#5a3a1d;--s:#f7e6c8;--s2:#e2bd86;--card:#f7e6c8;--cfg:#2b1608;--csoft:#5a3a1d;--hf:'barlow-condensed';--hw:700;--lh:.94;--ls:-1px;--h1:152px;--h2:98px;--kf:'space-mono'}
.stamp .bgd{inset:36px;border:6px dashed #8a5c2c}.stamp .kick{font-size:34px;font-weight:700}.stamp .chip{background:none;border:6px solid #8c1d18;color:#8c1d18;transform:rotate(-3deg)}.stamp .card,.stamp .url{border-radius:4px}.stamp.cover .art{right:10px;width:450px;height:450px;transform:rotate(5deg)}

.sunrise{--bg:#ffc83d;--fg:#3a0f2b;--soft:#6b2f4c;--dim:#eeb021;--a:#d4145a;--k:#b30d49;--ink:#fff;--l:#3a0f2b;--l2:#ff7a1a;--s:#fff3cf;--s2:#ff9d3b;--card:#fff3cf;--cfg:#3a0f2b;--csoft:#6b2f4c;--hf:'bricolage-grotesque';--hw:800;--lh:.98;--ls:-4px;--h1:126px;--h2:82px;--kf:'instrument-sans'}
.sunrise .bgd{background:radial-gradient(circle at 50% 21%,#ff7a1a 0 250px,transparent 252px),repeating-conic-gradient(from 0deg at 50% 21%,#ffd664 0 9deg,transparent 9deg 18deg)}.sunrise:not(.cover) .bgd{background:radial-gradient(circle at 100% 0,#ff7a1a 0 150px,transparent 152px)}.sunrise.cover .art{left:50%;right:auto;transform:translateX(-50%);top:4px;width:400px;height:400px}
"""

def slide(p, s, i, n):
    t = s["type"]
    if t == "cover":
        m = art(p["art"], p) + f'<div class="kick">{e(s["kicker"])}</div><h1>{hl(s["title"])}</h1><p class="sub">{e(s["sub"])}</p>' + (f'<div class="chip">{e(s["chip"])}</div>' if s.get("chip") else "")
    elif t == "bignum":
        m = f'<div class="body"><div class="big">{e(s["num"])}</div><h2 style="margin-top:26px">{hl(s["title"])}</h2><p class="sub">{e(s["text"])}</p></div>'
    elif t == "cta":
        m = art(p.get("cta_art", p["art"]), p) + f'<h1 style="font-size:calc(var(--h1)*.8)">{hl(s["title"])}</h1><p class="sub">{e(s["text"])}</p><div class="url">www.certsclub.com</div>'
    else:
        it = s.get("items", [])
        if t == "bars":
            mx = max(num(v) for _, v in it); k = len(it)
            st = "" if k <= 5 else "--bf:35px;--bh:22px;--bg-gap:24px" if k <= 8 else "--bf:31px;--bh:16px;--bg-gap:17px"
            b = f'<div style="{st}">' + "".join(f'<div class="bar {"top1" if num(v)==mx else ""}"><p><span>{e(a)}</span><b>{e(v)}</b></p><div class="track"><i style="width:{num(v)/mx*100:.1f}%"></i></div></div>' for a, v in it) + "</div>"
        elif t == "list":
            b = "".join(f'<div class="li"><b>{j}</b><div><h3>{e(a)}</h3><p>{e(v)}</p></div></div>' for j, (a, v) in enumerate(it, 1))
        elif t == "facts":
            b = '<div class="grid">' + "".join(f'<div class="card {"hot" if j==0 else ""}"><span>{e(a)}</span><strong>{e(v)}</strong></div>' for j, (a, v) in enumerate(it)) + "</div>"
        elif t == "compare":
            b = '<div class="cmp">' + "".join(f'<div class="card {c}"><span>{e(x["tag"])}</span><strong>{e(x["head"])}</strong><p>{e(x["text"])}</p></div>' for c, x in (("", s["left"]), ("hot", s["right"]))) + "</div>"
        else: raise SystemExit(f"unknown slide type: {t}")
        m = f'<h2>{hl(s["title"])}</h2><div class="body">{b}' + (f'<p class="note">{e(s["note"])}</p>' if s.get("note") else "") + "</div>"
    dots = "".join(f'<i class="{"on" if j<=i else ""}"></i>' for j in range(n))
    return (f'<div class="s {p["theme"]} {t}"><div class="bgd"></div><div class="top"><span><b>{e(p["vendor"])}</b> {e(p["code"])}</span></div>'
            f'<div class="main">{m}</div><div class="foot"><div class="dots">{dots}</div><span>{"Swipe →" if i==0 else "Save this" if i==n-1 else ""}</span></div></div>')

CHECK = """()=>{const m=document.querySelector('.main'),r=[];const M=m.getBoundingClientRect();
for(const x of m.querySelectorAll('h1,h2,h3,p,strong,span,.chip,.big,.url,.card')){const b=x.getBoundingClientRect();
 if(b.right>1000||b.left<74||b.bottom>M.bottom+2||b.top<M.top-2||x.scrollWidth>x.clientWidth+4&&getComputedStyle(x).display!='inline')r.push(x.tagName+': '+x.textContent.slice(0,40))}
const h=m.querySelector('h1'),a=document.querySelector('.cover .art');if(h&&a){const k=m.querySelector('.kick').getBoundingClientRect();if(document.querySelector('.magazine')?m.querySelector('.sub').getBoundingClientRect().bottom>a.getBoundingClientRect().top+30:k.top<a.getBoundingClientRect().bottom-70)r.push('cover text runs into art: shorten title or sub')}return r}"""

def main():
    p = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    if p["theme"] not in THEMES: raise SystemExit("unknown theme: " + p["theme"])
    n = len(p["slides"]); bad = 0; head = f"<!doctype html><meta charset=utf-8><style>{fonts()}{CSS}</style>"
    with sync_playwright() as w:
        br = w.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(p["slides"]):
            pg.set_content(head + slide(p, s, i, n)); pg.evaluate("document.fonts.ready")
            for x in pg.evaluate(CHECK): bad = 1; print(f"slide {i+1} OVERFLOW {x}")
            pg.screenshot(path=f"{out}/slide{i+1}.jpg", type="jpeg", quality=93)
        br.close()
    print(f"{n} slides -> {out}"); sys.exit(bad)

if __name__ == "__main__": main()

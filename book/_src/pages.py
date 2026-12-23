# Builds every page of PH Volume 1 as HTML, then renders each to a JPG texture.
import json, os, glob, html
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, '..', 'out', 'pages')
PH = os.path.join(ROOT, 'ph')
META = json.load(open(os.path.join(PH, 'meta.json')))
FONTS = os.path.join(ROOT, '..', 'fonts')
PW, PHH = 900, 1188

def sess(s):
    return sorted(n for n in META if n.startswith(s + '_') and 'still' not in n)

def ph(name, x, y, w, rot=0, tape='top', frame='print', cap=None, z=1):
    iw, ih = META[name]
    h = round(w * ih / iw)
    tapes = ''
    if tape == 'top':
        tapes = f'<i class="tape" style="left:{w/2-60}px;top:-18px;transform:rotate({-rot*1.5+3}deg)"></i>'
    elif tape == 'corners':
        tapes = (f'<i class="tape s" style="left:-26px;top:-6px;transform:rotate(-38deg)"></i>'
                 f'<i class="tape s" style="right:-26px;top:-6px;transform:rotate(38deg)"></i>')
    elif tape == 'side':
        tapes = f'<i class="tape" style="right:-50px;top:{h/2-20}px;transform:rotate(84deg)"></i>'
    capt = f'<b class="cap">{cap}</b>' if cap else ''
    return (f'<figure class="ph {frame}" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);z-index:{z}">'
            f'<img src="file://{PH}/{name}" style="height:{h}px">{capt}{tapes}</figure>')

def note(x, y, w, text, rot=0, cls='', z=5):
    return f'<div class="note {cls}" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);z-index:{z}">{text}</div>'

def stamp(num, x, y, rot=-4, size=230):
    return f'<div class="stamp" style="left:{x}px;top:{y}px;font-size:{size}px;transform:rotate({rot}deg)">{num}</div>'

def label(x, y, text, rot=0, cls=''):
    return f'<div class="label {cls}" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)">{text}</div>'

CSS = f"""
@font-face{{font-family:Bagel;src:url(file://{FONTS}/BagelFatOne.ttf)}}
@font-face{{font-family:Grotesk;src:url(file://{FONTS}/SpaceGrotesk.ttf)}}
@font-face{{font-family:Caveat;src:url(file://{FONTS}/Caveat.ttf)}}
@font-face{{font-family:Marker;src:url(file://{FONTS}/PermanentMarker.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#222;width:{PW}px}}
.page{{position:relative;width:{PW}px;height:{PHH}px;overflow:hidden;background:#f7f3e8;font-family:Grotesk}}
.page::before{{content:'';position:absolute;inset:0;z-index:0;opacity:.55;
 background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .45  0 0 0 0 .4  0 0 0 0 .3  0 0 0 .13 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>")}}
.page.L::after{{content:'';position:absolute;inset:0;z-index:50;pointer-events:none;background:linear-gradient(270deg,rgba(40,30,10,.28) 0,rgba(40,30,10,.08) 40px,transparent 120px)}}
.page.R::after{{content:'';position:absolute;inset:0;z-index:50;pointer-events:none;background:linear-gradient(90deg,rgba(40,30,10,.28) 0,rgba(40,30,10,.08) 40px,transparent 120px)}}
.ph{{position:absolute;background:#fff;padding:12px 12px 14px;box-shadow:0 2px 3px rgba(0,0,0,.18),0 12px 28px rgba(0,0,0,.16)}}
.ph.pol{{padding:14px 14px 70px}}
.ph.bare{{padding:0}}
.ph img{{display:block;width:100%;object-fit:cover}}
.ph .cap{{position:absolute;left:18px;bottom:14px;font:500 38px Caveat;color:#1d1d24}}
.tape{{position:absolute;width:120px;height:38px;background:rgba(238,226,186,.78);box-shadow:0 1px 2px rgba(0,0,0,.08);z-index:3;
 clip-path:polygon(2% 8%,10% 0,22% 9%,35% 2%,50% 8%,64% 0,78% 7%,90% 1%,99% 9%,98% 92%,88% 100%,74% 93%,60% 100%,45% 92%,30% 100%,15% 93%,1% 100%)}}
.tape.s{{width:96px}}
.tape.y{{background:rgba(245,217,40,.75)}}
.tape.b{{background:rgba(61,63,242,.72)}}
.note{{position:absolute;background:#fffdf4;padding:22px 24px;font:600 40px/1.05 Caveat;color:#16161c;box-shadow:0 2px 3px rgba(0,0,0,.12),0 8px 18px rgba(0,0,0,.1)}}
.note.lined{{background:#fffdf4 repeating-linear-gradient(180deg,transparent 0 41px,rgba(61,63,242,.22) 41px 43px);padding-top:16px;line-height:43px}}
.note.y{{background:#f5d928}}
.note.blue{{background:#3d3ff2;color:#fff;font-size:32px;padding:18px 22px}}
.note.red{{background:#e8432f;color:#fff}}
.note.plain{{background:none;box-shadow:none;padding:0}}
.note .m{{font-family:Marker;font-weight:400}}
.stamp{{position:absolute;font-family:Bagel;color:#3d3ff2;line-height:.85;z-index:6;letter-spacing:-.02em}}
.label{{position:absolute;font:700 22px Grotesk;letter-spacing:.22em;text-transform:uppercase;color:#16161c;z-index:6;white-space:nowrap}}
.label.chip{{background:#16161c;color:#f7f3e8;padding:8px 14px}}
.label.blue{{background:#3d3ff2;color:#fff;padding:8px 14px}}
.h{{position:absolute;font-family:Bagel;color:#16161c;line-height:.92;z-index:6}}
.marker{{position:absolute;font-family:Marker;color:#16161c;z-index:6}}
.scrib{{position:absolute;z-index:6}}
.pn{{position:absolute;bottom:26px;font:700 18px Grotesk;letter-spacing:.2em;color:rgba(22,22,28,.45);z-index:7}}
.L .pn{{left:40px}} .R .pn{{right:40px}}
.cover{{background:#3d3ff2!important}}
.cover::before{{opacity:.9!important;mix-blend-mode:multiply}}
"""

def underline(x, y, w, col='#e8432f', rot=-2):
    return (f'<svg class="scrib" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)" width="{w}" height="40" viewBox="0 0 {w} 40">'
            f'<path d="M4 24 C {w*.25} 10, {w*.5} 34, {w*.75} 16 S {w-20} 22, {w-4} 14" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round"/></svg>')

def circle(x, y, w, h, col='#e8432f'):
    return (f'<svg class="scrib" style="left:{x}px;top:{y}px" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<ellipse cx="{w/2}" cy="{h/2}" rx="{w/2-8}" ry="{h/2-8}" stroke="{col}" stroke-width="6" fill="none" transform="rotate(-4 {w/2} {h/2})"/></svg>')

def arrow(x, y, rot=0, col='#16161c', s=1):
    return (f'<svg class="scrib" style="left:{x}px;top:{y}px;transform:rotate({rot}deg) scale({s})" width="150" height="90" viewBox="0 0 150 90">'
            f'<path d="M6 70 C 40 20, 90 10, 136 30 M 112 12 L 138 30 L 112 48" stroke="{col}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')

def page(side, inner, n=None, cls=''):
    pn = f'<div class="pn">{n:02d}</div>' if n is not None else ''
    return f'<section class="page {side} {cls}">{inner}{pn}</section>'

PAGES = []

# 0 · COVER
PAGES.append(page('R', f'''
<div class="h" style="left:80px;top:150px;font-size:150px;color:#fff;width:760px">Practise Hours.</div>
<div class="label" style="left:84px;top:96px;color:#fff;opacity:.85">Open studio · Dubai — London</div>
<div class="label chip" style="left:84px;top:520px;background:#fff;color:#3d3ff2;font-size:30px">Volume 1</div>
<div class="note y" style="left:460px;top:760px;width:340px;transform:rotate(5deg);z-index:8">Sessions 1.1 — 1.9<br><span class="m" style="font-size:30px">tap to open →</span></div>
<i class="tape" style="left:560px;top:742px;transform:rotate(-6deg);z-index:9"></i>
<div class="label" style="left:84px;top:1080px;color:#fff;opacity:.7;font-size:18px">practisehours.com · 2026</div>
<svg class="scrib" style="left:84px;top:600px" width="300" height="300" viewBox="0 0 300 300"><circle cx="150" cy="150" r="120" stroke="#fff" stroke-width="4" fill="none" stroke-dasharray="6 14" opacity=".6"/></svg>
<div class="marker" style="left:118px;top:690px;font-size:44px;color:#fff;transform:rotate(-8deg)">no brief.<br>just practise.</div>
''', cls='cover'))

# 1 · ABOUT (left)
a = sess('1.3'); b = sess('1.1')
PAGES.append(page('L', f'''
<div class="label chip" style="left:70px;top:70px">About · who we are</div>
<div class="h" style="left:66px;top:130px;font-size:96px;width:760px">What is<br>Practise<br>Hours?</div>
{underline(70, 440, 380)}
{note(70, 500, 470, "An open studio. Models, photographers, filmmakers &amp; stylists in one room, shooting with <u>no client brief</u>.", -2, 'lined')}
{note(110, 830, 430, "Free monthly sessions.<br>Paid booths &amp; collabs keep them free.", 3)}
{ph(a[3], 560, 470, 290, 5, 'top')}
{ph(b[5], 590, 860, 230, -6, 'corners')}
<div class="marker" style="left:76px;top:1050px;font-size:40px;color:#3d3ff2;transform:rotate(-3deg)">We don't perform. We practise.</div>
''', 1))

# 2 · CONTENTS (right)
rows = [('1.1','First Edition'),('1.2','Analog the Room'),('1.3','Studio Society'),('1.4','Playing Outside × MarkMakerz'),
        ('1.5','H5 Lab'),('1.6','Cà-Phin · JLT'),('1.7','Fashion Rerun · Al Quoz'),('1.8','Y2K Soundboy · Analog'),('1.9','LVLS · Al Quoz — next')]
lis = ''.join(f'<div style="display:flex;gap:22px;align-items:baseline;margin:0 0 6px"><span style="font:400 48px Bagel;color:#3d3ff2;width:104px">{n}</span><span style="font:600 40px Caveat">{html.escape(t)}</span></div>' for n,t in rows)
PAGES.append(page('R', f'''
<div class="label" style="left:120px;top:80px">Contents</div>
<div class="h" style="left:116px;top:120px;font-size:92px">Volume 1.</div>
<div style="position:absolute;left:120px;top:270px;z-index:6">{lis}</div>
{note(560, 1000, 290, '<span class="m" style="font-size:30px">swipe →</span><br>or tap a number below', 4, 'y')}
<i class="tape y" style="left:640px;top:984px;transform:rotate(-3deg);z-index:9"></i>
''', 2))

def session_spread(num, title, meta, ps, layout, notes, credits=None, n0=3):
    t = html.escape(title)
    L = R = ''
    if layout == 'A':
        L = f'''
{stamp(num, 64, 70)}
<div class="label chip" style="left:72px;top:300px">Session {num}</div>
<div class="h" style="left:68px;top:356px;font-size:{66 if len(t)<12 else 50}px;width:390px">{t}</div>
<div class="label" style="left:72px;top:{356+ (70 if len(t)<12 else 116)}px;font-size:16px;opacity:.7;white-space:normal;width:380px">{html.escape(meta)}</div>
{ph(ps[0], 470, 70, 360, 4, 'top')}
{ph(ps[1], 70, 600, 380, -3, 'corners')}
{note(480, 690, 340, notes[0], 3, 'lined')}
'''
        R = f'''
{ph(ps[2], 60, 60, 390, -2, 'top')}
{ph(ps[3], 480, 110, 360, 3, 'corners')}
{ph(ps[4], 90, 640, 330, 2, 'side')}
{ph(ps[5], 470, 600, 370, -4, 'top', 'pol', cap=notes[1])}
'''
    elif layout == 'B':
        L = f'''
{ph(ps[0], 60, 60, 420, -3, 'corners', 'pol', cap=notes[1])}
{stamp(num, 520, 90, 6, 200)}
<div class="label chip" style="left:520px;top:290px">Session {num}</div>
<div class="h" style="left:518px;top:346px;font-size:58px;width:330px">{t}</div>
<div class="label" style="left:520px;top:{346+(64 if len(t)<12 else 124)}px;font-size:17px;opacity:.7;white-space:normal;width:320px">{html.escape(meta)}</div>
{ph(ps[1], 470, 640, 380, 4, 'top')}
{note(80, 760, 340, notes[0], -3, 'y')}
'''
        R = f'''
{ph(ps[2], 70, 70, 500, 2, 'corners')}
{ph(ps[3], 590, 300, 250, -5, 'top')}
{ph(ps[4], 60, 600, 360, -2, 'top')}
{ph(ps[5], 450, 640, 380, 4, 'side')}
'''
    elif layout == 'C':
        L = f'''
<div class="label blue" style="left:70px;top:70px">Session {num}</div>
<div class="h" style="left:66px;top:130px;font-size:72px;width:780px">{t}</div>
{underline(70, 128+(80 if len(t)<20 else 150), 420, '#3d3ff2')}
<div class="label" style="left:72px;top:{128+(120 if len(t)<20 else 190)}px;font-size:18px;opacity:.7">{html.escape(meta)}</div>
{ph(ps[0], 70, 440, 400, -2, 'top')}
{ph(ps[1], 500, 400, 330, 4, 'corners')}
{note(520, 900, 320, notes[0], -4, 'lined')}
'''
        R = f'''
{ph(ps[2], 70, 60, 360, 3, 'top')}
{ph(ps[3], 460, 50, 380, -3, 'side')}
{ph(ps[4], 120, 620, 640, -1, 'corners', 'pol', cap=notes[1])}
'''
    if credits:
        R += note(500, 1000, 360, credits, 3, 'blue')
    PAGES.append(page('L', L, n0))
    PAGES.append(page('R', R, n0 + 1))

s = sess('1.1')
session_spread('1.1', 'First Edition', 'First Edition · 18 frames · 2026', [s[2], s[0], s[4], s[3], s[6], s[5]], 'A',
               ['where it<br>all started.', 'the first room'], n0=3)
s = sess('1.2')
session_spread('1.2', 'Analog the Room', 'Analog the Room · 27 frames · 2026', [s[3], s[2], s[4], s[0], s[6], s[1]], 'B',
               ['film, light<br>&amp; no brief.', 'shot on film'], n0=5)
s = sess('1.3')
session_spread('1.3', 'Studio Society', 'Studio Society · 26 frames · 2026', [s[3], s[1], s[0], s[6], s[2], s[4]], 'A',
               ['colour gels<br>&amp; good company.', 'teal hour'], n0=7)
s = sess('1.4')
session_spread('1.4', 'Playing Outside × MarkMakerz', 'Playing Outside × MarkMakerz · 25 Jul 2026', [s[4], s[2], s[0], s[5], s[1], s[3]], 'C',
               ['smiles<br>were mandatory.', 'all of us, practising'], n0=9)
s = sess('1.5')
session_spread('1.5', 'H5 Lab', 'H5 Lab · 30 frames · 2026', [s[1], s[3], s[0], s[5], s[2], s[6]], 'B',
               ['backstage<br>is the stage.', 'H5, Al Quoz'],
               credits='<span style="font-size:30px">shot by</span><br>@hmk_il · @dabibido.photos · @hadellle · @amaan.khullar', n0=11)

# 13/14 · 1.6 Cà-Phin (video)
st = [f'1.6_still{i}.jpg' for i in range(6)]
PAGES.append(page('L', f'''
{stamp('1.6', 64, 70)}
<div class="label chip" style="left:72px;top:300px">Session 1.6</div>
<div class="h" style="left:68px;top:356px;font-size:72px">Cà-Phin.</div>
<div class="label" style="left:72px;top:440px;font-size:18px;opacity:.7">Cà-Phin · Cluster F, JLT · 28 Sep 2026</div>
{ph(st[0], 470, 80, 380, 4, 'top', 'bare')}
{ph(st[2], 80, 520, 360, -3, 'corners')}
{ph(st[3], 460, 470, 380, 3, 'side')}
{note(90, 860, 380, 'vietnamese coffee,<br>a full room<br>&amp; a recap film →', -3, 'lined')}
{ph(st[4], 500, 840, 320, -4, 'top')}
''', 13))
PAGES.append(page('R', f'''
<div class="label" style="left:120px;top:84px">Recap · 0:36</div>
<div class="h" style="left:116px;top:124px;font-size:76px">The 1.6 film.</div>
{underline(120, 210, 360)}
<div style="position:absolute;left:150px;top:300px;width:640px;height:640px;z-index:4;background:#e9e2cd;border-radius:6px;box-shadow:inset 0 0 0 3px rgba(0,0,0,.06),0 10px 26px rgba(0,0,0,.18)">
  <div style="position:absolute;inset:0;border-radius:6px;background:repeating-linear-gradient(45deg,rgba(0,0,0,.025) 0 6px,transparent 6px 12px)"></div>
  <div style="position:absolute;left:0;right:0;top:0;height:150px;background:#ddd4bb;border-radius:6px 6px 60% 60%/6px 6px 40px 40px;box-shadow:0 6px 10px rgba(0,0,0,.12)"></div>
  <div class="label" style="left:40px;top:560px;font-size:16px;opacity:.6">Practise Hours · Disc 1.6</div>
</div>
<i class="tape" style="left:160px;top:290px;transform:rotate(-30deg);z-index:6"></i>
<i class="tape" style="left:690px;top:290px;transform:rotate(30deg);z-index:6"></i>
{note(500, 960, 330, '<span class="m" style="font-size:34px">tap the disc</span><br>to play ▶', 5, 'y')}
{arrow(330, 980, 200, '#e8432f')}
''', 14))

# 15/16 · 1.7 Fashion Rerun
cred = [('Shot &amp; edited','@tviisha_'),('Direction','@sshahedj'),('Styling','@thatgirlstyleclub'),('Starring','@aniqah.kh<br>@hadi.hassan'),('Location','@fashionrerun_vintage'),('With','@sonyprofilmmakingmea · @sonymea')]
liner = ''.join(f'<div style="margin-bottom:8px"><div style="font:700 14px Grotesk;letter-spacing:.2em;text-transform:uppercase;opacity:.6">{a}</div><div style="font:600 32px/1.02 Caveat">{b}</div></div>' for a,b in cred)
PAGES.append(page('L', f'''
{stamp('1.7', 64, 70)}
<div class="label chip" style="left:72px;top:300px">Session 1.7</div>
<div class="h" style="left:68px;top:356px;font-size:66px;width:760px">Fashion Rerun.</div>
<div class="label" style="left:72px;top:432px;font-size:18px;opacity:.7">Fashion Rerun Vintage · Al Quoz · Fri 30 Oct</div>
<div style="position:absolute;left:80px;top:500px;width:420px;z-index:6;background:#fffdf4;padding:26px 28px 10px;transform:rotate(-2deg);box-shadow:0 2px 3px rgba(0,0,0,.12),0 10px 22px rgba(0,0,0,.12)">
<div style="font:400 44px Bagel;margin-bottom:18px">“The Fit”</div>{liner}</div>
<i class="tape" style="left:230px;top:500px;transform:rotate(4deg);z-index:9"></i>
{note(540, 560, 300, 'a fashion short shot <u>during</u> the session.', 4, 'lined')}
{note(560, 880, 280, '<span class="m" style="font-size:52px">1.7</span><br>vintage racks, one camera.', -5, 'red')}
''', 15))
PAGES.append(page('R', f'''
<div class="label" style="left:120px;top:84px">Short film</div>
<div class="h" style="left:116px;top:124px;font-size:76px">The Fit.</div>
{underline(120, 210, 260, '#3d3ff2')}
<div style="position:absolute;left:150px;top:300px;width:640px;height:640px;z-index:4;background:#16161c;border-radius:6px;box-shadow:0 10px 26px rgba(0,0,0,.25)">
  <div style="position:absolute;left:0;right:0;top:0;height:150px;background:#26262e;border-radius:6px 6px 60% 60%/6px 6px 40px 40px;box-shadow:0 6px 10px rgba(0,0,0,.25)"></div>
  <div class="label" style="left:40px;top:560px;font-size:16px;color:#f7f3e8;opacity:.6">Practise Hours · Disc 1.7</div>
</div>
<i class="tape y" style="left:160px;top:290px;transform:rotate(-30deg);z-index:6"></i>
<i class="tape y" style="left:690px;top:290px;transform:rotate(30deg);z-index:6"></i>
{note(500, 960, 330, '<span class="m" style="font-size:34px">tap the disc</span><br>to watch ▶', 5, 'y')}
{arrow(330, 980, 200, '#e8432f')}
''', 16))

# 17 · 1.8 (left)
PAGES.append(page('L', f'''
{stamp('1.8', 64, 70)}
<div class="label chip" style="left:72px;top:300px">Session 1.8</div>
<div class="h" style="left:68px;top:356px;font-size:66px">Y2K Soundboy.</div>
<div class="label" style="left:72px;top:432px;font-size:18px;opacity:.7">Analog The Room · Sun 29 Nov · powered by Digg It</div>
<div style="position:absolute;left:90px;top:520px;width:330px;height:400px;border:4px dashed rgba(22,22,28,.3);transform:rotate(-3deg);z-index:3"></div>
<div style="position:absolute;left:470px;top:560px;width:330px;height:400px;border:4px dashed rgba(22,22,28,.3);transform:rotate(4deg);z-index:3"></div>
<div class="marker" style="left:140px;top:680px;font-size:40px;color:rgba(22,22,28,.55);transform:rotate(-3deg);z-index:4">photos<br>developing…</div>
{note(480, 980, 330, 'pages land here soon.', 3, 'lined')}
''', 17))
# 18 · 1.9 next (right)
PAGES.append(page('R', f'''
<div class="label blue" style="left:120px;top:84px">Next · Session 1.9</div>
<div class="h" style="left:116px;top:150px;font-size:118px;width:720px">LVLS,<br>Al Quoz.</div>
{underline(120, 400, 420)}
<div class="h" style="left:120px;top:470px;font-size:54px;color:#3d3ff2">Sun 27 Dec · 3–6PM</div>
{note(120, 600, 420, 'Come practise.<br>Bring a camera, a fit, or just yourself.', -2, 'lined')}
{note(460, 860, 360, '<span class="m" style="font-size:32px">be in volume 1</span><br>get the code on the day &amp; add your credits.', 4, 'y')}
<i class="tape" style="left:580px;top:846px;transform:rotate(-4deg);z-index:9"></i>
''', 18))
# 19 · BACK COVER
PAGES.append(page('L', f'''
<div class="h" style="left:80px;top:420px;font-size:110px;color:#fff;width:760px">See you at<br>the next one.</div>
<div class="label" style="left:84px;top:700px;color:#fff;opacity:.85">Volume 2 — 2027</div>
<div class="label" style="left:84px;top:1080px;color:#fff;opacity:.7;font-size:18px">practisehours.com · @practisehours</div>
''', cls='cover'))

doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(PAGES)}</body></html>'
open(os.path.join(ROOT, 'pages.html'), 'w', encoding='utf-8').write(doc)

if __name__ == '__main__':
    import sys
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': PW, 'height': PHH})
        pg.goto('file://' + os.path.join(ROOT, 'pages.html'))
        pg.wait_for_timeout(900)
        secs = pg.locator('section.page')
        for i in range(secs.count()):
            secs.nth(i).screenshot(path=os.path.join(OUT, f'p{i:02d}.jpg'), type='jpeg', quality=84)
        b.close()
    print(len(PAGES), 'pages')

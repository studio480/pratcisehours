import os
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.abspath(__file__)); F=R+'/../fonts'
def disc(label_inner):
    return f'''<div class="d"><div class="shine"></div><div class="label">{label_inner}</div><div class="clear"></div><div class="hole"></div></div>'''
css=f"""@font-face{{font-family:Bagel;src:url(file://{F}/BagelFatOne.ttf)}}@font-face{{font-family:Grotesk;src:url(file://{F}/SpaceGrotesk.ttf)}}
*{{margin:0;padding:0}}body{{background:transparent}}
.d{{position:relative;width:1024px;height:1024px;border-radius:50%;overflow:hidden;
 background:conic-gradient(from 20deg,#dfe3ea,#f7f7fb,#b9c2d6,#e8d6f0,#c6f0e6,#f6f0c2,#d9dfee,#ffffff,#bcc6dc,#f0d0e8,#c8ecf4,#e9edf4,#dfe3ea)}}
.shine{{position:absolute;inset:0;border-radius:50%;background:repeating-radial-gradient(circle at 50% 50%,rgba(255,255,255,.0) 0 3px,rgba(0,0,0,.035) 3px 5px),conic-gradient(from 300deg,transparent 0 20deg,rgba(255,255,255,.75) 32deg,transparent 46deg 200deg,rgba(255,255,255,.6) 212deg,transparent 226deg)}}
.label{{position:absolute;left:62px;top:62px;width:900px;height:900px;border-radius:50%;overflow:hidden}}
.clear{{position:absolute;left:392px;top:392px;width:240px;height:240px;border-radius:50%;background:rgba(220,225,235,.92);box-shadow:inset 0 0 0 10px rgba(255,255,255,.7)}}
.hole{{position:absolute;left:452px;top:452px;width:120px;height:120px;border-radius:50%;background:#000}}
"""
D16=disc(f'''<img src="file://{R}/ph/1.6_still3.jpg" style="width:100%;height:100%;object-fit:cover;object-position:60% 40%;filter:saturate(1.1)">
<div style="position:absolute;inset:0;background:radial-gradient(circle,transparent 55%,rgba(0,0,0,.35))"></div>
<div style="position:absolute;left:0;right:0;top:110px;text-align:center;font:400 120px Bagel;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.4)">1.6</div>
<div style="position:absolute;left:0;right:0;bottom:120px;text-align:center;font:700 34px Grotesk;letter-spacing:.3em;color:#fff">CÀ-PHIN · RECAP</div>''')
D17=disc(f'''<div style="width:100%;height:100%;background:#3d3ff2"></div>
<div style="position:absolute;left:0;right:0;top:100px;text-align:center;font:400 190px Bagel;color:#fff;line-height:1">1.7</div>
<div style="position:absolute;left:0;right:0;bottom:140px;text-align:center;font:400 96px Bagel;color:#f5d928">The Fit</div>
<div style="position:absolute;left:0;right:0;bottom:100px;text-align:center;font:700 19px Grotesk;letter-spacing:.2em;color:#fff;opacity:.85">PRACTISE HOURS · FASHION RERUN</div>''')
html=f'<html><head><style>{css}</style></head><body>{D16}{D17}</body></html>'
open(R+'/cds.html','w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={'width':1024,'height':1024})
    pg.goto('file://'+R+'/cds.html'); pg.wait_for_timeout(600)
    for i,n in enumerate(['cd-1-6','cd-1-7']):
        pg.locator('.d').nth(i).screenshot(path=f'{R}/../out/media/{n}.png',omit_background=True)
    b.close()

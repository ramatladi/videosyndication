import math,base64,subprocess,random
from playwright.sync_api import sync_playwright
B='node_modules/@fontsource/jost/files/jost-latin-%d-normal.woff2'
css=''.join("@font-face{font-family:Jost;font-weight:%d;src:url(data:font/woff2;base64,%s)}"%(w,base64.b64encode(open(B%w,'rb').read()).decode()) for w in(400,500,700))
C='#46e6ff'
def mark(transparent=False):
  # original Q mark, plus two tilted orbits and a lattice core
  s='<defs><mask id="m"><rect x="-400" y="-400" width="800" height="800" fill="#fff"/><path d="M12 20 L172 180" stroke="#000" stroke-width="62"/></mask></defs>'
  a=lambda d:(163*math.cos(math.radians(d)),163*math.sin(math.radians(d)))
  x0,y0=a(-5);x1,y1=a(54)
  if not transparent:
    s+='<g fill="none" stroke="#7fdcf2" stroke-width="5" opacity=".5"><ellipse rx="262" ry="92" transform="rotate(-32)"/><ellipse rx="262" ry="92" transform="rotate(28)"/></g>'
    s+=f'<circle r="163" fill="#071a33"/>'
  s+=f'<path d="M{x0} {y0} A163 163 0 1 0 {x1} {y1}" fill="none" stroke="{C}" stroke-width="36" mask="url(#m)"/>'
  for ang in(-75,-151):
    c,q=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    s+=f'<path d="M{c*178} {q*178}L{c*246} {q*246}" stroke="{C}" stroke-width="10"/><circle cx="{c*246}" cy="{q*246}" r="22" fill="{C}"/>'
  h=[(66*math.cos(math.radians(60*i-90))-14,66*math.sin(math.radians(60*i-90))-14) for i in range(6)]
  pts=' '.join(f'{x},{y}' for x,y in h)
  s+=f'<polygon points="{pts}" fill="none" stroke="{C}" stroke-width="9" opacity=".9"/>'
  s+=f'<path d="M12 12L170 170" stroke="#f6fbff" stroke-width="34"/><circle cx="170" cy="170" r="27" fill="#f6fbff"/>'
  return s
def page(w,h,body,bg): return f'<style>{css}*{{margin:0}}body{{width:{w}px;height:{h}px;background:{bg};overflow:hidden}}text{{font-family:Jost}}</style>{body}'
profile=page(800,800,f'<svg width="800" height="800"><defs><radialGradient id="g"><stop offset="0" stop-color="#0d2f58"/><stop offset="1" stop-color="#061428"/></radialGradient></defs><rect width="800" height="800" fill="url(#g)"/><g transform="translate(400 400) scale(1.18)">{mark()}</g></svg>','#061428')
wm=page(300,300,f'<svg width="300" height="300"><circle cx="150" cy="150" r="148" fill="#061428" opacity=".82"/><g transform="translate(150 152) scale(.46)">{mark(True)}</g></svg>','transparent')
def traces():
  o='';ys=[60,150,240,330,440,540,640,800,900,1000,1110,1200,1290,1380];ls=[250,330,420,300,480,380,300,340,460,400,300,420,340,260]
  for i,(y,l) in enumerate(zip(ys,ls)):
    d=42 if i%2 else -42;col=['#1f5f86','#1b7f98'][i%2]
    for f in(0,1):
      t='translate(2560 0) scale(-1 1)' if f else ''
      o+=f'<g transform="{t}" stroke="{col}" fill="none" stroke-width="3" opacity=".6"><path d="M0 {y}H{l-150}l42 {d}H{l}"/><circle cx="{l+7}" cy="{y+d}" r="6"/></g>'
  return o
orb=''.join(f'<ellipse cx="1280" cy="720" rx="{r}" ry="{r*.42}" transform="rotate({t} 1280 720)"/>' for r,t in((1080,-24),(1080,24),(1240,0),(900,-62),(900,62)))
nodes=''.join(f'<circle cx="{1280+r*math.cos(p)*math.cos(math.radians(t))-r*.42*math.sin(p)*math.sin(math.radians(t))}" cy="{720+r*math.cos(p)*math.sin(math.radians(t))+r*.42*math.sin(p)*math.cos(math.radians(t))}" r="9" fill="{C}" opacity=".75"/>' for r,t,p in((1080,-24,.3),(1080,24,3.6),(900,-62,2.9),(900,62,.35),(1080,-24,3.7)))
banner=page(2560,1440,f'''<svg width="2560" height="1440"><defs><radialGradient id="b" cx=".5" cy=".5" r=".65"><stop offset="0" stop-color="#0c2c54"/><stop offset=".55" stop-color="#081d3a"/><stop offset="1" stop-color="#040e1e"/></radialGradient><radialGradient id="k"><stop offset=".6" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient><mask id="c"><rect width="2560" height="1440" fill="#fff"/><ellipse cx="1280" cy="720" rx="960" ry="330" fill="url(#k)"/></mask></defs>
<rect width="2560" height="1440" fill="url(#b)"/><g mask="url(#c)">{traces()}<g fill="none" stroke="#3aa9c9" stroke-width="2.5" opacity=".42">{orb}</g>{nodes}</g>
<g transform="translate(705 716) scale(.62)">{mark()}</g>
<text x="905" y="690" font-size="133" font-weight="700" fill="#f6fbff" textLength="1090" lengthAdjust="spacing">POST-QUANTUM</text>
<text x="909" y="790" font-size="84" font-weight="500" fill="{C}" textLength="1082" lengthAdjust="spacing">CYBERSECURITY EXPERTS</text>
<path d="M909 828H1991" stroke="#2b7f9b" stroke-width="2"/>
<text x="909" y="880" font-size="40" font-weight="500" fill="#c3dcea" textLength="1082" lengthAdjust="spacing">REAL INCIDENTS. BETTER DEFENSES.</text></svg>''','#040e1e')
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for n,w,h,t in(('profile.png',800,800,profile),('watermark.png',300,300,wm),('banner.png',2560,1440,banner)):
    g=b.new_page(viewport={'width':w,'height':h});g.set_content(t);g.evaluate('document.fonts.ready');g.wait_for_timeout(300);g.screenshot(path='new/'+n,omit_background=n=='watermark.png')
  b.close()
from PIL import Image,ImageDraw
im=Image.open('new/banner.png').convert('RGB');im.save('new/banner.jpg',quality=95)
s=Image.new('RGB',(1300,1000),'#888')
s.paste(im.resize((1300,731)),(0,0));s.paste(im.crop((507,508,2053,931)).resize((760,208)),(0,750))
pr=Image.open('new/profile.png').convert('RGB');s.paste(pr.resize((200,200)),(790,750));s.paste(pr.resize((48,48)),(1010,750))
wmk=Image.open('new/watermark.png').resize((150,150));s.paste(wmk,(1080,750),wmk);s.save('sheet.png')

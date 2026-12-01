#!/usr/bin/env python3
"""Paints every brush of the tools page the same way and saves what it painted, to tell brushes apart and size them (owner 1 Dec: keep distinct
brushes, at most 50 a tool; every brush as wide as the chosen size).

  python3 brush_sheet.py <tool> <out.json>     (after build.py; one browser, run tools side by side)

Per brush, on clean paper at the middle size: a slow blue stroke (how it paints when pressed), a fast one (what speed changes), a slow one from a
bucket a third full (what the bucket changes), and yellow across blue (how it mixes). Saved: each stroke's colours on a coarse grid, the slow
stroke's width, and its mean colour."""
import json, pathlib, re, sys
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent.parent
tool, out = sys.argv[1], sys.argv[2]
page = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else here / 'candidates.html'  # a page of this tool alone loads faster
ROWS = {'slow': 70, 'fast': 170, 'third': 270, 'mix': 370}
GRID = "([y])=>{const o=[];for(let dy=-40;dy<=40;dy+=3)for(let x=60;x<=420;x+=4){o.push(...__kb.color(x,y+dy),Math.round(255*__kb.alpha(x,y+dy)))}return o}"  # colour and paint, fine enough to see texture
WIDTH = "([y])=>{const w=[];for(let x=100;x<=380;x+=10){const a=[];let t=0;for(let dy=-120;dy<=120;dy++){const v=__kb.alpha(x,y+dy);a.push(v);t+=v}if(t<1)continue;let c=0,lo=null,hi=null;a.forEach((v,i)=>{c+=v;if(lo===null&&c>=0.05*t)lo=i;if(hi===null&&c>=0.95*t)hi=i});w.push(hi-lo+1)}if(!w.length)return 0;w.sort((a,b)=>a-b);return w[w.length>>1]}"  # the band that holds 90% of the paint across the stroke, scattered dabs included
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); q = b.new_page(viewport={'width': 1600, 'height': 1000})
    q.goto(page.as_uri(), timeout=600000); q.wait_for_function('window.__kb && __kb.ready', timeout=300000)
    cdp = q.context.new_cdp_session(q); q.click('#f-' + re.sub(r'\W+', '_', tool)); q.click('#size-2')
    def stroke(y, x0, x1, speed):  # px a second, moves 4 px apart, with their own times
        ox, oy = q.evaluate("()=>__kb.screenOf(0,0)"); n = int((x1 - x0) / 4); t = 1000.0
        for k in range(n + 1):
            t += 4 / speed; cdp.send('Input.dispatchMouseEvent', {'type': 'mousePressed' if k == 0 else 'mouseMoved', 'x': ox + x0 + 4 * k, 'y': oy + y, 'button': 'left', 'buttons': 1, 'clickCount': 1, 'timestamp': t})
        cdp.send('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': ox + x1, 'y': oy + y, 'button': 'left', 'buttons': 0, 'clickCount': 1, 'timestamp': t + 0.01})
    def bucket(c, third=False):
        q.evaluate("(id)=>document.getElementById(id).click()", 'c-' + c)
        if third: q.evaluate("(id)=>{const b=document.getElementById(id);b.dispatchEvent(new PointerEvent('pointerdown'))}", 'c-' + c); q.wait_for_timeout(560); q.evaluate("(id)=>document.getElementById(id).dispatchEvent(new PointerEvent('pointerup'))", 'c-' + c)
    res = {}
    brushes = json.loads((here / 'krita' / 'candidates' / 'list.json').read_text())
    for d, pack, name, *_ in dict(brushes)[tool]:
        try:
            q.evaluate("(id)=>{const t=document.getElementById(id);t.scrollIntoView({block:'nearest'});t.click()}", 'p-' + name)
            q.wait_for_function("()=>!__kb.loading()&&!__kb.warming()", timeout=20000); q.click('#clear')
            bucket('1e88e5'); stroke(ROWS['slow'], 40, 440, 300); stroke(ROWS['fast'], 40, 440, 2500)
            bucket('1e88e5', True); stroke(ROWS['third'], 40, 440, 300)
            bucket('1e88e5'); stroke(ROWS['mix'] - 8, 40, 300, 300); bucket('fdd835'); stroke(ROWS['mix'] + 8, 180, 440, 300)
            q.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>r()))")
            res[d + '/' + name] = {'grid': {k: q.evaluate(GRID, [y]) for k, y in ROWS.items()}, 'width': q.evaluate(WIDTH, [ROWS['slow']]),
                                   'mean': q.evaluate("()=>{const s=[0,0,0];let n=0;for(let x=60;x<420;x+=4)for(let dy=-20;dy<=20;dy+=2){if(__kb.alpha(x,70+dy)<0.3)continue;const c=__kb.color(x,70+dy);for(let i=0;i<3;i++)s[i]+=c[i];n++}return n?s.map(v=>Math.round(v/n)):null}")}
        except Exception as e: res[d + '/' + name] = {'error': str(e)[:100]}
        print(name[:40], res[d + '/' + name].get('width'), flush=True)
    pathlib.Path(out).write_text(json.dumps(res)); b.close()

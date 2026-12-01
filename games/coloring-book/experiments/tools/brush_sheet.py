#!/usr/bin/env python3
"""Paints every brush of the tools page the same way and saves what it painted, to tell brushes apart, size them and look at them (owner 1 Dec:
keep distinct brushes, at most 50 a tool; every brush as wide as its circle at every size; out what paints black, faint or all over the place).

  python3 brush_sheet.py <tool> <out.json> [page.html] [picture folder]     (after build.py; one browser, run tools side by side)

Per brush, on clean paper, blue from a full bucket: a slow stroke and a single tap at each of the five sizes (their widths at each: the band holding 96% of the paint), at the middle size a fast stroke
(what speed changes), a slow one from a bucket a third full (what the bucket changes), and yellow across blue (how it mixes). Saved: each
middle-size stroke's colours on a grid, the widths, how much of the paint lies far from the line, how solid it is, its colour; and a picture of the
middle-size slow stroke."""
import json, pathlib, re, sys, time
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent.parent
tool, out = sys.argv[1], sys.argv[2]
page = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else here / 'candidates.html'
shots = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else None
SIZES = [16, 32, 56, 96, 160]  # the page's five sizes (diameters)
SLOW = 550  # px a second: a finger's usual speed, as the tests stroke (tools/flows.py kc_line)
SIZE_ROWS = [40, 100, 175, 290, 450]  # where each size's slow stroke runs, and its single tap at TAP_X
TAP_X = 640
ROWS = {'slow': 175, 'fast': 640, 'third': 740, 'mix': 840}  # the middle-size strokes
GRID = "([y])=>{const o=[];for(let dy=-40;dy<=40;dy+=3)for(let x=60;x<=420;x+=4){o.push(...__kb.color(x,y+dy),Math.round(255*__kb.alpha(x,y+dy)))}return o}"
WIDTH = "([y,h])=>{const w=[];for(let x=100;x<=380;x+=10){const a=[];let t=0;for(let dy=-h;dy<=h;dy++){const v=__kb.alpha(x,y+dy);a.push(v);t+=v}if(t<1)continue;let c=0,lo=null,hi=null;a.forEach((v,i)=>{c+=v;if(lo===null&&c>=0.02*t)lo=i;if(hi===null&&c>=0.98*t)hi=i});w.push(hi-lo+1)}if(!w.length)return 0;w.sort((a,b)=>a-b);return w[w.length>>1]}"  # the band holding 90% of the paint across
FAR = "([y,s])=>{let near=0,far=0;for(let x=60;x<=420;x+=4)for(let dy=-60;dy<=60;dy+=2){const v=__kb.alpha(x,y+dy);if(Math.abs(dy)<=s*0.75)near+=v;else far+=v}return far/Math.max(1e-6,near+far)}"  # share of the paint beyond one and a half circles' width
TAP = "([x,y,h])=>{const r=[],c=[];let t=0;for(let d=-h;d<=h;d++){r.push(0);c.push(0)}for(let i=0;i<=2*h;i++)for(let j=0;j<=2*h;j++){const v=__kb.alpha(x-h+j,y-h+i);r[i]+=v;c[j]+=v;t+=v}if(t<1)return 0;const band=a=>{let s=0,lo=null,hi=null;a.forEach((v,i)=>{s+=v;if(lo===null&&s>=0.02*t)lo=i;if(hi===null&&s>=0.98*t)hi=i});return hi-lo+1};return Math.max(band(r),band(c))}"  # a single tap's width: the larger of its 96% bands across and down
SOLID = "([y,s])=>{let t=0,n=0;for(let x=100;x<=380;x+=4)for(let dy=-s/4;dy<=s/4;dy+=2){t+=__kb.alpha(x,y+dy);n++}return t/n}"  # how solid the middle of the stroke is
MEAN = "([y])=>{const s=[0,0,0];let n=0;for(let x=60;x<420;x+=4)for(let dy=-24;dy<=24;dy+=2){if(__kb.alpha(x,y+dy)<0.3)continue;const c=__kb.color(x,y+dy);for(let i=0;i<3;i++)s[i]+=c[i];n++}return n?s.map(v=>Math.round(v/n)):null}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); q = b.new_page(viewport={'width': 1600, 'height': 1000})
    q.goto(page.as_uri(), timeout=600000); q.wait_for_function('window.__kb && __kb.ready', timeout=600000)
    cdp = q.context.new_cdp_session(q); q.click('#f-' + re.sub(r'\W+', '_', tool))
    def stroke(y, x0, x1, speed):  # px a second, moves 4 px apart, with their own times
        ox, oy = q.evaluate("()=>__kb.screenOf(0,0)"); n = int((x1 - x0) / 4); t = time.time()  # real times: a made-up clock (1000 s) reads as a standing finger to the speed sensors
        for k in range(n + 1):
            t += 4 / speed; cdp.send('Input.dispatchMouseEvent', {'type': 'mousePressed' if k == 0 else 'mouseMoved', 'x': ox + x0 + 4 * k, 'y': oy + y, 'button': 'left', 'buttons': 1, 'clickCount': 1, 'timestamp': t})
        cdp.send('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': ox + x1, 'y': oy + y, 'button': 'left', 'buttons': 0, 'clickCount': 1, 'timestamp': t + 0.01})
    def tap(x, y):
        ox, oy = q.evaluate("()=>__kb.screenOf(0,0)")
        for kind in ('mousePressed', 'mouseReleased'): cdp.send('Input.dispatchMouseEvent', {'type': kind, 'x': ox + x, 'y': oy + y, 'button': 'left', 'buttons': 1 if kind == 'mousePressed' else 0, 'clickCount': 1})
    def bucket(c, third=False):
        q.evaluate("(id)=>document.getElementById(id).click()", 'c-' + c)
        if third: q.evaluate("(id)=>{const b=document.getElementById(id);b.dispatchEvent(new PointerEvent('pointerdown'))}", 'c-' + c); q.wait_for_timeout(560); q.evaluate("(id)=>document.getElementById(id).dispatchEvent(new PointerEvent('pointerup'))", 'c-' + c)
    res = json.loads(pathlib.Path(out).read_text()) if pathlib.Path(out).exists() else {}  # carries on where a stopped run left off
    brushes = json.loads((here / 'krita' / 'candidates' / 'list.json').read_text())
    for d, pack, name, *_ in dict(brushes)[tool]:
        k = d + '/' + name
        if k in res: continue
        try:
            q.evaluate("(id)=>{const t=document.getElementById(id);t.scrollIntoView({block:'nearest'});t.click()}", 'p-' + name)
            q.wait_for_function("()=>!__kb.loading()&&!__kb.warming()", timeout=20000); q.click('#clear'); bucket('1e88e5')
            widths, taps = [], []
            for i, (size, y) in enumerate(zip(SIZES, SIZE_ROWS)):
                q.click('#clear'); q.click('#size-%d' % i); stroke(y, 40, 440, SLOW); widths.append(q.evaluate(WIDTH, [y, max(30, size * 1.5)]))  # clean paper for each size: the measure's window reaches the next size's row
                q.click('#clear'); tap(TAP_X, y); taps.append(q.evaluate(TAP, [TAP_X, y, int(max(30, size * 1.5))]))
            q.click('#clear'); q.click('#size-2'); stroke(ROWS['slow'], 40, 440, SLOW); stroke(ROWS['fast'], 40, 440, 2500)
            bucket('1e88e5', True); stroke(ROWS['third'], 40, 440, SLOW)
            bucket('1e88e5'); stroke(ROWS['mix'] - 8, 40, 300, SLOW); bucket('fdd835'); stroke(ROWS['mix'] + 8, 180, 440, SLOW)
            q.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>r()))")
            res[k] = {'grid': {g: q.evaluate(GRID, [y]) for g, y in ROWS.items()}, 'widths': widths, 'taps': taps, 'far': q.evaluate(FAR, [ROWS['slow'], 56]),
                      'solid': q.evaluate(SOLID, [ROWS['slow'], 56]), 'mean': q.evaluate(MEAN, [ROWS['slow']])}
            if shots:
                bx = q.evaluate("()=>__kb.box('paper')")
                (shots / (re.sub(r'[^\w]+', '_', k) + '.png')).write_bytes(q.screenshot(clip={'x': bx[0] + 20, 'y': bx[1] + ROWS['slow'] - 60, 'width': 440, 'height': 120}))
        except Exception as e: res[k] = {'error': str(e)[:100]}
        print(name[:40], res[k].get('widths'), flush=True); pathlib.Path(out).write_text(json.dumps(res))  # after every brush: a page that hangs on one loses nothing
    b.close()

#!/usr/bin/env python3
"""Finds look-alike brushes on the tools page from the drawings a tap on a brush paints (owner 2 Dec: "use the 6 shapes for your lookalike detection
too"): his zigzag crossed by yellow and a circle, at the smallest and the second-to-biggest size (the page's own drawings, TOOLS PAGE section).

  python3 lookalikes.py paint <tool> <folder> [page.html]    taps every brush of the tool and saves its drawings (carries on where a stopped run left off)
  python3 lookalikes.py compare <folder>...                   each brush's look-alikes among all the folders' brushes, any tool (owner 2 Dec: "also comparing
                                                              with other brushes in other categories"), written into krita/candidates/list.json

Build the page with no look-alikes in list.json first (a tap paints the look-alikes too). Compared: the small drawings and the big ones, each
blurred to what the eye sees at a glance, and their grain; alike only when alike in both. Two brushes are alike when they differ less than ALIKE; one that mixes colours and one that does not are never alike (owner: keep both kinds)."""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
ALIKE = 0.25  # chosen by looking at pairs from 0.1 to 0.8 apart: below this they look the same at a glance
def name_of(k): return re.sub(r'[^\w]+', '_', k)
def paint(tool, folder, page):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); q = b.new_page(viewport={'width': 1600, 'height': 1000})
        q.goto(page.as_uri(), timeout=600000); q.wait_for_function('window.__kb && __kb.ready', timeout=600000); q.click('#f-' + re.sub(r'\W+', '_', tool))
        for d, pack, name, *_ in dict(json.loads(LIST.read_text()))[tool]:
            f = folder / (name_of(d + '/' + name) + '.png')
            if f.exists(): continue
            try:
                q.click('#clear'); q.evaluate("(id)=>{const t=document.getElementById(id);t.scrollIntoView({block:'nearest'});t.click()}", 'p-' + name)  # a new paper: the drawings at its top
                q.wait_for_function("()=>!__kb.drawing()&&__kb.drawn()", timeout=120000)
                d0 = q.evaluate("()=>{const r=document.getElementById('paper').getBoundingClientRect(),d=__kb.drawn();return [r.left+scrollX,r.top+scrollY+d.bands[0],r.width,d.boxes.reduce((m,[x,y,w,h])=>Math.max(m,y+h),0),d.boxes.filter(([x])=>x>d.boxes[0][0]).reduce((m,[x])=>Math.min(m,x),1e9)]}")
                f.write_bytes(q.screenshot(clip={'x': d0[0], 'y': d0[1], 'width': d0[2], 'height': d0[3]})); (folder / 'big-from.txt').write_text(str(int(d0[4])))  # where the big drawings start
                print(name[:40], flush=True)
            except Exception as e: print('ERROR', name[:40], str(e)[:100], flush=True)
        b.close()
def compare(folders):
    import numpy as np
    from PIL import Image
    tools = json.loads(LIST.read_text())
    vec, mixes, tool_of = {}, {}, {}
    for folder in folders:
        tool = next(t for t, _ in tools if name_of(t) == folder.name)
        for f in sorted(folder.glob('*.png')):
            p = np.asarray(Image.open(f).convert('RGB'), dtype=float) / 255
            parts = []
            split = int((folder / 'big-from.txt').read_text())
            for c in (p[:, :split], p[:, split:]):  # the small drawings and the big ones, each counting as much: details show in the small, paint and grain in the big
                H, W = c.shape[0] // 20 * 20, c.shape[1] // 20 * 20; c = c[:H, :W]
                look = c.reshape(H // 10, 10, W // 10, 10, 3).mean(axis=(1, 3))  # what the eye sees at a glance
                e = c.mean(axis=2); g = np.abs(np.diff(e, axis=1))[:H - 20, :W - 20] + np.abs(np.diff(e, axis=0))[:H - 20, :W - 20]  # grain: how much the paint changes from pixel to pixel
                parts += [look.ravel(), g.reshape((H - 20) // 20, 20, (W - 20) // 20, 20).mean(axis=(1, 3)).ravel()]
            vec[f.stem] = parts; tool_of[f.stem] = tool
            green = (p[..., 1] > p[..., 0] + 0.12) & (p[..., 1] > p[..., 2] + 0.05)  # mixes: yellow over blue turns green
            mixes[f.stem] = bool(green.mean() > 0.01)
    sd = [np.std(np.stack([v[i] for v in vec.values()])) or 1 for i in range(4)]  # over every brush of every tool, so ALIKE means the same in each
    def dist(a, b): return max(sum(float(np.abs(a[i] - b[i]).mean() / sd[i]) for i in r) for r in ((0, 1), (2, 3)))  # alike only when alike small and big
    for tool, brushes in tools:
        for b in brushes:
            k = name_of(b[0] + '/' + b[2])
            if k not in vec: continue
            b[4:] = [[o[0] + '/' + o[2] for _, others in tools for o in others if o is not b and name_of(o[0] + '/' + o[2]) in vec and mixes[name_of(o[0] + '/' + o[2])] == mixes[k] and dist(vec[k], vec[name_of(o[0] + '/' + o[2])]) < ALIKE]]
        if any(t == tool for t in tool_of.values()): print(tool, sum(1 for b in brushes if b[4]), 'of', len(brushes), 'with look-alikes,', sum(1 for k in mixes if tool_of[k] == tool and mixes[k]), 'mix')
    if len(sys.argv) > 2 and sys.argv[1] == 'pairs':  # nearest pairs and how far apart, to choose ALIKE by looking
        return {k: sorted((dist(vec[k], vec[o]), o) for o in vec if o != k and mixes[o] == mixes[k])[:1] for k in vec}
    LIST.write_text(json.dumps(tools, ensure_ascii=False, indent=0))
if __name__ == '__main__':
    if sys.argv[1] == 'pairs': print(json.dumps(compare([pathlib.Path(f) for f in sys.argv[2:]])))
    elif sys.argv[1] == 'paint': paint(sys.argv[2], pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else here / 'candidates.html')
    else: compare([pathlib.Path(f) for f in sys.argv[2:]])

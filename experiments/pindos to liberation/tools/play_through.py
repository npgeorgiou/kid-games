from playwright.sync_api import sync_playwright
import os, pathlib, tempfile
PAGE=pathlib.Path(__file__).resolve().parent.parent/'pindos-test.html'
SHOTS=tempfile.mkdtemp()
STEP="""()=>{if(!document.getElementById('panel').hidden){const o=document.querySelector('.toss')||document.getElementById('ok');if(document.getElementById('home'))return 'end';o.click();return 'panel'}
if(busy||!human(s.turn))return '';if(held!==null){pileAt(bestPlace(s,held).spot).click();return ''}const a=decide(s);if(a.take)pileAt(a.take.spot).querySelector('.take').click();else document.getElementById('deck').click();return ''}"""
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1920,'height':1080});er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto(PAGE.as_uri());g.screenshot(path=os.path.join(SHOTS,'start.png'));res=[]
    for n,mode in enumerate(['#one','#two','#one','#two']):
        g.evaluate('pace=.02');g.click(mode);shots=set()
        for k in range(1500):
            r=g.evaluate("()=>document.getElementById('panel').hidden?(document.querySelector('.pile.go')&&s.mission>1?'place':''):(document.querySelector('.toss')?'toss':document.getElementById('home')?'end':'mission')")
            if n==0 and r and r not in shots:shots.add(r);g.wait_for_timeout(60);g.screenshot(path=os.path.join(SHOTS,r+'.png'))
            if g.evaluate(STEP)=='end':break
            g.wait_for_timeout(20)
        res.append((mode,k,g.evaluate('[wins(s,0),wins(s,1)]'),sorted(shots)));g.click('#home')
    print(res,'page errors:',er,'pictures in',SHOTS);b.close()

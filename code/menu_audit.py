"""Audit of the menu panel photographs (D30): opens every menu item in both themes on the preview
(port 8080), measures the contrast of every visible word against the exact background behind it (text hidden
for a second capture) and the tonal spread of the photograph, and saves a thumbnail of each state.
Run: python3 -P code/menu_audit.py   (needs playwright; output in /tmp/gaid_shots/states)
"""
import asyncio, io, json
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

def rel(c):
    c=np.asarray(c,dtype=float)/255; c=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
    return c[...,0]*0.2126+c[...,1]*0.7152+c[...,2]*0.0722
HIDE = "html.probe .mm *{color:transparent!important;text-shadow:none!important;text-decoration-color:transparent!important;caret-color:transparent!important} html.probe .mm input::placeholder{color:transparent!important}"
RECTS = """(menu)=>{const P=document.getElementById(menu), pr=P.getBoundingClientRect(), out=[];
 const w=document.createTreeWalker(P,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){ if(!n.textContent.trim())continue; const el=n.parentElement; const cs=getComputedStyle(el);
   if(cs.visibility==='hidden'||el.closest('[hidden]')||el.closest('.mm-pane:not(.on)'))continue;
   const r=document.createRange(); r.selectNodeContents(n);
   for(const q of r.getClientRects()){ if(q.width<2||q.height<2)continue;
     if(q.bottom<pr.top||q.top>pr.bottom)continue; if(parseFloat(cs.opacity)<0.05)continue;
     out.push({x:q.left,y:q.top,w:q.width,h:q.height,color:cs.color,op:parseFloat(cs.opacity)*parseFloat(getComputedStyle(el.closest('a,button,p,li')||el).opacity),t:n.textContent.trim().slice(0,30)});}}
 return {rects:out,box:[pr.left,pr.top,pr.width,Math.min(pr.height,innerHeight-pr.top)]};}"""
import os
PAGE=os.environ.get('AUDIT_PAGE','/'); OUTD='/tmp/gaid_shots/states'+PAGE.strip('/').replace('/','_'); os.makedirs(OUTD,exist_ok=True)   # D41: the home page header changes after 1.3 s, so the audit waits for it
async def main():
    res=[]
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for theme in ['light','dark']:
            pg=await b.new_page(viewport={'width':1300,'height':1000})
            errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            bad=[]; pg.on('response',lambda r: bad.append(r.url) if r.status>=400 else None)
            await pg.route('**/globe.js*', lambda r: r.abort())   # the globe is not part of the menus and is slow to draw in software
            await pg.goto('http://localhost:8080'+PAGE)
            if theme=='light': await pg.evaluate("localStorage.setItem('gaid-obs-theme-chosen','eos')"); await pg.reload()   # D68: pages open dark
            await pg.wait_for_selector('header.site:not(.intro)', state='attached', timeout=30000); await pg.wait_for_timeout(300)
            await pg.add_style_tag(content=HIDE)
            states=[]
            for k in range(6):
                states.append(('menu-topics','#menu-topics .mm-left >> nth=%d'%k,None))
                n=await pg.evaluate("document.querySelectorAll('#t%d a').length"%k)
                for j in range(n): states.append(('menu-topics','#menu-topics .mm-left >> nth=%d'%k,'#t%d a >> nth=%d'%(k,j)))
            for k in range(8): states.append(('menu-countries','#menu-countries .mm-left >> nth=%d'%k,None))
            states.append(('menu-search',None,None))
            for m,c in [('menu-methodology',8),('menu-data',4),('menu-about',4)]:
                for j in range(c): states.append((m,None,'#%s a >> nth=%d'%(m,j)))
            for i,(menu,first,hov) in enumerate(states):
                await pg.keyboard.press('Escape'); await pg.mouse.move(2,990); await pg.wait_for_timeout(100)
                await pg.click('.mm-trigger[data-menu="%s"]'%menu); await pg.wait_for_timeout(300)
                if first: await pg.hover(first)
                if hov: await pg.hover(hov)
                await pg.wait_for_timeout(900)
                label=await pg.evaluate("(()=>{const a=document.querySelector('#%s a:hover, #%s .mm-left.on');return a?a.textContent.trim().replace('→',''):'%s'})()"%(menu,menu,menu))
                shown=await pg.evaluate("[...document.querySelectorAll('#%s > .mm-bg.show')].map(l=>l.style.backgroundImage.split('/').pop().slice(0,-2)).join()"%menu)
                info=await pg.evaluate(RECTS,menu)
                x,y,w,h=info['box']; clip={'x':x,'y':y,'width':w,'height':h}
                normal=Image.open(io.BytesIO(await pg.screenshot(clip=clip))).convert('RGB')
                await pg.evaluate("document.documentElement.classList.add('probe')"); await pg.wait_for_timeout(60)
                bare=np.asarray(Image.open(io.BytesIO(await pg.screenshot(clip=clip))).convert('RGB'))
                await pg.evaluate("document.documentElement.classList.remove('probe')")
                L=rel(bare); worst=99
                for r in info['rects']:
                    x0,y0=int(r['x']-x),int(r['y']-y); x1,y1=int(x0+r['w'])+1,int(y0+r['h'])+1
                    reg=bare[max(y0,0):y1,max(x0,0):x1]
                    if reg.size==0: continue
                    col=np.array([float(v) for v in r['color'][r['color'].find('(')+1:-1].split(',')[:3]])
                    lum=rel(reg.reshape(-1,3)); idx=np.argsort(lum)
                    tl=rel(col)
                    # worst background pixel: the one closest in luminance to the text
                    pick = reg.reshape(-1,3)[idx[int(len(idx)*0.995)-1]] if tl>0.5 else reg.reshape(-1,3)[idx[int(len(idx)*0.005)]]
                    eff=r['op']*col+(1-r['op'])*pick
                    a,bb=float(rel(eff)),float(rel(pick)); c=(max(a,bb)+.05)/(min(a,bb)+.05)
                    if c<worst: worst=c; wt=r['t']
                grey=bare.mean(axis=2); spread=float(grey.std())
                normal.thumbnail((330,330)); normal.save(OUTD+'/%s_%02d.png'%(theme,i))
                res.append(dict(theme=theme,i=i,menu=menu,item=label,image=shown,min_contrast=round(worst,2),worst_text=wt,spread=round(spread,1)))
            print(theme,'states',len(states),'errors',errs[:2],'bad',bad[:3])
            await pg.close()
        await b.close()
    json.dump(res,open(OUTD+'/audit.json','w'),indent=0)
asyncio.run(main())

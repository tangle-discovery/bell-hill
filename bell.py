# Five players, each a whole ride: finger, scribble, uphill, and the keyboard at two sizes.
import time,sys,os
from playwright.sync_api import sync_playwright
from PIL import Image
W=os.getcwd()  # f2.html is one sealed frame around index.html
 how=sys.argv[1]; w,h,t={'finger':(350,640,True),'keys':(1100,720,False),'keysin':(610,660,False),'uphill':(1100,720,False),'scribble':(350,640,True)}[how]
import random; random.seed(7)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':w,'height':h},has_touch=t,is_mobile=t,offline=True); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.goto('file://'+W+'/f2.html'); time.sleep(2.5); f=g.frames[-1]; S=[]; T0=time.time()
    def s(): q=f'{W}/be-{how}-{len(S)}.png'; g.screenshot(path=q); S.append(q)
    st=lambda: f.evaluate('()=>__bh.state()'); s()
    if t: r=f.locator('.ht button').bounding_box(); g.touchscreen.tap(r['x']+r['width']/2,r['y']+r['height']/2)
    else: g.keyboard.press('Enter')
    time.sleep(2.5); s(); print(how,'after the card',{k:st()[k] for k in('firstTapDone','bellsRung','frame')},flush=True)
    if how in('keys','keysin'):
        k=g.keyboard; k.down('ArrowRight'); time.sleep(.5); k.down('ArrowUp'); time.sleep(.25); k.up('ArrowUp'); time.sleep(.3); k.down('ArrowDown'); time.sleep(.3); k.up('ArrowDown'); s(); n=0
        while time.time()-T0<30: time.sleep(1.2); (k.down if n%2 else k.up)('ArrowDown'); n+=1; s() if n in(1,4,9) else None
        k.up('ArrowDown'); k.up('ArrowRight'); print('strokes drawn while holding',st()['strokes'],st()['userHasDrawn'])
    else:
        P={'finger':[(w*(.1+.03*i),h*(.3+.013*i)+(10 if (i//4)%2 else 0)) for i in range(28)],'uphill':[(w*(.12+.026*i),h*(.6-.008*i)) for i in range(29)],'scribble':[(w*(.3+.25*random.random()+.01*i),h*(.35+.2*random.random())) for i in range(24)]}[how]
        g.mouse.move(*P[0]); g.mouse.down(); [ (g.mouse.move(*q,steps=2),time.sleep(.025)) for q in P]; s(); g.mouse.up(); time.sleep(4); s(); time.sleep(10); s()
    while time.time()-T0<88 and not st()['ending']==2: time.sleep(1)
    print(how,'ending after',round(time.time()-T0),'s'); time.sleep(4); s(); time.sleep(3); s(); print(st())
    if how=='keys': g.keyboard.press('n'); time.sleep(1.5); s(); print('new hill',{k:st()[k] for k in('userHasDrawn','ending')})
    print(how,'errors',er[:3],flush=True); b.close()
H=430; I=[Image.open(q).convert('RGB') for q in S]; I=[m.resize((int(m.width*H/m.height),H)) for m in I]; n=8 if t else 4; R=[I[i:i+n] for i in range(0,len(I),n)]; M=Image.new('RGB',(max(sum(m.width+6 for m in r) for r in R),len(R)*(H+6)),(255,255,255))
for j,r in enumerate(R):
    x=0
    for m in r: M.paste(m,(x,j*(H+6))); x+=m.width+6
M.save(f'{W}/be-{how}.jpg',quality=86)

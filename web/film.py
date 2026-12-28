"""Films the page for the README: images/play.gif, images/unfold.gif and stills.    python3 film.py   (playwright, ffmpeg)"""
import base64,os,subprocess,sys,tempfile
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__))+'/'; O=H+'../images/'; FPS=12.5; what=sys.argv[1:] or ['play','unfold','inside','family']
def gif(d,n,w,colors=96): subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',d+'/%04d.jpg','-vf',f'scale={w}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors={colors}:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle','-loop','0',O+n],check=True); print(n,round(os.path.getsize(O+n)/1e6,2),'MB')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    def page(w,h):
        g=b.new_page(viewport=dict(width=w,height=h)); g.goto('file://'+H+'../docs/index.html'); g.wait_for_timeout(1500); g.evaluate("window.__hold=1;for(const e of document.querySelectorAll('header,footer,.side'))e.style.display='none';__t.size()"); return g
    class Film:
        def __init__(s,g): s.d=tempfile.mkdtemp(); s.n=0; s.g=g
        def go(s,sec,js='',speed=1):
            for _ in range(round(sec*FPS)): u=s.g.evaluate(f"{js};__t.run({speed/FPS},{max(2,round(4*speed))});document.getElementById('v').toDataURL('image/jpeg',.93)"); open(f'{s.d}/{s.n:04d}.jpg','wb').write(base64.b64decode(u.split(',')[1])); s.n+=1
        def still(s,n): subprocess.run(['cp',f'{s.d}/{s.n-1:04d}.jpg',O+n],check=True)
    if 'play' in what:                                                          # one star, a touch, the game; then a jump to the last moves
        g=page(960,640); f=Film(g); g.evaluate("__t.set({seed:21,closer:.66})"); f.go(1.0); g.evaluate("__t.put()"); f.go(2.6); f.still('sky.jpg'); g.evaluate("__t.bot(2)"); f.go(4.4)
        long=lambda n:g.evaluate("(()=>{let i=0;while(__t.core.state===2&&__t.core.body.length<%d&&i++<9000)__t.sim(.02)})()"%n)
        long(9); f.go(3.2); f.still('look.jpg'); long(22); f.go(2.6,speed=2); long(25); f.go(2.4); gif(f.d,'play.gif',800)
    if 'family' in what:
        g=page(1280,720); f=Film(g); g.evaluate("__t.set({family:true,seed:5,closer:.8});__t.put();__t.run(3,60);__t.bot(2);__t.run(17,500);for(const e of document.querySelectorAll('.side'))e.style.display=''"); g.evaluate("__t.run(.2,4)"); g.screenshot(path='/tmp/fam.png'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/fam.png','-q:v','3',O+'family.jpg'],check=True)
    if 'inside' in what:
        g=page(1100,760); f=Film(g); g.evaluate("__t.set({seed:9});__t.put();__t.run(3,60);__t.bot(2);__t.run(26,700);__t.set({ins:1,now:1})"); f.go(.1); f.still('inside.jpg')
    if 'unfold' in what:
        g=page(960,680); f=Film(g); f.go(.4,speed=1.25); g.evaluate("__t.set({ap:1})"); f.go(3.4,speed=1.25); f.still('unfold.jpg'); g.evaluate("__t.set({ap:0})"); f.go(1.9,speed=1.25); gif(f.d,'unfold.gif',680,64)
    b.close()

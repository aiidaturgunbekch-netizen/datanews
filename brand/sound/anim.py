"""Renders DataNews opener / closer animations (1080x1920, 30 fps, 3.0 s) synced to dn_audio stings."""
import sys, pathlib, subprocess, os
from playwright.sync_api import sync_playwright
D = pathlib.Path('/home/claude/brand_audio'); FR = D / 'frames'
LOGO = 'file:///home/claude/post/logo_crop.png'
FPS, DUR = 30, 3.0

HTML = """<html><head><meta charset=utf-8><style>
*{margin:0;box-sizing:border-box} body{width:1080px;height:1920px;overflow:hidden;background:#041E52;font-family:Inter;position:relative}
#grid{position:absolute;inset:0;background-image:linear-gradient(rgba(32,199,181,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(32,199,181,.07) 2px,transparent 2px);background-size:90px 90px}
#glow{position:absolute;left:50%;top:50%;width:1400px;height:1400px;margin:-700px;border-radius:50%;background:radial-gradient(circle,rgba(32,199,181,.55),rgba(32,199,181,0) 60%)}
svg{position:absolute;inset:0}
.dot{fill:#20C7B5} .ring{fill:none;stroke:#20C7B5;stroke-width:6}
#flash{position:absolute;inset:0;background:#fff}

#tag{position:absolute;left:0;right:0;top:1300px;text-align:center;color:#fff;font-weight:700;font-size:48px}
#tag b{color:#20C7B5}
#src{position:absolute;left:0;right:0;top:1410px;text-align:center;color:#C8D2EE;font-size:34px;line-height:1.5}
</style></head><body><img id=bg src="BGIMG" style="position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover"><div id=glow></div>
<svg viewBox="0 0 1080 1920"><polyline id=line fill=none stroke="#20C7B5" stroke-width=10 stroke-linecap=round stroke-linejoin=round></polyline><g id=dots></g></svg>
<div id=lw style="position:absolute;left:50%;top:50%;width:820px;transform-origin:center"><img id=logo src="LOGO" style="width:820px;display:block"><div id=shine style="position:absolute;inset:-40px;background:linear-gradient(105deg,transparent 40%,rgba(255,255,255,.75) 50%,transparent 60%);mix-blend-mode:overlay;-webkit-mask:url(LOGO) center/820px no-repeat;mask:url(LOGO) center/820px no-repeat"></div></div><div id=flash></div><div id=tag></div><div id=src></div>
<script>
const MODE='MODE';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), ease=x=>1-Math.pow(1-clamp(x),3), back=x=>{x=clamp(x);const c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const P = [];
const HIT = MODE=='open' ? 0.2 : 0.45;
function render(t){
  const g=document.getElementById('dots'); let s='';
  P.forEach(([x,y,at],i)=>{ const k=t-at; if(k<0) return;
    const fade = t<HIT ? 1 : 1-ease((t-HIT)/0.2);
    const big = (MODE=="close"&&i>=3)?26:42;
    const r = big*back(k/0.25)*fade;
    s+=`<circle class=dot cx=${x} cy=${y} r="${r}" />`;
    const rr=big+ease(k/0.6)*120, ro=(1-clamp(k/0.6))*fade;
    s+=`<circle class=ring cx=${x} cy=${y} r="${rr}" opacity="${ro}" />`; });
  g.innerHTML=s;
  // connecting line (opener: chart; closer: underline of first three)
  const L=document.getElementById('line'); const seq = MODE=='open'?P:P.slice(0,3);
  let pts=[]; seq.forEach(([x,y,at],i)=>{ if(t>=at+0.08) pts.push(x+','+y); });
  L.setAttribute('points',pts.join(' ')); L.style.opacity = t<HIT?0.9:1-ease((t-HIT)/0.2);
  // glow builds to the hit, then settles behind the logo
  const gl=document.getElementById('glow');
  const pre = MODE=='open'? ease(t/0.9) : ease(t/0.45);
  gl.style.opacity = MODE=='open' ? 0.5*pre : (t<HIT ? 0 : 0.55*ease((t-HIT)/0.3)); gl.style.transform=`scale(${t<HIT?0.6+0.5*pre:1.1+0.05*Math.sin(t*3)})`;
  // white flash at the hit
  document.getElementById('flash').style.opacity = MODE=='open'?0:(t<HIT?Math.pow(clamp((t-HIT+0.12)/0.12),2):Math.max(0,1-(t-HIT)/0.35));
  // logo pops
  const lg=document.getElementById('lw'); const k=t-HIT;
  if(MODE=='open'){lg.style.opacity=ease(k/0.7); lg.style.transform=`translate(-50%,-62%) scale(${0.86+0.14*ease(k/0.9)})`;}
  else {lg.style.opacity = k<0?0:1; lg.style.transform=`translate(-50%,-62%) scale(${k<0?0:0.6+0.4*back(k/0.5)})`;}
  const sh=document.getElementById('shine'); const sk=MODE=='open'?(t-1.0)/0.8:(t-HIT-0.45)/0.7;
  sh.style.opacity = (sk>0&&sk<1)?1:0; sh.style.backgroundPosition=`${(sk*2-1)*900}px 0`; sh.style.backgroundSize='200% 100%';
  const bg=document.getElementById('bg');
  if(MODE=='close'&&t<HIT){bg.style.display='block'; bg.style.transform=`scale(${1+0.18*ease(t/HIT)})`; bg.style.filter=`blur(${8*t/HIT}px) brightness(${1+1.2*Math.pow(t/HIT,2)})`;} else bg.style.display='none';
  const tg=document.getElementById('tag'), sr=document.getElementById('src');
  tg.innerHTML = MODE=='open' ? 'Кыргызстанда эмне, кайда жана качан' : 'Толугураак: <b>datanews.kg</b>';
  tg.style.opacity=ease((t-HIT-(MODE=='open'?0.7:0.25))/0.4); tg.style.transform=`translateY(${(1-ease((t-HIT-0.2)/0.35))*30}px)`;
  sr.innerHTML = MODE=='close' ? 'SRCLINE' : '';
  sr.style.opacity=ease((t-HIT-0.4)/0.4);
}
</script></body></html>"""

BG = 'file:///home/claude/brand_audio/last_sogum.jpg'
def render(mode, out, srcline=''):
    FR.mkdir(exist_ok=True)
    for f in FR.glob('*.jpg'): f.unlink()
    html = HTML.replace('BGIMG', BG).replace('LOGO', LOGO).replace("'MODE'", f"'{mode}'").replace('SRCLINE', srcline)
    (D / 'anim.html').write_text(html)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto(f'file://{D}/anim.html'); pg.wait_for_timeout(500)
        for i in range(int(DUR * FPS)):
            pg.evaluate(f'render({i / FPS})')
            pg.screenshot(path=str(FR / f'{i:04d}.jpg'), type='jpeg', quality=92)
        b.close()
    tmp = str(out) + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(FR / '%04d.jpg'), '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '30', '-an', tmp], check=True)
    os.replace(tmp, out)

if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    render(mode, out, sys.argv[3] if len(sys.argv) > 3 else '')

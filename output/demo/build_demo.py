"""build_demo.py: write diagram.html and script_slides.html (self-contained, no network).

    python output/demo/build_demo.py

Sprites come from game/sprites_src (real game art) and are embedded as data URIs.
Colours: JackLabs.ai tokens read from https://jacklabs.ai/assets/tw.css and site.css
(see FACTS.md section 6). The failure red is a functional colour, not a brand colour.
"""
import base64
import io
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "game", "sprites_src")

# JackLabs.ai tokens (tw.css: gold-primary, gold-secondary, zinc-900, zinc-800, stone-50)
GOLD1, GOLD2, INK, PANEL, PAPER = "#b19053", "#d2b545", "#18181b", "#27272a", "#fafaf9"
FAIL = "#e5484d"  # functional, not a brand colour


def uri(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def crop(rel, w, h, frame=0):
    im = Image.open(os.path.join(SRC, rel)).convert("RGBA")
    return im.crop((frame * w, 0, frame * w + w, h))


def best_tile(im):
    """An 8x8 tile of the sprite with exactly 3 opaque colours (real art, checked here)."""
    best = None
    for ty in range(0, im.height - 7, 8):
        for tx in range(0, im.width - 7, 8):
            t = im.crop((tx, ty, tx + 8, ty + 8))
            cols = {p[:3] for p in t.getdata() if p[3] > 0}
            clear = sum(1 for p in t.getdata() if p[3] == 0)
            if len(cols) == 3 and clear <= 20:
                return t, sorted(cols)
            if len(cols) <= 3 and best is None:
                best = (t, sorted(cols))
    return best


percy = crop("chars/percy_battle.png", 24, 32)
zander = crop("chars/zander_battle.png", 24, 32)
constable = crop("enemies/police_constable_big.png", 64, 80)
mollie = crop("enemies/mollie_dunn_big.png", 64, 80)
tile, tile_cols = best_tile(percy)
assert len(tile_cols) <= 3, tile_cols
tile_hex = ["#%02x%02x%02x" % c for c in tile_cols]

SPR = {
    "percy": uri(percy), "zander": uri(zander), "constable": uri(constable),
    "mollie": uri(mollie), "tile": uri(tile),
}

DIAGRAM = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Why it works</title>
<style>
html,body{margin:0;height:100%%;background:#000;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;background:%(INK)s;
 color:%(PAPER)s;font-family:Faustina,"EB Garamond",Georgia,serif}
h1{position:absolute;left:0;top:34px;width:1920px;text-align:center;margin:0;font-size:92px;color:%(GOLD2)s;letter-spacing:2px}
.sub{position:absolute;left:0;top:140px;width:1920px;text-align:center;font-size:40px;color:%(GOLD1)s}
.box{position:absolute;top:240px;width:310px;height:310px;box-sizing:border-box;background:%(PANEL)s;
 border:8px solid %(GOLD1)s;box-shadow:10px 10px 0 #000;text-align:center;opacity:0;animation:pop .5s steps(5) forwards}
.box b{display:block;margin-top:22px;font-size:46px;color:%(GOLD2)s;line-height:1.05}
.box span{display:block;margin:16px 10px 0;font-size:40px;line-height:1.12}
.box img{image-rendering:pixelated;position:absolute;bottom:14px}
.arrow{position:absolute;top:350px;width:70px;font-size:70px;color:%(GOLD2)s;text-align:center;opacity:0;animation:pop .3s steps(3) forwards}
.limit{position:absolute;left:100px;top:640px;width:1720px;height:380px;box-sizing:border-box;background:%(PANEL)s;
 border:8px solid %(GOLD2)s;box-shadow:10px 10px 0 #000;opacity:0;animation:pop .5s steps(5) forwards;animation-delay:9s}
.limit h2{margin:20px 0 0 40px;font-size:60px;color:%(GOLD2)s}
.limit p{margin:14px 40px 0 40px;font-size:46px;line-height:1.2;width:960px}
.tile{position:absolute;right:60px;top:30px;width:240px;height:240px;border:6px solid %(PAPER)s;background:#3f3f46}
.sw{position:absolute;top:290px;width:56px;height:56px;border:4px solid %(PAPER)s}
.cap{position:absolute;right:300px;top:300px;width:340px;text-align:right;font-size:30px;color:%(GOLD1)s}
.spr{position:absolute;top:130px;width:128px;height:160px;image-rendering:pixelated}
.stamp{position:absolute;left:1100px;top:548px;font-size:56px;color:%(FAIL)s;border:8px solid %(FAIL)s;padding:6px 18px;
 background:%(INK)s;opacity:0;animation:stampin .3s steps(3) forwards;animation-delay:13.5s;z-index:5}
@keyframes pop{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}
@keyframes stampin{from{opacity:0;transform:rotate(-4deg) scale(2)}to{opacity:1;transform:rotate(-4deg) scale(1)}}
</style></head><body><div id="stage">
<h1>Why it works</h1>
<div class="sub">Small rules leave agents fewer ways to go wrong</div>

<div class="box" style="left:35px;animation-delay:.5s"><b>NAYIL</b><span>sets the goal and plays it</span></div>
<div class="arrow" style="left:345px;animation-delay:1.5s">&#9654;</div>
<div class="box" style="left:420px;animation-delay:2s"><b>MANAGER AGENT</b><span>splits work into small tasks</span></div>
<div class="arrow" style="left:730px;animation-delay:3s">&#9654;</div>
<div class="box" style="left:805px;animation-delay:3.5s"><b>WORKERS</b><span>Claude agents code; Meta drafts art</span></div>
<div class="arrow" style="left:1115px;animation-delay:4.5s">&#9654;</div>
<div class="box" style="left:1190px;animation-delay:5s"><b>GATES</b><span>checks that fail the build</span></div>
<div class="arrow" style="left:1500px;animation-delay:6s">&#9654;</div>
<div class="box" style="left:1575px;animation-delay:6.5s"><b>GAME</b>
 <img src="%(percy)s" style="left:36px;width:96px;height:128px"><img src="%(zander)s" style="left:168px;width:96px;height:128px">
</div>

<div class="limit"><h2>The NES rule: 8 by 8 tiles, 3 colours</h2>
 <p>Each 8 by 8 tile may use 3 colours plus clear. An agent that adds a fourth colour fails the check.</p>
 <img class="spr" src="%(mollie)s" style="left:1000px"><img class="spr" src="%(constable)s" style="left:1150px">
 <div class="tile"><img src="%(tile)s" style="width:100%%;height:100%%;image-rendering:pixelated"></div>
 <div class="sw" style="right:236px;background:%(c0)s"></div>
 <div class="sw" style="right:176px;background:%(c1)s"></div>
 <div class="sw" style="right:116px;background:%(c2)s"></div>
 <div class="cap" style="right:310px;top:296px;width:380px">a real tile from Percy</div>
</div>
<div class="stamp">4 COLOURS: BUILD FAILS</div>
</div>
<script>
function fit(){var s=Math.min(innerWidth/1920,innerHeight/1080),st=document.getElementById('stage');
 st.style.transform='scale('+s+')';st.style.left=((innerWidth-1920*s)/2)+'px';st.style.top=((innerHeight-1080*s)/2)+'px';}
addEventListener('resize',fit);fit();
document.addEventListener('click',function(){location.reload()});
</script></body></html>
"""

# Spoken words per slide. Keep plain, short, no dashes. check_script.py reads these from the HTML.
SLIDES = [
    ("0:00", "Hook", "Title screen of the game.",
     "AI agents wrote most of this game. I direct them. Let me show you how it works."),
    ("0:08", "Gameplay", "Town Quay. Walk to Captain Morgan, start the fight. Hit him once, then use TALK. Show the MERCY readout.",
     "This is Town Quay, in Southampton. Captain Morgan is a pirate captain. I can hit him, or I can talk to him. "
     "Talking raises the mercy meter. Enough mercy lets me spare him. I can also fight him to the end. The look comes from the NES, "
     "Nintendo's 8 bit console, so every picture has strict limits."),
    ("0:35", "Diagram", "Switch to the diagram page (diagram.html). It plays by itself for about 18 seconds.",
     "The Famicom, the Japanese version, came out in 1983. The NES reached the US in 1985. Each tile gets three colours. A computer can check that rule. "
     "An agent that adds a fourth colour fails the check. Fewer choices mean fewer mistakes."),
    ("0:53", "Close", "Stay on the diagram, or cut back to the title screen.",
     "A Meta image model, muse-image-1.0, drafted concept art. Claude agents wrote the code. The music is still in progress. Thanks for watching."),
]

SETUP = [
    "Open the game on the laptop. Do not start a new copy while one is running.",
    "Title screen: choose CONTINUE. It loads the newest save (Phase Q rule, by saved_at).",
    "From that save, walk to Southampton Town Quay and to Captain Morgan (encounter morgan_gate).",
    "No save on the laptop? NEW GAME. Whether it starts at Town Quay is unproven; ask before recording.",
    "No live typed line. The laptop has no model bridge.",
]

SCRIPT = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Demo script, 63 seconds</title>
<style>
html,body{margin:0;height:100%%;background:#000;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;background:%(INK)s;color:%(PAPER)s;
 font-family:Faustina,"EB Garamond",Georgia,serif}
.slide{display:none;position:absolute;inset:0;padding:60px 90px;box-sizing:border-box}
.slide.on{display:block}
.t{font-size:130px;color:%(GOLD2)s;font-weight:bold}
.k{font-size:52px;color:%(GOLD1)s;margin-left:30px}
.scr{margin-top:20px;font-size:44px;color:%(GOLD1)s}
.scr b{color:%(PAPER)s}
.say{margin-top:34px;font-size:64px;line-height:1.25;color:%(PAPER)s}
.setup li{font-size:46px;line-height:1.35;margin-bottom:14px}
.nav{position:absolute;right:60px;bottom:30px;font-size:34px;color:%(GOLD1)s}
</style></head><body><div id="stage">
%(slides)s
<div class="nav" id="nav"></div>
</div>
<script>
var S=document.querySelectorAll('.slide'),i=0;
function show(n){i=Math.max(0,Math.min(S.length-1,n));S.forEach(function(s,j){s.className='slide'+(j==i?' on':'')});
 document.getElementById('nav').textContent=(i+1)+' / '+S.length+'   arrows or click';}
document.addEventListener('keydown',function(e){if(e.key=='ArrowRight'||e.key==' '||e.key=='PageDown')show(i+1);
 if(e.key=='ArrowLeft'||e.key=='PageUp')show(i-1);});
document.addEventListener('click',function(e){show(e.clientX<innerWidth/4?i-1:i+1)});
function fit(){var s=Math.min(innerWidth/1920,innerHeight/1080),st=document.getElementById('stage');
 st.style.transform='scale('+s+')';st.style.left=((innerWidth-1920*s)/2)+'px';st.style.top=((innerHeight-1080*s)/2)+'px';}
addEventListener('resize',fit);fit();show(0);
</script></body></html>
"""


def slides_html():
    out = ['<div class="slide setup"><div class="t">Before you record</div><ul>%s</ul></div>'
           % "".join("<li>%s</li>" % s for s in SETUP)]
    for ts, name, screen, say in SLIDES:
        out.append('<div class="slide"><span class="t">%s</span><span class="k">%s</span>'
                   '<div class="scr"><b>ON THE LAPTOP:</b> %s</div><div class="say" data-say="1">%s</div></div>'
                   % (ts, name, screen, say))
    return "\n".join(out)


def main():
    pal = dict(INK=INK, PANEL=PANEL, PAPER=PAPER, GOLD1=GOLD1, GOLD2=GOLD2, FAIL=FAIL,
               c0=tile_hex[0], c1=tile_hex[1 % len(tile_hex)], c2=tile_hex[2 % len(tile_hex)], **SPR)
    with open(os.path.join(HERE, "diagram.html"), "w", encoding="utf-8") as f:
        f.write(DIAGRAM % pal)
    with open(os.path.join(HERE, "script_slides.html"), "w", encoding="utf-8") as f:
        f.write(SCRIPT % dict(INK=INK, PAPER=PAPER, GOLD1=GOLD1, GOLD2=GOLD2, slides=slides_html()))
    print("tile colours:", tile_hex)


if __name__ == "__main__":
    sys.exit(main())

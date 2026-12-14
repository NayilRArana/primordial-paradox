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

# The diagram leaves an empty "game window" box at the top left (Nayil records the game there).
# Default window: game/objects/obj_pp_game/Create_0.gml:59 window_set_size(PP_FRAME_W * 3, PP_FRAME_H * 3) with
# game/scripts/pp_config/pp_config.gml:17-18 (256 x 240), so 768 x 720 device px at 3x; the window snaps to a whole
# scale when resized (game/scripts/pp_look/pp_look.gml:43-61 and 115-131), so 2x is 512 x 480. The exe imports
# SetProcessDPIAware, so CSS size = device px / devicePixelRatio, plus a 31 px title bar. The page picks 3x when the
# panels still fit at a readable scale, else 2x, else 1x; + and - adjust, 0 resets (localStorage ppDiagramBoxStep).
# Two content blocks, each a fixed design scaled to fit: A (title and the studio flow) to the right of the box,
# B (picture and sound panels) below the box. Reveal timings are unchanged.
DIAGRAM = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>How the studio works</title>
<style>
html,body{margin:0;height:100%%;background:%(INK)s;overflow:hidden}
body{color:%(PAPER)s;font-family:Faustina,"EB Garamond",Georgia,serif}
#box{position:absolute;left:0;top:0;box-sizing:border-box;border:3px dashed %(GOLD1)s}
#box span{position:absolute;left:10px;right:10px;bottom:8px;font-size:15px;line-height:1.3;color:%(GOLD1)s;font-family:Georgia,serif}
#box span.warn{color:%(FAIL)s}
.blk{position:absolute;left:0;top:0;transform-origin:0 0}
#A{width:1150px;height:780px}
#B{width:1840px;height:400px}
h1{position:absolute;left:0;top:0;width:1150px;text-align:center;margin:0;font-size:80px;color:%(GOLD2)s;letter-spacing:2px}
.sub{position:absolute;left:0;top:96px;width:1150px;text-align:center;font-size:36px;color:%(GOLD1)s}
.row{position:absolute;left:0;width:1150px;height:86px;box-sizing:border-box;background:%(PANEL)s;border:6px solid %(GOLD1)s;
 box-shadow:8px 8px 0 #000;opacity:0;animation:pop .5s steps(5) forwards;white-space:nowrap}
.row b{position:absolute;left:24px;top:16px;font-size:38px;color:%(GOLD2)s}
.row span{position:absolute;left:265px;top:20px;font-size:34px}
.row img{image-rendering:pixelated;position:absolute;top:5px}
.arrow{position:absolute;left:545px;width:60px;font-size:40px;line-height:40px;height:40px;color:%(GOLD2)s;text-align:center;opacity:0;animation:pop .3s steps(3) forwards}
.loop{position:absolute;left:0;top:730px;width:1150px;text-align:center;font-size:34px;color:%(GOLD2)s;opacity:0;
 animation:pop .5s steps(5) forwards;animation-delay:7.5s}
.panel{position:absolute;top:0;height:400px;box-sizing:border-box;background:%(PANEL)s;
 border:8px solid %(GOLD2)s;box-shadow:10px 10px 0 #000;opacity:0;animation:pop .5s steps(5) forwards}
.panel h2{margin:16px 0 0 34px;font-size:46px;color:%(GOLD2)s}
.panel p{margin:12px 34px 0 34px;font-size:36px;line-height:1.2}
.tile{position:absolute;right:50px;top:96px;width:180px;height:180px;border:6px solid %(PAPER)s;background:#3f3f46}
.sw{position:absolute;top:292px;width:52px;height:52px;border:4px solid %(PAPER)s}
.cap{position:absolute;right:40px;top:352px;width:300px;text-align:right;font-size:24px;color:%(GOLD1)s}
.col{position:absolute;top:80px;font-size:28px;line-height:1.16}
.col div{margin-bottom:8px}
.col b{color:%(GOLD2)s}
.foot{position:absolute;left:34px;bottom:16px;font-size:28px;color:%(GOLD1)s}
.stamp{position:absolute;left:30px;top:300px;font-size:38px;color:%(FAIL)s;border:8px solid %(FAIL)s;padding:4px 18px;
 background:%(INK)s;opacity:0;animation:stampin .3s steps(3) forwards;animation-delay:14s;z-index:5}
@keyframes pop{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}
@keyframes stampin{from{opacity:0;transform:rotate(-4deg) scale(2)}to{opacity:1;transform:rotate(-4deg) scale(1)}}
</style></head><body>
<div id="box"><span id="boxinfo"></span></div>
<div class="blk" id="A">
<h1>How the studio works</h1>
<div class="sub">AI agents with one job each, and NES rules a program can check</div>
<div class="row" style="top:150px;animation-delay:.5s"><b>NAYIL</b><span>sets the goal and playtests the builds</span></div>
<div class="arrow" style="top:240px;animation-delay:1.5s">&#9660;</div>
<div class="row" style="top:266px;animation-delay:2s"><b>MANAGER</b><span>turns work into task cards, each with a check</span></div>
<div class="arrow" style="top:356px;animation-delay:3s">&#9660;</div>
<div class="row" style="top:382px;animation-delay:3.5s"><b>WORKERS</b><span>Claude codes; DeepSeek bots take cards; Meta drafts art</span></div>
<div class="arrow" style="top:472px;animation-delay:4.5s">&#9660;</div>
<div class="row" style="top:498px;animation-delay:5s"><b>GATES</b><span>small programs that pass or fail the work</span></div>
<div class="arrow" style="top:588px;animation-delay:6s">&#9660;</div>
<div class="row" style="top:614px;animation-delay:6.5s"><b>GAME</b><span>Primordial Paradox</span>
 <img src="%(percy)s" style="left:960px;width:48px;height:64px"><img src="%(zander)s" style="left:1040px;width:48px;height:64px"></div>
<div class="loop">Fail: the card goes back. A bug I find in a playtest becomes a new gate.</div>
</div>
<div class="blk" id="B">
<div class="panel" style="left:0;width:880px;animation-delay:9s"><h2>Picture: 3 colours per tile</h2>
 <p style="width:500px">The NES draws in 8 by 8 pixel tiles. Each tile may use 3 colours plus clear. A fourth colour fails the check.</p>
 <div class="tile"><img src="%(tile)s" style="width:100%%;height:100%%;image-rendering:pixelated"></div>
 <div class="sw" style="right:174px;background:%(c0)s"></div>
 <div class="sw" style="right:110px;background:%(c1)s"></div>
 <div class="sw" style="right:46px;background:%(c2)s"></div>
 <div class="cap">a real tile from Percy</div>
 <div class="stamp">4 COLOURS: CHECK FAILS</div>
</div>
<div class="panel" style="left:900px;width:940px;animation-delay:11.5s"><h2 style="font-size:40px">Sound: what the music agents learned</h2>
 <div class="col" style="left:34px;width:390px">
  <div><b>PULSE</b> buzzy lead</div><div><b>TRIANGLE</b> soft bass</div><div><b>NOISE</b> drums</div>
  <div><b>SAWTOOTH</b> brassy voice</div><div><b>SAMPLE</b> recorded drum hits</div></div>
 <div class="col" style="left:440px;width:470px">
  <div><b>Bach chorales:</b> tense chords resolve to restful ones (harmony check)</div>
  <div><b>Counterpoint:</b> separate tunes that fit together (counterpoint check)</div>
  <div><b>FF and Mother:</b> a battle tune too plain fails (complexity check)</div></div>
 <div class="foot">VRC6: an extra Konami sound chip for the Famicom</div>
</div>
</div>
<script>
var FW=256,FH=240,TITLE=31,GAP=16,STEP=32,AW=1150,AH=780,BW=1850,BH=410,MIN=0.5,step=0;
try{step=parseInt(localStorage.getItem('ppDiagramBoxStep')||'0',10)||0}catch(e){}
function plan(k,dpr,st){var w=FW*k/dpr+STEP*st,cl=false,mx=Math.min(innerWidth*0.6,(innerHeight*0.8-TITLE)*FW/FH);if(w<100)w=100;if(w>mx){w=mx;cl=true}var h=w*FH/FW+TITLE;
 var W=innerWidth,H=innerHeight,ra=Math.max(1,W-w-GAP),rb=Math.max(1,H-h-GAP);
 var sa=Math.min(ra/AW,h/AH),sb=Math.min(W/BW,rb/BH);return {k:k,w:Math.round(w),h:Math.round(h),sa:sa,sb:sb,s:Math.min(sa,sb),cl:cl};}
function layout(){var dpr=window.devicePixelRatio||1,p=null;
 for(var k=3;k>=1;k--){p=plan(k,dpr,0);if(p.s>=MIN)break;}
 p=plan(p.k,dpr,step);
 var b=document.getElementById('box');b.style.width=p.w+'px';b.style.height=p.h+'px';
 var A=document.getElementById('A'),B=document.getElementById('B');
 var ax=p.w+GAP+Math.max(0,(innerWidth-p.w-GAP-AW*p.sa)/2);
 A.style.transform='translate('+ax+'px,0px) scale('+p.sa+')';
 var bx=Math.max(0,(innerWidth-BW*p.sb)/2);
 B.style.transform='translate('+bx+'px,'+(p.h+GAP)+'px) scale('+p.sb+')';
 var info=document.getElementById('boxinfo');
 var warn=p.cl?' AT LIMIT: the box cannot grow more on this screen.':(p.s<0.3?' TOO BIG: panels are very small. Press minus.':'');
 info.textContent='game window '+p.w+' x '+p.h+' CSS px: set the game to '+p.k+'x ('+FW*p.k+' x '+FH*p.k+'). Scale '+dpr+', step '+step+'. Keys: + bigger, - smaller, 0 reset.'+warn;
 info.className=warn?'warn':'';
 window.ppLayout=p;}
document.addEventListener('keydown',function(e){var k=e.key;
 if(k=='+'||k=='='||e.code=='NumpadAdd')step++;
 else if(k=='-'||k=='_'||e.code=='NumpadSubtract')step--;
 else if(k=='0'||e.code=='Numpad0')step=0;
 else return;
 try{localStorage.setItem('ppDiagramBoxStep',String(step))}catch(err){}
 layout();});
addEventListener('resize',layout);layout();
document.addEventListener('click',function(){location.reload()});
</script></body></html>
"""

# Spoken words per slide. Keep plain, short, no dashes. check_script.py reads these from the HTML.
# Story order follows the sources: the bet (notebook p10, hypothesis 1), the studio of agents with
# cards and checks (SLIDES.md 7a), the game, the gates and NES limits (FORM-ANSWERS.md), the misses
# that became gates (PROPOSAL.md, SLIDES.md 7b). Every claim is traced in FACTS.md section 7.
SLIDES = [
    ("0:00", "Hook", 10, "Title screen of the game.",
     "This is Primordial Paradox, an NES style role playing game. I wrote no code. "
     "I directed a team of AI agents, and we learned together."),
    ("0:10", "The bet", 25, "Choose CONTINUE. Walk the quay toward Captain Morgan while you say this.",
     "I wanted us to learn the way the industry did. We started where modern games started: "
     "Nintendo's Famicom, Japan, 1983. The NES, its US version, arrived in 1985. "
     "My agents are programs with one job each, like a small studio. A manager plans. Builders code. "
     "A musician arranges. Testers and reviewers check. Every task is a card with a check that proves it is done."),
    ("0:35", "Gameplay", 14, "Walk into Captain Morgan. Hit him once, then use TALK. Show the MERCY readout.",
     "This is Town Quay in Southampton, where I studied. Captain Morgan blocks the way. "
     "I can hit him, or talk to him. Talking raises the mercy meter. Raise it enough and I can spare him."),
    ("0:49", "Diagram", 27, "Switch to the diagram page (diagram.html). It plays by itself in about 15 seconds; stay on it.",
     "Claude agents wrote most of the code. DeepSeek worker bots, cheap models, finished about 500 task cards. "
     "Gates, small programs, pass or fail their work. Each 8 by 8 tile gets three colours; a fourth fails. "
     "Our sound adds VRC6, an extra Konami chip for the Famicom. My music agents studied Bach's chorales, his hymns: "
     "tense chords resolve to restful ones. Counterpoint: separate tunes that fit together. Programs check both."),
    ("1:16", "Close", 15, "Stay on the diagram, or cut back to the title screen.",
     "I play the builds and find what the checks miss. A vision check passed sprites that looked like mud. "
     "Misses turn into new gates. Meta's muse-image-1.0 drafted concept art. "
     "The music is still in progress. Thanks for watching."),
]

SETUP = [
    "Open the game on the laptop. Do not start a new copy while one is running.",
    "Title screen: choose CONTINUE. It loads the newest save (Phase Q rule, by saved_at).",
    "From that save, walk to Southampton Town Quay and to Captain Morgan (encounter morgan_gate).",
    "No save on the laptop? NEW GAME. Whether it starts at Town Quay is unproven; ask before recording.",
    "No live typed line. The laptop has no model bridge.",
]

SCRIPT = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Demo script, 90 seconds</title>
<style>
html,body{margin:0;height:100%%;background:#000;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;background:%(INK)s;color:%(PAPER)s;
 font-family:Faustina,"EB Garamond",Georgia,serif}
.slide{display:none;position:absolute;inset:0;padding:50px 90px;box-sizing:border-box}
.slide.on{display:block}
.t{font-size:120px;color:%(GOLD2)s;font-weight:bold}
.k{font-size:56px;color:%(GOLD1)s;margin-left:30px}
.len{font-size:40px;color:%(GOLD1)s;margin-left:30px}
.scr{margin-top:16px;padding:16px 26px;font-size:42px;line-height:1.25;color:%(PAPER)s;background:%(PANEL)s;border-left:12px solid %(GOLD1)s}
.scr b{color:%(GOLD2)s}
.say{margin-top:30px;font-size:62px;line-height:1.32;color:%(PAPER)s;max-width:1700px}
.setup li{font-size:46px;line-height:1.35;margin-bottom:14px}
.nav{position:absolute;right:60px;bottom:26px;font-size:34px;color:%(GOLD1)s}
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
    for ts, name, secs, screen, say in SLIDES:
        out.append('<div class="slide"><span class="t">%s</span><span class="k">%s</span>'
                   '<span class="len">about %d s, %d words</span>'
                   '<div class="scr"><b>ON THE LAPTOP:</b> %s</div><div class="say" data-say="1">%s</div></div>'
                   % (ts, name, secs, len(say.split()), screen, say))
    return "\n".join(out)


def main():
    pal = dict(INK=INK, PANEL=PANEL, PAPER=PAPER, GOLD1=GOLD1, GOLD2=GOLD2, FAIL=FAIL,
               c0=tile_hex[0], c1=tile_hex[1 % len(tile_hex)], c2=tile_hex[2 % len(tile_hex)], **SPR)
    with open(os.path.join(HERE, "diagram.html"), "w", encoding="utf-8") as f:
        f.write(DIAGRAM % pal)
    with open(os.path.join(HERE, "script_slides.html"), "w", encoding="utf-8") as f:
        f.write(SCRIPT % dict(INK=INK, PANEL=PANEL, PAPER=PAPER, GOLD1=GOLD1, GOLD2=GOLD2, slides=slides_html()))
    print("tile colours:", tile_hex)


if __name__ == "__main__":
    sys.exit(main())

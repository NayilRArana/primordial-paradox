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
<html lang="en"><head><meta charset="utf-8"><title>How the studio works</title>
<style>
html,body{margin:0;height:100%%;background:#000;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;background:%(INK)s;
 color:%(PAPER)s;font-family:Faustina,"EB Garamond",Georgia,serif}
h1{position:absolute;left:0;top:30px;width:1920px;text-align:center;margin:0;font-size:88px;color:%(GOLD2)s;letter-spacing:2px}
.sub{position:absolute;left:0;top:134px;width:1920px;text-align:center;font-size:40px;color:%(GOLD1)s}
.box{position:absolute;top:220px;width:310px;height:310px;box-sizing:border-box;background:%(PANEL)s;
 border:8px solid %(GOLD1)s;box-shadow:10px 10px 0 #000;text-align:center;opacity:0;animation:pop .5s steps(5) forwards}
.box b{display:block;margin-top:20px;font-size:44px;color:%(GOLD2)s;line-height:1.05}
.box span{display:block;margin:14px 12px 0;font-size:37px;line-height:1.12}
.box img{image-rendering:pixelated;position:absolute;bottom:14px}
.arrow{position:absolute;top:330px;width:70px;font-size:70px;color:%(GOLD2)s;text-align:center;opacity:0;animation:pop .3s steps(3) forwards}
.loop{position:absolute;left:0;top:556px;width:1920px;text-align:center;font-size:42px;color:%(GOLD2)s;opacity:0;
 animation:pop .5s steps(5) forwards;animation-delay:7.5s}
.panel{position:absolute;top:640px;height:390px;box-sizing:border-box;background:%(PANEL)s;
 border:8px solid %(GOLD2)s;box-shadow:10px 10px 0 #000;opacity:0;animation:pop .5s steps(5) forwards}
.panel h2{margin:18px 0 0 36px;font-size:54px;color:%(GOLD2)s}
.panel p{margin:12px 36px 0 36px;font-size:40px;line-height:1.2}
.tile{position:absolute;right:50px;top:36px;width:220px;height:220px;border:6px solid %(PAPER)s;background:#3f3f46}
.sw{position:absolute;top:276px;width:52px;height:52px;border:4px solid %(PAPER)s}
.cap{position:absolute;right:40px;top:340px;width:300px;text-align:right;font-size:28px;color:%(GOLD1)s}
.col{position:absolute;top:80px;font-size:30px;line-height:1.18}
.col div{margin-bottom:6px}
.col b{color:%(GOLD2)s}
.foot{position:absolute;left:36px;bottom:16px;font-size:28px;color:%(GOLD1)s}
.stamp{position:absolute;left:70px;top:945px;font-size:38px;color:%(FAIL)s;border:8px solid %(FAIL)s;padding:4px 18px;
 background:%(INK)s;opacity:0;animation:stampin .3s steps(3) forwards;animation-delay:14s;z-index:5}
@keyframes pop{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}
@keyframes stampin{from{opacity:0;transform:rotate(-4deg) scale(2)}to{opacity:1;transform:rotate(-4deg) scale(1)}}
</style></head><body><div id="stage">
<h1>How the studio works</h1>
<div class="sub">AI agents with one job each, and NES rules a program can check</div>

<div class="box" style="left:35px;animation-delay:.5s"><b>NAYIL</b><span>sets the goal and playtests the builds</span></div>
<div class="arrow" style="left:345px;animation-delay:1.5s">&#9654;</div>
<div class="box" style="left:420px;animation-delay:2s"><b>MANAGER</b><span>turns work into task cards, each with a check</span></div>
<div class="arrow" style="left:730px;animation-delay:3s">&#9654;</div>
<div class="box" style="left:805px;animation-delay:3.5s"><b>WORKERS</b><span>Claude agents code; DeepSeek bots take cards; Meta drafts art</span></div>
<div class="arrow" style="left:1115px;animation-delay:4.5s">&#9654;</div>
<div class="box" style="left:1190px;animation-delay:5s"><b>GATES</b><span>small programs that pass or fail the work</span></div>
<div class="arrow" style="left:1500px;animation-delay:6s">&#9654;</div>
<div class="box" style="left:1575px;animation-delay:6.5s"><b>GAME</b>
 <img src="%(percy)s" style="left:36px;width:96px;height:128px"><img src="%(zander)s" style="left:168px;width:96px;height:128px">
</div>
<div class="loop">Fail: the card goes back. A bug I find in a playtest becomes a new gate.</div>

<div class="panel" style="left:40px;width:820px;animation-delay:9s"><h2 style="font-size:46px">Picture: 3 colours per tile</h2>
 <p style="width:500px;font-size:36px">The NES draws in 8 by 8 pixel tiles. Each tile may use 3 colours plus clear. A fourth colour fails the check.</p>
 <div class="tile" style="width:180px;height:180px;right:50px;top:96px"><img src="%(tile)s" style="width:100%%;height:100%%;image-rendering:pixelated"></div>
 <div class="sw" style="right:174px;top:292px;background:%(c0)s"></div>
 <div class="sw" style="right:110px;top:292px;background:%(c1)s"></div>
 <div class="sw" style="right:46px;top:292px;background:%(c2)s"></div>
 <div class="cap" style="top:350px;font-size:24px">a real tile from Percy</div>
</div>
<div class="panel" style="left:900px;width:980px;animation-delay:11.5s"><h2 style="font-size:46px">Sound: what the music agents learned</h2>
 <div class="col" style="left:36px;width:400px">
  <div><b>PULSE</b> buzzy lead</div><div><b>TRIANGLE</b> soft bass</div><div><b>NOISE</b> drums</div>
  <div><b>SAWTOOTH</b> brassy voice</div><div><b>SAMPLE</b> recorded drum hits</div></div>
 <div class="col" style="left:440px;width:510px">
  <div><b>Bach chorales:</b> tense chords resolve to restful ones (harmony check)</div>
  <div><b>Counterpoint:</b> separate tunes that fit together (counterpoint check)</div>
  <div><b>FF and Mother:</b> a battle tune too plain fails (complexity check)</div></div>
 <div class="foot">VRC6: an extra Konami sound chip for the Famicom</div>
</div>
<div class="stamp">4 COLOURS: CHECK FAILS</div>
</div>
<script>
function fit(){var s=Math.min(innerWidth/1920,innerHeight/1080),st=document.getElementById('stage');
 st.style.transform='scale('+s+')';st.style.left=((innerWidth-1920*s)/2)+'px';st.style.top=((innerHeight-1080*s)/2)+'px';}
addEventListener('resize',fit);fit();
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

#!/usr/bin/env python3
"""play_r8_boss.py: phase B only, Percy boss intro capture."""
import os, sys, time, hashlib, shutil, json, struct
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
import capture_title as cap, pp_launch, capture_talk_fight as ctf, capture_hold_walk as chw
cap.KEY_CODES.setdefault("tab", 0x09)
R2 = os.path.join(ROOT, "knowledge", "round2-2026-12-02")
SAVE_DIR = "C:/Users/naran/AppData/Local/PrimordialParadox/default"
BACKUP = "D:/Temp/pp-tmp/r8-saves-backup"
LOG_PATH = os.path.join(ROOT, "build", "play_r8_game.log")

def restore():
    for n in (1,2,3):
        src=os.path.join(BACKUP,"pp_save_0%d.json"%n); dst=os.path.join(SAVE_DIR,"pp_save_0%d.json"%n)
        if os.path.isfile(src): shutil.copyfile(src,dst)
    print("P: restored", flush=True)

def craft():
    p=os.path.join(SAVE_DIR,"pp_save_02.json"); raw=open(p,"rb").read()
    doc=json.loads(raw[4:].decode())
    for f in ("percy_killed","percy_spared","percy_recruited","demo_complete","percy_resolved","kill_percy"):
        doc["flags"].pop(f,None)
    doc["x"]=23.0; doc["y"]=36.0
    body=json.dumps(doc).encode(); open(p,"wb").write(struct.pack("<I",len(body))+body)
    print("P: crafted", flush=True)

def main():
    restore(); craft()
    try:
        policy=pp_launch.Policy(show=False, sound=False, wait_s=600.0, force=False)
        if not policy.gate("r8boss"): print("P: gate refused"); return 1
        exe,win=ctf.build()
        if os.path.exists(LOG_PATH): os.remove(LOG_PATH)
        run=pp_launch.start_game(exe,win,log_path=LOG_PATH,policy=policy,label="r8boss",extra={"PP_LOAD_SLOT":"2"})
        m=cap.find_window(lambda h,pid,t,v,r: v and pid==run.process.pid and cap.GAME_WINDOW_TITLE.lower() in t.lower(), timeout_s=25)
        if not m: print("P: no window"); return 1
        h=m[0]; policy.place(h,cap.get_window_rect(h)); time.sleep(3); cap.ensure_key_focus(h)
        tail=ctf.LogTail(LOG_PATH)
        line,_=tail.wait(lambda l: "PP: PP_LOAD_SLOT continued" in l, 60); print("P: load",line,flush=True)
        time.sleep(4)
        n=[0]
        def shot(name):
            n[0]+=1; path=os.path.join(R2,"r8b_%03d_%s.png"%(n[0],name))
            ok,note=cap.capture_with_pil(cap.get_window_rect(h),path); print("P: shot",path,ok,note,flush=True)
        def press(k,s=1.0): ctf.press_key(h,k); time.sleep(s)
        shot("boss_at_percy")
        press("z",1.5)
        line,_=tail.wait(lambda l: "quay_percy_encounter" in l, 30); print("P: scene",line,flush=True)
        # Turn pre pages: many presses, long settle for crawl
        for i in range(10):
            press("z",1.4)
            shot("boss_pre_%d"%i)
        # Battle should have started; log battle phase
        line,_=tail.wait(lambda l: "battle phase" in l, 30); print("P: battle log",line,flush=True)
        for i in range(4):
            shot("boss_intro_%d"%i); time.sleep(1.0)
        for i in range(6):
            press("z",1.2)
        shot("boss_intro_after")
        time.sleep(1); cap.close_window(h); time.sleep(2); run.finish()
        print("P: done", flush=True)
    finally:
        restore()
        for n_ in (1,2,3):
            p=os.path.join(SAVE_DIR,"pp_save_0%d.json"%n_); print("P: sha",n_,hashlib.sha256(open(p,"rb").read()).hexdigest()[:12],flush=True)
    return 0
if __name__=="__main__": sys.exit(main())

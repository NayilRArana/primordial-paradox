import sys,time,os
sys.path.insert(0,"D:/AI Agent Automations/Shared/projects/primordial-paradox/tools")
import capture_hold_walk as chw, capture_title as cap, pp_launch, capture_talk_fight as ctf, argparse
ap=argparse.ArgumentParser(); pp_launch.add_launch_flags(ap); a=ap.parse_args(["--force","--show"])
pol=pp_launch.policy_from_args(a); pol.gate("probe")
exe,win=ctf.build()
run=pp_launch.start_game(exe,win,log_path="D:/Temp/ped2.log",policy=pol,label="ped",extra={"PP_LOAD_SLOT":"2"})
m=cap.find_window(lambda h,pid,t,v,r: v and pid==run.process.pid and cap.GAME_WINDOW_TITLE.lower() in t.lower(),timeout_s=25)
h=m[0]; pol.place(h,cap.get_window_rect(h)); time.sleep(3); cap.ensure_key_focus(h)
def shot(n): time.sleep(.4); cap.capture_with_pil(cap.get_window_rect(h),"D:/Temp/ped_dealer_%s.png"%n)
time.sleep(10); shot("00_start")
for i,(k,n) in enumerate([("z",1),("z",2),("z",3)]): ctf.press_key(h,k); time.sleep(1.2)
shot("01_after_intro")
for i in range(3):
    cap.ensure_key_focus(h); chw.hold_key(cap,h,cap.KEY_CODES["right"],0.3); time.sleep(.8); shot("walk%d"%i)
for i in range(6):
    ctf.press_key(h,"z"); time.sleep(1.5); shot("talk%d"%i)
for k in ("down","z"):
    if k=="down": chw.hold_key(cap,h,cap.KEY_CODES["down"],0.3)
    else: ctf.press_key(h,"z")
    time.sleep(1.2); shot("shop_"+k)
time.sleep(1); cap.close_window(h); run.finish()

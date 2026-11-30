import sys,time,os
sys.path.insert(0,"D:/AI Agent Automations/Shared/projects/primordial-paradox/tools")
import capture_hold_walk as chw, capture_title as cap, pp_launch, capture_talk_fight as ctf, argparse
ap=argparse.ArgumentParser(); pp_launch.add_launch_flags(ap); a=ap.parse_args(["--force","--show"])
pol=pp_launch.policy_from_args(a); pol.gate("probe")
exe,win=ctf.build()
log="D:/Temp/probe.log"
run=pp_launch.start_game(exe,win,log_path=log,policy=pol,label="probe",extra={"PP_LOAD_SLOT":"2"})
m=cap.find_window(lambda h,pid,t,v,r: v and pid==run.process.pid and cap.GAME_WINDOW_TITLE.lower() in t.lower(),timeout_s=25)
h=m[0]; pol.place(h,cap.get_window_rect(h)); time.sleep(3); cap.ensure_key_focus(h)
t0=time.time()
seq=[(0, None), (12, None), (13, 'z'), (14.5, 'z'), (16, 'z'), (17.5, None), (19, 'up'), (19.3, 'up'), (19.6, 'up'), (20, None), (22, 'up'), (22.3, 'up'), (22.6, 'up'), (23, None), (25, 'up'), (25.3, 'up'), (25.6, 'up'), (26, None), (28, 'up'), (28.3, 'up'), (28.6, 'up'), (29, None), (31, 'up'), (31.3, 'up'), (31.6, 'up'), (32, None), (34, 'up'), (34.3, 'up'), (34.6, 'up'), (35, None), (37, 'up'), (37.3, 'up'), (37.6, 'up'), (38, None), (40, 'up'), (40.3, 'up'), (40.6, 'up'), (41, None), (43, 'up'), (43.3, 'up'), (43.6, 'up'), (44, None), (46, 'up'), (46.3, 'up'), (46.6, 'up'), (47, None), (49, 'up'), (49.3, 'up'), (49.6, 'up'), (50, None), (52, 'left'), (52.5, 'left'), (53, None), (55, None)]
for at,k in seq:
    while time.time()-t0<at: time.sleep(.1)
    if k=="tab": chw.hold_key(cap,h,9,0.15)
    elif k=="down" and at<6: chw.hold_key(cap,h,cap.KEY_CODES[k],0.03)
    elif k in ("down","up","left","right"): chw.hold_key(cap,h,cap.KEY_CODES[k],0.5 if k=="up" else (0.15 if at<6 else 0.3))
    elif k: ctf.press_key(h,k)
    time.sleep(.3); cap.capture_with_pil(cap.get_window_rect(h),"D:/Temp/calm_%02d.png"%at)
time.sleep(1); cap.close_window(h); run.finish()

import sys,time,os
sys.path.insert(0,"D:/AI Agent Automations/Shared/projects/primordial-paradox/tools")
import capture_hold_walk as chw, capture_title as cap, pp_launch, capture_talk_fight as ctf, argparse
ap=argparse.ArgumentParser(); pp_launch.add_launch_flags(ap); a=ap.parse_args(["--force","--show"])
pol=pp_launch.policy_from_args(a); pol.gate("probe")
exe,win=ctf.build()
log="D:/Temp/probe.log"
run=pp_launch.start_game(exe,win,log_path=log,policy=pol,label="probe",extra={"PP_WARP":"southampton_town_quay:start","PP_WARP_SHOTS":"23,32"})
m=cap.find_window(lambda h,pid,t,v,r: v and pid==run.process.pid and cap.GAME_WINDOW_TITLE.lower() in t.lower(),timeout_s=25)
h=m[0]; pol.place(h,cap.get_window_rect(h)); time.sleep(3); cap.ensure_key_focus(h)
t0=time.time()
seq=[(0, None), (4, 'enter'), (6, None), (7, 'down'), (8, 'enter'), (10, None), (11, 'tab'), (13, 'tab'), (15, 'tab'), (17, None), (20, 'tab'), (22, 'enter'), (26, None), (30, None), (33, 'down'), (34, None), (36, 'down'), (37, None), (39, 'z'), (40.5, 'z'), (42, 'z'), (43.5, None), (46, 'z'), (48, 'z'), (50, None), (52, 'z'), (53.5, 'z'), (55, 'z'), (56.5, None), (59, 'z'), (61, 'z'), (63, None), (65, 'z'), (66.5, 'z'), (68, 'z'), (69.5, None), (72, 'z'), (74, 'z'), (76, None), (78, 'z'), (79.5, 'z'), (81, 'z'), (82.5, None), (85, 'z'), (87, 'z'), (89, None), (91, 'z'), (92.5, 'z'), (94, 'z'), (95.5, None), (98, 'z'), (100, 'z'), (102, None), (104, 'z'), (105.5, 'z'), (107, 'z'), (108.5, None), (111, 'z'), (113, 'z'), (115, None), (117, 'z'), (118.5, 'z'), (120, 'z'), (121.5, None), (124, 'z'), (126, 'z'), (128, None), (132, None), (135, 'z'), (137, None), (140, 'z'), (142, None), (146, None), (150, None)]
for at,k in seq:
    while time.time()-t0<at: time.sleep(.1)
    if k=="tab": chw.hold_key(cap,h,9,0.15)
    elif k in ("down","up","left","right"): chw.hold_key(cap,h,cap.KEY_CODES[k],0.15)
    elif k: ctf.press_key(h,k)
    time.sleep(.3); cap.capture_with_pil(cap.get_window_rect(h),"D:/Temp/probe_%02d.png"%at)
time.sleep(1); cap.close_window(h); run.finish()

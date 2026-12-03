"""Art-only driver for round 4: polls R2\ART-JOBS.json and runs art_run.py on it.
Started directly (not via spawn.py drive, which would also start an orchestrator
loop). Jobs land in R2\ART-RESULTS.jsonl, images in R2\art\.
"""
import os, subprocess, sys, time

R2 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(R2))
LOGS = r"D:\Temp\pp-r2-logs"
NW = 0x08000000
os.makedirs(LOGS, exist_ok=True)

def art():
    jobs = os.path.join(R2, "ART-JOBS.json")
    while True:
        if os.path.exists(jobs):
            taken = os.path.join(R2, "ART-JOBS-%d.json" % int(time.time()))
            os.replace(jobs, taken)
            with open(os.path.join(LOGS, "art-r4.txt"), "a") as f:
                subprocess.run([sys.executable, os.path.join(R2, "art_run.py"), taken], cwd=ROOT,
                               stdout=f, stderr=f, creationflags=NW)
        time.sleep(10)

art()

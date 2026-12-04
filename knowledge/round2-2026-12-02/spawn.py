"""Meta subagent spawner and orchestrator driver for round 2. Plain Python, no Claude needed.
  spawn.py start <name> <brief.md> [model] [max_turns] | wait <name>... | status | drive
"""
import json, os, shutil, subprocess, sys, threading, time

R2 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(R2))
LOGS = r"D:\Temp\pp-r2-logs"
NW = 0x08000000
os.makedirs(LOGS, exist_ok=True)
os.makedirs(r"D:\Temp\pp-tmp", exist_ok=True)
os.environ.update(TEMP=r"D:\Temp\pp-tmp", TMP=r"D:\Temp\pp-tmp", PYTEST_DEBUG_TEMPROOT=r"D:\Temp\pp-tmp",
                  PP_META_REASONING="high", PYTHONIOENCODING="utf-8")


def state(name):
    return os.path.join(LOGS, name + ".json")


def read(name):
    try:
        with open(state(name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"name": name, "status": "unknown"}


def write(name, **kw):
    with open(state(name), "w", encoding="utf-8") as f:
        json.dump(dict(name=name, **kw), f)


def chat(prompt, model, turns, log, hours):
    cmd = ["hermes", "-p", "gamedev", "chat", "-Q", "--provider", "meta", "-m", model, "--max-turns", str(turns), "-q", prompt]
    # Meta sign-in fails now and then at launch and Hermes then drops to dead free models: kill and retry.
    for attempt in range(1, 13):
        start = os.path.getsize(log) if os.path.exists(log) else 0
        with open(log, "a", encoding="utf-8", errors="replace") as f:
            p = subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=f, stdin=subprocess.DEVNULL, creationflags=NW)
        end, fell_back = time.time() + hours * 3600, False
        while p.poll() is None and time.time() < end and not fell_back:
            time.sleep(10)
            with open(log, "rb") as g:
                g.seek(start)
                fell_back = b"Primary auth failed" in g.read(4000)
        if p.poll() is None:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True, creationflags=NW)
        if not fell_back:
            return p.returncode if p.returncode is not None else "timeout"
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"\n[driver] attempt {attempt} fell back off Meta; META_API_KEY present={bool(os.environ.get('META_API_KEY'))}; retrying\n")
        time.sleep(60)
    return "no meta sign-in"


def alive():
    now = time.time()
    names = [n[:-5] for n in os.listdir(LOGS) if n.endswith(".json")]
    return [n for n in names if read(n).get("status") == "running" and now - read(n).get("since", 0) < 3 * 3600]


def main():
    verb = sys.argv[1]
    budget = os.path.join(R2, "BUDGET.txt")
    if verb in ("start", "wait", "status") and os.path.exists(budget):
        with open(budget, encoding="utf-8") as f:
            print(f.read())
    if verb == "start":
        name, brief = sys.argv[2], os.path.abspath(sys.argv[3])
        model = sys.argv[4] if len(sys.argv) > 4 else "muse-ember-1.0"
        turns = sys.argv[5] if len(sys.argv) > 5 else "120"
        if "contributor" in model:
            sys.exit("that model is not allowed")
        if len(alive()) >= 5:
            sys.exit("5 subagents already running; wait first")
        # Queued, not launched here: a Hermes terminal strips the model sign-in, so only the driver can start one.
        write(name, status="running", since=time.time(), queued=[brief, model, turns])
        print("started", name, model, "(the driver launches it within 15 s)")
    elif verb == "_run":
        name, brief, model, turns = sys.argv[2:6]
        log = os.path.join(LOGS, name + ".log")
        rc = chat(f"Your repository is {ROOT}; cd there first and work only there. Read the brief file {brief} and complete it.",
                  model, turns, log, 3)
        write(name, status="ended", rc=rc, log=log)
    elif verb == "wait":
        end = time.time() + 230
        while time.time() < end and any(read(n)["status"] == "running" for n in sys.argv[2:]):
            time.sleep(10)
        for n in sys.argv[2:]:
            print(json.dumps(read(n)))
    elif verb == "status":
        for n in sorted(x[:-5] for x in os.listdir(LOGS) if x.endswith(".json")):
            print(json.dumps(read(n)))
    elif verb == "drive":
        def pump():
            while True:
                for n in [x[:-5] for x in os.listdir(LOGS) if x.endswith(".json")]:
                    job = read(n).get("queued")
                    if job:
                        write(n, status="running", since=time.time())
                        subprocess.Popen([sys.executable, os.path.abspath(__file__), "_run", n] + job,
                                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, creationflags=NW)
                        print("launched", n, flush=True)
                        time.sleep(45)
                time.sleep(10)
        def art():
            jobs = os.path.join(R2, "ART-JOBS.json")
            while True:
                if os.path.exists(jobs):
                    taken = os.path.join(R2, "ART-JOBS-%d.json" % int(time.time()))
                    os.replace(jobs, taken)
                    with open(os.path.join(LOGS, "art.txt"), "a") as f:
                        subprocess.run([sys.executable, os.path.join(R2, "art_run.py"), taken], cwd=ROOT,
                                       stdout=f, stderr=f, creationflags=NW)
                time.sleep(10)
        threading.Thread(target=pump, daemon=True).start()
        threading.Thread(target=art, daemon=True).start()
        log = os.path.join(LOGS, "orchestrator.log")
        done = os.path.join(R2, "DONE.md")
        for round_no in range(1, 13):
            if os.path.exists(done):
                break
            # pytest scratch filled D: on 2026-12-04 (50 GB): clear it before each run.
            shutil.rmtree(r"D:\Temp\pp-tmp\pytest-of-naran", ignore_errors=True)
            if shutil.disk_usage("D:\\").free < 15e9:
                print("stopped: less than 15 GB free on D:", flush=True)
                break
            started = time.time()
            rc = chat(f"Your repository is {ROOT}; cd there first. Read {R2}\\BRIEF.md and act as the round 2 orchestrator. "
                      f"This is run {round_no}; continue from TRACKER.md if it exists.", "muse-ember-1.0", 200, log, 4)
            print("orchestrator run", round_no, "rc", rc, flush=True)
            if time.time() - started < 120:
                time.sleep(300)
        print("DONE" if os.path.exists(done) else "stopped without DONE.md")


main()

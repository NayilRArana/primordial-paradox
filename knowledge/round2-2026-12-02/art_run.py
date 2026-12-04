"""Runs art jobs for the agents, which cannot see the model sign-in themselves. Started by spawn.py drive.
Jobs file R2\\ART-JOBS.json: a list of {"id", "kind": "generate"|"edit"|"judge", "prompt",
"sources": [repo-relative png], "out": "name.png", "size": "1024x1024"}.
Images land only in R2\\art\\; results are appended to R2\\ART-RESULTS.jsonl. Agents supply data only.
"""
import json, os, re, sys, time

R2 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(R2))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ.update(PP_AI_MODE="live", PP_TRACE_PURPOSE="r2art")
os.environ.pop("PP_META_REASONING", None)
OUT = os.path.join(R2, "art")
RESULTS = os.path.join(R2, "ART-RESULTS.jsonl")
LIMIT = 400


def inside(path):
    full = os.path.realpath(os.path.join(ROOT, path))
    if not full.startswith(os.path.realpath(ROOT) + os.sep) or not full.lower().endswith(".png"):
        raise ValueError("source must be a png inside the repo: " + path)
    return full


def run(job):
    import meta_client
    kind, prompt = job["kind"], str(job["prompt"])
    sources = [inside(p) for p in job.get("sources", [])]
    if kind == "judge":
        verdicts = {}
        try:
            verdicts["meta"] = str(meta_client.vision(prompt, sources[0]))[:1500]
        except Exception as exc:
            verdicts["meta"] = "FAILED " + type(exc).__name__
        try:
            import ai_client
            os.environ["PP_AI_BACKEND"] = "gemini"
            verdicts["gemini"] = str(ai_client.vision(sources[0], prompt))[:1500]
        except Exception as exc:
            verdicts["gemini"] = "FAILED " + type(exc).__name__
        finally:
            os.environ.pop("PP_AI_BACKEND", None)
        return verdicts
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.basename(job["out"]))
    out = os.path.join(OUT, name if name.endswith(".png") else name + ".png")
    size = job.get("size", "1024x1024")
    if kind == "generate":
        meta_client.generate_image(prompt, size=size, out_path=out)
    else:
        meta_client.edit_image(sources[0], prompt, size=size, out_path=out, extra_images=sources[1:])
    return {"out": os.path.relpath(out, ROOT), "exists": os.path.exists(out)}


def main(path):
    os.makedirs(OUT, exist_ok=True)
    with open(path, encoding="utf-8") as f:
        jobs = json.load(f)
    done = sum(1 for _ in open(RESULTS, encoding="utf-8")) if os.path.exists(RESULTS) else 0
    for job in jobs:
        row = {"id": job.get("id"), "kind": job.get("kind"), "at": time.strftime("%H:%M:%S")}
        try:
            if done >= LIMIT:
                raise RuntimeError("art job limit reached")
            row.update(ok=True, result=run(job))
        except Exception as exc:
            row.update(ok=False, error=(type(exc).__name__ + " " + str(exc))[:300])
        done += 1
        with open(RESULTS, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(row["id"], row["ok"], row.get("error", ""), flush=True)


main(sys.argv[1])

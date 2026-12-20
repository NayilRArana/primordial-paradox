"""teamwork.py scoring, prediction tie break, and --check failures."""

import json
import subprocess
import sys
from pathlib import Path

import teamwork

ENGINE = Path(__file__).resolve().parent.parent


def run_check(path):
    return subprocess.run(
        [sys.executable, str(ENGINE / "teamwork.py"), "--check", str(path)],
        capture_output=True, text=True)


def test_single_agent_alone_scores_one():
    round_data = {"elapsed": 60, "lost": 0, "overheads": 0,
                  "helpers": [],
                  "faults_made": 0, "faults_found": 2}
    assert teamwork.score(round_data) == 1


def test_prediction_picks_fewest_helpers_on_tie():
    # Pooled rate is (8 + 1) / (10 + 2) = 0.75, so redo is a quarter
    # of helper minutes. Both longest helpers are 40, so both tie.
    few = {"id": "few", "total_work": 100, "lead_minutes": 10,
           "helpers": [{"minutes": 40, "passed": 2, "checks": 2}]}
    many = {"id": "many", "total_work": 100, "lead_minutes": 10,
            "helpers": [{"minutes": 40, "passed": 2, "checks": 2},
                        {"minutes": 10, "passed": 2, "checks": 2}]}
    rounds = [{"helpers": [{"passed": 8, "checks": 10}]}]
    assert teamwork.prediction(few, cores=16, rounds=rounds) == \
        teamwork.prediction(many, cores=16, rounds=rounds)
    best = teamwork.predict_choice([many, few], cores=16, rounds=rounds)
    assert best is not None and best["id"] == "few"


def test_check_fails_score_at_most_one(tmp_path):
    data = {"rounds": [{"id": "flat", "elapsed": 50, "lost": 0, "overheads": 0,
                        "helpers": [],
                        "faults_made": 0, "faults_found": 0}]}
    path = tmp_path / "teamwork.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    done = run_check(path)
    assert done.returncode == 1
    assert "at most 1" in done.stdout + done.stderr


def test_check_fails_more_faults_made_than_found(tmp_path):
    data = {"rounds": [{"id": "leaky", "elapsed": 100, "lost": 0, "overheads": 0,
                        "helpers": [{"minutes": 60, "passed": 10, "checks": 10}],
                        "faults_made": 3, "faults_found": 1}]}
    path = tmp_path / "teamwork.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    done = run_check(path)
    assert done.returncode == 1
    assert "faults made" in done.stdout + done.stderr


def test_seeded_example_round_passes_check():
    data = json.loads((ENGINE / "teamwork.json").read_text(encoding="utf-8"))
    assert data["rounds"] and data["rounds"][0].get("example") is True
    assert teamwork.check_rounds(data["rounds"]) == []
    done = run_check(ENGINE / "teamwork.json")
    assert done.returncode == 0, done.stdout + done.stderr

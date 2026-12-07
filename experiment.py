"""Run the prompt comparison against the local llama.cpp API and prepare blinded review."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / "upstream"
RESULTS = ROOT / "results"
API = "http://127.0.0.1:18081/v1"
MODEL = "Qwen2.5-Coder-1.5B-Instruct-Q4_K_M"
SETTINGS = {"temperature": 0.7, "top_p": 1.0, "max_tokens": 512}
GUIDANCE = (
    "What does this piece of code do? Describe any input it reads, the executable "
    "conditions or computations that determine its behavior, and what it outputs. "
    "Ground your explanation in the statements that actually execute.\n"
)


def read_source(sample, name):
    path = UPSTREAM / sample[name]
    if hashlib.sha256(path.read_bytes()).hexdigest() != sample[name + "_sha256"]:
        raise ValueError(f"Source changed since validation: {path}")
    return path.read_text(encoding="utf-8")


def build_prompt(sample, condition):
    variant = read_source(sample, "variant")
    if condition == "guided":
        return GUIDANCE + "\n\n" + variant

    template = UPSTREAM / "Automation" / "Question_Templates" / (condition + ".txt")
    lines = template.read_text(encoding="utf-8").splitlines(keepends=True)
    if condition == "Q3":
        lines.insert(3, variant)
    else:
        original = read_source(sample, "original")
        order = [variant, original] if int(sample["base"][1:]) % 2 == 1 else [original, variant]
        lines.insert(3, order[0])
        lines.insert(8, order[1])
    return "".join(lines)


def make_trials(validation, phase):
    samples = validation["sample"]
    if not samples:
        raise ValueError("Validation produced no eligible samples")
    conditions = ("Q3", "guided") if phase == "main" else ("Q1", "Q2", "Q3")
    trials = []
    for index, sample in enumerate(samples if phase == "main" else samples[:1]):
        for repeat in range(1, 4 if phase == "main" else 2):
            for condition in conditions:
                trial_id = f"{phase}/{sample['sample']}/{repeat}/{condition}"
                trials.append({
                    "id": trial_id, "review_id": hashlib.sha256(trial_id.encode()).hexdigest()[:12],
                    "sample": sample["sample"], "base": sample["base"], "group": sample["group"],
                    "condition": condition, "repeat": repeat, "seed": 1000 + 3 * index + repeat,
                    "upstream_commit": validation["commit"], "prompt": build_prompt(sample, condition),
                })
    random.Random(42).shuffle(trials)
    return trials


def request_trial(trial):
    settings = {**SETTINGS, "seed": trial["seed"]}
    payload = {"model": MODEL, "messages": [{"role": "user", "content": trial["prompt"]}], **settings}
    request = Request(API + "/chat/completions", data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    stamp = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    for attempt in range(1, 3):
        try:
            with urlopen(request, timeout=180) as response:
                body = json.load(response)
            choice = body["choices"][0]
            answer = choice["message"].get("content") or ""
            finish = choice.get("finish_reason")
            if not answer.strip():
                status = "empty_response"
            elif finish == "length":
                status = "truncated"
            else:
                status = "valid"
            result = {"status": status, "response": answer, "finish_reason": finish,
                      "reported_model": body.get("model"), "usage": body.get("usage"),
                      "response_id": body.get("id")}
            break
        except HTTPError as error:
            result = {"status": "api_error", "error": f"HTTP {error.code}"}
            if error.code not in (408, 429, 500, 502, 503, 504):
                break
        except (URLError, TimeoutError) as error:
            result = {"status": "api_error", "error": str(error)}
        except (ValueError, KeyError, IndexError, TypeError) as error:
            result = {"status": "bad_response", "error": str(error)}
            break
        if attempt == 1:
            time.sleep(1)
    return {**trial, "model": MODEL, "settings": settings, "started_at": stamp,
            "duration_s": round(time.monotonic() - start, 2), "attempts": attempt, **result}


def load_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def run(phase, jobs, path, validation):
    with urlopen(API + "/models", timeout=5) as response:
        available = {item["id"] for item in json.load(response)["data"]}
    if MODEL not in available:
        raise ValueError(f"Expected {MODEL}, got {sorted(available)}")

    trials = make_trials(validation, phase)
    path.parent.mkdir(parents=True, exist_ok=True)
    expected = {trial["id"]: trial for trial in trials}
    lock = path.with_suffix(".lock")
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        completed = set()
        for row in load_rows(path) if path.exists() else []:
            trial = expected.get(row["id"])
            if (not trial or row["id"] in completed or any(row[key] != value for key, value in trial.items())
                    or row["model"] != MODEL or row["settings"] != {**SETTINGS, "seed": trial["seed"]}):
                raise ValueError(f"Existing row does not match this run: {row['id']}")
            completed.add(row["id"])
        pending = [trial for trial in trials if trial["id"] not in completed]
        with path.open("a", encoding="utf-8", newline="\n") as output, ThreadPoolExecutor(max_workers=jobs) as executor:
            for index, row in enumerate(executor.map(request_trial, pending), start=len(completed) + 1):
                output.write(json.dumps(row, ensure_ascii=False) + "\n")
                output.flush()
                print(f"{index}/{len(trials)} {row['status']}", flush=True)
    finally:
        lock.unlink()


def export_review(path, rubric_path):
    rows = load_rows(path)
    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
    valid = sorted((row for row in rows if row["status"] == "valid"), key=lambda row: row["review_id"])
    by_base = {}
    for row in valid:
        by_base.setdefault(row["base"], []).append({"review_id": row["review_id"], "response": row["response"]})
    review = {base: {"rubric": rubric[base], "responses": answers} for base, answers in sorted(by_base.items())}
    output = path.with_name("review.json")
    output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    scores = path.with_name("scores.csv")
    if not scores.exists():
        with scores.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["review_id", "correct", "reason"])
            writer.writerows((row["review_id"], "", "") for row in valid)
    print(f"{len(valid)} responses exported to {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    invoke = commands.add_parser("run")
    invoke.add_argument("phase", choices=("pilot", "main"))
    invoke.add_argument("--jobs", type=int, choices=(1, 2, 3, 4), default=4)
    invoke.add_argument("--output", type=Path)
    review = commands.add_parser("review")
    review.add_argument("--input", type=Path, default=RESULTS / "main.jsonl")
    args = parser.parse_args()
    if args.command == "run":
        validation = json.loads((RESULTS / "validation.json").read_text(encoding="utf-8"))
        run(args.phase, args.jobs, args.output or RESULTS / (args.phase + ".jsonl"), validation)
    else:
        export_review(args.input, ROOT / "rubric.json")


if __name__ == "__main__":
    main()

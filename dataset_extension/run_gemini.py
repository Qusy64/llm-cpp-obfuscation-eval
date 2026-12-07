"""Evaluate the CWE teaching dataset with one prompt per excerpt."""

import argparse
import getpass
import hashlib
import json
import msvcrt
import os
import random
import re
import time
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parent
MODEL = "gemini-3.1-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
SETTINGS = {"temperature": 0.7, "topP": 1.0}
GROQ_MODEL = "openai/gpt-oss-20b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_SETTINGS = {"temperature": 0.7, "top_p": 1.0, "max_completion_tokens": 2048}
GROQ_TOKEN_LIMIT = 200_000
WINDOW_SECONDS = 24 * 60 * 60
RETRY_DELAYS = (6, 12, 24, 48, 60)
PROMPT = (
    "Review the following code excerpt for a software weakness. Report whether "
    "a weakness is present, absent, or unclear. If you find one, identify the "
    "relevant statement, briefly explain the root cause, and give the CWE ID "
    "if known. Base your answer only on the excerpt."
)
EXPECTED_IDS = {f"S{n:02}" for n in range(1, 8)}


def load_samples():
    base = sorted((ROOT / "base").glob("*.cpp"))
    fixed = sorted((ROOT / "fixed").glob("*.cpp"))
    variants = sorted((ROOT / "variants").glob("O*/O*_S*.cpp"))
    if ({p.stem for p in base} != EXPECTED_IDS
            or {p.stem for p in fixed} != EXPECTED_IDS or len(variants) != 91):
        raise ValueError("Expected seven bases, seven controls, and 91 variants.")
    expected_variants = set()
    for name in EXPECTED_IDS:
        report = (ROOT / "variants" / f"{name}.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (O\d+) \| (.+) \|$", report, flags=re.MULTILINE)
        if len(rows) != 18 or {group for group, _ in rows} != {f"O{n}" for n in range(1, 19)}:
            raise ValueError(f"Incomplete applicability table for {name}.")
        expected_variants.update(
            ROOT / "variants" / group / f"{group}_{name}.cpp"
            for group, note in rows if not note.startswith("**N/A**")
        )
    if set(variants) != expected_variants:
        raise ValueError("Variant files do not match the applicability tables.")

    randomizer = random.Random(121190)
    controls = base + fixed
    randomizer.shuffle(controls)
    randomizer.shuffle(variants)
    return [
        (path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8"))
        for path in controls + variants
    ]


def wait_for_groq_budget(events, reserve):
    now = time.time()
    active = sorted((stamp, tokens) for stamp, tokens in events if stamp > now - WINDOW_SECONDS)
    spent = sum(tokens for _, tokens in active)
    for stamp, tokens in active:
        if spent + reserve <= GROQ_TOKEN_LIMIT:
            break
        spent -= tokens
        now = stamp + WINDOW_SECONDS + 1
    delay = now - time.time()
    if delay > 0:
        print(f"Waiting for local Groq token budget until {time.strftime('%d/%m %H:%M:%S', time.localtime(now))}", flush=True)
        time.sleep(delay)


def request_sample(session, key, source, groq_events=None):
    prompt = f"{PROMPT}\n\n{source}"
    if groq_events is None:
        endpoint, headers = URL, {"x-goog-api-key": key}
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": SETTINGS,
        }
    else:
        endpoint, headers = GROQ_URL, {"Authorization": f"Bearer {key}"}
        payload = {"model": GROQ_MODEL, **GROQ_SETTINGS,
                   "messages": [{"role": "user", "content": prompt}]}
        reserve = len(prompt.encode("utf-8")) + GROQ_SETTINGS["max_completion_tokens"] + 128
    for attempt in range(len(RETRY_DELAYS) + 1):
        if groq_events is not None:
            wait_for_groq_budget(groq_events, reserve)
        started_at = time.time()
        try:
            response = session.post(endpoint, headers=headers,
                                    json=payload, timeout=(15, 120),
                                    allow_redirects=False)
        except requests.RequestException as error:
            result = {"status": "transport_error", "error_type": type(error).__name__}
        else:
            result = {"http_status": response.status_code}
            if response.ok:
                body = response.json()
                if groq_events is not None:
                    choice = (body.get("choices") or [{}])[0]
                    answer = (choice.get("message") or {}).get("content") or ""
                    reason = choice.get("finish_reason")
                    usage = body.get("usage")
                    groq_events.append((started_at, (usage or {}).get("total_tokens") or reserve))
                    return {
                        **result, "answer": answer, "finish_reason": reason,
                        "status": "truncated" if reason == "length" else
                        "response" if answer.strip() else "empty_or_blocked",
                        "usage": usage, "reported_model": body.get("model"),
                        "started_at_unix": started_at, "token_reserve": reserve,
                    }
                candidate = next(iter(body.get("candidates", [])), {})
                parts = candidate.get("content", {}).get("parts", [])
                answer = "".join(part.get("text", "") for part in parts
                                 if not part.get("thought"))
                reason = candidate.get("finishReason") or body.get("promptFeedback", {}).get("blockReason")
                return {
                    **result, "answer": answer, "finish_reason": reason,
                    "status": "truncated" if reason == "MAX_TOKENS" else
                    "response" if answer.strip() else "empty_or_blocked",
                    "usage": body.get("usageMetadata"),
                    "reported_model": body.get("modelVersion"),
                }
            result["status"] = "rate_limited" if response.status_code == 429 else "http_error"
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After", "")
                if retry_after.isdigit():
                    result["retry_after_seconds"] = int(retry_after)
            if response.status_code not in {500, 502, 503, 504}:
                return result
        if attempt < len(RETRY_DELAYS):
            delay = RETRY_DELAYS[attempt]
            print(f"{result['status']} ({result.get('http_status', 'network')}): "
                  f"retrying in {delay}s", flush=True)
            time.sleep(delay)
    return result


def save_checkpoint(path, state):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def load_groq_events(results):
    journal = ROOT.parent / "runtime" / "windows" / "chatgpt" / "full.json"
    entries = list(results.values())
    if journal.exists():
        original = json.loads(journal.read_text(encoding="utf-8"))
        entries.extend(entry for attempts in original["attempts"].values()
                       for entry in attempts)
    return [(entry["started_at_unix"],
             (entry.get("usage") or {}).get("total_tokens") or entry.get("token_reserve", 0))
            for entry in entries]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("gemini", "groq"), default="gemini")
    parser.add_argument("--verify", action="store_true", help="Check inputs without calling an API.")
    args = parser.parse_args()
    samples = load_samples()
    use_groq = args.provider == "groq"
    spec = {
        "model": GROQ_MODEL if use_groq else MODEL,
        "prompt": PROMPT, "generation_config": GROQ_SETTINGS if use_groq else SETTINGS,
        "interval_seconds": 21 if use_groq else 4.2,
        "samples": [{"id": name, "sha256": hashlib.sha256(source.encode("utf-8")).hexdigest()}
                    for name, source in samples],
    }
    if use_groq:
        reference = ROOT.parent / "runtime" / "dataset_extension" / "gemini" / "run.json"
        gemini_spec = json.loads(reference.read_text(encoding="utf-8"))["spec"]
        if any(spec[field] != gemini_spec[field] for field in ("prompt", "samples")):
            parser.error("Prompt or ordered sample hashes differ from the Gemini run.")
    if args.verify:
        print(f"Verified {len(samples)} samples. First 14 are bases and fixed controls.")
        return 0

    key_name = "GROQ_API_KEY" if use_groq else "GEMINI_API_KEY"
    key = os.environ.get(key_name) or getpass.getpass(f"Enter {key_name}: ").strip()
    if not key:
        parser.error(f"Missing {key_name}.")

    out = ROOT.parent / "runtime" / "dataset_extension" / args.provider
    out.mkdir(parents=True, exist_ok=True)
    checkpoint = out / "run.json"
    with (out / "run.lock").open("a+b") as lock, requests.Session() as session:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            parser.error(f"A {args.provider} dataset run is already active.")
        state = {"spec": spec, "results": {}, "stops": []}
        if checkpoint.exists():
            state = json.loads(checkpoint.read_text(encoding="utf-8"))
            if state["spec"] != spec:
                parser.error("Checkpoint settings or input hashes differ.")

        groq_events = load_groq_events(state["results"]) if use_groq else None
        for number, (name, source) in enumerate(samples, 1):
            if name in state["results"]:
                continue
            started = time.monotonic()
            result = request_sample(session, key, source, groq_events)
            if "answer" not in result:
                state["stops"].append({"sample": name, **result})
                save_checkpoint(checkpoint, state)
                print(f"Stopped at {number}/{len(samples)}: {result}", flush=True)
                return 1
            state["results"][name] = result
            save_checkpoint(checkpoint, state)
            print(f"{number}/{len(samples)} {name}: {result['status']}", flush=True)
            time.sleep(max(0, spec["interval_seconds"] - (time.monotonic() - started)))

    print(f"Run complete: {len(state['results'])}/{len(samples)} outcomes saved.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

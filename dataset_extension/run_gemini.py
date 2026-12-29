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

from generate_source_level import OUTPUT as SOURCE_LEVEL, artifacts as source_level_artifacts


ROOT = Path(__file__).resolve().parent
MODEL = "gemini-3.1-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
SETTINGS = {"temperature": 0.7, "topP": 1.0}
GROQ_MODEL = "openai/gpt-oss-20b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_SETTINGS = {"temperature": 0.7, "top_p": 1.0, "max_completion_tokens": 2048}
GROQ_CONTINUATION_CAPS = (4096, 8192)
GROQ_TPM_RERUN_CAP = 7000
GROQ_TOKEN_LIMIT = 200_000
WINDOW_SECONDS = 24 * 60 * 60
RETRY_DELAYS = (6, 12, 24, 48, 60)
GROQ_SHORT_429_BACKOFF = (20, 40, 60)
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


def load_source_level_samples():
    expected = {SOURCE_LEVEL / path: source for path, source in source_level_artifacts().items()
                if path.suffix == ".cpp"}
    if set(SOURCE_LEVEL.rglob("*.cpp")) != expected.keys():
        raise ValueError("Missing or unexpected source-level fixtures. Check generate_source_level.py --check.")
    files = sorted(expected)
    random.Random(121190).shuffle(files)
    samples = []
    for path in files:
        source = path.read_text(encoding="utf-8")
        if source != expected[path]:
            raise ValueError(f"Source-level fixture differs from the generated source: {path.relative_to(ROOT)}")
        samples.append((path.relative_to(ROOT).as_posix(), source))
    return samples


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


def groq_request_limit(response):
    try:
        body = response.json()
    except ValueError:
        return None
    error = body.get("error") if isinstance(body, dict) else None
    if not isinstance(error, dict) or not isinstance(error.get("message"), str):
        return None
    match = re.search(r"\((TPM|ITPM|OTPM)\):\s*Limit\s+([0-9,]+),\s*Requested\s+([0-9,]+)",
                      error["message"])
    if not match:
        return None
    metric, limit, requested = match.groups()
    return {"metric": metric, "limit": int(limit.replace(",", "")),
            "requested": int(requested.replace(",", ""))}


def mark_groq_tpm_truncation(result):
    details = result.get("request_limit") or {}
    if (result.get("http_status") != 413 or details.get("metric") != "TPM"
            or details["requested"] <= details["limit"]):
        return None
    return dict(result, status="truncated", truncation_cause="request_exceeds_tpm")


def request_sample(session, key, source, groq_events=None, groq_settings=GROQ_SETTINGS, prior_stop=None):
    completion_cap = groq_settings["max_completion_tokens"]
    record_tpm_rejections = groq_events is not None and completion_cap in (GROQ_TPM_RERUN_CAP, 8192)
    if record_tpm_rejections and prior_stop:
        rejected = mark_groq_tpm_truncation(prior_stop)
        if rejected is not None:
            rejected.pop("sample", None)
            rejected.setdefault("effective_max_completion_tokens", completion_cap)
            return rejected
    prompt = f"{PROMPT}\n\n{source}"
    if groq_events is None:
        endpoint, headers = URL, {"x-goog-api-key": key}
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": SETTINGS,
        }
    else:
        endpoint, headers = GROQ_URL, {"Authorization": f"Bearer {key}"}
        payload = {"model": GROQ_MODEL, **groq_settings,
                   "messages": [{"role": "user", "content": prompt}]}
        prompt_bytes = len(prompt.encode("utf-8"))
    raised_groq_cap = (groq_events is not None
                       and groq_settings["max_completion_tokens"] > GROQ_SETTINGS["max_completion_tokens"])
    groq_429_retries = 0
    retried_groq_413 = False
    for attempt in range(len(RETRY_DELAYS) + 1):
        if groq_events is not None:
            reserve = prompt_bytes + payload["max_completion_tokens"] + 128
            if not raised_groq_cap:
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
            if raised_groq_cap:
                result["effective_max_completion_tokens"] = payload["max_completion_tokens"]
            if response.ok:
                body = response.json()
                if groq_events is not None:
                    choice = (body.get("choices") or [{}])[0]
                    answer = (choice.get("message") or {}).get("content") or ""
                    reason = choice.get("finish_reason")
                    usage = body.get("usage")
                    if not raised_groq_cap:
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
                    delay = int(retry_after)
                    result["retry_after_seconds"] = delay
                    if (raised_groq_cap and 0 < delay <= 60
                            and groq_429_retries < len(GROQ_SHORT_429_BACKOFF)
                            and attempt < len(RETRY_DELAYS)):
                        backoff = max(delay, GROQ_SHORT_429_BACKOFF[groq_429_retries])
                        groq_429_retries += 1
                        print(f"Groq HTTP 429. Retrying in {backoff}s "
                              f"({groq_429_retries}/{len(GROQ_SHORT_429_BACKOFF)}).", flush=True)
                        time.sleep(backoff)
                        continue
            if response.status_code == 413 and record_tpm_rejections:
                details = groq_request_limit(response)
                if details is not None:
                    result["request_limit"] = details
                    rejected = mark_groq_tpm_truncation(result)
                    if rejected is not None:
                        return rejected
                    if not retried_groq_413 and attempt < len(RETRY_DELAYS):
                        retried_groq_413 = True
                        retry_after = response.headers.get("Retry-After", "")
                        delay = max(61, int(retry_after)) if retry_after.isdigit() else 61
                        print(f"Groq {details['metric']}: requested {details['requested']}, "
                              f"limit {details['limit']}. Retrying once with cap "
                              f"{payload['max_completion_tokens']} in {delay}s.", flush=True)
                        time.sleep(delay)
                        continue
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
            for entry in entries if entry.get("truncation_cause") != "request_exceeds_tpm"]


def load_lower_groq_runs(output_root, spec, requested_cap):
    initial_cap = GROQ_SETTINGS["max_completion_tokens"]
    reusable = {}
    for cap in (initial_cap, *GROQ_CONTINUATION_CAPS):
        if cap >= requested_cap:
            break
        folder = "groq" if cap == initial_cap else f"groq-{cap}"
        path = output_root / folder / "run.json"
        if not path.exists():
            continue
        state = json.loads(path.read_text(encoding="utf-8"))
        settings = dict(GROQ_SETTINGS, max_completion_tokens=cap)
        if state["spec"] != dict(spec, generation_config=settings):
            raise ValueError(f"The {cap}-token checkpoint does not match this dataset or prompt.")
        for name, result in state["results"].items():
            actual_cap = result.get("configured_max_completion_tokens", cap)
            if result["status"] != "truncated":
                reusable.setdefault(name, dict(result, configured_max_completion_tokens=actual_cap))
    return reusable


def plan_groq_tpm_rerun(baseline_path, spec, samples):
    data = baseline_path.read_bytes()
    baseline = json.loads(data)
    baseline_settings = dict(spec["generation_config"], max_completion_tokens=8192)
    if baseline["spec"] != dict(spec, generation_config=baseline_settings):
        raise ValueError("The 8192-token checkpoint does not match this dataset or prompt.")
    results = baseline["results"]
    if set(results) != {name for name, _ in samples}:
        raise ValueError("The 8192-token checkpoint must contain an outcome for every sample.")
    rejected = {name for name, row in results.items()
                if row.get("status") == "truncated" and mark_groq_tpm_truncation(row) is not None}
    subset = [(name, source) for name, source in samples if name in rejected]
    rerun_spec = dict(spec, samples=[item for item in spec["samples"] if item["id"] in rejected],
                      baseline_sha256=hashlib.sha256(data).hexdigest())
    return subset, rerun_spec


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("gemini", "groq"), default="gemini")
    parser.add_argument("--dataset", choices=("original", "source-level"), default="original")
    parser.add_argument("--verify", action="store_true", help="Check inputs without calling an API.")
    cap_mode = parser.add_mutually_exclusive_group()
    cap_mode.add_argument("--raise-groq-cap", type=int, nargs="?", const=4096, choices=GROQ_CONTINUATION_CAPS,
                          help="Reuse saved non-truncated results and apply this cap to remaining requests.")
    cap_mode.add_argument("--retry-groq-tpm", action="store_true",
                          help="Retry TPM-rejected outcomes from the completed 8192 run at 7000 tokens.")
    args = parser.parse_args()
    source_level = args.dataset == "source-level"
    use_groq = args.provider == "groq"
    if (args.raise_groq_cap or args.retry_groq_tpm) and not (source_level and use_groq):
        parser.error("Groq cap modes require --dataset source-level --provider groq.")
    try:
        samples = load_source_level_samples() if source_level else load_samples()
    except (OSError, ValueError) as error:
        parser.error(str(error))
    output_root = ROOT.parent / "runtime" / "dataset_extension"
    if source_level:
        output_root = output_root / "source_level"
    spec = {
        "model": GROQ_MODEL if use_groq else MODEL,
        "prompt": PROMPT, "generation_config": GROQ_SETTINGS if use_groq else SETTINGS,
        "interval_seconds": 21 if use_groq else 4.2,
        "samples": [{"id": name, "sha256": hashlib.sha256(source.encode("utf-8")).hexdigest()}
                    for name, source in samples],
    }
    groq_settings = GROQ_SETTINGS
    selected_cap = GROQ_TPM_RERUN_CAP if args.retry_groq_tpm else args.raise_groq_cap
    if selected_cap:
        groq_settings = dict(GROQ_SETTINGS, max_completion_tokens=selected_cap)
        spec["generation_config"] = groq_settings
    other_provider = "gemini" if use_groq else "groq"
    reference = output_root / other_provider / "run.json"
    if (source_level and reference.exists()) or (not source_level and use_groq):
        reference_spec = json.loads(reference.read_text(encoding="utf-8"))["spec"]
        if any(spec[field] != reference_spec[field] for field in ("prompt", "samples")):
            parser.error(f"Prompt or ordered sample hashes differ from the {other_provider} run.")
    if args.retry_groq_tpm:
        baseline_path = output_root / "groq-8192" / "run.json"
        try:
            samples, spec = plan_groq_tpm_rerun(baseline_path, spec, samples)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    if args.verify:
        if args.retry_groq_tpm:
            print(f"Verified {len(samples)} TPM-rejected samples for a {selected_cap}-token rerun.")
        elif source_level:
            print(f"Verified {len(samples)} source-level variants ({len(samples) // 2} base/fixed pairs).")
        else:
            print(f"Verified {len(samples)} samples. First 14 are bases and fixed controls.")
        return 0

    key_name = "GROQ_API_KEY" if use_groq else "GEMINI_API_KEY"
    key = os.environ.get(key_name) or getpass.getpass(f"Enter {key_name}: ").strip()
    if not key:
        parser.error(f"Missing {key_name}.")

    baseline_dir = output_root / args.provider
    baseline_dir.mkdir(parents=True, exist_ok=True)
    if args.retry_groq_tpm:
        out = output_root / f"groq-{selected_cap}-tpm-rerun"
    else:
        out = (output_root / f"groq-{selected_cap}") if selected_cap else baseline_dir
    checkpoint = out / "run.json"
    with (baseline_dir / "run.lock").open("a+b") as lock, requests.Session() as session:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            parser.error(f"A {args.provider} dataset run is already active.")
        if args.retry_groq_tpm and hashlib.sha256(baseline_path.read_bytes()).hexdigest() != spec["baseline_sha256"]:
            parser.error("The source checkpoint changed after verification. Rerun the command.")
        state = {"spec": spec, "results": {}, "stops": []}
        if checkpoint.exists():
            state = json.loads(checkpoint.read_text(encoding="utf-8"))
            if state["spec"] != spec:
                parser.error("Checkpoint settings or input hashes differ.")

        if args.raise_groq_cap:
            try:
                reusable = load_lower_groq_runs(output_root, spec, args.raise_groq_cap)
            except ValueError as error:
                parser.error(str(error))
            for name, result in reusable.items():
                state["results"].setdefault(name, result)
        if selected_cap:
            groq_events = []
            out.mkdir(parents=True, exist_ok=True)
            save_checkpoint(checkpoint, state)
            print(f"Loaded {len(state['results'])}/{len(samples)} saved outcomes. "
                  f"Pending requests use up to {selected_cap} completion tokens.", flush=True)
        else:
            groq_events = load_groq_events(state["results"]) if use_groq else None
        for number, (name, source) in enumerate(samples, 1):
            if name in state["results"]:
                continue
            started = time.monotonic()
            last_stop = state["stops"][-1] if state["stops"] else None
            prior_stop = last_stop if last_stop and last_stop["sample"] == name else None
            result = request_sample(session, key, source, groq_events, groq_settings, prior_stop)
            if "answer" not in result and result["status"] != "truncated":
                state["stops"].append({"sample": name, **result})
                save_checkpoint(checkpoint, state)
                print(f"Stopped at {number}/{len(samples)}: {result}", flush=True)
                return 1
            if selected_cap:
                result["configured_max_completion_tokens"] = selected_cap
            state["results"][name] = result
            save_checkpoint(checkpoint, state)
            label = result["status"]
            if result.get("truncation_cause") == "request_exceeds_tpm":
                details = result["request_limit"]
                label += f" (HTTP 413, {details['requested']} exceeds {details['limit']} TPM)"
            print(f"{number}/{len(samples)} {name}: {label}", flush=True)
            time.sleep(max(0, spec["interval_seconds"] - (time.monotonic() - started)))

    print(f"Run complete: {len(state['results'])}/{len(samples)} outcomes saved.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

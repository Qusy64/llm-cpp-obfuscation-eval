"""Run the pinned author loaders on Windows with archived prompts and replacement APIs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time

import openpyxl
import requests


PROJECT = Path(__file__).resolve().parent
UPSTREAM = PROJECT / "upstream"
UPSTREAM_COMMIT = "726c05fc2eb9bc1d20760752a980bc22e6927ff0"
QUESTION_COLUMNS = {"Q1": "E", "Q2": "M", "Q3": "U"}
FULL_LIMITS = {"chatgpt": {"tokens": 200_000}, "palm": {"requests": 500, "interval": 4.2}}
WINDOW_SECONDS = 24 * 60 * 60
LOADER_HASHES = {
    "Q1": "2bd4446d78acea4d8e8db6561cb5e08e232520cac7a8a282cedb4a65a5baba36",
    "Q2": "8aef7bf33f878a46b7fa0238f094c97d00991c3229c1df72e901f95f079ad655",
    "Q3": "4b264f5526865429887ed1f5c240af8f524f2c32074c149dbe38f17720d6f83d",
}
PILOT_PAIRS = {("B2", "O1"), ("B1", "O2"), ("B3", "O5"), ("B4", "O7"),
               ("B2", "O15"), ("B7", "O18")}
BRANCHES = {
    "chatgpt": {
        "file": "ChatGPT.xlsx",
        "sha256": "2ae5b85dda2443097f122e0600576e976283f0332b314035137d09940c05c267",
        "model": "openai/gpt-oss-20b",
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "key": "GROQ_API_KEY",
        "settings": {
            "temperature": 0.7, "top_p": 1.0, "max_completion_tokens": 2048,
            "frequency_penalty": 0.0, "presence_penalty": 0.0,
        },
        "mismatches": {"Q1": 13, "Q2": 13, "Q3": 0},
    },
    "palm": {
        "file": "PaLM.xlsx",
        "sha256": "a85e9dbf5e4418f714b20786270029b00a6bb436afba24f63e7b35df9daa0f21",
        "model": "gemini-3.1-flash-lite",
        "url": "https://generativelanguage.googleapis.com/v1beta/models/"
               "gemini-3.1-flash-lite:generateContent",
        "key": "GEMINI_API_KEY",
        "settings": {"temperature": 0.7, "topP": 1.0},
        "mismatches": {"Q1": 13, "Q2": 13, "Q3": 13},
    },
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_bytes(path, expected_hash):
    data = path.read_bytes()
    if digest(data) != expected_hash:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    return data


def load_author_scripts():
    scripts = {}
    for question, expected_hash in LOADER_HASHES.items():
        path = UPSTREAM / "Automation" / f"questionLoader_{question}.py"
        source = checked_bytes(path, expected_hash).decode("utf-8").replace("\r\n", "\n")
        # Configure the author's loader in memory. The files in upstream stay intact.
        replacements = (
            (r"^import chatGPT\nimport jurassic_2\nimport palm$",
             "chatGPT, palm = runtime.chatGPT, runtime.palm", 1),
            (r"^root_dir_workbook = .*\nroot_dir = .*$", "root_dir = runtime.root_dir", 1),
            (r"^current_workbook = .*$", "# Workbook is supplied by the Windows runner.", 1),
            (r"^LM = .*$", "LM = runtime.adapter", 1),
            (r"^workbook = openpyxl\.load_workbook\(root_dir_workbook\+ current_workbook\)$",
             "workbook = runtime.workbook", 1),
            (r"^with open\('Question_Templates.*$",
             "with open(runtime.template(question_number), 'r', encoding='utf-8') as question_template:", 1),
            (r"^            answer = LM\.askQuestion\(''\.join\(temp_question\)\)$",
             "            prompt = runtime.select_prompt(question_number, base_code_name, folder_name, ''.join(temp_question))\n"
             "            if prompt is None:\n"
             "                continue\n"
             "            temp_question = [prompt]\n"
             "            answer = LM.askQuestion(prompt)", 1),
            (r"^            o_answer_cell\.value = ''.join\(answer\)$",
             "            o_answer_cell.value = ''.join(answer)\n            o_answer_cell.data_type = 's'", 1),
            (r"^            b_answer_cell\.value = ''.join\(answer\)$",
             "            b_answer_cell.value = ''.join(answer)\n            b_answer_cell.data_type = 's'", 1),
            (r"^                start_time = time\.perf_counter\(\)\n"
             r"                while time\.perf_counter\(\) - start_time < 21:\n                    pass$",
             "                runtime.pause_chatgpt()", 1),
            (r"^([ ]*)workbook\.save\(root_dir_workbook\+current_workbook\)$",
             r"\1runtime.save()", 2),
        )
        for pattern, replacement, expected_count in replacements:
            source, count = re.subn(pattern, replacement, source, flags=re.MULTILINE)
            if count != expected_count:
                raise ValueError(f"Unexpected structure of {path.name}: {pattern}")
        scripts[question] = compile(source, f"{path.name} [Windows configuration]", "exec")
    return scripts


class RunStopped(Exception):
    pass


class ApiAdapter:
    def __init__(self, runtime, key, post):
        self.runtime = runtime
        self.key = key
        self.post = post

    def askQuestion(self, question):
        runtime = self.runtime
        trial = runtime.current_trial
        attempts = runtime.journal["attempts"].setdefault(trial, [])
        if attempts and "answer" in attempts[-1]:
            runtime.fresh_answer = False
            return attempts[-1]["answer"]

        config = runtime.config
        if runtime.branch == "chatgpt":
            headers = {"Authorization": f"Bearer {self.key}"}
            payload = {"model": config["model"], **config["settings"],
                       "messages": [{"role": "user", "content": question}]}
        else:
            headers = {"x-goog-api-key": self.key}
            payload = {"contents": [{"role": "user", "parts": [{"text": question}]}],
                       "generationConfig": config["settings"]}

        for retry in range(9 if runtime.full else 1):
            if runtime.full:
                token_reserve = runtime.wait_for_budget(question, attempts)
            started = time.monotonic()
            timestamp = time.time()
            try:
                response = self.post(config["url"], headers=headers, json=payload,
                                     timeout=(15, 120), allow_redirects=False)
            except requests.RequestException as error:
                result = {"status": "transport_error", "error_type": type(error).__name__}
            else:
                result = self.parse(response)
            result["started_at_unix"] = timestamp
            result["elapsed_seconds"] = round(time.monotonic() - started, 3)
            if runtime.full and token_reserve:
                result["token_reserve"] = token_reserve
            if runtime.full and "answer" not in result:
                code = result.get("http_status")
                if code == 429:
                    delay = max(result.get("retry_after_seconds", 0), min(3600, 60 * 2**retry))
                elif code in {500, 502, 503, 504} or result["status"] == "transport_error":
                    delay = min(900, 10 * 2**retry)
                else:
                    delay = 0
                if delay:
                    result["retry_at_unix"] = time.time() + delay
            attempts.append(result)
            runtime.save_journal()
            print(f"{runtime.branch} {trial}: {result['status']}"
                  + (f" (HTTP {result['http_status']})" if "http_status" in result else ""), flush=True)
            if "answer" in result:
                break
            if "retry_at_unix" not in result or retry == 8:
                raise RunStopped(f"{runtime.branch} stopped at {trial}. Prior outcomes were saved.")
        runtime.fresh_answer = True
        return result["answer"]

    def parse(self, response):
        result = {"http_status": response.status_code}
        try:
            data = response.json()
        except ValueError:
            data = None
        if response.status_code != 200:
            result["status"] = "rate_limited" if response.status_code == 429 else "http_error"
            retry_after = response.headers.get("Retry-After", "")
            if retry_after.isdigit():
                result["retry_after_seconds"] = int(retry_after)
            error = data.get("error") if isinstance(data, dict) else None
            if isinstance(error, dict):
                code = error.get("status") or error.get("code")
                if isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", code):
                    result["provider_error_code"] = code
            return result
        if not isinstance(data, dict):
            return {**result, "status": "invalid_json"}
        if self.runtime.branch == "chatgpt":
            choices = data.get("choices") or [{}]
            response_body = choices[0]
            answer = (response_body.get("message") or {}).get("content")
            finish = response_body.get("finish_reason")
            usage = data.get("usage")
            model = data.get("model")
        else:
            candidates = data.get("candidates") or [{}]
            response_body = candidates[0]
            parts = (response_body.get("content") or {}).get("parts") or []
            answer = "".join(part.get("text", "") for part in parts if not part.get("thought"))
            finish = response_body.get("finishReason") or (data.get("promptFeedback") or {}).get("blockReason")
            usage = data.get("usageMetadata")
            model = data.get("modelVersion")
        if finish in {"length", "MAX_TOKENS"}:
            status = "truncated"
        else:
            status = "response" if answer else "empty_or_blocked"
        excel_answer = answer or ("NONE" if self.runtime.branch == "palm" else "")
        return {**result, "status": status, "answer": excel_answer, "raw_answer": answer,
                "finish_reason": finish, "usage": usage, "reported_model": model}


class LoaderRun:
    def __init__(self, branch):
        self.branch = branch
        self.config = BRANCHES[branch]
        self.root_dir = str(UPSTREAM)
        source = UPSTREAM / "Data" / self.config["file"]
        checked_bytes(source, self.config["sha256"])
        self.workbook = openpyxl.load_workbook(source)
        self.adapter = self.chatGPT = self.palm = None
        self.full = False
        self.trials = {}
        self.mismatches = dict.fromkeys(QUESTION_COLUMNS, 0)

    def template(self, question):
        return UPSTREAM / "Automation" / "Question_Templates" / f"{question}.txt"

    def select_prompt(self, question, base, variant, generated):
        row = int(variant[1:]) + 1
        cell = f"{QUESTION_COLUMNS[question]}{row}"
        prompt = self.workbook[base][cell].value
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"Missing historical prompt: {base}!{cell}")
        self.current_trial = trial = f"{base}/{variant}/{question}"
        if self.adapter is None:
            if trial in self.trials:
                raise ValueError(f"Duplicate trial: {trial}")
            self.trials[trial] = digest(prompt.encode("utf-8"))
            self.mismatches[question] += generated != prompt
            return None
        if self.full or (base, variant) in PILOT_PAIRS:
            if digest(prompt.encode("utf-8")) != self.trials[trial]:
                raise ValueError(f"Prompt changed after verification: {trial}")
            return prompt
        return None

    def run_scripts(self, scripts):
        for script in scripts.values():
            exec(script, {"runtime": self})

    def verify(self, scripts):
        self.run_scripts(scripts)
        for question in QUESTION_COLUMNS:
            count = sum(trial.endswith(f"/{question}") for trial in self.trials)
            if count != 351 or self.mismatches[question] != self.config["mismatches"][question]:
                raise ValueError(f"{self.branch} {question}: input differs from the verified inventory")
            print(f"{self.branch} {question}: {count} archived prompts, "
                  f"{self.mismatches[question]} differ from the current template reconstruction")
        if self.pilot_hashes().keys() != {
            f"{base}/{variant}/{question}" for base, variant in PILOT_PAIRS for question in QUESTION_COLUMNS
        }:
            raise ValueError("The pilot set is incomplete.")

    def pilot_hashes(self):
        return {trial: sha for trial, sha in self.trials.items()
                if tuple(trial.split("/")[:2]) in PILOT_PAIRS}

    def prepare_run(self, output_dir, key, post, *, full=False):
        self.full = full
        label = "full" if full else "pilot"
        selected = self.trials if full else self.pilot_hashes()
        self.output = output_dir / f"{label}.xlsx"
        self.journal_path = output_dir / f"{label}.json"
        spec = {
            "schema_version": 1, "kind": "replacement_api_full" if full else "compatibility_pilot",
            "upstream_commit": UPSTREAM_COMMIT, "loader_sha256": LOADER_HASHES,
            "branch": self.branch, "model": self.config["model"], "endpoint": self.config["url"],
            "workbook": self.config["file"], "workbook_sha256": self.config["sha256"],
            "settings": self.config["settings"],
            "trials": [[trial, sha] for trial, sha in selected.items()],
            "error_policy": "stop_on_http_or_transport_error_then_resume",
        }
        if full:
            spec.update(error_policy="bounded_backoff_on_rate_limit_or_transient_error",
                        rolling_24h_limits=FULL_LIMITS[self.branch])
        if self.journal_path.exists():
            self.journal = json.loads(self.journal_path.read_text(encoding="utf-8"))
            if self.journal["spec"] != spec or not self.journal["attempts"].keys() <= selected.keys():
                raise ValueError("Existing journal has a different configuration or trial order.")
        else:
            if self.output.exists():
                raise ValueError("A workbook exists without its journal. Move it before starting.")
            self.journal = {"spec": spec, "attempts": {}}
        # Keep the original worksheet layout and prompts. Clear historical answers and ratings.
        for sheet in self.workbook:
            if re.fullmatch(r"[BO]\d+", sheet.title):
                for row in range(2, sheet.max_row + 1):
                    for column in ("G", "I", "K", "O", "Q", "S", "W", "Y", "AA"):
                        cell = sheet[f"{column}{row}"]
                        if cell.value is not None:
                            cell.value = None
        self.adapter = ApiAdapter(self, key, post)
        if self.branch == "chatgpt":
            self.chatGPT = self.adapter
        else:
            self.palm = self.adapter

    def wait_for_budget(self, question, trial_attempts):
        limits = FULL_LIMITS[self.branch]
        now = time.time()
        events = sorted(
            (entry for attempts in self.journal["attempts"].values() for entry in attempts
             if entry["started_at_unix"] > now - WINDOW_SECONDS),
            key=lambda entry: entry["started_at_unix"],
        )
        next_time = now
        reserve = 0
        if trial_attempts:
            next_time = max(next_time, trial_attempts[-1].get("retry_at_unix", 0))
        if self.branch == "palm":
            if events:
                next_time = max(next_time, events[-1]["started_at_unix"] + limits["interval"])
            if len(events) >= limits["requests"]:
                oldest = events[-limits["requests"]]["started_at_unix"]
                next_time = max(next_time, oldest + WINDOW_SECONDS + 1)
        else:
            # UTF-8 length conservatively estimates a new prompt's token use.
            reserve = len(question.encode("utf-8")) + self.config["settings"]["max_completion_tokens"] + 128
            if reserve > limits["tokens"]:
                raise ValueError("One request exceeds the configured token budget.")
            spent = [(entry["started_at_unix"],
                      (entry.get("usage") or {}).get("total_tokens") or entry.get("token_reserve", 0))
                     for entry in events]
            tokens = sum(count for _, count in spent)
            for stamp, count in spent:
                if tokens + reserve <= limits["tokens"]:
                    break
                tokens -= count
                next_time = max(next_time, stamp + WINDOW_SECONDS + 1)
        delay = next_time - time.time()
        if delay > 5:
            until = datetime.fromtimestamp(next_time, timezone.utc).isoformat(timespec="seconds")
            print(f"{self.branch} waiting until {until} for quota or retry.", flush=True)
        if delay > 0:
            time.sleep(delay)
        return reserve

    def prepare_pilot(self, output_dir, key, post):
        self.prepare_run(output_dir, key, post)

    def save_journal(self):
        temporary = self.journal_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.journal, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(self.journal_path)

    def pause_chatgpt(self):
        if self.fresh_answer:
            time.sleep(21)

    def save(self):
        if self.adapter is not None:
            temporary = self.output.with_suffix(".tmp.xlsx")
            self.workbook.save(temporary)
            temporary.replace(self.output)


def run_branch(branch, scripts, mode, key):
    run = LoaderRun(branch)
    try:
        run.verify(scripts)
        if mode == "verify":
            print("Offline verification passed. No requests sent.", flush=True)
            return
        import msvcrt

        output_dir = PROJECT / "runtime" / "windows" / branch
        output_dir.mkdir(parents=True, exist_ok=True)
        with (output_dir / "pilot.lock").open("a+b") as lock, requests.Session() as session:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise ValueError(f"A {branch} process is already running.") from None
            run.prepare_run(output_dir, key, session.post, full=mode == "full")
            run.run_scripts(scripts)
            complete = sum(bool(attempts) and "answer" in attempts[-1]
                           for attempts in run.journal["attempts"].values())
            expected = len(run.journal["spec"]["trials"])
            if complete != expected:
                raise ValueError(f"{branch}: finished {complete}/{expected} trials.")
            print(f"{branch} {mode} complete, {complete}/{expected}. Results: {output_dir}", flush=True)
    finally:
        run.workbook.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", choices=BRANCHES)
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--pilot", action="store_true",
                            help="Send 18 compatibility trials to the chosen API.")
    mode_group.add_argument("--full", action="store_true",
                            help="Run all trials and resume automatically after temporary quota or API limits.")
    args = parser.parse_args()
    if args.pilot and not args.branch:
        parser.error("--pilot requires --branch")
    if os.name != "nt":
        parser.error("The author loaders in this setup use Windows paths.")

    scripts = load_author_scripts()
    mode = "full" if args.full else "pilot" if args.pilot else "verify"
    branches = (args.branch,) if args.branch else tuple(BRANCHES)
    keys = {}
    if mode != "verify":
        for branch in branches:
            key_name = BRANCHES[branch]["key"]
            key = os.environ.get(key_name)
            if not key and sys.stdin.isatty():
                key = getpass.getpass(f"Enter the replacement {key_name}: ").strip()
            if not key:
                parser.error(f"Set {key_name} in the current process or run in an interactive terminal.")
            keys[branch] = key
    if args.full and len(branches) > 1:
        failures = []
        with ThreadPoolExecutor(max_workers=len(branches)) as workers:
            runs = [workers.submit(run_branch, branch, scripts, mode, keys[branch]) for branch in branches]
            for run in runs:
                try:
                    run.result()
                except (OSError, ValueError, RunStopped) as error:
                    failures.append(str(error))
                    print(error, file=sys.stderr, flush=True)
        if failures:
            sys.exit(1)
    else:
        for branch in branches:
            run_branch(branch, scripts, mode, keys.get(branch))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RunStopped) as error:
        sys.exit(str(error))

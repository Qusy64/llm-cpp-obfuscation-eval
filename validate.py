"""Validate upstream C++ pairs and freeze the sample before model inference."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
GROUPS = ("O12", "O2", "O9", "O15")
LIMIT = 6
INPUTS = {
    "B46": ["a\n", "E\n", "b\n", "1\n"],
    "B48": ["2\n5\n", "7\n0\n", "0\n3\n", "-2\n3\n"],
    "B49": ["2.5 4\n", "0 -3\n", "-2 3\n", "-0.5 -2\n"],
    "B50": ["0\n", "1\n", "2\n", "9\n", "13\n", "-3\n"],
    "B53": ["axba\n", "abxc\n", "xxx\n", "a\n", "aXba\n"],
}
EXCLUDED_BASES = {
    "B52": "time-seeded random output",
    "B54": "possible out-of-range string indexing in the original",
}


def invoke(command, directory, timeout, stdin=None):
    try:
        result = subprocess.run(
            command, input=stdin, stdin=subprocess.DEVNULL if stdin is None else None,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, cwd=directory,
            env={**os.environ, "LC_ALL": "C"}, check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "timeout"}

    return {
        "status": "ok" if result.returncode == 0 else "nonzero_exit",
        "exit": result.returncode,
        "stdout": result.stdout.decode("utf-8", errors="backslashreplace"),
        "stderr": result.stderr.decode("utf-8", errors="backslashreplace"),
        "stdout_hex": result.stdout.hex(),
        "stderr_hex": result.stderr.hex(),
    }


def check_program(source, inputs, directory):
    executable = directory / (source.stem + (".exe" if os.name == "nt" else ""))
    build = invoke(["g++", "-std=c++17", "-O0", str(source), "-o", str(executable)], directory, 25)
    if build["status"] != "ok":
        return {"status": "compile_" + build["status"], "build": build}
    tests = [{"stdin": stdin, **invoke([str(executable)], directory, 2, stdin.encode())} for stdin in inputs]
    failure = next((test["status"] for test in tests if test["status"] != "ok"), None)
    return {"status": "run_" + failure if failure else "ok", "tests": tests}


def observe_pairs(upstream, directory):
    bases = sorted((upstream / "Base_Code").glob("B*.cpp"), key=lambda path: int(path.stem[1:]))
    base_results = {}
    pairs = []
    for base in bases:
        base_id = base.stem
        for group in GROUPS:
            variant = upstream / group / f"{group}_{base_id}.cpp"
            pair = {"base": base_id, "group": group, "sample": variant.stem}
            pairs.append(pair)
            if not variant.is_file() or "/** N/A **/" in variant.read_text(encoding="utf-8"):
                pair["status"] = "missing_or_na"
                continue
            if base_id in EXCLUDED_BASES:
                pair.update(status="excluded_base", reason=EXCLUDED_BASES[base_id])
                continue

            inputs = INPUTS.get(base_id, [""])
            if base_id not in base_results:
                base_results[base_id] = check_program(base, inputs, directory)
            original = base_results[base_id]
            if original["status"] != "ok":
                pair["status"] = "base_" + original["status"]
                continue

            check = check_program(variant, inputs, directory)
            pair["validation"] = check
            if check["status"] != "ok":
                pair["status"] = check["status"]
                continue
            fields = ("exit", "stdout_hex", "stderr_hex")
            differences = [left["stdin"] for left, right in zip(original["tests"], check["tests"], strict=True)
                           if any(left[field] != right[field] for field in fields)]
            pair.update(status="different_output" if differences else "matched", differing_inputs=differences)
    return base_results, pairs


def freeze_sample(upstream, pairs):
    matched = {group: [pair for pair in pairs if pair["group"] == group and pair["status"] == "matched"]
               for group in GROUPS}
    common = set.intersection(*({pair["base"] for pair in items} for items in matched.values()))
    shared = set(sorted(common, key=lambda base: int(base[1:]))[:LIMIT])
    selected = [pair for items in matched.values() for pair in items if pair["base"] in shared]

    sample = []
    for pair in sorted(selected, key=lambda item: (int(item["base"][1:]), GROUPS.index(item["group"]))):
        base = Path("Base_Code") / (pair["base"] + ".cpp")
        variant = Path(pair["group"]) / (pair["sample"] + ".cpp")
        sample.append({
            **{key: pair[key] for key in ("base", "group", "sample")},
            "original": base.as_posix(), "variant": variant.as_posix(),
            "original_sha256": hashlib.sha256((upstream / base).read_bytes()).hexdigest(),
            "variant_sha256": hashlib.sha256((upstream / variant).read_bytes()).hexdigest(),
        })
    return sample, len(common)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, default=ROOT / "upstream")
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "validation.json")
    args = parser.parse_args()
    upstream = args.upstream.resolve()
    commit = subprocess.check_output(["git", "-C", upstream, "rev-parse", "HEAD"], text=True).strip()
    changed = subprocess.check_output(["git", "-C", upstream, "status", "--porcelain", "--untracked-files=no"], text=True)
    if changed:
        parser.error("Upstream has changes to tracked files")
    compiler = subprocess.check_output(["g++", "--version"], text=True).splitlines()[0]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent.resolve()) as temp:
        bases, pairs = observe_pairs(upstream, Path(temp))
    sample, common_count = freeze_sample(upstream, pairs)
    result = {"commit": commit, "compiler": compiler, "complete_base_count": common_count,
              "sample": sample, "bases": bases, "pairs": pairs}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(sample)} selected pairs, {common_count} bases with all four groups")
    for group in GROUPS:
        print(group, ", ".join(item["base"] for item in sample if item["group"] == group))


if __name__ == "__main__":
    main()

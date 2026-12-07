"""Check blinded scores and compute paired results from the completed comparison."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from experiment import RESULTS, load_rows, make_trials
from validate import GROUPS


def read_scores(path, expected):
    scores = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key, correct = row["review_id"], row["correct"].strip()
            if key not in expected or key in scores or correct not in ("0", "1"):
                raise ValueError(f"Unknown, duplicate or unscored review ID: {key}")
            scores[key] = int(correct)
    if expected != scores.keys():
        raise ValueError(f"Missing scores: {sorted(expected - scores.keys())}")
    return scores


def condition_metrics(rows, scores):
    states = Counter(row["status"] for row in rows)
    correct = sum(scores[row["review_id"]] for row in rows if row["status"] == "valid")
    return {"attempted": len(rows), "valid": states["valid"], "correct": correct,
            "api_errors": states["api_error"], "other_nonvalid": len(rows) - states["valid"] - states["api_error"]}


def compare(rows, scores):
    matched = {}
    for row in rows:
        matched.setdefault((row["sample"], row["repeat"]), {})[row["condition"]] = scores.get(row["review_id"])
    transitions = Counter((pair["Q3"], pair["guided"]) for pair in matched.values())
    return {
        "Q3": condition_metrics([row for row in rows if row["condition"] == "Q3"], scores),
        "guided": condition_metrics([row for row in rows if row["condition"] == "guided"], scores),
        "wrong_to_right": transitions[0, 1], "right_to_wrong": transitions[1, 0],
        "both_right": transitions[1, 1], "both_wrong": transitions[0, 0],
        "incomplete_pairs": sum(total for pair, total in transitions.items() if None in pair),
    }


def fraction(numerator, denominator):
    if not denominator:
        return "—"
    return f"{numerator}/{denominator} ({100 * numerator / denominator:.1f}%)"


def row_text(group, result):
    values = [group]
    for condition in ("Q3", "guided"):
        counts = result[condition]
        values.extend((fraction(counts["correct"], counts["valid"]),
                       fraction(counts["correct"], counts["attempted"]),
                       f"{counts['api_errors']} / {counts['other_nonvalid']}"))
    values.extend(str(result[key]) for key in ("wrong_to_right", "right_to_wrong", "incomplete_pairs"))
    return "| " + " | ".join(values) + " |"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=RESULTS)
    directory = parser.parse_args().directory
    validation = json.loads((RESULTS / "validation.json").read_text(encoding="utf-8"))
    rows = load_rows(directory / "main.jsonl")
    expected = {trial["id"]: trial for trial in make_trials(validation, "main")}
    if len(rows) != len(expected) or {row["id"] for row in rows} != expected.keys():
        raise ValueError("Incomplete run or duplicate experiment IDs")
    for row in rows:
        if any(row[key] != value for key, value in expected[row["id"]].items()):
            raise ValueError(f"Trial differs from the frozen sample or prompt: {row['id']}")

    scores = read_scores(directory / "scores.csv", {row["review_id"] for row in rows if row["status"] == "valid"})
    results = {group: compare([row for row in rows if row["group"] == group], scores) for group in GROUPS}
    results["Tổng"] = compare(rows, scores)
    (directory / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    table = [
        "| Nhóm | Q3 đúng/hợp lệ | Q3 đúng/tổng | Q3 lỗi API / lỗi khác | Có hướng dẫn đúng/hợp lệ | Có hướng dẫn đúng/tổng | Có hướng dẫn lỗi API / lỗi khác | Sai → đúng | Đúng → sai | Cặp thiếu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        *(row_text(group, result) for group, result in results.items()),
    ]
    (directory / "summary.md").write_text("\n".join(table) + "\n", encoding="utf-8")
    print("\n".join(table))


if __name__ == "__main__":
    main()

"""Rut mau phan tang va dong goi cho nguoi cham thu hai (I22).

Tao results/second_grader/{sample_manifest.json, codex_labels.json, packets/*.json}.
Goi cham KHONG chua nhan Codex. Nhan Codex cua dung cac luot duoc rut luu rieng.

    python -X utf8 second_grader_sample.py
"""

import collections
import csv
import json
import random
import re
from pathlib import Path

import openpyxl


PROJECT = Path(__file__).resolve().parent
OUT = PROJECT / "results/second_grader"
SEED = 20261215
PER_STRATUM_A = 15
PER_MODEL_B_CORRECT = 10
GROUPS = tuple(f"O{n}" for n in range(1, 19))
QUESTION_PROMPT_COLUMN = {"Q1": "E", "Q2": "M", "Q3": "U"}

TRACK_A = {
    "gemini": {"branch": "palm", "workbook": "PaLM.xlsx", "journal": "runtime/windows/palm/full.json"},
    "gpt_oss": {"branch": "chatgpt", "workbook": "ChatGPT.xlsx", "journal": "runtime/windows/chatgpt/full.json"},
}
TRACK_B = {
    "gemini": {"csv_model": "gemini-3.1-flash-lite", "journal": "runtime/dataset_extension/gemini/run.json"},
    "gpt_oss": {"csv_model": "openai/gpt-oss-20b", "journal": "runtime/dataset_extension/groq/run.json"},
}


# ---------- nhan Codex ----------

def load_gemini_labels():
    book = openpyxl.load_workbook(PROJECT / "results/gemini_grading.xlsx", read_only=True, data_only=True)
    try:
        rows = [r for r in book["Chấm Gemini"].iter_rows(min_row=2, max_col=7, values_only=True) if r[0]]
    finally:
        book.close()
    return {r[0]: {"level": r[5], "bucket": r[5].split()[-1], "note": r[6] or ""} for r in rows}


def load_gpt_labels():
    grades = json.loads((PROJECT / "results/gpt_oss_grading.json").read_text(encoding="utf-8"))["grades"]
    return {t["trial_id"]: {"level": None, "bucket": t["grade"], "note": ""} for t in grades}


def load_cwe_labels():
    rows = list(csv.DictReader(open(PROJECT / "results/cwe_grading.csv", encoding="utf-8-sig")))
    return {(r["model"], r["sample_id"]): r for r in rows}


# ---------- nguon du lieu ----------

def load_journal_a(path):
    attempts = json.loads((PROJECT / path).read_text(encoding="utf-8"))["attempts"]
    return {tid: recs[-1] for tid, recs in attempts.items()}


def load_prompts(workbook_name, trial_ids):
    """Doc prompt nguyen van tu o workbook cua nhanh, theo sheet B#, hang O#, cot theo Q."""
    book = openpyxl.load_workbook(PROJECT / "upstream/Data" / workbook_name, read_only=True, data_only=True)
    prompts = {}
    try:
        by_sheet = collections.defaultdict(list)
        for tid in trial_ids:
            base, group, question = tid.split("/")
            by_sheet[base].append((tid, group, question))
        for base, items in by_sheet.items():
            ws = book[base]
            rows = {str(ws.cell(r, 1).value or "").strip(): r for r in range(1, ws.max_row + 1)}
            for tid, group, question in items:
                row = rows[group]
                prompts[tid] = ws[f"{QUESTION_PROMPT_COLUMN[question]}{row}"].value
    finally:
        book.close()
    return prompts


def load_io_evidence():
    data = json.loads((PROJECT / "results/validation.json").read_text(encoding="utf-8"))
    pairs = {(p["base"], p["group"]): p for p in data["pairs"]}
    return data["bases"], pairs


def source(path):
    return (PROJECT / "upstream" / path).read_text(encoding="utf-8", errors="replace")


def dataset_ground_truth():
    """Nhan chuan cua dataset CWE: bang trong README va bang ap dung tung nhom trong variants/S0x.md."""
    readme = (PROJECT / "dataset_extension/README.md").read_text(encoding="utf-8")
    base_rows = re.findall(r"^\| `(S\d\d)\.cpp` \| (.+?) \| (.+?) \|$", readme, flags=re.M)
    bases = {sid: {"label": label, "basis": basis} for sid, label, basis in base_rows}
    groups = {}
    for sid in bases:
        text = (PROJECT / f"dataset_extension/variants/{sid}.md").read_text(encoding="utf-8")
        for group, note in re.findall(r"^\| (O\d+) \| (.+?) \|$", text, flags=re.M):
            groups[(sid, group)] = note
    return bases, groups


# ---------- rut mau ----------

def round_robin_sample(rng, candidates_by_group, wanted):
    """Duyet vong tron qua cac nhom theo thu tu ngau nhien, moi vong lay mot luot/nhom."""
    order = [g for g in GROUPS if candidates_by_group.get(g)]
    rng.shuffle(order)
    pools = {g: rng.sample(candidates_by_group[g], len(candidates_by_group[g])) for g in order}
    picked = []
    while len(picked) < wanted and any(pools.values()):
        for g in order:
            if pools[g] and len(picked) < wanted:
                picked.append(pools[g].pop())
    return picked


def sample_track_a(rng, labels, journal):
    picked = {}
    for bucket in ("Correct", "Maybe", "Incorrect"):
        by_group = collections.defaultdict(list)
        for tid, lab in labels.items():
            if lab["bucket"] == bucket and journal[tid]["status"] == "response":
                by_group[tid.split("/")[1]].append(tid)
        for tid in round_robin_sample(rng, by_group, PER_STRATUM_A):
            picked[tid] = {"bucket": bucket, "stratum_size": sum(len(v) for v in by_group.values())}
    return picked


def sample_track_b(rng, csv_model, cwe_labels, journal):
    rows = [r for (m, _), r in cwe_labels.items() if m == csv_model and r["response_status"] == "response"
            and journal["results"][r["sample_id"]]["finish_reason"].lower() in ("stop",)]
    wrong = [r["sample_id"] for r in rows if r["group"] != "fixed" and r["target_mechanism_correct"] == "0"]
    controls = [r["sample_id"] for r in rows if r["group"] == "fixed"]
    right_by_base = collections.defaultdict(list)
    for r in rows:
        if r["group"] != "fixed" and r["target_mechanism_correct"] == "1":
            right_by_base[r["sample_id"][-7:-4]].append(r["sample_id"])
    right = []
    bases = sorted(right_by_base)
    rng.shuffle(bases)
    pools = {b: rng.sample(v, len(v)) for b, v in right_by_base.items()}
    while len(right) < PER_MODEL_B_CORRECT and any(pools.values()):
        for b in bases:
            if pools[b] and len(right) < PER_MODEL_B_CORRECT:
                right.append(pools[b].pop())
    return {sid: "mechanism_wrong" for sid in wrong} | {sid: "mechanism_right" for sid in right} \
        | {sid: "control" for sid in controls}


# ---------- dong goi ----------

def io_block(bases_io, pairs_io, base, group):
    pair = pairs_io.get((base, group))
    base_tests = bases_io.get(base, {}).get("tests")
    if not pair and not base_tests:
        return None
    return {
        "note": "stdout that khi bien dich bang g++ 13 va chay voi stdin ghi kem; chi co cho mot phan cap.",
        "base_tests": base_tests,
        "pair_status": pair.get("status") if pair else None,
        "variant_tests": pair.get("validation", {}).get("tests") if pair else None,
        "differing_inputs": pair.get("differing_inputs") if pair else None,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "packets").mkdir(exist_ok=True)
    rng = random.Random(SEED)
    manifest, hidden = [], {}

    bases_io, pairs_io = load_io_evidence()
    labels_a = {"gemini": load_gemini_labels(), "gpt_oss": load_gpt_labels()}
    for model, cfg in TRACK_A.items():
        journal = load_journal_a(cfg["journal"])
        picked = sample_track_a(rng, labels_a[model], journal)
        prompts = load_prompts(cfg["workbook"], list(picked))
        for tid, meta in sorted(picked.items()):
            base, group, question = tid.split("/")
            pid = f"A-{model}-{tid.replace('/', '-')}"
            rec = journal[tid]
            packet = {
                "id": pid, "track": "A", "trial_id": tid, "base": base, "group": group, "question": question,
                "prompt_text": prompts[tid], "response_text": rec["answer"], "finish_reason": rec["finish_reason"],
                "base_source": source(f"Base_Code/{base}.cpp"),
                "variant_source": source(f"{group}/{group}_{base}.cpp"),
                "io_evidence": io_block(bases_io, pairs_io, base, group),
            }
            (OUT / "packets" / f"{pid}.json").write_text(json.dumps(packet, ensure_ascii=False, indent=1), encoding="utf-8")
            manifest.append({"id": pid, "track": "A", "model": model, "trial_id": tid, "group": group,
                             "question": question, "stratum": meta["bucket"], "stratum_size": meta["stratum_size"]})
            hidden[pid] = labels_a[model][tid]

    cwe_labels = load_cwe_labels()
    gt_bases, gt_groups = dataset_ground_truth()
    for model, cfg in TRACK_B.items():
        journal = json.loads((PROJECT / cfg["journal"]).read_text(encoding="utf-8"))
        picked = sample_track_b(rng, cfg["csv_model"], cwe_labels, journal)
        for sid, stratum in sorted(picked.items()):
            row = cwe_labels[(cfg["csv_model"], sid)]
            base_id = sid[-7:-4]
            group = "fixed" if sid.startswith("fixed/") else ("base" if sid.startswith("base/") else sid.split("/")[1])
            pid = f"B-{model}-{sid.replace('/', '-').removesuffix('.cpp')}"
            packet = {
                "id": pid, "track": "B", "sample_id": sid, "base_id": base_id, "group": group,
                "target_cwe": row["target_cwe"], "expected_target_status": row["expected_target_status"],
                "prompt_text": journal["spec"]["prompt"],
                "source_text": (PROJECT / "dataset_extension" / sid).read_text(encoding="utf-8"),
                "response_text": journal["results"][sid]["answer"],
                "finish_reason": journal["results"][sid]["finish_reason"],
                "dataset_ground_truth": {
                    "base_label": gt_bases[base_id]["label"], "base_basis": gt_bases[base_id]["basis"],
                    "group_note": gt_groups.get((base_id, group)) if group.startswith("O") else None,
                    "fixed_source": (PROJECT / f"dataset_extension/fixed/{base_id}.cpp").read_text(encoding="utf-8")
                    if group == "fixed" else None,
                },
            }
            (OUT / "packets" / f"{pid}.json").write_text(json.dumps(packet, ensure_ascii=False, indent=1), encoding="utf-8")
            manifest.append({"id": pid, "track": "B", "model": model, "sample_id": sid, "group": group,
                             "stratum": stratum})
            hidden[pid] = {k: row[k] for k in ("model_verdict", "target_mechanism_correct", "target_cwe_named",
                                                "mentioned_cwe_ids", "control_review", "reason")}

    (OUT / "sample_manifest.json").write_text(json.dumps({
        "seed": SEED, "rule": "docs/GRADING_PROTOCOL.md#7", "per_stratum_track_a": PER_STRATUM_A,
        "track_b_correct_per_model": PER_MODEL_B_CORRECT, "packets": manifest,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "codex_labels.json").write_text(json.dumps(hidden, ensure_ascii=False, indent=1), encoding="utf-8")

    summary = collections.Counter((m["track"], m["model"], m["stratum"]) for m in manifest)
    for key in sorted(summary):
        print(f"{key[0]} {key[1]:<8} {key[2]:<16} {summary[key]:>3}")
    print(f"tong {len(manifest)} goi; nhan Codex luu rieng tai {OUT / 'codex_labels.json'}")


if __name__ == "__main__":
    main()

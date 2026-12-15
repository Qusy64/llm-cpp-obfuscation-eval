"""Thong ke dong thuan giua Codex va nguoi cham thu hai (I22).

Doc results/second_grader/{sample_manifest,codex_labels,grader_B,grader_C}.json,
ghi results/second_grader/kappa.json va in bang Markdown.

    python -X utf8 second_grader_kappa.py
"""

import collections
import json
import random
from pathlib import Path

import numpy as np
from sklearn.metrics import cohen_kappa_score


PROJECT = Path(__file__).resolve().parent
OUT = PROJECT / "results/second_grader"
LEVELS = ("High Correct", "Medium Correct", "Low Correct", "High Maybe", "Medium Maybe",
          "Low Maybe", "Low Incorrect", "Medium Incorrect", "High Incorrect")
BUCKETS = ("Correct", "Maybe", "Incorrect")
BOOTSTRAP = 1000
SEED = 20261215
# Tong so phan hoi day du theo bucket Codex, dung lam trong so tang (final.md).
POPULATION = {"gemini": {"Correct": 784, "Maybe": 175, "Incorrect": 94},
              "gpt_oss": {"Correct": 711, "Maybe": 211, "Incorrect": 30}}


def load(name):
    return json.loads((OUT / f"{name}.json").read_text(encoding="utf-8"))


def bucket_of(level):
    return level.split()[-1] if level and level != "N/A" else None


def kappa(a, b, weights=None, labels=None):
    if len(set(a) | set(b)) < 2:
        return 1.0 if a == b else 0.0
    if labels is not None:
        # Giu thu tu thang do, nhung khong de sklearn loi vi mot gia tri ngoai danh sach.
        labels = list(labels) + sorted((set(a) | set(b)) - set(labels))
    return float(cohen_kappa_score(a, b, weights=weights, labels=labels))


def bootstrap_ci(a, b, weights, labels, rng):
    n = len(a)
    stats = []
    for _ in range(BOOTSTRAP):
        idx = [rng.randrange(n) for _ in range(n)]
        stats.append(kappa([a[i] for i in idx], [b[i] for i in idx], weights, labels))
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def landis_koch(k):
    for ceiling, word in ((0.0, "poor"), (0.2, "slight"), (0.4, "fair"), (0.6, "moderate"),
                          (0.8, "substantial"), (1.01, "almost perfect")):
        if k <= ceiling:
            return word
    return "almost perfect"


def agreement_block(name, a, b, weights, labels, rng):
    k = kappa(a, b, weights, labels)
    lo, hi = bootstrap_ci(a, b, weights, labels, rng)
    agree = sum(x == y for x, y in zip(a, b)) / len(a)
    return {"comparison": name, "n": len(a), "kappa": round(k, 3), "ci95": [round(lo, 3), round(hi, 3)],
            "ci_width": round(hi - lo, 3), "percent_agreement": round(agree * 100, 1),
            "landis_koch": landis_koch(k), "weights": weights or "none",
            "pilot": (hi - lo) > 0.3}


def confusion(a, b, labels):
    table = {x: collections.Counter() for x in labels}
    for x, y in zip(a, b):
        table[x][y] += 1
    return {x: {y: table[x][y] for y in labels} for x in labels}


def track_a(manifest, codex, grader_b, grader_c, rng):
    out = {"by_model": {}, "reweighted": {}}
    for model in ("gemini", "gpt_oss"):
        ids = [p["id"] for p in manifest if p["track"] == "A" and p["model"] == model
               and grader_b.get(p["id"], {}).get("level") not in (None, "N/A")]
        cx_level = [codex[i]["level"] for i in ids]
        cx_bucket = [codex[i]["bucket"] for i in ids]
        gb_level = [grader_b[i]["level"] for i in ids]
        gb_bucket = [bucket_of(l) for l in gb_level]
        blocks = []
        if all(cx_level):  # Gemini: Codex co du 9 muc
            blocks.append(agreement_block("Codex vs grader B, 9 muc, linear", cx_level, gb_level, "linear", list(LEVELS), rng))
            blocks.append(agreement_block("Codex vs grader B, 9 muc, quadratic", cx_level, gb_level, "quadratic", list(LEVELS), rng))
        blocks.append(agreement_block("Codex vs grader B, 3 muc, unweighted", cx_bucket, gb_bucket, None, list(BUCKETS), rng))
        blocks.append(agreement_block("Codex vs grader B, 3 muc, linear", cx_bucket, gb_bucket, "linear", list(BUCKETS), rng))
        if grader_c:
            cids = [i for i in ids if grader_c.get(i, {}).get("level") not in (None, "N/A")]
            gbl = [grader_b[i]["level"] for i in cids]
            gcl = [grader_c[i]["level"] for i in cids]
            blocks.append(agreement_block("grader B vs grader C, 9 muc, linear", gbl, gcl, "linear", list(LEVELS), rng))
            blocks.append(agreement_block("grader B vs grader C, 3 muc, unweighted",
                                          [bucket_of(l) for l in gbl], [bucket_of(l) for l in gcl], None, list(BUCKETS), rng))
            cxc = [codex[i]["bucket"] for i in cids]
            blocks.append(agreement_block("Codex vs grader C, 3 muc, unweighted", cxc, [bucket_of(l) for l in gcl], None, list(BUCKETS), rng))
        out["by_model"][model] = {
            "n_graded": len(ids),
            "n_na_by_grader_b": sum(1 for p in manifest if p["track"] == "A" and p["model"] == model
                                   and grader_b.get(p["id"], {}).get("level") in (None, "N/A")),
            "agreements": blocks,
            "confusion_3bucket_codex_rows_graderB_cols": confusion(cx_bucket, gb_bucket, list(BUCKETS)),
            "grader_b_level_distribution": dict(collections.Counter(gb_level)),
        }
        # Uoc luong lai ty le toan the theo nhan grader B voi trong so tang (Horvitz-Thompson).
        pop = POPULATION[model]
        total = sum(pop.values())
        est = collections.Counter()
        for i, cb, gb in zip(ids, cx_bucket, gb_bucket):
            n_stratum = sum(1 for j, c in zip(ids, cx_bucket) if c == cb)
            est[gb] += pop[cb] / n_stratum
        out["reweighted"][model] = {
            "note": "Ty le toan the (phan hoi day du) neu dung nhan grader B, trong so = kich thuoc tang Codex / so luot rut trong tang.",
            "codex_published": {b: round(pop[b] / total * 100, 1) for b in BUCKETS},
            "grader_b_estimate": {b: round(est[b] / total * 100, 1) for b in BUCKETS},
        }
    return out


def track_b(manifest, codex, grader_b, grader_c, rng):
    ids = [p["id"] for p in manifest if p["track"] == "B" and p["id"] in grader_b]
    non_ctrl = [i for i in ids if not i.split("-")[2].startswith("fixed")]
    ctrl = [i for i in ids if i.split("-")[2].startswith("fixed")]
    blocks = []
    for field, pool, labels in (("target_mechanism_correct", non_ctrl, ["0", "1"]),
                                ("target_cwe_named", non_ctrl, ["0", "1"]),
                                ("control_review", ctrl, ["absent", "target_asserted", "target_conditional", "other_unsupported"])):
        a = [str(codex[i][field]) for i in pool]
        b = [str(grader_b[i].get(field)) for i in pool]
        blocks.append(agreement_block(f"Codex vs grader B, {field}", a, b, None, labels, rng))
        if grader_c:
            c = [str(grader_c[i].get(field)) for i in pool if i in grader_c]
            bb = [str(grader_b[i].get(field)) for i in pool if i in grader_c]
            blocks.append(agreement_block(f"grader B vs grader C, {field}", bb, c, None, labels, rng))
    verdict_a = [codex[i]["model_verdict"] for i in ids]
    verdict_b = [grader_b[i].get("verdict") for i in ids]
    blocks.append(agreement_block("Codex vs grader B, verdict", verdict_a, verdict_b, None, ["present", "absent", "unclear"], rng))
    return {"n_non_control": len(non_ctrl), "n_control": len(ctrl), "agreements": blocks,
            "mechanism_confusion_codex_rows_graderB_cols": confusion(
                [str(codex[i]["target_mechanism_correct"]) for i in non_ctrl],
                [str(grader_b[i].get("target_mechanism_correct")) for i in non_ctrl], ["0", "1"]),
            "control_review_pairs": [{"id": i, "codex": codex[i]["control_review"], "grader_b": grader_b[i].get("control_review"),
                                      "grader_c": (grader_c or {}).get(i, {}).get("control_review")} for i in ctrl]}


def print_markdown(result):
    print("| So sanh | n | kappa | 95% CI | % trung | Landis–Koch |")
    print("|---|---:|---:|---:|---:|---|")
    for model, block in result["track_a"]["by_model"].items():
        for a in block["agreements"]:
            print(f"| Track A {model} — {a['comparison']} | {a['n']} | {a['kappa']:.3f} | "
                  f"[{a['ci95'][0]:.2f}, {a['ci95'][1]:.2f}] | {a['percent_agreement']:.1f}% | {a['landis_koch']} |")
    for a in result["track_b"]["agreements"]:
        print(f"| Track B — {a['comparison']} | {a['n']} | {a['kappa']:.3f} | "
              f"[{a['ci95'][0]:.2f}, {a['ci95'][1]:.2f}] | {a['percent_agreement']:.1f}% | {a['landis_koch']} |")
    print()
    for model, r in result["track_a"]["reweighted"].items():
        print(f"{model}: Codex {r['codex_published']}  →  grader B (trong so tang) {r['grader_b_estimate']}")


def main():
    manifest = load("sample_manifest")["packets"]
    codex = load("codex_labels")
    grader_b = load("grader_B")
    grader_c = load("grader_C") if (OUT / "grader_C.json").exists() else None
    rng = random.Random(SEED)
    result = {"seed": SEED, "bootstrap": BOOTSTRAP,
              "track_a": track_a(manifest, codex, grader_b, grader_c, rng),
              "track_b": track_b(manifest, codex, grader_b, grader_c, rng)}
    (OUT / "kappa.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print_markdown(result)


if __name__ == "__main__":
    main()

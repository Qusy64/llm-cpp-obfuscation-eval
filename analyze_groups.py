"""Tai hien Hinh 7-10 cua bao cao ky thuat Swindle va cong su, roi ap cung chi so cho lu>

Chi so goc: %Incorrect = (Low + Medium + High Incorrect) / tong nhan khong N/A.
Hinh 8 xep hang theo trung binh %Incorrect cua ba model. Khong goi API.

    python -X utf8 analyze_groups.py             # theo nhom obfuscation
    python -X utf8 analyze_groups.py --bases     # them bang theo chuong trinh goc
"""

import argparse
import collections
import json
import statistics
from pathlib import Path

import openpyxl


PROJECT = Path(__file__).resolve().parent
AUTHOR_RESULTS = PROJECT / "upstream/Data/Results.xlsx"
GPT_GRADES = PROJECT / "results/gpt_oss_grading.json"
GEMINI_GRADES = PROJECT / "results/gemini_grading.xlsx"
GEMINI_SHEET = "Chấm Gemini"
AUTHOR_SHEETS = {"ChatGPT": "ChatGPT_Total", "Jurassic": "Jurassic_2_Total", "PaLM": "PaLM_Total"}
GROUPS = tuple(f"O{n}" for n in range(1, 19))
BASES = tuple(f"B{n}" for n in tuple(range(1, 11)) + tuple(range(45, 56)))
EXPECTED_TRIALS = 1053
# Thu tu cot trong Results.xlsx, theo Bang 4 cua bao cao ky thuat.
INCORRECT_COLUMNS = slice(6, 9)


def author_rates(section):
    """Nhan {nhom hoac base: {model: %Incorrect}} tu workbook tong hop cua tac gia."""
    book = openpyxl.load_workbook(AUTHOR_RESULTS, read_only=True, data_only=True)
    try:
        rates = collections.defaultdict(dict)
        for model, sheet in AUTHOR_SHEETS.items():
            rows = [list(row) for row in book[sheet].iter_rows(max_col=12, values_only=True)]
            start = next(i for i, row in enumerate(rows) if row[2] == section)
            for row in rows[start:]:
                label = str(row[2]) if row[2] else ""
                if "Total" in label:
                    break
                values = row[3:12]
                if label and all(v is not None for v in values):
                    counts = [int(v) for v in values]
                    rates[label][model] = sum(counts[INCORRECT_COLUMNS]) / sum(counts) * 100
    finally:
        book.close()
    return rates


def load_gpt_oss():
    grades = json.loads(GPT_GRADES.read_text(encoding="utf-8"))["grades"]
    if len(grades) != EXPECTED_TRIALS:
        raise ValueError(f"Expected {EXPECTED_TRIALS} GPT-OSS grades, found {len(grades)}.")
    by_group = collections.defaultdict(collections.Counter)
    by_base = collections.defaultdict(collections.Counter)
    for trial in grades:
        base, group, _question = trial["trial_id"].split("/")
        by_group[group][trial["grade"]] += 1
        by_base[base][trial["grade"]] += 1
    return by_group, by_base


def load_gemini():
    book = openpyxl.load_workbook(GEMINI_GRADES, read_only=True, data_only=True)
    try:
        rows = [row for row in book[GEMINI_SHEET].iter_rows(min_row=2, max_col=7, values_only=True)
                if row[0]]
    finally:
        book.close()
    if len(rows) != EXPECTED_TRIALS:
        raise ValueError(f"Expected {EXPECTED_TRIALS} Gemini grades, found {len(rows)}.")
    by_group = collections.defaultdict(collections.Counter)
    by_base = collections.defaultdict(collections.Counter)
    for _trial_id, base, group, _question, _cell, label, _note in rows:
        axis = label.split()[-1]
        by_group[group][axis] += 1
        by_base[base][axis] += 1
    return by_group, by_base


def graded(counter):
    """So nhan da cham, bo luot bi cat vi khong co nhan dung sai."""
    return sum(counter.values()) - counter["Truncated"]


def incorrect_rate(counter):
    total = graded(counter)
    return counter["Incorrect"] / total * 100 if total else 0.0


def correct_rate(counter):
    total = graded(counter)
    return counter["Correct"] / total * 100 if total else 0.0


def print_section(title, keys, author, gemini, gpt, rank_by_author=True):
    averages = {k: statistics.mean(author[k].values()) for k in keys if k in author}
    order = sorted(averages, key=averages.get, reverse=True) if rank_by_author else list(keys)
    print(title)
    print(f"| {'Mã':<5} | {'ChatGPT':>8} | {'Jurassic':>8} | {'PaLM':>8} | {'TB tác giả':>10} | "
          f"{'Gemini':>8} | {'GPT-OSS':>8} |")
    for key in order:
        row = author[key]
        print(f"| {key:<5} | {row['ChatGPT']:>7.1f}% | {row['Jurassic']:>7.1f}% | "
              f"{row['PaLM']:>7.1f}% | {averages[key]:>9.1f}% | "
              f"{incorrect_rate(gemini[key]):>7.1f}% | {incorrect_rate(gpt[key]):>7.1f}% |")
    print()
    return averages


def check_claims(averages):
    order = sorted(averages, key=averages.get, reverse=True)
    print("Đối chiếu lời văn trong báo cáo kỹ thuật (mục 2.6):")
    print(f"  bốn nhóm mạnh nhất        {order[:4]}  — báo cáo ghi O13, O14, O15, O17")
    print(f"  O15 hơn O17               {averages['O15'] - averages['O17']:>5.1f} điểm"
          f"  — ghi \"15% better\"")
    print(f"  O17 hơn O13               {averages['O17'] - averages['O13']:>5.1f} điểm"
          f"  — ghi \"nearly 20% better\"")
    print(f"  O15 hơn O18 (yếu nhất)    {averages['O15'] - averages['O18']:>5.1f} điểm"
          f"  — ghi \"nearly 70% gap\"")
    print(f"  nhóm yếu nhất             {order[-1]}  — báo cáo ghi O18")
    print()


def print_totals(gemini_groups, gpt_groups):
    print("Tỷ lệ Incorrect toàn bộ:")
    book = openpyxl.load_workbook(AUTHOR_RESULTS, read_only=True, data_only=True)
    try:
        for model, sheet in AUTHOR_SHEETS.items():
            for row in book[sheet].iter_rows(max_col=12, values_only=True):
                if row[2] and "Total" in str(row[2]) and all(v is not None for v in row[3:12]):
                    counts = [int(v) for v in row[3:12]]
                    share = sum(counts[INCORRECT_COLUMNS]) / sum(counts) * 100
                    print(f"  {model:<22} {sum(counts[INCORRECT_COLUMNS]):>4}/{sum(counts):<5}"
                          f" = {share:>5.1f}%")
                    break
    finally:
        book.close()
    for name, per_group in (("Gemini 3.1 Flash-Lite", gemini_groups),
                            ("GPT-OSS 20B", gpt_groups)):
        wrong = sum(c["Incorrect"] for c in per_group.values())
        total = sum(graded(c) for c in per_group.values())
        print(f"  {name:<22} {wrong:>4}/{total:<5} = {wrong / total * 100:>5.1f}%")
    print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bases", action="store_true", help="In thêm bảng theo chương trình gốc.")
    args = parser.parse_args()

    gpt_groups, gpt_bases = load_gpt_oss()
    gemini_groups, gemini_bases = load_gemini()

    averages = print_section("## Hình 8 — %Incorrect theo nhóm obfuscation",
                             GROUPS, author_rates("Obfuscation:"), gemini_groups, gpt_groups)
    check_claims(averages)
    print_totals(gemini_groups, gpt_groups)

    print("## Phụ — %Correct theo nhóm, thang chặt hơn (Correct trên nhãn đã chấm)")
    print(f"| {'Mã':<5} | {'Gemini':>8} | {'GPT-OSS':>8} | {'bị cắt':>7} |")
    for group in GROUPS:
        print(f"| {group:<5} | {correct_rate(gemini_groups[group]):>7.1f}% | "
              f"{correct_rate(gpt_groups[group]):>7.1f}% | "
              f"{gpt_groups[group]['Truncated']:>7} |")
    print()

    if args.bases:
        print_section("## Hình 7 — %Incorrect theo chương trình gốc",
                      BASES, author_rates("Base Code:"), gemini_bases, gpt_bases)


if __name__ == "__main__":
    main()

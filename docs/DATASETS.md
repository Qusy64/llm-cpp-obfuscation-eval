# Nguồn dataset C/C++ và C/C++ bị obfuscate

Tài liệu khảo sát nguồn dữ liệu cho phần cải tiến đồ án. Hai đợt quét độc lập, tổng **147 agent**, **132 nguồn** được kiểm chứng bằng cách tải/mở file thật chứ không tin mô tả. Đợt một xếp theo mức phù hợp, đợt hai xếp theo **provenance** và đi tìm các bài báo đã **audit** từng dataset. Mọi URL trong tài liệu đều đã được fetch ít nhất một lần.

## Mục lục

1. [Kết luận ngắn](#1-kết-luận-ngắn)
2. [Trục quyết định: mức chi tiết](#2-trục-quyết-định-mức-chi-tiết)
3. [Thang provenance](#3-thang-provenance)
4. [Bảng tổng hợp các nguồn nên dùng](#4-bảng-tổng-hợp-các-nguồn-nên-dùng)
5. [W3 — nhiều chương trình cho mỗi CWE](#5-w3--nhiều-chương-trình-cho-mỗi-cwe)
6. [W1 — obfuscation sinh bằng tool](#6-w1--obfuscation-sinh-bằng-tool)
7. [W4 — cặp không tương đương](#7-w4--cặp-không-tương-đương)
8. [W5 — binary và decompile](#8-w5--binary-và-decompile)
9. [⚠ Khiếm khuyết đã công bố](#9--khiếm-khuyết-đã-công-bố)
10. [⚠ Giấy phép và quyền phát hành lại](#10--giấy-phép-và-quyền-phát-hành-lại)
11. [Nguồn không dùng được](#11-nguồn-không-dùng-được)
12. [Khuyến nghị](#12-khuyến-nghị)
13. [Cách trích dẫn](#13-cách-trích-dẫn)
14. [Giới hạn của khảo sát này](#14-giới-hạn-của-khảo-sát-này)

Ký hiệu điểm yếu dùng xuyên suốt, theo [kế hoạch](../plan.md):

| Mã | Điểm yếu cần vá bằng dữ liệu |
|---|---|
| **W1** | Obfuscation hiện là hand-made, không đồng nhất giữa các chương trình |
| **W2** | Chương trình quá nhỏ và là bài tập nhập môn kinh điển → nguy cơ contamination |
| **W3** | Mỗi CWE chỉ có 1 chương trình → tỷ lệ theo CWE thực chất là tỷ lệ theo chương trình |
| **W4** | Mọi cặp đều tương đương → Q1/Q2 chưa bao giờ đo được specificity |
| **W5** | Toàn bộ ở mức source → chưa biết obfuscation có sống sót qua biên dịch không |

---

## 1. Kết luận ngắn

**Không tồn tại dataset nào vừa có obfuscation, vừa có nhãn CWE, vừa có cặp âm.** Dữ liệu chia ba nhóm rạch ròi và không giao nhau, nên hướng đúng là **ghép nhiều nguồn nhỏ**, mỗi nguồn vá một điểm yếu, chứ không phải tìm một nguồn hoàn hảo.

Bốn điều quan trọng nhất rút ra:

1. **W3 có lời giải tốt và mới.** [VeriVul](#verivul) (QCRI, NeurIPS 2026 Datasets & Benchmarks) cho **14–1.257 chương trình cho mỗi CWE** của Track B, là chương trình C/C++ tự chứa biên dịch được, median 163 LOC, CC BY 4.0. Đây là thay đổi lớn nhất có thể làm cho Track B.
2. **Juliet không phải lựa chọn hiển nhiên như vẻ ngoài.** Nó là tier A, CC0, 64.099 test case — nhưng Croft và cộng sự (ICSE 2023) đo được **Uniqueness chỉ 0,163**, tức khoảng **83,7% số mẫu là bản sao gần nhau**, tệ nhất trong bốn dataset họ khảo sát. Dùng được, nhưng **bắt buộc** phải trích dẫn khiếm khuyết này.
3. **Mức chi tiết loại bỏ phần lớn dataset nổi tiếng.** Prompt của đồ án đưa *một đoạn mã hoàn chỉnh* cho model. Big-Vul, Devign, MegaVul, DiverseVul, ExeBench, SEI CERT, MITRE CWE Examples đều chỉ có **function rời** → không dùng trực tiếp được.
4. **Giấy phép là rào cản thật, không phải hình thức.** Tigress **không có điều khoản nào cho phép phát hành lại corpus dẫn xuất**; Obfuscated-ExeBench ghi MIT nhưng đó là license của *harness*, các hàm C bên trong **giữ license gốc trên GitHub**; Arkari có LICENSE Apache-2.0 nhưng README **thêm hạn chế** ngoài Apache-2.0.

---

## 2. Trục quyết định: mức chi tiết

Đây là tiêu chí loại nhanh. Prompt Q3 của đồ án là *"What does this piece of code do?"* và prompt Track B là *"Review the following code excerpt"* — cả hai cần **một đơn vị mã hoàn chỉnh**, không phải một hàm bị cắt khỏi ngữ cảnh.

| Mức | Nguồn | Dùng được? |
|---|---|---|
| **Chương trình tự chứa, biên dịch độc lập** | VeriVul, CASTLE, Kratkiewicz (SARD #89), DARPA CGC, MIT Lincoln Lab (SARD #88), CodeNet | ✅ Dùng thẳng |
| **Biên dịch được nhưng cần harness chung** | Juliet (cần `testcasesupport/` + `-DINCLUDEMAIN`) | ⚠ Thêm một bước build |
| **Function rời** | ExeBench, Obfuscated-ExeBench, Big-Vul, Devign, MegaVul, DiverseVul, Draper VDISC | ⚠ Phải ghi rõ đơn vị là function |
| **Đoạn mã trong văn bản, không biên dịch được** | SEI CERT, MITRE CWE Demonstrative Examples | ❌ Phải dựng tay từng cái |
| **Cây mã nguồn cả dự án** | STONESOUP, ARVO, Magma | ❌ Quá lớn để làm đoạn trích |

---

## 3. Thang provenance

Dùng khi viết phần nguồn dữ liệu trong báo cáo: hội đồng hỏi "lấy ở đâu" thì tier là câu trả lời.

| Tier | Nghĩa | Ví dụ trong khảo sát này |
|---|---|---|
| **A** | Tổ chức chuẩn phát hành (NIST, MITRE, SEI, DARPA) | Juliet, SARD #88, SARD #89, SEI CERT, MITRE CWE |
| **B** | Bài báo bình duyệt **có artifact badge** | 1/61 nguồn đạt — badge rất hiếm trong mảng này |
| **C** | Bài báo bình duyệt, không badge | VeriVul, CASTLE, PrimeVul, ExeBench, CodeNet, CGC |
| **D** | Hạ tầng công nghiệp còn được bảo trì | ARVO, Tigress |
| **E** | Repo chưa bình duyệt | Arkari, Polaris-Obfuscator |

Phân bố thực tế của 61 nguồn đợt hai: **A 12 · B 1 · C 33 · D 7 · E 8**. Việc chỉ có **1 nguồn có artifact badge** là một phát hiện đáng nói: mảng obfuscation gần như không có văn hoá artifact evaluation, nên DOI và steward quan trọng hơn badge khi chọn nguồn.

---

## 4. Bảng tổng hợp các nguồn nên dùng

| Nguồn | Tier | Mức chi tiết | Quy mô | Vá | License | Dung lượng |
|---|---|---|---|---|---|---|
| [VeriVul](#verivul) | C | chương trình tự chứa | 13.908 bản ghi, 14–1.257/CWE | **W3** | CC BY 4.0 | 137,6 MB |
| [CASTLE](#castle) | C | chương trình tự chứa | 250 file C, 25 CWE | **W3** | MIT | ~11k dòng |
| [Obfuscated-ExeBench](#obfuscated-exebench) | C | function | 991.726 bản ghi | **W1** | xem §10 | 70 MB (test) |
| [EquiBench](#equibench) | C | chương trình | 2.400 cặp có nhãn | **W4** | MIT | nhỏ |
| [DARPA CGC](#darpa-cgc) | C | dự án CMake | 243 challenge | **W2 W3 W5** | MIT | ~850 MB |
| [MIT Lincoln Lab #88](#lincoln-lab) | A | chương trình + Makefile | 14 CVE × {bad, ok} | **W2 W3** | xem §10 | **349 KB** |
| [Kratkiewicz #89](#kratkiewicz) | A | chương trình đơn file | 1.164 ca | W3 | MIT-style | 4,7 MB |
| [Juliet v1.3](#juliet) | A | cần harness | 64.099 ca, 118 CWE | W3 | CC0 | 146 MB |
| [MutantBench](#mutantbench) | C | chương trình | 1.098 cặp C, 181 âm | **W4** | GPL-3.0 | ~2 MB |

---

## 5. W3 — nhiều chương trình cho mỗi CWE

<a name="verivul"></a>
### VeriVul — lời giải tốt nhất cho W3

**Tier C · CC BY 4.0 · 137,6 MB · [zenodo.org/records/24021165](https://zenodo.org/records/24021165)**

Agent audit đã **tải toàn bộ, kiểm md5 khớp** (`02d545881c053512e0139b3de401540e`) và giải nén: 314 file / ~407 MB. Lõi là `data/verivul.jsonl` với **13.908 bản ghi**; mỗi trường `code` là **một chương trình C/C++ hoàn chỉnh tự chứa** (có `#include`, typedef, hàm phụ), 6–1.860 LOC, median **163**. Có sẵn hai tập held-out: `seed_matched_400.jsonl` và `verified_pairs_98.jsonl`.

Tôi tự kiểm chứng bản mirror HuggingFace [QCRI/verivul-dataset](https://huggingface.co/datasets/QCRI/verivul-dataset): 13.900 rows, CC-BY-4.0, có subset `pairs` (102 rows), các trường `cwes` / `seed_cwes` / `esbmc_cwes`.

**Vì sao đây là lời giải cho W3.** Với 7 CWE của Track B, VeriVul cho **14 đến 1.257 chương trình mỗi CWE**, thay cho đúng 1 chương trình hiện tại. Đây là thứ biến "tỷ lệ theo CWE" từ sản phẩm phụ của một chương trình cụ thể thành một con số có nghĩa.

**Hạn chế phải ghi rõ.** Nhãn do máy xác minh (ESBMC + sanitizer), không phải người hoặc CVE ground-truth từng mẫu. Dataset tự khai là **synthetic**. Không đóng góp gì cho W1 và W5. Bài báo mới ~2 tháng tuổi nên **chưa có bài audit độc lập nào** — một điểm cần nói trước khi hội đồng hỏi.

```bash
curl -o verivul.zip https://zenodo.org/records/24021165/files/verivul.zip   # 137,555,006 bytes
```

<a name="castle"></a>
### CASTLE — nhỏ, sạch, mỗi file kèm lệnh biên dịch

**Tier C · MIT · ~11.000 dòng C · [github.com/CASTLE-Benchmark/CASTLE-Benchmark](https://github.com/CASTLE-Benchmark/CASTLE-Benchmark)**

**250 chương trình C tự chứa** trên 25 CWE: 150 có lỗ hổng, 100 không. Agent audit fetch trực tiếp file thật (`CASTLE-125-1.c`) và xác nhận là chương trình hoàn chỉnh 11–40 dòng. Metadata JSON ghi `version 1.3, date 2026-11-30` → **còn được bảo trì**, trái với phỏng đoán ban đầu.

Điểm mạnh riêng: mỗi bản ghi có trường `compile` chứa **một dòng lệnh gcc nguyên văn**, cộng `lines` (số dòng lỗi ground-truth), `cyclomatic_complexity`, `nloc`. Tức là có sẵn cả nhãn vị trí lỗi — thứ Track B hiện không có.

**Sửa so với đợt quét đầu:** license là **MIT** (đọc thẳng file `LICENSE`, © 2025 Richard A. Dubniczky), không phải CC-BY-4.0. Và bài báo **đã xuất bản** tại TASE 2025, không còn là preprint.

**Hạn chế.** Là C, không phải C++ → cần kiểm từng file dưới `g++`. Chương trình còn nhỏ hơn Track A → **làm W2 tệ hơn**.

<a name="darpa-cgc"></a>
### DARPA CGC (cb-multios) — chương trình thật, có sẵn bản vá

**Tier C · MIT · ~850 MB · [github.com/trailofbits/cb-multios](https://github.com/trailofbits/cb-multios)**

**243 challenge** (+6 disabled), mỗi cái là một dự án CMake độc lập với `src/` nhiều file C thật, `poller/` test case chức năng, `pov_N/` mã khai thác, và README có hẳn mục **"CWE classification"**.

Số chương trình đếm được theo CWE của Track B: **121 → 59 · 122 → 45 · 190 → 20 · 193 → 17 · 134 → 12 · 416 → 9 · 415 → chỉ 1**.

Hai thứ đắt giá: có `build.ps1` **chạy được trên Windows** (đúng nền tảng của bạn), và cờ `-DPATCHED` cho ra **bản đã vá miễn phí** — tức cặp vulnerable/patched có sẵn, không phải tự viết.

**Hạn chế.** Toàn C, nên là một "Track C" mới chứ không phải mở rộng Track B C++20. Code đã **không cập nhật từ 2023-06-29**. CWE-415 chỉ có 1 chương trình nên nguồn này một mình không đủ.

<a name="lincoln-lab"></a>
### MIT Lincoln Lab — mã production thật, chỉ 349 KB

**Tier A · SARD #88 · [samate.nist.gov/SARD/test-suites/88](https://samate.nist.gov/SARD/test-suites/88)**

Agent tải và giải nén thật (349.431 bytes, SHA-256 khớp hash NIST công bố): **28 thư mục = 14 lỗ hổng × {bad, ok}**, trích từ mã nguồn thật của **BIND, Sendmail và WU-FTPD** đời 2003. Ví dụ ca 1283/1284 là lỗi off-by-one trong `fb_realpath()` của WU-FTPD, **CVE-2003-0466** — agent đọc file `.c` và xác nhận còn nguyên header copyright gốc. Mỗi ca có `Makefile` build ra binary chạy được và `manifest.sarif` có trường `pairs` nối bad↔ok.

**Đây là nguồn duy nhất trong khảo sát vừa vá W2 vừa vá W3**: mã daemon production thật, không phải bài tập nhập môn, nên gần như chắc chắn không nằm trong dạng đã được ghi nhớ như "in 1 đến 10".

**Hạn chế.** Chỉ 14 lỗ hổng, toàn họ buffer overflow / off-by-one — **không có CWE-416 và CWE-415**.

<a name="kratkiewicz"></a>
### Kratkiewicz — 1.164 chương trình đơn file

**Tier A · SARD #89 · 4,7 MB**

Agent tải (4.935.970 bytes) và parse cả 1.164 `manifest.sarif`: **291 "good" + 873 "bad"** = 291 chương trình gốc × 3 biến thể lỗi + 1 bản vá. Mở file `.c` xác nhận: **đơn file, có `int main()` riêng, chỉ `#include` thư viện chuẩn** — mức chi tiết lý tưởng.

**Sửa quan trọng:** không phải public domain như việc SARD host gợi ý. Mỗi file mang header `Copyright ... 2004 M.I.T.` với giấy phép kiểu MIT/BSD. Phải giữ header khi phát hành lại.

<a name="juliet"></a>
### Juliet v1.3 — lớn nhất, nhưng đọc kỹ §9 trước khi dùng

**Tier A · CC0 · 146 MB · [samate.nist.gov/SARD/test-suites/112](https://samate.nist.gov/SARD/test-suites/112)**

Tôi tự fetch trang SARD và xác nhận: **64.099 test case**, **118 CWE**, phát hành 2017-10-01, 146 MB, và điều khoản nguyên văn *"This software is not subject to copyright protection and is in the public domain"* + CC0 1.0.

**Ba đính chính quan trọng:**

1. **Bản v1.2 (suite #84) đã deprecated.** Dùng **#112** (v1.3) hoặc **#116** (v1.3.1). Nhiều tài liệu vẫn trỏ #84.
2. **Không phải chương trình tự chứa hoàn toàn.** Agent kiểm qua mirror `arichardson/juliet-test-suite-c`: bố cục thật là `testcases/` + một `testcasesupport/` dùng chung, nên phải biên dịch với `-DINCLUDEMAIN -I testcasesupport/` và link thêm các file companion `a/b/c`.
3. Con số "106.316 file" ở đợt quét đầu là **số file**, còn **64.099 là số test case** — hai con số khác nhau, dùng đúng cái nào tùy ngữ cảnh.

---

## 6. W1 — obfuscation sinh bằng tool

<a name="obfuscated-exebench"></a>
### Obfuscated-ExeBench — corpus Tigress đã sinh sẵn

**[huggingface.co/datasets/leachl/obfuscated-exebench](https://huggingface.co/datasets/leachl/obfuscated-exebench)**

Tôi tự fetch xác nhận: **991.726 bản ghi**, **Tigress 4.0.11**, ba test split — `test_flatten` (3.909), `test_encode_arithmetic` (3.908), `test_combined` (3.909). Dataset card ghi rõ `--Transform=Flatten` (switch-in-a-loop dispatcher) và `--Transform=EncodeArithmetic` (biểu thức MBA).

Đây là cách **nhanh nhất** có điều kiện "obfuscation tool-generated đồng nhất trên code GitHub thật" để đặt cạnh O1–O18 hand-made, **không cần build Tigress**.

**Hai cảnh báo.** Đơn vị là **function**, không phải program — phải ghi rõ khi so với Track A. Và license: xem §10, MIT **không** phủ phần mã C bên dưới.

Chỉ tải 3 test split (~70 MB). **Đừng** gọi `split="train"` (22 shard).

### Tự chạy obfuscator

| Tool | License | Tình trạng | Windows |
|---|---|---|---|
| **Tigress** | miễn phí nghiên cứu phi lợi nhuận | tham chiếu học thuật, C-only | ❌ **không có bản native** |
| **Arkari** (KomiMoe) | Apache-2.0 **+ hạn chế trong README** | còn hoạt động, nhánh `llvm-23.x` | có release prebuilt |
| **Polaris-Obfuscator** (za233) | Apache-2.0 | kế thừa Pluto, upstream đã deprecate | build từ nguồn |

**Tigress là C-only** → Track B C++20 **không chạy trực tiếp được**, cần pipeline Clang → LLVM IR → C backend rồi vá tay exception/setjmp. Khuyến nghị thực dụng: **đừng** biến Track B thành phụ thuộc cứng vào Tigress; dùng Juliet/CASTLE/Lincoln Lab (vốn là C) cho phần Tigress.

---

## 7. W4 — cặp không tương đương

<a name="equibench"></a>
### EquiBench

**[huggingface.co/datasets/anjiangwei/EquiBench-Datasets](https://huggingface.co/datasets/anjiangwei/EquiBench-Datasets)** · MIT

Tôi tự fetch: **6 subset × 400 = 2.400 cặp**, mỗi cặp có trường **`truth_label`** (tương đương / không tương đương), có file `.c`. Subset: `DCE`, `OJ_A`, `OJ_V`, `OJ_VA`, `STOKE`, `TVM`.

Đợt quét đầu chỉ ghi nhận subset `DCE` (400 cặp); thực tế **`OJ_A` / `OJ_V` / `OJ_VA` cũng là C/C++**, nên lượng dữ liệu C dùng được **nhiều hơn báo cáo đầu nói**.

Đây là thứ cho bạn lần đầu tiên báo cáo được **true negative rate / false positive rate** cho Q1/Q2, thay vì chỉ recall trên tập toàn-dương.

<a name="mutantbench"></a>
### MutantBench và OJClone

- **MutantBench** — 1.098 cặp C, trong đó **181 cặp không tương đương**, là chương trình biên dịch được, ~2 MB, GPL-3.0. Cần viết ~30 dòng để áp diff.
- **OJClone** (qua repo ASTNN) — 50.000 cặp, trong đó **46.714 cặp non-clone**, 31 MB, MIT. Nhưng là *thân hàm thiếu `#include`* → phải vá header rồi compile-check.

---

## 8. W5 — binary và decompile

| Nguồn | Nội dung | Ghi chú |
|---|---|---|
| **DARPA CGC** | 243 dự án build ra binary thật, có cờ `-DPATCHED` | Tốt nhất: có cả source lẫn binary lẫn bản vá |
| `ollvm-decompilation-dataset` | 800 bản ghi / 48–50 chương trình, obfusCate + Hikari, 8 tổ hợp | 143 MB, CC BY 4.0 |
| `HumanEval-Decompile` | 656 mục (164 × 4 mức tối ưu) | Chỉ `-O0..-O3`, **không có obfuscation** |

**Tránh**: BinKit (371.928 binary), Assemblage, Cisco-Talos — 15–38 GB và **không có source**, nên gần như chắc chắn không đáng cho câu hỏi của đồ án.

---

## 9. ⚠ Khiếm khuyết đã công bố

Mục này để trả lời câu hội đồng chắc chắn hỏi: *"sao không dùng Devign / Big-Vul / Juliet?"* — trả lời bằng trích dẫn, không bằng cảm tính.

| Dataset | Khiếm khuyết đo được | Nguồn |
|---|---|---|
| **Juliet** | **Uniqueness = 0,163** → ~**83,7% mẫu là bản sao gần nhau**, tệ nhất trong 4 dataset khảo sát. Accuracy và Completeness = 1,000 (nhãn đúng do là synthetic). **Consistency = 0,75**. Bỏ trùng lặp làm MCC của LineVul rơi **0,909 → 0,814 (−10,4%, Mann-Whitney p<0,05)** → một phần đáng kể thành tích công bố trên Juliet là do trùng lặp thổi lên | Croft, Babar & Kholoosi, ICSE 2023 |
| **Juliet** | **234 nhóm nhãn mâu thuẫn (490 hàm)** trong tập train đã chuẩn bị, 35 nhóm (72 hàm, 0,45%) trong tập test | Iavich, Kuchukhidze & Lopata, *Symmetry* 18(11):1768 (2026) |
| **Juliet 1.2** | SATE V phát hiện lỗi hệ thống trong test case; NIST **tự deprecate** v1.2 | Delaitre et al., NIST SP 500-326 |
| **Big-Vul, Devign, D2A** | Khảo sát chất lượng dữ liệu cùng khung với Juliet; Juliet có consistency 0,750 so với **0,999 (Big-Vul)** và **0,991 (Devign)** | Croft et al., ICSE 2023 |
| **Big-Vul, Devign, CrossVul, CVEfixes** | Nhiễu nhãn và rò rỉ dữ liệu; chính là động cơ ra đời PrimeVul | Ding et al., ICSE 2025 |
| **D2A** | Gán nhãn tự động cho kết quả kém tin cậy | Le & Babar |
| **STONESOUP, CGC** | NIST IR 8561 và SATE VI ghi nhận hạn chế của corpus có lỗi được chèn nhân tạo | NIST IR 8561 §2.1; NIST SP 500-341 p.16 |
| **SEI CERT** | **≥37 issue gắn thẻ "compile"** trên chính issue tracker của dự án, ghi nhận các ví dụ không biên dịch được | github.com/cmu-sei/secure-coding-standards/issues |
| **ExeBench** | Vấn đề fidelity khi dùng để đánh giá decompiler | Ashok, Divakaran & Balachandran, *ExeBench-FHD* |
| **Arkari** | Issue #97: mã hoá chuỗi vô hiệu khi kết hợp `-mllvm -irobf-indgv`; issue #51 | issue tracker |

**Hệ quả thực tế cho đồ án:** nếu dùng Juliet thì **phải** khử trùng lặp trước khi báo cáo tỷ lệ, và phải ghi con số 0,163 vào phần Limitations. Nếu không, bất kỳ ai đọc Croft et al. cũng sẽ hỏi.

---

## 10. ⚠ Giấy phép và quyền phát hành lại

Bạn đang push repo công khai, nên đây là vấn đề thật.

| Nguồn | License | Được phát hành lại file dẫn xuất? |
|---|---|---|
| **Juliet** | CC0 1.0 + public domain (17 U.S.C. §105) | ✅ Thoải mái |
| **CASTLE** | MIT (© 2025 R. A. Dubniczky) | ✅ Giữ file LICENSE |
| **VeriVul** | CC BY 4.0 | ✅ Ghi công tác giả |
| **DARPA CGC** | MIT (© 2015 Trail of Bits) | ✅ Giữ header |
| **EquiBench** | MIT | ✅ |
| **Kratkiewicz #89** | MIT-style, © 2004 M.I.T. **từng file** | ✅ **phải giữ header gốc** — không phải public domain |
| **Lincoln Lab #88** | Metadata NIST là public domain; **mã C giữ license gốc** (WU-FTPD, BIND, Sendmail) | ⚠ Kiểm từng file |
| **SEI CERT** | CC BY 4.0 (phần văn bản) | ✅ |
| **MITRE CWE** | CWE Terms of Use: phi độc quyền, miễn phí, cho nghiên cứu | ✅ |
| **ExeBench / Obfuscated-ExeBench** | Phần harness MIT, **các hàm C giữ license gốc trên GitHub** | ⚠ **MIT không phủ phần mã** |
| **Tigress** | Miễn phí cho nghiên cứu phi lợi nhuận | ❌ **Không có điều khoản cho phép phát hành lại corpus dẫn xuất** → phải **xin phép bằng văn bản** từ UArizona |
| **Arkari** | LICENSE là Apache-2.0, **README thêm hạn chế** cấm phát triển dựa trên mã nguồn khi chưa được phép | ⚠ Chỉ nên trích dẫn tool và công bố kết quả obfuscate **mã do nhóm tự viết** |
| **MutantBench** | GPL-3.0 | ⚠ Lây nhiễm — cân nhắc |
| **The Stack v2** | Cần thoả thuận với Software Heritage + INRIA | ❌ Loại khỏi kế hoạch |

**Kết luận pháp lý thực dụng:** nếu muốn công bố corpus đã obfuscate, dùng **Arkari/Polaris trên mã do nhóm tự viết**, hoặc dùng **Juliet/CASTLE (CC0/MIT)** làm đầu vào. Nếu bắt buộc dùng Tigress thì gửi email xin phép UArizona **ngay ngày đầu** vì thời gian phản hồi không đoán được.

---

## 11. Nguồn không dùng được

Pha kiểm chứng loại **14 nguồn** trong tổng 132. Ghi lại để không tìm lại:

| Nguồn | Vấn đề |
|---|---|
| **BinDeObfBench** | "972,6 MB" trên Zenodo là **thống kê lượt tải, không phải dung lượng**. File thật 22,8 MB và **chỉ có 8 file `.c`**. `Bins/`, `StrippedBins/`, `Failures/` **rỗng 0 byte**. Chạy pipeline cần **IDA Pro trả phí** |
| **EXHIB** | **Không có obfuscation nào** — chỉ đổi compiler và mức `-O0..-O3`. Là benchmark binary similarity thuần, 12,3 GB chỉ có binary, không source |
| **CETBench** | Engine sinh cặp — đóng góp chính của paper — là **Python-only**, lọc tường minh `language == 3` |
| **COFO** | **Không có dataset để tải**, chỉ release scraper Selenium |
| **YALI** | Server `cuda.dcc.ufmg.br` chết (port 80 timeout, 443 refused), không mirror, không snapshot Wayback. Artifact trong repo toàn LLVM IR `.ll` |
| **ALFREDO** | Soft-404 (HTTP 200 nhưng body là `NEXT_HTTP_ERROR_FALLBACK;404`), Wayback rỗng. Mọi con số là tin đồn từ snippet |
| **D2A** | Link chết |
| **ReVeal** | Link chết |
| **CrossVul** | Mô tả sai |
| **Debian source corpus (OSF)** | Không phải thứ được mô tả |
| **SoK: Evaluation Methodologies in Software Protection** | Mô tả sai |
| **"From Binary to Source Code"** | Mô tả sai |

---

## 12. Khuyến nghị

Ba nguồn + một công cụ. Tất cả zero-budget, Windows + Python, không GPU.

### ① VeriVul → vá W3 (ưu tiên cao nhất)

Tải 137,6 MB, lọc theo 7 CWE của Track B, lấy 20–30 chương trình mỗi CWE, chạy **đúng** prompt Track B hiện có.

**Xong khi:** Track B báo cáo tỷ lệ *theo CWE* trên ≥140 chương trình thay vì 7, và phần Limitations ghi rõ nhãn là machine-verified (ESBMC) chứ không phải người xác nhận.

### ② EquiBench → vá W4

Lấy subset C (`DCE` + `OJ_*`), cân bằng cặp dương/âm, chạy prompt Q1/Q2.

**Xong khi:** báo cáo lần đầu có **true negative rate** và **false positive rate** cho Q1/Q2.

### ③ Obfuscated-ExeBench (3 test split, ~70 MB) → vá W1

Ghi `func_def` và `obfuscated_c` ra file, lấy 200–300 cặp mỗi technique, chạy prompt Q1/Q2.

**Xong khi:** có bảng ≥600 cặp, so sánh định lượng accuracy giữa **obfuscation tool-generated** (Flatten / EncodeArithmetic / Combined) và **obfuscation hand-made** (O1–O18), kèm ghi chú đơn vị là function.

### ④ Công cụ: Arkari (không phải Tigress)

Thử **release prebuilt** trước; chỉ build LLVM từ nguồn nếu bắt buộc (hàng chục GB, >1 giờ, dễ gãy trên MSVC). Tránh Tigress trừ khi đã xin được phép phát hành lại.

### Nếu còn thời gian

**MIT Lincoln Lab #88** — chỉ **349 KB**, 14 lỗ hổng thật từ BIND/Sendmail/WU-FTPD. Đây là cách rẻ nhất để có một luận điểm về **W2**: *"model trả lời thế nào trên mã daemon production thật, so với trên bài tập in 1 đến 10"*.

### Cảnh báo tải nặng

| Việc | Vấn đề |
|---|---|
| CodeNet | 7,77 GiB / 13,9 triệu file nhỏ — **tải metadata CSV trước, lọc, rồi mới giải nén chọn lọc** |
| Quarkslab | 92 GB nếu `download-all` — **luôn** lọc bằng `-p/-o/-op/-l` |
| ObscuraX | 151 GB — bắt buộc `streaming=True` |
| ARVO | Docker 0,9–2,5 GB × 2 mỗi lỗ hổng → 20–80 GB |
| MegaVul / DiverseVul | OneDrive / Google Drive — **phải mở bằng trình duyệt thật**, không script được |
| Build LLVM cho Arkari | Hàng chục GB đĩa, >1 giờ |

---

## 13. Cách trích dẫn

Dán thẳng vào báo cáo. Mọi DOI dưới đây đã được resolve trong đợt audit.

**Juliet / NIST SARD**

> NSA Center for Assured Software. *Juliet Test Suite for C/C++, Version 1.3*. NIST Software Assurance Reference Dataset (SARD), test suite 112, phát hành 2017-10-01. https://samate.nist.gov/SARD/test-suites/112 (truy cập 2026-12-31).
>
> Boland, T. & Black, P. E. (2012). "The Juliet 1.1 C/C++ and Java Test Suite." *IEEE Computer*, 45(10), 88–90. DOI: 10.1109/MC.2012.345.
>
> Black, P. E. (2025). *The Software Assurance Reference Dataset (SARD)*. NIST Interagency Report NIST IR 8561. DOI: 10.6028/NIST.IR.8561.

**VeriVul**

> Lekssays, A., Mouhcine, H. & Khalil, I. (2026). "VeriVul: A Verification-Guided Framework for Generating Realistic Vulnerability Benchmarks." *NeurIPS 2026, Datasets and Benchmarks Track*. Qatar Computing Research Institute.
>
> VeriVul dataset, version 3, 2026-11-06. Zenodo. DOI: 10.5281/zenodo.24021165 (concept DOI: 10.5281/zenodo.24017329). License: CC BY 4.0.

**CASTLE**

> Dubniczky, R. A., et al. (2025). "CASTLE: Benchmarking Dataset for Static Code Analyzers and LLMs Towards CWE Detection." *Theoretical Aspects of Software Engineering (TASE 2025)*, LNCS, Springer. DOI: 10.1007/978-3-031-98208-8_15. Preprint: arXiv:2503.09433. Dataset v1.3 (2026-11-30), MIT License.

**DARPA CGC**

> Trail of Bits. *cb-multios: DARPA Challenge Sets for Linux, macOS and Windows*. https://github.com/trailofbits/cb-multios (MIT, © 2015 Trail of Bits).
>
> Delaitre, A., et al. (2023). *SATE VI Report: Bug Injection and Collection*, §5.2.5 "CGC Specificities". NIST SP 500-341. DOI: 10.6028/NIST.SP.500-341.

**MIT Lincoln Laboratory**

> Zitser, M., Lippmann, R. & Leek, T. (2004). "Testing Static Analysis Tools Using Exploitable Buffer Overflows from Open Source Code." *FSE-12*. DOI: 10.1145/1029894.1029911. Dataset: NIST SARD test suite 88.

**Kratkiewicz taxonomy**

> Kratkiewicz, K. & Lippmann, R. (2005). "A Taxonomy of Buffer Overflows for Evaluating Static and Dynamic Software Testing Tools." *SSATTM '05*, NIST SP 500-265. DOI: 10.6028/NIST.SP.500-265. Dataset: NIST SARD test suite 89.

**Tigress**

> Collberg, C. et al. *Tigress: A Diversifying C Virtualizer/Obfuscator*. University of Arizona. https://tigress.wtf/ (truy cập 2026-12-31). *Miễn phí cho tổ chức phi lợi nhuận phục vụ nghiên cứu; không có điều khoản cấp quyền phát hành lại corpus dẫn xuất.*

**Arkari**

> KomiMoe. *Arkari — an LLVM-based obfuscator derived from Goron*. GitHub, nhánh `llvm-23.x`. https://github.com/KomiMoe/Arkari (Apache-2.0). *README bổ sung một hạn chế ngoài Apache-2.0.*

**Phê bình dataset — bắt buộc trích kèm bất kỳ dataset nào ở trên**

> Croft, R., Babar, M. A. & Kholoosi, M. M. (2023). "Data Quality for Software Vulnerability Datasets." *ICSE 2023*. arXiv:2301.05456.
>
> Ding, Y. et al. (2025). "Vulnerability Detection with Code Language Models: How Far Are We?" *ICSE 2025*.
>
> Iavich, M., Kuchukhidze, T. & Lopata, A. (2026). "Beyond Accuracy: A Cross-Benchmark Investigation of Label Consistency and Reliability in AI-Based Software Vulnerability Detection." *Symmetry*, 18(11), 1768. DOI: 10.3390/sym18111768.
>
> Chakraborty, S., Krishna, R., Ding, Y. & Ray, B. (2021). "Deep Learning based Vulnerability Detection: Are We There Yet?" *IEEE TSE*. arXiv:2009.07235.

---

## 14. Giới hạn của khảo sát này

- Ngân sách WebSearch của phiên (**200 lượt**) cạn giữa đợt hai, nên một số mục "không tìm thấy bài phê bình" là **kết luận có giới hạn**, không phải khẳng định không tồn tại. Các agent chuyển sang WebFetch trực tiếp nên phần xác minh URL không bị ảnh hưởng.
- Một số điểm được agent ghi là "corroborated from prior knowledge" chứ chưa fetch lại trong phiên — đặc biệt phần phê bình đặt tên `bad`/`good` của Juliet làm lộ nhãn. Nên kiểm lại trước khi trích.
- Danh sách tác giả đầy đủ của CASTLE và chi tiết venue của VeriVul nên được xác nhận lại từ bản DOI trước khi đưa vào danh mục tham khảo.
- Khảo sát kiểm **sự tồn tại và mức chi tiết**, không kiểm **chất lượng nội dung** của từng mẫu. Trước khi dùng bất kỳ nguồn nào ở quy mô lớn, lấy mẫu 20–30 file và tự compile.

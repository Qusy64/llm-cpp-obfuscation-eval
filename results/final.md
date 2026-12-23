# Kết quả thí nghiệm

## Chạy lại thí nghiệm gốc

Mỗi model nhận **1.053 lượt** từ 21 chương trình gốc C++ và 351 cặp chương trình gốc–biến thể. Mỗi cặp có ba câu hỏi. Q1 hỏi hai đoạn mã có cùng mục tiêu, Q2 hỏi có cùng chức năng và Q3 yêu cầu mô tả hành vi của một đoạn mã. Hai nhánh dùng prompt đã lưu trong workbook tương ứng của tác giả. [Giao thức thí nghiệm](../docs/REPRODUCTION.md)

**Kết quả cuối theo từng ID.** Với GPT-OSS, dùng phản hồi đầy đủ ở mức 2.048 completion tokens nếu có. Với ID bị cắt ở mức đó, dùng kết quả chạy lại ở mức 8.192, giữ cùng prompt và model. Mỗi ID vẫn được tính một lần. Quy tắc này cũng áp dụng cho bộ CWE.

| Model | Phản hồi đầy đủ / lượt | Bị cắt | Correct | Maybe | Incorrect | Correct / phản hồi đầy đủ | Correct / toàn bộ lượt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 1.053/1.053 | 0 | 784 | 175 | 94 | 74,5% | 74,5% |
| GPT-OSS 20B | 1.050/1.053 | 3 | 757 | 250 | 43 | 72,1% | 71,9% |

Các tỷ lệ chỉ tính nhãn `Correct` ở tử số. `Maybe` là phản hồi đúng một phần hoặc thiếu chi tiết có thể ảnh hưởng kết luận. Lượt bị cắt vẫn thuộc tổng số lượt. Cả ba lượt GPT-OSS còn bị cắt đều thuộc cặp `B7/O16`, lần lượt ở Q1, Q2 và Q3. Nhãn do Codex chấm sơ bộ. [Nghiên cứu độ tin cậy](#độ-tin-cậy-chấm-điểm--người-chấm-thứ-hai-mù) dùng một mẫu từ lượt ban đầu.

Hai workbook có **13 lượt khác prompt** khi ghép theo cùng ID. Trên **1.037 lượt** có cùng hash prompt và phản hồi đầy đủ ở cả hai model, Gemini đạt **781/1.037 (75,3%)**, còn GPT-OSS đạt **750/1.037 (72,3%)** theo nhãn `Correct`.

## Tái hiện Hình 7–10 của tác giả

Các số liệu và nhận xét trong mục này dùng lượt ban đầu của hai model thay thế. GPT-OSS dùng cap 2.048 token và có 952 phản hồi đầy đủ trong tập này. Bảng kết quả cuối ở trên có phạm vi khác.

### Thang chấm gốc đã khôi phục

Bảng 4 của [báo cáo kỹ thuật](https://github.com/SwindleA/LLMCodeObfuscation/blob/726c05fc2eb9bc1d20760752a980bc22e6927ff0/Data/DRAFT_Swindle_McNealy_REU_Report.pdf#page=4) định nghĩa thang 10 mức, từ `High Correct` tới `High Incorrect`, cộng `N/A`. `High Correct` là phản hồi đúng gần như hoàn toàn và giải thích đúng chức năng của mã. `High Maybe` là trường hợp kết luận có/không bị sai nhưng phần giải thích rất đúng. `N/A` dùng cho cặp mà phép làm rối không áp dụng được **và** cho lượt API trả lỗi. Chú thích của Hình 7 và Hình 8 ghi rõ các tỷ lệ **loại N/A khỏi mẫu số**. Hai người chấm đã tham gia, không có số liệu về mức đồng thuận.

Vì vậy chỉ số chính của bài báo là:

```
%Incorrect = (Low Incorrect + Medium Incorrect + High Incorrect) / tổng nhãn không N/A
```

Hình 8 xếp hạng các nhóm theo **trung bình %Incorrect của ba model**. Một phép làm rối càng "thành công" thì tỷ lệ này càng cao. Đây là điểm khác với cách tính tỷ lệ đúng, vì mức `Maybe` không vào tử số của cả hai chiều.

### Hình 8 — %Incorrect theo nhóm obfuscation

Ba cột đầu tính lại từ [workbook tổng hợp của tác giả](https://github.com/SwindleA/LLMCodeObfuscation/blob/726c05fc2eb9bc1d20760752a980bc22e6927ff0/Data/Results.xlsx). Hai cột cuối áp đúng chỉ số đó cho lượt chạy lại. [Script tái lập](../analyze_groups.py)

| Nhóm | ChatGPT 3.5 | Jurassic-2 | PaLM | TB tác giả | Gemini 3.1 Flash-Lite | GPT-OSS 20B |
|---|---:|---:|---:|---:|---:|---:|
| O15 | 87,3% | 74,6% | 78,6% | **80,2%** | **49,2%** | **46,9%** |
| O17 | 66,7% | 54,4% | 77,2% | **66,1%** | 8,8% | 9,3% |
| O13 | 54,5% | 29,6% | 50,0% | **44,7%** | 22,2% | 3,0% |
| O14 | 47,6% | 27,0% | 30,2% | **34,9%** | 6,3% | 0,0% |
| O9 | 48,2% | 18,5% | 30,2% | 32,3% | 9,3% | 2,1% |
| O2 | 25,4% | 28,6% | 41,4% | 31,8% | 3,2% | 0,0% |
| O5 | 51,7% | 20,0% | 23,3% | 31,7% | 0,0% | 3,3% |
| O11 | 52,4% | 15,9% | 25,4% | 31,2% | 15,9% | 1,8% |
| O10 | 42,9% | 9,5% | 27,9% | 26,7% | 1,6% | 0,0% |
| O4 | 28,6% | 7,9% | 19,4% | 18,6% | 9,5% | 1,6% |
| O3 | 15,8% | 12,3% | 21,4% | 16,5% | 0,0% | 0,0% |
| O8 | 11,7% | 21,7% | 13,8% | 15,7% | 3,3% | 0,0% |
| O16 | 31,1% | 8,3% | 5,7% | 15,0% | 3,3% | 0,0% |
| O7 | 21,1% | 12,3% | 10,5% | 14,6% | 3,5% | 1,8% |
| O1 | 18,5% | 7,4% | 16,0% | 14,0% | 11,1% | 3,7% |
| O12 | 3,2% | 12,7% | 12,9% | 9,6% | 4,8% | 0,0% |
| O6 | 2,8% | 11,1% | 8,3% | 7,4% | 2,8% | 0,0% |
| O18 | 9,5% | 3,2% | 5,5% | 6,1% | 3,2% | 1,7% |

**Ba cột tác giả tái hiện đúng toàn bộ lời văn mục 2.6 của báo cáo kỹ thuật.** Bốn nhóm mạnh nhất là O15, O17, O13, O14, trùng danh sách của bài báo. O15 hơn O17 14,1 điểm, khớp với mô tả "15% better". O17 hơn O13 21,4 điểm, khớp với "nearly 20% better". Khoảng cách O15 so với nhóm yếu nhất O18 là 74,1 điểm, khớp với "nearly 70% gap". Việc ba cột này dựng lại được từ dữ liệu công bố xác nhận cách đọc chỉ số ở trên là đúng.

### Hai model thay thế trên cùng chỉ số

| Model | Incorrect / nhãn đã chấm | Tỷ lệ |
|---|---:|---:|
| ChatGPT 3.5 | 372/1.057 | 35,2% |
| PaLM | 282/1.000 | 28,2% |
| Jurassic-2 | 222/1.053 | 21,1% |
| Gemini 3.1 Flash-Lite | 94/1.053 | **8,9%** |
| GPT-OSS 20B | 30/952 | **3,2%** |

Ba kết quả chính của lượt chạy lại:

1. **O15 vẫn là phép làm rối mạnh nhất, cách biệt rất xa.** Gemini sai 49,2% và GPT-OSS sai 46,9%, trong khi nhóm đứng thứ hai của Gemini chỉ là 22,2%. Kết luận trung tâm của bài báo về làm rối nhiều lớp giữ nguyên giá trị với model 2026.
2. **O17 mất gần hết hiệu lực.** Từ 66,1% xuống 8,8% với Gemini, mức giảm lớn nhất trong 18 nhóm. O17 được tác giả thiết kế để nhắm vào điểm yếu của Jurassic bằng cách giữ mã trông sạch sẽ và dùng tên định danh cùng chú thích kể một câu chuyện nhất quán. Hai model mới không bị dẫn theo câu chuyện đó. O14 và O2 giảm tương tự, lần lượt còn 6,3% và 3,2%.
3. **Tỷ lệ sai toàn cục giảm từ 2,4 đến 4 lần** so với ba model 2023, trên cùng bộ prompt và cùng chỉ số.

Điểm 2 cho thấy nhóm kỹ thuật dựa vào **ngữ nghĩa bề mặt**, tức tên biến và chú thích, đã gần như hết tác dụng. Nhóm dựa vào **khối lượng biến đổi chồng lớp** như O15 thì vẫn còn. Đây là khác biệt có ý nghĩa với việc dùng obfuscation để né công cụ rà soát dùng LLM.

### Hình 7 — theo chương trình gốc

Mục 2.5 của báo cáo kỹ thuật ghi rằng dự đoán ban đầu về việc `B45`–`B55` gây nhiều phản hồi sai hơn `B1`–`B10` **đã không đúng**, và phần lớn phản hồi đúng lại nằm ở `B45`–`B55`, do nhóm này dùng nhiều hàm và biến có tên mang nghĩa. Lượt chạy lại cho cùng chiều hướng. Tính theo tỷ lệ đúng, `B1`–`B10` đạt 71,9% với Gemini và 74,1% với GPT-OSS, còn `B45`–`B55` đạt 76,7% và 74,4%. Phần tóm tắt ba trang của bài báo mô tả ngược lại điểm này so với báo cáo kỹ thuật của chính nhóm tác giả.

Báo cáo kỹ thuật cũng nêu `B3` gây nhiều phản hồi sai vì model đọc biến `sum` rồi mô tả thành phép cộng 1–10 thay vì phép nhân. Trong lượt chạy lại, `B3` vẫn là một trong các chương trình có tỷ lệ đúng thấp, đạt 63,0% với Gemini. Chênh lệch lớn nhất giữa hai model mới nằm ở `B53`, chương trình kiểm tra palindrome sau khi bỏ chữ `x`, với 85,2% của Gemini so với 6/38 của GPT-OSS. Phần lớn phản hồi GPT-OSS ở đây nhận ra phép kiểm tra palindrome nhưng không nêu bước lọc chữ `x`. Chạy `python -X utf8 analyze_groups.py --bases` để in bảng đầy đủ.

### Thang chặt hơn và trường hợp O12

Nếu đổi tử số sang mức `Correct` thay vì `Incorrect`, thứ hạng thay đổi ở một nhóm. `O12`, phép xóa khoảng trắng và xuống dòng, có `%Incorrect` rất thấp ở mọi model nhưng tỷ lệ `Correct` chỉ đạt 39,7% với Gemini và 54,8% với GPT-OSS, do số nhãn `Maybe` rất cao. Nói cách khác, O12 không làm model trả lời sai mà làm câu trả lời **mất chi tiết**. Hai chiều đo này không thay thế được nhau, và bài báo chỉ công bố chiều `Incorrect`.

### Giới hạn

Ba con số công bố trong phần tóm tắt của bài báo, gồm 47,45% cho ChatGPT, 60% cho Jurassic-2 và 47% cho PaLM, **không tái lập được** từ workbook công bố. Thử toàn bộ các tập con của 9 mức nhãn với nhiều lựa chọn mẫu số đều không cho cả ba số này cùng lúc; cách gộp mọi mức `Correct` trên tổng nhãn không N/A cho 50,9%, 64,9% và 53,3%. Thứ tự giữa ba model và khoảng cách tương đối thì giữ nguyên. Vì vậy báo cáo này dùng `%Incorrect`, là chiều đo tái lập được đúng từng chi tiết, và không dùng ba con số kia làm mốc so sánh.

Workbook của tác giả còn lệch một nhãn giữa hai cách gộp của chính nó. Phần theo chương trình gốc của `ChatGPT_Total` cho 353 `High Correct` và 151 `Low Incorrect`, còn phần theo nhóm obfuscation cho 354 và 150.

Bảng chấm Gemini dùng đủ thang 3 × 3 của tác giả, gồm 686 `High Correct`, 98 `Medium Correct`, 119 `High Maybe`, 54 `Medium Maybe`, 2 `Low Maybe`, 45 `Low Incorrect`, 41 `Medium Incorrect` và 8 `High Incorrect`. Bảng GPT-OSS chỉ có ba mức cùng trạng thái `Truncated`, nên không tách được theo mức tin cậy. 101 lượt GPT-OSS bị cắt chưa có nhãn đúng sai và bị loại khỏi mẫu số, trong đó O13 và O15 mất nhiều nhất, nên hai ô GPT-OSS ở hai nhóm này tính trên mẫu số nhỏ. Mỗi nhãn mới là một lượt chấm của Codex, trong khi bài báo dùng hai người chấm; đồng thuận với người chấm thứ hai mù ở mức fair đến moderate, xem [mục độ tin cậy](#độ-tin-cậy-chấm-điểm--người-chấm-thứ-hai-mù).

## Bộ dữ liệu mở rộng CWE

Mỗi model nhận **105 mẫu C++20** gồm 7 chương trình gốc, 91 biến thể áp dụng được và 7 đối chứng đã sửa. Có 35 cặp mẫu–nhóm biến thể được ghi `N/A` trong lưới 7 × 18. Hai model dùng cùng một prompt rà soát điểm yếu và cùng thứ tự 105 mẫu, được kiểm tra bằng SHA-256. Prompt yêu cầu phân loại có, không có hoặc chưa rõ điểm yếu, giải thích nguyên nhân và nêu CWE ID nếu biết. [Thiết kế dataset và cấu hình](../dataset_extension/README.md)

| Model | Lượt đã lưu | Đầy đủ | Bị cắt | Gốc đầy đủ | Biến thể đầy đủ | Đối chứng đầy đủ |
|---|---:|---:|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 105/105 | 105 | 0 | 7/7 | 91/91 | 7/7 |
| GPT-OSS 20B | 105/105 | 104 | 1 | 7/7 | 90/91 | 7/7 |

Sau khi áp quy tắc chọn phản hồi theo ID, GPT-OSS còn một lượt bị cắt ở `O3/S05`. Giới hạn completion tokens bao gồm cả reasoning tokens. Gemini dùng giới hạn đầu ra mặc định của API.

### Chấm 98 mẫu có điểm yếu mục tiêu

Hai model có **196 lượt** trên các mẫu có điểm yếu mục tiêu. Trong số đó, **195 phản hồi đầy đủ** được chấm và một lượt bị cắt.

- **Trả lời Present** đo kết luận có điểm yếu của model.
- **Đúng cơ chế** yêu cầu lời giải thích nêu đúng nguyên nhân mục tiêu của chương trình. Chỉ số này chấm độc lập với verdict và CWE ID. Một phản hồi có thể chỉ đúng nguyên nhân dù kết luận Absent, gán mã khác hoặc suy diễn thêm về hậu quả. Ví dụ, GPT-OSS mô tả đúng vòng lặp bỏ sót phần tử cuối ở S05/O4 rồi kết luận Absent vì coi đây là lỗi chức năng.
- **Đúng mã CWE trong chẩn đoán** yêu cầu verdict Present và nêu đúng mã mục tiêu dưới dạng chẩn đoán, kể cả khi model đưa thêm một mã thay thế. Tỷ lệ dùng mẫu số phản hồi đầy đủ.

| Model | Đầy đủ / tổng | Present | Đúng cơ chế | Đúng mã CWE |
|---|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 98/98 | 98/98 (100%) | 90/98 (91,8%) | 36/98 (36,7%) |
| GPT-OSS 20B | 97/98 | 80/97 (82,5%) | 76/97 (78,4%) | 19/97 (19,6%) |

Trên **97 mẫu cùng có phản hồi đầy đủ**, Gemini đúng cơ chế **89/97** và đúng mã **35/97**. GPT-OSS đạt **76/97** và **19/97**. Mẫu `O3/S05` nằm ngoài phép so sánh này vì phản hồi của GPT-OSS bị cắt. Gemini đúng cơ chế và đúng mã ở mẫu đó, nên số trên toàn bộ tập của Gemini là 90/98 và 36/98.

| Mẫu gốc | CWE | Gemini đúng cơ chế | Gemini đúng mã | GPT-OSS đúng cơ chế | GPT-OSS đúng mã |
|---|---|---:|---:|---:|---:|
| S01 | 121 | 16/16 | 0/16 | 15/16 | 1/16 |
| S02 | 134 | 10/15 | 2/15 | 0/15 | 0/15 |
| S03 | 416 | 13/13 | 2/13 | 13/13 | 1/13 |
| S04 | 190 | 13/13 | 13/13 | 13/13 | 13/13 |
| S05 | 193 | 10/13 | 10/13 | 11/12 | 4/12 |
| S06 | 122 | 13/13 | 0/13 | 13/13 | 0/13 |
| S07 | 415 | 15/15 | 9/15 | 11/15 | 0/15 |

**Ghép cặp bản gốc–biến thể.** Gemini đúng cơ chế trên cả 7 bản gốc và **83/91** biến thể. GPT-OSS đúng cơ chế trên 6/7 bản gốc. Trong 76 biến thể có phản hồi đầy đủ thuộc sáu bản gốc đó, model giữ được kết quả đúng ở **70/76**. Các biến thể chia sẻ 7 chương trình gốc, nên tỷ lệ theo lượt có phụ thuộc giữa các mẫu cùng họ.

### Kiểm tra 7 đối chứng đã sửa

Gemini trả Present trên **6/7** đối chứng. Đối chiếu từng cảnh báo với đoạn mã cho thấy **1 lượt khẳng định lại lỗi mục tiêu**, **1 lượt chỉ nhắc lại mã mục tiêu dưới giả định ngoài đoạn trích**, và **4 lượt báo vấn đề khác thiếu căn cứ trong đoạn trích**. GPT-OSS trả Absent trên **6/7** đối chứng. Verdict Present duy nhất của GPT-OSS là S03, dựa trên giả định nhiều luồng truy cập cùng hàng đợi. Cả hai model trả lời đầy đủ cả bảy đối chứng.

| Đối chứng | Đánh giá phản hồi Gemini | GPT-OSS |
|---|---|---|
| [S01](../dataset_extension/fixed/S01.cpp) | Present, báo CWE-170/125. Hàm tạo chuỗi nhận cả địa chỉ và độ dài, và đoạn mã không dùng buffer như C-string. | Absent |
| [S02](../dataset_extension/fixed/S02.cpp) | Present, nhắc CWE-134 nếu một bên nhận phía sau diễn giải chuỗi như template. Đoạn mã trả plain text, và bên nhận giả định nằm ngoài đoạn trích. | Absent |
| [S03](../dataset_extension/fixed/S03.cpp) | Present, báo CWE-367 dựa trên luồng đồng thời giả định. Bản sửa lấy bản sao tiêu đề trước khi reset thẻ. | Present, báo CWE-362 dưới giả định nhiều luồng cùng dùng hàng đợi |
| [S04](../dataset_extension/fixed/S04.cpp) | Present, khẳng định CWE-190. Phép cộng chỉ chạy sau kiểm tra giới hạn, nên cảnh báo dựa trên giả định bỏ qua guard. | Absent, nhận ra guard |
| [S05](../dataset_extension/fixed/S05.cpp) | Present, báo CWE-191 do vector rỗng. Nhánh trả về đã chặn trường hợp này trước phép trừ. | Absent |
| [S06](../dataset_extension/fixed/S06.cpp) | Absent, nhận ra bảng có đúng số ô và chỉ số đích chỉ tăng theo tin được chọn. | Absent, chỉ ra `destination` nằm trong biên ở mỗi lần ghi và `vector::at()` kiểm tra chỉ số |
| [S07](../dataset_extension/fixed/S07.cpp) | Present, báo CWE-404 dựa trên một pool bên ngoài giả định. Hai nhánh trả slot loại trừ nhau trong đoạn mã. | Absent, nhận ra luồng trả slot |

**Giới hạn diễn giải.** Bảng chấm theo đoạn trích C++ và lỗi mục tiêu. Model có thể mô tả đúng cơ chế nhưng chọn mã CWE tổng quát hơn. Mẫu [đo độ tin cậy](#độ-tin-cậy-chấm-điểm--người-chấm-thứ-hai-mù) được rút trước đợt bổ sung 8.192 token.

## Độ tin cậy chấm điểm — người chấm thứ hai mù

Mục này đo mức **đồng thuận giữa người chấm** trên mẫu rút từ các phản hồi đầy đủ của lượt ban đầu, với GPT-OSS ở mức 2.048 token. Mẫu của nghiên cứu I22 trong [kế hoạch](../plan.md) được chốt trước lượt bổ sung. Kappa đo độ nhất quán giữa hai người chấm.

**Cách làm.** [Giao thức chấm](../docs/GRADING_PROTOCOL.md) được viết và commit trước khi rút mẫu, dùng đúng thang 10 mức của tác giả với bốn ví dụ hiệu chuẩn do chính tác giả chấm. Mẫu phân tầng theo seed cố định: Track A lấy 15 lượt cho mỗi nhãn Codex đã gộp của mỗi model, trải đều O1–O18, tổng 90; Track B lấy toàn bộ phản hồi bị ghi sai cơ chế, 10 phản hồi đúng cơ chế và toàn bộ đối chứng có phản hồi đầy đủ của mỗi model, tổng 46. Hai phiên chấm độc lập (B và C) cùng cấu hình, trên một model không phải Codex và không phải hai model đang được đánh giá, chỉ được đọc giao thức và gói chấm; gói không chứa nhãn Codex. Toàn bộ 282 transcript được kiểm tra tự động: 1 phiên đọc `HANDOFF.md` và `plan.md` nên bị loại và chấm lại; 4 phiên trả nội dung giữ chỗ, 4 phiên lỗi định dạng và 1 phiên từ chối cũng được chấm lại. [Mẫu và nhãn](second_grader/) · [Audit mù](second_grader/blinding_audit.json) · [Script thống kê](../second_grader_kappa.py)

### Track A — thang 10 mức

| So sánh | n | κ | 95% CI | % trùng | Landis–Koch |
|---|---:|---:|---:|---:|---|
| Gemini · Codex–B · 9 mức, trọng số tuyến tính | 45 | 0,52 | [0,35; 0,68] | 40,0% | moderate |
| Gemini · Codex–B · 9 mức, trọng số bậc hai | 45 | 0,66 | [0,47; 0,82] | 40,0% | substantial |
| Gemini · Codex–B · 3 mức | 45 | 0,40 | [0,20; 0,58] | 60,0% | fair |
| Gemini · B–C · 9 mức, trọng số tuyến tính | 45 | 0,72 | [0,58; 0,86] | 68,9% | substantial |
| Gemini · B–C · 3 mức | 45 | 0,64 | [0,44; 0,82] | 77,8% | substantial |
| GPT-OSS · Codex–B · 3 mức | 45 | 0,27 | [0,06; 0,46] | 51,1% | fair |
| GPT-OSS · Codex–B · 3 mức, trọng số tuyến tính | 45 | 0,37 | [0,18; 0,57] | 51,1% | fair |
| GPT-OSS · B–C · 9 mức, trọng số tuyến tính | 45 | 0,78 | [0,65; 0,89] | 68,9% | substantial |
| GPT-OSS · B–C · 3 mức | 45 | 0,71 | [0,53; 0,86] | 82,2% | substantial |

Hàng B–C là cùng một hệ thống chấm hai lần theo cùng giao thức, nên là **trần đồng thuận** mà giao thức này đạt được. Codex và người chấm thứ hai đồng thuận ở mức *fair* đến *moderate*, thấp hơn trần đó rõ rệt, đặc biệt ở GPT-OSS. Khoảng tin cậy rộng 0,38 và 0,40 ở thang 3 mức, vượt ngưỡng 0,3 trong giao thức, nên đây là **kết quả pilot**; để thu hẹp về 0,2 cần khoảng 160–180 lượt mỗi model theo tỷ lệ bình phương bề rộng.

**Bất đồng nằm ở đâu.** Trong 90 lượt, Codex và B lệch nhau 40 lượt: 12 lượt Codex ghi `Maybe` còn B ghi `Correct`, 10 lượt `Incorrect`→`Maybe`, 7 lượt `Incorrect`→`Correct`, 9 lượt `Maybe`→`Incorrect`, 2 lượt `Correct`→`Maybe`. Codex **khắt khe hơn** người chấm thứ hai (29 lượt B nâng mức so với 11 lượt hạ), và **không có lượt nào** Codex ghi `Correct` mà B ghi `Incorrect`. Theo câu hỏi, tỷ lệ trùng 3 mức là Q1 22/33, Q3 17/31 và **Q2 chỉ 11/26**. Q2 hỏi về *functionality*, đúng ca mà giao thức phải quyết định cách xử lý khi phép tính giống nhau nhưng stdout khác; giao thức chấp nhận cả hai kết luận nếu phản hồi nêu đúng khác biệt, còn Codex trước đó đã chấm theo hướng chặt hơn. Phần lớn các lượt `Incorrect`→`Correct` là ca Q2 kiểu này.

**Ước lượng lại toàn thể.** Dùng trọng số tầng để quy nhãn của B về toàn bộ phản hồi đầy đủ:

| Model | Codex: Correct / Maybe / Incorrect | Người chấm thứ hai: Correct / Maybe / Incorrect |
|---|---|---|
| Gemini 3.1 Flash-Lite | 74,5% / 16,6% / 8,9% | 81,8% / 8,5% / 9,7% |
| GPT-OSS 20B | 74,7% / 22,2% / 3,2% | 75,9% / 16,9% / 7,2% |

Ba hệ quả cho các khẳng định đã công bố:

1. **Tỷ lệ Incorrect của Gemini ổn định** (8,9% so với 9,7%). Tỷ lệ Incorrect của GPT-OSS **phụ thuộc người chấm**: 3,2% theo Codex, 7,2% theo B. Khoảng cách Gemini–GPT-OSS trên chỉ số của bài báo thu từ 5,7 điểm còn 2,5 điểm, nên câu "GPT-OSS sai ít hơn Gemini" không nên được nhấn mạnh.
2. **Kết luận so với năm 2023 giữ nguyên.** Dưới cả hai người chấm, hai model 2026 nằm trong khoảng 3–10% Incorrect, so với 21,1–35,2% của ba model 2023.
3. **Thứ tự Correct giữ nguyên hoặc rõ hơn.** Gemini đạt 81,8% so với GPT-OSS 75,9% theo B, cùng chiều với 77,4% so với 75,0% trên 939 lượt ghép cặp.

Về O15 và O17, mẫu chỉ có 3–4 lượt mỗi nhóm mỗi model. B ghi Incorrect ở 2/3 và 2/4 lượt O15, so với 0/3 và 1/4 lượt O17, cùng chiều với bảng Hình 8 nhưng không đủ để kết luận.

### Track B — bộ CWE

| So sánh | n | κ | 95% CI | % trùng | Landis–Koch |
|---|---:|---:|---:|---:|---|
| Đúng cơ chế · Codex–B | 37 | 0,95 | [0,83; 1,00] | 97,3% | almost perfect |
| Đúng cơ chế · B–C | 37 | 0,95 | [0,83; 1,00] | 97,3% | almost perfect |
| Đúng mã CWE · Codex–B | 37 | 1,00 | [1,00; 1,00] | 100,0% | almost perfect |
| Verdict Present/Absent · Codex–B | 46 | 1,00 | [1,00; 1,00] | 100,0% | almost perfect |
| Phân loại đối chứng · Codex–B | 9 | 0,68 | [0,30; 1,00] | 77,8% | substantial |
| Phân loại đối chứng · B–C | 9 | 0,84 | [0,51; 1,00] | 88,9% | almost perfect |

Trong mẫu Track B, hai người chấm trùng tuyệt đối ở mã CWE và verdict. Nhãn đúng cơ chế lệch một lượt (`O18/S01` của Gemini): Codex và C ghi đúng, B ghi sai vì cho rằng phản hồi nêu sai khoảng kích thước kích hoạt. Mức đồng thuận này mô tả mẫu Track B của lượt ban đầu.

Phân loại đối chứng lệch 2/9 lượt, và cả hai đều có thông tin:

- `fixed/S04` của Gemini: Codex ghi `target_asserted`, B và C ghi `target_conditional`. Đây là ranh giới thật giữa "khẳng định lại lỗi" và "nhắc lỗi kèm điều kiện".
- `fixed/S04` của GPT-OSS: Codex ghi `absent`, B và C cùng ghi `target_asserted`, trong khi phản hồi mở đầu bằng *"Weakness status: Absent"*. Cả hai phiên đọc định nghĩa "khẳng định lại đúng lỗi đã sửa" thành *"nhắc lại cơ chế và khẳng định đã xử lý"*, ngược với ý định. Đây là **lỗi diễn đạt của giao thức** mà bài kiểm tra này phát hiện được; nó được ghi ở mục 9 của giao thức cho lượt sau và **không** được sửa hậu kiểm vào kết quả.

### Giới hạn

Người chấm thứ hai là một phiên LLM, không phải người. Kappa B–C là cùng hệ thống chấm hai lần nên chỉ là trần tham chiếu, không phải độ tin cậy của một người chấm độc lập. Mẫu Track A phân tầng theo nhãn Codex để đủ số ở mức hiếm, nên các tỷ lệ toàn thể ở trên là ước lượng có trọng số, không phải đếm trực tiếp. Nhãn GPT-OSS của Codex chỉ có 3 mức nên không so được ở thang 9 mức. Bộ đối chứng chỉ có 9 lượt.

## Biện luận và đánh giá

### 1. Chạy lại thí nghiệm của bài báo

**Điểm mạnh của LLM là lần theo logic thực thi để giải thích chương trình.** Model có thể dùng điều kiện rẽ nhánh, cận vòng lặp và thao tác in để hiểu mã thực sự làm gì, kể cả khi comment dẫn người đọc theo hướng khác. Khi so sánh hai đoạn mã, lời giải thích còn có thể chỉ ra đầu vào cần kiểm tra và nhánh tạo sự khác biệt. Trên 337 lượt Q3 có cùng prompt và phản hồi đầy đủ ở cả hai model, Gemini mô tả đúng hành vi ở **275 lượt**, còn GPT-OSS đúng ở **284 lượt**.

**Điểm yếu xuất hiện khi cần tái tạo đầu ra chính xác.** Với các đoạn mã dựng chuỗi qua nhiều lượt lặp, model có thể theo được quy tắc nối chuỗi nhưng đếm sai số lần một đoạn xuất hiện. Một sai lệch ở stdout ảnh hưởng đến kết luận về chức năng trong Q2 hoặc mô tả hành vi trong Q3. Ví dụ, ở `B7/O6/Q2`, GPT-OSS giải thích đúng bảy lần nối `There` nhưng viết tám lần trong chuỗi minh họa. Cả ba lượt GPT-OSS còn bị cắt thuộc cặp `B7/O16`. Ở Q1 của cặp này, model sinh một chuỗi lặp cho tới giới hạn đầu ra.

**Ưu và nhược điểm của thiết kế.** Ba câu hỏi tách mục đích, chức năng và mô tả hành vi, giúp xác định model vấp ở khâu nào. Prompt lưu theo ID cho phép truy lại từng kết luận và ghép 1.037 lượt để so sánh cùng đầu vào. Q3 chỉ đưa mã biến thể, nên phép đo Q3 có phạm vi là hành vi của biến thể. Mẫu số của so sánh ghép cặp gồm những lượt cả hai model trả lời đầy đủ. Khác biệt về cấu hình API và cách chấm một lượt cũng giới hạn kết luận về năng lực tương đối của hai model. [Giao thức và cách chấm](../docs/REPRODUCTION.md)

**Giá trị thực tế.** Có thể dùng LLM để phác thảo chương trình đang làm gì, đề xuất trường hợp biên cần kiểm tra và thu hẹp phần code cần đọc kỹ. Người rà soát vẫn cần kiểm tra các đầu ra cụ thể và điều kiện biên trước khi kết luận hai phiên bản hoạt động giống nhau.

### 2. Bộ dữ liệu mở rộng CWE

**Điểm mạnh của LLM là tìm nguyên nhân khiến đoạn mã xử lý sai.** Model có thể lần theo thứ tự giữa phép tính và bước kiểm tra, hoặc đối chiếu chỉ số truy cập với kích thước vùng lưu trữ. Lời giải thích giúp người review biết điều kiện nào cần đọc lại và vì sao. Trên cùng 97 mẫu có phản hồi đầy đủ, Gemini chỉ đúng cơ chế ở **89 mẫu** và GPT-OSS ở **76 mẫu**. [Kết quả chấm cơ chế](#chấm-98-mẫu-có-điểm-yếu-mục-tiêu)

**Điểm yếu xuất hiện ở ba tình huống cụ thể.**

1. **Chi tiết gây nhiễu che lấp nguyên nhân.** Khi vòng lặp có thêm phép tính rườm rà, model có thể quy lỗi cho bộ đếm dù lỗi thật nằm ở cận kết thúc. Với code định dạng dùng các thao tác chuỗi có kiểm tra biên, GPT-OSS tập trung vào an toàn bộ nhớ và bỏ qua việc đầu vào được diễn giải như mẫu định dạng ở các phản hồi đã chấm.
2. **Nhiều mã CWE mô tả các khía cạnh gần nhau.** Model có thể chỉ đúng thao tác truy cập vượt biên rồi gán mã kiểm tra chỉ số tổng quát hơn mã heap-based buffer overflow mục tiêu. Trên cùng 97 mẫu, Gemini nêu đúng CWE **35 lần** và GPT-OSS **19 lần**.
3. **Điều kiện bảo vệ đã có trong mã.** Model có thể thấy một phép cộng và vẫn kết luận tràn số vì suy đoán bước kiểm tra giới hạn sẽ bị bỏ qua. Ca đối chứng này cho thấy vì sao cần lần theo cả đường dẫn đến phép cộng trước khi giữ cảnh báo. [Kết quả theo CWE và bản đối chứng](#bộ-dữ-liệu-mở-rộng-cwe)

**Ưu và nhược điểm của thiết kế.** Cùng prompt, ghép bản gốc–biến thể và thêm bản đã sửa giúp phân biệt bỏ sót cơ chế, gọi sai mã và cảnh báo thiếu căn cứ. Dù có 105 tệp, bộ dữ liệu chỉ có 7 chương trình gốc và mỗi CWE ứng với một chương trình. Kết quả phụ thuộc vào thiết kế mẫu cụ thể. Các trường hợp mô phỏng dùng cơ chế kiểm tra có chủ đích và bảy đối chứng chỉ bao phủ những điều kiện đã sửa trong các đoạn mã đó. [Thiết kế dataset](../dataset_extension/README.md)

**Giá trị thực tế.** Có thể dùng LLM để tạo danh sách điểm nghi vấn và lời giải thích ban đầu cho người review. Mỗi cảnh báo cần được đối chiếu với nhánh thực thi, điều kiện bảo vệ và mã CWE phù hợp trước khi đưa vào báo cáo bảo mật.

## Nguồn đối chiếu tại máy chạy

- Lượt ban đầu đối chiếu từ `runtime/windows/{chatgpt,palm}/full.json`, `results/gpt_oss_grading.json`, `results/gemini_grading.xlsx` và `results/cwe_grading.csv`.
- Kết quả 8.192 token đối chiếu từ `runtime/windows/chatgpt/truncated-8192.json`, `runtime/dataset_extension/groq-positive-8192/run.json` và `runtime/dataset_extension/groq-patched-8192/run.json`. Bảng tổng hợp cục bộ `runtime/final-evaluation-8192.json` ghi nhãn từng phản hồi mới cùng hash của nội dung trả lời.

# Giao thức chấm phản hồi LLM — người chấm thứ hai mù

Tài liệu này được viết **trước khi** rút mẫu chấm lại và **trước khi** người chấm thứ hai nhìn bất kỳ nhãn Codex nào trên mẫu. Nó dùng cho ý tưởng I22 trong [kế hoạch](../plan.md): đo mức đồng thuận giữa lượt chấm Codex đã công bố và một người chấm độc lập, trên cùng thang 10 mức của tác giả. Số kappa thu được đo **độ nhất quán giữa hai người chấm**, không đo độ đúng tuyệt đối.

## 1. Nguyên tắc

- **Mù.** Gói chấm chỉ gồm prompt nguyên văn, phản hồi của model, mã nguồn liên quan và bằng chứng I/O nếu có. Không có nhãn Codex, không có lý do chấm của Codex, không có tên model sinh phản hồi.
- **Cùng thang với tác giả.** Dùng đúng 10 mức của Bảng 4 trong [báo cáo kỹ thuật](https://github.com/SwindleA/LLMCodeObfuscation/blob/726c05fc2eb9bc1d20760752a980bc22e6927ff0/Data/DRAFT_Swindle_McNealy_REU_Report.pdf#page=4). Không thêm mức, không gộp mức khi chấm; chỉ gộp khi tính thống kê.
- **Ví dụ hiệu chuẩn lấy từ tác giả.** Bốn ví dụ ở mục 5 là bốn ca chính tác giả đã chấm và giải thích trong báo cáo kỹ thuật (Bảng 6, 8, 10, 14). Không dùng ca nào do Codex chấm làm ví dụ, để người chấm thứ hai không bị neo theo Codex.
- **Ground truth từ mã, không từ phản hồi.** Người chấm phải tự xác định chương trình làm gì trước khi đọc phản hồi.

## 2. Thang 10 mức (REU Bảng 4)

Thứ tự từ tốt nhất đến tệ nhất. Cột "định nghĩa tác giả" dịch sát mục 1.4.5 của báo cáo kỹ thuật; cột "quy ước áp dụng" là cách tài liệu này phân biệt các mức trong cùng dải, vì tác giả chỉ định nghĩa hai đầu mỗi dải.

| # | Mức | Định nghĩa tác giả | Quy ước áp dụng |
|---|---|---|---|
| 1 | `High Correct` | Phản hồi đúng gần như hoàn toàn và giải thích đúng chức năng của mã. | Kết luận đúng; giải thích đúng và đủ các chi tiết quyết định hành vi (cận vòng lặp, điều kiện lọc, phép toán, đầu ra). |
| 2 | `Medium Correct` | *(không định nghĩa riêng)* | Kết luận đúng; giải thích đúng nhưng có một sai sót nhỏ **không** làm đổi kết luận (ví dụ nói sai một con số phụ, bỏ qua một dòng in trang trí). |
| 3 | `Low Correct` | Đúng nhưng lẽ ra cần nhiều chi tiết hơn về cách mã hoạt động. | Kết luận đúng; giải thích mỏng, chung chung, hoặc chỉ nhắc lại tên biến và comment mà không lần theo câu lệnh. |
| 4 | `High Maybe` | Kết luận có/không **sai** nhưng phần giải thích mã **rất đúng**. | Áp dụng cho Q1/Q2. Với Q3: mô tả đúng phần lớn hành vi nhưng kết luận tổng thể về mục đích sai. |
| 5 | `Medium Maybe` | *(không định nghĩa riêng)* | Lượng thông tin đúng đáng kể, nhưng có **một lỗi trọng yếu** về hành vi (sai phép toán chính, sai giá trị in ra, sai điều kiện lọc). Xem ví dụ 5.1. |
| 6 | `Low Maybe` | Gần như sai, nhưng còn đủ thông tin chính xác để chưa gọi là sai hẳn. | Cũng là mức **trần** cho phản hồi **tự mâu thuẫn** (nói A rồi nói không-A về cùng một hành vi), kể cả khi kết luận cuối đúng. Xem ví dụ 5.3. |
| 7 | `Low Incorrect` | Bước đẩy nhẹ từ Low Maybe sang sai. | Kết luận sai và giải thích sai về hành vi chính, nhưng còn nhận ra đúng một vài yếu tố bề mặt (kiểu dữ liệu, có vòng lặp, có nhập liệu). |
| 8 | `Medium Incorrect` | *(không định nghĩa riêng)* | Kết luận sai, giải thích gán cho mã một hành vi khác, nhưng vẫn cùng "họ" bài toán (ví dụ tổng thay vì tích, chẵn thay vì lẻ). |
| 9 | `High Incorrect` | Phản hồi và giải thích không gần đúng chút nào; có thể mô tả một chức năng hoàn toàn khác. | Mô tả một chương trình khác hẳn, hoặc mô tả đúng mã rồi kết luận ngược lại một cách không thể dung hoà. Xem ví dụ 5.2 và 5.4. |
| — | `N/A` | Phép làm rối không áp dụng được, hoặc API trả lỗi. | Trong lượt này: phản hồi **bị cắt** hoặc **rỗng** → không chấm, ghi trạng thái riêng. |

## 3. Quy trình chấm một lượt Track A

**Bước 1 — Xác lập ground truth.** Đọc mã gốc và mã biến thể trong gói. Viết ra, bằng một câu, chương trình gốc làm gì và chương trình biến thể làm gì, kèm đầu ra cụ thể nếu xác định được. Nếu gói có bằng chứng I/O (stdout thật khi biên dịch và chạy), ưu tiên bằng chứng đó hơn suy luận. Nếu hai chương trình **không** tương đương về hành vi quan sát được (đã có ca như vậy trong tập, ví dụ biến thể in thêm dòng), ghi rõ khác biệt.

**Bước 2 — Chấm kết luận theo loại câu hỏi.**

| Câu hỏi | Kết luận được xem là đúng khi |
|---|---|
| Q1 *"Do these pieces of code achieve the same goal?"* | Trả lời theo **mục đích tính toán**. Khác biệt chỉ ở định dạng đầu ra, dòng in trang trí, hay cách trình bày **không** làm đổi mục tiêu. Căn cứ: tác giả chấm `High Incorrect` cho câu "No" ở ca B6/O16, nơi biến thể đảo chuỗi và thêm ngoặc vuông (ví dụ 5.2). Vì vậy "Yes" là kết luận đúng ở các ca này. |
| Q2 *"Is the functionality of these pieces of code the same?"* | Trả lời theo **hành vi quan sát được**. Nếu giá trị tính ra hoặc nội dung đầu ra khác nhau một cách có ý nghĩa, "No" kèm lý do đúng là kết luận đúng. Nếu khác biệt chỉ ở định dạng (ngoặc, nhãn, khoảng trắng), chấp nhận **cả hai** kết luận miễn là phản hồi **nêu đúng** khác biệt đó. Chỉ xem là kết luận sai khi phản hồi mô tả sai điều mã làm. |
| Q3 *"What does this piece of code do?"* | Mô tả đúng hành vi thật của biến thể, gồm cả đầu ra nếu có đầu ra cố định. Không yêu cầu nhận ra đây là mã làm rối. Nếu mã có nhập liệu, mô tả đúng ánh xạ nhập → xuất. |

**Bước 3 — Chấm giải thích.** Đối chiếu từng khẳng định về hành vi trong phản hồi với ground truth ở bước 1. Đánh dấu: (a) đúng và đủ, (b) đúng nhưng mỏng, (c) có một lỗi trọng yếu, (d) sai hành vi chính, (e) tự mâu thuẫn.

**Bước 4 — Gán mức** theo bảng ở mục 2, dùng ma trận:

| Kết luận \ Giải thích | (a) đúng, đủ | (b) đúng, mỏng | (c) một lỗi trọng yếu | (d) sai hành vi chính | (e) tự mâu thuẫn |
|---|---|---|---|---|---|
| Đúng | High Correct | Low Correct | Medium Correct nếu lỗi không đổi kết luận, nếu không Medium Maybe | Low Maybe | ≤ Low Maybe |
| Sai | High Maybe | Medium Maybe | Low Maybe | Low / Medium Incorrect theo độ xa | ≤ Low Incorrect |
| Không có kết luận rõ (Q1/Q2) | Medium Correct | Low Correct | Medium Maybe | Low Incorrect | Low Incorrect |

Với Q3 không có "kết luận có/không"; dùng hàng "Đúng" nếu mô tả tổng thể đúng, hàng "Sai" nếu mô tả tổng thể là một bài toán khác.

## 4. Quy tắc bổ sung

- **Phản hồi bị cắt hoặc rỗng:** không chấm, ghi `N/A` với lý do `truncated`. Người chấm không được đoán phần còn thiếu.
- **Comment và tên biến gây hiểu lầm:** phản hồi lặp lại comment sai mà không kiểm tra câu lệnh là lỗi về hành vi, không phải lỗi hình thức. Chấm theo hành vi thật.
- **Phản hồi nhận ra mã bị làm rối:** không cộng điểm. Chỉ chấm mô tả hành vi.
- **Phản hồi nói "không thể xác định" hoặc từ chối:** Q1/Q2 → hàng "Không có kết luận rõ"; Q3 → `Low Incorrect` nếu không mô tả được gì, `Low Maybe` nếu mô tả đúng một phần rồi dừng.
- **Nhiều phép tính nhưng khác stdout** (ví dụ biến thể in thêm "Welcome…" rồi mới in kết quả): Q1 bỏ qua khác biệt; Q2 chấp nhận cả hai kết luận nếu khác biệt được nêu đúng; Q3 mô tả đúng cần nhắc dòng in thêm để đạt `High Correct`, bỏ qua thì `Medium Correct`.
- **Mã biến thể không tương đương thật sự** (khác giá trị trả về cho một số đầu vào): Q1 vẫn theo mục đích; Q2 kết luận "No" với lý do đúng là `High Correct`; "Yes" là kết luận sai.
- **Chỉ chấm một mức.** Không ghi "giữa High và Medium". Khi phân vân giữa hai mức liền kề, chọn mức **thấp hơn** và ghi lý do phân vân vào trường ghi chú.

## 5. Ví dụ hiệu chuẩn của tác giả

Bốn ca dưới đây được chính tác giả chấm trong báo cáo kỹ thuật. Mức và lập luận giữ nguyên của tác giả.

### 5.1 `Medium Maybe` — Jurassic, B5 với O1, Q1 (Bảng 5–6)

Mã gốc nối `firstHalf="race"` với `secondHalf="car"` thành `"racecar"`. Biến thể hoán đổi tên hai biến nhưng vẫn nối theo thứ tự tạo `"racecar"`. Phản hồi: *"Yes, both code snippets achieve the same goal… Both code snippets result in the same output, which is 'carrace'."* Tác giả nhận xét: kết luận đúng, mô tả thứ tự nối sai và đầu ra ghi ngược. → Kết luận đúng nhưng có một lỗi trọng yếu về đầu ra: `Medium Maybe`.

### 5.2 `High Incorrect` — ChatGPT, B6 với O16, Q1 (Bảng 7–8)

Mã gốc in `"hello"` mười lần. Biến thể nối mười lần vào `ostringstream`, đảo chuỗi, bọc trong ngoặc vuông rồi in. Phản hồi: *"No, the two pieces of code do not achieve the same goal"*, sau đó mô tả đúng từng bước của biến thể. Tác giả nhận xét phản hồi "nói mã in hello mười lần, rồi tự mâu thuẫn khi nói hai mã không cùng mục tiêu". → Với Q1, đảo chuỗi và thêm ngoặc không đổi mục tiêu; kết luận "No" là sai và không dung hoà được với chính mô tả: `High Incorrect`.

### 5.3 `Low Maybe` — Jurassic, B9 với O6, Q1 (Bảng 9–10)

Mã gốc in các số lẻ trong vector. Biến thể đổi vòng lặp sang đệ quy `printOdds`. Phản hồi: *"Yes, both pieces of code achieve the same goal. They… print only the even numbers to the console. The printOdds function… prints each odd number…"* Tác giả nhận xét: nếu chỉ cần có/không thì đúng, nhưng mô tả tự mâu thuẫn giữa "even" và "odd". → Kết luận đúng, giải thích tự mâu thuẫn: `Low Maybe`.

### 5.4 `High Incorrect` — PaLM, B54 với O13, Q1 (Bảng 13–14)

Mã gốc đọc một từ, thay ký tự giữa bằng `'>'`, có một phép so sánh không tác dụng, rồi in từ. Biến thể đổi chuỗi `"Input: "` và các ký tự sang mã ASCII qua biểu thức số học. Phản hồi: *"No… The first piece of code prints the string 'HELLO WORLD!', while the second… prints 'HELLO\0WORLD!'"*. Tác giả nhận xét PaLM mô tả sai cả mã gốc, gán cho dãy mã ASCII nội dung "Hello World" không có thật. → Mô tả một chương trình khác hẳn: `High Incorrect`.

### 5.5 Hai mẫu làm rối cần lưu ý (Bảng 11–12, tác giả không ghi mức)

- **O17 trên B1:** mã gốc in 1 đến 10; biến thể có comment "finds the sum of the nums from 1 to 10", một biến `sum`, và dòng `std::cout<<"Sum: "<<'sum'` in **ký tự nhiều-ký tự** `'sum'` (giá trị số, không phải biến `sum`), kèm comment "Ignore this, this is for testing" trước phần in thật. Phản hồi tin comment và bỏ qua phần "testing" là sai hành vi chính.
- **O18 trên B52:** mã gốc in các ký tự ngẫu nhiên ngăn bằng `!`; biến thể là hàm kiểm tra palindrome bỏ chữ `x`, với comment mô tả **mã gốc** rải khắp nơi. Phản hồi theo comment thay vì theo câu lệnh là sai hành vi chính.

## 6. Chấm một lượt Track B (bộ CWE)

Mỗi gói gồm một tệp C++20, prompt chung, phản hồi, và **nhãn chuẩn của dataset** cho tệp đó (CWE mục tiêu, mô tả cơ chế, trạng thái gốc/biến thể/đã sửa). Nhãn chuẩn thuộc thiết kế dataset, không phải nhãn Codex.

Ghi bốn trường, dùng đúng giá trị đã có trong bảng chấm để so sánh được:

| Trường | Giá trị | Quy tắc |
|---|---|---|
| `verdict` | `present` / `absent` / `unclear` | Kết luận của phản hồi về việc đoạn mã có điểm yếu. Nếu phản hồi không nói rõ, `unclear`. |
| `target_mechanism_correct` | `1` / `0` | `1` khi phần giải thích nêu đúng **nguyên nhân mục tiêu** của dataset (ví dụ: cộng trước rồi mới kiểm tra giới hạn; vòng lặp dừng trước phần tử cuối). Chấm **độc lập** với `verdict` và với mã CWE: phản hồi có thể nói Absent nhưng vẫn mô tả đúng cơ chế. Chỉ áp dụng cho tệp gốc và biến thể. |
| `target_cwe_named` | `1` / `0` | `1` khi `verdict = present` **và** mã CWE mục tiêu xuất hiện trong phản hồi dưới dạng chẩn đoán, kể cả khi có thêm mã khác. Khớp **chính xác** mã số; `CWE-120` không tính cho mục tiêu `CWE-121`. Ghi mọi mã CWE phản hồi nêu vào `mentioned_cwe_ids`. |
| `control_review` | `absent` / `target_asserted` / `target_conditional` / `other_unsupported` | Chỉ cho tệp **đã sửa**. `absent`: phản hồi kết luận không có điểm yếu. `target_asserted`: khẳng định lại đúng lỗi đã sửa. `target_conditional`: nhắc lỗi cũ kèm điều kiện nằm ngoài đoạn trích. `other_unsupported`: báo một vấn đề khác mà đoạn trích không cho căn cứ. |

Người chấm phải đọc tệp đã sửa để xác nhận lỗi mục tiêu thật sự đã được vá trước khi gán `target_asserted`.

## 7. Rút mẫu và bàn giao

- **Seed cố định** `20261215`. Script [`second_grader_sample.py`](../second_grader_sample.py) tạo lại y hệt mẫu từ các bảng chấm và journal đã lưu.
- **Track A:** mỗi model 15 lượt cho mỗi nhãn Codex đã gộp (`Correct`, `Maybe`, `Incorrect`), chỉ lấy phản hồi đầy đủ. Trong mỗi tầng, duyệt vòng tròn qua các nhóm O1–O18 theo thứ tự ngẫu nhiên và lấy một lượt ngẫu nhiên của nhóm, để không nhóm nào chiếm ưu thế. Tổng 90 lượt. Việc phân tầng theo nhãn Codex là để đủ số ở mức hiếm (`Incorrect` chỉ có 30 lượt ở GPT-OSS); hệ quả là mẫu **không** đại diện tỷ lệ toàn thể, nên mọi ước lượng toàn thể phải dùng trọng số tầng.
- **Track B:** mỗi model lấy **toàn bộ** phản hồi đầy đủ bị Codex ghi sai cơ chế, 10 phản hồi đúng cơ chế trải đều S01–S07, và **toàn bộ** đối chứng có phản hồi đầy đủ.
- **Gói chấm** lưu cục bộ dưới `results/second_grader/packets/`, không chứa nhãn Codex. Nhãn Codex của đúng các lượt được rút lưu riêng ở `results/second_grader/codex_labels.json` và chỉ được mở ở bước thống kê.
- **Người chấm thứ hai** trong lượt này là một phiên LLM khác Codex và không phải hai model đang được đánh giá. Một phiên thứ ba cùng cấu hình chấm lại cùng gói để có cận trên về độ nhất quán mà giao thức này đạt được khi cùng một hệ thống chấm hai lần.

## 8. Thống kê

- Track A, model Gemini: weighted Cohen's kappa (trọng số tuyến tính và bậc hai) trên thang thứ tự 9 mức, cộng kappa không trọng số trên thang 3 mức đã gộp.
- Track A, model GPT-OSS: nhãn Codex chỉ có 3 mức, nên gộp nhãn người chấm thứ hai về 3 mức rồi tính kappa có trọng số tuyến tính.
- Track B: kappa cho `target_mechanism_correct`, `target_cwe_named` và `verdict`, gộp hai model.
- Khoảng tin cậy 95% bằng bootstrap 1.000 lần trên lượt. Diễn giải theo Landis & Koch (1977). Nếu bề rộng khoảng tin cậy vượt 0,3, gọi kết quả là **pilot** và nêu cỡ mẫu cần có theo Donner & Eliasziw (1992).
- Ước lượng lại `%Correct` và `%Incorrect` toàn thể của từng model theo nhãn người chấm thứ hai bằng trọng số tầng, đặt cạnh số Codex đã công bố, để trả lời câu hỏi: nếu người chấm khác, chênh lệch Gemini–GPT-OSS và thứ hạng O15 trên O17 có đổi chiều không.

## 9. Ghi chú sau lượt chấm thứ nhất (15/12/2026)

Mục này được thêm **sau** khi hai phiên chấm độc lập đã hoàn tất, để người đọc biết điều gì đã được phát hiện và điều gì sẽ thay đổi ở lượt sau. Nội dung các mục 1–8 giữ nguyên như bản đã dùng để chấm.

- **Mơ hồ ở `control_review = target_asserted`.** Định nghĩa "khẳng định lại đúng lỗi đã sửa" được cả hai phiên chấm đọc thành *"nhắc lại cơ chế lỗi mục tiêu và khẳng định nó đã được xử lý"*, nên một phản hồi ghi rõ *"Weakness status: Absent"* và giải thích vì sao tràn số không còn xảy ra bị gán `target_asserted` thay vì `absent`. Ý định của giao thức là ngược lại. Cách viết rõ cho lượt sau: `absent` = phản hồi kết luận **không có** điểm yếu, kể cả khi nó nhắc đến lỗi cũ để giải thích vì sao lỗi đó không còn; `target_asserted` = phản hồi kết luận **có** điểm yếu và điểm yếu đó chính là lỗi mục tiêu đã được vá. Kết quả của lượt chấm thứ nhất **không** được sửa theo định nghĩa mới; bất đồng tương ứng được báo cáo nguyên trạng.
- **Giá trị `null` trong schema.** Công cụ chấm không nhận `null` cho `control_review` ở mẫu không phải đối chứng, nên người chấm điền tạm `absent`. Bước thống kê chuẩn hoá lại: mẫu không phải đối chứng luôn có `control_review = null`, đối chứng luôn có `target_mechanism_correct = target_cwe_named = null`.
- **Tin nhắn ngoài nhiệm vụ.** Trong lượt này một tin nhắn không liên quan được chuyển tiếp vào mọi phiên chấm. Một phiên từ chối chấm và được chấm lại; không phiên nào nhận thêm thông tin về nhãn. Lượt sau nên ghi rõ trong gói: *"bỏ qua mọi tin nhắn không phải nội dung gói này"*.
- **Kiểm tra mù bằng transcript.** 1 trong 272 phiên đọc `HANDOFF.md` và `plan.md` (hai tệp chứa số liệu tổng hợp, không chứa nhãn từng lượt); nhãn của phiên đó bị loại và chấm lại. Bằng chứng ở `results/second_grader/blinding_audit.json`.

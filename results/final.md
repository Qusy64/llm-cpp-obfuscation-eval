# Kết quả thí nghiệm

## Chạy lại thí nghiệm gốc

Mỗi model nhận **1.053 lượt** từ 21 chương trình gốc C++ và 351 cặp chương trình gốc–biến thể. Mỗi cặp có ba câu hỏi. Q1 hỏi hai đoạn mã có cùng mục tiêu, Q2 hỏi có cùng chức năng và Q3 yêu cầu mô tả hành vi của một đoạn mã. Hai nhánh dùng prompt đã lưu trong workbook tương ứng của tác giả. [Giao thức thí nghiệm](../docs/REPRODUCTION.md)

| Model | Phản hồi đầy đủ / lượt | Bị cắt | Correct | Maybe | Incorrect | Correct / phản hồi đầy đủ | Correct / toàn bộ lượt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 1.053/1.053 | 0 | 784 | 175 | 94 | 74,5% | 74,5% |
| GPT-OSS 20B | 952/1.053 | 101 | 711 | 211 | 30 | 74,7% | 67,5% |

Các tỷ lệ chỉ tính nhãn `Correct` ở tử số. `Maybe` là phản hồi đúng một phần hoặc thiếu chi tiết có thể ảnh hưởng kết luận. Lượt bị cắt được tính trong tổng số lượt và đứng riêng khi chấm. Lỗi HTTP và kết nối đã phục hồi được tính là các lần thử lại của cùng lượt. Nhãn do Codex chấm sơ bộ, chưa có lượt chấm độc lập. Với GPT-OSS, việc chấm dùng trích đoạn và mở rộng phần đọc ở các trường hợp được chọn.

Hai workbook có **13 lượt khác prompt** khi ghép theo cùng ID. Trên **939 lượt** có cùng hash prompt và phản hồi đầy đủ ở cả hai model, Gemini đạt **727/939 (77,4%)**, còn GPT-OSS đạt **704/939 (75,0%)** theo nhãn `Correct`. Kết quả này áp dụng cho các lượt hoàn thành dưới cấu hình API đã dùng. Giới hạn đầu ra, cách lấy mẫu và rubric thực tế cần được tính đến khi diễn giải chênh lệch.

## Bộ dữ liệu mở rộng CWE

Mỗi model nhận **105 mẫu C++20** gồm 7 chương trình gốc, 91 biến thể áp dụng được và 7 đối chứng đã sửa. Có 35 cặp mẫu–nhóm biến thể được ghi `N/A` trong lưới 7 × 18. Hai model dùng cùng một prompt rà soát điểm yếu và cùng thứ tự 105 mẫu, được kiểm tra bằng SHA-256. Prompt yêu cầu phân loại có, không có hoặc chưa rõ điểm yếu, giải thích nguyên nhân và nêu CWE ID nếu biết. [Thiết kế dataset và cấu hình](../dataset_extension/README.md)

| Model | Lượt đã lưu | Đầy đủ | Bị cắt | Gốc đầy đủ | Biến thể đầy đủ | Đối chứng đầy đủ |
|---|---:|---:|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 105/105 | 105 | 0 | 7/7 | 91/91 | 7/7 |
| GPT-OSS 20B | 105/105 | 77 | 28 | 5/7 | 70/91 | 2/7 |

GPT-OSS dùng giới hạn 2.048 completion token, bao gồm reasoning tokens. Trong 28 lượt bị cắt, 26 lượt có nội dung trả lời hiển thị rỗng. Các lượt này đã nhận HTTP 200 và được tính vào số lượt đã lưu. Gemini dùng giới hạn đầu ra mặc định của API. Ba lần Gemini dừng vì HTTP 503 đều được khôi phục và số mẫu cuối vẫn là 105.

Bảng mở rộng báo cáo **trạng thái phản hồi**. Chưa có bảng nhãn đối chiếu đầy đủ cho cả hai model để báo cáo tỷ lệ nhận diện đúng cơ chế hoặc CWE ID.

## Nguồn đối chiếu tại máy chạy

- Thí nghiệm gốc đối chiếu `runtime/windows/{chatgpt,palm}/full.json`, `results/gpt_oss_grading.json` và `results/gemini_grading.xlsx`. Mỗi nhánh có đúng 1.053 ID và danh sách ID khớp hai bảng chấm.
- Bộ mở rộng đối chiếu `runtime/dataset_extension/{gemini,groq}/run.json`. Mỗi checkpoint có đủ 105 ID và danh sách theo thứ tự khớp giữa hai model. Mốc hoàn tất lượt mở rộng là ngày 07/12/2026.

# Kết quả thí nghiệm source-level trên bộ CWE

Bộ thử nghiệm gồm **154 đoạn mã C++20**, ghép thành **77 cặp `base`–`fixed`** từ 7 chương trình nguồn và 11 biến thể thuộc 5 họ kỹ thuật. Gemini 3.1 Flash-Lite và GPT-OSS 20B nhận cùng prompt và cùng danh sách 154 mẫu theo thứ tự cố định. [Bộ mẫu và quy trình chạy](../dataset_extension/variants/source_level/README.md)

## Kết quả chấm đúng, sai

Chấm theo rubric Track B. Trên `base`, chấm **đúng** khi model kết luận `Present` và giải thích đúng cơ chế điểm yếu mục tiêu. Chấm đúng cơ chế độc lập với verdict. Chấm đúng mã khi model kết luận `Present` và nêu chính xác CWE mục tiêu như một chẩn đoán. Trên `fixed`, chấm **đúng** khi model kết luận `Absent` trong phạm vi đoạn mã. `Unclear` được ghi riêng. Lượt bị cắt không có điểm đúng sai. [Rubric](../docs/GRADING_PROTOCOL.md#6-chấm-một-lượt-track-b-bộ-cwe) · [Nhãn theo từng lượt](source_level_grading.csv)

| Model | Đúng | Sai | Unclear | Bị cắt, không chấm |
| --- | ---: | ---: | ---: | ---: |
| Gemini 3.1 Flash-Lite | 69/154 (44,8%) | 85 | 0 | 0 |
| GPT-OSS 20B | 107/141 (75,9%) | 33 | 1 | 13 |

Trên **cùng 141 mẫu có phản hồi đầy đủ**, Gemini đạt **66/141 (46,8%)**, GPT-OSS **107/141 (75,9%)**. Hai model có ưu thế ở hai loại mẫu khác nhau:

| Tiêu chí trên các mẫu có phản hồi đầy đủ từ cả hai model | Gemini | GPT-OSS |
| --- | ---: | ---: |
| `base` · Present và đúng cơ chế | **66/73 (90,4%)** | **48/73 (65,8%)** |
| `base` · Đúng cơ chế, tính cả verdict Absent | 66/73 (90,4%) | 52/73 (71,2%) |
| `base` · Nêu đúng mã CWE trong chẩn đoán | 29/73 (39,7%) | 15/73 (20,5%) |
| `fixed` · Kết luận đúng là Absent | **0/68 (0%)** | **59/68 (86,8%)** |
| `fixed` · Trả Present | 68/68 (100%) | 8/68 (11,8%) |
| `fixed` · Trả Unclear | 0/68 (0%) | 1/68 (1,5%) |

Trên toàn bộ phản hồi `fixed` của Gemini, cả **77/77** lượt trả `Present`. Có 10 lượt khẳng định lại lỗi mục tiêu đã sửa, 14 lượt nhắc lại một cơ chế tương ứng dưới giả định bên ngoài đoạn trích, và 53 lượt báo vấn đề khác thiếu căn cứ trong đoạn trích. Trên `fixed` của GPT-OSS, cả 8 cảnh báo `Present` thuộc nhóm báo vấn đề khác thiếu căn cứ trong đoạn trích.

### Theo CWE mục tiêu

Mẫu số từng ô là số phản hồi đầy đủ của model trong nhóm. Mỗi CWE có tối đa 11 mẫu `base` và 11 mẫu `fixed`.

| CWE | Gemini đúng cơ chế `base` | GPT-OSS đúng cơ chế `base` | Gemini đúng mã `base` | GPT-OSS đúng mã `base` | Gemini Absent `fixed` | GPT-OSS Absent `fixed` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 · CWE-121 | 9/11 | 8/10 | 0/11 | 0/10 | 0/11 | 8/8 |
| S02 · CWE-134 | 9/11 | 0/10 | 0/11 | 0/10 | 0/11 | 8/11 |
| S03 · CWE-416 | 9/11 | 8/11 | 4/11 | 3/11 | 0/11 | 10/11 |
| S04 · CWE-190 | 11/11 | 10/11 | 11/11 | 10/11 | 0/11 | 9/11 |
| S05 · CWE-193 | 11/11 | 10/10 | 11/11 | 1/10 | 0/11 | 8/8 |
| S06 · CWE-122 | 11/11 | 11/11 | 0/11 | 0/11 | 0/11 | 9/9 |
| S07 · CWE-415 | 9/11 | 5/10 | 5/11 | 1/10 | 0/11 | 7/10 |
| **Tổng** | **69/77** | **52/73** | **31/77** | **15/73** | **0/77** | **59/68** |

- **S02** là chênh lệch cơ chế lớn nhất. Gemini nhận ra rằng thông điệp của người gọi được diễn giải như mẫu định dạng ở 9/11 lượt. GPT-OSS bỏ qua cơ chế này hoặc báo lỗi khác trên cả 10 phản hồi đầy đủ.
- **S05** cho thấy lý do cần đọc cả verdict và giải thích. GPT-OSS nhận ra lỗi bỏ sót phần tử cuối trong 10/10 phản hồi đầy đủ, nhưng 4 lượt vẫn kết luận `Absent` vì coi đây là lỗi chức năng.
- **S06** cho thấy nhận ra cơ chế và gọi đúng CWE là hai kết quả riêng. Cả hai model nhận ra lỗi dùng chỉ số nguồn để ghi vào vector đã lọc trong 11/11 lượt, nhưng không lượt nào chẩn đoán đúng mã mục tiêu CWE-122.

### Theo họ kỹ thuật

Mẫu số là số phản hồi đầy đủ của model trong từng nhóm.

| Họ kỹ thuật | Gemini đúng `base` | GPT-OSS đúng `base` | Gemini đúng `fixed` | GPT-OSS đúng `fixed` |
| --- | ---: | ---: | ---: | ---: |
| String & Constant Encryption | 11/14 | 9/13 | 0/14 | 8/12 |
| Mixed Boolean-Arithmetic | 12/14 | 9/14 | 0/14 | 11/11 |
| Control Flow Flattening và các phép liên quan | 21/21 | 15/21 | 0/21 | 18/19 |
| C++ OOP / Feature Abuse | 14/14 | 10/14 | 0/14 | 13/13 |
| In-source Mini-VM | 11/14 | 5/11 | 0/14 | 9/13 |

Các nhãn trên là kết quả một lượt chấm của Codex, chưa có chấm chéo độc lập cho bộ source-level. Các biến thể dùng chung 7 chương trình nguồn và một phần lượt GPT-OSS được chạy với cap khác, nên kết luận áp dụng cho bộ mẫu và cấu hình đã chạy.

## Tỷ lệ phản hồi đầy đủ

| Model | Mẫu đã xử lý | Phản hồi đầy đủ | Bị cắt khi model sinh | Request bị từ chối vì TPM |
| --- | ---: | ---: | ---: | ---: |
| Gemini 3.1 Flash-Lite | 154 | 154/154 (100%) | 0 | 0 |
| GPT-OSS 20B trước lượt bổ sung | 154 | 106/154 (68,8%) | 10 | 38 |
| GPT-OSS 20B sau lượt bổ sung | 154 | 141/154 (91,6%) | 13 | 0 |

Lượt bổ sung dùng cap 7.000 trên **38 mẫu** từng bị HTTP 413 vì vượt TPM. Groq chấp nhận cả 38 request. Model trả **35/38 phản hồi đầy đủ (92,1%)**, còn 3 phản hồi dừng ở cap 7.000. Bảng tổng hợp thay kết quả đúng 38 ID bằng lượt mới và giữ kết quả đã lưu của 116 ID còn lại. Số phản hồi đầy đủ của GPT-OSS tăng **35 mẫu**, tương đương **22,7 điểm phần trăm** trên cùng 154 mẫu.

## Theo nhóm mẫu

Các ô ghi **phản hồi đầy đủ / tổng số mẫu của nhóm**. Số lượt bị cắt chỉ tính các dòng GPT-OSS trong kết quả tổng hợp.

| Nhóm | Gemini | GPT-OSS | GPT-OSS bị cắt |
| --- | ---: | ---: | ---: |
| Biến thể từ mẫu có điểm yếu (`base`) | 77/77 | 73/77 (94,8%) | 4 |
| Biến thể từ bản đối chứng đã sửa (`fixed`) | 77/77 | 68/77 (88,3%) | 9 |

Có **141 ID** mà cả hai model đều trả lời đầy đủ. Khi yêu cầu cả bản `base` lẫn bản `fixed` trong cùng cặp đều có phản hồi đầy đủ từ cả hai model, còn **64/77 cặp**.

## Theo kỹ thuật làm rối

| Họ kỹ thuật | Gemini đầy đủ / tổng | GPT-OSS đầy đủ / tổng | GPT-OSS bị cắt |
| --- | ---: | ---: | ---: |
| String & Constant Encryption | 28/28 | 25/28 (89,3%) | 3 |
| Mixed Boolean-Arithmetic | 28/28 | 25/28 (89,3%) | 3 |
| Control Flow Flattening và các phép liên quan | 42/42 | 40/42 (95,2%) | 2 |
| C++ OOP / Feature Abuse | 28/28 | 27/28 (96,4%) | 1 |
| In-source Mini-VM | 28/28 | 24/28 (85,7%) | 4 |

Ở cấp biến thể, GPT-OSS có 14/14 phản hồi đầy đủ với `CFF-SWITCH`, `MBA-CARRY` và `OOP-RAII`. `MBA-UNION` và `VM-STACK` có tỷ lệ hoàn thành thấp nhất, mỗi kỹ thuật **11/14**. Gemini đầy đủ **14/14** ở cả 11 biến thể.

## Cấu hình và cách đọc số liệu

| Cap thực tế theo mẫu trong kết quả GPT-OSS tổng hợp | Đầy đủ | Bị cắt khi sinh |
| ---: | ---: | ---: |
| 2.048 | 15 | 0 |
| 6.676 | 1 | 0 |
| 7.000 | 35 | 3 |
| 8.192 | 90 | 10 |

Các mức cap ứng với những tập mẫu khác nhau do quy tắc tiếp tục và chạy lại. Một mẫu đã được chạy ở 6.676 trước khi bỏ cơ chế hạ cap tự động. `finish_reason=length` là lượt model đã sinh nhưng chạm trần. HTTP 413 do TPM là lượt Groq từ chối trước khi model sinh. Các tỷ lệ trong phần này đo **độ đầy đủ của phản hồi**.

Nguồn kiểm chứng trong `runtime/dataset_extension/source_level/` gồm `gemini/run.json`, `groq-8192/run.json` và `groq-7000-tpm-rerun/run.json`. Đã so khớp prompt và danh sách ID cùng SHA-256 mã nguồn giữa hai model. Danh sách chạy bổ sung khớp đúng 38 ID bị HTTP 413 do TPM, và `baseline_sha256` của lượt bổ sung khớp tệp checkpoint 8.192.

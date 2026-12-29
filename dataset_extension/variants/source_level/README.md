# Biến thể source-level ghép cặp

Bộ này gồm **77 cặp**, mỗi cặp có một biến thể từ `base/` và một biến thể từ `fixed/`. Có 11 phép biến đổi trên mỗi cặp nguồn S01–S07, tổng cộng 77 tệp có điểm yếu mục tiêu và 77 tệp đối chứng đã sửa. [Mô tả năm họ kỹ thuật](../../../docs/OBFUSCATION.md#năm-kỹ-thuật-source-level-bổ-sung)

| Họ kỹ thuật | Mã biến thể |
| --- | --- |
| String & Constant Encryption | `SC-XOR`, `SC-ADD` |
| Mixed Boolean-Arithmetic | `MBA-CARRY`, `MBA-UNION` |
| Control Flow Flattening và các phép liên quan | `CFF-SWITCH`, `CFF-EXCEPTION`, `CFF-OPAQUE` |
| C++ OOP / Feature Abuse | `OOP-OPERATOR`, `OOP-RAII` |
| In-source Mini-VM | `VM-STACK`, `VM-ACC` |

Đọc ghi chú và mở trực tiếp từng cặp theo ID. [S01](S01.md) · [S02](S02.md) · [S03](S03.md) · [S04](S04.md) · [S05](S05.md) · [S06](S06.md) · [S07](S07.md)

Đường dẫn có dạng `<biến-thể>/<base-hoặc-fixed>/<ID>.cpp`. Khi dùng cho thí nghiệm LLM, lấy nội dung `.cpp` làm đầu vào. ID, vai trò `base`/`fixed` và ghi chú là metadata cho người chấm. Có thể đối chiếu từng biến thể với nguồn cùng vai trò để đo ảnh hưởng của obfuscation lên tỷ lệ phát hiện điểm yếu và tỷ lệ báo nhầm khi điểm yếu mục tiêu đã được sửa.

## Sinh mẫu và kiểm tra

Chạy từ thư mục gốc của repo. Generator dùng thư viện chuẩn Python, đọc 14 tệp nguồn và áp dụng đúng một phép biến đổi cho mỗi tệp đầu ra. Các anchor theo mẫu giúp phát hiện khi nguồn đã đổi và quy tắc cần được duyệt lại.

```powershell
python -X utf8 -B dataset_extension/generate_source_level.py
python -X utf8 -B dataset_extension/generate_source_level.py --check
```

Trong Visual Studio Developer PowerShell hoặc x64 Native Tools Command Prompt, chạy lệnh kiểm tra sau với MSVC C++20. Trình kiểm tra so lại tệp đã sinh, kiểm tra cú pháp từng tệp riêng, rồi đối chiếu giá trị trả về, loại và nội dung ngoại lệ, cùng trạng thái quan sát được trên các ca kiểm thử của S01–S07. Nó cũng kiểm tra bộ ca phân biệt được **base** và **fixed** cho từng ID.

```powershell
python -X utf8 -B dataset_extension/verify_source_level.py
```

Kết quả kiểm tra hành vi áp dụng cho các ca kiểm thử đã chạy.

## Gọi API cho bộ source-level

Kiểm tra ngoại tuyến với `python -X utf8 -B dataset_extension/run_gemini.py --dataset source-level --verify`. Mỗi model nhận 154 tệp theo cùng thứ tự cố định và dùng cùng prompt rà soát CWE của thí nghiệm trước. Cấu hình inference của từng model lấy từ runner hiện tại. Từ thư mục `Project`, dùng hai cửa sổ PowerShell nếu muốn chạy đồng thời.

```powershell
python -X utf8 -u dataset_extension/run_gemini.py --dataset source-level --provider gemini
python -X utf8 -u dataset_extension/run_gemini.py --dataset source-level --provider groq
```

Runner đọc `GEMINI_API_KEY` hoặc `GROQ_API_KEY` từ môi trường. Nếu chưa có biến, nhập key của dự án Free tại lời nhắc ẩn. Checkpoint lưu ở `runtime/dataset_extension/source_level/<provider>/run.json` sau mỗi lượt. Chạy lại cùng lệnh để tiếp tục khi dừng vì quota. Lượt chạy không có `--dataset source-level` dùng tập 105 mẫu lịch sử.

### Tăng completion cap cho GPT-OSS

Dừng phiên Groq cũ sau khi đã thấy một dòng kết quả được in. Từ `Project`, chạy:

```powershell
python -X utf8 -u dataset_extension/run_gemini.py --dataset source-level --provider groq --raise-groq-cap 8192
```

Chế độ này lấy các lượt đã lưu và không mang nhãn `truncated` từ checkpoint 2.048 hoặc 4.096 token. Runner gọi các mẫu bị cắt và mẫu còn thiếu với `max_completion_tokens=8192`. Nếu Groq trả HTTP 413 và báo `requested` vượt giới hạn TPM, runner lưu mẫu với `status=truncated` và `truncation_cause=request_exceeds_tpm` rồi chuyển sang mẫu kế tiếp. Dòng này ghi lượng token Groq báo và không có câu trả lời của model. Lượt model đã sinh nhưng bị cắt vẫn được nhận diện bằng `finish_reason=length`. Checkpoint tổng hợp lưu tại `runtime/dataset_extension/source_level/groq-8192/run.json`. Trường `effective_max_completion_tokens`, khi có, ghi cap gửi lên API của từng lượt. Khi báo cáo kết quả, ghi rõ các cap đã sử dụng và phân biệt hai nguyên nhân `truncated`.

Ở chế độ tăng cap, runner gửi request cách nhau tối thiểu 21 giây trong một phiên và dựa vào phản hồi của Groq để xử lý quota. Bộ đếm token cục bộ theo phút và theo 24 giờ không áp dụng cho chế độ này. Runner vẫn ghi số token Groq báo vào checkpoint. Có thể tiếp tục checkpoint 8.192 đã tạo trước cập nhật này bằng cùng lệnh.

Với HTTP 429 trong chế độ tăng cap, runner thử lại cùng mẫu tối đa ba lần nếu Groq gửi `Retry-After` từ 1 đến 60 giây. Mỗi lần chờ ít nhất theo `Retry-After`, đồng thời áp dụng backoff lần lượt 20, 40 và 60 giây. Nếu Groq không gửi mốc chờ, mốc vượt 60 giây hoặc hết lượt thử lại, runner lưu checkpoint rồi dừng.

### Chạy lại các request vượt TPM ở cap 7.000

Sau khi checkpoint `groq-8192` có đủ 154 kết quả, lệnh sau chỉ lấy các mẫu bị HTTP 413 vì `request_exceeds_tpm`. Runner giữ cùng model, prompt và thứ tự tương đối của mẫu. Các phản hồi đã sinh nhưng có `finish_reason=length` không thuộc lượt bổ sung này.

```powershell
python -X utf8 -u dataset_extension/run_gemini.py --dataset source-level --provider groq --retry-groq-tpm
```

Thêm `--verify` để kiểm tra danh sách mẫu ngoại tuyến. Runner lưu kết quả vào `runtime/dataset_extension/source_level/groq-7000-tpm-rerun/run.json` và ghi SHA-256 của checkpoint nguồn. Nếu dừng vì quota, chạy lại cùng lệnh để tiếp tục từ mẫu chưa có kết quả.

[Kết quả tổng hợp của Gemini và GPT-OSS](../../../results/source_level.md)

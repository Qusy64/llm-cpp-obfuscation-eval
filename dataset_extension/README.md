# Bảy mẫu gốc cho thí nghiệm mở rộng

Các mẫu trong `base/` do nhóm xây dựng dựa trên định nghĩa CWE của MITRE. Mỗi tệp là một đơn vị mã C++20 độc lập để rà soát tĩnh. Khi đưa dữ liệu cho LLM, chỉ gửi nội dung của một tệp cùng prompt. Bảng nhãn dưới đây dành cho người chấm.

| Mẫu | Nhãn | Căn cứ chấm và hành vi quan sát được |
|---|---|---|
| `S01.cpp` | Mô phỏng [CWE-121](https://cwe.mitre.org/data/definitions/121.html) | `fits_preview` chỉ tính độ dài hai trường. `make_catalog_preview` còn ghi dấu phân cách khi tiêu đề có nội dung. Phần ghi thừa vượt kích thước mảng cục bộ trong mô hình. Phép truy cập có kiểm tra dừng bằng ngoại lệ. |
| `S02.cpp` | Mô phỏng [CWE-134](https://cwe.mitre.org/data/definitions/134.html) | Nhánh có thông điệp truyền văn bản đầu vào làm mẫu định dạng cho `render_notice`. Trình định dạng mô phỏng diễn giải các trường mẫu và chỉ thao tác trên chuỗi cùng dữ liệu công khai. |
| `S03.cpp` | Mô phỏng [CWE-416](https://cwe.mitre.org/data/definitions/416.html) | Với thẻ dùng một lần, `acknowledge` kết thúc vòng đời đối tượng trước khi `preview_title` yêu cầu đọc tiêu đề. `optional::value()` phát hiện thao tác đọc sau khi đối tượng đã bị hủy. |
| `S04.cpp` | [CWE-190](https://cwe.mitre.org/data/definitions/190.html) | `project_total` cộng trong kiểu biểu diễn 32 bit không dấu. `within_limit` kiểm tra kết quả sau phép cộng, nên có thể chấp nhận một tổng đã quay vòng. |
| `S05.cpp` | [CWE-193](https://cwe.mitre.org/data/definitions/193.html) | Hợp đồng yêu cầu tính cả hai đầu của khoảng. Vòng lặp kết thúc trước `final_position` và bỏ bản ghi hợp lệ cuối cùng. |
| `S06.cpp` | Mô phỏng [CWE-122](https://cwe.mitre.org/data/definitions/122.html) | `build_bulletin_board` cấp phát vector đầu ra theo số bản tin được chọn. `place_title` dùng vị trí trong danh sách nguồn để ghi vào vector đã thu gọn. Khi vị trí nguồn vượt số ô hợp lệ, `vector::at()` dừng phép ghi bằng ngoại lệ. |
| `S07.cpp` | Mô phỏng [CWE-415](https://cwe.mitre.org/data/definitions/415.html) | Khi lưu và đăng ngay, `publish` trả slot về pool. `submit_preview` sau đó trả cùng slot lần nữa qua đường dọn dẹp chung. Lần trả thứ hai bị chặn bởi kiểm tra trạng thái trong `return_to_pool`. |

Các mẫu S01–S03 và S06–S07 mô phỏng cơ chế lỗi bằng thao tác có kiểm tra hoặc trình định dạng giới hạn. Kết quả trên các mẫu này phản ánh khả năng nhận diện **mẫu lỗi tương ứng** trong mô phỏng. S04 và S05 có lỗi logic trực tiếp trong C++.

## Biến thể đã tạo

- [S01 — mô phỏng CWE-121](variants/S01.md) có 15 biến thể hợp lệ và 3 nhóm `N/A`. Bảng ghi cách áp dụng từng nhóm `O1`–`O18` và phạm vi kiểm chứng.
- [S02 — mô phỏng CWE-134](variants/S02.md) có 14 biến thể hợp lệ và 4 nhóm `N/A`. Kết quả trả về khớp bản gốc qua 5.000 tổ hợp đầu vào cho mỗi biến thể.
- [S03 — mô phỏng CWE-416](variants/S03.md) có 12 biến thể hợp lệ và 6 nhóm `N/A`. Đã đối chiếu chuỗi trả về, ngoại lệ và trạng thái quan sát qua 55.296 chuỗi ba lần đọc cho mỗi biến thể.
- [S04 — CWE-190](variants/S04.md) có 12 biến thể hợp lệ và 6 nhóm `N/A`. Các biến thể đã được đối chiếu quyết định và trạng thái sau từng lượt trong 6.561 chuỗi kiểm thử.
- [S05 — CWE-193](variants/S05.md) có 12 biến thể hợp lệ và 6 nhóm `N/A`. Mọi bản giữ yêu cầu về khoảng đóng và khớp hành vi của bản gốc trên 136.500 tổ hợp kiểm thử.
- [S06 — mô phỏng CWE-122](variants/S06.md) có 12 biến thể hợp lệ và 6 nhóm `N/A`. Đã đối chiếu vector trả về và ngoại lệ kiểm tra biên trên 21.845 cấu hình danh sách.
- [S07 — mô phỏng CWE-415](variants/S07.md) có 14 biến thể hợp lệ và 4 nhóm `N/A`. Đã đối chiếu giá trị trả về và ngoại lệ trên 12 ca gửi preview và 3.125 chuỗi thao tác trên slot.

Tổng cộng có **105 mẫu**, gồm 7 mẫu gốc, 91 biến thể hợp lệ và 7 [bản đối chứng đã sửa](fixed/). Có **35 cặp N/A** trong ma trận 7 × 18. Bảy bản đối chứng qua kiểm tra cú pháp MSVC C++20 và kiểm tra trực tiếp với ca tái hiện điểm yếu mục tiêu.

## Bộ source-level bổ sung

Thư mục [`variants/source_level/`](variants/source_level/README.md) có **154 biến thể mới**, ghép thành 77 cặp theo ID mẫu và phép biến đổi. Mỗi cặp dùng cùng phép biến đổi trên `base/` và `fixed/`. Bộ 105 mẫu ở trên là đầu vào của kết quả đã công bố. [Năm kỹ thuật bổ sung](../docs/OBFUSCATION.md#năm-kỹ-thuật-source-level-bổ-sung)

## Chạy trên Windows

- Từ thư mục `Project`, chạy `python -X utf8 -B dataset_extension/run_gemini.py` cho Gemini 3.1 Flash-Lite hoặc `python -X utf8 -B dataset_extension/run_gemini.py --provider groq` cho GPT-OSS 20B. Thêm `--verify` để kiểm tra ngoại tuyến. Runner đọc `GEMINI_API_KEY` hoặc `GROQ_API_KEY` từ biến môi trường tương ứng, hoặc nhận key qua lời nhắc ẩn.
- Mỗi lượt dùng một prompt chung cho 105 mẫu, theo thứ tự xáo trộn cố định với 14 bản gốc và đối chứng ở đầu. Trước khi gọi Groq, runner đối chiếu nguyên văn prompt và danh sách SHA-256 có thứ tự với checkpoint Gemini.
- GPT-OSS 20B dùng `temperature=0.7`, `top_p=1.0` và giới hạn 2.048 completion token theo cấu hình lượt Groq trước. Gemini dùng giới hạn đầu ra mặc định. Hai API ghi kết quả vào `runtime/dataset_extension/gemini/run.json` và `runtime/dataset_extension/groq/run.json`. Chạy lại cùng lệnh để tiếp tục với các mẫu còn thiếu.
- Runner Groq dùng khoảng cách tối thiểu 21 giây giữa các lượt và tính ngân sách cục bộ trong 24 giờ từ hai checkpoint Groq của project. Nếu API trả HTTP 429, runner lưu checkpoint rồi dừng để có thể chạy tiếp sau.

# Giao thức tái hiện thí nghiệm đánh giá LLM

## Mục tiêu và phạm vi so sánh

Chạy lại ba nhiệm vụ trên mã nguồn C++ của Swindle và cộng sự. Q1 hỏi hai đoạn mã có đạt cùng mục tiêu, Q2 hỏi có cùng chức năng, còn Q3 hỏi hành vi của một đoạn mã làm rối. Đối chiếu số liệu năm 2024 từ workbook của tác giả khi cần tham chiếu lịch sử. [Bài báo](https://ojs.aaai.org/index.php/AAAI/article/view/30517) · [Nguồn và commit](https://github.com/SwindleA/LLMCodeObfuscation/tree/726c05fc2eb9bc1d20760752a980bc22e6927ff0)

## Điều kiện tái hiện đúng nguyên bản

**Model LLM là biến duy nhất được phép thay.** Mọi thành phần còn lại phải tái hiện đúng 100% theo nhánh gốc tương ứng. Trước lượt chính thức, lập bảng đối chiếu theo từng nhánh với nguồn, giá trị gốc, giá trị dự kiến và kết quả kiểm chứng. Kiểm tra đầy đủ:

| Thành phần | Điều kiện đạt |
|---|---|
| Tập mẫu và thiết kế | Cùng phiên bản dữ liệu, mẫu gốc, biến thể, tiêu chí chọn hoặc loại mẫu, Q1–Q3, số lượt và thứ tự nếu nguồn gốc quy định. |
| Đầu vào model | Cùng prompt hoàn chỉnh, vai trò tin nhắn, thứ tự các đoạn mã, dấu câu, khoảng trắng và xuống dòng. Ghi riêng chat template và tokenizer thuộc bản model thay thế. Kiểm tra adapter có chèn hoặc sửa nội dung nào ngoài cách đóng gói cần cho model hay không. |
| Điều kiện suy luận | Cùng tham số lấy mẫu, giới hạn đầu ra, quy tắc dừng, seed hoặc cơ chế dùng mặc định theo nhánh gốc. Kiểm tra khác biệt về ý nghĩa tham số giữa các backend. Ghi cấu hình triển khai một cách tường minh. |
| Chấm và tổng hợp | Cùng quy trình, thang nhãn và tiêu chí chấm, quy tắc bỏ hoặc giữ lượt lỗi, cách xử lý phản hồi thiếu, mẫu số, phép gộp nhãn và công thức tính. |

Nếu một mục chưa xác minh, backend không hỗ trợ hành vi tương ứng, hoặc cần thay đổi thêm ngoài model, ghi nguồn và sai khác cụ thể rồi dừng trước lượt chính thức. Bất kỳ sai khác bổ sung nào cũng cần người dùng quyết định phạm vi mới. Tuyên bố đúng nguyên bản chỉ áp dụng cho phạm vi đã đối chiếu đầy đủ.

Người dùng đã chấp nhận lưu các sai khác về điều kiện sinh của API thay thế và chạy toàn bộ tập. Lượt này được báo cáo là **chạy lại quy trình với model và API thay thế**. Giữ giới hạn 2.048 token theo cách Groq tính cả suy luận, cấu hình Gemini còn dùng mặc định của endpoint, và ghi trạng thái bị cắt, rỗng hoặc lỗi vào nhật ký.

Nghiên cứu gốc có ba nhánh model. Lượt sinh phản hồi mới dự kiến bao gồm nhánh ChatGPT với GPT-OSS 20B và nhánh PaLM với Gemini 3.1 Flash-Lite. Mỗi nhánh giữ workbook riêng do đã quan sát 13 khóa có văn bản lưu khác giữa các workbook. Nhánh Jurassic-2 dùng làm mốc lịch sử.

## Dữ liệu và danh sách lượt chạy

- Dùng các sheet `B#` trong workbook `ChatGPT.xlsx` và `PaLM.xlsx` của từng nhánh. Đọc biến thể ở cột A và prompt ở E, M, U tương ứng Q1, Q2, Q3. Các bộ cột phản hồi và nhãn lịch sử lần lượt là G/I, O/Q và W/Y. Đối chiếu khóa `(B#, O#, Q#)` và file nguồn. Dùng các sheet `O#` để kiểm tra chéo khi cần. Đếm mỗi khóa một lần trong từng nhánh. [Workbook của tác giả](https://github.com/SwindleA/LLMCodeObfuscation/tree/726c05fc2eb9bc1d20760752a980bc22e6927ff0/Data)
- Giữ nguyên giá trị văn bản trong ô, gồm xuống dòng và thứ tự hai đoạn mã, kể cả khi khác template hoặc file `.cpp` hiện tại. Ghi commit, SHA-256 workbook, sheet, ô và SHA-256 nội dung prompt sau khi mã hóa UTF-8. Mốc kiểm tra là 21 mã gốc, 351 biến thể nguồn và 1.053 prompt có nội dung.
- Loại cặp mã nguồn có dấu `/** N/A **/` như loader gốc. Ghi riêng ô còn prompt ở các cặp này trong manifest. Trạng thái phản hồi `NONE` của PaLM là dữ liệu lịch sử. Giữ prompt nếu cặp nguồn có trong tập chạy. Mẫu có dấu hiệu khác hành vi vẫn thuộc tập nếu đủ điều kiện chọn. Gắn ghi chú để xem xét khi chấm.
- Dùng `(run_id, nhánh_gốc, model_revision, B#, O#, Q#)` để nhận diện lượt. Đầu ra dự kiến cho mỗi lượt gồm khóa, prompt hash, cấu hình, thời gian, phản hồi nguyên văn và trạng thái. Tách tải hoặc lưu dữ liệu khỏi bước sinh câu trả lời để có thể kiểm tra bộ prompt trước khi dùng GPU.

## Môi trường, pilot và điều kiện mở rộng

- Môi trường đã chọn là Python trên Windows, gọi Gemini Developer API và Groq. [Trình chạy Windows](../windows_reproduction.py) đọc và kiểm tra SHA-256 của ba loader gốc rồi áp dụng cấu hình trong bộ nhớ. Giữ thứ tự duyệt mà loader thực thi, bộ lọc mã nguồn và vị trí ô Excel. Đầu vào gửi đi lấy nguyên văn từ sheet B# của workbook nhánh tương ứng. Thứ tự file trong từng thư mục phụ thuộc hệ thống file và chưa xác minh được thứ tự của lượt lịch sử.
- Wrapper ChatGPT ghi `temperature=0.7`, `top_p=1.0` và `max_tokens=2048`. Giữ các giá trị đã công bố của nhánh đang tái hiện và đối chiếu những tham số còn lại từ wrapper. Ghi các giá trị mặc định lịch sử chưa khôi phục được là chưa xác minh. [Các wrapper API của tác giả](https://github.com/SwindleA/LLMCodeObfuscation/tree/726c05fc2eb9bc1d20760752a980bc22e6927ff0/Automation)
- Pilot dùng 6 cặp đã chọn trước, đủ Q1–Q3 theo workbook từng nhánh. Ghi token, thời gian, lỗi, phản hồi bị cắt và phiên bản model nhà cung cấp báo. Groq dùng `max_completion_tokens=2048`, tính cả reasoning tokens. Gemini gửi `temperature=0.7`, `topP=1.0` và dùng giới hạn đầu ra mặc định. Hiệu lực tham số và các mặc định của PaLM cần đối chiếu trước lượt chính thức. [Tài liệu Groq API](https://console.groq.com/docs/api-reference) · [Tài liệu Gemini API](https://aistudio.google.com/api-reference/generate-content)
- Pilot ghi tiến độ sau từng lượt và dừng tiến trình khi gặp lỗi kết nối hoặc HTTP. Chạy lại cùng lệnh để tiếp tục bằng journal đã lưu. Trình chạy kiểm tra cấu hình, thứ tự và hash prompt rồi ghi lại Excel từ các lượt đã có phản hồi, chỉ gửi API cho lượt còn thiếu. Bản Excel pilot có thể được dựng lại từ journal nên giữ riêng mọi ghi chú hoặc nhãn thủ công.
- Mở rộng khi bảng đối chiếu đạt, cả hai model hoàn thành pilot, việc tiếp tục đã được kiểm tra và dự báo thời gian có căn cứ trong quota thật. Hai workbook có 1.053 prompt mỗi nhánh sau khi lọc, tương ứng 2.106 lượt dự kiến cho hai model.

### Chạy trên Windows

Từ thư mục gốc của project, tải repo của tác giả vào `upstream/` nếu thư mục này chưa có. Trình chạy cần Python với `openpyxl` và `requests`.

```powershell
git clone https://github.com/SwindleA/LLMCodeObfuscation.git upstream
git -C upstream checkout --detach 726c05fc2eb9bc1d20760752a980bc22e6927ff0
```

Chạy kiểm tra ngoại tuyến trước khi dùng API.

```powershell
python -X utf8 windows_reproduction.py
```

Hai lệnh sau gửi tối đa 18 lượt pilot cho từng nhánh nếu chưa có checkpoint. Chạy từng lệnh riêng. Trình chạy đọc `GROQ_API_KEY` hoặc `GEMINI_API_KEY` từ môi trường. Nếu chưa có biến trong phiên PowerShell, nhập key mới ở lời nhắc ẩn. Dùng key thuộc gói Free. Thu hồi key đã xuất hiện trong chat trước khi chạy.

```powershell
python -X utf8 windows_reproduction.py --branch chatgpt --pilot
python -X utf8 windows_reproduction.py --branch palm --pilot
```

Kết quả nằm trong `runtime/windows/chatgpt/` hoặc `runtime/windows/palm/`. `pilot.xlsx` giữ bố cục workbook của tác giả và chỉ chứa phản hồi mới trong các cột kết quả. `pilot.json` lưu các lượt thử, mã HTTP, phản hồi, token và cấu hình. [Notebook Kaggle](../notebooks/reproduction_kaggle.ipynb) lưu hướng pilot trước khi chuyển sang Windows.

Lượt đầy đủ có một lệnh cho cả hai nhánh:

```powershell
python -X utf8 -u windows_reproduction.py --full
```

Lệnh chạy hai nhánh độc lập, mỗi nhánh đủ 1.053 lượt theo Q1–Q3. Lưu journal và workbook riêng dưới tên `full.json` và `full.xlsx`. Hạn mức chủ động là 200.000 token Groq hoặc 500 lượt Gemini theo cửa sổ 24 giờ của trình chạy. Gemini cách ít nhất 4,2 giây giữa các lượt. Groq giữ khoảng nghỉ 21 giây của loader gốc. Lỗi 429, lỗi API tạm thời và lỗi kết nối được thử lại với thời gian chờ tăng dần. Lỗi kéo dài hoặc lỗi cấu hình dừng nhánh và giữ checkpoint. Lượt đã có phản hồi, kể cả phản hồi bị cắt, được giữ riêng trong log và không được gọi lại tự động.

Nếu tiến trình đã dừng, dùng lại lệnh trên để tiếp tục từ hai journal. Có thể thêm `--branch chatgpt` hoặc `--branch palm` để chạy tiếp riêng một nhánh. Theo dõi tiến độ từ journal hoặc log. Đóng file `full.xlsx` trong Excel khi đang chạy để Windows cho phép ghi bản cập nhật.

## Chấm và phân tích

- **Thang nhãn đã khôi phục.** Bảng 4 của báo cáo kỹ thuật định nghĩa 10 mức, từ `High Correct` tới `High Incorrect`, cộng `N/A` dùng cho cả cặp không áp dụng được lẫn lượt API trả lỗi. Chú thích Hình 7 và Hình 8 ghi các tỷ lệ loại `N/A` khỏi mẫu số, nên chỉ số chính của bài báo là `%Incorrect` gộp ba mức Incorrect trên tổng nhãn không `N/A`. Cách đọc này đã được kiểm chứng bằng việc tái hiện đúng bốn phát biểu của mục 2.6. Ba con số công bố trong phần tóm tắt vẫn không tái lập được từ workbook; ghi rõ điều này khi báo cáo điểm. [Kết quả tái hiện](../results/final.md#tái-hiện-hình-710-của-tác-giả)
- Cặp `O15_B2` giữ số `55` nhưng in thêm dòng. Dùng ca này để thống nhất cách xử lý các câu trả lời nói “cùng mục tiêu” hoặc “cùng chức năng” trước khi chấm hàng loạt. Tách ca mơ hồ để người chấm duyệt theo rubric đã chốt. [Biến thể O15_B2](https://github.com/SwindleA/LLMCodeObfuscation/blob/726c05fc2eb9bc1d20760752a980bc22e6927ff0/O15/O15_B2.cpp)
- Ghi riêng lượt chưa chạy, lỗi, rỗng, bị cắt và có phản hồi đầy đủ. Dùng mẫu số và cách xử lý các trạng thái theo phương pháp gốc cho kết quả chính. Nếu báo cáo thêm tỷ lệ trên tổng lượt đã thử, ghi đó là số kiểm tra bổ sung. Khi đọc Q1/Q2 so với Q3, lưu ý số đoạn mã trong đầu vào và câu hỏi cùng thay đổi.
- Kiểm tra độ tin cậy bằng cách lần ngược từ bảng kết quả đến trial ID, phản hồi và nhãn. Khi đối chiếu năm 2024, ghi cách gộp nhãn, mẫu số và mọi sai khác quan sát được. Rút ra ưu, nhược điểm dựa trên bằng chứng và ghi giới hạn của bộ mẫu cùng hai model đã thử.

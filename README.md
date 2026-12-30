# Đồ án phân tích mã C++ bị làm rối bằng LLM

Đồ án môn **Lập Trình An Toàn và Khai Thác Lỗ Hổng Phần Mềm**. Mục tiêu là chạy lại Q1–Q3 của Swindle và cộng sự trên prompt đã công bố cho nhánh ChatGPT và PaLM, với GPT-OSS 20B và Gemini 3.1 Flash-Lite tương ứng. Kết quả dùng để phân tích các điểm mạnh, yếu của phương pháp và cách LLM giải thích hành vi của mã C++ bị làm rối. [Bài báo AAAI 2024](https://ojs.aaai.org/index.php/AAAI/article/view/30517) · [Repo tác giả](https://github.com/SwindleA/LLMCodeObfuscation)

## Bắt đầu

- [Giao thức tái hiện](docs/REPRODUCTION.md) ghi những điểm đã đối chiếu với bài báo, cách kiểm tra prompt và khác biệt của API thay thế.
- [Kỹ thuật làm rối mã C++](docs/OBFUSCATION.md) giải thích 18 nhóm O1–O18 bằng ví dụ ngắn, có mục lục và liên kết đến mã nguồn tác giả.
- [Trình chạy Windows](windows_reproduction.py) dùng loader gốc và workbook để kiểm tra ngoại tuyến, chạy pilot hoặc chạy đầy đủ hai nhánh. [Thiết lập dữ liệu và lệnh chạy](docs/REPRODUCTION.md#chạy-trên-windows)
- [Dataset mở rộng CWE](dataset_extension/README.md) có 7 chương trình gốc, 91 biến thể và 7 bản đối chứng đã sửa.
- [Giao thức chấm](docs/GRADING_PROTOCOL.md) dùng thang 10 mức của tác giả; [kế hoạch tối ưu](plan.md) ghi 24 ý tưởng đã qua phản biện và lộ trình bốn giai đoạn.
- [Khảo sát nguồn dataset](docs/DATASETS.md) đánh giá 132 nguồn C/C++ và C/C++ bị obfuscate theo provenance, mức chi tiết và giấy phép, kèm các khiếm khuyết đã được công bố.

## Kết quả

[Bảng kết quả](results/final.md) trình bày 1.053 lượt mỗi model khi chạy lại thí nghiệm gốc và 105 lượt mỗi model trên bộ mở rộng. Bảng ghi mẫu số, tiêu chí chấm sơ bộ và số phản hồi bị cắt. Mục cuối đo mức đồng thuận giữa lượt chấm Codex và một người chấm thứ hai mù.

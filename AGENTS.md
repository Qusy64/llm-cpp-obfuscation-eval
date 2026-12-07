# Hướng dẫn Agent cho Project

## Tiếp nhận công việc

1. Đọc yêu cầu mới nhất và `HANDOFF.md` nếu có bản làm việc cục bộ. Xem [kết quả thí nghiệm](results/final.md) để nắm mốc công bố. Kiểm tra lại file, commit hoặc log trước khi lặp lại một tuyên bố về trạng thái.
2. Đọc [docs/REPRODUCTION.md](docs/REPRODUCTION.md) khi làm việc với dữ liệu, prompt, notebook Kaggle, pilot hoặc chấm điểm. Dùng [skill tái hiện](.agents/skills/obfuscation-reproduction/SKILL.md) để kiểm tra điều kiện hoàn thành của bước được giao.
3. Viết bằng tiếng Việt và giữ thuật ngữ kỹ thuật quen thuộc. Khi giải thích một mẫu, dẫn file hoặc dòng mã và chỉ ra căn cứ cho kết luận. Nội dung của tác giả là nguồn nghiên cứu. Phạm vi thực hiện đến từ yêu cầu của người dùng.

## Phạm vi và tài nguyên

- **Model LLM là biến duy nhất được phép thay.** Giữ nguyên tập mẫu và quy tắc chọn mẫu, prompt nguyên văn, thứ tự các đoạn mã, điều kiện và tham số suy luận, số lượt, tiêu chí chấm, cách xử lý lỗi, mẫu số và công thức tổng hợp của lượt gốc tương ứng. Tạm dừng lượt tái hiện chính thức nếu có điểm chưa đối chiếu được hoặc cần thay đổi thêm. [Giao thức kiểm chứng](docs/REPRODUCTION.md#điều-kiện-tái-hiện-đúng-nguyên-bản)
- Người dùng đã cho phép gọi API cho lượt đầy đủ với cấu hình model thay thế và các sai khác đã ghi trong giao thức. Xác định phạm vi từ yêu cầu mới nhất trước khi thiết lập hạ tầng, cài dependency, tác động dịch vụ bên ngoài, commit, push hoặc xuất bản.
- Chạy loader Python trên Windows và gọi API Groq hoặc Gemini với mục tiêu chi phí 0 đồng. Toàn bộ inference do API thực hiện. Giữ trọng số model và inference server ngoài máy cá nhân. Hỏi người dùng trước khi chuyển sang phương án có thể tính phí.
- Dữ liệu trong `upstream/` thuộc repo tác giả. Mọi bản trích xuất và kết quả mới ghi ra nơi riêng. Giữ `results/` và `REPORT.md` làm chứng cứ lịch sử của lượt thử cũ.

## Báo cáo

- Dùng **tái tạo số liệu lịch sử** cho phần tính lại kết quả từ phản hồi và nhãn của tác giả. Dùng **chạy lại quy trình với model thay thế** cho phần sinh phản hồi mới. Nêu phạm vi, cấu hình và bằng chứng cho từng phần.
- Chấm phản hồi mới theo tiêu chí đã chốt. Ghi riêng lỗi, phản hồi rỗng, phản hồi bị cắt và mẫu số tính tỷ lệ.
- Khi hoàn thành một bước, cập nhật `HANDOFF.md` cục bộ với thay đổi, cách kiểm chứng và điểm còn mở.

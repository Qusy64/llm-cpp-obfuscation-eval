---
name: obfuscation-reproduction
description: Prepare or verify the Swindle C++ code obfuscation reproduction in Project, including archived prompt selection, Kaggle pilot plans, trial logs, response grading, and cross-session handoff.
---

# Kiểm chứng tái hiện thí nghiệm

Đọc [AGENTS.md](../../../AGENTS.md) và [HANDOFF.md](../../../HANDOFF.md) trước. Dùng [giao thức](../../../docs/REPRODUCTION.md) khi cần chi tiết đầu vào hoặc cấu hình. Phạm vi thực hiện lấy từ yêu cầu mới nhất của người dùng.

- **Model LLM là biến duy nhất được phép thay.** Đối chiếu từng nhánh gốc theo bảng kiểm trong giao thức. Nếu gặp thông tin còn thiếu hoặc sai khác ngoài model, ghi nguồn và tạm dừng lượt tái hiện chính thức. Workbook ChatGPT chỉ làm mốc cho nhánh ChatGPT.
- **Kiểm tra đầu vào.** Định danh dữ liệu bằng commit, workbook, sheet và ô. So khớp prompt lưu theo từng khóa trước khi dùng bất kỳ template dựng lại nào. Dùng prompt hash để phát hiện cả khác biệt khoảng trắng hay thứ tự mã.
- **Kiểm tra khả năng chạy.** Dùng loader Python trên Windows để gọi API khi người dùng giao chạy. Xác minh từ pilot các điều kiện tiếp tục, token, tốc độ, quota và khả năng lưu kết quả. Lần thử cũ qua localhost và pilot Kaggle là bằng chứng lịch sử.
- **Kiểm tra cách chấm.** Phân biệt mục tiêu, hành vi tính toán, stdout và lỗi theo từng Q. Kiểm tra ví dụ có phần tính chính giống nhau nhưng đầu ra khác để phát hiện rubric mơ hồ. Nhãn lịch sử đánh giá phản hồi lịch sử. Tính kết quả mới từ phản hồi, điểm chấm và trạng thái mới.
- **Bàn giao theo bằng chứng.** Ghi phần đã kiểm tra, giới hạn, run ID hoặc file đối chiếu và hành động tiếp theo. Tách bản mô tả kiến trúc, kết quả pilot và lượt đầy đủ để người đọc biết mức độ kiểm chứng.

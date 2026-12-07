# LAB 21 · Báo cáo

Nguyễn Tuấn Hiếu · MSSV 2A202603374 · L3A · LogiX · Qwen/Qwen3-0.6B.
Repo: K5-L3A-Track3-Day21-NguyenTuanHieu-2A202603374-LoRASFT · Thành viên: TEAM.md.
Công cụ AI đã dùng: OpenAI Codex (đọc đề, hỗ trợ code, kiểm tra và soạn bản nháp phân tích).
Link adapter: https://drive.google.com/drive/folders/1dN9KNdTT848mxr-sL_bKryXiOgK7ZlpZ?usp=sharing · Link GGUF: https://drive.google.com/drive/folders/1syjgULY2iiOdwx--zdJE5fGN67V254Cm?usp=sharing.

## 1 · Mask audit

Chỉ 37/1194 token mang loss, gồm quyết định assistant cuối và EOS. Prefix alignment: True. Tool result là quan sát môi trường nên bị mask.
Chi tiết phần mang loss, context và các mode: `submission/mask_audit.md`.

## 2 · Dữ liệu và train

Pool synthetic LogiX-VN đi kèm đề: 1058 trajectory → PASS 782 → khử trùng 727 (tool và SQL).
Contract A tạo 1040 dòng từ 360 task train; giao với dev: 0 task.
Split theo task_id, không theo từng quyết định; assert mọi dòng thuộc train đã chạy thành công.
Chi tiết: `results/data_audit.json`. Không sử dụng đường tự do.

Adapter do người học train trên Colab Tesla T4, nhãn live, không dùng adapter recorded của GV. Train 1040 dòng trong 11.29 phút (677.3 giây), fp16, 130 optimizer step. Cấu hình: r=16, α=32, dropout=0.05, all-linear, lr=2e-4, 1 epoch, batch mỗi thiết bị=2, effective batch=8, max_length=1536, warmup=10, seed=21. Metadata gốc: `results/train_meta.json` (tải từ thư mục adapter đã chia sẻ).
Loss đo khả năng dự đoán token mục tiêu; phải chấm held-out bằng checker mới kết luận được chất lượng tác vụ.

## 3 · Base vs adapted và regression

k = 3; temperature = 0.7; contract train = tool. Hai bên dùng cùng 20 dev task IDs; regression dùng cùng 20 SQL dev task IDs, cùng prompt few-shot. Mọi run đều được chấm live.

| Model | Prompt | pass^k | tokens / solved |
|---|---|---|---|
| Base tốt nhất | few | 0.35 | 10588 |
| Adapted | zero | 1.00 | 3052 |

Regression sql: base 0.15 → adapted 0.15.
Chênh lệch pass^k adapted − base tốt nhất: +0.6500.
Số liệu lấy trực tiếp từ `results/compare.json`; người học cần xem từng trial để giải thích kết quả.

Trên slice này, adapter thắng baseline few-shot của base về pass^k và dùng ít token hơn cho mỗi lượt giải được. Lỗi base few-shot thường gặp là không đổi trạng thái xe, không gọi get_shipment trước khi từ chối và không gửi tin nhắn. Adapter tool không có lượt FAIL trong slice đã đo. SQL có pass^k bằng nhau, nhưng tokens/solved tăng từ 1440 lên 1613; chưa thể kết luận adapter giữ nguyên mọi khả năng SQL.

pass^k yêu cầu cả k lượt đều PASS; token/solved tính toàn bộ prompt và output, kể cả lượt hỏng.

## 4 · Export

| File | MB | pass^k |
|---|---|---|
| adapted (HF, trước export) | — | 1.00 |
| n21-f16.gguf | 1198.2 | 0.95 |
| n21-Q8_0.gguf | 639.4 | 0.95 |
| n21-Q4_K_M.gguf | 396.7 | 0.90 |

Template trong GGUF: True; cùng task IDs: True.
Điểm sau export thấp hơn HF trên cùng slice. f16 và Q8_0 mỗi bản có một lượt FAIL; Q4_K_M có lỗi chọn sai loại xe và đổi trạng thái trước get_shipment. Vì f16 cũng giảm và backend HF/llama-server khác nhau, chưa thể quy mọi chênh lệch cho quantization; cần lặp thêm seed để phân biệt biến động lấy mẫu với tác động export.
Quy trình: merge W + α/r·BA → GGUF f16 → Q8_0/Q4_K_M → llama-server --jinja → chấm lại cùng dev IDs, cùng k.

## 5 · Giới hạn và trạng thái nộp

CP1–CP4 đã có artifact thực chạy; replay expert và mock trong unit test không được dùng làm kết quả model. Số liệu pass^k, pass^1 và tokens/solved đã được tính lại từ trials và đối chiếu task IDs/k.
Slice chỉ gồm 20 task mỗi contract, một seed và một lần train, chưa đủ khái quát sang dữ liệu thực. SQL pass^k thấp ở cả hai bên nên kết quả regression bằng nhau chưa chứng minh SQL tốt.
Nhận xét và kết luận là bản nháp AI hỗ trợ; người học cần đọc, giải thích và điều chỉnh trước khi nộp theo RULES.md.
Đã kiểm tra thư mục Drive có adapter và ba GGUF, cho phép truy cập bằng link. Chưa xác nhận commit/push hay nộp LMS.
Không chạy lại `tools/prepare_submission.py` sau khi tự chỉnh báo cáo vì script tạo lại REPORT.

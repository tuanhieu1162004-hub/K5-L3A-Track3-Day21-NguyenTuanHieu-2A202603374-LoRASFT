# LAB 21 · Báo cáo

Nguyễn Tuấn Hiếu · 2A202603374 · L3A · LogiX · Qwen/Qwen3-0.6B · Colab T4.
Repo: K5-L3A-Track3-Day21-NguyenTuanHieu-2A202603374-LoRASFT; đóng góp: TEAM.md.
Artifact: [adapter](https://drive.google.com/drive/folders/1dN9KNdTT848mxr-sL_bKryXiOgK7ZlpZ?usp=sharing), [GGUF](https://drive.google.com/drive/folders/1syjgULY2iiOdwx--zdJE5fGN67V254Cm?usp=sharing).
Công cụ AI đã dùng: OpenAI Codex, hỗ trợ code, kiểm tra và biên tập báo cáo.

## 1 · Mask audit

37/1194 token mang loss: quyết định assistant cuối và EOS; system, user, lịch sử và tool result bị mask. Tool result là quan sát môi trường, không phải nội dung model cần học sinh ra. Prompt inference là prefix của text training; chi tiết trong `submission/mask_audit.md`.

## 2 · Dữ liệu và train

Pool synthetic: 1058 trajectory → lọc PASS 782 → khử trùng 727 (tool và SQL). Train riêng tool: 1040 dòng/360 task; split theo task_id, giao train/dev bằng 0. Metadata: `results/data_audit.json`, `results/train_meta.json`.

Adapter tự train, nhãn **live**: r=16, α=32, dropout=0.05, all-linear, lr=2e-4, 1 epoch; batch=2, effective batch=8, max_length=1536, warmup=10, seed=21, fp16. Thời gian 677.3 giây (11.29 phút), 130 step. Loss giảm chưa chứng minh giải đúng task; cần checker held-out.

## 3 · Base vs adapted và regression

Cùng 20 dev task/contract, k=3, temperature=0.7; tất cả run live. Base thử zero/few rồi chọn few; adapted dùng zero. SQL dùng cùng prompt few.

| Model | Prompt | pass^k | tokens/solved |
|---|---|---|---|
| Base tốt nhất | few | 0.35 | 10588 |
| Adapted | zero | 1.00 | 3052 |
| SQL base → adapted | few | 0.15 → 0.15 | 1440 → 1613 |

Adapter thắng baseline trên slice tool, dùng ít token hơn mỗi lượt giải được. SQL giữ pass^k nhưng tốn token hơn. pass^k đòi cả k lượt PASS; tokens/solved tính cả lượt hỏng. Bằng chứng: `results/compare.json` và trials trong từng run.

## 4 · Export

Merge → GGUF f16 → Q8_0/Q4_K_M → llama-server --jinja; chạy lại cùng task IDs, k và temperature. GGUF có chat template.

| File | MB | pass^k |
|---|---|---|
| HF trước export | — | 1.00 |
| n21-f16.gguf | 1198.2 | 0.95 |
| n21-Q8_0.gguf | 639.4 | 0.95 |
| n21-Q4_K_M.gguf | 396.7 | 0.90 |

Điểm giảm sau export; f16 cũng giảm nên chưa thể quy hết cho quantization khi backend và cách lấy mẫu khác nhau. Bằng chứng: `results/export*.json`.

## 5 · Giới hạn và bàn giao

Chỉ 20 task/contract, một seed, một lần train; SQL pass^k thấp, chưa đủ kết luận khả năng tổng quát. Đã đối chiếu số liệu từ trials; adapter/GGUF lưu bằng link. Đã nộp link repo LMS theo xác nhận của người học; chưa có xác nhận gia hạn hoặc kết quả chấm. Người học chịu trách nhiệm hiểu và giải thích nhận xét, kết luận theo RULES.md.

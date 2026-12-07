"""Inspect real data and refresh the report from artifacts; never invent model metrics."""
import json
from pathlib import Path
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labkit import data


def read(path):
    p = ROOT / path
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def main():
    pool, funnel = data.load_pool()
    tasks = data.load_tasks()
    rows = [r for p in pool if p["contract"] == "tool" for r in data.decision_rows(p)]
    data.assert_no_leak(rows, tasks)
    train = {r["task_id"] for r in rows}
    dev = {t["task_id"] for t in tasks if t["split"] == "dev"}
    audit = dict(pool=funnel, kept_by_contract=dict(Counter(p["contract"] for p in pool)),
                 tasks_by_split_contract=dict(Counter(f"{t['split']}/{t['contract']}" for t in tasks)),
                 tool_training_rows=len(rows), tool_training_tasks=len(train),
                 train_dev_overlap=len(train & dev), all_rows_from_train=True,
                 training_task_ids=sorted(train))
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/data_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    mask = read("results/mask_audit.json")
    meta = read("adapters/n21-lora/train_meta.json")
    cmp = read("results/compare.json")
    exp = read("results/export.json")
    links = read("submission/artifact_links.json") or {}
    mask_note = "Chưa có audit bằng tokenizer thật, chưa có số token hay kết luận về prefix."
    if mask and mask["mode"] == "decision":
        mask_note = (f"Chỉ {mask['n_supervised']}/{mask['n_tokens']} token mang loss, gồm quyết định assistant cuối "
                     f"và EOS. Prefix alignment: {mask['prompt_alignment_ok']}. Tool result là quan sát môi trường nên bị mask.")
        p = ROOT / "submission/mask_audit.md"
        text = p.read_text(encoding="utf-8")
        if "<!-- auto -->" in text:
            text = "\n".join(text.splitlines()[1:]).split("## Nhận xét của bạn")[0]
            text += f'''## Nhận xét của bạn

Bản nháp do Codex hỗ trợ; người học cần tự đọc và giải thích trước khi nộp.

{mask_note}
System, user và các lượt trước chỉ là context; huấn luyện trên tool result có thể khuyến khích model tự bịa observation.
Mode `everything` tính loss cả prompt và tool result, làm sai mục tiêu dù training loss có thể giảm.
Tách mỗi quyết định một dòng giúp giữ prefix inference phù hợp với training; render nguyên trajectory có thể lệch ở các lượt giữa do chat template xử lý khối think khác nhau.
'''
            p.write_text(text, encoding="utf-8")
    training = (f"Đã train {meta['dataset']['rows']} dòng trong {meta['wall_s']/60:.2f} phút trên {meta['device']['note']}. "
                f"Config thực tế: `{json.dumps(meta['config'], ensure_ascii=False)}`."
                if meta else "Chưa train: máy Windows hiện tại chưa nhận diện GPU NVIDIA và thiếu torch/peft/accelerate. "
                "Chưa có adapter tham chiếu của GV, do đó chưa có run live/recorded. "
                "Cấu hình dự kiến: r=16, α=32, dropout=0.05, all-linear, lr=2e-4, 1 epoch, effective batch=8, max_length=1536, seed=21.")
    comparison = ("Chưa đo base/adapted và regression, chưa thể kết luận fine-tune có thắng hay không. "
                  "Kế hoạch: cùng 20 dev task/contract, k=3, temperature=0.7; base thử zero/few, adapted zero; SQL cùng few-shot cho hai bên.")
    if cmp:
        comparison = f'''k = {cmp['k']}; contract train = {cmp['trained_contract']}.

| Model | Prompt | pass^k | tokens / solved |
|---|---|---|---|
| Base tốt nhất | {cmp['best_base_prompt']} | {cmp['pass_k']['base_best']:.2f} | {cmp['tokens_per_solved']['base_best']} |
| Adapted | zero | {cmp['pass_k']['adapted']:.2f} | {cmp['tokens_per_solved']['adapted']} |

Regression {cmp['regression']['contract']}: base {cmp['regression']['base']:.2f} → adapted {cmp['regression']['adapted']:.2f}.
Chênh lệch pass^k adapted − base tốt nhất: {cmp['pass_k']['adapted'] - cmp['pass_k']['base_best']:+.4f}.
Số liệu lấy trực tiếp từ `results/compare.json`; người học cần xem từng trial để giải thích kết quả.
'''
    export = "Chưa merge/export/chạy GGUF; chưa có file hay link GGUF. Chưa thể kết luận quantization có làm mất điểm."
    if exp:
        export = "| File | MB | pass^k |\n|---|---|---|\n" + "\n".join(
            f"| {f['file']} | {f.get('size_mb')} | {f['pass_k']:.2f} |" for f in exp["files"])
        export += f"\n\nTemplate trong GGUF: {exp['template_in_gguf']}; cùng task IDs: {exp['same_task_ids']}."
    report = f'''# LAB 21 · Báo cáo

Nguyễn Tuấn Hiếu · MSSV 2A202603374 · L3A · LogiX · Qwen/Qwen3-0.6B.
Repo: K5-L3A-Track3-Day21-NguyenTuanHieu-2A202603374-LoRASFT · Thành viên: TEAM.md.
Công cụ AI đã dùng: OpenAI Codex (đọc đề, hỗ trợ code, kiểm tra và soạn bản nháp phân tích).
Link adapter: {links.get('adapter', 'chưa upload')} · Link GGUF: {links.get('gguf', 'chưa upload')}.

## 1 · Mask audit

{mask_note}
Chi tiết phần mang loss, context và các mode: `submission/mask_audit.md`.

## 2 · Dữ liệu và train

Pool synthetic LogiX-VN đi kèm đề: {funnel['read']} trajectory → PASS {funnel['after_verdict_filter']} → khử trùng {funnel['after_dedupe']} (tool và SQL).
Contract A tạo {len(rows)} dòng từ {len(train)} task train; giao với dev: {len(train & dev)} task.
Split theo task_id, không theo từng quyết định; assert mọi dòng thuộc train đã chạy thành công.
Chi tiết: `results/data_audit.json`. Không sử dụng đường tự do.

{training}
Loss đo khả năng dự đoán token mục tiêu; phải chấm held-out bằng checker mới kết luận được chất lượng tác vụ.

## 3 · Base vs adapted và regression

{comparison}
pass^k yêu cầu cả k lượt đều PASS; token/solved tính toàn bộ prompt và output, kể cả lượt hỏng.

## 4 · Export

{export}
Quy trình: merge W + α/r·BA → GGUF f16 → Q8_0/Q4_K_M → llama-server --jinja → chấm lại cùng dev IDs, cùng k.

## 5 · Giới hạn và trạng thái nộp

Không có số đo cho bước chưa chạy; replay expert và mock trong unit test không phải kết quả model.
Slice nhỏ, một seed và một lần train chưa đủ khái quát sang dữ liệu thực.
Nhận xét và kết luận là bản nháp AI hỗ trợ; người học cần đọc, giải thích và điều chỉnh trước khi nộp theo RULES.md.
Chưa xác nhận upload artifact hay nộp LMS. Chạy `python tools/run_lab.py` trên Colab GPU để tiếp tục.
Báo cáo này được tạo lại từ artifact; hãy hoàn thành các lần chạy trước khi tự chỉnh phần kết luận cuối.
'''
    (ROOT / "submission/REPORT.md").write_text(report, encoding="utf-8")
    print(json.dumps({k: v for k, v in audit.items() if k != "training_task_ids"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

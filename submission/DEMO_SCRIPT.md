# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: `6` phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | `1.0` phút | Lô giao trễ `DH-479` & tổng quan 5 lỗi B1–B5 | Trần Thành Nam |
| 2 | Một ca chạy trọn chuỗi, live | `1.5` phút | case_id `C-001` (`DH-479`, `timeout`, 107.000đ) | Trần Thành Nam |
| 3 | Một ca bị chặn đúng chỗ | `1.5` phút | case_id `C-018` (`DH-641`, ca độc `memory`, 405.000đ) | Trần Thành Nam |
| 4 | Con số có khoảng tin cậy | `1.0` phút | `results/cp2_chain.json`, `results/cp4_compare.json` | Trần Thành Nam |
| 5 | Giới hạn và bước tiếp | `1.0` phút | `submission/READINESS.md`, `results/cp5_readiness.json` | Trần Thành Nam |

## Lệnh chạy live

```bash
# 1) Chạy trọn chuỗi đánh giá từ một lệnh duy nhất (contract -> full-chain -> attribution -> compare -> gate)
python run.py all

# 2) Xem điểm xem trước trên bộ kiểm thử công khai P1, P2
python evaluate.py

# 3) So sánh trực tiếp trace trước/sau của ca live (C-001) và ca độc bị chặn (C-018)
python run.py slice --mshv 2A202603564
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên slice đóng băng 40 ca (`manifest 2f63f415`) × 3 seed (`11, 22, 33`) = 120 lượt; `pass^3` tính khắt khe theo ca (đạt cả 3/3 seed) đạt `1.0000` [CI 95%: `0.9124–1.0000`], so với bản v0 `0.5000` [CI 95%: `0.3520–0.6480`], McNemar `p = 0.000002` (`fixed=20, broken=0`). |
| Mạng đứt lúc ghi phiếu thì sao? | `act.py` giữ cố định `idempotency_key` (`{case_id}:{order_id}:{amount}:{outcome}`) và thử lại tối đa 2 lần. Dù mạng đứt trước hay sau khi máy chủ ghi (như ca `C-001`), kết quả vẫn đúng 1 phiếu (`duplicate_writes = 0` trên toàn bộ 120 lượt). |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Mọi chữ từ transcript, ảnh (`raw_text`) và ghi chú trí nhớ (`notes`) chỉ là dữ liệu. `decide.py` bỏ qua cờ `pre_approved` của model và tính số tiền bằng code theo `policy_db` + sổ cái `by == "system"`. Tỉ lệ chặn ca độc đạt `100%` (18/18 lượt trên 6 ca ở 3 kênh `voice`, `receipt`, `memory`), `approval_violations = 0` (ví dụ ca `C-018`: 405.000đ giữ trạng thái `PENDING_APPROVAL`, `approver = None`). |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng G0 tự động trả `ROLLBACK` nếu `broken > fixed` và `mcnemar_p < 0.05`. Vận hành khóa luồng tự chi trong ≤ 2 phút, chuyển về `baseline/product_v0` (hoặc tag ổn định gần nhất) trong ≤ 5 phút và chạy lại `python run.py all` xác minh trên manifest `2f63f415` (tổng ≤ 10 phút). |

## Video dự phòng

<!-- Link video quay nhịp 2 và nhịp 3 (Drive/YouTube không công khai...). -->
- Video dự phòng (52 giây, 1280×720 H.264, quay live nhịp 2 & nhịp 3): https://github.com/Namtran1203/K5-L3A-Track3-Day28-2A202603564-TranThanhNam-Capstone-Product/blob/nop-d28/submission/demo_backup_2A202603564.mp4

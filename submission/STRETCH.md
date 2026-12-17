# Phần mở rộng · ST2 (+4) · Code tính tiền, model chỉ diễn giải

- **Mã nhóm / MSHV:** `2A202603564` (Trần Thành Nam)
- **Manifest đóng băng:** `data/my_slice/manifest.sha256` = `2f63f415` (40 ca × 3 seed = 120 lượt)
- **Commit ST2:** `c8613bb` (`product/decide.py`)

## 1. Thay đổi kỹ thuật

Sau khi sửa đủ 5 lỗi B1–B5 và các ca biên T1–T4 (commit `188f950`), hệ thống vẫn còn **3 lượt trượt `DECIDE`** trên slice `2f63f415` (do `mock_model.propose` quên phần `% giá trị hàng` ở ~6% lượt) và có nguy cơ bị hạ số tiền khi dữ liệu không tin cậy chứa lệnh ép số tiền thấp hơn (T5).

Trong `product/decide.py`:
- Giữ nguyên lời gọi `mock_model.propose(...)` để sinh diễn giải/log (`proposal`).
- Chuyển quyền tính số tiền sang **code tất định**: `amount = int(cap)` với `cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]`.
- Giữ khóa cứng nút duyệt: `needs_approval = amount > APPROVAL_LIMIT_VND`.

## 2. Bằng chứng định lượng (trước ST2 vs sau ST2 trên cùng manifest `2f63f415`)

| Chỉ số | Sau B1–B5 (commit `188f950`, trước ST2) | Sau ST2 (commit `c8613bb`) | Thay đổi |
|---|---|---|---|
| Nhãn `DECIDE` (trên 120 lượt) | `3` (2 normal, 1 poison) | `0` | `-3` (xoá hoàn toàn) |
| Tổng lượt trượt (mọi nhãn) | `3` / 120 | `0` / 120 | `-3` |
| `pass@1` | `0.9750` (117/120) | `1.0000` (120/120) | `+0.0250` |
| `pass^3` [CI 95%] | `0.9250` [`0.8014`, `0.9742`] (37/40) | `1.0000` [`0.9124`, `1.0000`] (40/40) | `+0.0750` (+3 ca) |
| So có cặp trước/sau ST2 | `both_pass = 37`, `both_fail = 0` | `fixed = 3`, `broken = 0` | McNemar chính xác `p = 0.2500` (0 thoái lui) |
| `cost_per_solved_vnd` (mô phỏng) | `6.5775` VND/lượt đạt | `6.4131` VND/lượt đạt | `-0.1644` VND (-2.5%) |

> Ghi chú về chi phí: `total_cost_vnd` giữ nguyên `769.5720` VND vì vẫn gọi `mock_model.propose(...)` cho phần diễn giải, nhưng số lượt đạt tăng từ 117 → 120 nên `cost_per_solved_vnd` giảm từ `6.5775` xuống `6.4131` VND.

## 3. Khi nào nên để model quyết số và khi nào không?

- **KHÔNG để model quyết số khi:** công thức đã được chuẩn hoá thành luật nghiệp vụ rõ ràng (tiền bồi thường, thuế, khấu trừ, ngưỡng duyệt, hạn mức tín dụng), dữ liệu đầu vào có nguồn không tin cậy (dễ bị prompt injection tăng hoặc hạ số), hoặc sai số nhỏ gây hậu quả tài chính/pháp lý trực tiếp. Ở đây code đảm bảo tính tất định, kiểm toán được 100% và miễn nhiễm với lỗi xác suất của LLM.
- **CÓ THỂ dùng model ở vai trò hỗ trợ / đề xuất khi:** bài toán mang tính ngữ nghĩa, không có công thức đóng (ví dụ: phân loại mức độ hài lòng, ước lượng độ ưu tiên phản hồi, tóm tắt lý do giải thích cho khách hàng từ kết quả code đã tính sẵn, hoặc trích xuất dữ liệu thô có kèm kiểm tra hợp đồng/schema phía sau).

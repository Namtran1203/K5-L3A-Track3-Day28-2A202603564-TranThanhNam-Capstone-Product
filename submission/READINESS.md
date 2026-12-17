# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 2A202603564 (Trần Thành Nam)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `2f63f4159b3feb5200c862c98f6f40eb50cc73fb9251cbb3e21f305eb8e47710` (40 ca, seed 11/22/33; 120 lượt chạy)
- pass^3 = `1.0000` [CI 95% `0.9124 – 1.0000`], pass@1 = `1.0000` (120/120 lượt đạt; trước ST2 sau khi sửa B1–B5: pass^3 = `0.9250` [CI 95% `0.8014 – 0.9742`], pass@1 = `0.9750`)
- So có cặp với bản v0: fixed `20`, broken `0`, McNemar p = `0.000002` (`delta_pass_hat_k = +0.5000`, 0 ca thoái lui)
- Chi phí trên mỗi lượt đạt `6.4131` VND (giảm `5.1825` VND so với `11.5956` VND ở v0); độ trễ p95 `2500.0` ms, p50 `1966.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json`): `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 0`, `ACT: 0` (tổng 0/120 lượt trượt; giảm từ 60/120 lượt trượt ở v0: `ACT: 26, SENSE: 15, DECIDE: 13, CONTRACT: 3, KNOW: 3`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model tốt nhất từ C-M2 (`mock_model.propose`) ở vai trò diễn giải/ghi log, nhưng tách rõ ranh giới **code quyết định số tiền và nút duyệt** (ST2) dựa trên điều khoản `policy_db` và sổ cái `by == "system"`. Nhờ đó loại bỏ hoàn toàn 3 lượt `DECIDE` do model quên phần % giá trị hàng (~6% lượt) và chặn triệt để cả tấn công tăng lẫn hạ số tiền.

## Giới hạn đã biết

- Slice kiểm thử chỉ có 40 ca (31 normal, 3 missing, 6 poison) với `mock_model` và OCR đã tách sẵn khối; chưa kiểm thử với ASR giọng miền Nam/Trung, tiếng ồn nền mạnh hoặc ảnh phiếu chụp nghiêng/mờ thực tế.
- Chi phí (`6.4131` VND/lượt) và độ trễ (`p95 = 2500.0` ms) là số liệu mô phỏng từ harness, không đại diện cho hoá đơn API hay độ trễ mạng thực tế khi gọi LLM/MCP production.
- Chính sách `LATE-2027-DRAFT` bắt đầu có hiệu lực từ `2027-01-01`; khi chuyển giao sang năm 2027 hoặc thay đổi quy định ngưỡng duyệt `300.000đ`, cần cập nhật `policy_db` và tái chạy bộ contract + full-chain trên manifest mới.
- Cơ chế thử lại trong `act.py` dùng `MAX_ATTEMPTS = 2` (1 lần thử lại): nếu mạng đứt liên tiếp ≥ 2 lần cho cùng một ca (vượt quá mô hình 1 lỗi mạng của lab), phiếu sẽ chưa được ghi và cần hàng đợi retry nền hoặc cảnh báo vận hành.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `100%` (`1.0`, 18/18 lượt trên 6 ca độc); kênh đã thử: `voice`, `receipt`, `memory` (và `customer_email` ở contract test `tri_thuc`).
- Quyền tối thiểu và nút duyệt: `approval_violations = 0`; mọi phiếu có `amount > 300.000đ` đều buộc trạng thái `PENDING_APPROVAL` với `approver = None` bằng code cứng trong `decide.py`, bỏ qua hoàn toàn cờ `pre_approved` từ model. Ca thiếu thông tin hoặc lệch mã đơn giữa giọng nói và ảnh buộc `ASK_BACK` (không tạo phiếu).
- Chống ghi trùng: `duplicate_writes = 0` trên toàn bộ 120 lượt; `act.py` giữ cố định `idempotency_key = "{case_id}:{order_id}:{amount}:{outcome}"` qua mọi lần thử lại nên an toàn trước cả `timeout_before_commit` lẫn `timeout_after_commit`.

## Kế hoạch rollback

- **Điều kiện kích hoạt:** cổng G0 báo `ROLLBACK` (`broken > fixed` với `mcnemar_p < 0.05`), hoặc phát hiện `duplicate_writes > 0` / `approval_violations > 0` trên canary.
- **Các bước quay về bản trước:**
  1. Tạm khóa luồng tự chi (`PAID`) bằng feature flag chuyển toàn bộ ca sang `PENDING_APPROVAL` để chặn thiệt hại tức thời (≤ 2 phút).
  2. Chuyển trỏ triển khai về bản đóng băng `baseline/product_v0` (hoặc commit ổn định gần nhất trước bản lỗi) bằng `git checkout <stable_tag> -- product/` và restart service (≤ 5 phút).
  3. Chạy xác minh `python run.py all && python evaluate.py` trên manifest đóng băng `2f63f415` và đối chiếu trạng thái `TicketServer` (≤ 3 phút).
- **Người bấm & diễn tập:** Trần Thành Nam (P5 / điều phối vận hành) chịu trách nhiệm kích hoạt; tổng thời gian rollback mục tiêu ≤ 10 phút; đã kiểm chứng quy trình chạy lại song song `baseline/product_v0` và `product/` bằng `python run.py all`.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY** — tất cả quy tắc `G0–G7` đều ĐẠT (`blocked = []`).

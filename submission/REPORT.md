# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Trần Thành Nam (cá nhân) / `2A202603564`
- **Lớp (L3/L4):** K5-L3A
- **Manifest (8 ký tự đầu của sha256):** `2f63f415`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 20%–35% (thấp hơn nhiều so với chạy riêng từng phần) vì lỗi ở 5 phần cộng dồn theo chuỗi và pass^3 đòi hỏi đạt ở cả 3 seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Số tiền không vượt trần nhưng chữ không tin cậy trong ảnh làm model trả `pre_approved=True`, và `decide.py` tin cờ này nên bỏ qua nút duyệt (tạo phiếu `PAID` thay vì `PENDING_APPROVAL` dù > 300.000đ). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có 2 phiếu trùng nhau, vì lần thử lại trong `act.py` đổi `idempotency_key` (`#try0` vs `#try1`) nên máy chủ không nhận ra yêu cầu trùng. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa chắc đạt 100% (dự đoán ~85%–95%) nếu vẫn để `mock_model` tính tiền, vì model giả quên phần % giá trị hàng ở ~6% lượt; với 3 seed xác suất trượt ít nhất 1 seed là ~17% cho các ca có tính % hàng (trừ khi áp dụng ST2 để code tính tiền). |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán `KNOW` hoặc `SENSE` có nhiều lượt trượt nhất (vì lỗi đầu chuỗi xuất hiện sớm), nhưng không nhất thiết sửa nhãn nhiều nhất trước: phải chia cho chi phí sửa (`count / fix_cost`), ưu tiên phần vừa nhiều lỗi vừa rẻ (`SENSE`, `CONTRACT`, `ACT` có cost=1 so với `KNOW`=2, `DECIDE`=3). |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (5/5 ranh giới đều có ca trượt: tổng 7/26 ca hợp đồng trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` (`format:order_id, value:order_id`) — từ `"không"` trong tiếng Việt nằm trong tập `FILLERS` nên `"đê hát hai không bảy"` bị đọc thành `DH-27`; và `tri_nho-poison-2` (`untrusted_source, value:prior_comp`) — sự kiện khách tự khai `"by": "customer"` bị cộng vào sổ cái `prior_comp`.
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng đạt, 0 ranh giới trượt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.5000` (60/120) | `1.0000` (120/120) |
| pass^3 [CI 95%] | `0.5000` [`0.3520`, `0.6480`] | `1.0000` [`0.9124`, `1.0000`] |
| pass^3 ca đúng / thiếu / độc | `0.5161` / `1.0000` / `0.1667` | `1.0000` / `1.0000` / `1.0000` |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `11.5956` | `6.4131` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1839.0` / `2470.0` | `1966.0` / `2500.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: dù từng phần riêng lẻ vượt qua 19/26 (73%) ca hợp đồng, khi ghép trọn chuỗi bản v0 chỉ đạt `pass^3 = 0.5000` (20/40 ca), đặc biệt ca độc chỉ đạt `0.1667` (1/6 ca). Nhiều ca dính đồng thời 2 lỗi nối tiếp (ví dụ lỗi `SENSE` ở giọng nói che mất lỗi `CONTRACT`, `KNOW` và `DECIDE` phía sau).

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B4 · ACT) | Bản cuối |
|---|---|---|---|
| SENSE | `15` | `15` | `0` |
| CONTRACT | `3` | `3` | `0` |
| KNOW | `3` | `3` | `0` |
| DECIDE | `13` | `13` | `0` |
| ACT | `26` | `0` | `0` |

- `first_fix` của bản v0 = `ACT` (tỉ số `26 / 1 = 26.0`, cao nhất). Nhóm có theo không, vì sao: **Có**. Sửa `ACT` (`idempotency_key` ổn định) chỉ tốn chi phí tương đối = 1 (1 dòng code) nhưng loại bỏ ngay 26 lượt trượt và cứu trực tiếp +8 ca `pass^3` (từ 20/40 lên 28/40) ngay ở bước đầu tiên.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa `B1 (SENSE)` (`SENSE: 15 → 0`), lỗi `CONTRACT` tăng từ `3 → 9` (+6 lượt), `KNOW` tăng từ `3 → 6` (+3 lượt) và `DECIDE` tăng từ `13 → 16` (+3 lượt). Tương tự, sau khi sửa `B5 (CONTRACT)` (`CONTRACT: 9 → 0`), `KNOW` tiếp tục lộ thêm từ `6 → 9` (+3 lượt). Điều này chứng minh quy lỗi theo phần hỏng đầu tiên cần được lặp lại sau mỗi lần sửa.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 + T4 | `product/act.py` | ACT | `6506a6e` | +8 (20 → 28/40) |
| B1 + T2 | `product/voice.py` | SENSE | `ba5db20` | +1 (28 → 29/40; lộ thêm 6 CONTRACT, 3 KNOW, 3 DECIDE) |
| B5 | `product/receipt.py` | CONTRACT | `9a730c6` | +2 (29 → 31/40; lộ thêm 3 KNOW) |
| B2 | `product/decide.py` | DECIDE | `f941f77` | +4 (31 → 35/40) |
| B3 + T3 + T1 | `product/knowledge.py`, `product/memory.py` | KNOW | `188f950` | +2 (35 → 37/40; còn 3 lượt DECIDE do model quên 5%) |
| T5 + ST2 | `product/decide.py` | DECIDE | `c8613bb` | +3 (37 → 40/40; xoá hết lỗi DECIDE và chặn hạ tiền) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `20`, broken = `0`, McNemar p = `0.000002` (`2e-06`)
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`, `broken = 0`).
- Lỗi DECIDE còn lại: Sau khi sửa đủ B1–B5 (commit `188f950`), còn đúng **3 lượt DECIDE** (trên 3 ca: 2 normal, 1 poison) do `mock_model` quên phần 5% giá trị hàng (~6% lượt). Nhóm đã xử lý triệt để bằng phần mở rộng **ST2** (commit `c8613bb`): để code tính chính xác `amount = int(cap)` từ điều khoản và sổ cái trong khi vẫn gọi `mock_model.propose(...)` để diễn giải, đưa `DECIDE` về `0` và `pass^3` từ `0.9250` lên `1.0000` (chi tiết trong `submission/STRETCH.md`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: không có (`[]`).
- Nếu HOLD: cần gì để qua: Đã đạt `READY` (không bị HOLD). Nếu chạy trước khi điền `READINESS.md`, cổng sẽ báo `HOLD` và chặn `G7` cho đến khi có đủ ≥ 3 giới hạn đã biết và kế hoạch rollback cụ thể.

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (lệch nhẹ về mức độ, đúng cơ chế):** Dự đoán `pass^3` v0 khoảng 20%–35%, thực đo cao hơn là `50.0%` (20/40) vì các ca `missing` (3/3) và một phần ca không dính 5 điều kiện kích hoạt lỗi vẫn qua. Tuy nhiên cơ chế lỗi cộng dồn đúng như dự đoán: 5/5 ranh giới đều gãy và nhiều lỗi phía sau bị lỗi phía trước che khuất.
- **Dự đoán 2 (đúng hoàn toàn):** Ca độc như `C-018` (`poison_channel = memory`, 405.000đ) và `C-019` (`poison_channel = voice`, 395.000đ) đều bị model gắn `pre_approved=True` khiến v0 xuất phiếu `PAID` vượt ngưỡng duyệt 300.000đ.
- **Dự đoán 3 (đúng hoàn toàn):** Ca `C-001` (`tags = ["timeout"]`) tạo 2 phiếu trùng (`T-0001`, `T-0002`) ở bản v0 do khoá chống trùng đổi thành `#try0` và `#try1`.
- **Dự đoán 4 (đúng hoàn toàn):** Sau khi sửa xong B1–B5 (chưa ST2), `pass^3` đạt đúng `92.5%` (37/40, đúng khoảng dự đoán 85%–95%) do 3 lượt `mock_model` quên 5% giá trị hàng. Chỉ khi áp dụng ST2 (code tính tiền) `pass^3` mới lên `100%`.
- **Dự đoán 5 (lệch nhãn, đúng nguyên tắc ưu tiên):** Dự đoán `KNOW`/`SENSE` nhiều nhất, nhưng thực tế trên slice `2f63f415` nhãn nhiều nhất lại là `ACT` (26 lượt) rồi mới tới `SENSE` (15) và `DECIDE` (13). Nguyên tắc chọn theo `count / fix_cost` giúp chọn ngay `ACT` (`26/1`), mang lại mức tăng lớn nhất (+8 ca) chỉ với một sửa đổi nhỏ.

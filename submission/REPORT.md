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

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = _(điền)_
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: _(điền)_
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | _(điền)_ | _(điền)_ |
| pass^3 [CI 95%] | _(điền)_ | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | _(điền)_ | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | _(điền)_ | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | _(điền)_ | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | _(điền)_ | _(điền)_ | _(điền)_ |
| CONTRACT | _(điền)_ | _(điền)_ | _(điền)_ |
| KNOW | _(điền)_ | _(điền)_ | _(điền)_ |
| DECIDE | _(điền)_ | _(điền)_ | _(điền)_ |
| ACT | _(điền)_ | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = _(điền)_. Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_

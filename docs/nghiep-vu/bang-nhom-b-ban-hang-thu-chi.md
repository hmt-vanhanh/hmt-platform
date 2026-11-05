# Bảng nhóm B: sửa gì, ở đâu (gói canvas Báo giá, Đơn hàng, Phiếu thu v146 và bổ sung v2)

Gửi anh duyệt trước khi làm migration (05/11/2026). Nguồn: `design/hmt-canvas-9933`, `design/hmt-canvas-8262/GHI_CHU_CHO_CODE.md`, `docs/nghiep-vu/doi-chieu-canvas-ban-hang-v146.md`. Quy tắc: canvas vênh luật thì **làm theo luật**; quy tắc voucher và ưu đãi linh hoạt chưa vào luật nên chỗ khác luật em hỏi anh qua Chat (cuối tài liệu).
Giờ = thang ước lượng em dùng từ đầu (đã gồm pgTAP, Playwright, tài liệu). Cột "(e)" đã gồm giờ làm bản in hoặc màn nếu có.

## Tóm tắt

| # | Việc | Cần migration | Giờ | Làm trước 12/11? | Nếu hoãn thì nhân viên CS5 không làm được gì |
|---|---|---|---|---|---|
| 1 | Vượt trần chỉ cảnh báo | Có (nhỏ) | 3 đến 5 | **Có** | Vẫn lên đơn, duyệt được; quản lý phải tích ô "đồng ý vượt trần" khi duyệt (luật cũ), chỉ gây thêm một thao tác |
| 2 | Bản in báo giá BH03_in | Không | 4 đến 6 | **Có** | Vẫn in được bản hiện tại; cột chiết khấu in tên chính sách, chưa theo mẫu mới, nên khách thấy bản in chưa đúng mẫu chốt |
| 3 | Chiết khấu chip (chọn nhiều, "+ Thêm", ✕, Tổng %) | Không (DB đã có cộng dồn) | 6 đến 8 | **Có** | Vẫn chọn được chính sách chiết khấu bằng hộp có sẵn, chưa theo kiểu chip mới; không mất chức năng |
| 4 | Ưu đãi linh hoạt (nhập % tay) | Có | 8 đến 10 | Có, nếu anh chốt hạn mức | **Không giảm giá ngoài các chính sách có sẵn được**: nhân viên không có cách giảm theo thương lượng với khách |
| 5 | Voucher | Có (lớn) | 16 đến 22 | **Không** | Không bán được đơn có voucher: khách mang voucher thì phải tính ngoài hệ thống hoặc tặng chiết khấu bằng chính sách khác |
| 6 | Nạp Số dư (09_SODU) | Có | 8 đến 10 | Phần tối thiểu (xem dưới) | Số dư cũ của phụ huynh (tiền thừa đã đóng) không có trong hệ thống; không dùng cho đơn mới; phải ghi tay ngoài hệ thống |
| 7 | Phiếu thu B2 (nền tảng: bảng, hàm, TC-01 đến TC-05, TC-07) | Có (lớn) | 50 đến 65 | **Không** | **Không thu tiền học phí bằng hệ thống**: đơn đã duyệt không có phiếu thu, không ghi nhận tiền vào, không tính được giờ học theo tiền đã thu (R-TIEN-21), chưa tạo ghi danh khi đủ cọc (R-TIEN-20) |
| 8 | Thu nợ đầu kỳ (4 khung `TC02_no_dau_ky_*`) | Có | 10 đến 14 (sau mục 7) | **Không** | Không thu nợ cũ của phụ huynh qua hệ thống; kế toán đối soát nợ cũ bằng Excel |

Tổng: 105 đến 140 giờ; trong đó phần làm trước 12/11 (mục 1 đến 4 và phần tối thiểu của mục 6): khoảng 28 đến 40 giờ.

## Đề xuất tách mốc
- **12/11:** mục 1, 2, 3, và mục 4 nếu anh chốt hạn mức; nhóm A (bỏ hai ô thanh toán khỏi Đơn hàng); nạp Số dư và công nợ đầu kỳ ở dạng **sổ chỉ đọc** (mục 6 tối thiểu: bảng sổ số dư, nạp, xem theo phụ huynh; chưa có "Dùng số dư").
- **Sau 12/11, trước 28/11:** phiếu thu B2 (mục 7), Thu nợ đầu kỳ (mục 8), "Dùng số dư", voucher (mục 5) khi quy tắc đã chốt.
- **Lý do:** hiện DB **chưa có bảng phiếu thu, khoản tiền vào, sổ số dư**. Thu nợ đầu kỳ và nạp Số dư đều dựa vào nền phiếu thu (B2) nên không kéo trước 12/11 được cả hai. CS5 vận hành thu tiền bằng cách cũ (ngoài hệ thống) đến khi B2 xong.

## 1. Vượt trần chỉ cảnh báo
- **(a) Hiện tại:** luật R-V2-11 (04/11, chốt, hoãn): trần 20% chỉ cảnh báo ở mọi bước. DB: `app.price_line` đã tính `over_cap` (không chặn lưu) nhưng đặt `needs_acknowledgement = true` khi vượt trần; `app.order_approve_core` (migration 063) **chặn duyệt nếu chưa tích đồng ý** (`p_acknowledged`); `submit_order` có `p_acknowledged` cho đường tự duyệt. Giao diện: ô tích "Đồng ý chiết khấu vượt trần" ở BH-07 duyệt, nhãn "Vượt trần 20%, cần duyệt" ở BH-02, chữ "Chiết khấu cộng dồn không quá 20%" ở BH-05, BH-08, BH-09, TC-03.
- **(b) Canvas đòi:** canvas vẫn có ô tích và nhãn "cần duyệt" (vênh luật, ghi chú mục 1): làm theo luật.
- **(c) Khác ở đâu:** cần bỏ yêu cầu tích đồng ý khi duyệt và đổi nhãn thành cảnh báo màu vàng "Vượt trần chiết khấu 20% (chỉ cảnh báo)".
- **(d) Migration:** có, nhỏ: sửa `order_approve_core`, `submit_order` bỏ chặn; giữ cột `needs_acknowledgement` và `acknowledged` để không phá dữ liệu cũ (chỉ dùng cho cảnh báo). Cập nhật pgTAP 037, 048, 054, 063 và Playwright BH-07.
- **(e) Giờ:** 3 đến 5.

## 2. Bản in báo giá BH03_in
- **(a) Hiện tại:** trang in `QuotationPrintPage` (A4) có cột chiết khấu hiện tên chính sách và số tiền giảm, dòng quà tặng in "1 cuốn", "1 giờ".
- **(b) Canvas đòi (quyết định anh, thread 9233dbe0):** cột Chiết khấu chỉ in **%** (không có thì 0%); số tiền giảm ở cột **Giảm** riêng căn phải, không dấu "−"; dòng quà tặng, voucher: cột Giờ mua in "—"; voucher một dòng riêng, số âm; bố cục cột cố định (số căn phải, chữ căn trái).
- **Quy tắc che số điện thoại phụ huynh (anh chốt 05/11):** **chỉ che ở bản in BH03_in**; màn xem báo giá trên hệ thống và mọi màn khác vẫn hiện đầy đủ, DB không đổi. Kiểu che: giữ 4 số đầu và 3 số cuối, che 3 số giữa, ví dụ `0912 *** 621`.
  - **Hiện trạng code:** hàm `maskPhone` ở `src/pages/bao-gia/quotePrint.ts` đã che đúng kiểu này (`0912 *** 345`) và chỉ trang in `QuotationPrintPage.tsx` dùng nó; màn xem báo giá không che. Nên phần che **đã có**; việc còn lại là giữ nguyên và thêm bài kiểm xác nhận màn xem báo giá không che (`quotePrint.test.ts`, `e2e/bao-gia.spec.ts`), khoảng 0,5 giờ.
  - **File liên quan:** `src/pages/bao-gia/quotePrint.ts`, `src/pages/bao-gia/QuotationPrintPage.tsx`, `src/pages/bao-gia/quotePrint.test.ts`.
- **(c) Khác ở đâu:** đổi cột và căn lề; phần voucher chờ mục 5.
- **(d) Migration:** không (dữ liệu đã có đủ: phần trăm và tiền giảm từng dòng).
- **(e) Giờ:** 4 đến 6 (không gồm voucher), cộng khoảng 0,5 giờ bài kiểm che số.

## 3. Chiết khấu chip
- **(a) Hiện tại:** BH-02 sửa Nháp đã có hộp chọn chính sách (chọn nhiều, tối đa một chính sách tặng giờ), chip chính sách có ô nhập %, giờ tặng, "Tổng chiết khấu"; DB `price_apply_discounts` cộng dồn, `price_line` trả `total_discount_percent`.
- **(b) Canvas đòi:** cột "Chiết khấu": chip chọn nhiều, "+ Thêm", ✕ trên chip, cột "Tổng %" cộng dồn; áp dụng cho Đơn hàng (BH-05) và Báo giá (BH-02); 15 khung BH-02 và 16 khung BH-05 còn kiểu cũ (nút "+ Chính sách", cột "Loại chiết khấu").
- **(c) Khác ở đâu:** BH-02 gần như đã có; BH-05 (bảng dòng đơn) chưa dùng chip; cần thống nhất hai màn dùng cùng thành phần.
- **(d) Migration:** không.
- **(e) Giờ:** 6 đến 8.

## 4. Ưu đãi linh hoạt
- **(a) Hiện tại:** chính sách chiết khấu là cấu hình có sẵn (`discount_policy`: mức tối đa, cần duyệt, hiệu lực, nhóm gói, cơ sở). Nhân viên không nhập % tay.
- **(b) Canvas và anh chốt trong bình luận (chưa vào luật):** chip "Ưu đãi linh hoạt": nhân viên nhập % tay, **không ghi % trong ngoặc, không cần lý do**; hạn mức do anh cấu hình sau; ai có quyền lên đơn đều dùng được; tính vào trần 20%.
- **(c) Khác ở đâu:** là chính sách đặc biệt với % do người nhập; cần hạn mức tối đa (chưa có).
- **(d) Migration:** có: một chính sách hệ thống kiểu PERCENT với mức tối đa đọc từ tham số Cài đặt `flexible_discount_max_percent`; cho `price_apply_discounts` nhận % nhập tay trong giới hạn.
- **(e) Giờ:** 8 đến 10.
- **Câu hỏi:** hạn mức mặc định là bao nhiêu (đề xuất 5%, anh chỉnh sau)? Có ghi nhật ký người nhập không (đề xuất có, ghi chung nhật ký đơn)?

## 5. Voucher
- **(a) Hiện tại:** không có. Đơn có các loại dòng: học, quà tặng. Tiền của đơn nhiều dòng chia về các dòng theo tỉ lệ thành tiền (R-TIEN-22); hoàn tiền theo dòng học (R-TIEN-28, 31).
- **(b) Canvas và anh chốt (chưa vào luật):** voucher là **một dòng đơn loại "Voucher"**, gắn một em, số lượng 1, đơn giá và thành tiền **âm**; bên trong **chia về các dòng học của em đó theo tỉ lệ thành tiền** (làm tròn, dòng cuối nhận phần dư), lưu lúc tạo đơn, màn chỉ hiện một dòng; hoàn tiền theo dòng học, **voucher không hoàn**; ghi nhận **giảm trừ doanh thu**; trên hoá đơn là một dòng giảm giá riêng. Tính: % trên giá niêm yết trước, rồi trừ voucher. Đơn chỉ có voucher không lưu được ("Thêm ít nhất một dòng học"); tổng đơn không được âm.
- **(c) Khác ở đâu:** thêm loại dòng; đổi cách tính tổng (`order_refresh_totals`, `price_line`); thêm bảng chia voucher về dòng; ảnh hưởng hoàn tiền, báo cáo doanh thu.
- **(d) Migration:** có, lớn (loại dòng, bảng chia, tính tổng, kiểm tra, bản in, hoá đơn).
- **(e) Giờ:** 16 đến 22.
- **Câu hỏi cho Chat trước khi làm:**
  1. "Voucher không hoàn" nghĩa là tiền hoàn tính trên **giá trước voucher** hay **giá sau khi đã trừ phần voucher đã chia về dòng**? (Khác R-TIEN-31: hoàn = giờ hoàn × giá sau chiết khấu − phí.)
  2. Voucher có mã, hạn dùng, giá trị tối đa không? Ai được thêm voucher (mọi người lên đơn, hay quyền riêng)?
  3. "Giảm trừ doanh thu" ghi ở đâu (chưa có báo cáo doanh thu)? Đề xuất: ghi cột riêng trên dòng đơn, báo cáo đọc sau.
  4. Voucher có tính vào trần 20% không (canvas ghi "phần voucher chia về dòng" tính vào trần)?

## 6. Nạp Số dư (09_SODU) và công nợ đầu kỳ
- **(a) Hiện tại:** R-TIEN-33: số dư khách hàng của phụ huynh, sổ chỉ thêm dòng, "Dùng số dư" như một khoản tiền vào của đơn mới. **DB chưa có bảng số dư.** Anh chốt 04/11: công nợ đầu kỳ khoá theo phụ huynh, mỗi em một dòng sổ, nợ ghi âm, thừa ghi dương, không tự bù trừ, mọi dòng có `legacy_ref`.
- **(b) Canvas:** TC-14 (số dư khách hàng, mức C); 4 khung Thu nợ đầu kỳ ở mục 8.
- **(c) Khác ở đâu:** cần bảng sổ số dư và hàm nạp; chưa có màn.
- **(d) Migration:** có: bảng `customer_balance_entry` (phụ huynh, em, số tiền ±, loại: nợ đầu kỳ, thừa đầu kỳ, từ chuyển phí, dùng; `legacy_ref`; chỉ thêm), hàm nạp `import_balance`, thêm loại nạp vào màn Nhập.
- **(e) Giờ:** 8 đến 10 cho sổ và nạp (tối thiểu cho 12/11: bảng, nạp, màn xem theo phụ huynh); "Dùng số dư" làm cùng phiếu thu (mục 7).

## 7. Phiếu thu B2 (nền tảng)
- **(a) Hiện tại:** chưa có bảng phiếu thu, khoản tiền vào (`KTV`). Luật đã có: R-TIEN-01 đến 09, 20 đến 27, R-V2-14, R-V2-15; đã chốt giữ Đ258 (hình thức thanh toán, **Cơ sở thu tiền** và **Người nhận tiền** ở phiếu thu, mặc định cơ sở người lập, khác cơ sở đơn thì nhắc nhẹ).
- **(b) Canvas:** TC-01 đến TC-05, TC-07, TC02_* (Nháp, Đã gửi, Chờ kế toán, Đã duyệt; Huỷ), TC03 (tạo từ đơn).
- **(c) Khác ở đâu:** toàn bộ phân hệ mới: bảng, hàm tạo/gửi/duyệt/huỷ, chia tiền về dòng (R-TIEN-21 đến 23), cấp giờ theo tiền đã thu, tạo ghi danh khi đủ cọc, hai bước duyệt.
- **(d) Migration:** có, nhiều (4 đến 6 migration).
- **(e) Giờ:** 50 đến 65 (DB 25 đến 35, giao diện 25 đến 30).
- Ghi luật Đ258 và công nợ đầu kỳ vào `docs/spec/04` cùng PR này (đã chốt, chưa ghi).

## 8. Thu nợ đầu kỳ
- **(a) Hiện tại:** R-V2-15 (chốt 04/11): phiếu thu loại "Thu nợ đầu kỳ": CSKH tạo, **kế toán duyệt, không qua quản lý**, không cần đơn, số tiền không vượt nợ còn lại **của em đó**; duyệt xong ghi khoản tiền vào và giảm nợ đầu kỳ. Phiếu gắn phụ huynh, luôn chọn em.
- **(b) Canvas (`design/hmt-canvas-8262`):** `TC02_no_dau_ky_tao` (Nháp), `_cho_kt`, `_da_duyet`, `_loi_vuot_no`; nợ từng em, ô Em bắt buộc; luồng Nháp, Chờ kế toán, Đã duyệt. Vênh luật: ô "Mã giao dịch" bắt buộc kể cả tiền mặt; danh sách hình thức gõ sẵn (Chuyển khoản, Tiền mặt, Quẹt thẻ): **làm theo luật phiếu thu và danh mục cấu hình**, không theo khung.
- **(c) Khác ở đâu:** phiếu loại mới không có đơn; kiểm số tiền theo nợ còn lại của em; ghi sổ số dư (mục 6).
- **(d) Migration:** có.
- **(e) Giờ:** 10 đến 14, **sau** mục 7 và mục 6.

## Câu hỏi cần anh trả lời để làm
1. Hạn mức ưu đãi linh hoạt mặc định (đề xuất 5%).
2. Bốn câu về voucher ở mục 5 (hoặc hoãn voucher sau 28/11).
3. Anh đồng ý tách mốc như trên (12/11 gồm 1 đến 4 và sổ số dư chỉ đọc; phiếu thu B2 và Thu nợ đầu kỳ sau 12/11)? Nếu CS5 cần thu tiền bằng hệ thống đúng 12/11 thì phải bỏ mục 4 đến 5 để dồn người cho mục 7, và vẫn chỉ xong phần tối thiểu (tạo, duyệt, in phiếu thu), chưa có Thu nợ đầu kỳ.

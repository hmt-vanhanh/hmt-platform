# Đối chiếu luật 12/10/2026 với code đã có

Lập khi gộp tài liệu 12/10 vào `docs/spec/` (04, 02, 06) và `docs/design/ban-do-man-hinh.md`. **Chưa sửa code.**
Mỗi dòng: chỗ vênh, file liên quan, nên sửa ở bước nào. Sửa xong dòng nào thì xoá dòng đó; hết thì xoá file.

## A. Đã chốt chiều 12/10 (tám điểm hai nguồn nói khác nhau)

| # | Điểm vênh | Anh Trường chốt | Tài liệu đã sửa | Việc code phát sinh |
|---|---|---|---|---|
| A1 | Admin duyệt thay việc tiền | **Việc tiền** (duyệt phiếu thu, đảo khoản, phiếu chi): giữ chốt 10/10, Admin không duyệt trực tiếp; kế toán vắng thì gán tạm vai trò Kế toán, có nhật ký, **có thời hạn**. **Việc không dính tiền** (yêu cầu buổi, đơn, lớp, ticket): Admin làm thay trực tiếp, lịch sử ghi "Admin duyệt thay" | R-HT-01 (spec 04) | Ma trận quyền hiện tại đã đúng. Mới: B17 (vai trò có thời hạn), B18 (nhãn "Admin duyệt thay"), B19 (màn TC-05, TC-09, TC-11) |
| A2 | Cơ sở có thêm được trên giao diện không | Theo spec 06: danh mục khoá, **không thêm, không ngừng** trên giao diện; sửa được tên hiển thị, địa chỉ, hotline; phòng học thêm, sửa, ngừng được; mở cơ sở mới qua migration | spec 06 #1, QT-08, `docs/TIEN-DO.md` | B20 (cột hotline, hàm sửa thông tin cơ sở) |
| A3 | Màn CHUNG-08 báo "tài khoản bị khoá" | Giữ chốt 10/10: đăng nhập không lộ trạng thái khoá. CHUNG-08 là thông báo chung "Không đăng nhập được", kèm hướng dẫn liên hệ quản trị | CHUNG-08 | Code đăng nhập đã đúng; bước 4 dựng màn theo câu mới |
| A4 | Mã dự phòng hai bước | **Bỏ mã dự phòng.** Mỗi người đăng ký tối đa **2 thiết bị TOTP**. Admin đặt lại hai bước cho người khác ở QT-02. Admin mất cả hai thiết bị: khôi phục bằng workflow `bootstrap-admin` ở hmt-deploy | CHUNG-02, CHUNG-03, CHUNG-13; `docs/van-hanh/so-tay-van-hanh.md` | B16 (đặt lại hai bước), B21 (giới hạn 2 thiết bị), B22 (workflow khôi phục) |
| B17 | Gán tạm vai trò Kế toán **có thời hạn** (A1): bảng `app.user_role` chưa có ngày hết hạn; hết hạn phải tự tắt vai trò và thu hồi phiên | `20261010000009_vai_tro_tai_khoan_quyen.sql`, `20261010000013_bao_ve_admin_thu_hoi_phien.sql`; `docs/nghiep-vu/phan-quyen.md` mục "Kế toán vắng" | Bước 4 (QT-02) |
| B18 | Lịch sử ghi **"Admin duyệt thay"** khi Admin duyệt việc không dính tiền (A1) | Các hàm duyệt (chưa có) | Từ giai đoạn 1, trong từng hàm duyệt |
| B19 | Màn **TC-05, TC-09, TC-11** còn ghi vai trò "KT, AD" và dẫn R-HT-01: Admin chỉ xem, không có nút Duyệt, Đảo, Lập phiếu chi (A1) | `docs/design/ban-do-man-hinh.md` | Bước 4 (khung giao diện), dựng thật ở giai đoạn 1, 2 |
| B20 | Cơ sở sửa được tên hiển thị, địa chỉ, **hotline** (A2): bảng `app.branch` chưa có cột hotline, chưa có hàm cho Admin sửa | `20261010000002_danh_muc.sql` | Bước 4 (QT-08) |
| B21 | Tối đa **2 thiết bị TOTP** mỗi người (A4): Supabase đang cho 10 (`max_enrolled_factors` trong `supabase/config.toml`; trên hmt-staging, hmt-prod đặt ở Authentication > Multi-Factor). Trang hai bước chưa có chỗ thêm, gỡ thiết bị | `supabase/config.toml`, `src/pages/MfaPage.tsx` | Bước 4 (CHUNG-13); anh đổi số trên hai project |
| B22 | **Khôi phục Admin mất cả hai thiết bị** bằng workflow `bootstrap-admin` (A4): workflow hiện từ chối khi đã có ADMIN và không gỡ được thiết bị hai bước | `deploy/.github/workflows/bootstrap-admin.yml` | Bước 4 |
| B23 | Loại hoạt động (A6): Ngừng `SMS`; đổi tên `NHAC_THU_TIEN` từ "Nhắc thu tiền" thành "Thu tiền" | migration 003 | Bước 4, một migration |
| B24 | **CSKH** cấp, khoá, đặt lại mật khẩu tài khoản **học sinh cơ sở mình** (A7): các hàm `app.admin_*` và Edge Function `admin-users` chỉ cho ADMIN | `20261010000012_quan_tri_tai_khoan.sql`, `20261010000014_sua_loi_soat_bao_mat.sql`, `supabase/functions/admin-users` | Bước 4 (QT-13): thêm quyền trong ma trận (phân hệ `ACCOUNT`), hàm chỉ nhận vai trò STUDENT, đúng cơ sở |
| A5 | 143 hay 126 phường, xã | Dùng số đã nạp trong repo (126) | spec 06 #29 | Không |
| A6 | Loại hoạt động | Gọi điện, Zalo, Email, Gặp trực tiếp, **Thu tiền** (danh mục mở) | spec 06 #16 (đã đúng) | B23 (Ngừng "SMS", đổi tên "Nhắc thu tiền" thành "Thu tiền") |
| A7 | Ai cấp tài khoản học sinh | **CSKH** cấp, khoá, đặt lại mật khẩu tài khoản **học sinh ở cơ sở mình** (spec 03); không cấp tài khoản nhân viên | QT-13 (đã đúng) | B24 |
| A8 | File luật cho thiết kế | Đã đưa vào `docs/design/luat-cho-thiet-ke.md`, sửa link trong bản đồ màn hình | `docs/design/` | Không |

**Còn một chỗ chưa rõ (không chặn việc):** bản đồ màn hình dùng mã `S03-01`…`S03-24` (đăng nhập, quyền, cấu hình) và `S02-*`
(xếp lớp). File luật cho thiết kế không định nghĩa các mã này, spec 03 trong repo cũng không đánh số như vậy. Khi dựng màn ở
bước 4, em đọc theo nội dung cột "Nội dung", "Hành động"; nếu anh có bảng `S03-xx` thì gửi thêm.

## B. Dữ liệu, hàm đã có nhưng khác luật mới (sửa bằng migration, không sửa migration cũ)

| # | Nội dung vênh | File | Sửa ở |
|---|---|---|---|
| B1 | Tình trạng ghi danh thiếu **`DA_XEP_LOP` Đã xếp lớp** (R-GD-05); danh mục hệ thống `ENROLLMENT_STATUS` có 7 mục | migration 003; `006_du_lieu_danh_muc.test.sql` | Giai đoạn 2 (ghi danh), hoặc gộp vào đợt danh mục bước 4 |
| B2 | **Mã gói**: `app.build_package_code(loại, môn, khối, hình thức)` trả `LC-TOAN-K09-OFF`; luật mới không có hình thức, có dải khối `K03K07`, và mã `DV-…`, `TL-…` không có môn, khối | `20261010000004_cap_ma.sql`; `004_cap_ma.test.sql`; `docs/nghiep-vu/nen-du-lieu.md` | Giai đoạn 1 (cấu hình bán hàng), trước khi có gói nào |
| B3 | Chưa có danh mục khoá **Loại gói** (`LC`, `VIP`, `VNN`, `KR`, `DV`, `TL`); hàm trên nhận loại bất kỳ viết hoa | như B2 | Giai đoạn 1 |
| B4 | **Loại cấp mã mới** `LD`, `CO`, `PKT`, `GD`, `TT` (6 số, toàn hệ thống) chưa có trong `app.code_format`; `app.issue_person_code` chỉ nhận `HS`, `PH`, `NV`, `GV`, `TG` | `20261010000004_cap_ma.sql` | Giai đoạn 1 (`LD`, `CO`, `PKT`), giai đoạn 2 (`GD`, `TT`) |
| B5 | Chứng từ **`KTV`** (khoản tiền vào, khoản đảo dùng chung dãy) chưa có trong danh mục `DOC_TYPE` (đang có BG, DH, PT, PC, DN, KN) | migration 003, 008 | Giai đoạn 1 |
| B6 | Chứng từ **không ghi CS3** (R-TIEN-34, R-HT-02): `app.issue_document_number` chưa chặn cơ sở văn phòng (mã lớp đã chặn) | `20261010000004_cap_ma.sql`, `20261011000015_hoi_so_cs3.sql` | Giai đoạn 1 |
| B7 | **Công tắc tính năng không có CS3** (R-HT-02): `app.set_feature` chưa chặn cơ sở văn phòng | `20261010000006_cong_tac_tinh_nang.sql` | Bước 4 (QT-10) |
| B8 | Danh mục **Môn, Khối, Trình độ** đang là loại Mở (`MO`); spec 06 ghi **Khoá** | migration 003 | Bước 4 (QT-07) |
| B9 | **Giai đoạn lead, cơ hội**: spec 06 ghi "khoá mục cha" (C1–C4, L1–L8 không thêm, không ngừng), **C4D khoá**; hiện là danh mục Mở, chưa khoá mục nào | migration 003 | Bước 4 (QT-07) |
| B10 | **Tên hiển thị** giai đoạn con khác spec 06 (mã giống nhau): C4C, C4D ("opp" → "cơ hội"), L4A–L4D (bỏ "Tiềm năng,"), L5B ("Đã xếp lịch test"), L5E, L6A–L6G, L7D–L7L (bỏ "Đã tư vấn,"), L8B ("chia đợt") | migration 003 | Bước 4, một migration đổi tên (hoặc anh đổi trên QT-07) |
| B11 | **Lý do khoá tài khoản** là danh mục (#32) và "Khác" bắt buộc ghi chú (R-HT-04); `app.admin_set_locked` đang nhận lý do gõ tự do | `20261010000013_bao_ve_admin_thu_hoi_phien.sql`, Edge Function `admin-users` | Bước 4 (QT-02) |
| B12 | Danh mục lý do có **"Khác" bắt buộc ghi chú** (R-HT-04); danh mục #24 có trường **"Áp dụng cho"** (nhiều giá trị): bảng `app.catalog_item` chưa có thuộc tính nào cho hai việc này | `20261010000002_danh_muc.sql` | Bước 4 (thiết kế QT-07), dùng từ giai đoạn 1 |
| B13 | **Tham số**: khoảng cho phép, "ghi đè theo cơ sở" khác spec 06 (bảng C bên dưới); 3 tham số mới chưa khai báo | migration 005, 008, 011 | Bước 4 (QT-09) |
| B14 | `seed.sql` và bài kiểm `005` ghi đè `quotation_validity_days` cho CS5; theo spec 06 tham số này **không** được ghi đè | `supabase/seed.sql`, `005_cai_dat_cong_tac_ghi_chu.test.sql` | Cùng B13: đổi sang một tham số được ghi đè (vd `max_sessions_ahead`) |
| B15 | Ma trận quyền: **CSKH huỷ buổi** (R-BUOI-09) nhưng CSKH chưa có `SESSION · Huỷ`; **chốt tháng giờ dạy** (R-GV-14: Kế toán, Admin) chưa có phân hệ/hành động tương ứng | migration 010 | Giai đoạn 2 (buổi học), giai đoạn 3 (giờ dạy) |
| B16 | QT-02 có hành động **"Đặt lại hai bước"**: chưa có hàm (thu hồi phiên đã có) | Edge Function `admin-users` | Bước 4 |

## C. Tham số: spec 06 mục 2 ↔ cơ sở dữ liệu

"—" = khớp. Tham số đăng nhập khác (mật khẩu, cảnh báo) không có trong spec 06: giữ nguyên.

| Tham số (repo) | Khoảng trong DB | Khoảng spec 06 | Ghi đè: DB | Ghi đè: spec 06 |
|---|---|---|---|---|
| `quotation_validity_days` | 1–90 | — | Có | **Không** |
| `deposit_min_amount` | 0–100.000.000 | **0–20.000.000** | Có | **Không** |
| `discount_total_cap_percent` | 0–100 | — | Không | — |
| `refund_processing_fee_percent` | 0–100 | **0–50** | Không | — |
| `package_default_validity_months` | 1–24 | — | Có | **Không** |
| `reservation_max_months` | 1–24 | **1–12** | Có | **Không** |
| `max_sessions_ahead` | 0–10 | **0–5** | Có | — |
| `algebra_geometry_split_grade` | 2–12 | **6–10** | Không | — |
| `upsale_hours_left_threshold` | 0–100 | **0–50** | Có | — |
| `upsale_days_left_threshold` | 0–180 | **0–120** | Có | — |
| `absence_risk_sessions` | 1–20 | — | Có | — |
| `absence_risk_window_days` | (chưa có) | **mới: 30, 7–180** | | Có |
| `session_autoclose_before_minutes` | 0–240 | **5–120** | Có | **Không** |
| `session_autoclose_scan_hours` | 1–24 | — | Có | — |
| `trial_sessions_max_per_opportunity` | (chưa có) | **mới: 2, 0–5** | | Có |
| `teacher_session_complete_hours` | 1–72 | — | Có | **Không** |
| `sla_*` (7 tham số) | giờ 1–168; ngày 1–30 (hoàn tiền 1–60) | **1–720 giờ** | Có | **Không** |
| `complaint_reopen_max_days` | 0–90 | **0–30** | Có | **Không** |
| `complaint_parent_confirm_days` | (chưa có) | **mới: 3, 1–14** | | Không |
| `login_lock_after_failures` | 3–50 | **3–20** | Không | — |
| `login_lock_minutes` | 1–1.440 | **5–1.440** | Không | — |
| `staff_idle_logout_minutes` | 5–1.440 | **15–480** | Không | — |
| `teacher_idle_logout_minutes`, `student_idle_logout_minutes` | 5–20.160 phút | **1–30 ngày** | Không | — |

Hai chỗ cần để ý khi sửa:

- `session_autoclose_before_minutes`: R-GIO-05 và spec 06 coi đây là **chu kỳ quét** ("mỗi 30 phút quét một lần"); tên và mô tả trong
  DB lại ghi "tự chốt **trước giờ học** bao nhiêu phút". Giữ tên (đã dùng), sửa tên hiển thị và mô tả cho đúng nghĩa.
- Tự đăng xuất giáo viên, học sinh: spec 06 tính bằng **ngày**, DB lưu **phút**. Giữ phút trong DB (code `useIdleLogout` đang
  đọc phút), khoảng 1.440–43.200, màn QT-09 hiện theo ngày. SLA: DB tách giờ (phản hồi) và ngày (xử lý xong); spec 06 ghi
  chung "1–720 giờ": giữ đơn vị hiện tại, đổi trần cho tương đương (720 giờ = 30 ngày).

## D. Danh mục trong spec 06 chưa có trong cơ sở dữ liệu (làm mới, không vênh)

| Danh mục spec 06 | Làm ở |
|---|---|
| #8 Loại gói; #14 Hình thức test; #15 Cấp độ đề test; #24 Lý do từ chối; #26 Hình thức thu tiền; #27 Tài khoản nhận tiền (theo cơ sở); #31 Lý do đảo khoản | Giai đoạn 1 |
| #12 Giai đoạn phiếu tái tục; #17 Lý do liên hệ khi điểm danh; #19 Nhóm đề nghị (thêm "Dừng học"); #20 Nhóm khiếu nại; #21 Mức độ khiếu nại; #22 Kênh tiếp nhận; #23 Lý do huỷ buổi; #25 Lý do điều chỉnh giờ; #28 Lý do không tái tục | Giai đoạn 2 |
| #32 Lý do khoá tài khoản | Bước 4 |
| #30 Tên hiển thị các bước trạng thái | Theo từng giai đoạn có trạng thái đó |

Đã có và khớp: #1 Cơ sở (5, CS3 văn phòng), #2 Phòng học, #3 Môn (10), #4 Khối (K02–K12), #5 Phân loại lớp, #6 Trình độ, #7 Hình
thức học (`OFF`, `ONL`), #9 Nguồn lead (6 loại, 11 nguồn, 14 kênh), #10 Giai đoạn lead (4 + 15), #11 Giai đoạn cơ hội (8 + 49),
#13 Lý do huỷ test (11, nối L5C–L5O), #18 Trạng thái BTVN (5).

## E. Luật mới chỉ cần nhớ khi làm (chưa có code liên quan)

Các luật 12/10 còn lại (R-CRM-09…11, R-TIEN-06…08, 15, 29…34, R-GD-05, 13…17, R-LOP-11…12, R-BUOI-09…10, R-GIO-07, R-GV-11,
13…14, R-CS-02, 03, 07, 13…14, R-BC-01…05, R-LMS-01…05, R-HT-02…05) thuộc giai đoạn 1 trở đi, chưa có bảng hay hàm nào để vênh.

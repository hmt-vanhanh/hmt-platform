# Đối chiếu luật 12/10/2026 với code đã có

Lập khi gộp tài liệu 12/10 vào `docs/spec/` (04, 02, 06) và `docs/design/ban-do-man-hinh.md`. **Chưa sửa code.**
Mỗi dòng: chỗ vênh, file liên quan, nên sửa ở bước nào. Sửa xong dòng nào thì xoá dòng đó; hết thì xoá file.

## A. Cần anh Trường chốt (hai nguồn nói khác nhau)

| # | Nội dung vênh | Nguồn | Em đề xuất |
|---|---|---|---|
| A1 | **Admin duyệt thay** phiếu thu, đảo khoản, yêu cầu buổi (R-HT-01, lịch sử ghi "Admin duyệt thay") **ngược với chốt 10/10** ở PR #7: ADMIN không có quyền Duyệt phiếu thu, kế toán; kế toán vắng thì gán tạm vai trò ACCOUNTANT | spec 04 §12 ↔ `supabase/migrations/20261010000010_ma_tran_quyen.sql`, `007_phan_quyen.test.sql`, `docs/nghiep-vu/phan-quyen.md` mục "Kế toán vắng" | Theo bản mới hơn (12/10): cấp lại quyền Duyệt `RECEIPT`, `ACCOUNTING` cho ADMIN, lịch sử ghi "Admin duyệt thay"; bỏ cách gán tạm ACCOUNTANT. Sửa bằng migration ở bước 4 |
| A2 | Danh mục **Cơ sở là "Khoá"** (không thêm, không ngừng; spec 06 #1) và màn QT-08 chỉ có "Thêm phòng; Ngừng" **ngược với việc đã ghi cho bước 4**: Admin thêm, Ngừng cơ sở trên giao diện | spec 06, bản đồ màn hình ↔ `docs/TIEN-DO.md` | Theo spec 06: bỏ việc quản lý cơ sở trên giao diện; mở cơ sở mới thì làm migration (như CS3) |
| A3 | Màn **CHUNG-08 "Tài khoản bị khoá / tạm khoá"** báo rõ lý do **ngược với chốt 10/10** (PR #7): sai mật khẩu, không có tài khoản, bị khoá đều trả một câu; khoá tạm trả "Đăng nhập tạm thời bị chặn" | bản đồ màn hình ↔ `supabase/functions/_shared/login-rules.ts` | Giữ chốt 10/10 (không lộ tài khoản); CHUNG-08 chỉ còn trường hợp "tạm chặn" và lời dặn liên hệ quản trị |
| A4 | CHUNG-02, CHUNG-03 có **mã dự phòng** cho hai bước; Supabase Auth (TOTP) không có mã dự phòng sẵn | bản đồ màn hình ↔ `src/pages/MfaPage.tsx` | Bỏ mã dự phòng; mất điện thoại thì Admin "Đặt lại hai bước" (QT-02). Hoặc tự làm mã dự phòng (thêm bảng, hàm): cần anh chốt |
| A5 | Tỉnh, phường: spec 06 #29 ghi **143 phường, xã**; đã nạp **126** (anh duyệt 10/10, NQ 1656) | spec 06 ↔ `20261010000003_danh_muc_du_lieu.sql`, `docs/nghiep-vu/lam-sach-du-lieu-cu.md` | Giữ 126, sửa con số trong spec 06 |
| A6 | Loại hoạt động: spec 06 #16 có 5 mục, tên **"Thu tiền"**; đã nạp 6 mục, có **SMS** và tên **"Nhắc thu tiền"** (chốt bước 2) | spec 06 ↔ migration 003 | Giữ bản đã nạp (danh mục mở, đổi được trên QT-07) |
| A7 | **QT-13**: CSKH cấp tài khoản học sinh, đặt lại mật khẩu, khoá; hiện mọi hàm quản trị tài khoản chỉ ADMIN | bản đồ màn hình ↔ `20261010000012_quan_tri_tai_khoan.sql`, Edge Function `admin-users` | Thêm quyền riêng trong ma trận (phân hệ `ACCOUNT`, hành động Tạo/Sửa, chỉ tài khoản học sinh trong cơ sở mình); làm ở giai đoạn 4 cùng cổng Học tập |
| A8 | Bản đồ màn hình dẫn mã luật `S02-*`, `S03-*` và file `HMT_LUAT_CHO_THIET_KE.md`: **không có trong repo** | `docs/design/ban-do-man-hinh.md` | Anh gửi file đó, hoặc bảng `S03-xx` → mục trong spec 03 |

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

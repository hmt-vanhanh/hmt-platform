# Đăng nhập và phân quyền (GĐ0 bước 3): bảng, luật, hàm

Spec: `docs/spec/03-dac-ta-giai-doan-0.md` (Đăng nhập, Phân quyền). Migration `20261010000009`…`012`.
Kiểm thử: `supabase/tests/database/007_phan_quyen.test.sql` (pgTAP), `supabase/functions/_shared/login-rules.test.ts`,
`src/lib/auth/claims.test.ts` (Vitest), `e2e/auth.spec.ts` (Playwright). Chốt với anh Trường 10/10/2026.

## Đăng nhập
- Nhân viên: email + mật khẩu. Học sinh: mã HS + mật khẩu; hệ thống đổi thành email nội bộ
  `<mã HS>@hocsinh.hoamatoan.edu.vn`, **không bao giờ gửi thư** tới địa chỉ này (Edge Function `send-email` bỏ qua).
- Trình duyệt không gọi thẳng Supabase Auth để đăng nhập mà gọi Edge Function `login`:
  1. `app.login_precheck(tên đăng nhập)`: tài khoản bị khoá hay đang khoá tạm thì từ chối.
  2. Gọi Supabase Auth (kèm mã Turnstile chống máy, IP thật của người dùng).
  3. `app.login_record(...)`: ghi `app.login_event` (thành công/sai mật khẩu/bị khoá, IP, trình duyệt);
     sai liên tiếp `login_lock_after_failures` lần thì khoá tạm `login_lock_minutes` phút.
- Không lộ tài khoản: sai tên, sai mật khẩu, tài khoản không có, tài khoản bị khoá đều trả cùng câu
  "Tên đăng nhập hoặc mật khẩu không đúng."; khoá tạm trả "Đăng nhập tạm thời bị chặn, thử lại sau.".
  Tên không có tài khoản cũng bị khoá tạm theo cùng luật (đếm trong `app.login_event`). Tài khoản bị khoá vẫn gọi
  Supabase Auth để thời gian trả lời giống sai mật khẩu, nhưng không bao giờ trả phiên. Lý do thật chỉ ở `app.login_event`.
  Luật nằm ở `decideLogin` (`supabase/functions/_shared/login-rules.ts`).
- Lần đầu đăng nhập bằng mật khẩu tạm (Admin cấp): bắt đổi mật khẩu (`/doi-mat-khau`), rồi
  `app.complete_first_password_change()` (chỉ nhận khi mật khẩu đã thật sự khác mật khẩu tạm).
- ADMIN, ACCOUNTANT bắt buộc xác thực hai bước (TOTP, `/xac-thuc-hai-buoc`); chưa xác thực thì RLS không cho đọc gì.
- Tự đăng xuất khi không thao tác: `staff_idle_logout_minutes`, `teacher_idle_logout_minutes`, `student_idle_logout_minutes`.
- Mật khẩu: tối thiểu `password_min_length`, có chữ và số (`password_require_letter_digit`); Supabase Auth cũng đặt 8 ký tự, chữ + số.
- Quên mật khẩu: code sẵn (`send-email`), chờ cấu hình gửi thư (SMTP/Resend + DNS) mới bật.

## Vai trò và phạm vi
| Vai trò | Phạm vi mặc định | Cổng | Hai bước |
|---|---|---|---|
| ADMIN | Toàn hệ thống | CRM (GV, Học tập: chỉ xem) | Bắt buộc |
| BRANCH_MANAGER | Cơ sở mình | CRM | |
| SALES, CSKH | Cơ sở mình | CRM | |
| ACCOUNTANT | Toàn hệ thống | CRM | Bắt buộc |
| TEACHER, TA | Được phân công | Giáo viên | |
| STUDENT | Chính mình | Học tập | |
| PARENT | (chưa cấp quyền, GĐ4) | | |

Phạm vi xếp từ rộng tới hẹp: Toàn hệ thống > Cơ sở > Được phân công > Của tôi > Chính mình.
Người nhiều vai trò lấy phạm vi rộng nhất trong các vai trò có quyền đó.

## Ma trận quyền `app.permission`
- Một dòng = vai trò × phân hệ (`PERM_MODULE`) × hành động (`PERM_ACTION`: Xem, Tạo, Sửa, Huỷ, Duyệt, Xuất, Giao việc) → phạm vi.
  Không có dòng = không có quyền. Admin sửa qua `app.set_permission` (ghi nhật ký). Phân hệ Quản trị chỉ ADMIN.
- Nạp từ `docs/seed/old_permission_matrix.csv`, đã sửa:
  - "Delete" cũ → Huỷ (không xoá cứng); phạm vi BRANCH → Cơ sở, ALL → Toàn hệ thống.
  - Trưởng cơ sở được Xuất file mọi phân hệ trong cơ sở; mỗi lần xuất ghi `app.export_log`.
  - CSKH giữ quyền lead, cơ hội như cũ.
  - Giáo viên, trợ giảng: phạm vi Được phân công; chấm phiếu test được giao (SALES, BM giao việc).
  - Thêm TA (quyền như giáo viên), STUDENT (Học tập, chính mình).
  - Tách quyền tiền (R-TIEN-01): **chỉ Kế toán** Duyệt phiếu thu (`RECEIPT`) và kế toán (`ACCOUNTING`: khoản tiền vào,
    đảo khoản, phiếu chi); ADMIN, Trưởng cơ sở không duyệt. Trưởng cơ sở chỉ Xem phân hệ Kế toán; vẫn duyệt đơn hàng.
  - Phiếu tái tục (`UPSALE`) không có bước Duyệt; Trưởng cơ sở chỉ Xem, Giao việc. Đơn hàng sinh từ tái tục duyệt như
    đơn thường (`SALES_ORDER`).
- Số dòng mặc định: ADMIN 130 (trừ Duyệt tiền, Duyệt tái tục), BRANCH_MANAGER 107, CSKH 44, SALES 37, ACCOUNTANT 15,
  TEACHER 14, TA 14, STUDENT 3.

## Kế toán vắng: gán tạm vai trò ACCOUNTANT
ADMIN không có quyền duyệt tiền. Khi kế toán vắng:
1. Admin vào quản trị tài khoản, thêm vai trò `ACCOUNTANT` cho người làm thay (giữ vai trò cũ của họ). Người đó phải
   bật xác thực hai bước (ACCOUNTANT bắt buộc) rồi mới duyệt được.
2. Kế toán về: Admin bỏ vai trò `ACCOUNTANT` của người làm thay; mọi phiên của người đó bị đăng xuất, quyền duyệt mất ngay.
3. Cả hai lần gán, bỏ đều ghi nhật ký thao tác (`app.user_role`: ai, lúc nào); phiếu thu (làm ở giai đoạn sau) sẽ ghi người duyệt.

Admin có thể tự gán `ACCOUNTANT` cho mình; luật "giữ ADMIN cuối cùng" vẫn áp: bỏ `ACCOUNTANT` được, bỏ `ADMIN` mà không
còn ADMIN khác thì bị chặn.

## Token và RLS
- Hook `app.custom_access_token_hook` ghi vào token: vai trò, cơ sở, cổng được vào, cổng chỉ xem, cần hai bước,
  phải đổi mật khẩu. Tài khoản bị khoá: hook từ chối cấp token.
- RLS không tin token cho trạng thái khoá: mỗi lần đọc kiểm `app.user_account` → khoá xong token cũ mất tác dụng ngay.
- Thu hồi phiên: token ghi `hmt_session_version`; RLS so với `app.user_account.session_version`. Khoá, bỏ bớt vai trò,
  đổi cơ sở → `app.revoke_user_sessions` tăng số này (mọi token cũ chết ngay) và xoá phiên ở Supabase Auth
  (không làm mới được, phải đăng nhập lại, lúc đó token mang vai trò, cơ sở mới). Chỉ thêm vai trò thì không đăng xuất.
- Luôn còn ít nhất một ADMIN hoạt động (vai trò ADMIN bật, tài khoản không khoá): trigger chặn khoá hay bỏ vai trò
  ADMIN cuối cùng ở mọi đường sửa (`HMT_ADMIN_CUOI_CUNG`).
- Danh mục, Cài đặt, công tắc: người đã đăng nhập (đủ điều kiện) đọc; ghi chỉ qua hàm, cần `ADMIN/SUA`.
- Nhật ký thao tác, nhật ký đăng nhập, nhật ký xuất file: chỉ ADMIN đọc; không ai sửa, xoá.
- Xoá cứng: chỉ ADMIN qua `app.admin_hard_delete` (bản ghi nhập nhầm), bắt buộc lý do, nhật ký chép cả dòng + lý do.

| Hàm | Làm gì | Ai gọi |
|---|---|---|
| `app.current_roles()`, `app.current_branch_id()` | Vai trò, cơ sở của người đang gọi | RLS, hàm |
| `app.current_user_active()` / `current_user_ready()` | Còn hoạt động / đủ điều kiện (không khoá, đã đổi mật khẩu, đủ hai bước) | RLS |
| `app.mfa_satisfied()` | Vai trò bắt hai bước đã xác thực hai bước | RLS |
| `app.permission_scope(phân hệ, hành động)` | Phạm vi rộng nhất được cấp | RLS, hàm |
| `app.has_permission(phân hệ, hành động)` | Có quyền không | RLS, hàm |
| `app.can_see_branch(phân hệ, hành động, cơ sở)` | Được thao tác dữ liệu cơ sở đó không | RLS |
| `app.set_permission(vai trò, phân hệ, hành động, phạm vi)` | Sửa ma trận (NULL = bỏ quyền) | Admin |
| `app.log_export(phân hệ, bộ lọc, số dòng)` | Ghi nhật ký xuất file | Giao diện trước khi xuất |
| `app.admin_hard_delete(bảng, id, lý do)` | Xoá cứng bản ghi nhập nhầm | Admin |
| `app.login_precheck`, `app.login_record` | Kiểm khoá, ghi lần đăng nhập | Edge Function `login` |
| `app.revoke_user_sessions(người)` | Thu hồi mọi phiên (token cũ chết, xoá phiên Auth) | Hàm quản trị tài khoản |
| `app.active_admin_count()` | Số ADMIN còn hoạt động | Trigger giữ ADMIN cuối cùng |

## Quản trị tài khoản
Edge Function `admin-users` (khoá secret chỉ nằm trong Supabase secrets), gọi bằng token của Admin; mỗi việc gọi hàm DB
kiểm quyền `app.assert_account_admin()`:

| Việc | Hàm DB | Ghi chú |
|---|---|---|
| Tạo tài khoản | `app.admin_create_account` | Cấp mã NV/GV/TG mới hoặc giữ mã cũ; học sinh bắt buộc mã HS; bắt đổi mật khẩu lần đầu |
| Đổi vai trò | `app.admin_set_roles` | Ít nhất một vai trò; bỏ bớt vai trò thì đăng xuất mọi phiên; không bỏ ADMIN cuối cùng |
| Đổi cơ sở | `app.admin_set_branch` | Đăng xuất mọi phiên |
| Khoá / mở khoá | `app.admin_set_locked` | Bắt buộc lý do; không tự khoá mình; không khoá ADMIN cuối cùng; đăng xuất mọi phiên; Supabase Auth cấm đăng nhập |
| Đặt lại mật khẩu | `app.admin_mark_password_reset` | Bắt đổi lần đầu |

Admin đầu tiên của bản chạy thật: anh Trường tạo bằng workflow `bootstrap-admin` ở `hmt-deploy` (xem `deploy/README.md`).

## Tài khoản giả (thử nghiệm, local, CI)
`npm run db:seed-users` (`scripts/seed-users.ts`): 13 tài khoản `@thu.hoamatoan.invalid` ở CS1 và CS5, mỗi vai trò ít nhất
một, thêm `kiem.cs5` (BM + SALES), `khoa.cs5` (bị khoá), học sinh `HS900001` (phải đổi mật khẩu). Mật khẩu chung lấy từ
biến `SEED_PASSWORD`, không ghi trong repo. Script từ chối chạy nếu DB không có dữ liệu giả (chặn chạy nhầm trên bản chạy thật).

## Cần chốt ở giai đoạn 3
- **Giáo viên, trợ giảng xem được trường nào của học sinh, phụ huynh.** Ma trận hiện chỉ cho Xem `STUDENT` trong phạm vi
  Được phân công (học sinh lớp mình), chưa chia theo trường; GĐ0 chưa có bảng học sinh, phụ huynh.
  Đề xuất: giáo viên thấy tên, mã HS, lớp, khối, trường học, ghi chú học tập; **không thấy số điện thoại, địa chỉ,
  email của phụ huynh** (liên lạc phụ huynh qua CSKH). Cách làm: giáo viên đọc qua view hoặc hàm chỉ có các trường được
  phép, không đọc thẳng bảng. Anh chốt khi làm GĐ3.

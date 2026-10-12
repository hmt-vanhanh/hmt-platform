# Yêu cầu cho Claude Code: Giai đoạn 0, bước 1 (Hạ tầng)

Dán nguyên phần dưới đây vào Claude Code, mở trong thư mục `~/Developer/hmt-platform`.

---

Chào bạn. Đây là dự án HMT Platform, làm lại từ đầu CRM, LMS và app giáo viên của trung tâm Hòa Ma Toán. Trước khi làm gì, đọc hết `CLAUDE.md`, `docs/spec/01-tong-quan.md`, `docs/spec/03-dac-ta-giai-doan-0.md`.

**Việc lần này: Giai đoạn 0, bước 1, Hạ tầng.** Chưa làm bảng nghiệp vụ, đăng nhập hay phân quyền (đó là bước 2, 3).

## Cần có khi xong
1. Repo `hmt-platform` (GitHub, riêng tư) với Next.js App Router + TypeScript strict + Tailwind, ESLint, Prettier, Vitest, Playwright. Ba đường dẫn trống `/crm`, `/gv`, `/hoc` và trang chủ hiển thị tên môi trường (Thử nghiệm / Chạy thật) cùng trạng thái kết nối cơ sở dữ liệu.
2. Supabase CLI: chạy được local (`supabase start`), thư mục `supabase/migrations/` với migration đầu tiên tối thiểu (schema `app`, bảng `app.system_info` để trang chủ đọc thử, RLS bật), `supabase/seed.sql`, một bài pgTAP mẫu kiểm RLS của bảng đó.
3. Hai Supabase project: `hmt-staging` và `hmt-prod`, vùng Singapore. Migration chạy giống nhau ở hai nơi.
4. GitHub Actions:
   - Mỗi PR: lint, typecheck, Vitest, `supabase db reset` + `supabase test db`, Playwright (máy tính + điện thoại), và một bước dò số nghiệp vụ viết cứng (bản đầu có thể đơn giản, ghi rõ cách nới/siết).
   - Gộp vào `main`: áp migration lên `hmt-staging`, triển khai bản thử nghiệm.
   - Đưa lên chạy thật: workflow chạy tay, dùng GitHub Environment `production` **bắt buộc anh Trường duyệt**, áp migration lên `hmt-prod` rồi triển khai bản chạy thật.
5. Vercel: bản xem trước cho mỗi PR (nối `hmt-staging`), bản thử nghiệm tại `thu.hoamatoan.edu.vn`, bản chạy thật tại `app.hoamatoan.edu.vn`. Biến môi trường tách theo môi trường; `service_role` key chỉ ở phía máy chủ.
6. `.env.example`, `.gitignore` chặn mọi `.env*` khác, `README.md` ngắn: cài đặt, chạy local, chạy kiểm thử, quy trình đưa code lên. Cập nhật mục "Lệnh hay dùng" trong `CLAUDE.md`.
7. Thử đủ một vòng: một thay đổi nhỏ đi từ nhánh → PR → CI xanh → `main` → thử nghiệm → duyệt → chạy thật.

## Cách làm
1. **Chưa code.** Đọc tài liệu, rồi gửi anh Trường:
   - Kế hoạch các bước, phiên bản các công cụ định dùng (bản ổn định hiện hành, kiểm tài liệu chính thức chứ không đoán).
   - Cách bạn đề xuất nối Vercel với hai môi trường và bước duyệt chạy thật; nêu lựa chọn khác nếu có và vì sao chọn cách này.
   - **Danh sách việc anh Trường phải tự làm**, theo thứ tự, mỗi việc ghi rõ bấm ở đâu: tài khoản, gói trả phí, tạo project, lấy khoá nào dán vào đâu (GitHub Secrets, Vercel), bản ghi DNS nào cần thêm cho `hoamatoan.edu.vn`. Không bao giờ bảo anh dán khoá vào khung chat.
2. Anh OK thì làm, commit nhỏ trên nhánh `feat/gd0-ha-tang`.
3. Xong thì báo: anh cần kiểm gì (đường link, thao tác), cái gì chưa làm được và vì sao.

## Lưu ý
- Máy anh Trường là Mac. Supabase local cần Docker Desktop; nếu chưa có thì đưa vào danh sách việc anh tự làm.
- Thư mục `docs/seed/` là danh mục xuất từ Config cũ, để bước 2 dùng; bước này chưa đụng tới.
- Thư mục `docs/spec/` là đặc tả; không sửa nội dung nghiệp vụ trong đó, thấy chỗ mâu thuẫn thì hỏi.

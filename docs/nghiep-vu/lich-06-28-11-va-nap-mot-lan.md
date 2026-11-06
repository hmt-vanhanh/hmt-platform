# Lịch 06/11 đến 28/11, "cổng CRM xong" và diễn tập nạp một lần (06/11/2026)

Anh đổi kế hoạch dữ liệu 06/11: **dừng nạp dữ liệu khách hàng thật** (Cơ hội, Phụ huynh, Học sinh, ghi danh, số dư, nợ đầu kỳ) cho tới khi cổng CRM xong, sau đó **nạp một lần** vào ngày anh chốt. Mốc 10/11 "nạp dữ liệu, nhân viên dùng tuyển sinh" bỏ. Giữ nguyên màn Nhập, hàm nạp, bộ chuyển Cơ hội, quy tắc năm sinh, ngoại lệ R-CRM-03 và nối theo SĐT. **Ngoại lệ:** vẫn nạp tài khoản nhân sự sớm (110 người theo bộ chuyển hiện tại) để nhân viên đăng nhập thử, lộ lỗi đăng nhập, xác thực hai bước, phân quyền trên bản thật.
Bản chạy thật **không cập nhật 07/11**: cập nhật một lần cùng B2 khoảng 12/11 (kiểm hạ tầng, đăng nhập Admin, nạp nhân sự, chưa nạp khách hàng). Tag bản chạy thật sinh sau khi B2 xong.

## 1. Kế hoạch từng ngày (giờ-ước, thang đã dùng từ đầu; công suất đo khoảng 25 đến 30 giờ-ước mỗi ngày)

| Ngày | Việc | Giờ-ước |
|---|---|---|
| 06/11 | Gộp #175 (khi anh OK); bộ chuyển Người dùng (xong); B2 bài pgTAP phiếu thu; PR tài liệu cuối ngày | 14 |
| 07/11 | B2 giao diện: TC-03 tạo từ đơn, TC-02 bản ghi, TC-01 danh sách | 18 |
| 08/11 | B2 giao diện: TC-04 hàng chờ kế toán, TC-05 duyệt, TC-06 huỷ, TC-07 in biên nhận; bộ lọc **Chờ ghi danh**, cờ đủ cọc, giờ đã cấp (R-TIEN-20, 21) | 20 |
| 09/11 | B2 e2e, sửa lỗi, mở PR B2; màn Người dùng nút **Tạo** và **Sửa email** (khung đợt 1 trước 09/11) | 24 |
| 10/11 | Nhóm A (bỏ hai ô thanh toán khỏi Đơn hàng), vượt trần chỉ cảnh báo, chip chiết khấu; màn Danh mục | 24 |
| 11/11 | Màn Bảng giá, Gói bán (khung đợt 2 trước 11/11); BH03_in (che SĐT chỉ ở bản in) | 22 |
| 12/11 | **Cập nhật bản chạy thật (anh làm qua `hmt-deploy`, kèm B2, nạp 110 tài khoản nhân sự)**; ưu đãi linh hoạt (mặc định 5%); nạp Số dư sổ chỉ đọc; màn Cơ sở và phòng học | 26 |
| 13 đến 14/11 | Đăng nhập bằng tên đăng nhập; giờ lưới lịch 7 đến 21, thời lượng lịch hẹn, phiếu test thành tham số; chỉnh màn Nhập theo khung Design, nút **Tải file mẫu**; Thu nợ đầu kỳ và "Dùng số dư" | 34 |
| 15 đến 21/11 | Đào tạo: lớp, thời khoá biểu, ghi danh, buổi học, điểm danh (phần tối thiểu), nối ghi danh với phiếu thu | 190 |
| 22 đến 25/11 | Cổng giáo viên: lịch dạy, việc cần làm, điểm danh, nhận xét buổi, BTVN | 110 |
| 26 đến 28/11 | Aftersale tối thiểu: lõi ticket, SLA, màn cấu hình, ticket giáo viên, phiếu 1 (cập nhật hồ sơ); phiếu 2 đến 4 nếu Đào tạo đủ | 80 |
| **Cộng** | | **562** |

Nhu cầu đầy đủ ước 520 đến 780 giờ-ước so với công suất khoảng 690 (23 ngày): **sát trần**. Đào tạo, Cổng giáo viên, Aftersale là phần có khả năng không xong hết; cam kết tối thiểu như đã chốt, phần còn lại ghi "làm tay" hoặc sau 28/11. Nếu chạy hai phiên song song sau 12/11 (anh quyết sau khi xem phút CI) thì Đào tạo và Cổng giáo viên có thể xong trọn.

## 2. "Cổng CRM xong": điều kiện để anh chốt ngày nạp một lần

Cổng xong khi **tất cả** các mục sau đạt (em báo từng mục khi xong, anh chốt ngày dựa trên danh sách này):

1. **Tuyển sinh** (đã xong): Lead, Cơ hội, Lịch hẹn, Phiếu test; màn Nhập có loại Người dùng, Cơ hội, Phụ huynh, Học sinh.
2. **Bán hàng**: báo giá, đơn hàng, nhóm A, vượt trần chỉ cảnh báo, chip chiết khấu, ưu đãi linh hoạt, BH03_in. (Voucher hoãn sau 28/11, không thuộc cổng.)
3. **Thu chi**: phiếu thu B2 chạy thật trên bản chạy thật với Trưởng cơ sở CS5 đã có người, hai bước duyệt đã thử; Thu nợ đầu kỳ; "Dùng số dư"; sổ số dư.
4. **Đào tạo**: lớp, ghi danh, buổi, điểm danh (phần tối thiểu); **ghi danh chặn cơ hội còn dấu thiếu thông tin em**; bộ lọc "Chờ ghi danh" dùng được.
5. **Cấu hình nhập tay xong trên bản chạy thật**: Gói bán, Bảng giá, Chiết khấu, Điều khoản thanh toán, Cơ sở và phòng học, Danh mục, Công tắc tính năng (danh sách "anh phải nhập" ở mục 4 dưới đây).
6. **Tài khoản nhân sự đã nạp** (110 người), nhân viên đã đăng nhập thử: đăng nhập, xác thực hai bước, phân quyền, đặt lại mật khẩu chạy đúng; lỗi lộ ra đã sửa.
7. **Bộ chuyển và nối**: bộ chuyển Cơ hội (xong), Phụ huynh, Học sinh, Ghi danh, Số dư (viết khi anh chốt ngày); **bảng ghép 7 người phụ trách Cơ hội** với tài khoản nhân sự; chức năng nối Phụ huynh, Học sinh theo SĐT đã làm.
8. **Diễn tập đầy đủ xong** trên staging bằng dữ liệu giả lớn, đạt tiêu chí mục 3.
9. **Sao lưu đêm** của bản chạy thật chạy được và đã khôi phục thử (anh làm).

Không thuộc cổng (làm sau): voucher, Aftersale phiếu nhóm B, C, báo cáo, Cổng học tập.

## 3. Diễn tập nạp đầy đủ trên staging bằng dữ liệu giả lớn

Mục tiêu: nạp một lần trên bản thật chỉ chạy đúng thứ tự đã tập, không bất ngờ.

1. **Dữ liệu giả** (không bao giờ dùng dữ liệu thật ở staging): em sinh file CSV cùng định dạng với file thật, quy mô bằng hoặc lớn hơn (Người dùng khoảng 120; Cơ hội 500 đến 5.000; Phụ huynh, Học sinh theo khối lượng thật; ghi danh; số dư), trộn đủ tình huống: dòng hợp lệ, trùng, lỗi từng loại, L5 trở lên thiếu thông tin em, SĐT trùng phụ huynh có sẵn, người phụ trách không có tài khoản.
2. **Thứ tự nạp** (cố định, ghi vào tài liệu): Người dùng, Phụ huynh, Học sinh, Cơ hội (nối theo SĐT), Ghi danh, Số dư, Nợ đầu kỳ. Mỗi loại: xem trước, đọc báo cáo, nạp thật, tải dòng lỗi, nạp lại đúng file (toàn bỏ qua).
3. **Đo**: thời gian mỗi lô (tối đa `import_max_rows` mỗi lần), EXPLAIN các câu chính trên dữ liệu lớn, dung lượng DB (giới hạn 500 MB), băng thông.
4. **Kiểm** sau nạp: đếm khớp (số dòng nguồn, nạp, trùng, lỗi); không còn cơ hội L5 trở lên thiếu thông tin em mà chưa có dấu; phụ huynh không trùng SĐT; nối Phụ huynh, Học sinh theo SĐT đúng và liệt kê các khớp mơ hồ; tài khoản đăng nhập thử được.
5. **Hoàn tác**: câu SQL xoá sạch dữ liệu diễn tập trên staging (em soạn, anh chạy); tập hai lần.
6. **Tiêu chí đạt**: hai lần diễn tập liên tiếp cho cùng kết quả đếm; không lỗi hệ thống; mỗi lô dưới 2 phút; không dòng nào mất.
7. **Trên bản chạy thật**: nạp thử 3 dòng thật mỗi loại, anh kiểm, rồi nạp toàn bộ; đối chiếu số dòng với `app.import_log`.

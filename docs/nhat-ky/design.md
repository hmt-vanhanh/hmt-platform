# Nhật ký Design (cập nhật 18/11/2026, bàn giao sang tài khoản `lead.vanhanh.hmt`)

## 1. Canvas hiện có (tất cả đang riêng tư, anh Share tay)
| Canvas | Link | Phiên bản trên mạng | Thư mục repo | Ghi chú |
|---|---|---|---|---|
| HMT Platform (canvas chuẩn, v146) | claude.ai/artifact/KvsUknP8PTirpsVh8utRTR | 1793854902-9933 | `design/hmt-canvas-9933/` | Khớp repo |
| HMT Bán hàng và Thu chi · bổ sung | claude.ai/artifact/Sa333Q5NaWi2Hy4MSKAhvC | 1794297023-3b61 | `design/hmt-canvas-abea/` | Bản trên mạng mới hơn repo |
| HMT Đào tạo và Giáo viên | claude.ai/artifact/2o4UUZQ7YSJH1f9EiUaxvY | 1794298939-2a56 | `design/hmt-canvas-9189/` | Mới hơn repo |
| HMT Quản trị và Nạp dữ liệu · bổ sung | claude.ai/artifact/2jCNhdhLhCnnTUmcjVKLnZ | 1794970180-b76d | `design/hmt-canvas-dc47/` | Mới hơn repo |
| «HMT Platform» bản cũ (P0 v5, P3) | claude.ai/artifact/Bkwem5GSTstu5TYMYpaoCp | 1794829248-0a20 | `design/hmt-p3/`, `design/hmt-p0-p2/` | Chưa rõ còn dùng không |
| Design System (chưa có file riêng) | claude.ai/artifact/GKnApcJHhRXpJvfMmUGxd2 | 1794829187-2ebd | `design/nguon-canvas/ds-hmt/` | Chưa chắc là bản thật |
| Khung tạo canvas mới (loại Design) | claude.ai/artifact/QKN21svewxgyPb6SYRqWnd | | | Loại có sẵn |

Không còn thấy: P5a, P5b cũ, canvas gộp cũ (RkrASNia…), hệ thống thiết kế cũ (3Yco5qmV…). Các bản trong `design/hmt-canvas-fcd1/` và `design/nguon-canvas/` giữ để đối chiếu.

## 2. Tình trạng màn
- **Đã vẽ:** P0 khuôn K01–K14, P1 đăng nhập, P2 cấu hình và phân quyền, P3 tuyển sinh, P4 khách hàng, P5a Bán hàng và Thu chi, P5b Đào tạo, Giáo viên, Buổi, Aftersale; QT-18, QT-02, QT-03, QT-07, QT-08, QT-09, CH-01, CH-03 (canvas dc47).
- **Bản NHÁP, chưa làm:** 23 khung GV07b_*, GV08b_* (canvas 9189).
- **6 màn đang chờ Design, chưa có khung nào trong repo: CHUNG-15 (có bản điện thoại), BC-08, BC-09, CH-05, CH-06, CH-07.** Không thấy canvas hay bản nháp đã bắt đầu.

## 3. Câu hỏi chờ anh «OK» (kèm đề xuất mặc định)
Danh sách đầy đủ ở mục 4 của bản 19/10 (xem lịch sử git). Nhóm chính, mặc định: menu con của Đào tạo giữ như bản đồ màn hình; nút Xuất chỉ cho vai trò có quyền; chặn môn theo khối dùng khối của gói bán; K12, K14 giữ như P0 cho tới khi anh duyệt đổi.

## 4. Luật làm việc
- Chỉ dùng hệ thống thiết kế HMT và khuôn P0 K01–K14. Không thêm trường, nút, cột ngoài bản đồ màn hình và luật.
- Thiếu khuôn: DỪNG màn đó, báo (tên màn, mã, khuôn gần nhất, chỗ thiếu).
- Khi vênh: quyết định nghiệp vụ 04/11 (spec 04 mục 14) > luật `docs/spec/` > quyết định thiết kế 13/10 > canvas đã chốt > bản đồ màn hình > gói thiết kế.
- Chỉ dữ liệu giả; chữ tiếng Việt; tiền 9.504.000 đ; ngày dd/mm/yyyy.
- Anh sửa một màn thì liệt kê màn liên quan và hỏi trước.
- Chỉ đóng gói khi anh nói. Chỉ đăng canvas sau «OK ĐĂNG».

## 5. Cách xuất bản
Công cụ Artifact: `url` = link canvas (phải đọc `read` trước, tài khoản phải có quyền sửa), `root` = thư mục chứa `project/`, `file_path` = `project/canvas.json`, `files` = các `.dc.html` mới hoặc đổi. Canvas mới: `type_url` loại Design. Mỗi khung là một `.dc.html`, giữ dòng `<script src="./support.js">`, gốc có `data-ix="root"`.

## 6. Việc đầu tiên của chat Design mới
Đọc `00_DOC_TRUOC.md`, `GHI_CHU_*` của từng canvas, `docs/design/ban-do-man-hinh.md`, rồi hỏi anh có vẽ 6 màn chờ không (đề xuất thứ tự: CHUNG-15, CH-05, CH-06, CH-07, BC-08, BC-09). Trước đó kiểm các canvas trên mạng mới hơn repo và hỏi anh có lưu nguồn mới vào repo không.

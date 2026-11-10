-- Q-262 (Code 2, 10/11/2026): bật công tắc tính năng VAN_HANH_LOP (Vận hành lớp: ghi danh, lớp, buổi, điểm danh) cho cơ sở CS5.
-- Lý do: hàm nạp dữ liệu đào tạo (app.import_training_records) kiểm công tắc của cơ sở trong file; CS5 chạy trước. Nạp 17/11/2026.
-- Cờ lưu ở bảng app.feature_flag (phân hệ × cơ sở). Migration này áp lên MỌI môi trường nó được áp tới: staging khi gộp vào main,
-- bản chạy thật khi anh Trường chạy workflow bản chạy thật. Chỉ bật, chạy lại không lỗi và không nhân đôi dòng.
-- Cơ sở khác KHÔNG bật ở đây; thêm sau khi anh Trường xác nhận cơ sở đó có trong file nạp.
-- Chạy sau migration 109 (GV-06).
insert into app.feature_flag (module_code, branch_id, enabled)
select 'VAN_HANH_LOP', b.id, true
  from app.branch b
 where b.code = 'CS5'
on conflict (module_code, branch_id) do update set enabled = true;

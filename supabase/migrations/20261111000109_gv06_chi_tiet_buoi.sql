-- GV-06 (Code 2, 10/11/2026): thêm thông tin buổi và các dòng nội dung vào app.session_overview để màn GV-04, GV-06 tải bằng một lần gọi.
-- Luật: R-GV-08 (chỉ buổi của mình), R-GV-13 (không thông tin phụ huynh, học phí), R-V2-35 (BTVN trống = không giao).
-- Chạy sau migration 107 (thay hàm của 107, giữ nguyên các trường cũ).

-- app.session_overview(buổi): tiến độ các bước của một buổi cho GV-04, GV-06.
-- Ai gọi: giáo viên, trợ giảng của buổi, hoặc vận hành có quyền Điểm danh · Xem. Kết quả: json gồm
-- thông tin buổi (lớp, môn, số buổi, ngày, giờ, loại), tiến độ điểm danh, các dòng nội dung đang dùng, BTVN, hạn hoàn tất, lý do chưa Done.
create or replace function app.session_overview(p_session_id uuid)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  c app.class;
  v_total integer;
  v_marked integer;
  v_homework text;
  v_lines jsonb;
begin
  s := app.assert_session_access(p_session_id, 'ATTENDANCE', 'XEM');
  select * into c from app.class where id = s.class_id;
  select count(*), count(teacher_status_code) into v_total, v_marked
    from app.session_attendance where session_id = s.id and is_active;
  select coalesce(jsonb_agg(l.line_text order by l.sort_order), '[]'::jsonb) into v_lines
    from app.session_content_line l where l.session_id = s.id and l.is_active;
  select homework_text into v_homework from app.session_content where session_id = s.id;
  return jsonb_build_object(
    'session_id', s.id, 'status_code', s.status_code, 'type_code', s.type_code,
    'class_code', c.code,
    'subject_name', (select ci.name from app.catalog_item ci where ci.catalog_code = 'SUBJECT' and ci.code = c.subject_code),
    'session_no', s.session_no, 'session_date', s.session_date, 'start_time', s.start_time, 'end_time', s.end_time,
    'attendance_total', v_total, 'attendance_marked', v_marked,
    'content_lines', jsonb_array_length(v_lines), 'has_content', jsonb_array_length(v_lines) > 0,
    'lines', v_lines, 'homework_text', v_homework,
    'deadline_at', app.session_ends_at(s.id) + make_interval(hours => app.get_setting_int('teacher_session_complete_hours', s.branch_id)::integer),
    'pending_reason', case when s.status_code = 'DONE' then null else app.session_pending_reason(s.id) end);
end;
$$;

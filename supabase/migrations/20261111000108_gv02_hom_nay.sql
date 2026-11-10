-- GV-02 Hôm nay (cổng giáo viên): buổi dạy trong ngày hôm nay (giờ Việt Nam, R-HT-07) của người đang đăng nhập, và việc sắp trễ hạn của các buổi đó.
-- Luật: R-V2-37 (GV-02 chỉ hiện buổi trong ngày; buổi đã quá hạn không hiện ở đây, xem GV-12), R-GV-05 (hạn hoàn tất = giờ kết thúc cộng
-- tham số teacher_session_complete_hours), R-GV-08 và R-GV-09 (giáo viên, trợ giảng chỉ thấy buổi được phân công).
--
-- app.teacher_today(): ai gọi cũng được, chỉ trả buổi mà chính người gọi là giáo viên hoặc trợ giảng.
-- app.teacher_today_at(p_now): cùng việc nhưng "bây giờ" do người gọi đặt, để kiểm thử không phụ thuộc giờ chạy. NỘI BỘ: không cấp cho giao diện.
-- Kết quả: {today, sessions[], urgent[], next_session}.
--   sessions: các buổi của hôm nay (không kể buổi huỷ, buổi đã thay), theo giờ bắt đầu.
--   urgent: buổi hôm nay đã kết thúc, chưa Done, hạn hoàn tất còn phía trước (chưa quá hạn), theo hạn gần nhất trước.
--   next_session: buổi gần nhất sau hôm nay (khi hôm nay không có buổi nào), hoặc null.
-- Dấu Đúng hạn / Trễ hạn của R-GV-05 chưa có cột lưu trong cơ sở dữ liệu nên chưa trả; sẽ thêm khi làm bước hoàn tất ở GV-04 đến GV-09.
create or replace function app.teacher_today_at(p_now timestamptz)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  v_uid uuid := auth.uid();
  v_today date := (p_now at time zone 'Asia/Ho_Chi_Minh')::date;
  v_sessions jsonb;
  v_urgent jsonb;
  v_next jsonb;
begin
  if v_uid is null then
    perform app.raise_error('HMT_KHONG_CO_QUYEN', 'Chưa đăng nhập.');
  end if;

  -- Luật R-V2-37, R-GV-08: buổi của hôm nay mà chính người gọi được phân công.
  with s as (
    select x.id, x.branch_id, x.session_date, x.start_time, x.end_time, x.session_no, x.status_code, x.type_code,
           c.code as class_code, sub.name as subject_name, lv.name as level_name, ct.name as class_type_name, ct.code as class_type_code,
           r.name as room_name, ty.name as type_name,
           ((x.session_date + x.end_time)::timestamp at time zone 'Asia/Ho_Chi_Minh') as ends_at
      from app.class_session x
      join app.class c on c.id = x.class_id
      join app.catalog_item sub on sub.catalog_code = c.subject_catalog and sub.code = c.subject_code
      join app.catalog_item ct on ct.catalog_code = c.class_type_catalog and ct.code = c.class_type_code
      left join app.catalog_item lv on lv.catalog_code = c.level_catalog and lv.code = c.level_code
      left join app.room r on r.id = x.room_id
      join app.catalog_item ty on ty.catalog_code = x.type_catalog and ty.code = x.type_code
     where x.session_date = v_today
       and v_uid in (x.teacher_id, x.assistant_id)
       and x.status_code in ('NHAP', 'DA_CHOT', 'DONE')
  )
  select coalesce(jsonb_agg(jsonb_build_object(
           'id', s.id, 'start_time', to_char(s.start_time, 'HH24:MI'), 'end_time', to_char(s.end_time, 'HH24:MI'),
           'class_code', s.class_code, 'subject_name', s.subject_name, 'level_name', s.level_name, 'class_type_name', s.class_type_name,
           'session_no', s.session_no, 'room_name', s.room_name, 'type_code', s.type_code, 'type_name', s.type_name,
           'done', s.status_code = 'DONE',
           'deadline_at', s.ends_at + make_interval(hours => app.get_setting_int('teacher_session_complete_hours', s.branch_id)))
         order by s.start_time, s.id), '[]'::jsonb)
    into v_sessions from s;

  -- Luật R-GV-05, R-V2-37: sắp trễ hạn = đã kết thúc, chưa Done, hạn còn phía trước. Quá hạn rồi thì không hiện (GV-12).
  select coalesce(jsonb_agg(e order by e ->> 'deadline_at'), '[]'::jsonb) into v_urgent
    from jsonb_array_elements(v_sessions) e
   where not (e ->> 'done')::boolean
     and (((v_today::text || ' ' || (e ->> 'end_time'))::timestamp at time zone 'Asia/Ho_Chi_Minh') <= p_now)
     and (e ->> 'deadline_at')::timestamptz > p_now;

  -- Hôm nay không có buổi nào: báo buổi tiếp theo (nếu có).
  if jsonb_array_length(v_sessions) = 0 then
    select jsonb_build_object('date', x.session_date, 'start_time', to_char(x.start_time, 'HH24:MI')) into v_next
      from app.class_session x
     where x.session_date > v_today and v_uid in (x.teacher_id, x.assistant_id) and x.status_code in ('NHAP', 'DA_CHOT')
     order by x.session_date, x.start_time
     limit 1;
  end if;

  return jsonb_build_object('today', v_today, 'sessions', v_sessions, 'urgent', v_urgent, 'next_session', v_next);
end;
$$;
revoke all on function app.teacher_today_at(timestamptz) from public, anon, authenticated;

create or replace function app.teacher_today()
returns jsonb
language sql
stable
security definer
set search_path = ''
as $$
  select app.teacher_today_at(now());
$$;
revoke all on function app.teacher_today() from public, anon;
grant execute on function app.teacher_today() to authenticated;

-- Chỉ mục: không thêm; truy vấn dùng class_session_teacher_idx và class_session_assistant_idx (teacher_id/assistant_id, session_date) có sẵn từ migration 100.

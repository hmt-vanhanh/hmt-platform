-- GV-02 Hôm nay (migration 107): app.teacher_today(). Luật: R-V2-37 (chỉ buổi trong ngày; buổi quá hạn không hiện), R-GV-05 (hạn = giờ kết thúc
-- cộng teacher_session_complete_hours), R-GV-08, R-GV-09 (giáo viên, trợ giảng chỉ thấy buổi được phân công). Dữ liệu giả.
-- Chú ý giờ: buổi "đã kết thúc" đặt 00:00-00:01 và buổi "chưa kết thúc" đặt 23:58-23:59 giờ Việt Nam; bài kiểm hạn dùng hạn 72 giờ (còn hạn)
-- và hạn 1 giờ (hết hạn nếu chạy sau 01:01 giờ Việt Nam).
begin;
create extension if not exists pgtap with schema extensions;
select no_plan();

create function pg_temp.claims(p_user uuid, p_aal text) returns void language plpgsql security definer as $$
declare v_result jsonb;
begin
  v_result := app.custom_access_token_hook(jsonb_build_object('user_id', p_user,
                'claims', jsonb_build_object('sub', p_user, 'role', 'authenticated', 'aal', p_aal)));
  perform set_config('request.jwt.claims', (v_result -> 'claims')::text, true);
end $$;
create function pg_temp.sudo(p_sql text) returns void language plpgsql security definer as $$
begin execute p_sql; end $$;
create function pg_temp.err(p_sql text) returns text language plpgsql as $$
declare v_hint text; v_state text;
begin
  execute p_sql;
  return null;
exception when others then
  get stacked diagnostics v_hint = pg_exception_hint, v_state = returned_sqlstate;
  return case when v_hint like 'HMT\_%' then v_hint else v_state end;
end $$;
grant execute on all functions in schema pg_temp to public;

create temp table u (key text primary key, id uuid not null default gen_random_uuid());
insert into u (key) values ('gv1'), ('gv2'), ('gv3'), ('admin');
grant select on u to authenticated;
insert into auth.users (id, aud, role, email) select id, 'authenticated', 'authenticated', key || '@gv02.hoamatoan.invalid' from u;
insert into app.user_account (id, display_name, login_name, branch_id, must_change_password)
select u.id, 'Giả ' || u.key, u.key || '@gv02.hoamatoan.invalid', (select id from app.branch where code = 'CS1'), false from u;
insert into app.user_role (user_id, role_code)
select u.id, case when u.key = 'admin' then 'ADMIN' else 'TEACHER' end from u;
update app.user_role set is_active = false where role_code = 'ADMIN' and is_active and user_id not in (select id from u);
select pg_temp.sudo($$insert into app.feature_flag (module_code, branch_id, enabled) select 'VAN_HANH_LOP', id, true from app.branch where code = 'CS1'
  on conflict (module_code, branch_id) do update set enabled = true$$);
create function pg_temp.uid(p_key text) returns uuid language sql stable as $$ select id from u where key = p_key $$;
create function pg_temp.today() returns date language sql stable as $$ select (now() at time zone 'Asia/Ho_Chi_Minh')::date $$;
create function pg_temp.noon() returns timestamptz language sql stable as $$ select (pg_temp.today() + time '12:00') at time zone 'Asia/Ho_Chi_Minh' $$;

-- Một lớp (tạo qua hàm nghiệp vụ, bắt đầu thứ Hai tuần sau để không sinh buổi hôm nay), rồi chèn buổi thẳng bằng quyền cao (kiểm hàm đọc).
create temp table cl (id uuid);
grant all on cl to public;
select pg_temp.claims(pg_temp.uid('admin'), 'aal2');
set local role authenticated;
insert into cl select (app.create_class(jsonb_build_object('branch_id', (select id from app.branch where code = 'CS1'), 'year_code', '2627',
  'subject_code', 'TOAN', 'grade_code', 'K08', 'class_type_code', 'CB', 'level_code', 'A', 'max_students', 0,
  'start_date', (date_trunc('week', current_date) + interval '14 days')::date, 'total_sessions', 5,
  'slots', jsonb_build_array(jsonb_build_object('weekday', 1, 'start_time', '18:00', 'end_time', '19:30', 'repeat_weeks', 1,
     'first_date', (date_trunc('week', current_date) + interval '14 days')::date, 'teacher_id', pg_temp.uid('gv1'))))) ->> 'id')::uuid;
reset role;
create function pg_temp.mk(p_no integer, p_date date, p_start time, p_end time, p_teacher text, p_assistant text, p_status text, p_type text)
returns void language plpgsql security definer as $$
begin
  insert into app.class_session (class_id, branch_id, session_no, session_date, start_time, end_time, teacher_id, assistant_id, status_code, type_code)
  values ((select id from cl), (select id from app.branch where code = 'CS1'), p_no, p_date, p_start, p_end,
          case when p_teacher is null then null else pg_temp.uid(p_teacher) end, case when p_assistant is null then null else pg_temp.uid(p_assistant) end,
          p_status, p_type);
end $$;
-- gv1: A (08:00-09:00) và F (07:00-08:00, gv1 là trợ giảng) đã kết thúc chưa Done; B (18:00-19:30) chưa kết thúc; C (09:00-10:00) đã Done; D bị huỷ;
-- H là hôm qua. gv2: E. gv3: chỉ có buổi ngày mai.
select pg_temp.mk(101, pg_temp.today(), '08:00', '09:00', 'gv1', null, 'DA_CHOT', 'CHINH');
select pg_temp.mk(102, pg_temp.today(), '18:00', '19:30', 'gv1', null, 'DA_CHOT', 'CHINH');
select pg_temp.mk(103, pg_temp.today(), '09:00', '10:00', 'gv1', null, 'DONE', 'CHINH');
select pg_temp.mk(104, pg_temp.today(), '10:00', '11:00', 'gv1', null, 'HUY_KHONG_PHI', 'CHINH');
select pg_temp.mk(105, pg_temp.today(), '07:00', '08:00', 'gv2', 'gv1', 'DA_CHOT', 'BO_TRO');
select pg_temp.mk(106, pg_temp.today(), '07:30', '08:30', 'gv2', null, 'DA_CHOT', 'CHINH');
select pg_temp.mk(107, pg_temp.today() + 1, '18:00', '19:30', 'gv3', null, 'NHAP', 'CHINH');
select pg_temp.mk(108, pg_temp.today() - 1, '18:00', '19:30', 'gv1', null, 'DA_CHOT', 'CHINH');
-- Hạn 72 giờ: mọi buổi đã kết thúc hôm nay còn hạn.
select pg_temp.sudo($$update app.setting_def set value = '72' where key = 'teacher_session_complete_hours'$$);

-- Đặt người gọi bằng claims rồi gọi hàm "tại giờ" (hàm nội bộ, chạy bằng quyền cao; auth.uid() lấy từ claims).
select pg_temp.claims(pg_temp.uid('gv1'), 'aal1');
select is(jsonb_array_length(app.teacher_today_at(pg_temp.noon()) -> 'sessions'), 4,
  'R-V2-37, R-GV-08: giáo viên thấy 4 buổi hôm nay (kể cả buổi làm trợ giảng), không thấy buổi huỷ, buổi của người khác, buổi hôm qua');
select is((select string_agg(e ->> 'start_time', ',' order by ord) from jsonb_array_elements(app.teacher_today_at(pg_temp.noon()) -> 'sessions') with ordinality as t(e, ord)),
  '07:00,08:00,09:00,18:00', 'Các buổi xếp theo giờ bắt đầu');
select is((select (e ->> 'done')::boolean from jsonb_array_elements(app.teacher_today_at(pg_temp.noon()) -> 'sessions') e where e ->> 'start_time' = '09:00'), true,
  'Buổi đã Done có cờ done');
select is((select count(*) from jsonb_array_elements(app.teacher_today_at(pg_temp.noon()) -> 'sessions') e where e ->> 'type_code' = 'BO_TRO'), 1::bigint,
  'R-GV-09: trợ giảng thấy buổi mình được phân công');
select is((select string_agg(e ->> 'start_time', ',' order by e ->> 'deadline_at') from jsonb_array_elements(app.teacher_today_at(pg_temp.noon()) -> 'urgent') e),
  '07:00,08:00', 'R-V2-37, R-GV-05: sắp trễ hạn gồm buổi đã kết thúc chưa Done còn hạn (theo hạn gần nhất trước); không gồm buổi chưa kết thúc, buổi đã Done');
select ok((app.teacher_today_at(pg_temp.noon()) -> 'next_session') = 'null'::jsonb, 'Hôm nay có buổi thì không báo buổi tiếp theo');

-- Hạn 4 giờ lúc 12:00: buổi kết thúc 09:00 còn hạn (13:00), buổi kết thúc 08:00 đúng hạn 12:00 là hết hạn (không còn "phía trước").
select pg_temp.sudo($$update app.setting_def set value = '4' where key = 'teacher_session_complete_hours'$$);
select is((select string_agg(e ->> 'start_time', ',') from jsonb_array_elements(app.teacher_today_at(pg_temp.noon()) -> 'urgent') e), '08:00',
  'R-V2-37: hạn đúng bằng bây giờ là đã quá hạn, không hiện ở GV-02');
-- Hạn 1 giờ: cả hai buổi đã kết thúc đều quá hạn, nhóm sắp trễ hạn trống; nhưng vẫn nằm trong danh sách buổi hôm nay.
select pg_temp.sudo($$update app.setting_def set value = '1' where key = 'teacher_session_complete_hours'$$);
select is(jsonb_array_length(app.teacher_today_at(pg_temp.noon()) -> 'urgent'), 0, 'R-V2-37: buổi đã quá hạn không hiện trong việc sắp trễ hạn');
select is(jsonb_array_length(app.teacher_today_at(pg_temp.noon()) -> 'sessions'), 4, 'Buổi quá hạn vẫn nằm trong danh sách buổi hôm nay (hạn chỉ loại khỏi nhóm sắp trễ hạn)');
select pg_temp.sudo($$update app.setting_def set value = '72' where key = 'teacher_session_complete_hours'$$);

select pg_temp.claims(pg_temp.uid('gv2'), 'aal1');
select is(jsonb_array_length(app.teacher_today_at(pg_temp.noon()) -> 'sessions'), 2, 'R-GV-08: giáo viên khác chỉ thấy buổi của mình (hai buổi 07:00 và 07:30)');

select pg_temp.claims(pg_temp.uid('gv3'), 'aal1');
select is(jsonb_array_length(app.teacher_today_at(pg_temp.noon()) -> 'sessions'), 0, 'Hôm nay không có buổi: danh sách trống');
select is(app.teacher_today_at(pg_temp.noon()) -> 'next_session' ->> 'date', (pg_temp.today() + 1)::text, 'Hôm nay trống: báo buổi tiếp theo (ngày mai)');
select is(app.teacher_today_at(pg_temp.noon()) -> 'next_session' ->> 'start_time', '18:00', 'Buổi tiếp theo có giờ bắt đầu');

select pg_temp.claims(pg_temp.uid('admin'), 'aal2');
select is(jsonb_array_length(app.teacher_today_at(pg_temp.noon()) -> 'sessions'), 0, 'Người không dạy buổi nào (Admin) thấy danh sách trống');

-- Hàm thật (giao diện gọi): người dạy gọi được; hàm "tại giờ" không cấp cho giao diện; chưa đăng nhập bị chặn có mã.
select pg_temp.claims(pg_temp.uid('gv1'), 'aal1');
set local role authenticated;
select lives_ok($$select app.teacher_today()$$, 'Giáo viên gọi được app.teacher_today()');
select is(pg_temp.err($$select app.teacher_today_at(now())$$), '42501', 'Hàm teacher_today_at là nội bộ, giao diện không gọi được');
reset role;
select set_config('request.jwt.claims', '', true);
set local role authenticated;
select is(pg_temp.err('select app.teacher_today()'), 'HMT_KHONG_CO_QUYEN', 'Chưa đăng nhập thì báo HMT_KHONG_CO_QUYEN');
reset role;

select * from finish();
rollback;

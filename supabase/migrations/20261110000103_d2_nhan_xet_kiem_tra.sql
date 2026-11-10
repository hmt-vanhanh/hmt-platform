-- D2 (Code 2, 10/11/2026): nhận xét buổi học 9 tiêu chí, buổi Kiểm tra, dấu Đã xuất, mức gợi ý lời nhắn phụ huynh.
-- Luật: R-V2-18 (loại buổi, Q-176), R-V2-19 (9 tiêu chí), R-V2-20 (kiểm tra là một buổi học), R-V2-38 (dấu Đã xuất),
-- R-V2-39 (mức gợi ý, 24 mẫu câu), R-GV-02, 03, 04 (sửa theo R-V2-19), R-GV-08, R-GIO-06, R-V2-35 (BTVN tuỳ giáo viên).
-- Làm gì: thêm loại buổi KIEM_TRA (trừ giờ như buổi Chính); bảng tiêu chí và 9 tiêu chí nạp sẵn; tiêu chí của buổi; điểm từng em;
-- cấu hình và điểm buổi kiểm tra; nhận xét và dấu Đã xuất; ngưỡng mức gợi ý (Cài đặt); 24 mẫu câu; điều kiện Done thêm nhận xét/điểm.
-- Chưa có: BTVN (bài giao, tình trạng), màn cấu hình đánh giá, mô tả 5 mức của từng tiêu chí (chờ nội dung), bộ tiêu chí các môn ngoài Toán.
-- GỘP SAU #209 (nhánh xếp chồng trên D1). Chỉ mục: mỗi chỉ mục ghi lý do ngay bên dưới câu tạo.
select set_config('hmt.migration', 'on', false);

-- ---------------------------------------------------------------------------
-- 1. Loại buổi Kiểm tra (R-V2-18, Q-176): trừ giờ như buổi Chính; form chấm riêng.
-- ---------------------------------------------------------------------------
insert into app.catalog_item (catalog_code, code, name, sort_order)
values ('SESSION_TYPE', 'KIEM_TRA', 'Kiểm tra', 5);

create or replace function app.session_type_deducts_hours(p_session_type text)
returns boolean
language plpgsql
immutable
set search_path = ''
as $$
begin
  -- Luật: buổi chính, buổi củng cố trừ giờ; buổi kiểm tra trừ như buổi chính (R-V2-20, Q-176).
  if p_session_type in ('CHINH', 'CUNG_CO', 'KIEM_TRA') then
    return true;
  end if;
  -- Luật: học bù, học bổ trợ không trừ giờ.
  if p_session_type in ('HOC_BU', 'BO_TRO') then
    return false;
  end if;
  perform app.raise_error('HMT_LOAI_BUOI_SAI', format('Không có loại buổi "%s".', p_session_type));
  return null;
end;
$$;

-- ---------------------------------------------------------------------------
-- 2. Tham số (R-V2-39, concept đánh giá): mức nút "Cả lớp", điểm tối đa mặc định, ngưỡng mức gợi ý.
-- ---------------------------------------------------------------------------
insert into app.setting_def
  (key, name, value_type, unit, min_value, max_value, value, allow_branch_override, module, legacy_ref, description)
values
  ('review_all_class_level', 'Mức của nút "Cả lớp"', 'INT', 'mức', 1, 5, '3', false, 'CONG_GIAO_VIEN', null,
   'Nút "Cả lớp mức N" gán mức N cho mọi em có mặt ở tiêu chí đang chấm (nhận xét buổi).'),
  ('exam_default_max_score', 'Điểm tối đa mặc định của buổi kiểm tra', 'INT', 'điểm', 1, 100, '10', false, 'CONG_GIAO_VIEN', null,
   'Giá trị điền sẵn khi xếp lịch buổi kiểm tra; mỗi buổi chụp lại giá trị lúc đặt (R-V2-20).'),
  ('parent_hint_regular_level4', 'Mức gợi ý 4, buổi thường: điểm trung bình từ', 'NUMERIC', 'điểm', 1, 5, '4.5', false, 'CONG_GIAO_VIEN', null,
   'Điểm trung bình các tiêu chí đã đánh giá (thang 1 đến 5), so sánh trên điểm chưa làm tròn (R-V2-39).'),
  ('parent_hint_regular_level3', 'Mức gợi ý 3, buổi thường: điểm trung bình từ', 'NUMERIC', 'điểm', 1, 5, '3.5', false, 'CONG_GIAO_VIEN', null,
   'Dưới mức 4 và từ giá trị này trở lên là mức 3.'),
  ('parent_hint_regular_level2', 'Mức gợi ý 2, buổi thường: điểm trung bình từ', 'NUMERIC', 'điểm', 1, 5, '2.5', false, 'CONG_GIAO_VIEN', null,
   'Dưới mức 3 và từ giá trị này trở lên là mức 2; thấp hơn là mức 1.'),
  ('parent_hint_exam_level4', 'Mức gợi ý 4, buổi kiểm tra: điểm tổng từ (% tối đa)', 'NUMERIC', '%', 1, 100, '90', false, 'CONG_GIAO_VIEN', null,
   'Điểm tổng chia điểm tối đa, so sánh trên giá trị chưa làm tròn (R-V2-39).'),
  ('parent_hint_exam_level3', 'Mức gợi ý 3, buổi kiểm tra: điểm tổng từ (% tối đa)', 'NUMERIC', '%', 1, 100, '75', false, 'CONG_GIAO_VIEN', null,
   'Dưới mức 4 và từ giá trị này trở lên là mức 3.'),
  ('parent_hint_exam_level2', 'Mức gợi ý 2, buổi kiểm tra: điểm tổng từ (% tối đa)', 'NUMERIC', '%', 1, 100, '50', false, 'CONG_GIAO_VIEN', null,
   'Dưới mức 3 và từ giá trị này trở lên là mức 2; thấp hơn là mức 1.');

-- ---------------------------------------------------------------------------
-- 3. Bảng tiêu chí và mẫu câu (cấu hình; sửa qua màn cấu hình ở bước sau, chưa có hàm ghi)
-- ---------------------------------------------------------------------------
-- Tiêu chí nhận xét (R-V2-19): nhóm Thái độ / Tiếp thu / Vận dụng; môn trống = chung mọi môn. Đã dùng thì chỉ Ngừng, không xoá.
create table app.review_criterion (
  id uuid primary key default gen_random_uuid(),
  code text not null unique check (code ~ '^[A-Z0-9_]+$'),
  group_code text not null check (group_code in ('THAI_DO', 'TIEP_THU', 'VAN_DUNG')),
  subject_catalog text not null default 'SUBJECT' check (subject_catalog = 'SUBJECT'),
  subject_code text,
  name text not null check (btrim(name) <> ''),
  sort_order integer not null default 0,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  foreign key (subject_catalog, subject_code) references app.catalog_item (catalog_code, code)
);
comment on table app.review_criterion is 'Tiêu chí nhận xét buổi học (R-V2-19). Môn trống = chung mọi môn. Buổi chụp lại tên tiêu chí lúc mở nhận xét.';
-- Chỉ mục (lý do): tìm tiêu chí đang dùng theo môn khi mở nhận xét của buổi.
create index review_criterion_subject_idx on app.review_criterion (subject_code, group_code, sort_order) where is_active;
select app.apply_standard('app.review_criterion');

-- Mẫu câu lời nhắn phụ huynh (R-V2-39): 2 loại buổi × 4 mức × 3 câu. Admin sửa được (màn cấu hình ở bước sau).
create table app.parent_phrase (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (kind in ('THUONG', 'KIEM_TRA')),
  level smallint not null check (level between 1 and 4),
  seq smallint not null check (seq between 1 and 3),
  phrase text not null check (btrim(phrase) <> ''),
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  unique (kind, level, seq)
);
comment on table app.parent_phrase is 'Mẫu câu gợi ý lời nhắn phụ huynh theo loại buổi và mức (R-V2-39). Cố định, không dùng AI.';
select app.apply_standard('app.parent_phrase');

-- ---------------------------------------------------------------------------
-- 4. Bảng của buổi: tiêu chí, điểm, nhận xét + Đã xuất, cấu hình và điểm kiểm tra
-- ---------------------------------------------------------------------------
-- Tiêu chí của buổi (chụp lại lúc mở). enabled = false: cả buổi Không áp dụng (công tắc tiêu chí).
create table app.session_review_criterion (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null references app.class_session (id),
  branch_id uuid not null references app.branch (id),
  criterion_id uuid not null references app.review_criterion (id),
  group_code text not null,
  name text not null,
  sort_order integer not null,
  enabled boolean not null default true,
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  unique (session_id, criterion_id)
);
comment on table app.session_review_criterion is 'Tiêu chí nhận xét của một buổi (chụp tên, nhóm lúc mở); enabled=false là Không áp dụng cả buổi.';
-- Chỉ mục (lý do): unique (session_id, criterion_id) phục vụ khoá ngoại buổi; tiêu chí gốc; cơ sở cho RLS.
create index session_review_criterion_criterion_idx on app.session_review_criterion (criterion_id);
create index session_review_criterion_branch_idx on app.session_review_criterion (branch_id);
select app.apply_standard('app.session_review_criterion');

-- Điểm từng em từng tiêu chí (R-V2-19): DA_DANH_GIA (1 đến 5) · KHONG_AP_DUNG · CHUA_DU_CAN_CU · CHUA_DANH_GIA. Ô trống ≠ điểm 0 (R-GV-02).
create table app.session_review_score (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null references app.class_session (id),
  branch_id uuid not null references app.branch (id),
  session_criterion_id uuid not null references app.session_review_criterion (id),
  attendance_id uuid not null references app.session_attendance (id),
  state text not null default 'CHUA_DANH_GIA' check (state in ('DA_DANH_GIA', 'KHONG_AP_DUNG', 'CHUA_DU_CAN_CU', 'CHUA_DANH_GIA')),
  score smallint check (score between 1 and 5),
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  unique (session_criterion_id, attendance_id),
  check ((state = 'DA_DANH_GIA') = (score is not null))
);
comment on table app.session_review_score is 'Điểm 1 đến 5 của một em ở một tiêu chí của buổi. Điểm trung bình do DB tính (R-GV-03), chỉ trên ô Đã đánh giá.';
-- Chỉ mục (lý do): unique (tiêu chí, dòng điểm danh) phục vụ khoá ngoại; điểm của một em (trung bình, hồ sơ học tập); buổi; cơ sở cho RLS.
create index session_review_score_attendance_idx on app.session_review_score (attendance_id);
create index session_review_score_session_idx on app.session_review_score (session_id);
create index session_review_score_branch_idx on app.session_review_score (branch_id);
select app.apply_standard('app.session_review_score');

-- Nhận xét của em trong buổi + dấu Đã xuất (R-V2-38: một cờ mỗi em mỗi buổi, không lịch sử, không ràng buộc nghiệp vụ).
create table app.session_student_review (
  -- Cột id để nhật ký thao tác (app.tg_audit) ghi được; khoá chính vẫn là cột bên dưới.
  id uuid not null unique default gen_random_uuid(),
  attendance_id uuid primary key references app.session_attendance (id),
  session_id uuid not null references app.class_session (id),
  branch_id uuid not null references app.branch (id),
  teacher_comment text,
  improvement_note text,
  exported boolean not null default false,
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid
);
comment on table app.session_student_review is 'Nhận xét chung, định hướng cải thiện (không bắt buộc) và cờ Đã xuất của một em trong một buổi (R-V2-38).';
-- Chỉ mục (lý do): các nhận xét của một buổi (màn xuất GV07X); cơ sở cho RLS.
create index session_student_review_session_idx on app.session_student_review (session_id);
create index session_student_review_branch_idx on app.session_student_review (branch_id);
select app.apply_standard('app.session_student_review');

-- Cấu hình buổi kiểm tra (R-V2-20): phạm vi kiến thức, điểm tối đa (chụp lúc đặt), cách nhập điểm, điểm tối đa từng nhóm.
create table app.session_exam (
  -- Cột id để nhật ký thao tác (app.tg_audit) ghi được; khoá chính vẫn là cột bên dưới.
  id uuid not null unique default gen_random_uuid(),
  session_id uuid primary key references app.class_session (id),
  branch_id uuid not null references app.branch (id),
  scope_text text,
  max_score numeric(5, 2) not null check (max_score > 0),
  entry_mode text not null check (entry_mode in ('TONG', 'NHOM')),
  max_memory numeric(5, 2) not null default 0 check (max_memory >= 0),
  max_understand numeric(5, 2) not null default 0 check (max_understand >= 0),
  max_apply numeric(5, 2) not null default 0 check (max_apply >= 0),
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  -- Luật R-V2-20: nhập theo 3 nhóm thì tổng điểm tối đa 3 nhóm bằng điểm tối đa của buổi.
  check (entry_mode <> 'NHOM' or max_memory + max_understand + max_apply = max_score)
);
comment on table app.session_exam is 'Cấu hình buổi Kiểm tra (R-V2-20). Không có bảng đợt kiểm tra riêng: kiểm tra là một buổi học.';
-- Chỉ mục (lý do): cơ sở cho RLS.
create index session_exam_branch_idx on app.session_exam (branch_id);
select app.apply_standard('app.session_exam');

-- Điểm kiểm tra từng em (bảng điểm kiểm tra, R-V2-20). graded = Đã chấm; chưa chấm thì điểm trống (vắng không tự nhận 0).
create table app.exam_score (
  -- Cột id để nhật ký thao tác (app.tg_audit) ghi được; khoá chính vẫn là cột bên dưới.
  id uuid not null unique default gen_random_uuid(),
  attendance_id uuid primary key references app.session_attendance (id),
  session_id uuid not null references app.class_session (id),
  branch_id uuid not null references app.branch (id),
  total_score numeric(5, 2) check (total_score >= 0),
  memory_score numeric(5, 2) check (memory_score >= 0),
  understand_score numeric(5, 2) check (understand_score >= 0),
  apply_score numeric(5, 2) check (apply_score >= 0),
  graded boolean not null default false,
  correction_reason_code text,
  correction_note text,
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  check (not graded or total_score is not null)
);
comment on table app.exam_score is 'Điểm kiểm tra của em: điểm tổng, hoặc 3 nhóm Ghi nhớ, Hiểu, Vận dụng (tổng tự cộng). Sửa sau Done có lý do.';
-- Chỉ mục (lý do): bảng điểm của một buổi; cơ sở cho RLS.
create index exam_score_session_idx on app.exam_score (session_id);
create index exam_score_branch_idx on app.exam_score (branch_id);
select app.apply_standard('app.exam_score');

-- ---------------------------------------------------------------------------
-- 5. RLS: chỉ đọc; ghi qua hàm nghiệp vụ. Phạm vi theo quyền Điểm danh · Xem (giáo viên chỉ buổi được phân công).
-- ---------------------------------------------------------------------------
create or replace function app.session_visible(p_session_id uuid)
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from app.class_session s
     where s.id = p_session_id
       and case app.permission_scope('ATTENDANCE', 'XEM')
             when 'TOAN_HE_THONG' then true
             when 'CO_SO' then s.branch_id = app.current_branch_id()
             when 'DUOC_PHAN_CONG' then auth.uid() in (s.teacher_id, s.assistant_id)
             else false
           end);
$$;

alter table app.review_criterion enable row level security;
alter table app.parent_phrase enable row level security;
alter table app.session_review_criterion enable row level security;
alter table app.session_review_score enable row level security;
alter table app.session_student_review enable row level security;
alter table app.session_exam enable row level security;
alter table app.exam_score enable row level security;

grant select on app.review_criterion, app.parent_phrase, app.session_review_criterion, app.session_review_score,
  app.session_student_review, app.session_exam, app.exam_score to authenticated;

-- Cấu hình: ai có quyền xem điểm danh (hoặc lớp) thì đọc được.
create policy review_criterion_read on app.review_criterion for select to authenticated
  using ((select app.permission_scope('ATTENDANCE', 'XEM')) is not null);
create policy parent_phrase_read on app.parent_phrase for select to authenticated
  using ((select app.permission_scope('ATTENDANCE', 'XEM')) is not null);
create policy session_review_criterion_read on app.session_review_criterion for select to authenticated
  using ((select app.session_visible(session_id)));
create policy session_review_score_read on app.session_review_score for select to authenticated
  using ((select app.session_visible(session_id)));
create policy session_student_review_read on app.session_student_review for select to authenticated
  using ((select app.session_visible(session_id)));
create policy session_exam_read on app.session_exam for select to authenticated
  using ((select app.session_visible(session_id)));
create policy exam_score_read on app.exam_score for select to authenticated
  using ((select app.session_visible(session_id)));

-- ---------------------------------------------------------------------------
-- 6. Dữ liệu nạp sẵn: 9 tiêu chí (R-V2-19) và 24 mẫu câu (R-V2-39)
-- ---------------------------------------------------------------------------
-- Thái độ: chung mọi môn. Tiếp thu, Vận dụng: ví dụ Toán trong v2-danh-gia-hoc-sinh.md; các môn khác chờ nội dung (câu hỏi cho Chat).
insert into app.review_criterion (code, group_code, subject_code, name, sort_order) values
  ('TD_TAP_TRUNG', 'THAI_DO', null, 'Tập trung', 1),
  ('TD_CHU_DONG', 'THAI_DO', null, 'Chủ động', 2),
  ('TD_TU_GIAC', 'THAI_DO', null, 'Tự giác', 3);
insert into app.review_criterion (code, group_code, subject_code, name, sort_order)
select v.prefix || s.code, v.grp, s.code, v.name, v.ord
  from (values ('TT1_', 'TIEP_THU', 'Ghi nhớ công thức', 4), ('TT2_', 'TIEP_THU', 'Hiểu bản chất', 5), ('TT3_', 'TIEP_THU', 'Nhận biết dạng toán', 6),
               ('VD1_', 'VAN_DUNG', 'Giải bài tập', 7), ('VD2_', 'VAN_DUNG', 'Tư duy lập luận', 8), ('VD3_', 'VAN_DUNG', 'Tính toán, trình bày', 9)) v (prefix, grp, name, ord)
 cross join (values ('TOAN'), ('DAI'), ('HINH')) s (code);

insert into app.parent_phrase (kind, level, seq, phrase) values
  ('THUONG', 4, 1, 'Con thể hiện rất tốt trong buổi học hôm nay, tiếp thu nhanh và chủ động.'),
  ('THUONG', 4, 2, 'Con nắm vững nội dung buổi học và vận dụng linh hoạt vào bài tập.'),
  ('THUONG', 4, 3, 'Con học rất tích cực, đây là điểm mạnh cần tiếp tục phát huy.'),
  ('THUONG', 3, 1, 'Con học tốt trong buổi hôm nay và hoàn thành phần lớn yêu cầu của buổi học.'),
  ('THUONG', 3, 2, 'Con nắm được kiến thức chính, cần luyện thêm để vận dụng chắc hơn.'),
  ('THUONG', 3, 3, 'Con có thái độ học tập tốt, mong con tiếp tục duy trì.'),
  ('THUONG', 2, 1, 'Con đạt yêu cầu cơ bản của buổi học nhưng còn một số phần cần củng cố.'),
  ('THUONG', 2, 2, 'Con cần luyện tập thêm ở nhà để nắm chắc nội dung đã học.'),
  ('THUONG', 2, 3, 'Con cần chủ động hơn khi làm bài và hỏi giáo viên khi chưa hiểu.'),
  ('THUONG', 1, 1, 'Con chưa theo kịp nội dung buổi học hôm nay.'),
  ('THUONG', 1, 2, 'Gia đình vui lòng nhắc con ôn lại bài và hoàn thành bài tập trước buổi sau.'),
  ('THUONG', 1, 3, 'Giáo viên sẽ hỗ trợ thêm để con theo kịp, mong phụ huynh phối hợp cùng trung tâm.'),
  ('KIEM_TRA', 4, 1, 'Con làm bài kiểm tra rất tốt, kết quả xuất sắc.'),
  ('KIEM_TRA', 4, 2, 'Con nắm vững kiến thức đã được kiểm tra và trình bày bài chính xác.'),
  ('KIEM_TRA', 4, 3, 'Kết quả này cho thấy con học chắc, mong con tiếp tục giữ phong độ.'),
  ('KIEM_TRA', 3, 1, 'Con làm bài kiểm tra tốt, đạt kết quả khá.'),
  ('KIEM_TRA', 3, 2, 'Con nắm được phần lớn kiến thức, còn một vài câu cần cẩn thận hơn.'),
  ('KIEM_TRA', 3, 3, 'Con nên xem lại các câu làm sai để đạt kết quả cao hơn lần sau.'),
  ('KIEM_TRA', 2, 1, 'Con đạt kết quả trung bình trong bài kiểm tra lần này.'),
  ('KIEM_TRA', 2, 2, 'Con còn hổng một số phần kiến thức, cần ôn lại các dạng bài đã sai.'),
  ('KIEM_TRA', 2, 3, 'Gia đình vui lòng đồng hành cùng con ôn tập thêm trước bài kiểm tra tiếp theo.'),
  ('KIEM_TRA', 1, 1, 'Kết quả bài kiểm tra lần này của con chưa đạt yêu cầu.'),
  ('KIEM_TRA', 1, 2, 'Con cần ôn lại kiến thức nền tảng của phần đã kiểm tra.'),
  ('KIEM_TRA', 1, 3, 'Giáo viên sẽ hướng dẫn con ôn lại, mong phụ huynh phối hợp cùng trung tâm.');

-- ---------------------------------------------------------------------------
-- 7. Hàm đọc: điểm trung bình (R-GV-03), mức gợi ý và câu gợi ý (R-V2-39)
-- ---------------------------------------------------------------------------
-- app.review_average(dòng điểm danh): điểm trung bình các tiêu chí đang bật và Đã đánh giá; null nếu chưa có ô nào. Không làm tròn.
-- Luật R-GV-03: do cơ sở dữ liệu tính. Luật R-GV-02: ô trống không phải điểm 0 nên không vào trung bình.
create or replace function app.review_average(p_attendance_id uuid)
returns numeric
language sql
stable
security definer
set search_path = ''
as $$
  select avg(sc.score)::numeric
    from app.session_review_score sc
    join app.session_review_criterion rc on rc.id = sc.session_criterion_id
    join app.session_attendance sa on sa.id = sc.attendance_id
   where sc.attendance_id = p_attendance_id and rc.enabled and sc.state = 'DA_DANH_GIA'
     -- Luật R-GV-04: em đã bị đổi sang không có mặt thì điểm giữ nhưng không tính.
     and sa.is_active and sa.teacher_status_code in ('CO_MAT', 'DI_MUON')
     and app.session_visible(sa.session_id);
$$;

-- app.parent_message_hint(buổi, em): mức 1 đến 4 và ba câu mẫu của mức đó. Ai gọi: người xem được điểm danh của buổi.
-- Luật R-V2-39: ngưỡng từ Cài đặt, so sánh trên điểm chưa làm tròn. Buổi thường: điểm trung bình; kiểm tra: điểm tổng ÷ tối đa.
create or replace function app.parent_message_hint(p_session_id uuid, p_student_id uuid)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  sa app.session_attendance;
  ex app.session_exam;
  v_kind text;
  v_value numeric;
  v_l4 numeric;
  v_l3 numeric;
  v_l2 numeric;
  v_level smallint;
begin
  s := app.assert_session_access(p_session_id, 'ATTENDANCE', 'XEM');
  select * into sa from app.session_attendance where session_id = p_session_id and student_id = p_student_id and is_active;
  if sa.id is null then
    perform app.raise_error('HMT_EM_KHONG_TRONG_DANH_SACH', 'Em không nằm trong danh sách buổi này.');
  end if;
  if s.type_code = 'KIEM_TRA' then
    v_kind := 'KIEM_TRA';
    select * into ex from app.session_exam where session_id = p_session_id;
    select es.total_score / ex.max_score * 100 into v_value from app.exam_score es where es.attendance_id = sa.id and es.graded; -- allow-number: đổi điểm thành phần trăm
    v_l4 := app.get_setting_numeric('parent_hint_exam_level4', s.branch_id);
    v_l3 := app.get_setting_numeric('parent_hint_exam_level3', s.branch_id);
    v_l2 := app.get_setting_numeric('parent_hint_exam_level2', s.branch_id);
  else
    v_kind := 'THUONG';
    v_value := app.review_average(sa.id);
    v_l4 := app.get_setting_numeric('parent_hint_regular_level4', s.branch_id);
    v_l3 := app.get_setting_numeric('parent_hint_regular_level3', s.branch_id);
    v_l2 := app.get_setting_numeric('parent_hint_regular_level2', s.branch_id);
  end if;
  if v_value is null then
    return jsonb_build_object('kind', v_kind, 'level', null, 'phrases', '[]'::jsonb);
  end if;
  v_level := case when v_value >= v_l4 then 4 when v_value >= v_l3 then 3 when v_value >= v_l2 then 2 else 1 end; -- allow-number: số mức gợi ý cố định 1 đến 4 (R-V2-39)
  return jsonb_build_object('kind', v_kind, 'level', v_level,
    'phrases', coalesce((select jsonb_agg(pp.phrase order by pp.seq) from app.parent_phrase pp where pp.kind = v_kind and pp.level = v_level), '[]'::jsonb));
end;
$$;

-- ---------------------------------------------------------------------------
-- 8. Nhận xét 9 tiêu chí: mở, công tắc tiêu chí, chấm, nút "Cả lớp", nhận xét chung
-- ---------------------------------------------------------------------------
-- Kiểm tra buổi cho phép giáo viên ghi nhận xét/điểm: đúng quyền, buổi Đã chốt (Done rồi giáo viên không sửa, R-GV-08; sửa qua ticket).
create or replace function app.assert_review_writable(p_session_id uuid, p_exam boolean)
returns app.class_session
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  s app.class_session;
begin
  s := app.assert_session_access(p_session_id, 'ATTENDANCE', 'SUA');
  if s.status_code = 'DONE' then
    perform app.raise_error('HMT_BUOI_DA_DONE', 'Buổi đã Done: giáo viên không sửa nhận xét, điểm. Tạo ticket cho vận hành để sửa kèm lý do.');
  end if;
  if s.status_code <> 'DA_CHOT' then
    perform app.raise_error('HMT_BUOI_CHUA_CHOT', 'Buổi chưa chốt danh sách nên chưa chấm được.');
  end if;
  if (s.type_code = 'KIEM_TRA') is distinct from p_exam then
    perform app.raise_error('HMT_SAI_LOAI_BUOI', case when p_exam then 'Buổi này không phải buổi kiểm tra.' else 'Buổi kiểm tra chấm bằng điểm, không dùng 9 tiêu chí.' end);
  end if;
  return s;
end;
$$;

-- app.open_session_review(buổi): chụp tiêu chí đang dùng của môn (3 chung + tiêu chí riêng của môn) cho buổi, bật hết. Gọi lại không đổi gì.
-- Ai gọi: giáo viên, trợ giảng của buổi, hoặc vận hành có quyền Điểm danh · Sửa. Kết quả: số tiêu chí của buổi. Luật R-V2-19.
create or replace function app.open_session_review(p_session_id uuid)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  v_subject text;
begin
  s := app.assert_review_writable(p_session_id, false);
  select subject_code into v_subject from app.class where id = s.class_id;
  insert into app.session_review_criterion (session_id, branch_id, criterion_id, group_code, name, sort_order)
  select s.id, s.branch_id, rc.id, rc.group_code, rc.name, rc.sort_order
    from app.review_criterion rc
   where rc.is_active and (rc.subject_code is null or rc.subject_code = v_subject)
  on conflict (session_id, criterion_id) do nothing;
  return (select count(*) from app.session_review_criterion where session_id = p_session_id);
end;
$$;

-- app.set_review_criteria(buổi, [{criterion_id, enabled}]): công tắc tiêu chí của buổi. Tắt = cả lớp Không áp dụng tiêu chí đó (R-V2-19).
-- Luật: ít nhất một tiêu chí còn bật.
create or replace function app.set_review_criteria(p_session_id uuid, p_items jsonb)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  e jsonb;
  v_n integer := 0;
begin
  s := app.assert_review_writable(p_session_id, false);
  for e in select * from jsonb_array_elements(coalesce(p_items, '[]'::jsonb)) loop
    update app.session_review_criterion set enabled = (e ->> 'enabled')::boolean
     where session_id = p_session_id and criterion_id = (e ->> 'criterion_id')::uuid;
    if not found then
      perform app.raise_error('HMT_TIEU_CHI_KHONG_TIM_THAY', 'Tiêu chí không thuộc buổi này. Mở nhận xét của buổi trước.');
    end if;
    v_n := v_n + 1;
  end loop;
  if not exists (select from app.session_review_criterion where session_id = p_session_id and enabled) then
    perform app.raise_error('HMT_NHAN_XET_CAN_TIEU_CHI', 'Buổi phải còn ít nhất một tiêu chí được chấm.');
  end if;
  return v_n;
end;
$$;

-- app.set_review_scores(buổi, [{student_id, criterion_id, state, score}]): giáo viên chấm. Chỉ em có mặt hoặc đi muộn (R-GV-04: em vắng không chấm).
-- state: DA_DANH_GIA (score 1 đến 5), CHUA_DU_CAN_CU, CHUA_DANH_GIA. KHONG_AP_DUNG do công tắc tiêu chí, không đặt từng em.
create or replace function app.set_review_scores(p_session_id uuid, p_items jsonb)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  e jsonb;
  v_state text;
  v_score smallint;
  v_att uuid;
  v_crit uuid;
  v_n integer := 0;
begin
  s := app.assert_review_writable(p_session_id, false);
  for e in select * from jsonb_array_elements(coalesce(p_items, '[]'::jsonb)) loop
    v_state := e ->> 'state';
    v_score := nullif(e ->> 'score', '')::smallint;
    if v_state not in ('DA_DANH_GIA', 'CHUA_DU_CAN_CU', 'CHUA_DANH_GIA') then
      perform app.raise_error('HMT_TRANG_THAI_CHAM_SAI', 'Trạng thái chấm không hợp lệ.');
    end if;
    -- Luật R-V2-19: Đã đánh giá cần điểm 1 đến 5; các trạng thái khác không có điểm.
    if (v_state = 'DA_DANH_GIA') and (v_score is null or v_score not between 1 and 5) then -- allow-number: thang điểm 1 đến 5 cố định (R-V2-19)
      perform app.raise_error('HMT_DIEM_KHONG_HOP_LE', 'Điểm phải từ 1 đến 5.');
    end if;
    if v_state <> 'DA_DANH_GIA' then
      v_score := null;
    end if;
    select sa.id into v_att from app.session_attendance sa
     where sa.session_id = p_session_id and sa.student_id = (e ->> 'student_id')::uuid and sa.is_active
       and sa.teacher_status_code in ('CO_MAT', 'DI_MUON');
    if v_att is null then
      perform app.raise_error('HMT_EM_KHONG_CO_MAT', 'Chỉ chấm em có mặt trong buổi.');
    end if;
    select id into v_crit from app.session_review_criterion
     where session_id = p_session_id and criterion_id = (e ->> 'criterion_id')::uuid and enabled;
    if v_crit is null then
      perform app.raise_error('HMT_TIEU_CHI_KHONG_TIM_THAY', 'Tiêu chí không có hoặc đang tắt trong buổi này.');
    end if;
    insert into app.session_review_score (session_id, branch_id, session_criterion_id, attendance_id, state, score)
    values (p_session_id, s.branch_id, v_crit, v_att, v_state, v_score)
    on conflict (session_criterion_id, attendance_id) do update set state = excluded.state, score = excluded.score;
    v_n := v_n + 1;
  end loop;
  return v_n;
end;
$$;

-- app.set_review_all_class(buổi, tiêu chí, mức): nút "Cả lớp mức N": gán mức cho mọi em có mặt ở tiêu chí đó. Mức trống = tham số review_all_class_level.
create or replace function app.set_review_all_class(p_session_id uuid, p_criterion_id uuid, p_level integer default null)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  v_level integer;
  v_crit uuid;
  v_n integer;
begin
  s := app.assert_review_writable(p_session_id, false);
  v_level := coalesce(p_level, app.get_setting_int('review_all_class_level', s.branch_id));
  if v_level not between 1 and 5 then -- allow-number: thang điểm 1 đến 5 cố định (R-V2-19)
    perform app.raise_error('HMT_DIEM_KHONG_HOP_LE', 'Điểm phải từ 1 đến 5.');
  end if;
  select id into v_crit from app.session_review_criterion where session_id = p_session_id and criterion_id = p_criterion_id and enabled;
  if v_crit is null then
    perform app.raise_error('HMT_TIEU_CHI_KHONG_TIM_THAY', 'Tiêu chí không có hoặc đang tắt trong buổi này.');
  end if;
  insert into app.session_review_score (session_id, branch_id, session_criterion_id, attendance_id, state, score)
  select p_session_id, s.branch_id, v_crit, sa.id, 'DA_DANH_GIA', v_level
    from app.session_attendance sa
   where sa.session_id = p_session_id and sa.is_active and sa.teacher_status_code in ('CO_MAT', 'DI_MUON')
  on conflict (session_criterion_id, attendance_id) do update set state = 'DA_DANH_GIA', score = excluded.score;
  get diagnostics v_n = row_count;
  return v_n;
end;
$$;

-- app.set_student_review_note(buổi, em, nhận xét chung, định hướng cải thiện): không bắt buộc (R-V2-39; bỏ luật v1 bắt buộc viết lời nhắn).
-- Dùng cho cả buổi thường và buổi kiểm tra. Giáo viên sửa tới khi Done.
create or replace function app.set_student_review_note(p_session_id uuid, p_student_id uuid, p_comment text, p_improvement text default null)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  v_att uuid;
begin
  s := app.assert_session_access(p_session_id, 'ATTENDANCE', 'SUA');
  if s.status_code = 'DONE' then
    perform app.raise_error('HMT_BUOI_DA_DONE', 'Buổi đã Done: giáo viên không sửa nhận xét, điểm. Tạo ticket cho vận hành để sửa kèm lý do.');
  end if;
  select id into v_att from app.session_attendance
   where session_id = p_session_id and student_id = p_student_id and is_active and teacher_status_code in ('CO_MAT', 'DI_MUON');
  if v_att is null then
    perform app.raise_error('HMT_EM_KHONG_CO_MAT', 'Chỉ nhận xét em có mặt trong buổi.');
  end if;
  insert into app.session_student_review (attendance_id, session_id, branch_id, teacher_comment, improvement_note)
  values (v_att, p_session_id, s.branch_id, nullif(btrim(p_comment), ''), nullif(btrim(p_improvement), ''))
  on conflict (attendance_id) do update set teacher_comment = excluded.teacher_comment, improvement_note = excluded.improvement_note;
end;
$$;

-- app.set_review_exported(buổi, em, đã xuất): cờ Đã xuất (R-V2-38): xuất nhận xét ra PDF hoặc ảnh. Chỉ để nhìn, không ràng buộc; được đặt cả sau Done.
-- Ai gọi: người xem được điểm danh của buổi (giáo viên được phân công, vận hành).
create or replace function app.set_review_exported(p_session_id uuid, p_student_id uuid, p_exported boolean)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  v_att uuid;
begin
  s := app.assert_session_access(p_session_id, 'ATTENDANCE', 'XEM');
  select id into v_att from app.session_attendance where session_id = p_session_id and student_id = p_student_id and is_active;
  if v_att is null then
    perform app.raise_error('HMT_EM_KHONG_TRONG_DANH_SACH', 'Em không nằm trong danh sách buổi này.');
  end if;
  insert into app.session_student_review (attendance_id, session_id, branch_id, exported)
  values (v_att, p_session_id, s.branch_id, coalesce(p_exported, false))
  on conflict (attendance_id) do update set exported = excluded.exported;
end;
$$;

-- ---------------------------------------------------------------------------
-- 9. Buổi Kiểm tra: cấu hình và điểm (R-V2-20)
-- ---------------------------------------------------------------------------
-- app.set_exam_config(buổi, phạm vi, điểm tối đa, cách nhập, tối đa 3 nhóm): ai xếp lịch buổi thì đặt (không phải giáo viên). Buổi chưa Done.
-- Điểm tối đa trống = tham số exam_default_max_score (chụp lại). Nhập theo 3 nhóm: tổng 3 nhóm = điểm tối đa; nhóm không có đề đặt 0.
create or replace function app.set_exam_config(p_session_id uuid, p_scope text, p_max_score numeric, p_mode text,
                                               p_max_memory numeric default 0, p_max_understand numeric default 0, p_max_apply numeric default 0)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  v_max numeric;
begin
  s := app.assert_session_access(p_session_id, 'SESSION', 'SUA', true);
  if s.type_code <> 'KIEM_TRA' then
    perform app.raise_error('HMT_SAI_LOAI_BUOI', 'Buổi này không phải buổi kiểm tra.');
  end if;
  if s.status_code not in ('NHAP', 'DA_CHOT') then
    perform app.raise_error('HMT_BUOI_KHONG_SUA_DUOC', 'Chỉ đặt cấu hình kiểm tra cho buổi chưa Done và chưa huỷ.');
  end if;
  if p_mode not in ('TONG', 'NHOM') then
    perform app.raise_error('HMT_CACH_NHAP_DIEM_SAI', 'Cách nhập điểm là Điểm tổng hoặc Theo 3 nhóm.');
  end if;
  v_max := coalesce(p_max_score, app.get_setting_int('exam_default_max_score', s.branch_id));
  if v_max <= 0 then
    perform app.raise_error('HMT_DIEM_TOI_DA_SAI', 'Điểm tối đa phải lớn hơn 0.');
  end if;
  -- Luật R-V2-20: theo 3 nhóm thì tổng tối đa 3 nhóm bằng điểm tối đa của buổi.
  if p_mode = 'NHOM' and coalesce(p_max_memory, 0) + coalesce(p_max_understand, 0) + coalesce(p_max_apply, 0) <> v_max then
    perform app.raise_error('HMT_DIEM_NHOM_KHONG_KHOP', 'Tổng điểm tối đa của ba nhóm phải bằng điểm tối đa của buổi.');
  end if;
  insert into app.session_exam (session_id, branch_id, scope_text, max_score, entry_mode, max_memory, max_understand, max_apply)
  values (p_session_id, s.branch_id, nullif(btrim(p_scope), ''), v_max, p_mode,
          case when p_mode = 'NHOM' then coalesce(p_max_memory, 0) else 0 end,
          case when p_mode = 'NHOM' then coalesce(p_max_understand, 0) else 0 end,
          case when p_mode = 'NHOM' then coalesce(p_max_apply, 0) else 0 end)
  on conflict (session_id) do update set scope_text = excluded.scope_text, max_score = excluded.max_score, entry_mode = excluded.entry_mode,
         max_memory = excluded.max_memory, max_understand = excluded.max_understand, max_apply = excluded.max_apply;
end;
$$;

-- Tính điểm một em từ dữ liệu nhập; kiểm giới hạn. Trả về (tổng, ghi nhớ, hiểu, vận dụng). Nội bộ.
create or replace function app.exam_resolve_scores(p_exam app.session_exam, p_entry jsonb)
returns numeric[]
language plpgsql
immutable
set search_path = ''
as $$
declare
  v_total numeric;
  v_m numeric := nullif(p_entry ->> 'memory', '')::numeric;
  v_u numeric := nullif(p_entry ->> 'understand', '')::numeric;
  v_a numeric := nullif(p_entry ->> 'apply', '')::numeric;
begin
  if p_exam.entry_mode = 'TONG' then
    v_total := (p_entry ->> 'total')::numeric;
    v_m := null; v_u := null; v_a := null;
  else
    -- Luật R-V2-20: nhóm không có đề (tối đa 0) bỏ qua; tổng tự cộng.
    v_m := case when p_exam.max_memory = 0 then 0 else v_m end;
    v_u := case when p_exam.max_understand = 0 then 0 else v_u end;
    v_a := case when p_exam.max_apply = 0 then 0 else v_a end;
    if v_m is null or v_u is null or v_a is null then
      perform app.raise_error('HMT_DIEM_KHONG_HOP_LE', 'Nhập đủ điểm các nhóm có đề.');
    end if;
    if v_m > p_exam.max_memory or v_u > p_exam.max_understand or v_a > p_exam.max_apply then
      perform app.raise_error('HMT_DIEM_VUOT_TOI_DA', 'Điểm một nhóm vượt điểm tối đa của nhóm.');
    end if;
    v_total := v_m + v_u + v_a;
  end if;
  if v_total is null or v_total < 0 or v_total > p_exam.max_score then
    perform app.raise_error('HMT_DIEM_VUOT_TOI_DA', 'Điểm phải từ 0 đến điểm tối đa của buổi.');
  end if;
  return array[v_total, v_m, v_u, v_a];
end;
$$;

-- app.set_exam_scores(buổi, [{student_id, total | memory, understand, apply}]): giáo viên nhập điểm. Chỉ em có mặt; vắng không tự nhận 0 (R-V2-20).
create or replace function app.set_exam_scores(p_session_id uuid, p_items jsonb)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  ex app.session_exam;
  e jsonb;
  v_att uuid;
  v_r numeric[];
  v_n integer := 0;
begin
  s := app.assert_review_writable(p_session_id, true);
  select * into ex from app.session_exam where session_id = p_session_id;
  if ex.session_id is null then
    perform app.raise_error('HMT_KIEM_TRA_CHUA_CAU_HINH', 'Buổi kiểm tra chưa đặt điểm tối đa và cách nhập điểm.');
  end if;
  for e in select * from jsonb_array_elements(coalesce(p_items, '[]'::jsonb)) loop
    select sa.id into v_att from app.session_attendance sa
     where sa.session_id = p_session_id and sa.student_id = (e ->> 'student_id')::uuid and sa.is_active
       and sa.teacher_status_code in ('CO_MAT', 'DI_MUON');
    if v_att is null then
      perform app.raise_error('HMT_EM_KHONG_CO_MAT', 'Chỉ chấm em có mặt trong buổi.');
    end if;
    v_r := app.exam_resolve_scores(ex, e);
    insert into app.exam_score (attendance_id, session_id, branch_id, total_score, memory_score, understand_score, apply_score, graded)
    values (v_att, p_session_id, s.branch_id, v_r[1], v_r[2], v_r[3], v_r[4], true) -- allow-number: số mức gợi ý cố định 1 đến 4 (R-V2-39)
    on conflict (attendance_id) do update set total_score = excluded.total_score, memory_score = excluded.memory_score,
           understand_score = excluded.understand_score, apply_score = excluded.apply_score, graded = true;
    v_n := v_n + 1;
  end loop;
  return v_n;
end;
$$;

-- app.correct_exam_score_after_done(buổi, em, điểm, lý do, ghi chú): sửa điểm sau Done, chỉ quản lý đào tạo (Điểm danh · Duyệt), bắt buộc lý do (R-V2-20 mục 5).
create or replace function app.correct_exam_score_after_done(p_session_id uuid, p_student_id uuid, p_entry jsonb, p_reason_code text, p_note text default null)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  ex app.session_exam;
  v_att uuid;
  v_r numeric[];
  v_requires_note boolean;
begin
  select * into s from app.class_session where id = p_session_id;
  if s.id is null then
    perform app.raise_error('HMT_KHONG_TIM_THAY', 'Không tìm thấy buổi học.');
  end if;
  perform app.assert_can('ATTENDANCE', 'DUYET', s.branch_id);
  if s.status_code <> 'DONE' or s.type_code <> 'KIEM_TRA' then
    perform app.raise_error('HMT_BUOI_CHUA_DONE', 'Chỉ sửa điểm sau Done cho buổi kiểm tra đã Done. Buổi chưa Done thì giáo viên sửa.');
  end if;
  perform app.assert_catalog_code_active('HOURS_ADJUST_REASON', p_reason_code);
  select requires_note into v_requires_note from app.catalog_item where catalog_code = 'HOURS_ADJUST_REASON' and code = p_reason_code;
  if v_requires_note and btrim(coalesce(p_note, '')) = '' then
    perform app.raise_error('HMT_CAN_GHI_CHU', 'Lý do "Khác" cần ghi chú.');
  end if;
  select * into ex from app.session_exam where session_id = p_session_id;
  select id into v_att from app.session_attendance
   where session_id = p_session_id and student_id = p_student_id and is_active and teacher_status_code in ('CO_MAT', 'DI_MUON');
  if v_att is null then
    perform app.raise_error('HMT_EM_KHONG_CO_MAT', 'Chỉ sửa điểm của em có mặt trong buổi.');
  end if;
  v_r := app.exam_resolve_scores(ex, p_entry);
  insert into app.exam_score (attendance_id, session_id, branch_id, total_score, memory_score, understand_score, apply_score, graded,
                              correction_reason_code, correction_note)
  values (v_att, p_session_id, s.branch_id, v_r[1], v_r[2], v_r[3], v_r[4], true, p_reason_code, nullif(btrim(p_note), '')) -- allow-number: số mức gợi ý cố định 1 đến 4 (R-V2-39)
  on conflict (attendance_id) do update set total_score = excluded.total_score, memory_score = excluded.memory_score,
         understand_score = excluded.understand_score, apply_score = excluded.apply_score, graded = true,
         correction_reason_code = excluded.correction_reason_code, correction_note = excluded.correction_note;
end;
$$;

-- ---------------------------------------------------------------------------
-- 10. Điều kiện Done thêm nhận xét hoặc điểm (R-GIO-06, R-V2-35: không còn điều kiện BTVN)
-- ---------------------------------------------------------------------------
create or replace function app.session_pending_reason(p_session_id uuid)
returns text
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  s app.class_session;
  v_missing integer;
begin
  select * into s from app.class_session where id = p_session_id;
  if s.status_code <> 'DA_CHOT' then
    return 'Buổi chưa chốt danh sách.';
  end if;
  if app.session_ends_at(p_session_id) > now() then
    return 'Buổi chưa kết thúc.';
  end if;
  select count(*) into v_missing from app.session_attendance where session_id = p_session_id and is_active and teacher_status_code is null;
  if v_missing > 0 then
    return format('Giáo viên chưa điểm danh %s em.', v_missing);
  end if;
  if s.type_code = 'KIEM_TRA' then
    -- Luật R-V2-20: buổi kiểm tra chấm xong khi không còn em có mặt ở Chưa chấm.
    if not exists (select from app.session_exam where session_id = p_session_id) then
      return 'Buổi kiểm tra chưa đặt điểm tối đa và cách nhập điểm.';
    end if;
    select count(*) into v_missing from app.session_attendance sa
     where sa.session_id = p_session_id and sa.is_active and sa.teacher_status_code in ('CO_MAT', 'DI_MUON')
       and not exists (select from app.exam_score es where es.attendance_id = sa.id and es.graded);
    if v_missing > 0 then
      return format('Giáo viên chưa chấm điểm kiểm tra %s em.', v_missing);
    end if;
  else
    -- Luật R-V2-19, R-GV-04 (sửa 04/11): chấm xong khi mọi em có mặt không còn ô Chưa đánh giá ở tiêu chí đang bật.
    if not exists (select from app.session_review_criterion where session_id = p_session_id and enabled) then
      return 'Giáo viên chưa mở phần nhận xét của buổi.';
    end if;
    select count(*) into v_missing
      from app.session_attendance sa
      join app.session_review_criterion rc on rc.session_id = sa.session_id and rc.enabled
     where sa.session_id = p_session_id and sa.is_active and sa.teacher_status_code in ('CO_MAT', 'DI_MUON')
       and not exists (select from app.session_review_score sc
                        where sc.attendance_id = sa.id and sc.session_criterion_id = rc.id and sc.state <> 'CHUA_DANH_GIA');
    if v_missing > 0 then
      return format('Còn %s ô nhận xét chưa đánh giá.', v_missing);
    end if;
  end if;
  return null;
end;
$$;

-- ---------------------------------------------------------------------------
-- 11. Quyền gọi hàm
-- ---------------------------------------------------------------------------
revoke execute on function
  app.session_visible(uuid), app.review_average(uuid), app.assert_review_writable(uuid, boolean), app.exam_resolve_scores(app.session_exam, jsonb),
  app.parent_message_hint(uuid, uuid), app.open_session_review(uuid), app.set_review_criteria(uuid, jsonb), app.set_review_scores(uuid, jsonb),
  app.set_review_all_class(uuid, uuid, integer), app.set_student_review_note(uuid, uuid, text, text), app.set_review_exported(uuid, uuid, boolean),
  app.set_exam_config(uuid, text, numeric, text, numeric, numeric, numeric), app.set_exam_scores(uuid, jsonb),
  app.correct_exam_score_after_done(uuid, uuid, jsonb, text, text), app.session_pending_reason(uuid)
  from public, anon, authenticated;
-- Giao diện gọi (kiểm quyền bên trong): mở nhận xét, công tắc, chấm, Cả lớp, nhận xét chung, Đã xuất, cấu hình và điểm kiểm tra, gợi ý, lý do chưa Done.
grant execute on function
  app.session_visible(uuid), app.review_average(uuid), app.parent_message_hint(uuid, uuid), app.open_session_review(uuid),
  app.set_review_criteria(uuid, jsonb), app.set_review_scores(uuid, jsonb), app.set_review_all_class(uuid, uuid, integer),
  app.set_student_review_note(uuid, uuid, text, text), app.set_review_exported(uuid, uuid, boolean),
  app.set_exam_config(uuid, text, numeric, text, numeric, numeric, numeric), app.set_exam_scores(uuid, jsonb),
  app.correct_exam_score_after_done(uuid, uuid, jsonb, text, text), app.session_pending_reason(uuid)
  to authenticated;

select set_config('hmt.migration', '', false);

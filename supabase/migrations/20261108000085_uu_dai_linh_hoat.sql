-- Ưu đãi linh hoạt (Q-141, R-V2-45; hạn trước 12/11): chip "Ưu đãi linh hoạt" trên dòng báo giá và dòng đơn.
-- Làm gì:
--  (1) Tham số flexible_discount_max_percent: hạn mức mỗi dòng, mặc định 5%, Admin sửa 0 đến 20%, không ghi đè theo cơ sở.
--  (2) Cột app.discount_policy.is_flexible và một chính sách hệ thống UU_DAI_LINH_HOAT (kiểu PERCENT, nhân viên nhập tay): chính sách này không sửa,
--      không ngừng ở màn Chiết khấu (hạn mức chỉnh ở Cài đặt).
--  (3) price_apply_discounts: chính sách linh hoạt bắt buộc có % nhập tay, > 0 và không quá tham số; quá thì lỗi HMT_UU_DAI_VUOT_MUC
--      "Ưu đãi linh hoạt tối đa N%". % này cộng dồn vào trần tổng 20% như mọi chiết khấu % (vượt trần chỉ cảnh báo, R-V2-11).
--  (4) list_applicable_discount_policies: trả mức tối đa của chính sách linh hoạt từ tham số (không phải số cố định trong bảng) và cờ is_flexible.
-- Báo giá không có bước duyệt, Phiếu thu không đổi. Chỉ mục: không thêm (bảng discount_policy chỉ vài chục dòng, đã có chỉ mục hiệu lực).
-- Nhật ký "ai nhập bao nhiêu % trên dòng nào": các bảng quotation_line_discount, sales_order_line_discount đã có audit_log (người nhập, applied_value);
-- sự kiện trên dòng thời gian của đơn làm ở bước sau khi Chat chốt cách ghi (xem mô tả PR).

select set_config('hmt.migration', 'on', false);

insert into app.setting_def
  (key, name, value_type, unit, min_value, max_value, value, allow_branch_override, module, legacy_ref, description)
values
  ('flexible_discount_max_percent', 'Ưu đãi linh hoạt tối đa mỗi dòng', 'NUMERIC', '%', 0, 20, '5', false, 'BAN_HANG', 'R-V2-45',
   'Hạn mức % của chip "Ưu đãi linh hoạt" trên một dòng báo giá hoặc dòng đơn. Nhập quá thì máy chủ từ chối. Tính vào trần tổng chiết khấu (vượt trần chỉ cảnh báo).');

alter table app.discount_policy add column is_flexible boolean not null default false;
comment on column app.discount_policy.is_flexible is 'Chính sách "Ưu đãi linh hoạt" (R-V2-45): % nhập tay, hạn mức đọc từ tham số flexible_discount_max_percent; không sửa, không ngừng ở màn Chiết khấu.';

-- max_value của chính sách linh hoạt chỉ là giá trị tạm của bảng (check max_value > 0); hạn mức thật đọc từ tham số.
insert into app.discount_policy (code, name, kind, max_value, fixed_value, requires_approval, valid_from, is_flexible)
values ('UU_DAI_LINH_HOAT', 'Ưu đãi linh hoạt', 'PERCENT', 5, false, false, date '2026-01-01', true);

-- Luật R-V2-45: chính sách linh hoạt là chính sách hệ thống: ngoài migration không tạo thêm, không sửa, không ngừng.
create or replace function app.tg_discount_policy_flexible_guard()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  if app.is_migration() then
    return new;
  end if;
  if TG_OP = 'INSERT' and new.is_flexible then
    perform app.raise_error('HMT_CHINH_SACH_HE_THONG', 'Chính sách "Ưu đãi linh hoạt" là chính sách hệ thống, không tạo thêm.');
  end if;
  if TG_OP = 'UPDATE' and old.is_flexible
     and (new.is_flexible is distinct from old.is_flexible or new.name is distinct from old.name or new.kind is distinct from old.kind
          or new.max_value is distinct from old.max_value or new.fixed_value is distinct from old.fixed_value
          or new.requires_approval is distinct from old.requires_approval or new.is_active is distinct from old.is_active
          or new.valid_from is distinct from old.valid_from or new.valid_to is distinct from old.valid_to
          or new.package_type_codes is distinct from old.package_type_codes or new.branch_ids is distinct from old.branch_ids) then
    perform app.raise_error('HMT_CHINH_SACH_HE_THONG',
      'Ưu đãi linh hoạt là chính sách hệ thống: chỉnh hạn mức ở Cài đặt (Ưu đãi linh hoạt tối đa mỗi dòng), không sửa hay ngừng ở đây.');
  end if;
  return new;
end;
$$;
create trigger discount_policy_flexible_guard before insert or update on app.discount_policy
  for each row execute function app.tg_discount_policy_flexible_guard();

-- ---------------------------------------------------------------------------
-- app.price_apply_discounts (thay bản migration 045): thêm nhánh chính sách linh hoạt (R-V2-45); các luật cũ giữ nguyên.
-- Ai gọi: hàm tính giá (price_line, xem thử báo giá, tạo, sửa đơn). Đầu vào: số dòng, loại gói, cơ sở, ngày, mảng {policy_id, value}.
-- ---------------------------------------------------------------------------
create or replace function app.price_apply_discounts(
  p_line_no integer, p_package_type text, p_branch_id uuid, p_on date, p_discounts jsonb)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  e jsonb;
  d app.discount_policy;
  v_value numeric;
  v_percent numeric := 0;
  v_gift numeric := 0;
  v_gift_count integer := 0;
  v_ack boolean := false;
  v_applied jsonb := '[]'::jsonb;
  v_seen uuid[] := array[]::uuid[];
  v_flex_max numeric;
begin
  for e in select * from jsonb_array_elements(coalesce(p_discounts, '[]'::jsonb)) loop
    select * into d from app.discount_policy where id = nullif(e ->> 'policy_id', '')::uuid;
    if d.id is null then
      perform app.raise_error('HMT_CHINH_SACH_KHONG_CO', format('Dòng %s: chính sách chiết khấu không có.', p_line_no));
    end if;
    -- Luật: một chính sách chỉ áp một lần trên dòng.
    if d.id = any (v_seen) then
      perform app.raise_error('HMT_CHINH_SACH_TRUNG', format('Dòng %s: chính sách "%s" chọn hai lần.', p_line_no, d.name));
    end if;
    v_seen := v_seen || d.id;
    -- Luật R-TIEN-29: chính sách còn dùng, còn hiệu lực, đúng loại gói, đúng cơ sở.
    if not d.is_active or d.valid_from > p_on or (d.valid_to is not null and d.valid_to < p_on)
       or (cardinality(d.package_type_codes) > 0 and not p_package_type = any (d.package_type_codes))
       or (cardinality(d.branch_ids) > 0 and not p_branch_id = any (d.branch_ids)) then
      perform app.raise_error('HMT_CHINH_SACH_KHONG_AP_DUNG',
        format('Dòng %s: chính sách "%s" không áp dụng cho gói, cơ sở hoặc ngày này.', p_line_no, d.name));
    end if;
    -- Luật R-TIEN-36: mức do nhân viên điền, không quá mức tối đa; chính sách "áp đúng mức" lấy đúng mức tối đa.
    -- Luật R-V2-45 (Ưu đãi linh hoạt, Q-141): % do nhân viên nhập tay (bắt buộc nhập, không có mức mặc định), hạn mức mỗi dòng đọc từ
    -- tham số flexible_discount_max_percent (mặc định 5%, Admin sửa 0 đến 20%); nhập quá thì từ chối. Tính vào trần tổng như mọi chiết khấu %.
    if d.is_flexible then
      v_flex_max := app.get_setting('flexible_discount_max_percent')::numeric;
      v_value := nullif(e ->> 'value', '')::numeric;
      if v_value is null or v_value <= 0 then
        perform app.raise_error('HMT_UU_DAI_THIEU_MUC', format('Dòng %s: nhập %% ưu đãi linh hoạt lớn hơn 0.', p_line_no));
      end if;
      if v_value > v_flex_max then
        perform app.raise_error('HMT_UU_DAI_VUOT_MUC', format('Ưu đãi linh hoạt tối đa %s%%', trim_scale(v_flex_max)));
      end if;
    else
      v_value := case when d.fixed_value then d.max_value else nullif(e ->> 'value', '')::numeric end;
      v_value := coalesce(v_value, case when d.kind = 'PERCENT' then d.max_value end);
      if v_value is null or v_value <= 0 or v_value > d.max_value then
        perform app.raise_error('HMT_CHIET_KHAU_VUOT_MUC',
          format('Dòng %s: mức của chính sách "%s" phải lớn hơn 0 và không quá %s.', p_line_no, d.name, d.max_value));
      end if;
    end if;
    if d.kind = 'PERCENT' then
      v_percent := v_percent + v_value;
    else
      -- Luật Đ174: một dòng dùng tối đa MỘT chính sách tặng giờ.
      v_gift_count := v_gift_count + 1;
      if v_gift_count > 1 then
        perform app.raise_error('HMT_CHI_MOT_CHINH_SACH_TANG_GIO', format('Dòng %s: chỉ dùng được một chính sách tặng giờ.', p_line_no));
      end if;
      v_gift := v_value;
    end if;
    v_ack := v_ack or d.requires_approval;
    v_applied := v_applied || jsonb_build_object('policy_id', d.id, 'policy_code', d.code, 'policy_name', d.name,
                                                 'kind', d.kind, 'applied_value', v_value, 'requires_approval', d.requires_approval);
  end loop;
  if v_percent > 100 then -- allow-number: phần trăm tối đa 100
    perform app.raise_error('HMT_CHIET_KHAU_SAI', format('Dòng %s: tổng chiết khấu phần trăm không quá 100.', p_line_no));
  end if;
  return jsonb_build_object('percent', v_percent, 'gift_hours', v_gift, 'needs_acknowledgement', v_ack, 'applied', v_applied);
end;
$$;

-- ---------------------------------------------------------------------------
-- app.list_applicable_discount_policies (thay bản migration 055): thêm is_flexible và mức tối đa của chính sách linh hoạt từ tham số.
-- ---------------------------------------------------------------------------
create or replace function app.list_applicable_discount_policies(p_opportunity_id uuid)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  v_opp app.opportunity;
  v_on date := (now() at time zone 'Asia/Ho_Chi_Minh')::date;
begin
  v_opp := app.assert_quotation_helper_access(p_opportunity_id);
  return coalesce((
    select jsonb_agg(jsonb_build_object(
             'id', d.id, 'code', d.code, 'name', d.name, 'kind', d.kind,
             'max_value', case when d.is_flexible then app.get_setting('flexible_discount_max_percent')::numeric else d.max_value end,
             'is_flexible', d.is_flexible, 'fixed_value', d.fixed_value,
             'requires_approval', d.requires_approval, 'package_type_codes', to_jsonb(d.package_type_codes)) order by d.code)
      from app.discount_policy d
     where d.is_active and d.valid_from <= v_on and (d.valid_to is null or d.valid_to >= v_on)
       and (cardinality(d.branch_ids) = 0 or v_opp.branch_id = any (d.branch_ids))), '[]'::jsonb);
end;
$$;

select set_config('hmt.migration', '', false);

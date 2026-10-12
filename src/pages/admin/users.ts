// Đọc tài khoản người dùng cho QT-01, QT-02 (RLS: theo quyền Tài khoản · Xem).
import type { SupabaseClient } from '@supabase/supabase-js';
import { fetchRows } from '../../lib/db';
import { foldText } from '../../lib/format';
import type { SortState } from '../../ui/Data';

export type UserRow = {
  id: string;
  display_name: string;
  login_name: string;
  staff_code: string | null;
  is_locked: boolean;
  lock_reason: string | null;
  temp_locked_until: string | null;
  failed_login_count: number;
  last_login_at: string | null;
  must_change_password: boolean;
  created_at: string;
  branch: { id: string; code: string; name: string } | null;
  user_role: { role_code: string; is_active: boolean }[];
};

/** Trạng thái suy ra từ tài khoản (không phải danh mục). */
export type UserStatus = 'active' | 'locked' | 'temp';
export type UserFilters = { search: string; role: string; branch: string; status: UserStatus | '' };
export const NO_FILTERS: UserFilters = { search: '', role: '', branch: '', status: '' };

const COLUMNS =
  'id, display_name, login_name, staff_code, is_locked, lock_reason, temp_locked_until, failed_login_count, last_login_at, must_change_password, created_at, branch:branch_id(id, code, name), user_role(role_code, is_active)';

export function userStatus(user: UserRow, now: Date = new Date()): UserStatus {
  if (user.is_locked) return 'locked';
  if (user.temp_locked_until && new Date(user.temp_locked_until) > now) return 'temp';
  return 'active';
}

export function activeRoles(user: UserRow): string[] {
  return user.user_role.filter((r) => r.is_active).map((r) => r.role_code);
}

export function countActiveFilters(filters: UserFilters): number {
  return Object.values(filters).filter((v) => v !== '').length;
}

export async function loadUsers(
  supabase: SupabaseClient,
  filters: UserFilters,
  sort: SortState,
  range: { page: number; pageSize: number } | null,
  onlyIds?: string[],
): Promise<{ rows: UserRow[]; total: number }> {
  const app = supabase.schema('app');
  // QT-01 chỉ gồm nhân viên, giáo viên, trợ giảng; tài khoản học sinh ở QT-13.
  let request = app
    .from('user_account')
    .select(COLUMNS, { count: 'exact' })
    .is('student_code', null);

  if (onlyIds) request = request.in('id', onlyIds);
  if (filters.search.trim() !== '') {
    // Cột search_text đã gấp chữ (bỏ dấu, chữ thường) nên gõ không dấu vẫn ra.
    const term = foldText(filters.search.trim()).replace(/[%_,()]/g, ' ');
    request = request.ilike('search_text', `%${term}%`);
  }
  if (filters.branch !== '') request = request.eq('branch_id', filters.branch);
  if (filters.status === 'locked') request = request.eq('is_locked', true);
  if (filters.status === 'temp') {
    request = request.eq('is_locked', false).gt('temp_locked_until', new Date().toISOString());
  }
  if (filters.status === 'active') {
    request = request
      .eq('is_locked', false)
      .or(`temp_locked_until.is.null,temp_locked_until.lte.${new Date().toISOString()}`);
  }
  if (filters.role !== '') {
    // Lọc theo vai trò: lấy id người có vai trò đó trước, để cột Vai trò vẫn hiện đủ mọi vai trò của họ.
    const holders = await fetchRows<{ user_id: string }>(
      app.from('user_role').select('user_id').eq('role_code', filters.role).eq('is_active', true),
    );
    request = request.in(
      'id',
      holders.rows.map((r) => r.user_id),
    );
  }

  request = request.order(sort?.key ?? 'display_name', {
    ascending: (sort?.direction ?? 'asc') === 'asc',
    nullsFirst: false,
  });
  if (range) {
    request = request.range((range.page - 1) * range.pageSize, range.page * range.pageSize - 1);
  }
  return fetchRows<UserRow>(request);
}

export async function loadUser(supabase: SupabaseClient, id: string): Promise<UserRow | null> {
  const { rows } = await fetchRows<UserRow>(
    supabase
      .schema('app')
      .from('user_account')
      .select(COLUMNS)
      .eq('id', id)
      .is('student_code', null)
      .limit(1),
  );
  return rows[0] ?? null;
}

export type LoginEventRow = { id: number; at: string; result: string; ip: string | null };

export async function loadLoginEvents(
  supabase: SupabaseClient,
  userId: string,
  limit: number,
): Promise<LoginEventRow[]> {
  const { rows } = await fetchRows<LoginEventRow>(
    supabase
      .schema('app')
      .from('login_event')
      .select('id, at, result, ip')
      .eq('user_id', userId)
      .order('at', { ascending: false })
      .limit(limit),
  );
  return rows;
}

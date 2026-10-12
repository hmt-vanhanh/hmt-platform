// QT-01 · Người dùng (danh sách). Bản 4b: xem, tìm, lọc, sắp xếp, lưu bộ lọc, xuất file, khoá / mở khoá.
// Tạo người dùng, sửa vai trò và cơ sở dựng ở PR 4c-2.
import { useState } from 'react';
import { keepPreviousData, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router';
import { ExportDialog, type ExportColumn } from '../../features/export/ExportDialog';
import { SavedFiltersMenu } from '../../features/filters/SavedFilters';
import { useSavedFilters } from '../../features/filters/useSavedFilters';
import { callFunction, useDb, useIntSetting } from '../../lib/db';
import { formatDateTime } from '../../lib/format';
import { useAccess } from '../../nav/AccessContext';
import { useAccessData } from '../../nav/accessData';
import { Button } from '../../ui/Button';
import { BulkActionBar, Pagination, Table, type Column, type SortState } from '../../ui/Data';
import { ConfirmDialog } from '../../ui/Dialogs';
import { StateView } from '../../ui/Feedback';
import { FilterBar } from '../../ui/FilterBar';
import { Select } from '../../ui/Overlays';
import { PageHeader } from '../../ui/Record';
import { useToast } from '../../ui/toastContext';
import { UserStatusBadge } from './UserStatusBadge';
import {
  NO_FILTERS,
  activeRoles,
  countActiveFilters,
  loadUsers,
  userStatus,
  type UserFilters,
  type UserRow,
  type UserStatus,
} from './users';

const SCREEN = 'QT-01';
const ALL = 'all';
const STATUS_OPTIONS: { value: UserStatus; label: string }[] = [
  { value: 'active', label: 'Đang dùng' },
  { value: 'locked', label: 'Khoá' },
  { value: 'temp', label: 'Tạm khoá' },
];

export function UsersListPage() {
  const supabase = useDb();
  const access = useAccess();
  const reference = useAccessData();
  const queryClient = useQueryClient();
  const toast = useToast();
  const pageSize = useIntSetting('list_page_size');
  const saved = useSavedFilters<UserFilters>(SCREEN);

  const [filters, setFilters] = useState<UserFilters>(NO_FILTERS);
  const [sort, setSort] = useState<SortState>(null);
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [exportOpen, setExportOpen] = useState(false);
  const [lockAction, setLockAction] = useState<'lock' | 'unlock' | null>(null);
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const [defaultApplied, setDefaultApplied] = useState(false);

  // Bộ lọc mặc định đã lưu (CHUNG-19) áp một lần khi mở màn, ngay khi danh sách bộ lọc tải xong.
  if (!defaultApplied && saved.data) {
    setDefaultApplied(true);
    const preset = saved.data.find((f) => f.is_default);
    if (preset) setFilters({ ...NO_FILTERS, ...preset.filters });
  }

  const update = (next: UserFilters) => {
    setFilters(next);
    setPage(1);
    setSelected(new Set());
  };

  const list = useQuery({
    queryKey: ['users', filters, sort, page, pageSize],
    enabled: pageSize !== null,
    placeholderData: keepPreviousData,
    queryFn: () => loadUsers(supabase, filters, sort, { page, pageSize: pageSize ?? 1 }),
  });

  const roles = reference.data?.roles ?? [];
  const branches = reference.data?.branches ?? [];
  const roleName = (code: string) => roles.find((r) => r.code === code)?.name ?? code;
  const rows = list.data?.rows ?? [];
  const canEdit = access.can('ADMIN', 'SUA');
  const canExport = access.can('ACCOUNT', 'XUAT');

  const columns: Column<UserRow>[] = [
    {
      key: 'staff_code',
      header: 'Mã',
      sortable: true,
      cell: (user) => <span className="tabular font-mono">{user.staff_code ?? '—'}</span>,
    },
    {
      key: 'display_name',
      header: 'Họ tên',
      primary: true,
      sortable: true,
      cell: (user) => (
        <span className="flex flex-col">
          <Link
            to={`/crm/quan-tri/nguoi-dung/${user.id}`}
            className="focus-ring rounded-sm font-medium text-link underline"
          >
            {user.display_name}
          </Link>
          <span className="text-caption text-fg-muted">{user.login_name}</span>
        </span>
      ),
    },
    {
      key: 'roles',
      header: 'Vai trò',
      cell: (user) => activeRoles(user).map(roleName).join(', ') || '—',
    },
    {
      key: 'branch',
      header: 'Cơ sở',
      cell: (user) => (user.branch ? `${user.branch.code} · ${user.branch.name}` : '—'),
    },
    { key: 'status', header: 'Trạng thái', cell: (user) => <UserStatusBadge user={user} /> },
    {
      key: 'last_login_at',
      header: 'Đăng nhập gần nhất',
      numeric: true,
      sortable: true,
      cell: (user) => formatDateTime(user.last_login_at) || 'Chưa đăng nhập',
    },
  ];

  const exportColumns: ExportColumn<UserRow>[] = [
    { key: 'staff_code', header: 'Mã', value: (u) => u.staff_code },
    { key: 'display_name', header: 'Họ tên', value: (u) => u.display_name },
    { key: 'login_name', header: 'Email đăng nhập', value: (u) => u.login_name },
    { key: 'roles', header: 'Vai trò', value: (u) => activeRoles(u).map(roleName).join(', ') },
    { key: 'branch', header: 'Cơ sở', value: (u) => u.branch?.code ?? '' },
    {
      key: 'status',
      header: 'Trạng thái',
      value: (u) => STATUS_OPTIONS.find((s) => s.value === userStatus(u))?.label ?? '',
    },
    {
      key: 'last_login_at',
      header: 'Đăng nhập gần nhất',
      value: (u) => formatDateTime(u.last_login_at),
    },
  ];

  const selectedRows = rows.filter((r) => selected.has(r.id));
  const targets = selectedRows.filter((r) => (lockAction === 'lock' ? !r.is_locked : r.is_locked));

  const runLock = async (reason: string) => {
    if (!lockAction) return;
    setBusy(true);
    setActionError(null);
    try {
      for (const user of targets) {
        await callFunction(supabase, 'admin-users', {
          action: lockAction,
          userId: user.id,
          reason: lockAction === 'lock' ? reason : null,
        });
      }
      toast({
        title:
          lockAction === 'lock'
            ? `Đã khoá ${targets.length} tài khoản`
            : `Đã mở khoá ${targets.length} tài khoản`,
      });
      setLockAction(null);
      setSelected(new Set());
    } catch (cause) {
      setActionError(cause instanceof Error ? cause.message : 'Chưa làm được, thử lại.');
    } finally {
      setBusy(false);
      await queryClient.invalidateQueries({ queryKey: ['users'] });
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Người dùng"
        codes={[SCREEN]}
        meta="Tài khoản nhân viên, giáo viên, trợ giảng"
        actions={
          <>
            {canExport && (
              <Button icon="download" onClick={() => setExportOpen(true)}>
                Xuất
              </Button>
            )}
            <Button
              variant="primary"
              icon="plus"
              disabled
              title="Có ở bản quản trị tiếp theo (4c-2)"
            >
              Tạo người dùng
            </Button>
          </>
        }
      />

      <FilterBar
        searchLabel="Tìm theo tên, mã, email"
        search={filters.search}
        onSearchChange={(search) => update({ ...filters, search })}
        resultCount={list.data ? list.data.total : null}
        activeCount={countActiveFilters(filters)}
        onClear={() => update(NO_FILTERS)}
        filters={
          <>
            <Select
              label="Vai trò"
              value={filters.role || ALL}
              onChange={(v) => update({ ...filters, role: v === ALL ? '' : v })}
              options={[
                { value: ALL, label: 'Mọi vai trò' },
                ...roles.map((r) => ({ value: r.code, label: r.name })),
              ]}
              className="w-44 max-sm:flex-1"
            />
            <Select
              label="Cơ sở"
              value={filters.branch || ALL}
              onChange={(v) => update({ ...filters, branch: v === ALL ? '' : v })}
              options={[
                { value: ALL, label: 'Mọi cơ sở' },
                ...branches.map((b) => ({ value: b.id, label: `${b.code} · ${b.name}` })),
              ]}
              className="w-44 max-sm:flex-1"
            />
            <Select
              label="Trạng thái"
              value={filters.status || ALL}
              onChange={(v) => update({ ...filters, status: v === ALL ? '' : (v as UserStatus) })}
              options={[{ value: ALL, label: 'Mọi trạng thái' }, ...STATUS_OPTIONS]}
              className="w-40 max-sm:flex-1"
            />
          </>
        }
        extras={<SavedFiltersMenu screenCode={SCREEN} current={filters} onApply={update} />}
      />

      {canEdit && (
        <BulkActionBar count={selected.size} onClear={() => setSelected(new Set())}>
          <Button icon="forbidden" onClick={() => setLockAction('lock')}>
            Khoá
          </Button>
          <Button icon="unlock" onClick={() => setLockAction('unlock')}>
            Mở khoá
          </Button>
        </BulkActionBar>
      )}

      {list.isError ? (
        <div className="rounded-card border border-border bg-surface">
          <StateView
            kind="error"
            title="Không tải được danh sách"
            headingLevel={2}
            actions={<Button onClick={() => void list.refetch()}>Thử lại</Button>}
          >
            {list.error.message}
          </StateView>
        </div>
      ) : (
        <Table
          caption="Danh sách người dùng"
          columns={columns}
          rows={rows}
          rowKey={(user) => user.id}
          rowLabel={(user) => user.display_name}
          loading={list.isPending}
          sort={sort}
          onSortChange={(next) => {
            setSort(next);
            setPage(1);
          }}
          {...(canEdit ? { selected, onSelectedChange: setSelected } : {})}
          empty={
            <StateView
              kind="empty"
              title="Không có tài khoản nào khớp"
              headingLevel={2}
              actions={<Button onClick={() => update(NO_FILTERS)}>Xoá lọc</Button>}
            >
              Thử bỏ bớt điều kiện lọc hoặc tìm bằng tên khác.
            </StateView>
          }
        />
      )}

      {list.data && pageSize !== null && (
        <Pagination
          page={page}
          pageSize={pageSize}
          total={list.data.total}
          onPageChange={setPage}
        />
      )}

      <ExportDialog
        open={exportOpen}
        onOpenChange={setExportOpen}
        moduleCode="ACCOUNT"
        fileName="nguoi-dung"
        columns={exportColumns}
        filteredCount={list.data?.total ?? 0}
        selectedCount={selected.size}
        filters={filters}
        loadRows={async (scope) =>
          (
            await loadUsers(
              supabase,
              scope === 'selected' ? NO_FILTERS : filters,
              sort,
              null,
              scope === 'selected' ? [...selected] : undefined,
            )
          ).rows
        }
      />

      <ConfirmDialog
        open={lockAction !== null}
        onOpenChange={(open) => !open && setLockAction(null)}
        tone={lockAction === 'lock' ? 'danger' : 'neutral'}
        title={
          lockAction === 'lock'
            ? `Khoá ${targets.length} tài khoản?`
            : `Mở khoá ${targets.length} tài khoản?`
        }
        description={
          targets.length === 0
            ? 'Không có tài khoản nào trong các dòng đã chọn cần thao tác này.'
            : lockAction === 'lock'
              ? `${targets.map((t) => t.display_name).join(', ')} sẽ bị đăng xuất ngay và không đăng nhập được nữa. Dữ liệu của họ được giữ nguyên.`
              : `${targets.map((t) => t.display_name).join(', ')} sẽ đăng nhập lại được.`
        }
        confirmLabel={lockAction === 'lock' ? 'Khoá tài khoản' : 'Mở khoá'}
        reasonLabel={lockAction === 'lock' ? 'Lý do khoá' : undefined}
        busy={busy}
        error={actionError}
        onConfirm={(reason) => {
          if (targets.length === 0) setLockAction(null);
          else void runLock(reason.text);
        }}
      />
    </div>
  );
}

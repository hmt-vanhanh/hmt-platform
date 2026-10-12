// QT-02 · Người dùng (bản ghi). Bản 4b dựng khuôn bản ghi: thông tin, vai trò, lịch sử đăng nhập,
// khoá / mở khoá có lý do, ghi chú + lịch sử thay đổi. Sửa vai trò, cơ sở, đặt lại mật khẩu, đặt lại
// hai bước, thu hồi phiên dựng ở PR 4c-2.
import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useParams } from 'react-router';
import type { FieldFormat } from '../../features/chatter/entries';
import { RecordChatter } from '../../features/chatter/RecordChatter';
import { callFunction, useDb, useIntSetting } from '../../lib/db';
import { formatDateTime } from '../../lib/format';
import { useAccess } from '../../nav/AccessContext';
import { useAccessData } from '../../nav/accessData';
import { Button } from '../../ui/Button';
import { Badge, Skeleton, Table, type BadgeTone, type Column } from '../../ui/Data';
import { ConfirmDialog } from '../../ui/Dialogs';
import { StateView } from '../../ui/Feedback';
import { Tabs } from '../../ui/Overlays';
import { Card, DefinitionList, PageHeader, RecordLayout } from '../../ui/Record';
import { useToast } from '../../ui/toastContext';
import { NotFoundView } from '../common/StatePages';
import { UserStatusBadge } from './UserStatusBadge';
import { activeRoles, loadLoginEvents, loadUser, type LoginEventRow } from './users';

const LIST_PATH = '/crm/quan-tri/nguoi-dung';

/** Kết quả đăng nhập (giá trị cố định của bảng app.login_event). */
const LOGIN_RESULT: Record<string, { label: string; tone: BadgeTone }> = {
  THANH_CONG: { label: 'Thành công', tone: 'success' },
  SAI_MAT_KHAU: { label: 'Sai mật khẩu', tone: 'warning' },
  TAI_KHOAN_KHOA: { label: 'Tài khoản đang khoá', tone: 'danger' },
  KHOA_TAM: { label: 'Đang tạm khoá', tone: 'warning' },
  KHONG_CO_TAI_KHOAN: { label: 'Không có tài khoản', tone: 'neutral' },
  LOI: { label: 'Lỗi hệ thống', tone: 'danger' },
};

const LOGIN_COLUMNS: Column<LoginEventRow>[] = [
  {
    key: 'at',
    header: 'Thời điểm',
    cell: (e) => <span className="tabular">{formatDateTime(e.at)}</span>,
  },
  {
    key: 'result',
    header: 'Kết quả',
    cell: (e) => {
      const result = LOGIN_RESULT[e.result];
      return <Badge tone={result?.tone}>{result?.label ?? e.result}</Badge>;
    },
  },
  {
    key: 'ip',
    header: 'Địa chỉ IP',
    cell: (e) => <span className="tabular font-mono">{e.ip ?? '—'}</span>,
  },
];

export function UserRecordPage() {
  const { id = '' } = useParams();
  const supabase = useDb();
  const access = useAccess();
  const reference = useAccessData();
  const queryClient = useQueryClient();
  const toast = useToast();
  const pageSize = useIntSetting('list_page_size');
  const [tab, setTab] = useState('info');
  const [confirm, setConfirm] = useState<'lock' | 'unlock' | null>(null);
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const user = useQuery({ queryKey: ['user', id], queryFn: () => loadUser(supabase, id) });
  const logins = useQuery({
    queryKey: ['user-logins', id, pageSize],
    enabled: tab === 'logins' && pageSize !== null,
    queryFn: () => loadLoginEvents(supabase, id, pageSize ?? 1),
  });

  if (user.isPending) {
    return (
      <div className="flex flex-col gap-4" aria-busy="true">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }
  if (user.isError) {
    return (
      <StateView
        kind="error"
        title="Không tải được tài khoản"
        actions={<Button onClick={() => void user.refetch()}>Thử lại</Button>}
      >
        {user.error.message}
      </StateView>
    );
  }
  // Không có, hoặc ngoài phạm vi được xem: báo cùng một kiểu, không lộ tài khoản có tồn tại hay không (S03-16).
  if (!user.data) return <NotFoundView />;

  const account = user.data;
  const roles = reference.data?.roles ?? [];
  const branches = reference.data?.branches ?? [];
  const roleNames = activeRoles(account).map(
    (code) => roles.find((r) => r.code === code)?.name ?? code,
  );
  const canEdit = access.can('ADMIN', 'SUA');

  const format: FieldFormat = {
    labels: {
      display_name: 'Họ tên',
      branch_id: 'Cơ sở',
      staff_code: 'Mã nhân viên',
      is_locked: 'Khoá tài khoản',
      lock_reason: 'Lý do khoá',
      must_change_password: 'Phải đổi mật khẩu',
    },
    value: (column, value) =>
      column === 'branch_id' ? (branches.find((b) => b.id === value)?.name ?? null) : null,
  };

  const runLock = async (reason: string) => {
    if (!confirm) return;
    setBusy(true);
    setActionError(null);
    try {
      await callFunction(supabase, 'admin-users', {
        action: confirm,
        userId: account.id,
        reason: confirm === 'lock' ? reason : null,
      });
      toast({ title: confirm === 'lock' ? 'Đã khoá tài khoản' : 'Đã mở khoá tài khoản' });
      setConfirm(null);
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['user', id] }),
        queryClient.invalidateQueries({ queryKey: ['users'] }),
        queryClient.invalidateQueries({ queryKey: ['chatter', 'USER_ACCOUNT', id] }),
      ]);
    } catch (cause) {
      setActionError(cause instanceof Error ? cause.message : 'Chưa làm được, thử lại.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        breadcrumb={[
          { label: 'Quản trị' },
          { label: 'Người dùng', to: LIST_PATH },
          { label: account.display_name },
        ]}
        title={account.display_name}
        codes={account.staff_code ? [account.staff_code] : []}
        meta={
          <>
            <UserStatusBadge user={account} />
            <span>
              {roleNames.join(' + ') || 'Chưa có vai trò'}
              {account.branch ? ` · ${account.branch.code} ${account.branch.name}` : ''}
            </span>
          </>
        }
      />

      {canEdit && (
        <div className="flex flex-wrap gap-2">
          {account.is_locked ? (
            <Button icon="unlock" onClick={() => setConfirm('unlock')}>
              Mở khoá
            </Button>
          ) : (
            <Button icon="forbidden" onClick={() => setConfirm('lock')}>
              Khoá
            </Button>
          )}
          <Button icon="edit" disabled title="Có ở bản quản trị tiếp theo (4c-2)">
            Sửa vai trò, cơ sở
          </Button>
          <Button disabled title="Có ở bản quản trị tiếp theo (4c-2)">
            Đặt lại mật khẩu
          </Button>
        </div>
      )}

      <RecordLayout
        aside={
          <RecordChatter
            entityType="USER_ACCOUNT"
            entityId={account.id}
            format={format}
            createdText="Tạo tài khoản."
          />
        }
      >
        <Card>
          <Tabs
            label="Nội dung tài khoản"
            value={tab}
            onChange={setTab}
            items={[
              {
                value: 'info',
                label: 'Thông tin',
                content: (
                  <DefinitionList
                    items={[
                      { label: 'Email đăng nhập', value: account.login_name },
                      { label: 'Mã nhân viên', value: account.staff_code },
                      {
                        label: 'Đổi mật khẩu lần đầu',
                        value: account.must_change_password ? 'Chưa đổi' : 'Đã đổi',
                      },
                      {
                        label: 'Đăng nhập gần nhất',
                        value: formatDateTime(account.last_login_at) || 'Chưa đăng nhập',
                      },
                      { label: 'Tạo lúc', value: formatDateTime(account.created_at) },
                    ]}
                  />
                ),
              },
              {
                value: 'roles',
                label: 'Vai trò và cơ sở',
                count: roleNames.length,
                content: (
                  <DefinitionList
                    items={[
                      {
                        label: 'Vai trò',
                        value: roleNames.length > 0 && (
                          <ul className="flex flex-wrap gap-1">
                            {roleNames.map((name) => (
                              <li key={name}>
                                <Badge>{name}</Badge>
                              </li>
                            ))}
                          </ul>
                        ),
                      },
                      {
                        label: 'Cơ sở',
                        value: account.branch && `${account.branch.code} · ${account.branch.name}`,
                      },
                    ]}
                  />
                ),
              },
              {
                value: 'logins',
                label: 'Lịch sử đăng nhập',
                content: logins.isError ? (
                  <StateView
                    kind="error"
                    title="Không tải được lịch sử đăng nhập"
                    headingLevel={2}
                    actions={<Button onClick={() => void logins.refetch()}>Thử lại</Button>}
                  />
                ) : (
                  <Table
                    caption="Lịch sử đăng nhập"
                    columns={LOGIN_COLUMNS}
                    rows={logins.data ?? []}
                    rowKey={(e) => String(e.id)}
                    rowLabel={(e) => formatDateTime(e.at)}
                    loading={logins.isPending}
                    empty={
                      <StateView kind="empty" title="Chưa có lần đăng nhập nào" headingLevel={2} />
                    }
                  />
                ),
              },
            ]}
          />
        </Card>
      </RecordLayout>

      <ConfirmDialog
        open={confirm !== null}
        onOpenChange={(open) => !open && setConfirm(null)}
        tone={confirm === 'lock' ? 'danger' : 'neutral'}
        title={
          confirm === 'lock'
            ? `Khoá tài khoản ${account.display_name}?`
            : `Mở khoá tài khoản ${account.display_name}?`
        }
        description={
          confirm === 'lock'
            ? 'Người này bị đăng xuất ngay ở mọi thiết bị và không đăng nhập được nữa. Dữ liệu được giữ nguyên, mở khoá lại được.'
            : 'Người này sẽ đăng nhập lại được bằng mật khẩu cũ.'
        }
        confirmLabel={confirm === 'lock' ? 'Khoá tài khoản' : 'Mở khoá'}
        reasonLabel={confirm === 'lock' ? 'Lý do khoá' : undefined}
        busy={busy}
        error={actionError}
        onConfirm={(reason) => void runLock(reason.text)}
      />
    </div>
  );
}

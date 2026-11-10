// BUOI-12 Buổi chưa hoàn tất (khuôn K03): buổi Đã chốt đã kết thúc mà giáo viên chưa hoàn tất, kèm hạn (R-GV-05) và lý do chưa Done (R-GIO-06). "Nhắc GV" ghi một
// thông báo cho giáo viên của buổi (app.remind_teacher_session); cổng giáo viên CHƯA có chỗ đọc thông báo (làm sau). "Mở buổi" sang BUOI-02.
import { useMemo, useState } from 'react';
import { ListScreen } from '../../list/ListScreen';
import type { ListState, ViewMode } from '../../list/types';
import { errorOf, useIntSetting } from '../../lib/db';
import { useDebounced } from '../../lib/useDebounced';
import { useAccess } from '../../nav/AccessContext';
import { useToast } from '../../ui/toastContext';
import { buildPendingConfig } from './sessionConfig';
import { EMPTY_ABSENT_STATE, buildPendingFilters } from './sessionLogic';
import { usePendingPage, useRefreshSessions, useRemindTeacher } from './useSessionData';

export function SessionPendingPage() {
  const access = useAccess();
  const toast = useToast();
  const remind = useRemindTeacher();
  const refreshData = useRefreshSessions();
  const pageSize = useIntSetting('list_page_size_default');
  const [state, setState] = useState<ListState>(EMPTY_ABSENT_STATE);
  const [view, setView] = useState<ViewMode>('list');
  const [paging, setPaging] = useState({ key: '', page: 0 });
  const debouncedSearch = useDebounced(state.search);
  const filters = useMemo(
    () => buildPendingFilters({ ...state, search: debouncedSearch }),
    [state, debouncedSearch],
  );
  const pagingKey = JSON.stringify(filters);
  const page = paging.key === pagingKey ? paging.page : 0;
  const setPage = (next: number) => setPaging({ key: pagingKey, page: next });
  const list = usePendingPage(filters, page * (pageSize ?? 0), pageSize);
  const rows = list.data?.rows ?? [];
  const total = list.data?.total ?? 0;
  const config = useMemo(
    () =>
      buildPendingConfig(access, access.can('SESSION', 'SUA'), (row) => {
        remind.mutate(row.id, {
          onSuccess: () =>
            toast({ tone: 'success', title: `Đã nhắc ${row.teacher_name ?? 'giáo viên'}` }),
          onError: (e) => toast({ tone: 'danger', title: errorOf(e).message }),
        });
      }),
    [access, remind, toast],
  );

  return (
    <ListScreen
      config={config}
      state={state}
      onStateChange={setState}
      view={view}
      onViewChange={setView}
      rows={rows}
      rowKey={(r) => r.id}
      rowLabel={(r) => `${r.class_code} ${r.start_time}`}
      loading={list.isPending || list.isPlaceholderData}
      error={list.isError ? errorOf(list.error).message : null}
      onRetry={() => void list.refetch()}
      onRefresh={() => void refreshData()}
      pager={{
        from: total === 0 ? 0 : page * (pageSize ?? 0) + 1,
        to: page * (pageSize ?? 0) + rows.length,
        total,
        ...(page > 0 ? { onPrev: () => setPage(page - 1) } : {}),
        ...(page * (pageSize ?? 0) + rows.length < total
          ? { onNext: () => setPage(page + 1) }
          : {}),
      }}
      emptyMessage={{
        title: 'Không có buổi nào chưa hoàn tất',
        hint: 'Buổi đã chốt mà giáo viên chưa hoàn tất trong hạn sẽ hiện ở đây (R-BUOI-02).',
      }}
    />
  );
}

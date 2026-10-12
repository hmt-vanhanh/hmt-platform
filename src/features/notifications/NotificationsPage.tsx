// CHUNG-12 · Trung tâm thông báo. Giai đoạn 0 chỉ có loại "được nhắc tên"; tên loại đọc từ danh mục.
import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router';
import { fetchRows, rpc, useDb, useIntSetting } from '../../lib/db';
import { formatWhen } from '../../lib/format';
import { Button } from '../../ui/Button';
import { cn } from '../../ui/cn';
import { Badge, Pagination, Skeleton } from '../../ui/Data';
import { StateView } from '../../ui/Feedback';
import { Icon } from '../../ui/icons';
import { PageHeader } from '../../ui/Record';
import { useToast } from '../../ui/toastContext';
import { entityPath } from '../records/entities';
import { UNREAD_KEY, type NotificationRow } from './notifications';

type Kind = { code: string; name: string };

export function NotificationsPage() {
  const supabase = useDb();
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const toast = useToast();
  const pageSize = useIntSetting('list_page_size');
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [page, setPage] = useState(1);

  const kinds = useQuery({
    queryKey: ['catalog', 'NOTIFICATION_KIND'],
    staleTime: Infinity,
    queryFn: async () => {
      const { rows } = await fetchRows<Kind>(
        supabase
          .schema('app')
          .from('catalog_item')
          .select('code, name')
          .eq('catalog_code', 'NOTIFICATION_KIND'),
      );
      return rows;
    },
  });

  const list = useQuery({
    queryKey: ['notifications', 'list', unreadOnly, page, pageSize],
    enabled: pageSize !== null,
    queryFn: async () => {
      const size = pageSize ?? 1;
      let request = supabase
        .schema('app')
        .from('notification')
        .select('id, kind, title, entity_type, entity_id, read_at, created_at', { count: 'exact' })
        .order('created_at', { ascending: false })
        .range((page - 1) * size, page * size - 1);
      if (unreadOnly) request = request.is('read_at', null);
      return fetchRows<NotificationRow>(request);
    },
  });

  const refresh = () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: ['notifications', 'list'] }),
      queryClient.invalidateQueries({ queryKey: UNREAD_KEY }),
    ]);

  const open = async (row: NotificationRow) => {
    if (!row.read_at) {
      await rpc(supabase, 'mark_notifications_read', { p_id: row.id });
      void refresh();
    }
    const path = entityPath(row.entity_type, row.entity_id);
    if (path) void navigate(path);
  };

  const markAll = async () => {
    try {
      const count = await rpc<number>(supabase, 'mark_notifications_read', { p_all: true });
      await refresh();
      toast({
        title:
          count > 0 ? `Đã đánh dấu ${count} thông báo là đã đọc` : 'Không còn thông báo chưa đọc',
      });
    } catch (cause) {
      toast({
        tone: 'danger',
        title: cause instanceof Error ? cause.message : 'Chưa đánh dấu được.',
      });
    }
  };

  const kindName = (code: string) => kinds.data?.find((k) => k.code === code)?.name ?? code;
  const rows = list.data?.rows ?? [];

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Thông báo"
        actions={
          <Button icon="checkMark" onClick={() => void markAll()}>
            Đánh dấu đã đọc tất cả
          </Button>
        }
      />
      <div role="group" aria-label="Lọc thông báo" className="flex gap-2">
        {[
          { value: false, label: 'Tất cả' },
          { value: true, label: 'Chưa đọc' },
        ].map((option) => (
          <button
            key={option.label}
            type="button"
            aria-pressed={unreadOnly === option.value}
            onClick={() => {
              setUnreadOnly(option.value);
              setPage(1);
            }}
            className={cn(
              'focus-ring tap inline-flex h-8 items-center rounded-full border px-3 text-label',
              unreadOnly === option.value
                ? 'border-action bg-selected font-semibold text-on-selected'
                : 'border-border-strong bg-surface hover:bg-hover-overlay',
            )}
          >
            {option.label}
          </button>
        ))}
      </div>

      <div className="rounded-card border border-border bg-surface">
        {list.isPending && (
          <div className="flex flex-col gap-3 p-4" aria-busy="true">
            <Skeleton className="w-2/3" />
            <Skeleton className="w-1/2" />
            <Skeleton className="w-3/5" />
          </div>
        )}
        {list.isError && (
          <StateView
            kind="error"
            title="Không tải được thông báo"
            headingLevel={2}
            actions={<Button onClick={() => void list.refetch()}>Thử lại</Button>}
          >
            Kiểm tra mạng rồi bấm Thử lại.
          </StateView>
        )}
        {list.isSuccess && rows.length === 0 && (
          <StateView kind="empty" title="Không có thông báo" headingLevel={2}>
            {unreadOnly
              ? 'Bạn đã đọc hết thông báo.'
              : 'Khi đồng nghiệp nhắc tên bạn trong ghi chú, thông báo sẽ hiện ở đây.'}
          </StateView>
        )}
        {list.isSuccess && rows.length > 0 && (
          <ul className="divide-y divide-border">
            {rows.map((row) => (
              <li key={row.id}>
                <button
                  type="button"
                  onClick={() => void open(row)}
                  className="focus-ring flex min-h-14 w-full items-start gap-3 px-4 py-3 text-left hover:bg-hover-overlay"
                >
                  <span
                    className={cn(
                      'mt-2 size-2 shrink-0 rounded-full',
                      row.read_at ? 'bg-transparent' : 'bg-action',
                    )}
                    aria-hidden="true"
                  />
                  <span className="min-w-0 flex-1">
                    <span className={cn('block', !row.read_at && 'font-semibold')}>
                      {!row.read_at && <span className="sr-only">Chưa đọc: </span>}
                      {row.title}
                    </span>
                    <span className="mt-1 flex flex-wrap items-center gap-2 text-label text-fg-muted">
                      <Badge>{kindName(row.kind)}</Badge>
                      <span className="tabular">{formatWhen(row.created_at)}</span>
                    </span>
                  </span>
                  <Icon name="chevronRight" size={16} className="mt-1 shrink-0 text-fg-muted" />
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
      {list.isSuccess && pageSize !== null && (
        <Pagination
          page={page}
          pageSize={pageSize}
          total={list.data.total}
          onPageChange={setPage}
        />
      )}
    </div>
  );
}

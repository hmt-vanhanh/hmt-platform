// Thông báo của người đang đăng nhập (bảng app.notification, RLS chỉ cho thấy thông báo của mình).
import { useQuery } from '@tanstack/react-query';
import { fetchRows, useDb } from '../../lib/db';

export type NotificationRow = {
  id: string;
  kind: string;
  title: string;
  entity_type: string | null;
  entity_id: string | null;
  read_at: string | null;
  created_at: string;
};

const REFRESH_MS = 60_000; // allow-number: chu kỳ hỏi lại số thông báo chưa đọc (một phút), không phải số nghiệp vụ
export const UNREAD_KEY = ['notifications', 'unread'];

/** Số thông báo chưa đọc, cho chấm đếm trên chuông. */
export function useUnreadCount(): number {
  const supabase = useDb();
  const query = useQuery({
    queryKey: UNREAD_KEY,
    refetchInterval: REFRESH_MS,
    queryFn: async () => {
      const { total } = await fetchRows<{ id: string }>(
        supabase
          .schema('app')
          .from('notification')
          .select('id', { count: 'exact', head: true })
          .is('read_at', null),
      );
      return total;
    },
  });
  return query.data ?? 0;
}

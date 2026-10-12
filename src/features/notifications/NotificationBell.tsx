import { Link } from 'react-router';
import { Icon } from '../../ui/icons';
import { useUnreadCount } from './notifications';

const MAX_SHOWN = 99; // allow-number: số lớn nhất hiện trên chấm đếm, quá thì ghi "99+"

/** Chuông trên thanh trên: mở trung tâm thông báo (CHUNG-12), có chấm đếm số chưa đọc. */
export function NotificationBell() {
  const unread = useUnreadCount();
  return (
    <Link
      to="/crm/thong-bao"
      aria-label={unread > 0 ? `Thông báo: ${unread} chưa đọc` : 'Thông báo'}
      title="Thông báo"
      className="focus-ring touch-target relative inline-flex items-center justify-center rounded-md text-fg hover:bg-hover-overlay"
    >
      <Icon name="bell" />
      {unread > 0 && (
        <span
          aria-hidden="true"
          className="tabular absolute top-0.5 right-0 inline-flex min-w-5 items-center justify-center rounded-full bg-action px-1 text-caption font-semibold text-on-action"
        >
          {unread > MAX_SHOWN ? `${MAX_SHOWN}+` : unread}
        </span>
      )}
    </Link>
  );
}

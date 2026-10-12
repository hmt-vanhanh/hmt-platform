import { formatTime } from '../../lib/format';
import { Badge } from '../../ui/Data';
import { userStatus, type UserRow } from './users';

/** Nhãn trạng thái tài khoản kèm dòng giải thích (lý do khoá, giờ tự mở). */
export function UserStatusBadge({ user }: { user: UserRow }) {
  const status = userStatus(user);
  if (status === 'locked') {
    return (
      <span className="flex flex-col items-start gap-0.5">
        <Badge tone="danger" icon="forbidden">
          Khoá
        </Badge>
        {user.lock_reason && <span className="text-caption text-fg-muted">{user.lock_reason}</span>}
      </span>
    );
  }
  if (status === 'temp') {
    return (
      <span className="flex flex-col items-start gap-0.5">
        <Badge tone="warning" icon="clock">
          Tạm khoá
        </Badge>
        <span className="text-caption text-fg-muted">
          Sai mật khẩu {user.failed_login_count} lần · tự mở lúc{' '}
          {formatTime(user.temp_locked_until)}
        </span>
      </span>
    );
  }
  return (
    <Badge tone="success" icon="checkMark">
      Đang dùng
    </Badge>
  );
}

// CHUNG-14 · Trang chủ CRM (việc của tôi hôm nay). Giai đoạn 0 chỉ có khung: thẻ số để trống ("—")
// vì chưa có lịch hẹn, phiếu, buổi học, ticket; thẻ nào hiện là theo quyền trong ma trận.
import { Link } from 'react-router';
import { useUnreadCount } from '../../features/notifications/notifications';
import { useAuth } from '../../lib/auth/authContext';
import { useAccess } from '../../nav/AccessContext';
import { StateView } from '../../ui/Feedback';
import { Card, PageHeader, StatTile } from '../../ui/Record';

type Tile = { label: string; hint: string; show: boolean };

export function CrmHomePage() {
  const { claims } = useAuth();
  const access = useAccess();
  const unread = useUnreadCount();

  const tiles: Tile[] = [
    {
      label: 'Lịch hẹn hôm nay',
      hint: 'Có từ giai đoạn 1',
      show: access.featureOn('BAN_HANG') && access.can('OPPORTUNITY', 'XEM'),
    },
    {
      label: 'Việc chờ tôi duyệt',
      hint: 'Có từ giai đoạn 1',
      show: access.canAnyModule('DUYET'),
    },
    {
      label: 'Buổi chưa điểm danh',
      hint: 'Có từ giai đoạn 3',
      show: access.featureOn('VAN_HANH_LOP') && access.can('SESSION', 'XEM'),
    },
    { label: 'Ticket sắp quá hạn', hint: 'Có từ giai đoạn 2', show: access.can('TICKET', 'XEM') },
  ].filter((tile) => tile.show);

  return (
    <div className="flex flex-col gap-4">
      <PageHeader title="Trang chủ" meta={`Xin chào, ${claims?.name ?? ''}`} />
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <StatTile label="Thông báo chưa đọc" value={unread} to="/crm/thong-bao" />
        {tiles.map((tile) => (
          <StatTile key={tile.label} label={tile.label} value={null} hint={tile.hint} />
        ))}
      </div>
      <Card className="p-0">
        <StateView kind="empty" title="Hôm nay chưa có việc nào" headingLevel={2}>
          Việc cần làm của bạn (lịch hẹn, phiếu chờ duyệt, buổi chưa điểm danh, ticket) sẽ hiện ở
          đây khi các phân hệ được đưa vào dùng. Bạn có thể xem{' '}
          <Link to="/crm/thong-bao" className="text-link underline">
            thông báo
          </Link>{' '}
          hoặc bấm ô tìm kiếm ở trên.
        </StateView>
      </Card>
    </div>
  );
}

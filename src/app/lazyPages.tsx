import { lazy } from 'react';

// Màn nặng tải riêng khi mở tới (bản build chia nhỏ, trang đăng nhập không phải tải cả phần quản trị).
export const NotificationsPage = lazy(() =>
  import('../features/notifications/NotificationsPage').then((m) => ({
    default: m.NotificationsPage,
  })),
);
export const UsersListPage = lazy(() =>
  import('../pages/admin/UsersListPage').then((m) => ({ default: m.UsersListPage })),
);
export const UserRecordPage = lazy(() =>
  import('../pages/admin/UserRecordPage').then((m) => ({ default: m.UserRecordPage })),
);
export const PatternGalleryPage = lazy(() =>
  import('../pages/crm/PatternGalleryPage').then((m) => ({ default: m.PatternGalleryPage })),
);

// GV-02 Hôm nay (cổng giáo viên). Hôm nay không có buổi: thật (tài khoản giả gv.cs5 chưa có buổi). Có buổi và việc sắp trễ hạn: dữ liệu giả
// do bài chặn lời gọi app.teacher_today (hàm đã có bài pgTAP 108) để kiểm cách hiện. Không cần ghi gì vào cơ sở dữ liệu.
import { expect, test } from '@playwright/test';
import { PASSWORD, expectAccessible, loginStaff } from './helpers';

test.skip(!PASSWORD, 'Cần SEED_PASSWORD.');

test('GV-02: hôm nay không có buổi dạy thì báo trống, có đường dẫn sang Lịch dạy', async ({
  page,
}) => {
  await loginStaff(page, 'gv.cs5');
  await expect(page).toHaveURL(/\/gv$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Hôm nay' })).toBeVisible();
  await expect(page.getByText('Hôm nay bạn không có buổi dạy')).toBeVisible();
  await expect(page.getByText('VIỆC SẮP TRỄ HẠN')).toHaveCount(0);
  await expect(page.getByRole('link', { name: 'Xem lịch dạy' })).toBeVisible();
  await expectAccessible(page);
});

test('GV-02: có buổi: nhóm việc sắp trễ hạn và danh sách buổi hôm nay; không có nhóm quá hạn (R-V2-37)', async ({
  page,
}) => {
  const base = {
    class_code: 'LTEST',
    subject_name: 'Toán',
    level_name: 'A',
    class_type_name: 'cơ bản',
    room_name: 'P201',
    type_code: 'CHINH',
    type_name: 'Buổi chính',
  };
  const inHours = (h: number) => new Date(Date.now() + h * 3_600_000).toISOString();
  const doneSession = {
    ...base,
    id: 'a',
    start_time: '08:00',
    end_time: '09:30',
    session_no: 9,
    done: true,
    deadline_at: inHours(-2),
  };
  const lateSession = {
    ...base,
    id: 'b',
    start_time: '14:00',
    end_time: '15:30',
    session_no: 6,
    done: false,
    deadline_at: inHours(1),
  };
  // Lời gọi sang địa chỉ Supabase là khác nguồn gốc: trả kèm tiêu đề CORS và trả lời luôn lời hỏi trước (OPTIONS).
  const cors = {
    'access-control-allow-origin': '*',
    'access-control-allow-headers': '*',
    'access-control-allow-methods': 'POST, OPTIONS',
  };
  await page.route('**/rest/v1/rpc/teacher_today*', (route) =>
    route.request().method() === 'OPTIONS'
      ? route.fulfill({ status: 204, headers: cors })
      : route.fulfill({
          status: 200,
          contentType: 'application/json',
          headers: cors,
          body: JSON.stringify({
            today: '2026-10-24',
            sessions: [doneSession, lateSession],
            urgent: [lateSession],
            next_session: null,
          }),
        }),
  );
  await loginStaff(page, 'gv.cs5');
  await expect(page.getByText('Thứ Bảy 24/10')).toBeVisible();
  const urgent = page.getByRole('region', { name: 'VIỆC SẮP TRỄ HẠN' });
  await expect(urgent.getByText('Toán · cơ bản A · Buổi 6')).toBeVisible();
  await expect(urgent.getByText('Còn 1 giờ')).toBeVisible();
  const today = page.getByRole('region', { name: /BUỔI HÔM NAY/ });
  await expect(today.getByRole('listitem')).toHaveCount(2);
  await expect(today.getByText('Đã hoàn tất')).toBeVisible();
  await expect(today.getByText('Cần hoàn tất')).toBeVisible();
  await expect(page.getByText(/quá hạn/i)).toHaveCount(0);
  await expectAccessible(page);
});

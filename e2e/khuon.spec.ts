// PR 4b: khuôn dùng chung chạy trên màn Người dùng (QT-01, QT-02), tìm kiếm (CHUNG-11), thông báo
// (CHUNG-12), trang chủ (CHUNG-14), xuất file (CHUNG-18), bộ lọc yêu thích (CHUNG-19), ghi chú + lịch sử
// (CHUNG-22), hộp thoại xác nhận và rời trang (CHUNG-26).
import { readFileSync } from 'node:fs';
import { expect, test } from '@playwright/test';
import {
  DB_URL,
  DOMAIN,
  PASSWORD,
  expectAccessible,
  isPhone,
  loginAdmin,
  loginStaff,
  signOut,
  sql,
} from './helpers';

test.skip(
  !PASSWORD || !DB_URL,
  'Cần SEED_PASSWORD và DB_URL (tài khoản giả, dọn thiết bị hai bước).',
);

// Các bài trong file dùng chung một tài khoản quản trị (đăng ký lại thiết bị hai bước mỗi lần): chạy lần lượt.
test.describe.configure({ mode: 'default' });

const USERS = '/crm/quan-tri/nguoi-dung';

test('QT-01: danh sách người dùng, tìm không dấu, lọc, sắp xếp; điện thoại thành thẻ', async ({
  page,
}) => {
  await loginAdmin(page);
  await page.goto(USERS);
  await expect(page.getByRole('heading', { level: 1, name: 'Người dùng' })).toBeVisible();
  const list = isPhone(page)
    ? page.getByRole('list', { name: 'Danh sách người dùng' })
    : page.getByRole('table', { name: 'Danh sách người dùng' });
  await expect(list.getByRole('link', { name: 'Kế toán (giả)' })).toBeVisible();
  // Tài khoản học sinh không nằm ở màn này (QT-13).
  await expect(page.getByText('Học sinh (giả)')).toHaveCount(0);
  await expectAccessible(page);

  // Tìm không cần gõ dấu (S03-15).
  await page.getByRole('searchbox', { name: 'Tìm theo tên, mã, email' }).fill('truong cs1');
  await expect(list.getByRole('link')).toHaveText(['Trưởng CS1 (giả)']);
  await expect(page.getByText('1 kết quả')).toBeVisible();
  await page.getByRole('button', { name: /Xoá lọc/ }).click();

  // Lọc theo trạng thái: tài khoản đã khoá hiện nhãn Khoá kèm lý do.
  await page.getByRole('combobox', { name: 'Trạng thái' }).click();
  await page.getByRole('option', { name: 'Khoá', exact: true }).click();
  await expect(list.getByRole('link')).toHaveText(['Đã nghỉ việc (giả)']);
  await expect(list.getByText('Khoá', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: /Xoá lọc/ }).click();

  // Lọc theo vai trò vẫn hiện đủ mọi vai trò của người đó.
  await page.getByRole('combobox', { name: 'Vai trò' }).click();
  await page.getByRole('option', { name: 'Tuyển sinh' }).click();
  await expect(list.getByRole('link', { name: 'Trưởng kiêm Sale CS5 (giả)' })).toBeVisible();
  await expect(
    list.getByText(/Trưởng cơ sở, .*Tuyển sinh|Tuyển sinh, .*Trưởng cơ sở/),
  ).toBeVisible();

  if (!isPhone(page)) {
    await page.getByRole('button', { name: /Xoá lọc/ }).click();
    await page.getByRole('button', { name: 'Họ tên' }).click();
    await page.getByRole('button', { name: 'Họ tên' }).click();
    await expect(page.getByRole('columnheader', { name: 'Họ tên' })).toHaveAttribute(
      'aria-sort',
      'descending',
    );
    await expect(list.getByRole('link').first()).toHaveText('Trưởng kiêm Sale CS5 (giả)');
  }
});

test('không có quyền Quản trị: không thấy menu, mở link Người dùng gặp CHUNG-16', async ({
  page,
}) => {
  await loginStaff(page, 'truongcs.cs1');
  await expect(page).toHaveURL(/\/crm$/);
  await page.goto(USERS);
  await expect(page.getByRole('heading', { level: 1, name: /không có quyền/i })).toBeVisible();
  await page.goto('/crm/khuon-mau');
  await expect(page.getByRole('heading', { level: 1, name: /không có quyền/i })).toBeVisible();
});

test('CHUNG-18, CHUNG-19: xuất file có nhật ký; lưu, dùng, bỏ bộ lọc yêu thích', async ({
  page,
}) => {
  const account = await loginAdmin(page);
  await page.goto(USERS);
  const search = page.getByRole('searchbox', { name: 'Tìm theo tên, mã, email' });
  await search.fill('cskh');
  await expect(page.getByText('2 kết quả')).toBeVisible();

  // Xuất file: CSV UTF-8 có BOM, và có dòng nhật ký xuất file.
  const before = await sql<{ n: string }>(
    `select count(*) as n from app.export_log where user_id = (select id from auth.users where email = $1)`,
    [`${account}@${DOMAIN}`],
  );
  await page.getByRole('button', { name: 'Xuất', exact: true }).click();
  const dialog = page.getByRole('dialog', { name: 'Xuất file' });
  await expect(dialog).toBeVisible();
  await expectAccessible(page);
  await dialog.getByLabel('Email đăng nhập').uncheck();
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    dialog.getByRole('button', { name: 'Xuất 2 dòng' }).click(),
  ]);
  expect(download.suggestedFilename()).toMatch(/^nguoi-dung-\d{4}-\d{2}-\d{2}\.csv$/);
  const csv = readFileSync(await download.path());
  expect([...csv.subarray(0, 3)]).toEqual([0xef, 0xbb, 0xbf]);
  const text = csv.toString('utf8');
  expect(text).toContain('Họ tên');
  expect(text).toContain('CSKH CS1 (giả)');
  expect(text).not.toContain('Email đăng nhập');
  await expect(page.getByText('Đã xuất 2 dòng').first()).toBeVisible();
  const after = await sql<{ n: string; row_count: number }>(
    `select count(*) over () as n, row_count from app.export_log
      where user_id = (select id from auth.users where email = $1) order by at desc limit 1`,
    [`${account}@${DOMAIN}`],
  );
  expect(Number(after[0]?.n)).toBe(Number(before[0]?.n) + 1);
  expect(after[0]?.row_count).toBe(2);

  // Bộ lọc yêu thích.
  const name = `CSKH ${Date.now()}`;
  await page.getByRole('button', { name: 'Yêu thích' }).click();
  await page.getByRole('button', { name: 'Lưu bộ lọc đang dùng' }).click();
  const save = page.getByRole('dialog', { name: 'Lưu bộ lọc yêu thích' });
  await save.getByRole('button', { name: 'Lưu bộ lọc' }).click();
  await expect(save.getByText('Hãy đặt tên cho bộ lọc.')).toBeVisible();
  await save.getByLabel('Tên bộ lọc').fill(name);
  await expectAccessible(page);
  await save.getByRole('button', { name: 'Lưu bộ lọc' }).click();
  await expect(save).toHaveCount(0);

  await page.getByRole('button', { name: /Xoá lọc/ }).click();
  await expect(search).toHaveValue('');
  await page.getByRole('button', { name: 'Yêu thích' }).click();
  await page.getByRole('button', { name: name, exact: true }).click();
  await expect(search).toHaveValue('cskh');
  await expect(page.getByText('2 kết quả')).toBeVisible();

  await page.getByRole('button', { name: 'Yêu thích' }).click();
  await page.getByRole('button', { name: `Bỏ bộ lọc ${name}` }).click();
  await expect(page.getByText(`Đã bỏ bộ lọc “${name}”`).first()).toBeVisible();
});

test('QT-02, CHUNG-22, CHUNG-12: bản ghi, khoá có lý do, ghi chú nhắc tên sinh thông báo', async ({
  page,
}) => {
  const phone = isPhone(page);
  // Mỗi cỡ màn thao tác trên một tài khoản đích và nhắc tên một người khác nhau.
  const target = phone ? 'Trợ giảng CS5 (giả)' : 'Giáo viên CS5 (giả)';
  const mentioned = phone ? 'truongcs.cs5' : 'truongcs.cs1';
  const mentionedName = phone ? 'Trưởng CS5 (giả)' : 'Trưởng CS1 (giả)';
  await sql(
    `update app.notification set read_at = now()
      where read_at is null and user_id = (select id from auth.users where email = $1)`,
    [`${mentioned}@${DOMAIN}`],
  );

  // Lần chạy trước dừng giữa chừng có thể để tài khoản đích ở trạng thái khoá: mở lại trước khi thử.
  const targetEmail = `${phone ? 'tg.cs5' : 'gv.cs5'}@${DOMAIN}`;
  await sql(
    `update app.user_account set is_locked = false, lock_reason = null where login_name = $1`,
    [targetEmail],
  );
  await sql(`update auth.users set banned_until = null where email = $1`, [targetEmail]);

  const admin = await loginAdmin(page);
  await page.goto(USERS);
  await page.getByRole('searchbox', { name: 'Tìm theo tên, mã, email' }).fill(target.slice(0, 12));
  await page.getByRole('link', { name: target }).click();
  await expect(page.getByRole('heading', { level: 1, name: target })).toBeVisible();
  await expect(page.getByRole('navigation', { name: 'Đường dẫn' })).toContainText('Người dùng');
  await expectAccessible(page);

  // Khoá: bắt buộc lý do (CHUNG-26), focus mặc định ở nút Huỷ.
  await page.getByRole('button', { name: 'Khoá', exact: true }).click();
  const confirm = page.getByRole('alertdialog', { name: `Khoá tài khoản ${target}?` });
  await expect(confirm.getByRole('button', { name: 'Huỷ' })).toBeFocused();
  await confirm.getByRole('button', { name: 'Khoá tài khoản' }).click();
  await expect(confirm.getByText('Cần ghi lý do trước khi tiếp tục.')).toBeVisible();
  await expectAccessible(page);
  await confirm.getByLabel('Lý do khoá').fill('Nghỉ phép dài ngày');
  await confirm.getByRole('button', { name: 'Khoá tài khoản' }).click();
  await expect(page.getByText('Đã khoá tài khoản').first()).toBeVisible();
  await expect(page.getByText('Nghỉ phép dài ngày').first()).toBeVisible();

  // Lịch sử thay đổi của bản ghi: thấy trường đổi từ gì sang gì.
  const aside = page.getByRole('complementary', { name: 'Trao đổi và lịch sử' });
  await aside.getByRole('button', { name: 'Lịch sử' }).click();
  await expect(aside.getByText('Khoá tài khoản:').first()).toBeVisible();
  await expect(aside.getByText('Lý do khoá:').first()).toBeVisible();

  // Mở khoá lại để lần chạy sau còn dùng được.
  await page.getByRole('button', { name: 'Mở khoá', exact: true }).click();
  await page
    .getByRole('alertdialog', { name: `Mở khoá tài khoản ${target}?` })
    .getByRole('button', { name: 'Mở khoá' })
    .click();
  await expect(page.getByText('Đã mở khoá tài khoản').first()).toBeVisible();

  // Ghi chú có nhắc tên: gõ @ không dấu, chọn bằng bàn phím, gửi bằng Ctrl+Enter.
  await aside.getByRole('button', { name: 'Tất cả' }).click();
  const note = aside.getByRole('combobox', { name: 'Ghi chú' });
  const body = `Nhờ kiểm tra giúp ${Date.now()}`;
  await note.fill(`${body} @${phone ? 'truong cs5' : 'truong cs1'}`);
  await expect(
    aside.getByRole('option', { name: new RegExp(mentionedName.slice(0, 10)) }),
  ).toBeVisible();
  await note.press('Enter');
  await expect(note).toHaveValue(`${body} @${mentionedName} `);
  await note.press('Control+Enter');
  await expect(aside.getByText(body)).toBeVisible();
  await expect(aside.getByText(`@${mentionedName}`).first()).toBeVisible();
  await expect(note).toHaveValue('');

  const adminName = (
    await sql<{ display_name: string }>(
      `select display_name from app.user_account where login_name = $1`,
      [`${admin}@${DOMAIN}`],
    )
  )[0]?.display_name;
  await signOut(page);

  // Người được nhắc: chuông có số, trung tâm thông báo có dòng mới, bấm thì thành đã đọc.
  await loginStaff(page, mentioned);
  await expect(page).toHaveURL(/\/crm$/);
  const bell = page.getByRole('link', { name: /Thông báo: \d+ chưa đọc/ });
  await expect(bell).toBeVisible();
  await bell.click();
  await expect(page.getByRole('heading', { level: 1, name: 'Thông báo' })).toBeVisible();
  const item = page.getByRole('button', {
    name: `Chưa đọc: ${adminName} nhắc tên bạn trong một ghi chú`,
  });
  await expect(item.first()).toBeVisible();
  await expect(page.getByText('Được nhắc tên').first()).toBeVisible();
  await expectAccessible(page);
  await page.getByRole('button', { name: 'Đánh dấu đã đọc tất cả' }).click();
  await expect(page.getByRole('link', { name: 'Thông báo', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Chưa đọc', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Không có thông báo' })).toBeVisible();
});

test('CHUNG-11, CHUNG-14: trang chủ, tìm kiếm toàn hệ thống mở đúng bản ghi', async ({ page }) => {
  await loginAdmin(page);
  await expect(page.getByRole('heading', { level: 1, name: 'Trang chủ' })).toBeVisible();
  await expect(page.getByRole('link', { name: /Thông báo chưa đọc/ })).toBeVisible();
  await expectAccessible(page);

  await page.getByRole('button', { name: 'Tìm kiếm' }).click();
  const dialog = page.getByRole('dialog', { name: 'Tìm kiếm toàn hệ thống' });
  const input = dialog.getByRole('combobox');
  await input.fill('k');
  await expect(dialog.getByText('Gõ ít nhất 2 ký tự để tìm.')).toBeVisible();
  await input.fill('khong co ai ten nay');
  await expect(dialog.getByText(/Không thấy kết quả/)).toBeVisible();
  await input.fill('ke toan');
  await expect(dialog.getByRole('option', { name: /Kế toán \(giả\)/ })).toBeVisible();
  await expectAccessible(page);
  await input.press('Enter');
  await expect(page).toHaveURL(/\/crm\/quan-tri\/nguoi-dung\/[0-9a-f-]{36}$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Kế toán (giả)' })).toBeVisible();

  if (!isPhone(page)) {
    await page.keyboard.press('Control+k');
    await expect(page.getByRole('dialog', { name: 'Tìm kiếm toàn hệ thống' })).toBeVisible();
  }
});

test('khuôn mẫu: thanh trạng thái, hộp thoại chặn, ô chọn có tìm, ô tiền, cảnh báo rời trang (CHUNG-26)', async ({
  page,
}) => {
  await loginAdmin(page);
  await page.goto('/crm/khuon-mau');
  await expect(page.getByRole('heading', { level: 1, name: 'Trang mẫu thành phần' })).toBeVisible();
  await expectAccessible(page);

  // Chuyển bước bị luật chặn: hộp thoại liệt kê từng lý do.
  await page.getByRole('button', { name: 'Chuyển L5' }).click();
  const blocking = page.getByRole('alertdialog', { name: 'Chưa chuyển sang L5 được' });
  await expect(blocking.getByText('Thiếu tên học sinh')).toBeVisible();
  await expect(blocking.getByText('Thiếu năm sinh học sinh')).toBeVisible();
  await expectAccessible(page);
  await blocking.getByRole('button', { name: 'Đã hiểu' }).click();

  // Lọc nhanh: trong nhóm HOẶC, khác nhóm VÀ (R-CRM-07).
  await expect(page.getByText('Đang lọc: (Tôi là sale) và (Quá hạn hoặc Hôm nay)')).toBeVisible();

  // Ô chọn có tìm: gõ không dấu; lựa chọn hết chỗ không chọn được.
  await page.getByRole('combobox', { name: 'Lớp', exact: true }).click();
  await page.getByPlaceholder('Gõ để tìm (không cần dấu)').fill('so hoc');
  await page.getByRole('option', { name: /6B1 Số học/ }).click();
  await expect(page.getByRole('combobox', { name: 'Lớp', exact: true })).toContainText(
    '6B1 Số học',
  );

  // Ô tiền tự chấm ngăn nghìn.
  const money = page.getByLabel('Tiền cọc');
  await money.fill('9504000');
  await expect(money).toHaveValue('9.504.000');
  await money.fill('');
  await expect(page.getByText('Hãy nhập số tiền cọc.')).toBeVisible();

  // Rời trang khi còn thay đổi chưa lưu: hỏi lại bằng hộp thoại của hệ thống.
  await page.getByLabel('Ghi chú (thử cảnh báo rời trang)').fill('đang gõ dở');
  if (isPhone(page)) await page.getByRole('button', { name: 'Mở menu' }).click();
  await page.getByRole('link', { name: 'Trang chủ' }).last().click();
  const leave = page.getByRole('alertdialog', { name: 'Rời trang khi chưa lưu?' });
  await expect(leave).toBeVisible();
  await expectAccessible(page);
  await leave.getByRole('button', { name: 'Ở lại' }).click();
  await expect(page).toHaveURL(/\/crm\/khuon-mau$/);
  if (isPhone(page)) await page.getByRole('button', { name: 'Mở menu' }).click();
  await page.getByRole('link', { name: 'Trang chủ' }).last().click();
  await page.getByRole('alertdialog').getByRole('button', { name: 'Rời trang' }).click();
  await expect(page).toHaveURL(/\/crm$/);
});

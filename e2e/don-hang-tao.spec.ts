// Tạo đơn hàng thẳng từ cơ hội (BH05_tao, R-TIEN-02, R-TIEN-39, BH-11): nút Tạo đơn hàng ở cơ hội L8, form trắng chưa có mã, Lưu mới tạo đơn Nháp
// và cấp mã; cơ hội đã có đơn Nháp tạo thẳng thì hiện hộp cảnh báo BH-11 (Mở đơn cũ, Vẫn tạo). Máy tính (điện thoại ẩn nút, Đ248). Dữ liệu giả dựng
// bằng bao-gia-seed.ts; cơ hội của báo giá Nháp được đưa lên L8 (có hai em).
import { expect, test, type Page } from '@playwright/test';
import pg from 'pg';
import { PASSWORD, enterAs, expectAccessible, isPhone } from './helpers';
import { DB_URL, clearMark, seed, type Seeded, type Setup } from './bao-gia-seed';

test.skip(!PASSWORD || !DB_URL, 'Cần SEED_PASSWORD và DB_URL (dựng cơ hội giả).');
test.describe.configure({ mode: 'serial' });

// Dấu và số điện thoại riêng của bài này (không dùng chung với bài Báo giá: hai bài chạy song song, dùng chung dấu thì dọn dữ liệu của nhau).
const SETUPS: Record<string, Setup> = {
  'may-tinh': { mark: 'E2EDTMT', sale: 'sale.cs5', manager: 'truongcs.cs5', phone: 1400 },
  'dien-thoai': { mark: 'E2EDTDT', sale: 'sale.cs5', manager: 'truongcs.cs5', phone: 1450 },
};
const setupOf = (project: string): Setup => SETUPS[project] ?? SETUPS['may-tinh']!;

let seeded: Seeded;
let oppId = '';

// eslint-disable-next-line no-empty-pattern
test.beforeAll(async ({}, testInfo) => {
  const setup = setupOf(testInfo.project.name);
  seeded = await seed(setup);
  const db = new pg.Client({ connectionString: DB_URL });
  await db.connect();
  try {
    await db.query('begin');
    await db.query("set local session_replication_role = 'replica'");
    const r = await db.query<{ id: string }>(
      `update app.opportunity set stage_code = 'L8', substage_code = 'L8A'
        where id = (select opportunity_id from app.quotation where code = $1) returning id`,
      [seeded.code.draft],
    );
    oppId = r.rows[0]?.id ?? '';
    await db.query('commit');
  } finally {
    await db.end();
  }
});
// eslint-disable-next-line no-empty-pattern
test.afterAll(async ({}, testInfo) => {
  await clearMark(setupOf(testInfo.project.name).mark);
});

// eslint-disable-next-line no-empty-pattern
test.beforeEach(({}, testInfo) => {
  test.skip(testInfo.project.name === 'dien-thoai', 'Điện thoại ẩn nút Tạo đơn hàng (Đ248).');
});

async function openOpportunity(page: Page, account: string) {
  await enterAs(page, account);
  await page.goto(`/crm/co-hoi/${oppId}`);
  await expect(page.getByRole('button', { name: 'Tạo đơn hàng' })).toBeEnabled();
}

async function fillOneLine(page: Page) {
  await page.getByRole('button', { name: 'Gói dòng 1' }).click();
  await page
    .getByRole('dialog', { name: 'Chọn gói' })
    .getByRole('button', { name: /LC-TOAN-K09/ })
    .first()
    .click();
  await page.getByLabel('Số lượng dòng 1').fill('3');
}

test('Cơ hội L8 chưa có đơn Nháp: Tạo đơn hàng mở form trắng chưa có mã; Huỷ về cơ hội, không có bản ghi', async ({
  page,
}, testInfo) => {
  test.skip(isPhone(page), 'Đ248.');
  const setup = setupOf(testInfo.project.name);
  await openOpportunity(page, setup.sale);
  await page.getByRole('button', { name: 'Tạo đơn hàng' }).click();
  await expect(page).toHaveURL(/\/crm\/don-hang\/tao\?co-hoi=/);
  await expect(page.getByRole('heading', { level: 2, name: 'Tạo đơn hàng' })).toBeVisible();
  await expect(page.getByText('Ghi chú và hoạt động chỉ có sau khi lưu.')).toBeVisible();
  await expectAccessible(page);
  await page.getByRole('button', { name: 'Huỷ', exact: true }).click();
  await expect(page.getByRole('heading', { level: 1, name: 'Cơ hội' })).toBeVisible();
});

test('Lưu: chưa nhập số lượng thì báo theo khung; nhập đủ thì cấp mã, tạo đơn Nháp, mở bản ghi', async ({
  page,
}, testInfo) => {
  test.skip(isPhone(page), 'Đ248.');
  test.setTimeout(90_000);
  const setup = setupOf(testInfo.project.name);
  await openOpportunity(page, setup.sale);
  await page.getByRole('button', { name: 'Tạo đơn hàng' }).click();
  await page.getByRole('button', { name: 'Gói dòng 1' }).click();
  await page
    .getByRole('dialog', { name: 'Chọn gói' })
    .getByRole('button', { name: /LC-TOAN-K09/ })
    .first()
    .click();
  await page.getByRole('button', { name: 'Lưu', exact: true }).click();
  await expect(page.getByText('Bắt buộc nhập số lượng.')).toBeVisible();
  await expect(page).toHaveURL(/\/crm\/don-hang\/tao\?co-hoi=/);
  await page.getByLabel('Số lượng dòng 1').fill('3');
  await page.getByRole('button', { name: 'Lưu', exact: true }).click();
  await expect(page.getByText(/^Đã tạo đơn DH-/).first()).toBeVisible();
  await expect(page).toHaveURL(/\/crm\/don-hang\/[0-9a-f-]{36}$/);
  await expect(page.getByRole('heading', { level: 2, name: /^DH-/ })).toBeVisible();
  // Đơn Nháp, tổng do máy chủ tính (3 giờ × 220.000), dòng thời gian ghi "Tạo đơn hàng" kèm tổng tiền.
  await expect(page.getByText('Nháp').first()).toBeVisible();
  await expect(page.getByText('660.000 đ').first()).toBeVisible();
  const timeline = page.getByRole('region', { name: 'Ghi chú & hoạt động' });
  await expect(timeline.getByText('Tạo đơn hàng', { exact: true })).toBeVisible();
});

test('BH-11 (R-TIEN-39): cơ hội đã có đơn Nháp tạo thẳng thì hiện hộp cảnh báo kèm mã đơn cũ; Mở đơn cũ, Vẫn tạo', async ({
  page,
}, testInfo) => {
  test.skip(isPhone(page), 'Đ248.');
  test.setTimeout(90_000);
  const setup = setupOf(testInfo.project.name);
  await openOpportunity(page, setup.sale);
  await page.getByRole('button', { name: 'Tạo đơn hàng' }).click();
  const dialog = page.getByRole('dialog', { name: 'Cơ hội đã có đơn Nháp' });
  await expect(dialog.getByText(/DH-/)).toBeVisible();
  await expectAccessible(page);
  // Mở đơn cũ: sang bản ghi đơn Nháp vừa tạo.
  await dialog.getByRole('button', { name: 'Mở đơn cũ' }).click();
  await expect(page).toHaveURL(/\/crm\/don-hang\/[0-9a-f-]{36}$/);
  // Về cơ hội, Vẫn tạo: vào form trắng (không chặn).
  await page.goto(`/crm/co-hoi/${oppId}`);
  await page.getByRole('button', { name: 'Tạo đơn hàng' }).click();
  await page
    .getByRole('dialog', { name: 'Cơ hội đã có đơn Nháp' })
    .getByRole('button', { name: 'Vẫn tạo' })
    .click();
  await expect(page).toHaveURL(/\/crm\/don-hang\/tao\?co-hoi=/);
  await fillOneLine(page);
  await page.getByRole('button', { name: 'Lưu', exact: true }).click();
  await expect(page.getByText(/^Đã tạo đơn DH-/).first()).toBeVisible();
});

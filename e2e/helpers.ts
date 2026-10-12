import AxeBuilder from '@axe-core/playwright';
import { expect, type Page } from '@playwright/test';
import { generateSync } from 'otplib';
import pg from 'pg';

// Tài khoản giả do scripts/seed-users.ts tạo. Cần SEED_PASSWORD (CI tự sinh; local đặt trong môi trường).
export const PASSWORD = process.env.SEED_PASSWORD ?? '';
export const DOMAIN = 'thu.hoamatoan.invalid';

export function isPhone(page: Page): boolean {
  return (page.viewportSize()?.width ?? 0) < 1024;
}

export async function fillLogin(
  page: Page,
  label: 'Email' | 'Mã học sinh',
  login: string,
  password = PASSWORD,
) {
  await page.getByLabel(label, { exact: true }).fill(login);
  await page.getByLabel('Mật khẩu', { exact: true }).fill(password);
  await page.getByRole('button', { name: 'Đăng nhập', exact: true }).click();
}

export async function loginStaff(page: Page, account: string, password = PASSWORD) {
  await page.goto('/dang-nhap');
  await fillLogin(page, 'Email', `${account}@${DOMAIN}`, password);
}

export async function loginStudent(page: Page, code: string, password = PASSWORD) {
  await page.goto('/dang-nhap/hoc-sinh');
  await fillLogin(page, 'Mã học sinh', code, password);
}

/** Mở menu CRM: laptop có sẵn bên trái, điện thoại nằm trong ngăn kéo. */
export async function openCrmMenu(page: Page) {
  if (isPhone(page)) await page.getByRole('button', { name: 'Mở menu' }).click();
  return page.getByRole('navigation', { name: 'Menu CRM' }).last();
}

export async function signOut(page: Page) {
  await page.getByRole('button', { name: /^Tài khoản:/ }).click();
  await page.getByRole('menuitem', { name: 'Đăng xuất' }).click();
}

/** Kiểm truy cập bằng axe: không có lỗi mức nghiêm trọng (critical) hay nặng (serious). */
export async function expectAccessible(page: Page) {
  // Tắt hiệu ứng chuyển màu rồi chờ một nhịp: tránh đo tương phản đúng lúc nút đang đổi từ mờ sang sáng.
  await page.addStyleTag({ content: '*, *::before, *::after { transition: none !important; }' });
  await page.waitForTimeout(100);
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
    .analyze();
  const blocking = results.violations.filter(
    (v) => v.impact === 'critical' || v.impact === 'serious',
  );
  expect(
    blocking.map(
      (v) => `${v.id}: ${v.help} (${v.nodes.map((n) => n.target.join(' ')).join('; ')})`,
    ),
  ).toEqual([]);
}

export const DB_URL = process.env.DB_URL ?? '';

/** Chạy một câu SQL thẳng vào DB local/CI (dọn dữ liệu giả, kiểm nhật ký). */
export async function sql<Row extends pg.QueryResultRow>(
  text: string,
  values: unknown[] = [],
): Promise<Row[]> {
  const db = new pg.Client({ connectionString: DB_URL });
  await db.connect();
  try {
    return (await db.query<Row>(text, values)).rows;
  } finally {
    await db.end();
  }
}

/**
 * Đăng nhập một quản trị viên giả tới bước hai: gỡ thiết bị cũ, đăng ký thiết bị mới, vào CRM.
 * Mỗi cỡ màn dùng một tài khoản riêng (admin.hs1 / admin.hs2) để hai lượt chạy song song không giẫm nhau.
 */
export async function loginAdmin(page: Page): Promise<string> {
  const account = isPhone(page) ? 'admin.hs2' : 'admin.hs1';
  await sql(
    'delete from auth.mfa_factors where user_id = (select id from auth.users where email = $1)',
    [`${account}@${DOMAIN}`],
  );
  await loginStaff(page, account);
  await expect(page).toHaveURL(/\/thiet-lap-hai-buoc$/);
  const secret = (await page.locator('code').first().textContent())?.trim() ?? '';
  await page.getByLabel('Mã xác thực').fill(generateSync({ secret }));
  await page.getByRole('button', { name: 'Xác nhận' }).click();
  await expect(page).toHaveURL(/\/crm$/);
  return account;
}

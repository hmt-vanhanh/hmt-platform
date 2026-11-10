// GV-06: màn Nội dung buổi và BTVN (cổng Giáo viên). Dữ liệu giả: một lớp và một buổi Đã chốt của giáo viên gv.cs5, dựng bằng SQL trực tiếp
// (không dùng dữ liệu thật) rồi dọn sau bài. Luật R-V2-35: cần ít nhất một dòng nội dung; BTVN trống = không giao; không tự lưu.
import { expect, test } from '@playwright/test';
import pg from 'pg';
import { DOMAIN, PASSWORD, expectAccessible, loginStaffUntil } from './helpers';

const DB_URL = process.env.DB_URL ?? '';
test.skip(!PASSWORD || !DB_URL, 'Cần SEED_PASSWORD và DB_URL (dựng buổi học giả).');
test.describe.configure({ mode: 'serial' });

const MARK = 'E2EGV06';
let sessionId = '';

async function withDb<T>(run: (db: pg.Client) => Promise<T>): Promise<T> {
  const db = new pg.Client({ connectionString: DB_URL });
  await db.connect();
  try {
    return await run(db);
  } finally {
    await db.end();
  }
}

async function clear(db: pg.Client) {
  await db.query('begin');
  await db.query("set local session_replication_role = 'replica'");
  const ids = `(select id from app.class where code like $1)`;
  await db.query(
    `delete from app.session_content_line where session_id in (select id from app.class_session where class_id in ${ids})`,
    [`${MARK}%`],
  );
  await db.query(
    `delete from app.session_content where session_id in (select id from app.class_session where class_id in ${ids})`,
    [`${MARK}%`],
  );
  await db.query(`delete from app.class_session where class_id in ${ids}`, [`${MARK}%`]);
  await db.query('delete from app.class where code like $1', [`${MARK}%`]);
  await db.query('commit');
}

// eslint-disable-next-line no-empty-pattern
test.beforeAll(async ({}, testInfo) => {
  const code = `${MARK}${testInfo.project.name === 'dien-thoai' ? 'DT' : 'MT'}`;
  sessionId = await withDb(async (db) => {
    await clear(db);
    await db.query('begin');
    await db.query("set local session_replication_role = 'replica'");
    const branch = await db.query<{ id: string }>("select id from app.branch where code = 'CS5'");
    const teacher = await db.query<{ id: string }>(
      'select id from app.user_account where login_name = $1',
      [`gv.cs5@${DOMAIN}`],
    );
    const cls = await db.query<{ id: string }>(
      `insert into app.class (code, branch_id, year_code, subject_code, grade_code, class_type_code, start_date, total_sessions)
       values ($1, $2, '2627', 'TOAN', 'K08', 'CB', current_date, 3) returning id`,
      [code.replace(MARK, `${MARK}-`), branch.rows[0]!.id],
    );
    const session = await db.query<{ id: string }>(
      `insert into app.class_session (class_id, branch_id, session_no, session_date, start_time, end_time, teacher_id, status_code)
       values ($1, $2, 1, current_date, '18:00', '19:30', $3, 'DA_CHOT') returning id`,
      [cls.rows[0]!.id, branch.rows[0]!.id, teacher.rows[0]!.id],
    );
    await db.query('commit');
    return session.rows[0]!.id;
  });
});

test.afterAll(async () => {
  await withDb(clear);
});

test('GV-06: nhập nội dung, BTVN để trống vẫn lưu được; mở lại thấy đúng', async ({ page }) => {
  await loginStaffUntil(page, 'gv.cs5', /\/gv$/);
  await page.goto(`/gv/buoi/${sessionId}/noi-dung`);
  await expect(
    page.getByRole('heading', { level: 1, name: /Nội dung buổi và BTVN/ }),
  ).toBeVisible();
  await expectAccessible(page);
  const save = page.getByRole('button', { name: 'Lưu', exact: true });
  await expect(save).toBeDisabled();

  // Chỉ nhập BTVN, chưa có dòng nội dung: chặn, nói rõ lý do.
  await page.getByLabel('Bài tập về nhà giao mới').fill('Bài 6 đến 10');
  await save.click();
  await expect(page.getByText('Cần ít nhất một dòng nội dung.')).toBeVisible();

  await page.getByLabel('Dòng nội dung 1').fill('Phương trình bậc nhất');
  await page.getByRole('button', { name: 'Thêm dòng' }).click();
  await page.getByLabel('Dòng nội dung 2').fill('Bài tập 1 đến 5');
  await page.getByLabel('Bài tập về nhà giao mới').fill('');
  await save.click();
  await expect(page.getByText('Đã lưu nội dung buổi')).toBeVisible();

  await page.reload();
  await expect(page.getByLabel('Dòng nội dung 1')).toHaveValue('Phương trình bậc nhất');
  await expect(page.getByLabel('Dòng nội dung 2')).toHaveValue('Bài tập 1 đến 5');
  await expect(page.getByLabel('Bài tập về nhà giao mới')).toHaveValue('');
});

test('GV-06: buổi đã Done chỉ xem', async ({ page }) => {
  await withDb((db) =>
    db.query("update app.class_session set status_code = 'DONE' where id = $1", [sessionId]),
  );
  await loginStaffUntil(page, 'gv.cs5', /\/gv$/);
  await page.goto(`/gv/buoi/${sessionId}/noi-dung`);
  await expect(page.getByText(/chỉ xem/)).toBeVisible();
  await expect(page.getByLabel('Dòng nội dung 1')).toBeDisabled();
  await expect(page.getByRole('button', { name: 'Lưu', exact: true })).toBeDisabled();
});

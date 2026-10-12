import { describe, expect, it } from 'vitest';
import { toCsv } from './csv';
import {
  foldText,
  formatDate,
  formatDateTime,
  formatMoney,
  formatWhen,
  parseMoney,
} from './format';

describe('định dạng', () => {
  it('tiền: dấu chấm ngăn nghìn, đuôi "đ"', () => {
    expect(formatMoney(9504000)).toBe('9.504.000 đ');
    expect(formatMoney(0)).toBe('0 đ');
    expect(formatMoney(null)).toBe('');
  });

  it('đọc số tiền người dùng gõ', () => {
    expect(parseMoney('9.504.000 đ')).toBe(9504000);
    expect(parseMoney('')).toBeNull();
  });

  it('ngày dd/mm/yyyy, giờ 24h, theo giờ Việt Nam', () => {
    // 17:30 UTC ngày 11/10 là 00:30 ngày 12/10 ở Việt Nam.
    expect(formatDate('2026-10-11T17:30:00Z')).toBe('12/10/2026');
    expect(formatDateTime('2026-10-11T17:30:00Z')).toBe('12/10/2026 00:30');
    expect(formatDateTime('2026-10-11T07:05:00Z')).toBe('11/10/2026 14:05');
    expect(formatDate(null)).toBe('');
  });

  it('trong ngày thì ghi "hôm nay"', () => {
    const now = new Date('2026-10-12T03:00:00Z');
    expect(formatWhen('2026-10-12T02:42:00Z', now)).toBe('09:42 hôm nay');
    expect(formatWhen('2026-10-10T02:42:00Z', now)).toBe('10/10/2026 09:42');
  });

  it('gấp chữ để tìm không dấu (khớp app.fold_text)', () => {
    expect(foldText('Đặng Quốc Huy')).toBe('dang quoc huy');
  });
});

describe('xuất CSV', () => {
  const columns = [
    { header: 'Họ tên', value: (r: { name: string; note: string }) => r.name },
    { header: 'Ghi chú', value: (r: { name: string; note: string }) => r.note },
  ];

  it('UTF-8 có BOM, dòng CRLF, ô có dấu phẩy hay nháy được bọc', () => {
    const csv = toCsv(columns, [{ name: 'Trần Thu Hà', note: 'Nói "ok", hẹn mai' }]);
    expect(csv.charCodeAt(0)).toBe(0xfeff);
    expect(csv).toBe('﻿Họ tên,Ghi chú\r\nTrần Thu Hà,"Nói ""ok"", hẹn mai"\r\n');
  });

  it('ô bắt đầu bằng dấu công thức không bị Excel chạy', () => {
    const csv = toCsv(columns, [{ name: '=HYPERLINK("x")', note: '+84' }]);
    expect(csv).toContain(`"'=HYPERLINK(""x"")"`);
    expect(csv).toContain("'+84");
  });
});

import { describe, expect, it } from 'vitest';
import {
  addInputErrors,
  catalogMode,
  childLevelName,
  flattenTree,
  summaryLine,
  type CatalogNode,
  type CatalogSummary,
} from './catalogLogic';

const node = (
  id: string,
  parent: string | null,
  order: number,
  extra: Partial<CatalogNode> = {},
): CatalogNode => ({
  id,
  catalog_code: parent ? 'CON' : 'GOC',
  code: id.toUpperCase(),
  name: id,
  sort_order: order,
  is_active: true,
  is_locked: false,
  parent_id: parent,
  ...extra,
});

describe('QT-07: cây mục thành danh sách phẳng', () => {
  it('mục cha rồi các mục con, sắp theo thứ tự trong từng nhóm', () => {
    const rows = flattenTree([
      node('b', null, 2),
      node('a', null, 1),
      node('b2', 'b', 2),
      node('b1', 'b', 1),
      node('a1', 'a', 1),
    ]);
    expect(rows.map((r) => `${r.node.id}:${r.depth}`)).toEqual([
      'a:0',
      'a1:1',
      'b:0',
      'b1:1',
      'b2:1',
    ]);
  });
  it('first, last theo nhóm cùng cha: ▲ mờ ở mục đầu, ▼ mờ ở mục cuối', () => {
    const rows = flattenTree([node('a', null, 1), node('b', null, 2), node('b1', 'b', 1)]);
    const by = Object.fromEntries(rows.map((r) => [r.node.id, r]));
    expect([by.a?.first, by.a?.last]).toEqual([true, false]);
    expect([by.b?.first, by.b?.last]).toEqual([false, true]);
    expect([by.b1?.first, by.b1?.last]).toEqual([true, true]);
  });
  it('hai mục trùng thứ tự vẫn có thứ tự ổn định (theo id)', () => {
    const rows = flattenTree([node('y', null, 1), node('x', null, 1)]);
    expect(rows.map((r) => r.node.id)).toEqual(['x', 'y']);
  });
  it('tên tầng con để ghi nút "Thêm kênh"; tầng cuối không có', () => {
    const levels = [
      { code: 'A', name: 'Loại nguồn' },
      { code: 'B', name: 'Nguồn' },
      { code: 'C', name: 'Kênh' },
    ];
    expect(childLevelName(levels, 0)).toBe('Nguồn');
    expect(childLevelName(levels, 1)).toBe('Kênh');
    expect(childLevelName(levels, 2)).toBeNull();
  });
});

describe('QT-06: nhãn và tóm tắt danh mục', () => {
  const base: CatalogSummary = {
    code: 'X',
    name: 'X',
    kind: 'MO',
    is_read_only: false,
    description: null,
    levels: [{ code: 'X', name: 'X', total: 6, active: 6 }],
  };
  it('kiểu danh mục: chỉ xem thắng khoá, khoá là danh mục hệ thống, còn lại mở', () => {
    expect(catalogMode(base)).toBe('open');
    expect(catalogMode({ ...base, kind: 'HE_THONG' })).toBe('locked');
    expect(catalogMode({ ...base, kind: 'MO', is_read_only: true })).toBe('view');
    expect(catalogMode({ ...base, kind: 'HE_THONG', is_read_only: true })).toBe('view');
  });
  it('danh mục chưa có mục nào: "Chưa có mục"', () => {
    expect(summaryLine({ ...base, levels: [{ code: 'X', name: 'X', total: 0, active: 0 }] })).toBe(
      'Chưa có mục',
    );
  });
  it('tóm tắt: số mục, số mục con theo tên tầng, "chỉ đổi tên" cho danh mục khoá', () => {
    expect(summaryLine(base)).toBe('6 mục');
    const nested: CatalogSummary = {
      ...base,
      kind: 'HE_THONG',
      levels: [
        { code: 'G', name: 'Giai đoạn cơ hội', total: 8, active: 8 },
        { code: 'S', name: 'Giai đoạn con cơ hội', total: 62, active: 60 },
      ],
    };
    expect(summaryLine(nested)).toBe('8 mục · 62 giai đoạn con cơ hội · chỉ đổi tên');
  });
});

describe('hộp Thêm mục: kiểm mã ở ô nhập', () => {
  it('mã chữ thường được chấp nhận vì sẽ đổi thành chữ hoa', () => {
    expect(addInputErrors('video')).toEqual({});
  });
  it('mã có dấu, khoảng trắng hoặc bắt đầu bằng gạch dưới bị báo', () => {
    expect(addInputErrors('MỚI').code).toContain('chữ viết hoa không dấu');
    expect(addInputErrors('A B').code).toBeDefined();
    expect(addInputErrors('_AB').code).toBeDefined();
  });
  it('mã trống chưa báo lỗi ở ô (nút Thêm mục bị khoá đến khi nhập)', () => {
    expect(addInputErrors('')).toEqual({});
  });
});

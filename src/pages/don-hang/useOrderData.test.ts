import { describe, expect, it } from 'vitest';
import { directDrafts } from './useOrderData';

describe('đơn Nháp tạo thẳng của cơ hội (BH-11, R-TIEN-39)', () => {
  it('chỉ giữ đơn không sinh từ báo giá; đơn từ báo giá bị bỏ (R-TIEN-02 đã chặn một dòng nằm trong hai đơn sống)', () => {
    const rows = [
      { id: 'a', code: 'DH-1', quotation_id: null },
      { id: 'b', code: 'DH-2', quotation_id: 'q1' },
      { id: 'c', code: 'DH-3', quotation_id: null },
    ];
    expect(directDrafts(rows)).toEqual([
      { id: 'a', code: 'DH-1' },
      { id: 'c', code: 'DH-3' },
    ]);
    expect(directDrafts([])).toEqual([]);
  });
});

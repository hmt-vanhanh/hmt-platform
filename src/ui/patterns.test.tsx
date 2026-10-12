import { fireEvent, render, screen, within } from '@testing-library/react';
import { useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { Chatter, type ChatterEntry } from './Chatter';
import { BulkActionBar, Pagination, Table, type Column, type SortState } from './Data';
import { datePresets } from './datePresets';
import { BlockingDialog, ConfirmDialog } from './Dialogs';
import { quickSummary } from './filterLogic';
import { MoneyInput } from './Inputs';

type Row = { id: string; name: string; hours: number };
const ROWS: Row[] = [
  { id: 'a', name: 'Trần Thu Hà', hours: 12 },
  { id: 'b', name: 'Lê Văn Khánh', hours: 8 },
];
const COLUMNS: Column<Row>[] = [
  { key: 'name', header: 'Họ tên', sortable: true, cell: (r) => r.name },
  { key: 'hours', header: 'Số giờ', numeric: true, cell: (r) => r.hours },
];

function TableHarness({ onSort }: { onSort?: (sort: SortState) => void }) {
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [sort, setSort] = useState<SortState>(null);
  return (
    <>
      <BulkActionBar count={selected.size} onClear={() => setSelected(new Set())}>
        <button type="button">Khoá</button>
      </BulkActionBar>
      <Table
        caption="Danh sách"
        columns={COLUMNS}
        rows={ROWS}
        rowKey={(r) => r.id}
        rowLabel={(r) => r.name}
        empty={<p>Không có dòng nào</p>}
        selected={selected}
        onSelectedChange={setSelected}
        sort={sort}
        onSortChange={(next) => {
          setSort(next);
          onSort?.(next);
        }}
      />
    </>
  );
}

describe('Table', () => {
  it('bảng thật có tên, tiêu đề cột; chọn dòng hiện thanh thao tác hàng loạt', () => {
    render(<TableHarness />);
    const table = screen.getByRole('table', { name: 'Danh sách' });
    expect(within(table).getAllByRole('columnheader')).toHaveLength(3);
    expect(screen.queryByText(/Đã chọn/)).toBeNull();

    fireEvent.click(screen.getByRole('checkbox', { name: 'Chọn Trần Thu Hà' }));
    expect(screen.getByText('Đã chọn 1')).toBeTruthy();
    fireEvent.click(screen.getByRole('checkbox', { name: 'Chọn tất cả dòng trong trang' }));
    expect(screen.getByText('Đã chọn 2')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ chọn' }));
    expect(screen.queryByText(/Đã chọn/)).toBeNull();
  });

  it('bấm tiêu đề cột: tăng dần, giảm dần, rồi bỏ sắp xếp', () => {
    const onSort = vi.fn();
    render(<TableHarness onSort={onSort} />);
    const header = screen.getByRole('columnheader', { name: 'Họ tên' });
    const button = within(header).getByRole('button');
    fireEvent.click(button);
    expect(header.getAttribute('aria-sort')).toBe('ascending');
    fireEvent.click(button);
    expect(header.getAttribute('aria-sort')).toBe('descending');
    fireEvent.click(button);
    expect(onSort).toHaveBeenLastCalledWith(null);
  });

  it('không có dòng nào thì hiện nội dung trống thay cho bảng', () => {
    render(
      <Table
        caption="Danh sách"
        columns={COLUMNS}
        rows={[]}
        rowKey={(r) => r.id}
        rowLabel={(r) => r.name}
        empty={<p>Không có dòng nào</p>}
      />,
    );
    expect(screen.getByText('Không có dòng nào')).toBeTruthy();
    expect(screen.queryByRole('table')).toBeNull();
  });
});

describe('Pagination', () => {
  it('ghi rõ đang xem dòng nào trên tổng số; trang đầu không lùi được', () => {
    const onPageChange = vi.fn();
    render(<Pagination page={1} pageSize={25} total={1287} onPageChange={onPageChange} />);
    expect(screen.getByText(/1–25 trên 1\.287/)).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Trang trước' }).hasAttribute('disabled')).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Trang sau' }));
    expect(onPageChange).toHaveBeenCalledWith(2);
  });
});

describe('ConfirmDialog', () => {
  it('bắt buộc lý do: chưa ghi thì không xác nhận được, ghi rồi thì trả lý do', () => {
    const onConfirm = vi.fn();
    render(
      <ConfirmDialog
        open
        onOpenChange={() => undefined}
        title="Khoá tài khoản Trần Thu Hà?"
        description="Người này sẽ bị đăng xuất."
        confirmLabel="Khoá tài khoản"
        reasonLabel="Lý do khoá"
        onConfirm={onConfirm}
      />,
    );
    const dialog = screen.getByRole('alertdialog', { name: 'Khoá tài khoản Trần Thu Hà?' });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Khoá tài khoản' }));
    expect(onConfirm).not.toHaveBeenCalled();
    expect(within(dialog).getByText('Cần ghi lý do trước khi tiếp tục.')).toBeTruthy();

    fireEvent.change(within(dialog).getByLabelText('Lý do khoá'), {
      target: { value: '  Nghỉ việc  ' },
    });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Khoá tài khoản' }));
    expect(onConfirm).toHaveBeenCalledWith({ option: null, text: 'Nghỉ việc' });
  });

  it('không cần lý do thì xác nhận được ngay', () => {
    const onConfirm = vi.fn();
    render(
      <ConfirmDialog
        open
        onOpenChange={() => undefined}
        title="Mở khoá?"
        description="Người này đăng nhập lại được."
        confirmLabel="Mở khoá"
        tone="neutral"
        onConfirm={onConfirm}
      />,
    );
    fireEvent.click(screen.getByRole('button', { name: 'Mở khoá' }));
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });
});

describe('BlockingDialog', () => {
  it('liệt kê từng lý do chặn, có nút đi tới chỗ cần sửa', () => {
    const onGo = vi.fn();
    const onOpenChange = vi.fn();
    render(
      <BlockingDialog
        open
        onOpenChange={onOpenChange}
        title="Chưa chuyển sang L5 được"
        reasons={[{ text: 'Thiếu tên học sinh', onGo }, { text: 'Thiếu năm sinh học sinh' }]}
      />,
    );
    expect(screen.getAllByRole('listitem')).toHaveLength(2);
    fireEvent.click(screen.getByRole('button', { name: 'Đến chỗ này' }));
    expect(onGo).toHaveBeenCalled();
    expect(onOpenChange).toHaveBeenCalledWith(false);
  });
});

describe('lọc nhanh (R-CRM-07)', () => {
  const groups = [
    {
      key: 'mine',
      label: 'Của tôi',
      options: [
        { value: 'sale', label: 'Tôi là sale' },
        { value: 'grader', label: 'Tôi là giáo viên chấm' },
      ],
    },
    {
      key: 'time',
      label: 'Thời gian',
      options: [
        { value: 'late', label: 'Quá hạn' },
        { value: 'today', label: 'Hôm nay' },
      ],
    },
  ];

  it('trong cùng nhóm là HOẶC, khác nhóm là VÀ', () => {
    expect(quickSummary(groups, { mine: ['sale', 'grader'], time: ['late'] })).toBe(
      '(Tôi là sale hoặc Tôi là giáo viên chấm) và (Quá hạn)',
    );
    expect(quickSummary(groups, { time: ['late', 'today'] })).toBe('(Quá hạn hoặc Hôm nay)');
    expect(quickSummary(groups, { mine: ['sale'] })).toBe('Tôi là sale');
    expect(quickSummary(groups, {})).toBe('');
  });
});

describe('mốc nhanh của khoảng ngày', () => {
  it('tuần bắt đầu từ thứ Hai; tháng trước đúng ngày đầu và ngày cuối', () => {
    // Chủ nhật 11/10/2026.
    const presets = datePresets(new Date(2026, 9, 11, 15));
    const byKey = (key: string) => presets.find((p) => p.key === key);
    const day = (d: Date | undefined) => d?.toLocaleDateString('vi-VN');
    expect(day(byKey('week')?.from)).toBe('5/10/2026');
    expect(day(byKey('week')?.to)).toBe('11/10/2026');
    expect(day(byKey('month')?.from)).toBe('1/10/2026');
    expect(day(byKey('month')?.to)).toBe('31/10/2026');
    expect(day(byKey('last-month')?.from)).toBe('1/9/2026');
    expect(day(byKey('last-month')?.to)).toBe('30/9/2026');
  });
});

describe('MoneyInput', () => {
  it('hiện có chấm ngăn nghìn, trả về số nguyên đồng', () => {
    const onChange = vi.fn();
    render(<MoneyInput label="Tiền cọc" value={9504000} onChange={onChange} />);
    const input = screen.getByLabelText<HTMLInputElement>('Tiền cọc');
    expect(input.value).toBe('9.504.000');
    fireEvent.change(input, { target: { value: '1.000.000đ' } });
    expect(onChange).toHaveBeenCalledWith(1000000);
  });

  it('số hệ thống tính thì chỉ đọc và nói rõ', () => {
    render(<MoneyInput label="Đơn giá" value={220000} readOnly />);
    expect(screen.getByLabelText<HTMLInputElement>('Đơn giá').readOnly).toBe(true);
    expect(screen.getByText('Hệ thống tính, không sửa tay.')).toBeTruthy();
  });
});

describe('Chatter', () => {
  const entries: ChatterEntry[] = [
    {
      kind: 'note',
      id: 'n1',
      at: '2026-10-12T02:42:00Z',
      author: 'Trần Thu Hà',
      body: 'Nhờ @Phạm Ngọc Ánh kiểm tra giúp.',
      mentions: ['Phạm Ngọc Ánh'],
    },
    {
      kind: 'change',
      id: 'c1',
      at: '2026-10-12T02:40:00Z',
      author: 'Trần Thu Hà',
      changes: [{ label: 'Trạng thái', from: 'Nháp', to: 'Đã trình' }],
    },
  ];
  const base = {
    onSend: () => Promise.resolve(),
    searchPeople: () => Promise.resolve([]),
  };

  it('lọc Tất cả / Ghi chú / Lịch sử; tên được nhắc được tô đậm', () => {
    render(<Chatter entries={entries} status="ready" {...base} />);
    expect(screen.getByText('@Phạm Ngọc Ánh').tagName).toBe('STRONG');
    expect(screen.getByText('Đã trình')).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: 'Ghi chú' }));
    expect(screen.queryByText('Đã trình')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Lịch sử' }));
    expect(screen.queryByText(/kiểm tra giúp/)).toBeNull();
    expect(screen.getByText('Nháp').tagName).toBe('DEL');
  });

  it('nút đính kèm tắt và nói rõ lý do; chưa gõ gì thì chưa gửi được', () => {
    render(<Chatter entries={[]} status="ready" {...base} />);
    expect(
      screen
        .getByRole('button', { name: 'Đính kèm tệp (có từ giai đoạn 4)' })
        .hasAttribute('disabled'),
    ).toBe(true);
    expect(screen.getByRole('button', { name: 'Gửi ghi chú' }).hasAttribute('disabled')).toBe(true);
    expect(screen.getByText('Chưa có gì ở đây')).toBeTruthy();
  });

  it('gõ @ hiện gợi ý; chọn người thì chèn tên và gửi kèm id người được nhắc', async () => {
    const onSend = vi.fn(() => Promise.resolve());
    const searchPeople = vi.fn(() =>
      Promise.resolve([{ id: 'u1', name: 'Phạm Ngọc Ánh', hint: 'Kế toán · CS3' }]),
    );
    render(<Chatter entries={[]} status="ready" onSend={onSend} searchPeople={searchPeople} />);
    const box = screen.getByRole<HTMLTextAreaElement>('combobox', { name: 'Ghi chú' });
    fireEvent.change(box, { target: { value: 'Nhờ @pham', selectionStart: 9 } });
    expect(searchPeople).toHaveBeenCalledWith('pham');
    const option = await screen.findByRole('option', { name: /Phạm Ngọc Ánh/ });
    fireEvent.mouseDown(option);
    expect(box.value).toBe('Nhờ @Phạm Ngọc Ánh ');
    fireEvent.click(screen.getByRole('button', { name: 'Gửi ghi chú' }));
    await vi.waitFor(() => expect(onSend).toHaveBeenCalledWith('Nhờ @Phạm Ngọc Ánh', ['u1']));
  });

  it('không có quyền xem bản ghi thì không hiện ô gõ, báo rõ', () => {
    render(<Chatter entries={[]} status="forbidden" {...base} />);
    expect(screen.queryByRole('combobox')).toBeNull();
    expect(screen.getByRole('alert')).toBeTruthy();
  });
});

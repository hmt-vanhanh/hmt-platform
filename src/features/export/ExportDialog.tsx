// CHUNG-18 · Xuất file: chọn phạm vi và cột, xuất CSV (UTF-8 có BOM, Excel mở được).
// Luật S03-21: mọi lần xuất phải ghi nhật ký. Ghi nhật ký (app.log_export) không được thì không cho tải file.
import { useState } from 'react';
import { downloadCsv, toCsv, type CsvColumn } from '../../lib/csv';
import { rpc, useDb } from '../../lib/db';
import { formatNumber } from '../../lib/format';
import { Button } from '../../ui/Button';
import { Alert } from '../../ui/Feedback';
import { Dialog } from '../../ui/Overlays';
import { useToast } from '../../ui/toastContext';

export type ExportColumn<Row> = CsvColumn<Row> & { key: string };
export type ExportScope = 'filtered' | 'selected';

const RADIO = 'size-[18px] accent-[var(--hmt-action)]';

type ExportProps<Row> = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  /** Phân hệ trong ma trận quyền (cần quyền Xuất). */
  moduleCode: string;
  /** Tên file không có đuôi: "nguoi-dung". */
  fileName: string;
  columns: ExportColumn<Row>[];
  filteredCount: number;
  selectedCount: number;
  /** Bộ lọc đang dùng, ghi vào nhật ký xuất file. */
  filters: Record<string, unknown>;
  loadRows: (scope: ExportScope) => Promise<Row[]>;
};

function ExportBody<Row>({
  open,
  onOpenChange,
  moduleCode,
  fileName,
  columns,
  filteredCount,
  selectedCount,
  filters,
  loadRows,
}: ExportProps<Row>) {
  const supabase = useDb();
  const toast = useToast();
  const [scope, setScope] = useState<ExportScope>(selectedCount > 0 ? 'selected' : 'filtered');
  const [picked, setPicked] = useState<Set<string>>(() => new Set(columns.map((c) => c.key)));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const count = scope === 'selected' ? selectedCount : filteredCount;

  const run = async () => {
    setBusy(true);
    setError(null);
    try {
      const rows = await loadRows(scope);
      const chosen = columns.filter((c) => picked.has(c.key));
      // Ghi nhật ký trước; lỗi (kể cả thiếu quyền Xuất) thì dừng, không tạo file.
      await rpc(supabase, 'log_export', {
        p_module: moduleCode,
        p_filters: { ...filters, scope, columns: chosen.map((c) => c.key) },
        p_row_count: rows.length,
      });
      const stamp = new Date().toISOString().slice(0, 10);
      downloadCsv(`${fileName}-${stamp}.csv`, toCsv(chosen, rows));
      toast({ title: `Đã xuất ${formatNumber(rows.length)} dòng` });
      onOpenChange(false);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Chưa xuất được file. Thử lại.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => !busy && onOpenChange(next)}
      title="Xuất file"
      description="File CSV, mở được bằng Excel. Mỗi lần xuất được ghi vào nhật ký xuất file."
      footer={
        <>
          <Button onClick={() => onOpenChange(false)} disabled={busy}>
            Huỷ
          </Button>
          <Button
            variant="primary"
            icon="download"
            loading={busy}
            disabled={count === 0 || picked.size === 0}
            onClick={() => void run()}
          >
            Xuất {formatNumber(count)} dòng
          </Button>
        </>
      }
    >
      <fieldset className="flex flex-col gap-2">
        <legend className="mb-1 text-label font-medium">Phạm vi</legend>
        <label className="flex min-h-9 items-center gap-2 max-md:min-h-11">
          <input
            type="radio"
            name="export-scope"
            className={RADIO}
            checked={scope === 'filtered'}
            onChange={() => setScope('filtered')}
          />
          Tất cả dòng theo bộ lọc đang dùng ({formatNumber(filteredCount)})
        </label>
        <label className="flex min-h-9 items-center gap-2 max-md:min-h-11">
          <input
            type="radio"
            name="export-scope"
            className={RADIO}
            checked={scope === 'selected'}
            disabled={selectedCount === 0}
            onChange={() => setScope('selected')}
          />
          Chỉ các dòng đã chọn ({formatNumber(selectedCount)})
        </label>
      </fieldset>
      <fieldset className="flex flex-col gap-2">
        <legend className="mb-1 text-label font-medium">Cột</legend>
        <div className="grid grid-cols-2 gap-x-4">
          {columns.map((column) => (
            <label key={column.key} className="flex min-h-9 items-center gap-2 max-md:min-h-11">
              <input
                type="checkbox"
                className={RADIO}
                checked={picked.has(column.key)}
                onChange={() =>
                  setPicked((current) => {
                    const next = new Set(current);
                    if (next.has(column.key)) next.delete(column.key);
                    else next.add(column.key);
                    return next;
                  })
                }
              />
              {column.header}
            </label>
          ))}
        </div>
      </fieldset>
      {error && <Alert tone="danger">{error}</Alert>}
    </Dialog>
  );
}

/** Mỗi lần mở là một lần dựng mới: phạm vi và cột chọn lại từ đầu. */
export function ExportDialog<Row>(props: ExportProps<Row>) {
  return props.open ? <ExportBody {...props} /> : null;
}

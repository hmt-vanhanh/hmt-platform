// Thanh lọc của danh sách (K03): tìm kiếm, lọc nhanh dạng chip, ô lọc, bộ lọc yêu thích, số kết quả.
import type { ReactNode } from 'react';
import { formatNumber } from '../lib/format';
import { Button } from './Button';
import { cn } from './cn';
import { INPUT_CLASS } from './Field';
import { Icon } from './icons';

export type QuickGroup = {
  key: string;
  label: string;
  options: { value: string; label: string }[];
};
/** Lựa chọn lọc nhanh: mỗi nhóm một danh sách giá trị đang bật. */
export type QuickValue = Record<string, string[]>;

/**
 * Tóm tắt lọc nhanh thành câu: trong cùng nhóm là HOẶC, khác nhóm là VÀ (R-CRM-07).
 * Ví dụ: "(Tôi là sale hoặc Tôi là giáo viên chấm) và (Quá hạn)".
 */
export function quickSummary(groups: QuickGroup[], value: QuickValue): string {
  const parts = groups
    .map((group) =>
      group.options.filter((o) => value[group.key]?.includes(o.value)).map((o) => o.label),
    )
    .filter((labels) => labels.length > 0)
    .map((labels) => (labels.length > 1 ? `(${labels.join(' hoặc ')})` : labels[0]));
  return parts.length > 1
    ? parts.map((p) => (p?.startsWith('(') ? p : `(${p})`)).join(' và ')
    : (parts[0] ?? '');
}

export function FilterBar({
  searchLabel,
  search,
  onSearchChange,
  quickGroups = [],
  quick = {},
  onQuickChange,
  filters,
  extras,
  resultCount,
  activeCount = 0,
  onClear,
}: {
  /** Nhãn và gợi ý của ô tìm: "Tìm theo tên, mã, email". */
  searchLabel: string;
  search: string;
  onSearchChange: (value: string) => void;
  quickGroups?: QuickGroup[] | undefined;
  quick?: QuickValue | undefined;
  onQuickChange?: ((value: QuickValue) => void) | undefined;
  /** Các ô lọc (Select, DateRange…) của riêng màn. */
  filters?: ReactNode | undefined;
  /** Nút phụ bên phải: bộ lọc yêu thích, chọn cột. */
  extras?: ReactNode | undefined;
  resultCount?: number | null | undefined;
  /** Số điều kiện đang bật (để hiện nút Xoá lọc). */
  activeCount?: number | undefined;
  onClear?: (() => void) | undefined;
}) {
  const summary = quickSummary(quickGroups, quick);
  const toggle = (group: string, option: string) => {
    const current = quick[group] ?? [];
    onQuickChange?.({
      ...quick,
      [group]: current.includes(option)
        ? current.filter((v) => v !== option)
        : [...current, option],
    });
  };

  return (
    <div className="flex flex-col gap-2" role="search" aria-label="Lọc danh sách">
      <div className="flex flex-wrap items-center gap-2">
        <div className="relative min-w-56 flex-1 max-sm:basis-full">
          <Icon
            name="search"
            size={16}
            className="pointer-events-none absolute top-1/2 left-3 -translate-y-1/2 text-fg-muted"
          />
          <input
            type="search"
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            aria-label={searchLabel}
            placeholder={searchLabel}
            className={cn(INPUT_CLASS, 'pl-9')}
          />
        </div>
        {filters}
        {extras}
      </div>

      {quickGroups.length > 0 && (
        <div className="flex gap-4 overflow-x-auto pb-1">
          {quickGroups.map((group) => (
            <div
              key={group.key}
              role="group"
              aria-label={group.label}
              className="flex items-center gap-1"
            >
              <span className="text-label whitespace-nowrap text-fg-muted">{group.label}:</span>
              {group.options.map((option) => {
                const on = quick[group.key]?.includes(option.value) ?? false;
                return (
                  <button
                    key={option.value}
                    type="button"
                    aria-pressed={on}
                    onClick={() => toggle(group.key, option.value)}
                    className={cn(
                      'focus-ring tap inline-flex h-8 items-center gap-1 rounded-full border px-3 text-label whitespace-nowrap',
                      on
                        ? 'border-action bg-selected font-semibold text-on-selected'
                        : 'border-border-strong bg-surface text-fg hover:bg-hover-overlay',
                    )}
                  >
                    {on && <Icon name="checkMark" size={16} />}
                    {option.label}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      )}

      <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-label text-fg-muted">
        <p aria-live="polite" className="tabular">
          {resultCount === null || resultCount === undefined
            ? 'Đang tải…'
            : `${formatNumber(resultCount)} kết quả`}
        </p>
        {summary && <p>Đang lọc: {summary}</p>}
        {activeCount > 0 && onClear && (
          <Button variant="ghost" icon="close" onClick={onClear}>
            Xoá lọc ({activeCount})
          </Button>
        )}
      </div>
    </div>
  );
}

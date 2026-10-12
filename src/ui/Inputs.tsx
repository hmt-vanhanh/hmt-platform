// Ô nhập chuyên biệt của biểu mẫu (K07): Combobox, DateRange, MoneyInput, FileUpload.
import { useId, useMemo, useState } from 'react';
import { Command } from 'cmdk';
import { DayPicker, type DateRange as PickerRange } from 'react-day-picker';
import { vi } from 'react-day-picker/locale';
import 'react-day-picker/style.css';
import { foldText, formatDate, formatNumber, parseMoney } from '../lib/format';
import { Button } from './Button';
import { cn } from './cn';
import { Field, INPUT_CLASS } from './Field';
import { Icon } from './icons';
import { Popover } from './Overlays';

export type ComboOption = {
  value: string;
  label: string;
  /** Dòng phụ: mã, cơ sở, sĩ số… */
  hint?: string | undefined;
  /** Chữ để tìm thêm ngoài nhãn (mã, mã cũ). */
  keywords?: string | undefined;
  /** Không chọn được, kèm lý do ("Hết chỗ"). */
  disabledReason?: string | undefined;
};

/**
 * Ô chọn có tìm kiếm, không cần gõ dấu. `multiple`: chọn nhiều, mỗi lựa chọn là một thẻ có nút bỏ.
 * Danh sách dài lấy từ máy chủ: truyền `onSearch` và `loading`, khi đó không lọc ở trình duyệt.
 */
export function Combobox({
  label,
  options,
  value,
  onChange,
  multiple = false,
  placeholder = 'Chọn…',
  required,
  error,
  help,
  disabled,
  loading,
  onSearch,
}: {
  label: string;
  options: ComboOption[];
  value: string[];
  onChange: (value: string[]) => void;
  multiple?: boolean | undefined;
  placeholder?: string | undefined;
  required?: boolean | undefined;
  error?: string | null | undefined;
  help?: string | undefined;
  disabled?: boolean | undefined;
  loading?: boolean | undefined;
  onSearch?: ((query: string) => void) | undefined;
}) {
  const [open, setOpen] = useState(false);
  const listId = useId();
  const selected = options.filter((o) => value.includes(o.value));

  const pick = (option: ComboOption) => {
    if (option.disabledReason) return;
    if (multiple) {
      onChange(
        value.includes(option.value)
          ? value.filter((v) => v !== option.value)
          : [...value, option.value],
      );
    } else {
      onChange([option.value]);
      setOpen(false);
    }
  };

  return (
    <Field label={label} required={required} error={error} help={help}>
      {(field) => (
        <div className="flex flex-col gap-1">
          <Popover
            open={open}
            onOpenChange={setOpen}
            className="w-[var(--radix-popover-trigger-width)] min-w-64 p-0"
            trigger={
              <button
                type="button"
                {...field}
                role="combobox"
                aria-expanded={open}
                aria-controls={listId}
                disabled={disabled}
                className={cn(INPUT_CLASS, 'flex items-center justify-between gap-2 text-left')}
              >
                <span className={cn('min-w-0 truncate', selected.length === 0 && 'text-fg-muted')}>
                  {selected.length === 0
                    ? placeholder
                    : multiple
                      ? `Đã chọn ${selected.length}`
                      : selected[0]?.label}
                </span>
                <Icon name="chevronDown" size={16} className="shrink-0" />
              </button>
            }
          >
            <Command
              label={label}
              shouldFilter={!onSearch}
              filter={(itemValue, search) =>
                foldText(itemValue).includes(foldText(search)) ? 1 : 0
              }
            >
              <div className="flex items-center gap-2 border-b border-border px-3">
                <Icon name="search" size={16} className="shrink-0 text-fg-muted" />
                <Command.Input
                  placeholder="Gõ để tìm (không cần dấu)"
                  {...(onSearch ? { onValueChange: onSearch } : {})}
                  className="tap h-control w-full bg-transparent text-body outline-none placeholder:text-fg-muted"
                />
              </div>
              <Command.List id={listId} className="max-h-72 overflow-y-auto p-1">
                {loading && <Command.Loading>Đang tìm…</Command.Loading>}
                <Command.Empty className="px-2 py-3 text-fg-muted">Không có kết quả.</Command.Empty>
                {options.map((option) => {
                  const isSelected = value.includes(option.value);
                  return (
                    <Command.Item
                      key={option.value}
                      value={`${option.label} ${option.keywords ?? ''}`}
                      disabled={option.disabledReason !== undefined}
                      onSelect={() => pick(option)}
                      className="flex min-h-9 cursor-pointer items-center gap-2 rounded-sm px-2 py-1 text-body outline-none data-[disabled=true]:cursor-not-allowed data-[disabled=true]:text-on-disabled data-[selected=true]:bg-hover-overlay max-md:min-h-11"
                    >
                      <span className="flex size-4 shrink-0 items-center justify-center">
                        {isSelected && <Icon name="checkMark" size={16} />}
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate">{option.label}</span>
                        {(option.hint ?? option.disabledReason) && (
                          <span className="block truncate text-caption text-fg-muted">
                            {option.disabledReason ?? option.hint}
                          </span>
                        )}
                      </span>
                    </Command.Item>
                  );
                })}
              </Command.List>
            </Command>
          </Popover>
          {multiple && selected.length > 0 && (
            <ul className="flex flex-wrap gap-1" aria-label={`${label}: đã chọn`}>
              {selected.map((option) => (
                <li
                  key={option.value}
                  className="inline-flex items-center gap-1 rounded-sm bg-surface-subtle py-0.5 pr-1 pl-2 text-label"
                >
                  {option.label}
                  <button
                    type="button"
                    aria-label={`Bỏ ${option.label}`}
                    onClick={() => onChange(value.filter((v) => v !== option.value))}
                    className="focus-ring rounded-sm p-0.5 hover:bg-hover-overlay"
                  >
                    <Icon name="close" size={16} />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </Field>
  );
}

export type DateRangeValue = { from: Date; to: Date; preset?: string | undefined } | null;

const DAY_MS = 86_400_000; // allow-number: số mili giây trong một ngày
const WEEK_DAYS = 7; // allow-number: số ngày trong tuần

function startOfDay(date: Date): Date {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate());
}

/** Mốc nhanh của ô chọn khoảng ngày. Tuần bắt đầu từ thứ Hai. */
export function datePresets(today: Date): { key: string; label: string; from: Date; to: Date }[] {
  const day = startOfDay(today);
  const monday = new Date(day.getTime() - ((day.getDay() + WEEK_DAYS - 1) % WEEK_DAYS) * DAY_MS);
  return [
    { key: 'today', label: 'Hôm nay', from: day, to: day },
    {
      key: 'week',
      label: 'Tuần này',
      from: monday,
      to: new Date(monday.getTime() + (WEEK_DAYS - 1) * DAY_MS),
    },
    {
      key: 'month',
      label: 'Tháng này',
      from: new Date(day.getFullYear(), day.getMonth(), 1),
      to: new Date(day.getFullYear(), day.getMonth() + 1, 0),
    },
    {
      key: 'last-month',
      label: 'Tháng trước',
      from: new Date(day.getFullYear(), day.getMonth() - 1, 1),
      to: new Date(day.getFullYear(), day.getMonth(), 0),
    },
  ];
}

/** Ô chọn khoảng ngày: mốc nhanh hoặc tự chọn hai ngày trên lịch. */
export function DateRange({
  label,
  value,
  onChange,
  today = new Date(),
}: {
  label: string;
  value: DateRangeValue;
  onChange: (value: DateRangeValue) => void;
  today?: Date | undefined;
}) {
  const [open, setOpen] = useState(false);
  const [draft, setDraft] = useState<PickerRange | undefined>(undefined);
  const presets = useMemo(() => datePresets(today), [today]);
  const presetLabel = presets.find((p) => p.key === value?.preset)?.label;
  const text = value
    ? `${presetLabel ? `${presetLabel} · ` : ''}${formatDate(value.from)} – ${formatDate(value.to)}`
    : 'Mọi thời gian';

  return (
    <Popover
      open={open}
      onOpenChange={(next) => {
        setOpen(next);
        if (next) setDraft(value ? { from: value.from, to: value.to } : undefined);
      }}
      trigger={
        <button
          type="button"
          aria-label={`${label}: ${text}`}
          className={cn(INPUT_CLASS, 'inline-flex w-auto items-center gap-2 whitespace-nowrap')}
        >
          <Icon name="calendar" size={16} className="shrink-0 text-fg-muted" />
          <span className="tabular">{text}</span>
        </button>
      }
    >
      <div className="flex flex-col gap-3 sm:flex-row">
        <div
          className="flex flex-row flex-wrap gap-1 sm:w-32 sm:flex-col"
          role="group"
          aria-label="Mốc nhanh"
        >
          {presets.map((preset) => (
            <Button
              key={preset.key}
              variant={value?.preset === preset.key ? 'secondary' : 'ghost'}
              className="justify-start"
              onClick={() => {
                onChange({ from: preset.from, to: preset.to, preset: preset.key });
                setOpen(false);
              }}
            >
              {preset.label}
            </Button>
          ))}
          <Button
            variant="ghost"
            className="justify-start"
            onClick={() => {
              onChange(null);
              setOpen(false);
            }}
          >
            Mọi thời gian
          </Button>
        </div>
        <div className="hmt-day-picker">
          <DayPicker
            mode="range"
            locale={vi}
            weekStartsOn={1}
            selected={draft}
            defaultMonth={value?.from ?? today}
            onSelect={(range) => {
              setDraft(range);
              if (range?.from && range.to && range.from.getTime() !== range.to.getTime()) {
                onChange({ from: range.from, to: range.to });
                setOpen(false);
              }
            }}
          />
        </div>
      </div>
    </Popover>
  );
}

/**
 * Ô nhập tiền (đồng): canh phải, tự chấm ngăn nghìn, đuôi "đ". `readOnly` dùng cho số hệ thống tính:
 * nền nhạt, viền nét đứt, ghi rõ "Hệ thống tính". Số tiền chỉ để nhập; tính tiền nằm ở cơ sở dữ liệu.
 */
export function MoneyInput({
  label,
  value,
  onChange,
  required,
  error,
  help,
  readOnly,
  disabled,
}: {
  label: string;
  value: number | null;
  onChange?: ((value: number | null) => void) | undefined;
  required?: boolean | undefined;
  error?: string | null | undefined;
  help?: string | undefined;
  readOnly?: boolean | undefined;
  disabled?: boolean | undefined;
}) {
  return (
    <Field
      label={label}
      required={required}
      error={error}
      help={readOnly ? (help ?? 'Hệ thống tính, không sửa tay.') : help}
    >
      {(field) => (
        <div className="relative">
          <input
            {...field}
            inputMode="numeric"
            autoComplete="off"
            readOnly={readOnly}
            disabled={disabled}
            value={value === null ? '' : formatNumber(value)}
            onChange={(e) => onChange?.(parseMoney(e.target.value))}
            className={cn(
              INPUT_CLASS,
              'tabular pr-8 text-right',
              readOnly && 'border-dashed bg-surface-subtle',
            )}
          />
          <span
            aria-hidden="true"
            className="pointer-events-none absolute inset-y-0 right-3 flex items-center text-fg-muted"
          >
            đ
          </span>
        </div>
      )}
    </Field>
  );
}

/**
 * Đính kèm tệp (CHUNG-21). Giai đoạn 0 chưa có nơi lưu tệp (Cloudflare R2 bật ở giai đoạn 4):
 * `available=false` thì nút tải lên tắt và nói rõ lý do, không âm thầm bỏ qua.
 */
export function FileUpload({
  label,
  available,
  onFiles,
}: {
  label: string;
  available: boolean;
  onFiles?: ((files: File[]) => void) | undefined;
}) {
  const inputId = useId();
  const noteId = useId();
  return (
    <div className="flex flex-col gap-1">
      <label
        htmlFor={inputId}
        aria-disabled={!available}
        className={cn(
          'flex flex-col items-center gap-1 rounded-md border border-dashed border-border-strong px-3 py-4 text-center',
          available
            ? 'cursor-pointer hover:bg-hover-overlay'
            : 'cursor-not-allowed text-on-disabled',
        )}
      >
        <Icon name="upload" />
        <span className="font-medium">{label}</span>
        <span className="text-caption">Ảnh hoặc PDF</span>
      </label>
      <input
        id={inputId}
        type="file"
        multiple
        accept="image/*,application/pdf"
        disabled={!available}
        aria-describedby={available ? undefined : noteId}
        onChange={(e) => onFiles?.(Array.from(e.target.files ?? []))}
        className="sr-only"
      />
      {!available && (
        <p id={noteId} className="text-caption text-fg-muted">
          Chưa bật lưu tệp. Tính năng đính kèm có từ giai đoạn 4.
        </p>
      )}
    </div>
  );
}

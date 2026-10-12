// Hộp thoại thao tác (K08): xác nhận có lý do, chặn kèm danh sách lý do, cảnh báo rời trang chưa lưu
// (CHUNG-26). Thay hẳn alert/confirm/prompt của trình duyệt.
import { useEffect, useId, useState, type ReactNode } from 'react';
import { AlertDialog } from 'radix-ui';
import { useBlocker } from 'react-router';
import { Button } from './Button';
import { cn } from './cn';
import { INPUT_CLASS } from './Field';
import { Icon } from './icons';
import { Select } from './Overlays';

const SCRIM = 'fixed inset-0 z-40 bg-scrim';
const PANEL =
  'fixed top-1/2 left-1/2 z-50 flex max-h-[90dvh] w-[calc(100vw-2rem)] max-w-md -translate-x-1/2 -translate-y-1/2 flex-col gap-4 overflow-y-auto rounded-xl bg-surface-overlay p-6 shadow-3 focus:outline-none';

export type ReasonValue = { option: string | null; text: string };

/**
 * Xác nhận một việc không hoàn tác được. Focus mặc định ở nút Huỷ; đang xử lý thì không đóng được.
 * `reasonLabel`: bắt buộc ghi lý do; `reasonOptions`: chọn lý do từ danh mục (đọc từ cơ sở dữ liệu),
 * mục có `needsNote` (vd "Khác") thì bắt buộc ghi thêm.
 */
export function ConfirmDialog({
  open,
  onOpenChange,
  title,
  description,
  confirmLabel,
  tone = 'danger',
  reasonLabel,
  reasonOptions,
  busy = false,
  error,
  onConfirm,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  /** Câu hỏi nêu đúng đối tượng: "Khoá tài khoản Trần Thu Hà?" */
  title: string;
  /** Hậu quả, dữ liệu nào được giữ. */
  description: ReactNode;
  /** Động từ cụ thể: "Khoá tài khoản". */
  confirmLabel: string;
  tone?: 'danger' | 'neutral' | undefined;
  reasonLabel?: string | undefined;
  reasonOptions?: { value: string; label: string; needsNote?: boolean }[] | undefined;
  busy?: boolean | undefined;
  error?: string | null | undefined;
  onConfirm: (reason: ReasonValue) => void;
}) {
  const reasonId = useId();
  const [option, setOption] = useState<string | null>(null);
  const [text, setText] = useState('');
  const [touched, setTouched] = useState(false);

  useEffect(() => {
    if (open) {
      setOption(null);
      setText('');
      setTouched(false);
    }
  }, [open]);

  const chosen = reasonOptions?.find((o) => o.value === option);
  const needsText = reasonLabel !== undefined && (!reasonOptions || chosen?.needsNote === true);
  const missingOption = reasonOptions !== undefined && option === null;
  const missingText = needsText && text.trim() === '';
  const invalid = reasonLabel !== undefined && (missingOption || missingText);

  return (
    <AlertDialog.Root open={open} onOpenChange={(next) => !busy && onOpenChange(next)}>
      <AlertDialog.Portal>
        <AlertDialog.Overlay className={SCRIM} />
        <AlertDialog.Content
          className={PANEL}
          onEscapeKeyDown={(event) => busy && event.preventDefault()}
        >
          <div className="flex items-start gap-3">
            {tone === 'danger' && (
              <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-danger-subtle text-on-danger-subtle">
                <Icon name="warning" />
              </span>
            )}
            <div className="flex min-w-0 flex-col gap-1">
              <AlertDialog.Title className="text-h2">{title}</AlertDialog.Title>
              <AlertDialog.Description asChild>
                <div className="text-fg-muted">{description}</div>
              </AlertDialog.Description>
            </div>
          </div>

          {reasonLabel !== undefined && (
            <div className="flex flex-col gap-2">
              <label
                htmlFor={reasonId}
                className="text-label text-fg after:text-danger after:content-['_*']"
              >
                {reasonLabel}
              </label>
              {reasonOptions && (
                <Select
                  label={reasonLabel}
                  value={option ?? ''}
                  onChange={setOption}
                  placeholder="Chọn lý do"
                  options={reasonOptions}
                  className="w-full"
                />
              )}
              {(!reasonOptions || chosen?.needsNote) && (
                <textarea
                  id={reasonId}
                  rows={3}
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  onBlur={() => setTouched(true)}
                  aria-required="true"
                  aria-invalid={touched && missingText ? true : undefined}
                  placeholder={reasonOptions ? 'Ghi rõ lý do' : undefined}
                  className={cn(INPUT_CLASS, 'h-auto py-2')}
                />
              )}
              {touched && invalid && (
                <p className="flex items-start gap-1 text-label text-danger">
                  <Icon name="alert" size={16} className="mt-px shrink-0" />
                  Cần ghi lý do trước khi tiếp tục.
                </p>
              )}
            </div>
          )}

          {error && (
            <p role="alert" className="flex items-start gap-1 text-label text-danger">
              <Icon name="alert" size={16} className="mt-px shrink-0" />
              {error}
            </p>
          )}

          <div className="flex flex-wrap justify-end gap-2">
            <AlertDialog.Cancel asChild>
              <Button disabled={busy}>Huỷ</Button>
            </AlertDialog.Cancel>
            <Button
              variant={tone === 'danger' ? 'danger' : 'primary'}
              loading={busy}
              onClick={() => {
                setTouched(true);
                if (!invalid) onConfirm({ option, text: text.trim() });
              }}
            >
              {confirmLabel}
            </Button>
          </div>
        </AlertDialog.Content>
      </AlertDialog.Portal>
    </AlertDialog.Root>
  );
}

export type BlockingReason = { text: string; onGo?: (() => void) | undefined; goLabel?: string };

/** Lỗi chặn: nói rõ vì sao chưa làm được, liệt kê từng lý do, có nút đi tới chỗ cần sửa. */
export function BlockingDialog({
  open,
  onOpenChange,
  title,
  description,
  reasons,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title: string;
  description?: ReactNode | undefined;
  reasons: BlockingReason[];
}) {
  return (
    <AlertDialog.Root open={open} onOpenChange={onOpenChange}>
      <AlertDialog.Portal>
        <AlertDialog.Overlay className={SCRIM} />
        <AlertDialog.Content className={PANEL}>
          <div className="flex items-start gap-3">
            <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-warning-subtle text-on-warning-subtle">
              <Icon name="forbidden" />
            </span>
            <div className="flex min-w-0 flex-col gap-1">
              <AlertDialog.Title className="text-h2">{title}</AlertDialog.Title>
              <AlertDialog.Description asChild>
                <div className="text-fg-muted">{description ?? 'Cần xử lý các việc sau:'}</div>
              </AlertDialog.Description>
            </div>
          </div>
          <ul className="flex flex-col divide-y divide-border rounded-md border border-border">
            {reasons.map((reason) => (
              <li key={reason.text} className="flex items-center justify-between gap-3 px-3 py-2">
                <span>{reason.text}</span>
                {reason.onGo && (
                  <Button
                    variant="ghost"
                    onClick={() => {
                      onOpenChange(false);
                      reason.onGo?.();
                    }}
                  >
                    {reason.goLabel ?? 'Đến chỗ này'}
                  </Button>
                )}
              </li>
            ))}
          </ul>
          <div className="flex justify-end">
            <AlertDialog.Cancel asChild>
              <Button variant="primary">Đã hiểu</Button>
            </AlertDialog.Cancel>
          </div>
        </AlertDialog.Content>
      </AlertDialog.Portal>
    </AlertDialog.Root>
  );
}

/**
 * CHUNG-26 · Cảnh báo rời trang khi còn thay đổi chưa lưu. Đặt trong biểu mẫu: <UnsavedGuard when={dirty} />.
 * Đóng tab, tải lại trang thì trình duyệt tự hỏi (không thay được hộp thoại đó).
 */
export function UnsavedGuard({ when }: { when: boolean }) {
  const blocker = useBlocker(when);

  useEffect(() => {
    if (!when) return;
    const warn = (event: BeforeUnloadEvent) => event.preventDefault();
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [when]);

  const blocked = blocker.state === 'blocked';
  return (
    <AlertDialog.Root open={blocked} onOpenChange={(open) => !open && blocker.reset?.()}>
      <AlertDialog.Portal>
        <AlertDialog.Overlay className={SCRIM} />
        <AlertDialog.Content className={PANEL}>
          <AlertDialog.Title className="text-h2">Rời trang khi chưa lưu?</AlertDialog.Title>
          <AlertDialog.Description className="text-fg-muted">
            Các thay đổi bạn vừa nhập chưa được lưu. Rời trang thì các thay đổi này sẽ mất.
          </AlertDialog.Description>
          <div className="flex flex-wrap justify-end gap-2">
            <AlertDialog.Cancel asChild>
              <Button variant="primary">Ở lại</Button>
            </AlertDialog.Cancel>
            <Button variant="danger" onClick={() => blocker.proceed?.()}>
              Rời trang
            </Button>
          </div>
        </AlertDialog.Content>
      </AlertDialog.Portal>
    </AlertDialog.Root>
  );
}

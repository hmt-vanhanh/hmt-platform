// Khuôn bản ghi (K06): tiêu đề + mã, thanh trạng thái + nút hành động, nút liên kết có số đếm,
// bố cục nội dung và cột phải (ghi chú + lịch sử).
import { useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { formatNumber } from '../lib/format';
import { Button } from './Button';
import { cn } from './cn';
import { Icon, type IconName } from './icons';
import { DropdownMenu, Popover } from './Overlays';
import { useMedia, WIDE_RECORD } from './useMedia';

export type Crumb = { label: string; to?: string | undefined };

export function Breadcrumb({ items }: { items: Crumb[] }) {
  return (
    <nav aria-label="Đường dẫn" className="text-label text-fg-muted">
      <ol className="flex flex-wrap items-center gap-1">
        {items.map((item, index) => {
          const last = index === items.length - 1;
          return (
            <li key={item.label} className="flex items-center gap-1">
              {item.to && !last ? (
                <Link to={item.to} className="focus-ring rounded-sm hover:underline">
                  {item.label}
                </Link>
              ) : (
                <span aria-current={last ? 'page' : undefined} className={cn(last && 'text-fg')}>
                  {item.label}
                </span>
              )}
              {!last && <Icon name="chevronRight" size={16} />}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}

/**
 * Đầu trang của danh sách và bản ghi: đường dẫn, tiêu đề + mã, dòng phụ, nút hành động bên phải.
 * Với bản ghi, `links` (nút liên kết) nằm góc phải, ngang hàng tiêu đề.
 */
export function PageHeader({
  title,
  codes,
  breadcrumb,
  meta,
  actions,
  links,
}: {
  title: string;
  /** Mã nghiệp vụ hiện cạnh tiêu đề (NV0034 · GV2011). */
  codes?: string[] | undefined;
  breadcrumb?: Crumb[] | undefined;
  meta?: ReactNode | undefined;
  actions?: ReactNode | undefined;
  links?: ReactNode | undefined;
}) {
  return (
    <header className="flex flex-col gap-2">
      {breadcrumb && <Breadcrumb items={breadcrumb} />}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex min-w-0 flex-col gap-1">
          <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
            <h1 className="text-h1">{title}</h1>
            {codes && codes.length > 0 && (
              <p className="tabular font-mono text-label text-fg-muted">{codes.join(' · ')}</p>
            )}
          </div>
          {meta && <div className="flex flex-wrap items-center gap-2 text-fg-muted">{meta}</div>}
        </div>
        {(actions ?? links) && (
          <div className="flex flex-wrap items-center gap-2">
            {links}
            {actions}
          </div>
        )}
      </div>
    </header>
  );
}

export type SmartLink = { label: string; count: number; to: string; icon?: IconName | undefined };

const SMART_MAX_WIDE = 4; // allow-number: số nút liên kết hiện trên máy tính theo hệ thống thiết kế
const SMART_MAX_NARROW = 2; // allow-number: như trên, cho điện thoại

/** Nút liên kết có số đếm (Phiếu thu 2 · Ghi danh 3…). Dư thì gom vào "Thêm". */
export function SmartButtonGroup({ links }: { links: SmartLink[] }) {
  const wide = useMedia('(min-width: 768px)');
  const max = wide ? SMART_MAX_WIDE : SMART_MAX_NARROW;
  const shown = links.slice(0, max);
  const rest = links.slice(max);
  return (
    <div className="flex flex-wrap items-stretch gap-2">
      {shown.map((link) => (
        <Link
          key={link.label}
          to={link.to}
          aria-label={`${link.label}: ${link.count}`}
          className="focus-ring flex min-h-11 items-center gap-2 rounded-md border border-border-strong bg-surface px-3 hover:bg-hover-overlay"
        >
          {link.icon && <Icon name={link.icon} className="text-fg-muted" />}
          <span className="flex flex-col leading-tight">
            <span className="tabular font-semibold">{formatNumber(link.count)}</span>
            <span className="text-caption text-fg-muted">{link.label}</span>
          </span>
        </Link>
      ))}
      {rest.length > 0 && (
        <DropdownMenu
          trigger={
            <button
              type="button"
              className="focus-ring flex min-h-11 items-center gap-1 rounded-md border border-border-strong bg-surface px-3 hover:bg-hover-overlay"
            >
              Thêm {rest.length}
              <Icon name="chevronDown" size={16} />
            </button>
          }
          items={rest.map((link) => ({
            kind: 'link',
            label: `${link.label}: ${link.count}`,
            to: link.to,
          }))}
        />
      )}
    </div>
  );
}

export type Step = { code: string; label: string };

/**
 * Thanh trạng thái của bản ghi, nằm dưới tiêu đề; nút hành động ở bên trái.
 * Tên bước đọc từ cơ sở dữ liệu. Trên 5 bước thì bước không hiện tại rút gọn còn mã.
 * Trạng thái kết thúc ngoài luồng (Huỷ, Từ chối) hiện thành nhãn riêng bên phải.
 */
export function StatusBar({
  steps,
  current,
  terminal,
  locked,
  actions,
  onStepClick,
}: {
  steps: Step[];
  /** Mã bước hiện tại. */
  current: string;
  terminal?: { label: string; tone: 'danger' | 'neutral' } | undefined;
  /** Bản ghi đã khoá (không sửa được): hiện biểu tượng khoá, không phải một bước. */
  locked?: string | undefined;
  actions?: ReactNode | undefined;
  /** Có thì bước bấm được (chuyển bước); luật chặn do hàm cơ sở dữ liệu trả về. */
  onStepClick?: ((step: Step) => void) | undefined;
}) {
  const index = steps.findIndex((s) => s.code === current);
  const compact = steps.length > 5; // allow-number: ngưỡng rút gọn tên bước theo hệ thống thiết kế
  const currentStep = steps[index];
  const [open, setOpen] = useState(false);

  const stepList = (vertical: boolean) => (
    <ol className={cn('flex', vertical ? 'flex-col gap-1' : 'items-center gap-1')}>
      {steps.map((step, i) => {
        const state = i < index ? 'done' : i === index ? 'current' : 'todo';
        const text = !vertical && compact && state !== 'current' ? step.code : step.label;
        const className = cn(
          'inline-flex items-center gap-1 rounded-sm px-3 text-label whitespace-nowrap',
          vertical ? 'min-h-11 w-full' : 'h-8',
          state === 'current' && 'bg-action font-semibold text-on-action',
          state === 'done' && 'bg-selected text-on-selected',
          state === 'todo' && 'bg-surface-subtle text-fg-muted',
        );
        const content = (
          <>
            {state === 'done' && <Icon name="checkMark" size={16} />}
            <span aria-hidden={text !== step.label || undefined}>{text}</span>
            {text !== step.label && <span className="sr-only">{step.label}</span>}
          </>
        );
        return (
          <li key={step.code} aria-current={state === 'current' ? 'step' : undefined}>
            {onStepClick && state !== 'current' ? (
              <button
                type="button"
                className={cn(className, 'focus-ring hover:opacity-90')}
                onClick={() => {
                  setOpen(false);
                  onStepClick(step);
                }}
              >
                {content}
              </button>
            ) : (
              <span className={className}>{content}</span>
            )}
          </li>
        );
      })}
    </ol>
  );

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-card border border-border bg-surface p-2">
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
      <div className="flex min-w-0 flex-1 items-center justify-end gap-2">
        {/* Điện thoại: "Bước 4/8 · tên bước" + nút mở danh sách các bước. */}
        <div className="flex flex-1 items-center justify-between gap-2 sm:hidden">
          <p>
            <span className="block text-caption text-fg-muted">
              Bước {index + 1}/{steps.length}
            </span>
            <span className="font-semibold">{currentStep?.label}</span>
          </p>
          <Popover
            open={open}
            onOpenChange={setOpen}
            align="end"
            trigger={<Button>Các bước</Button>}
          >
            <nav aria-label="Các bước">{stepList(true)}</nav>
          </Popover>
        </div>
        <nav aria-label="Trạng thái" className="hidden overflow-x-auto sm:block">
          {stepList(false)}
        </nav>
        {locked && (
          <span className="inline-flex items-center gap-1 text-label text-fg-muted">
            <Icon name="forbidden" size={16} />
            {locked}
          </span>
        )}
        {terminal && (
          <span
            className={cn(
              'inline-flex h-8 items-center rounded-sm px-3 text-label font-semibold',
              terminal.tone === 'danger'
                ? 'bg-danger-solid text-on-danger-solid'
                : 'bg-fg text-fg-inverse',
            )}
          >
            {terminal.label}
          </span>
        )}
      </div>
    </div>
  );
}

/**
 * Bố cục bản ghi: nội dung bên trái, ghi chú + lịch sử là cột phải từ 1280px; hẹp hơn, hoặc nội dung
 * là bảng rộng (`wideContent`), thì đặt bên dưới. Cột phải thu gọn được.
 */
export function RecordLayout({
  children,
  aside,
  asideLabel = 'Trao đổi và lịch sử',
  wideContent = false,
}: {
  children: ReactNode;
  aside: ReactNode;
  asideLabel?: string | undefined;
  wideContent?: boolean | undefined;
}) {
  const wide = useMedia(WIDE_RECORD);
  const [collapsed, setCollapsed] = useState(false);
  const beside = wide && !wideContent;
  return (
    <div className={cn('flex gap-4', beside ? 'flex-row items-start' : 'flex-col')}>
      <div className="flex min-w-0 flex-1 flex-col gap-4">{children}</div>
      <aside
        aria-label={asideLabel}
        className={cn(
          'flex flex-col gap-2',
          beside && (collapsed ? 'w-auto' : 'w-[22rem] shrink-0'),
        )}
      >
        <Button
          variant="ghost"
          icon="sidebar"
          className="self-end"
          aria-expanded={!collapsed}
          onClick={() => setCollapsed((v) => !v)}
        >
          {collapsed ? `Mở ${asideLabel.toLowerCase()}` : 'Thu gọn'}
        </Button>
        {!collapsed && aside}
      </aside>
    </div>
  );
}

/** Danh sách nhãn và giá trị của tab Thông tin. */
export function DefinitionList({ items }: { items: { label: string; value: ReactNode }[] }) {
  return (
    <dl className="grid grid-cols-1 gap-x-6 gap-y-3 sm:grid-cols-[12rem_1fr]">
      {items.map((item) => (
        <div key={item.label} className="contents">
          <dt className="text-label text-fg-muted">{item.label}</dt>
          <dd className="min-w-0 break-words">{item.value || '—'}</dd>
        </div>
      ))}
    </dl>
  );
}

/** Thẻ khung trắng bọc một khối nội dung. */
export function Card({
  children,
  className,
  flush = false,
}: {
  children: ReactNode;
  className?: string;
  /** Không đệm trong (nội dung tự lo khoảng cách, vd bảng hay trạng thái trống). */
  flush?: boolean;
}) {
  return (
    <section
      className={cn('rounded-card border border-border bg-surface', !flush && 'p-card', className)}
    >
      {children}
    </section>
  );
}

/** Thẻ số của trang tổng quan (K09): bấm mở danh sách đã lọc sẵn. Chưa có số thì hiện "—". */
export function StatTile({
  label,
  value,
  hint,
  to,
}: {
  label: string;
  value: number | null;
  hint?: string | undefined;
  to?: string | undefined;
}) {
  const body = (
    <>
      <span className="text-label text-fg-muted">{label}</span>
      <span className="tabular text-h1">{value === null ? '—' : formatNumber(value)}</span>
      {hint && <span className="text-caption text-fg-muted">{hint}</span>}
    </>
  );
  const className =
    'flex min-h-24 flex-col gap-1 rounded-card border border-border bg-surface p-card';
  return to ? (
    <Link to={to} className={cn(className, 'focus-ring hover:bg-hover-overlay')}>
      {body}
    </Link>
  ) : (
    <div className={className}>{body}</div>
  );
}

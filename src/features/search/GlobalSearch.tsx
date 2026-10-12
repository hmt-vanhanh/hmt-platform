// CHUNG-11 · Tìm kiếm toàn hệ thống: tên, mã mới, mã cũ, không cần gõ dấu (S03-15). Mở bằng ô trên thanh
// trên hoặc Ctrl/⌘ + K. Kết quả do app.search_records trả, chỉ gồm bản ghi người dùng được xem.
import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Command } from 'cmdk';
import { Dialog as RadixDialog } from 'radix-ui';
import { useNavigate } from 'react-router';
import { rpc, useDb, useIntSetting } from '../../lib/db';
import { Icon } from '../../ui/icons';
import { ENTITIES, entityPath } from '../records/entities';

type SearchRow = {
  entity_type: string;
  entity_id: string;
  title: string;
  subtitle: string | null;
  code: string | null;
};

const DEBOUNCE_MS = 250; // allow-number: thời gian chờ ngừng gõ, không phải số nghiệp vụ

function useDebounced(value: string): string {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const timer = window.setTimeout(() => setDebounced(value), DEBOUNCE_MS);
    return () => window.clearTimeout(timer);
  }, [value]);
  return debounced;
}

export function GlobalSearch() {
  const supabase = useDb();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [text, setText] = useState('');
  const term = useDebounced(text.trim());
  // Số ký tự tối thiểu để tìm: tham số search_min_length (cơ sở dữ liệu cũng kiểm).
  const minLength = useIntSetting('search_min_length');
  const ready = minLength !== null && term.length >= minLength;

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        setOpen(true);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const query = useQuery({
    queryKey: ['global-search', term],
    enabled: open && ready,
    queryFn: () => rpc<SearchRow[]>(supabase, 'search_records', { p_query: term }),
  });
  const rows = ready ? (query.data ?? []) : [];

  const go = (row: SearchRow) => {
    const path = entityPath(row.entity_type, row.entity_id);
    setOpen(false);
    setText('');
    if (path) void navigate(path);
  };

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        aria-label="Tìm kiếm"
        className="focus-ring tap flex h-control min-w-0 flex-1 items-center gap-2 rounded-md border border-border-strong bg-surface px-3 text-left text-fg-muted max-lg:max-w-11 max-lg:flex-none max-lg:justify-center max-lg:border-transparent max-lg:px-0 lg:max-w-xl"
      >
        <Icon name="search" size={16} className="shrink-0" />
        <span className="truncate max-lg:hidden">Tìm theo tên, mã, mã cũ…</span>
        <kbd className="ml-auto rounded-sm border border-border px-1 text-caption max-lg:hidden">
          Ctrl K
        </kbd>
      </button>

      <RadixDialog.Root open={open} onOpenChange={setOpen}>
        <RadixDialog.Portal>
          <RadixDialog.Overlay className="fixed inset-0 z-40 bg-scrim" />
          <RadixDialog.Content className="fixed top-[12dvh] left-1/2 z-50 w-[calc(100vw-2rem)] max-w-xl -translate-x-1/2 overflow-hidden rounded-xl bg-surface-overlay shadow-3 focus:outline-none">
            <RadixDialog.Title className="sr-only">Tìm kiếm toàn hệ thống</RadixDialog.Title>
            <RadixDialog.Description className="sr-only">
              Gõ tên, mã hoặc mã cũ; không cần gõ dấu. Dùng mũi tên lên xuống để chọn, Enter để mở.
            </RadixDialog.Description>
            <Command label="Tìm kiếm toàn hệ thống" shouldFilter={false}>
              <div className="flex items-center gap-2 border-b border-border px-4">
                <Icon name="search" className="shrink-0 text-fg-muted" />
                <Command.Input
                  value={text}
                  onValueChange={setText}
                  placeholder="Tìm theo tên, mã, mã cũ (không cần dấu)"
                  className="h-12 w-full bg-transparent text-body-lg outline-none placeholder:text-fg-muted"
                />
              </div>
              <Command.List className="max-h-[50dvh] overflow-y-auto p-2">
                {!ready && minLength !== null && (
                  <p className="px-2 py-4 text-fg-muted">Gõ ít nhất {minLength} ký tự để tìm.</p>
                )}
                {ready && query.isPending && (
                  <Command.Loading>
                    <p className="px-2 py-4 text-fg-muted">Đang tìm…</p>
                  </Command.Loading>
                )}
                {ready && query.isError && (
                  <p role="alert" className="px-2 py-4 text-danger">
                    Chưa tìm được. Kiểm tra mạng rồi gõ lại.
                  </p>
                )}
                {ready && query.isSuccess && rows.length === 0 && (
                  <p className="px-2 py-4 text-fg-muted">
                    Không thấy kết quả cho “{term}”. Thử tên khác, mã mới hoặc mã cũ.
                  </p>
                )}
                {rows.map((row) => (
                  <Command.Item
                    key={`${row.entity_type}-${row.entity_id}`}
                    value={`${row.entity_type}-${row.entity_id}`}
                    onSelect={() => go(row)}
                    className="flex min-h-11 cursor-pointer items-center gap-3 rounded-md px-2 py-1 outline-none data-[selected=true]:bg-hover-overlay"
                  >
                    <span className="rounded-sm bg-surface-subtle px-2 py-0.5 text-label whitespace-nowrap">
                      {ENTITIES[row.entity_type]?.label ?? row.entity_type}
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block truncate font-medium">{row.title}</span>
                      {row.subtitle && (
                        <span className="block truncate text-caption text-fg-muted">
                          {row.subtitle}
                        </span>
                      )}
                    </span>
                    {row.code && (
                      <span className="tabular font-mono text-label text-fg-muted">{row.code}</span>
                    )}
                  </Command.Item>
                ))}
              </Command.List>
            </Command>
          </RadixDialog.Content>
        </RadixDialog.Portal>
      </RadixDialog.Root>
    </>
  );
}

// CHUNG-22 · Ghi chú trao đổi + lịch sử thay đổi (cột phải của mọi bản ghi).
// Thành phần chỉ lo hiển thị và gõ; dữ liệu do nơi dùng truyền vào (xem src/features/chatter).
import { useId, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import { formatWhen } from '../lib/format';
import { Button, IconButton } from './Button';
import { cn } from './cn';
import { Alert, Spinner, StateView } from './Feedback';
import { INPUT_CLASS } from './Field';
import { Icon, type IconName } from './icons';

export type ChatterChange = { label: string; from: string; to: string };
export type ChatterEntry =
  | { kind: 'note'; id: string; at: string; author: string; body: string; mentions: string[] }
  | { kind: 'change'; id: string; at: string; author: string; changes: ChatterChange[] }
  | { kind: 'system'; id: string; at: string; author: string; text: string };

export type Person = { id: string; name: string; hint?: string | undefined };
export type ChatterFilter = 'all' | 'notes' | 'history';

const FILTERS: { value: ChatterFilter; label: string; icon?: IconName }[] = [
  { value: 'all', label: 'Tất cả' },
  { value: 'notes', label: 'Ghi chú', icon: 'service' },
  { value: 'history', label: 'Lịch sử', icon: 'history' },
];

const ENTRY_ICON: Record<ChatterEntry['kind'], IconName> = {
  note: 'service',
  change: 'history',
  system: 'system',
};

/** Tô đậm các tên được nhắc (@Tên) trong nội dung ghi chú. */
function renderBody(body: string, mentions: string[]): ReactNode {
  if (mentions.length === 0) return body;
  const tokens = mentions.map((name) => `@${name}`).sort((a, b) => b.length - a.length);
  const parts: ReactNode[] = [];
  let rest = body;
  let key = 0;
  while (rest.length > 0) {
    let found: { index: number; token: string } | null = null;
    for (const token of tokens) {
      const index = rest.indexOf(token);
      if (index >= 0 && (found === null || index < found.index)) found = { index, token };
    }
    if (!found) break;
    parts.push(rest.slice(0, found.index));
    parts.push(
      <strong key={key++} className="font-semibold text-link">
        {found.token}
      </strong>,
    );
    rest = rest.slice(found.index + found.token.length);
  }
  parts.push(rest);
  return parts;
}

function Composer({
  onSend,
  searchPeople,
}: {
  onSend: (body: string, mentionIds: string[]) => Promise<void>;
  searchPeople: (query: string) => Promise<Person[]>;
}) {
  const listId = useId();
  const textRef = useRef<HTMLTextAreaElement>(null);
  const [body, setBody] = useState('');
  const [picked, setPicked] = useState<Person[]>([]);
  const [people, setPeople] = useState<Person[] | null>(null);
  const [active, setActive] = useState(0);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const requestRef = useRef(0);

  /** Chữ đang gõ sau dấu @ gần con trỏ nhất (null nếu không đang nhắc tên). */
  const mentionQuery = (text: string, caret: number): string | null => {
    const match = /(^|\s)@([^\s@]*(?: [^\s@]+){0,3})$/.exec(text.slice(0, caret));
    return match ? (match[2] ?? '') : null;
  };

  const refreshPeople = (text: string, caret: number) => {
    const query = mentionQuery(text, caret);
    if (query === null) {
      setPeople(null);
      return;
    }
    const request = ++requestRef.current;
    void searchPeople(query).then(
      (found) => {
        if (request !== requestRef.current) return;
        setPeople(found);
        setActive(0);
      },
      () => request === requestRef.current && setPeople([]),
    );
  };

  const choose = (person: Person) => {
    const area = textRef.current;
    const caret = area?.selectionStart ?? body.length;
    const before = body.slice(0, caret).replace(/@[^@]*$/, `@${person.name} `);
    const next = before + body.slice(caret);
    setBody(next);
    setPicked((current) =>
      current.some((p) => p.id === person.id) ? current : [...current, person],
    );
    setPeople(null);
    requestAnimationFrame(() => {
      area?.focus();
      area?.setSelectionRange(before.length, before.length);
    });
  };

  const send = async () => {
    const text = body.trim();
    if (text === '' || sending) return;
    setSending(true);
    setError(null);
    try {
      // Chỉ báo cho người mà tên còn nằm trong nội dung lúc gửi.
      await onSend(
        text,
        picked.filter((p) => text.includes(`@${p.name}`)).map((p) => p.id),
      );
      setBody('');
      setPicked([]);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Chưa gửi được ghi chú. Thử lại.');
    } finally {
      setSending(false);
    }
  };

  const onKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (people && people.length > 0) {
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        const step = event.key === 'ArrowDown' ? 1 : -1;
        setActive((i) => (i + step + people.length) % people.length);
        return;
      }
      if (event.key === 'Enter' || event.key === 'Tab') {
        const person = people[active];
        if (person) {
          event.preventDefault();
          choose(person);
          return;
        }
      }
    }
    if (event.key === 'Escape' && people) {
      event.preventDefault();
      setPeople(null);
      return;
    }
    if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      void send();
    }
  };

  return (
    <div className="flex flex-col gap-2">
      <div className="relative">
        <textarea
          ref={textRef}
          rows={3}
          value={body}
          onChange={(e) => {
            setBody(e.target.value);
            refreshPeople(e.target.value, e.target.selectionStart);
          }}
          onKeyDown={onKeyDown}
          onBlur={() => setPeople(null)}
          aria-label="Ghi chú"
          role="combobox"
          aria-expanded={people !== null}
          aria-controls={listId}
          aria-autocomplete="list"
          aria-activedescendant={people?.[active] ? `${listId}-${active}` : undefined}
          placeholder="Ghi chú… gõ @ để nhắc đồng nghiệp"
          className={cn(INPUT_CLASS, 'h-auto py-2')}
        />
        {people !== null && (
          <ul
            id={listId}
            role="listbox"
            aria-label="Đồng nghiệp"
            className="absolute inset-x-0 top-full z-20 mt-1 max-h-60 overflow-y-auto rounded-lg border border-border bg-surface-raised p-1 shadow-2"
          >
            {people.length === 0 && (
              <li className="px-2 py-2 text-fg-muted">Không tìm thấy đồng nghiệp nào.</li>
            )}
            {people.map((person, index) => (
              <li
                key={person.id}
                id={`${listId}-${index}`}
                role="option"
                aria-selected={index === active}
                // Giữ focus ở ô gõ: chọn bằng chuột không làm mất con trỏ.
                onMouseDown={(event) => {
                  event.preventDefault();
                  choose(person);
                }}
                className={cn(
                  'flex min-h-9 cursor-pointer flex-col justify-center rounded-sm px-2 py-1 max-md:min-h-11',
                  index === active && 'bg-hover-overlay',
                )}
              >
                <span>{person.name}</span>
                {person.hint && <span className="text-caption text-fg-muted">{person.hint}</span>}
              </li>
            ))}
          </ul>
        )}
      </div>
      {error && <Alert tone="danger">{error}</Alert>}
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-1">
          <IconButton
            icon="at"
            label="Nhắc đồng nghiệp"
            onClick={() => {
              const next = body === '' || body.endsWith(' ') ? `${body}@` : `${body} @`;
              setBody(next);
              textRef.current?.focus();
              refreshPeople(next, next.length);
            }}
          />
          {/* Đính kèm (CHUNG-21): chưa có nơi lưu tệp nên nút tắt, nói rõ lý do. */}
          <IconButton icon="attach" label="Đính kèm tệp (có từ giai đoạn 4)" disabled />
        </div>
        <Button
          variant="primary"
          icon="send"
          loading={sending}
          disabled={body.trim() === ''}
          onClick={() => void send()}
        >
          Gửi ghi chú
        </Button>
      </div>
    </div>
  );
}

function Entry({ entry }: { entry: ChatterEntry }) {
  return (
    <li className="flex gap-3 px-3 py-3">
      <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-surface-subtle text-fg-muted">
        <Icon name={ENTRY_ICON[entry.kind]} size={16} />
      </span>
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <p>
          <span className="font-semibold">{entry.author}</span>
          <span className="tabular text-label text-fg-muted"> · {formatWhen(entry.at)}</span>
        </p>
        {entry.kind === 'note' && (
          <p className="break-words whitespace-pre-wrap">
            {renderBody(entry.body, entry.mentions)}
          </p>
        )}
        {entry.kind === 'system' && <p>{entry.text}</p>}
        {entry.kind === 'change' && (
          <ul className="flex flex-col gap-1">
            {entry.changes.map((change) => (
              <li key={change.label} className="flex flex-wrap items-center gap-x-1 text-label">
                <span className="text-fg-muted">{change.label}:</span>
                <del className="text-fg-muted">{change.from}</del>
                <Icon name="arrowRight" size={16} className="text-fg-muted" />
                <span className="sr-only">đổi thành</span>
                <strong className="font-semibold">{change.to}</strong>
              </li>
            ))}
          </ul>
        )}
      </div>
    </li>
  );
}

export function Chatter({
  entries,
  status,
  onRetry,
  onSend,
  searchPeople,
  canWrite = true,
}: {
  entries: ChatterEntry[];
  status: 'ready' | 'loading' | 'error' | 'forbidden';
  onRetry?: (() => void) | undefined;
  onSend: (body: string, mentionIds: string[]) => Promise<void>;
  searchPeople: (query: string) => Promise<Person[]>;
  canWrite?: boolean | undefined;
}) {
  const [filter, setFilter] = useState<ChatterFilter>('all');
  const shown = entries.filter(
    (e) => filter === 'all' || (filter === 'notes' ? e.kind === 'note' : e.kind !== 'note'),
  );

  if (status === 'forbidden') {
    return (
      <div className="rounded-card border border-border bg-surface">
        <StateView kind="forbidden" title="Bạn không có quyền xem trao đổi" headingLevel={2}>
          Ghi chú và lịch sử của bản ghi này chỉ dành cho người có quyền xem bản ghi.
        </StateView>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3">
      {canWrite && <Composer onSend={onSend} searchPeople={searchPeople} />}
      <div role="group" aria-label="Lọc trao đổi" className="grid grid-cols-3 gap-2">
        {FILTERS.map((item) => (
          <button
            key={item.value}
            type="button"
            aria-pressed={filter === item.value}
            onClick={() => setFilter(item.value)}
            className={cn(
              'focus-ring tap inline-flex h-control items-center justify-center gap-1 rounded-md border text-body',
              filter === item.value
                ? 'border-action bg-selected font-semibold text-on-selected'
                : 'border-border-strong bg-surface hover:bg-hover-overlay',
            )}
          >
            {item.icon && <Icon name={item.icon} size={16} />}
            {item.label}
          </button>
        ))}
      </div>
      <div className="rounded-card border border-border bg-surface">
        {status === 'loading' && <Spinner label="Đang tải trao đổi…" />}
        {status === 'error' && (
          <StateView
            kind="error"
            title="Không tải được trao đổi"
            headingLevel={2}
            actions={onRetry && <Button onClick={onRetry}>Thử lại</Button>}
          >
            Kiểm tra mạng rồi bấm Thử lại.
          </StateView>
        )}
        {status === 'ready' && shown.length === 0 && (
          <StateView kind="empty" title="Chưa có gì ở đây" headingLevel={2}>
            {filter === 'history'
              ? 'Bản ghi này chưa có thay đổi nào.'
              : 'Viết ghi chú đầu tiên, gõ @ để nhắc đồng nghiệp.'}
          </StateView>
        )}
        {status === 'ready' && shown.length > 0 && (
          <ul className="divide-y divide-border">
            {shown.map((entry) => (
              <Entry key={`${entry.kind}-${entry.id}`} entry={entry} />
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

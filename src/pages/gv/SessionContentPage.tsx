import { useState } from 'react';
import { useParams } from 'react-router';
import { Button } from '../../ui/Button';
import { UnsavedGuard } from '../../ui/Dialogs';
import { INPUT_CLASS, TextAreaField } from '../../ui/Field';
import { Alert, Spinner, StateView } from '../../ui/Feedback';
import { useToast } from '../../ui/toastContext';
import { errorOf, FORBIDDEN_CODE } from '../../lib/db';
import { formatDate } from '../../lib/format';
import {
  cleanLines,
  initialLines,
  isContentEditable,
  isDirty,
  saveBlocker,
  type SessionOverview,
} from './sessionContent';
import { useSaveSessionContent, useSessionOverview } from './useSessionContent';

/** GV-06 · Nội dung buổi và BTVN. Lưu bằng nút Lưu (không tự lưu); BTVN để trống nghĩa là buổi này không giao (R-V2-35). */
export function SessionContentPage() {
  const { sessionId } = useParams();
  const query = useSessionOverview(sessionId);

  if (query.isPending) {
    return (
      <div className="flex min-h-40 items-center justify-center p-4">
        <Spinner />
      </div>
    );
  }
  if (query.isError) {
    const error = errorOf(query.error);
    return (
      <StateView
        kind={error.code === FORBIDDEN_CODE ? 'forbidden' : 'error'}
        title={
          error.code === FORBIDDEN_CODE ? 'Bạn không có quyền xem buổi này' : 'Không mở được buổi'
        }
        actions={
          error.code === FORBIDDEN_CODE ? undefined : (
            <Button variant="primary" onClick={() => void query.refetch()}>
              Thử lại
            </Button>
          )
        }
      >
        {error.message}
      </StateView>
    );
  }
  return <ContentForm key={query.data.session_id} overview={query.data} />;
}

function ContentForm({ overview }: { overview: SessionOverview }) {
  const toast = useToast();
  const save = useSaveSessionContent(overview.session_id);
  const [lines, setLines] = useState(() => initialLines(overview.lines));
  const [homework, setHomework] = useState(overview.homework_text ?? '');
  const [saveError, setSaveError] = useState<string | null>(null);
  const [tried, setTried] = useState(false);
  const editable = isContentEditable(overview.status_code);
  const dirty = isDirty(
    { lines: overview.lines, homework: overview.homework_text },
    { lines, homework },
  );
  const blocker = saveBlocker(lines);

  function setLine(index: number, value: string) {
    setLines((current) => current.map((line, i) => (i === index ? value : line)));
  }

  function submit() {
    setTried(true);
    if (blocker) return;
    setSaveError(null);
    save.mutate(
      { lines: cleanLines(lines), homework },
      {
        onSuccess: () => {
          setTried(false);
          setLines(initialLines(cleanLines(lines)));
          toast({ tone: 'success', title: 'Đã lưu nội dung buổi' });
        },
        onError: (error) => setSaveError(errorOf(error).message),
      },
    );
  }

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-4 p-4">
      <UnsavedGuard when={dirty} />
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-caption text-fg-muted uppercase">
            {overview.class_code}
            {overview.subject_name ? ` · ${overview.subject_name}` : ''}
          </p>
          <h1 className="text-h3">
            {overview.session_no ? `Buổi ${overview.session_no} · ` : ''}Nội dung buổi và BTVN
          </h1>
          <p className="text-caption text-fg-muted">
            {formatDate(overview.session_date)} · {overview.start_time.slice(0, 5)}–
            {overview.end_time.slice(0, 5)}
          </p>
        </div>
        <div className="flex items-center gap-3">
          {dirty && <span className="text-caption text-fg-muted">Chưa lưu</span>}
          <Button
            variant="primary"
            loading={save.isPending}
            disabled={!editable || !dirty}
            onClick={submit}
          >
            Lưu
          </Button>
        </div>
      </header>

      {!editable && (
        <Alert tone="info">
          Buổi này đã Done hoặc đã đóng nên chỉ xem. Cần sửa thì tạo ticket cho vận hành.
        </Alert>
      )}
      {saveError && (
        <Alert tone="danger">
          {saveError}{' '}
          <Button size="sm" onClick={submit}>
            Thử lại
          </Button>
        </Alert>
      )}

      <section aria-labelledby="gv06-lines" className="flex flex-col gap-2">
        <h2 id="gv06-lines" className="text-h4">
          Nội dung buổi
        </h2>
        <ul className="flex flex-col gap-2">
          {lines.map((line, index) => (
            <li key={index} className="flex items-center gap-2">
              <input
                aria-label={`Dòng nội dung ${index + 1}`}
                aria-invalid={tried && blocker !== null && index === 0 ? true : undefined}
                className={INPUT_CLASS}
                value={line}
                disabled={!editable}
                onChange={(event) => setLine(index, event.target.value)}
              />
              {editable && lines.length > 1 && (
                <Button
                  size="sm"
                  aria-label={`Xoá dòng ${index + 1}`}
                  onClick={() => setLines((current) => current.filter((_, i) => i !== index))}
                >
                  Xoá
                </Button>
              )}
            </li>
          ))}
        </ul>
        {tried && blocker && (
          <p role="alert" className="text-caption text-danger">
            {blocker}
          </p>
        )}
        {editable && (
          <div>
            <Button icon="plus" onClick={() => setLines((current) => [...current, ''])}>
              Thêm dòng
            </Button>
          </div>
        )}
      </section>

      <section aria-labelledby="gv06-homework">
        <h2 id="gv06-homework" className="sr-only">
          BTVN
        </h2>
        <TextAreaField
          label="Bài tập về nhà giao mới"
          help="Không bắt buộc. Để trống nghĩa là buổi này không giao BTVN."
          value={homework}
          disabled={!editable}
          onChange={(event) => setHomework(event.target.value)}
        />
      </section>
    </div>
  );
}

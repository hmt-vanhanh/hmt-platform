// GV-02 Hôm nay (cổng giáo viên, ưu tiên điện thoại): buổi dạy trong ngày và việc sắp trễ hạn của các buổi đó (R-V2-37).
// Buổi đã quá hạn không hiện ở đây (xem GV-12). Máy chủ quyết buổi nào hiện (hàm app.teacher_today); trang chỉ đổi chữ.
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';
import { errorOf, rpc, useDb } from '../../lib/db';
import { Button } from '../../ui/Button';
import { Tag } from '../../ui/Data';
import { Alert, Spinner, StateView } from '../../ui/Feedback';
import {
  formatDayHeading,
  formatDeadline,
  formatNextSession,
  hoursLeftText,
  sessionTitle,
  type TeacherToday,
  type TodaySession,
} from './todayLogic';

export function TeacherTodayPage() {
  const supabase = useDb();
  const query = useQuery({
    queryKey: ['gv-today'],
    queryFn: () => rpc<TeacherToday>(supabase, 'teacher_today', {}),
    refetchOnWindowFocus: true,
  });

  if (query.isPending) {
    return (
      <div className="mx-auto flex max-w-xl flex-col gap-3">
        <h1 className="text-h2">Hôm nay</h1>
        <Spinner />
      </div>
    );
  }
  if (query.isError) {
    return (
      <div className="mx-auto flex max-w-xl flex-col gap-3">
        <h1 className="text-h2">Hôm nay</h1>
        <Alert tone="danger">{errorOf(query.error).message}</Alert>
        <div>
          <Button onClick={() => void query.refetch()}>Thử lại</Button>
        </div>
      </div>
    );
  }

  const data = query.data;
  const now = new Date();
  return (
    <div className="mx-auto flex max-w-xl flex-col gap-4">
      <div>
        <h1 className="text-h2">Hôm nay</h1>
        <p className="text-body text-fg-muted">{formatDayHeading(data.today)}</p>
      </div>

      {data.sessions.length === 0 ? (
        <StateView kind="empty" title="Hôm nay bạn không có buổi dạy" headingLevel={2}>
          Không có việc sắp trễ hạn.
          {data.next_session && ` Buổi tiếp theo: ${formatNextSession(data.next_session)}.`}
          {
            <span className="mt-2 block">
              <Link className="text-link underline" to="/gv/lich-day">
                Xem lịch dạy
              </Link>
            </span>
          }
        </StateView>
      ) : (
        <>
          {data.urgent.length > 0 && (
            <section aria-labelledby="gv-urgent" className="flex flex-col gap-2">
              <h2 id="gv-urgent" className="text-caption font-semibold text-fg-label">
                VIỆC SẮP TRỄ HẠN
              </h2>
              <ul className="flex flex-col gap-2">
                {data.urgent.map((s) => (
                  <li
                    key={s.id}
                    className="rounded-control border border-border bg-warning-subtle p-3 text-on-warning-subtle"
                  >
                    <p className="font-semibold">{sessionTitle(s)}</p>
                    <p className="text-caption">
                      Kết thúc {s.end_time} · {formatDeadline(s.deadline_at, data.today)}
                    </p>
                    <p className="text-caption font-medium">{hoursLeftText(s.deadline_at, now)}</p>
                  </li>
                ))}
              </ul>
            </section>
          )}

          <section aria-labelledby="gv-sessions" className="flex flex-col gap-2">
            <h2 id="gv-sessions" className="text-caption font-semibold text-fg-label">
              BUỔI HÔM NAY · {data.sessions.length} BUỔI
            </h2>
            <ul className="flex flex-col gap-2">
              {data.sessions.map((s) => (
                <SessionItem key={s.id} session={s} />
              ))}
            </ul>
          </section>
        </>
      )}
    </div>
  );
}

function SessionItem({ session: s }: { session: TodaySession }) {
  return (
    <li className="flex gap-3 rounded-control border border-border bg-surface p-3">
      <div className="w-12 shrink-0 text-body tabular">
        <p className="font-semibold">{s.start_time}</p>
        <p className="text-fg-muted">{s.end_time}</p>
      </div>
      <div className="min-w-0 flex-1">
        <p className="font-semibold">{sessionTitle(s)}</p>
        <p className="text-caption text-fg-muted">
          {[s.room_name, s.type_name].filter(Boolean).join(' · ')}
        </p>
        <div className="mt-1">
          {s.done ? <Tag tone="success">Đã hoàn tất</Tag> : <Tag tone="warning">Cần hoàn tất</Tag>}
        </div>
      </div>
    </li>
  );
}

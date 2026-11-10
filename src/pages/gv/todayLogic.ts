// GV-02 Hôm nay: kiểu dữ liệu hàm app.teacher_today() và các hàm hiển thị thuần (giờ Việt Nam). Không tính nghiệp vụ ở đây:
// buổi nào hiện, buổi nào sắp trễ hạn do máy chủ quyết (R-V2-37, R-GV-05); giao diện chỉ đổi chữ.

export type TodaySession = {
  id: string;
  start_time: string;
  end_time: string;
  class_code: string;
  subject_name: string;
  level_name: string | null;
  class_type_name: string;
  session_no: number | null;
  room_name: string | null;
  type_code: string;
  type_name: string;
  done: boolean;
  deadline_at: string;
};

export type TeacherToday = {
  today: string;
  sessions: TodaySession[];
  urgent: TodaySession[];
  next_session: { date: string; start_time: string } | null;
};

const MS_PER_HOUR = 3_600_000; // allow-number: mili giây trong một giờ (đổi đơn vị, không phải số nghiệp vụ)
const WEEKDAYS = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];

/** "2026-10-24" → "Thứ Bảy 24/10". */
export function formatDayHeading(dateKey: string): string {
  const [y, m, d] = dateKey.split('-').map(Number);
  if (!y || !m || !d) return dateKey;
  const weekday = WEEKDAYS[new Date(Date.UTC(y, m - 1, d, 12)).getUTCDay()] ?? '';
  return `${weekday} ${String(d).padStart(2, '0')}/${String(m).padStart(2, '0')}`;
}

/** "Hình 9 · cơ bản A · Buổi 6": môn, loại lớp kèm trình độ, số buổi. */
export function sessionTitle(s: TodaySession): string {
  const type = s.level_name ? `${s.class_type_name} ${s.level_name}` : s.class_type_name;
  return [s.subject_name, type, s.session_no ? `Buổi ${s.session_no}` : null]
    .filter(Boolean)
    .join(' · ');
}

const VN_TIME = new Intl.DateTimeFormat('vi-VN', {
  timeZone: 'Asia/Ho_Chi_Minh',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
});
const VN_DAY = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Asia/Ho_Chi_Minh',
  day: '2-digit',
  month: '2-digit',
});
const VN_KEY = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh' });

/** "hạn 23:30" (cùng ngày hôm nay) hoặc "hạn 25/10 03:30" (sang ngày khác). */
export function formatDeadline(deadlineIso: string, todayKey: string): string {
  const at = new Date(deadlineIso);
  const time = VN_TIME.format(at);
  return VN_KEY.format(at) === todayKey ? `hạn ${time}` : `hạn ${VN_DAY.format(at)} ${time}`;
}

/** "Còn 5 giờ" (làm tròn lên); dưới một giờ vẫn ghi "Còn 1 giờ". */
export function hoursLeftText(deadlineIso: string, now: Date): string {
  const hours = Math.max(
    1,
    Math.ceil((new Date(deadlineIso).getTime() - now.getTime()) / MS_PER_HOUR),
  );
  return `Còn ${hours} giờ`;
}

/** "Thứ Hai 26/10 19:30" cho dòng báo buổi tiếp theo khi hôm nay trống. */
export function formatNextSession(next: { date: string; start_time: string }): string {
  return `${formatDayHeading(next.date)} ${next.start_time}`;
}

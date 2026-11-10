import { describe, expect, it } from 'vitest';
import {
  formatDayHeading,
  formatDeadline,
  formatNextSession,
  hoursLeftText,
  sessionTitle,
  type TodaySession,
} from './todayLogic';

const base: TodaySession = {
  id: 'x',
  start_time: '14:00',
  end_time: '15:30',
  class_code: 'L1',
  subject_name: 'Hình 9',
  level_name: 'A',
  class_type_name: 'cơ bản',
  session_no: 6,
  room_name: 'P305',
  type_code: 'BO_TRO',
  type_name: 'Bổ trợ',
  done: false,
  deadline_at: '2026-10-24T16:30:00Z',
};

describe('GV-02: chữ hiển thị', () => {
  it('tiêu đề ngày có thứ', () => {
    expect(formatDayHeading('2026-10-24')).toBe('Thứ Bảy 24/10');
    expect(formatDayHeading('2026-10-25')).toBe('Chủ Nhật 25/10');
  });
  it('tên buổi: môn, loại lớp kèm trình độ, số buổi; lớp riêng không trình độ', () => {
    expect(sessionTitle(base)).toBe('Hình 9 · cơ bản A · Buổi 6');
    expect(
      sessionTitle({ ...base, level_name: null, class_type_name: 'riêng', session_no: null }),
    ).toBe('Hình 9 · riêng');
  });
  it('hạn cùng ngày chỉ ghi giờ, sang ngày khác ghi cả ngày (giờ Việt Nam)', () => {
    // 16:30Z = 23:30 giờ Việt Nam ngày 24/10; 20:30Z = 03:30 ngày 25/10.
    expect(formatDeadline('2026-10-24T16:30:00Z', '2026-10-24')).toBe('hạn 23:30');
    expect(formatDeadline('2026-10-24T20:30:00Z', '2026-10-24')).toBe('hạn 25/10 03:30');
  });
  it('còn bao nhiêu giờ làm tròn lên, tối thiểu 1', () => {
    const now = new Date('2026-10-24T15:30:00Z');
    expect(hoursLeftText('2026-10-24T16:30:00Z', now)).toBe('Còn 1 giờ');
    expect(hoursLeftText('2026-10-24T20:30:00Z', now)).toBe('Còn 5 giờ');
    expect(hoursLeftText('2026-10-24T15:40:00Z', now)).toBe('Còn 1 giờ');
  });
  it('buổi tiếp theo', () => {
    expect(formatNextSession({ date: '2026-10-26', start_time: '19:30' })).toBe(
      'Thứ Hai 26/10 19:30',
    );
  });
});

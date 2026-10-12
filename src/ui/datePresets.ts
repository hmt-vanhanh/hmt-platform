// Mốc nhanh của ô chọn khoảng ngày, tách riêng để kiểm thử.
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

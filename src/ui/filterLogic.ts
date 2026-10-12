// Luật gộp lọc nhanh của danh sách (R-CRM-07), tách riêng để kiểm thử.
export type QuickGroup = {
  key: string;
  label: string;
  options: { value: string; label: string }[];
};
/** Lựa chọn lọc nhanh: mỗi nhóm một danh sách giá trị đang bật. */
export type QuickValue = Record<string, string[]>;

/**
 * Tóm tắt lọc nhanh thành câu: trong cùng nhóm là HOẶC, khác nhóm là VÀ (R-CRM-07).
 * Ví dụ: "(Tôi là sale hoặc Tôi là giáo viên chấm) và (Quá hạn)".
 */
export function quickSummary(groups: QuickGroup[], value: QuickValue): string {
  const parts = groups
    .map((group) =>
      group.options.filter((o) => value[group.key]?.includes(o.value)).map((o) => o.label),
    )
    .filter((labels) => labels.length > 0)
    .map((labels) => (labels.length > 1 ? `(${labels.join(' hoặc ')})` : labels[0]));
  return parts.length > 1
    ? parts.map((p) => (p?.startsWith('(') ? p : `(${p})`)).join(' và ')
    : (parts[0] ?? '');
}

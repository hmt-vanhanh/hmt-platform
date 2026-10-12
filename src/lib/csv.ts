// Xuất CSV cho Excel: UTF-8 có BOM để tiếng Việt đúng dấu, dòng kết thúc CRLF.
const BOM = '﻿';

/** Ô bắt đầu bằng = + - @ bị Excel coi là công thức: thêm dấu nháy để thành chữ thường. */
function neutralise(text: string): string {
  return /^[=+\-@\t\r]/.test(text) ? `'${text}` : text;
}

function cell(value: string | number | null | undefined): string {
  if (value === null || value === undefined) return '';
  const text = typeof value === 'number' ? String(value) : neutralise(value);
  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

export type CsvColumn<Row> = {
  header: string;
  value: (row: Row) => string | number | null | undefined;
};

export function toCsv<Row>(columns: CsvColumn<Row>[], rows: Row[]): string {
  const lines = [
    columns.map((c) => cell(c.header)).join(','),
    ...rows.map((row) => columns.map((c) => cell(c.value(row))).join(',')),
  ];
  return BOM + lines.join('\r\n') + '\r\n';
}

/** Cho trình duyệt tải file về máy. */
export function downloadCsv(fileName: string, content: string): void {
  const url = URL.createObjectURL(new Blob([content], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = fileName;
  document.body.append(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

// Luật đăng nhập dùng chung (thuần TypeScript, không phụ thuộc Deno để Vitest kiểm được).
// Spec: docs/spec/03 mục "Đăng nhập"; chốt 10/10/2026.

/** Tên miền email nội bộ cho học sinh: không nhận thư, hệ thống không bao giờ gửi thư tới đây. */
export const STUDENT_EMAIL_DOMAIN = 'hocsinh.hoamatoan.edu.vn';

const STUDENT_CODE_PATTERN = /^HS\d+$/;

/** Chuẩn hoá tên đăng nhập: bỏ khoảng trắng; mã HS viết hoa; email viết thường. */
export function normalizeLogin(raw: string): string {
  const value = raw.trim();
  if (STUDENT_CODE_PATTERN.test(value.toUpperCase())) {
    return value.toUpperCase();
  }
  return value.toLowerCase();
}

/** Mã HS → email nội bộ (HS000123 → hs000123@hocsinh.hoamatoan.edu.vn); email giữ nguyên. */
export function toAuthEmail(login: string): string {
  const value = normalizeLogin(login);
  if (STUDENT_CODE_PATTERN.test(value)) {
    return `${value.toLowerCase()}@${STUDENT_EMAIL_DOMAIN}`;
  }
  return value;
}

/** Địa chỉ nội bộ của học sinh: tuyệt đối không gửi thư. */
export function isInternalStudentEmail(email: string): boolean {
  return email.trim().toLowerCase().endsWith(`@${STUDENT_EMAIL_DOMAIN}`);
}

export interface PasswordPolicy {
  minLength: number;
  requireLetterDigit: boolean;
}

/** Kiểm mật khẩu theo tham số Cài đặt. Trả về câu lỗi tiếng Việt, hoặc null nếu đạt. */
export function checkPassword(password: string, policy: PasswordPolicy): string | null {
  if (password.length < policy.minLength) {
    return `Mật khẩu phải có ít nhất ${policy.minLength} ký tự.`;
  }
  if (policy.requireLetterDigit && !(/\p{L}/u.test(password) && /\d/.test(password))) {
    return 'Mật khẩu phải có cả chữ và số.';
  }
  return null;
}

/**
 * IP thật của người dùng. Ưu tiên cf-connecting-ip (do hạ tầng Supabase/Cloudflare đặt, người dùng
 * không giả được); sau đó phần tử đầu của x-forwarded-for.
 */
export function clientIp(headers: { get(name: string): string | null }): string | null {
  const cf = headers.get('cf-connecting-ip');
  if (cf) return cf.trim();
  const forwarded = headers.get('x-forwarded-for');
  if (forwarded) {
    const first = forwarded.split(',')[0]?.trim();
    if (first) return first;
  }
  return null;
}

import { describe, expect, it } from 'vitest';
import { checkPassword, clientIp, isInternalStudentEmail, normalizeLogin, toAuthEmail } from './login-rules.ts';

const policy = { minLength: 8, requireLetterDigit: true };

describe('đăng nhập bằng mã học sinh', () => {
  it('mã HS (viết thường, có khoảng trắng) đổi thành email nội bộ', () => {
    expect(toAuthEmail(' hs000123 ')).toBe('hs000123@hocsinh.hoamatoan.edu.vn');
  });
  it('email nhân viên giữ nguyên, viết thường', () => {
    expect(toAuthEmail('Sale.CS5@Gmail.com')).toBe('sale.cs5@gmail.com');
    expect(normalizeLogin('HS000123')).toBe('HS000123');
  });
  it('nhận ra địa chỉ nội bộ của học sinh để không gửi thư', () => {
    expect(isInternalStudentEmail('HS000123@HOCSINH.hoamatoan.edu.vn')).toBe(true);
    expect(isInternalStudentEmail('phuhuynh@gmail.com')).toBe(false);
    expect(isInternalStudentEmail('x@hocsinh.hoamatoan.edu.vn.evil.com')).toBe(false);
  });
});

describe('chính sách mật khẩu (tham số Cài đặt)', () => {
  it('đủ 8 ký tự, có chữ và số: đạt; không bắt chữ hoa', () => {
    expect(checkPassword('abcdef12', policy)).toBeNull();
  });
  it('ngắn hơn tối thiểu: bị chặn', () => {
    expect(checkPassword('abc12', policy)).toMatch(/ít nhất 8/);
  });
  it('thiếu số hoặc thiếu chữ: bị chặn', () => {
    expect(checkPassword('abcdefgh', policy)).toMatch(/chữ và số/);
    expect(checkPassword('12345678', policy)).toMatch(/chữ và số/);
  });
  it('chữ có dấu tiếng Việt vẫn tính là chữ', () => {
    expect(checkPassword('đườngđi9', policy)).toBeNull();
  });
});

describe('IP thật của người dùng', () => {
  const h = (m: Record<string, string>) => ({ get: (k: string) => m[k] ?? null });
  it('ưu tiên cf-connecting-ip', () => {
    expect(clientIp(h({ 'cf-connecting-ip': '1.2.3.4', 'x-forwarded-for': '9.9.9.9' }))).toBe('1.2.3.4');
  });
  it('không có thì lấy phần tử đầu x-forwarded-for', () => {
    expect(clientIp(h({ 'x-forwarded-for': '5.6.7.8, 10.0.0.1' }))).toBe('5.6.7.8');
  });
  it('không có gì: null', () => {
    expect(clientIp(h({}))).toBeNull();
  });
});

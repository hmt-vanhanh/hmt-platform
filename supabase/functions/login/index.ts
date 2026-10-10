// Edge Function đăng nhập (chốt 10/10/2026): nhận email hoặc mã HS + mật khẩu + mã Turnstile,
// kiểm khoá/khoá tạm, gọi Supabase Auth (chuyển IP thật qua Sb-Forwarded-For để giới hạn tốc độ
// theo IP vẫn đúng), ghi sự kiện đăng nhập, trả phiên về trình duyệt.
// KHÔNG BAO GIỜ in mật khẩu hay nội dung yêu cầu ra log.
import { createClient } from 'npm:@supabase/supabase-js@2.117.3';
import { corsHeaders, fail, HTTP, json, secretKey } from '../_shared/http.ts';
import { clientIp, toAuthEmail } from '../_shared/login-rules.ts';

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') ?? '';

type LoginResult = 'THANH_CONG' | 'SAI_MAT_KHAU' | 'TAI_KHOAN_KHOA' | 'KHOA_TAM' | 'LOI';

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, { headers: corsHeaders(req) });
  if (req.method !== 'POST') return fail(req, HTTP.METHOD_NOT_ALLOWED, 'HMT_SAI_PHUONG_THUC', 'Chỉ nhận POST.');

  let body: { login?: unknown; password?: unknown; captchaToken?: unknown };
  try {
    body = await req.json();
  } catch {
    return fail(req, HTTP.BAD_REQUEST, 'HMT_YEU_CAU_SAI', 'Yêu cầu không hợp lệ.');
  }
  const login = typeof body.login === 'string' ? body.login : '';
  const password = typeof body.password === 'string' ? body.password : '';
  const captchaToken = typeof body.captchaToken === 'string' ? body.captchaToken : undefined;
  if (!login.trim() || !password) {
    return fail(req, HTTP.BAD_REQUEST, 'HMT_THIEU_THONG_TIN', 'Nhập tên đăng nhập và mật khẩu.');
  }

  const email = toAuthEmail(login);
  const ip = clientIp(req.headers);
  const userAgent = req.headers.get('user-agent') ?? '';
  const key = secretKey();
  const db = createClient(SUPABASE_URL, key, { db: { schema: 'app' }, auth: { persistSession: false } });
  const record = (result: LoginResult) =>
    db.rpc('login_record', { p_login_name: email, p_result: result, p_ip: ip ?? '', p_user_agent: userAgent });

  // Luật: tài khoản khoá hoặc đang khoá tạm thì không gọi Supabase Auth.
  const { data: status, error: preError } = await db.rpc('login_precheck', { p_login_name: email });
  if (preError) {
    console.error('login_precheck lỗi', preError.code);
    return fail(req, HTTP.SERVER_ERROR, 'HMT_LOI_HE_THONG', 'Hệ thống đang lỗi, thử lại sau.');
  }
  if (status === 'TAI_KHOAN_KHOA') {
    await record('TAI_KHOAN_KHOA');
    return fail(req, HTTP.FORBIDDEN, 'HMT_TAI_KHOAN_KHOA', 'Tài khoản đã bị khoá. Liên hệ quản trị viên.');
  }
  if (status === 'KHOA_TAM') {
    await record('KHOA_TAM');
    return fail(req, HTTP.TOO_MANY_REQUESTS, 'HMT_KHOA_TAM', 'Đăng nhập sai quá nhiều lần. Tài khoản tạm khoá, thử lại sau ít phút.');
  }

  // Gọi Supabase Auth. Sb-Forwarded-For chỉ được nhận khi gọi bằng khoá sb_secret_.
  const headers: Record<string, string> = { apikey: key, 'Content-Type': 'application/json' };
  if (ip && key.startsWith('sb_secret_')) headers['Sb-Forwarded-For'] = ip;
  const authResponse = await fetch(`${SUPABASE_URL}/auth/v1/token?grant_type=password`, {
    method: 'POST',
    headers,
    body: JSON.stringify({ email, password, gotrue_meta_security: { captcha_token: captchaToken } }),
  });
  const session = await authResponse.json().catch(() => ({}));

  if (authResponse.ok) {
    await record('THANH_CONG');
    return json(req, HTTP.OK, { session });
  }

  const errorCode = String(session?.error_code ?? session?.code ?? '');
  if (errorCode === 'invalid_credentials') {
    await record('SAI_MAT_KHAU');
    return fail(req, HTTP.UNAUTHORIZED, 'HMT_SAI_DANG_NHAP', 'Sai tên đăng nhập hoặc mật khẩu.');
  }
  if (errorCode.startsWith('captcha')) {
    return fail(req, HTTP.BAD_REQUEST, 'HMT_CAPTCHA', 'Chưa qua bước xác minh chống máy tự động. Tải lại trang rồi thử lại.');
  }
  if (authResponse.status === HTTP.TOO_MANY_REQUESTS) {
    return fail(req, HTTP.TOO_MANY_REQUESTS, 'HMT_QUA_NHIEU_YEU_CAU', 'Quá nhiều lần thử từ máy này. Thử lại sau ít phút.');
  }
  // Hook từ chối cấp token (tài khoản bị khoá giữa chừng).
  if (authResponse.status === HTTP.FORBIDDEN) {
    await record('TAI_KHOAN_KHOA');
    return fail(req, HTTP.FORBIDDEN, 'HMT_TAI_KHOAN_KHOA', 'Tài khoản đã bị khoá. Liên hệ quản trị viên.');
  }
  await record('LOI');
  console.error('Supabase Auth trả lỗi', authResponse.status, errorCode);
  return fail(req, HTTP.BAD_GATEWAY, 'HMT_LOI_HE_THONG', 'Không đăng nhập được lúc này, thử lại sau.');
});

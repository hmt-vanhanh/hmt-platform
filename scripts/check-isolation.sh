#!/usr/bin/env bash
# Kiểm chủ động: khoá của hmt-platform KHÔNG chạm được hmt-prod (chốt 10/10/2026).
# Bản chép nguyên logic đang chạy trong deploy-staging.yml (chưa sửa L5), để bài kiểm thử tái hiện lỗi.
set -uo pipefail

if [ -z "${PROD_PROJECT_REF:-}" ]; then
  echo "::error::Thiếu biến PROD_PROJECT_REF (mã project hmt-prod, không phải bí mật)."
  exit 1
fi
if [ -n "${SUPABASE_ACCESS_TOKEN:-}" ]; then
  code="$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $SUPABASE_ACCESS_TOKEN" \
    "https://api.supabase.com/v1/projects/$PROD_PROJECT_REF")"
  if [ "$code" = "200" ]; then
    echo "::error::NGUY HIỂM: SUPABASE_ACCESS_TOKEN của hmt-platform đọc được hmt-prod. Thu hồi token ngay."
    exit 1
  fi
  echo "Token Supabase của hmt-platform bị hmt-prod từ chối (HTTP $code): đúng."
fi
staging_ref="$(printf '%s' "$STAGING_DB_URL" | sed -E 's#.*://postgres\.([a-z0-9]+):.*#\1#')"
probe="${STAGING_DB_URL/postgres.$staging_ref/postgres.$PROD_PROJECT_REF}"
if PGCONNECT_TIMEOUT=10 psql "$probe" -X -At -c 'select 1' > /dev/null 2>&1; then
  echo "::error::NGUY HIỂM: mật khẩu DB thử nghiệm vào được hmt-prod. Đổi mật khẩu hmt-prod ngay."
  exit 1
fi
echo "Mật khẩu DB thử nghiệm bị hmt-prod từ chối: đúng."

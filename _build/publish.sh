#!/usr/bin/env bash
# 림팩스 사이트를 RIMPAX/rimpax-site 공개 저장소로 올리고 GitHub Pages 프리뷰를 켠다.
# 저장소가 이미 있으면(사용자가 직접 만든 경우 포함) 푸시부터 이어서 진행한다.
# DNS(rimpax.com)는 건드리지 않는다. CNAME.pending 상태 그대로 올린다.
set -uo pipefail
REPO="${REPO:-RIMPAX/rimpax-site}"
SRC="work/rimpax-seo-site"
cd "$(dirname "$0")/../.." || exit 1

echo "== 1. 저장소 확인/생성 =="
if gh repo view "$REPO" >/dev/null 2>&1; then
  echo "이미 존재: $REPO"
else
  gh repo create "$REPO" --public --source="$SRC" --remote=origin --push \
    --description "림팩스컨설팅 공식 사이트 (SEO·GEO 정적 사이트)" || { echo "CREATE_FAILED"; exit 2; }
fi

cd "$SRC" || exit 1
git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$REPO.git"
git rev-parse --abbrev-ref HEAD   # main 이어야 한다

echo "== 2. 푸시 =="
git push -u origin main || { echo "PUSH_FAILED"; exit 3; }

echo "== 3. GitHub Pages 활성화 (main / root) =="
if gh api "repos/$REPO/pages" >/dev/null 2>&1; then
  echo "Pages 이미 활성"
else
  gh api -X POST "repos/$REPO/pages" \
    -f 'source[branch]=main' -f 'source[path]=/' || echo "PAGES_ENABLE_FAILED (Settings → Pages 에서 main /(root) 선택 필요)"
fi
gh api "repos/$REPO/pages" --jq '{status,html_url,cname,source}' 2>/dev/null

echo "== 4. 빌드/응답 대기 =="
URL="https://$(echo "$REPO" | cut -d/ -f1 | tr 'A-Z' 'a-z').github.io/$(echo "$REPO" | cut -d/ -f2)/"
for i in $(seq 1 20); do
  code=$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 20 "$URL")
  echo "attempt $i: HTTP $code  $URL"
  [ "$code" = "200" ] && break
  sleep 15
done
echo "PREVIEW_URL=$URL"

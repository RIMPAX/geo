#!/usr/bin/env bash
# 림팩스 사이트를 RIMPAX/geo 공개 저장소로 올리고 미리보기를 갱신한다. DNS(rimpax.com)는 건드리지 않는다.
#
# 배포 구조 (2026-12-02 현재 실제 상태):
#   - 소스/작업 브랜치: main
#   - GitHub Pages 게시 브랜치: gh-pages (main 과 같은 내용을 미러링)
#   - Pages 주소: https://rimpax.github.io/geo/
#   - Pickle의 GitHub 앱에는 pages=write 권한이 없어 Pages 설정을 API로 바꿀 수 없다.
#     그래서 Pages 게시 소스는 gh-pages 이고, 내용 변경 때마다 main 과 gh-pages 둘 다 푸시한다.
#     (Settings → Pages 에서 소스를 main /(root) 로 바꾸면 gh-pages 미러링은 필요 없어진다.)
set -uo pipefail
REPO="${REPO:-RIMPAX/geo}"
SRC="work/rimpax-seo-site"
cd "$(dirname "$0")/../.." || exit 1
cd "$SRC" || exit 1

echo "== 1. 현재 브랜치 =="
git rev-parse --abbrev-ref HEAD   # main 이어야 한다

echo "== 2. 푸시 (main + gh-pages 미러) =="
git push origin main || { echo "PUSH_FAILED"; exit 3; }
git push origin main:gh-pages || { echo "GH_PAGES_PUSH_FAILED"; exit 4; }

echo "== 3. Pages 상태 =="
gh api "repos/$REPO/pages" --jq '{status,html_url,source,cname}' 2>/dev/null

echo "== 4. 응답 확인 =="
URL="https://rimpax.github.io/geo/"
for i in $(seq 1 12); do
  code=$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 20 "$URL")
  echo "attempt $i: HTTP $code  $URL"
  [ "$code" = "200" ] && break
  sleep 10
done
